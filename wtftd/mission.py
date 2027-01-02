"""Builds a user mission from an official test drive / test flight scenario.

The official mission is kept as-is (targets, triggers, imports of in-game templates);
only the player unit, its loadout and a few mission settings are changed.
"""
from __future__ import annotations

import copy
import json
import math
import re
import zlib
from pathlib import Path

from . import blk, nav

from .paths import DATA, USER

ENVIRONMENTS = ["Day", "Morning", "Noon", "Evening", "Dusk", "Dawn", "Night"]
WEATHERS = ["clear", "good", "hazy", "thin_clouds", "cloudy", "cloudy_windy", "overcast", "poor", "rain", "thunder", "blind"]
MISSION_TYPES = ["singleMission", "testFlight"]
DIFFICULTIES = ("arcade", "realistic", "hardcore")  # the game's names (Simulator is "hardcore")

UNIT_DEFAULTS = {
    "tankModels": {"army": 1, "count": 1, "formation_type": "rows", "formation_div": 3,
                   "formation_step": [2.5, 2.0], "formation_noise": [0.1, 0.1], "uniqueName": "",
                   "attack_type": "fire_at_will"},
    "ships": {"army": 1, "count": 1, "formation_type": "rows", "formation_div": 3,
              "formation_step": [2.5, 2.0], "formation_noise": [0.1, 0.1], "uniqueName": "",
              "attack_type": "fire_at_will"},
    "armada": {"army": 1, "count": 1, "free_distance": 70.0, "floating_distance": 50.0,
               "minimum_distance_to_earth": 20.0, "altLimit": 6000.0, "attack_type": "fire_at_will",
               "skill": 4, "plane": {"wing_formation": "Diamond", "row_distances": 3.0, "col_distances": 3.0,
                                     "super_formation": "Diamond", "super_row_distances": 1.5,
                                     "super_col_distances": 1.5, "ai_skill": "NORMAL", "task": "FLY_WAYPOINT"}},
}


class MissionError(Exception):
    pass


IMPORTED = USER / "imported"  # game missions imported into My maps: usr_<name>.json (see imports)


def load_scenario(sid: str) -> dict:
    if not re.fullmatch(r"[a-z0-9_]+", sid or ""):
        raise MissionError("Invalid scenario id")
    path = (IMPORTED if sid.startswith("usr_") else DATA / "scenarios") / f"{sid}.json"
    if not path.exists():
        raise MissionError(f"Unknown scenario: {sid}")
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _difficulty_data() -> dict | None:
    try:
        return json.loads((DATA / "difficulty.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None  # data built before the file existed: the game's briefing asks as before


def difficulty_block(name: str, changes, kind: str) -> dict | None:
    """The mission's own difficulty (netDifficultyBlk): the game's preset for this kind of vehicle with the player's
    changes, each checked against what the game's Custom window offers. None without the data."""
    data = _difficulty_data() or {}
    preset = ((data.get("presets") or {}).get(kind) or {}).get(name)
    if not isinstance(preset, dict):
        return None
    allowed = {o.get("k"): o.get("n") for o in data.get("options") or [] if isinstance(o, dict)}
    out = dict(preset)
    for k, v in changes.items() if isinstance(changes, dict) else ():
        n, was = allowed.get(k), type(preset.get(k))
        if n == 0 and type(v) in (bool, int) and v in (0, 1):
            out[k] = was(v) if was in (bool, int) else v  # some on/off settings are 0/1 in the game's files: keep its type
        elif n and type(v) is int and 0 <= v < n:
            out[k] = v
    out["setDifficulty"] = 3  # Custom, as the game's own events write it
    return out


def _as_list(v):
    return v if isinstance(v, list) else ([] if v is None else [v])


def _find_player(units: dict, wing: str):
    for block, entries in units.items():
        lst = _as_list(entries)
        for i, u in enumerate(lst):
            if isinstance(u, dict) and u.get("name") == wing:
                return block, i, u
    return None, None, None


def _remove_unit(units: dict, block: str, index: int):
    entries = units[block]
    if isinstance(entries, list):
        entries.pop(index)
        if not entries:
            del units[block]
    else:
        del units[block]


def _append_unit(units: dict, block: str, unit: dict):
    if block not in units:
        units[block] = unit
    elif isinstance(units[block], list):
        units[block].append(unit)
    else:
        units[block] = [units[block], unit]


def _strip_airfield_spawn(node, wing: str):
    """Removes spawnOnAirfield actions for the player (used for air starts)."""
    if isinstance(node, dict):
        for k in list(node):
            v = node[k]
            if k == "spawnOnAirfield":
                kept = [a for a in _as_list(v) if not (isinstance(a, dict) and wing in _as_list(a.get("objects")))]
                if not kept:
                    del node[k]
                else:
                    node[k] = kept if len(kept) > 1 else kept[0]
            else:
                _strip_airfield_spawn(v, wing)
    elif isinstance(node, list):
        for x in node:
            _strip_airfield_spawn(x, wing)


EDITABLE_BLOCKS = ("tankModels", "armada", "ships")
COUNTRIES = ("usa", "germany", "ussr", "britain", "japan", "china", "italy", "france", "sweden", "israel")
OBJECT_BLOCKS = ("air_defence", "structures", "wheeled_vehicles", "tracked_vehicles", "radars", "infantry", "objectGroups")  # placed, not swapped
ATTACK_TYPES = ("fire_at_will", "return_fire", "hold_fire", "dont_aim")
# how AI units shoot: unitSetProperties keys of the game's own missions, at the bounds they use (0.1 / 5 s / 10 s mostly)
AI_PROPS = {"accuracy": (0.0, 1.0), "effShootingRate": (0.0, 1.0), "targetChangeInterval": (0.5, 60.0), "adaptiveAccuracyTime": (0.0, 60.0)}
ROUTE_POINTS = 40
WAVE_PAUSE = 5.0  # s between the end of a wave and the next one
_CLASS = re.compile(r"^[A-Za-z0-9_\-.]{1,120}$")
# a unit's skin (props skin, as the game's missions give one: "ger_camo_dunkelgelb_africa"): a built-in camouflage or a
# UserSkins folder by its bare name (issue #39, checked in game: "ussr_t_90a/<folder>" isn't found)
_SKIN = re.compile(r"^(?!\.\.?$)[^\\/\"\x00-\x1f]{1,120}$")


def _area_pos(m: dict, name) -> dict | None:
    a = (m.get("areas") or {}).get(name) if isinstance(name, str) else None
    try:
        x, y, z = (float(c) for c in a["tm"][3])
        return {"x": round(x, 1), "y": round(y, 1), "z": round(z, 1)}
    except (TypeError, KeyError, IndexError, ValueError):
        return None


def _is_start_trigger(t: dict) -> bool:
    """Runs once when the mission starts, whatever the player does."""
    ev = t.get("events") or {}
    return not (t.get("conditions") or {}) and (not ev or "initMission" in ev) and "periodicEvent" not in ev


def _trigger_actions(m: dict):
    for name, t in (m.get("triggers") or {}).items():
        if isinstance(t, dict) and isinstance(t.get("actions"), dict):
            yield name, t, t["actions"]


def player_spawn(m: dict, wing: str) -> dict | None:
    """Where the player really appears when the scenario spawns them on a runway (spawnOnAirfield):
    the airfield's spawn point, heading down the runway."""
    airfields = {}
    for _, _, a in _trigger_actions(m):
        for af in _as_list(a.get("addAirfield")):
            if isinstance(af, dict) and af.get("runwayStart"):
                airfields[af["runwayStart"]] = af
    for _, t, a in _trigger_actions(m):
        if not _is_start_trigger(t):
            continue
        for sp in _as_list(a.get("spawnOnAirfield")):
            if not isinstance(sp, dict) or wing not in _as_list(sp.get("objects")):
                continue
            af = airfields.get(sp.get("runwayName"))
            start, end = _area_pos(m, (af or {}).get("runwayStart")), _area_pos(m, (af or {}).get("runwayEnd"))
            pos = _area_pos(m, (af or {}).get("spawnPoint")) or start
            if not pos:
                return None
            out = {**pos, "airfield": sp.get("runwayName")}
            if start and end:
                out["yaw"] = round(math.degrees(math.atan2(end["z"] - start["z"], end["x"] - start["x"])), 1)
                out["runway"] = [[start["x"], start["z"]], [end["x"], end["z"]]]
            return out
    return None


def teleports(m: dict) -> dict:
    """Units the scenario's triggers move to an area: {unit: {x, y, z, area, start}} where start
    means it happens as soon as the mission starts (else later, e.g. a periodic respawn)."""
    out = {}
    for _, t, a in _trigger_actions(m):
        start = _is_start_trigger(t)
        moves = [x for x in _as_list(a.get("unitMoveTo")) if isinstance(x, dict) and x.get("move_type") == "teleport"]
        moves += [x for x in _as_list(a.get("unitRespawn")) if isinstance(x, dict)]
        for mv in moves:
            pos = _area_pos(m, mv.get("target"))
            if not pos:
                continue
            for obj in _as_list(mv.get("object")):
                if isinstance(obj, str) and (obj not in out or start and not out[obj]["start"]):
                    out[obj] = {**pos, "area": mv.get("target"), "start": start}
    return out


def _strip_unit_moves(node, names: set):
    """Removes the given units from the scenario's teleports / respawns (they were moved in the editor)."""
    if isinstance(node, dict):
        for k in list(node):
            v = node[k]
            if k in ("unitMoveTo", "unitRespawn"):
                kept = []
                for a in _as_list(v):
                    if isinstance(a, dict) and (k == "unitRespawn" or a.get("move_type") == "teleport"):
                        objs = [o for o in _as_list(a.get("object")) if o not in names]
                        if not objs:
                            continue
                        a["object"] = objs if len(objs) > 1 else objs[0]
                    kept.append(a)
                if not kept:
                    del node[k]
                else:
                    node[k] = kept if len(kept) > 1 else kept[0]
            else:
                _strip_unit_moves(v, names)
    elif isinstance(node, list):
        for x in node:
            _strip_unit_moves(x, names)


def _placeholder(u: dict) -> bool:
    return str(u.get("unit_class") or "").startswith("dummy")


def scenario_units(sid: str) -> dict:
    """Units of a scenario for the map editor (only those defined in the mission itself)."""
    m = load_scenario(sid)
    wing = ((m.get("mission_settings") or {}).get("player") or {}).get("wing")
    out = []
    for block, entries in (m.get("units") or {}).items():
        if block == "squad":
            continue
        for u in _as_list(entries):
            if not isinstance(u, dict) or not isinstance(u.get("tm"), list):
                continue
            try:
                x, y, z = (float(c) for c in u["tm"][3])
                fx, fz = float(u["tm"][0][0]), float(u["tm"][0][2])
            except (TypeError, ValueError, IndexError):
                continue
            props = u.get("props") or {}
            out.append({
                "name": u.get("name"), "block": block, "cls": u.get("unit_class", ""), "tpl": False,
                "x": round(x, 1), "y": round(y, 1), "z": round(z, 1), "yaw": round(math.degrees(math.atan2(fz, fx)), 1),
                "army": props.get("army", 0), "count": props.get("count", 1), "attack": props.get("attack_type", ""),
                "moves": bool(u.get("way")), "player": u.get("name") == wing,
                "edit": block in EDITABLE_BLOCKS and u.get("name") != wing and not _placeholder(u),
                # a multiplayer mission's player slots (dummy_plane t1_player02...) and the game's other dummies: no vehicle
                # (each player brings their own), empty in a solo mission; the editor hides them (issue #24)
                **({"slot": 1} if _placeholder(u) and u.get("name") != wing else {}),
                # delayed: not there at start, the scripts bring it in (or not) while the mission runs
                **({"runtime": 1} if props.get("isDelayed") and u.get("name") != wing else {}),
            })
    # units of the game templates the mission imports: can be removed / frozen / made passive or hunting
    tpl_path = DATA / "scenarios" / f"{sid}.units.json"
    level = (((m.get("mission_settings") or {}).get("mission") or {}).get("level") or "")
    level = level.replace("\\", "/").rsplit("/", 1)[-1].replace(".bin", "").lower()
    try:
        water = set(json.loads((DATA / "water.json").read_text(encoding="utf-8")))
    except (OSError, ValueError):
        water = None  # unknown: keep every unit
    if tpl_path.exists():
        names = {u["name"] for u in out}
        swap = swappable_units(m)  # their vehicle can change (the mission then declares them)
        try:
            tpl = json.loads(tpl_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            tpl = []
        for u in tpl:
            if water is not None and level not in water and u.get("block") == "ships" and u.get("runtime"):
                continue  # template ships the scenario only brings in on maps with water
            if isinstance(u, dict) and u.get("name") and u["name"] not in names:
                out.append({**u, "tpl": True, "moves": False, "player": False,
                            **({"swap": 1} if u["name"] in swap and u.get("block") in EDITABLE_BLOCKS else {}),
                            # real vehicles only (bombing targets / dummies stay scenery)
                            "edit": u.get("block") in EDITABLE_BLOCKS + ("air_defence", "tracked_vehicles", "wheeled_vehicles")
                            and u.get("army") == 2 and not str(u.get("cls", "")).startswith("dummy")})
    level = (((m.get("mission_settings") or {}).get("mission") or {}).get("level") or "")
    level = level.replace("\\", "/").rsplit("/", 1)[-1].replace(".bin", "").lower()
    me = next((u for u in out if u["player"]), None)
    tp = teleports(m)
    for u in out:
        if u["name"] in tp and not u["player"]:
            u["tp"] = tp[u["name"]]
    spawn = player_spawn(m, wing) if wing else None
    if not spawn and wing in tp and tp[wing]["start"]:
        spawn = {k: tp[wing][k] for k in ("x", "y", "z", "area")}
    zones = scenario_zones(sid, m)
    slots = {"ally": [], "enemy": []}  # a battle map's multiplayer tank spawn points (builder.battle_slots): Fill with AI
    for z in zones:
        if z["name"].startswith(SLOT_PREFIX):
            side, *rest = z["name"][len(SLOT_PREFIX):].split("_")  # ally_01, or on an air battle map ally_bomber_01
            slots[side].append({**{k: z[k] for k in ("x", "y", "z", "yaw")}, **({"role": rest[0]} if len(rest) > 1 else {})})
    return {"wing": wing, "units": out, "level": level, "army": (me or {}).get("army") or 1, "spawn": spawn,
            "areas": [z for z in zones if not z["name"].startswith(SLOT_PREFIX)], **({"slots": slots} if slots["ally"] or slots["enemy"] else {})}


ROOM, ROOM_MAX, ROOM_STEP, ROOM_CLEAR = 60.0, 200.0, 8.0, 4.0  # m round a side's spawn points (default, most), grid step, kept from walls


def spawn_room(sid: str, game_dir, reach: float = ROOM, lanes: bool = True) -> dict:
    """{ally: [{x, z, yaw}], enemy: [...]}: the ground round a battle map's spawn points, for Fill with AI's spacing
    (issue #32). lanes: only the level's navmesh (where the game's AI drives, which leaves out rough ground), else any."""
    d = scenario_units(sid)
    mesh = nav.load(str(game_dir), d["level"]) if game_dir and lanes else None
    if lanes and not mesh:
        return {"ally": [], "enemy": []}
    return {side: _spawn_room(mesh, pts, reach) for side, pts in (d.get("slots") or {}).items()}


def _spawn_room(mesh, pts: list, reach: float = ROOM) -> list:
    """[{x, z, yaw}]: points within reach of a side's spawn points, nearest them first, facing as the nearest one; with a
    mesh, ROOM_CLEAR on it all round (from walls): where Fill with AI's spacing puts tanks when the game's points (about
    15 m apart) are too close (issue #32). The grid widens with the reach, so a few thousand points at most."""
    out, reach = [], max(0.0, min(float(reach), ROOM_MAX))
    if not pts or not reach:
        return []
    step = max(ROOM_STEP, reach / 8)
    xs, zs = [p["x"] for p in pts], [p["z"] for p in pts]
    for i in range(int((max(xs) - min(xs) + 2 * reach) / step) + 1):
        x = min(xs) - reach + i * step
        for j in range(int((max(zs) - min(zs) + 2 * reach) / step) + 1):
            z = min(zs) - reach + j * step
            near = min(pts, key=lambda p: (p["x"] - x) ** 2 + (p["z"] - z) ** 2)
            d = math.hypot(near["x"] - x, near["z"] - z)
            if step / 2 < d <= reach and (mesh is None or all(mesh.on_mesh(x + dx, z + dz) for dx, dz in
                                                                ((0, 0), (ROOM_CLEAR, 0), (-ROOM_CLEAR, 0), (0, ROOM_CLEAR), (0, -ROOM_CLEAR)))):
                out.append((d, {"x": round(x, 1), "z": round(z, 1), "yaw": near["yaw"]}))
    return [p for _, p in sorted(out, key=lambda o: o[0])]


def zone_info(sid: str) -> dict | None:
    """What the scenario's scripts do with its zones (builder.zone_roles + "used"); None when unknown."""
    try:
        z = json.loads((DATA / "scenarios" / f"{sid}.zones.json").read_text(encoding="utf-8"))
    except (OSError, ValueError, TypeError):
        return None
    if isinstance(z, list):  # older data: the used zones only
        return {"used": z}
    return z if isinstance(z, dict) else None


SLOT_PREFIX = "wtftd_slot_"  # wtftd_slot_ally_01: a battle map's multiplayer spawn points, for the editor only
# zones of the battle maps (builder.build_battle_scenarios): capture zones are named by their letter
BATTLE_ZONES = {"wtftd_enemy_spawn": "@editor.enemySpawn", "wtftd_battle_area": "@editor.battleArea",
                "wtftd_airfield_ally": "@editor.airfieldAlly", "wtftd_airfield_enemy": "@editor.airfieldEnemy"}
BASE_PREFIX = "wtftd_base_"  # an air battle map's bases (wtftd_base_enemy_03, its buildings wtftd_base_enemy_03_1...)


def scenario_zones(sid: str, m: dict) -> list:
    """The mission's areas for the editor: centre, size, heading, shape, whether its scripts use it
    (where they spawn / respawn / send units), the units they put there and whether you start there."""
    info = zone_info(sid) or {}
    used = set(info.get("used") or [])
    spawns = info.get("spawns") or {}
    player = set(info.get("player") or [])
    tf = _test_flight_spawn(m)
    if tf:  # test flights: of all their start zones, the mission's air_spawn_point picks one (and its variants)
        player = {n for n in player if n == tf[1] or n.startswith(tf[1] + "_")}
    out = []
    for name, a in (m.get("areas") or {}).items():
        try:
            tm = a["tm"]
            x, y, z = (float(c) for c in tm[3])
            sx = math.hypot(float(tm[0][0]), float(tm[0][2]))
            sy = math.hypot(*(float(c) for c in tm[1]))
            sz = math.hypot(float(tm[2][0]), float(tm[2][2]))
            yaw = math.degrees(math.atan2(float(tm[0][2]), float(tm[0][0])))
        except (TypeError, KeyError, IndexError, ValueError):
            continue
        label = (BATTLE_ZONES.get(name) or (name[-1] if name.startswith("wtftd_capture_") else "")
                 or (("@editor.baseAlly" if name.startswith(BASE_PREFIX + "ally") else "@editor.baseEnemy") if name.startswith(BASE_PREFIX) else ""))
        out.append({"name": name, "type": str(a.get("type", "")), "x": round(x, 1), "y": round(y, 1), "z": round(z, 1),
                    "sx": round(sx, 1), "sy": round(sy, 1), "sz": round(sz, 1), "yaw": round(yaw, 1),
                    "used": name in used or name == "wtftd_spawn" or bool(label), **({"label": label} if label else {}),
                    **({"units": spawns[name][:80]} if spawns.get(name) else {}), **({"player": 1} if name in player else {})})
    return out


def _yaw_tm(deg: float, x: float, y: float, z: float):
    t = math.radians(deg)
    return [[math.cos(t), 0.0, math.sin(t)], [0.0, 1.0, 0.0], [-math.sin(t), 0.0, math.cos(t)], [x, y, z]]


def set_vehicle(u: dict, e: dict):
    """A unit's vehicle and loadout from the map editor: {cls, loadout: {preset, ammo, _groups, _unitClass}}."""
    cls = e.get("cls")
    if cls and _CLASS.match(str(cls)) and cls != u.get("unit_class"):
        u["unit_class"] = cls
        u["weapons"] = ""
        for n in range(4):
            if f"bullets{n}" in u:
                u[f"bullets{n}"] = ""
    lo = e.get("loadout")
    if isinstance(lo, dict):  # the unit's own loadout (AI), set in the app like the player's
        if _CLASS.match(str(lo.get("_unitClass") or "")):
            u["unit_class"] = lo["_unitClass"]  # custom aircraft of its own (pylons)
        preset = str(lo.get("preset") or "")
        if re.fullmatch(r"[A-Za-z0-9_\-.]{0,120}", preset):
            u["weapons"] = preset
        if isinstance(lo.get("ammo"), list):
            write_bullets(u, lo["ammo"], lo.get("_groups"))


# ---------------------------------------------------------------------------- units taken over from game templates
# A scenario that imports the game's templates (test flights: their targets) keeps importing them (their scripts run
# as the game wrote them: the datamine's JSON loses the order of repeated actions, so they are never rewritten), but
# the units of a template the mission imports directly can be declared by the mission itself instead
# (importUnits: no on that import): their vehicle can then change. The scripts find them by name, as they find the
# player's unit, which the mission declares too.
TEMPLATES = DATA / "templates"


def template_key(path: str) -> str:
    """'gameData/missions/training/testFlight/x.blk' -> 'training__testflight__x' (data/templates/<key>.json)."""
    rel = str(path).replace("\\", "/").lower()
    rel = re.sub(r"^gamedata/missions/", "", rel)
    rel = re.sub(r"\.blkx?$", "", rel)
    return re.sub(r"[^a-z0-9_.-]+", "__", rel).strip("_.")


def _template(path: str) -> dict | None:
    try:
        d = json.loads((TEMPLATES / f"{template_key(path)}.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return d if isinstance(d, dict) else None


def _import_records(doc: dict) -> list:
    imp = doc.get("imports")
    recs = _as_list(imp.get("import_record")) if isinstance(imp, dict) else []
    return [r for r in recs if isinstance(r, dict) and isinstance(r.get("file"), str) and r["file"]]


def _record_units(rec: dict) -> dict | None:
    """{block: [unit]} a direct import brings, when the mission can declare them itself: a template of its own
    (no further imports, whose units would come with it) that WTFTD has; excluded names left out."""
    sub = _template(rec["file"])
    if sub is None or _import_records(sub) or rec.get("importUnits") is False:
        return None
    ex = rec.get("excludes")
    skip = {x for x in _as_list(ex.get("exclude")) if isinstance(x, str)} if isinstance(ex, dict) else set()
    out = {}
    for block, entries in (sub.get("units") or {}).items():
        kept = [u for u in _as_list(entries) if isinstance(u, dict) and u.get("name") and u["name"] not in skip]
        if kept:
            out[block] = kept
    return out


def swappable_units(m: dict) -> set:
    """Names of the template units whose vehicle can change (take_over_units)."""
    out = set()
    for rec in _import_records(m):
        for entries in (_record_units(rec) or {}).values():
            out |= {u["name"] for u in entries}
    return out


def take_over_units(m: dict, names: set) -> set:
    """The mission declares the units of each template it imports directly that holds one of names (that import
    no longer brings units). Returns the names of the units now declared by the mission."""
    units = m.setdefault("units", {})
    have = {u.get("name") for v in units.values() for u in _as_list(v) if isinstance(u, dict)}
    brought = set()
    for rec in _import_records(m):
        got = _record_units(rec)
        if not got or not any(u["name"] in names for entries in got.values() for u in entries):
            continue
        rec["importUnits"] = False
        for block, entries in got.items():
            for u in entries:
                if u["name"] not in have:
                    _append_unit(units, block, copy.deepcopy(u))
                    have.add(u["name"])
                    brought.add(u["name"])
    # editor layers the units sit on
    used = [u.get("objLayer") for v in units.values() for u in _as_list(v) if isinstance(u, dict) and isinstance(u.get("objLayer"), int)]
    layers = m.get("objLayers") if isinstance(m.get("objLayers"), dict) else {}
    lst = _as_list(layers.get("layer"))
    if used and max(used) >= len(lst):
        m["objLayers"] = {**layers, "layer": lst + [{"enabled": True} for _ in range(max(used) + 1 - len(lst))]}
    return brought


def _waypoint(pos: list, speed: float, reached: float | None = None, find: bool = False) -> dict:
    """Driven to straight, as all the game's ground routes: with canUsePathFinder, wheeled vehicles went round in circles
    and a Pz.IV backed away for a minute (issue #30, in game 2026-12-18). reached: m from it that counts as there.
    find: the game's pathfinder all the same (the map setting AI routes: Game's pathfinder, nav.Pathfinder)."""
    props = {"speed": speed, "moveType": "MOVETO_STRAIGHT", "tas": False, "shouldKeepFormation": False, "canUsePathFinder": find}
    if reached:
        props["waypointReachedDist"] = reached  # as a few of the game's missions set it (10, 5)
    return {"type": "normal", "tm": [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0], pos], "props": props}


def _route(u: dict, e: dict):
    """Points drawn in the editor: the game drives the unit along them by itself, from the start or when it appears."""
    try:
        speed = max(1.0, min(float(e.get("routeSpeed") or 40), 3000.0))
    except (TypeError, ValueError):
        speed = 40.0
    way = {}
    for p in (e.get("route") or [])[:ROUTE_POINTS]:
        try:
            pos = [float(p["x"]), float(p["y"]), float(p["z"])]
        except (KeyError, TypeError, ValueError):
            continue
        way[f"{u['name']}_wp_{len(way) + 1:02d}"] = _waypoint(pos, speed)
    if way:
        u["way"] = way
        u["closed_waypoints"] = bool(e.get("routeLoop"))


# km/h of a Free (AI) tank whose top speed the app doesn't know (server._prepare_ai gives the others theirs: at 200 they
# drove through walls, in game 2026-11-26)
FREE_SPEED = 50.0
# the last metres into the zone: at full speed the tanks drove through it and stopped ~100 m past (in game, 2026-11-25);
# a waypoint's speed is the one it is driven to at (30 km/h: 15 m past the centre)
ZONE_SLOW, ZONE_SLOW_SPEED = 60.0, 20.0
ZONE_CHECK = 5.0  # s between two looks of a tank in its zone at who holds the zones
# a corner of the route: driven to at this km/h by how much it turns there (degrees), the last BRAKE metres before it
CORNER_SPEED, BRAKE = ((60.0, 25.0), (30.0, 40.0)), 25.0
# each tank's own spot in a zone, SPOT_RINGS m from its centre: all heading for the centre, they pushed each other and
# went round it for over a minute (in game 2026-12-18); one within SPOT_REACHED m of its spot is there
SPOT_RINGS, SPOT_REACHED = (10.0, 18.0, 26.0), 10.0  # 10: the game's tank demo (demo_tank, unitMoveTo into a zone)
MIN_STEP = 12.0  # m: a route's corner nearer its start is left out (the tank is as good as there)


def _spot(name: str, p: list, mesh=None) -> tuple:
    """(x, z) of the tank `name`'s spot in the zone centred on p: round the centre by its number, on the ground."""
    n = int(re.sub(r"\D", "", name)[-3:] or 0)
    a = n * 2.39996  # the golden angle: neighbours' spots far apart
    for r in (SPOT_RINGS[n % len(SPOT_RINGS)], SPOT_RINGS[0]):
        q = (p[0] + r * math.cos(a), p[2] + r * math.sin(a))
        if not mesh or mesh.on_mesh(*q):
            return q
    return (p[0], p[2])


def _zone_way(name: str, x: float, z: float, p: list, speed: float, mesh=None, spot: tuple | None = None) -> dict:
    """Waypoints from (x, z) into the zone centred on p, to `spot` in it (default its centre): round the buildings by the
    level's navigation mesh (nav), at `speed` but slower into sharp corners, then slowly for its last ZONE_SLOW metres.
    Without a mesh: straight (they go through buildings, in game 2026-12-18)."""
    end = spot or (p[0], p[2])
    line = (mesh.path((x, z), end) if mesh else None) or [(x, z), end]
    if mesh and len(line) > 2:
        line = nav.clear_corners(mesh, line)
        while len(line) > 2 and math.dist(line[1], line[0]) < MIN_STEP and mesh.clear(line[0], line[2]):
            del line[1]  # a corner it is as good as on, with nothing in the way to the next one
    lerp = lambda a, c, f: (a[0] + (c[0] - a[0]) * f, a[1] + (c[1] - a[1]) * f)
    pts = [(line[0], speed)]  # ((x, z), km/h it is driven to at)
    for k in range(1, len(line)):
        a, c = line[k - 1], line[k]
        s = speed
        if k < len(line) - 1:
            t = nav.turn(a, c, line[k + 1])
            s = min(speed, next((v for deg, v in CORNER_SPEED if t >= deg), speed))
        seg = math.dist(a, c)
        if s < speed and seg > 2 * BRAKE:  # full speed most of the way, braking for the corner
            pts.append((lerp(a, c, (seg - BRAKE) / seg), speed))
        pts.append((c, s))
    left = ZONE_SLOW  # slowly into the zone, from ZONE_SLOW m before its centre along the route
    for k in range(len(pts) - 1, 0, -1):
        (a, _), (c, s) = pts[k - 1], pts[k]
        pts[k] = (c, min(s, ZONE_SLOW_SPEED))
        seg = math.dist(a, c)
        if seg >= left:
            if seg > left:  # where it starts slowing down
                pts.insert(k, (lerp(a, c, (seg - left) / seg), s))
            break
        left -= seg
    find = isinstance(mesh, nav.Pathfinder)
    return {f"{name}_wp_{i + 1:02d}": _waypoint([q[0], p[1], q[1]], s, SPOT_REACHED if i == len(pts) - 2 and spot else None, find)
            for i, (q, s) in enumerate(pts[1:])}


def _capture_zones(areas) -> dict:
    """{area name: centre} of the battle map's zones A, B, C (builder)."""
    out = {}
    for n, a in sorted((areas or {}).items()):
        if n.startswith("wtftd_capture_"):
            try:
                out[n] = [float(c) for c in a["tm"][3]]
            except (KeyError, TypeError, ValueError, IndexError):
                continue
    return out


def _to_nearest_zone(m: dict, u: dict, army: int, speed=None, mesh=None, target: list | None = None):
    """A tank left free on a battle map: a route to the nearest capture zone, as custom battles' AI heads for the
    zones. In a user mission a unit without a route or an order stays where it is (issue #29). No zone: nothing.
    speed: km/h picked in the editor, else full speed. Once its zone is its side's, it goes on to the nearest one that
    isn't (_zone_rounds). mesh: the level's navigation mesh, to go round buildings (_zone_way). target: the zone's
    centre it heads for first (apply_edits shares the zones out), else the nearest."""
    zones = _capture_zones(m.get("areas"))
    try:
        x, z = float(u["tm"][3][0]), float(u["tm"][3][2])
        speed = max(1.0, min(float(speed or FREE_SPEED), 3000.0))
    except (KeyError, TypeError, ValueError, IndexError):
        return
    if not zones:
        return
    p = target or min(zones.values(), key=lambda p: (p[0] - x) ** 2 + (p[2] - z) ** 2)
    u["way"] = _zone_way(u["name"], x, z, p, speed, mesh, _spot(u["name"], p, mesh))
    u["closed_waypoints"] = False
    _zone_rounds(m, u["name"], army, zones, speed, mesh)


def _zone_look(name: str, zone: str) -> str:
    """The trigger that looks every ZONE_CHECK s whether the tank `name` is in `zone` and its side holds it."""
    return f"wtftd_{name}_{zone[len('wtftd_capture_'):]}"


def _zone_rounds(m: dict, name: str, army: int, zones: dict, speed: float, mesh=None):
    """What custom battles' AI does once a zone is taken: every ZONE_CHECK s, a tank in a zone its side holds drives to
    the nearest zone its side doesn't hold (unitSetRoute, as the game's columns get theirs), or stays if they hold
    them all. Per zone: a look (in it and ours?), then one trigger per other zone, nearest first (ours? next : go)."""
    triggers = m.setdefault("triggers", {"isCategory": True, "is_enabled": True})
    if len(zones) < 2 or not isinstance(triggers, dict):
        return
    routes = m.setdefault("wayPoints", {})
    held = lambda zone: {"missionIsZoneCaptured": {"target": zone, "army": army}}
    run = lambda t: {"triggerActivate": {"target": t, "activate_type": "checkConidtions", "check_trigger_status": False,
                                         "after_activation": "disable"}}
    looks = {z: _zone_look(name, z) for z in zones}
    for here, p in zones.items():
        others = sorted((n for n in zones if n != here), key=lambda n: math.hypot(zones[n][0] - p[0], zones[n][2] - p[2]))
        base = looks[here]
        steps = [f"{base}_{i + 1}" for i in range(len(others))]
        for i, there in enumerate(others):
            route = f"{base}_to_{there[len('wtftd_capture_'):]}"
            # from its own spot: all from the centre, they met at the route's first corner and went round it (in game)
            sx, sz = _spot(name, p, mesh)
            routes[route] = {"closed_waypoints": False, "isShipSpline": False, "shipTurnRadius": 100.0,
                             "way": _zone_way(route, sx, sz, zones[there], speed, mesh, _spot(name, zones[there], mesh))}
            t = _trigger({"periodicEvent": {"time": 1.0}}, run(steps[i + 1]) if i + 1 < len(steps) else {}, False)
            t["is_enabled"] = False  # run by the look only
            t["conditions"] = held(there)
            # once per stay: given again every look while it was still in the zone, it went back to the route's first
            # point and round (in game 2026-12-18); the other zones' looks wait for it
            t["else_actions"] = {"unitSetRoute": {"object": name, "route": route, "teleportToStart": False,
                                                  "object_var_name": "", "object_var_comp_op": "equal"},
                                 "triggerDisable": {"target": base},
                                 "triggerEnable": {"target": [looks[z] for z in zones if z != here]}}
            triggers[steps[i]] = t
        look = _trigger({"periodicEvent": {"time": ZONE_CHECK}}, run(steps[0]), True)
        look["conditions"] = {"unitWhenInArea": {"math": "2D", "object_type": "isAlive", "object_marking": 0, "check_objects": "any",
                                                 "object": name, "target": here}, **held(here)}
        triggers[base] = look


# a capture zone as the game's tank Domination marks one (templates/tank_templates/dom_template: no airfield voice, its
# circle on the ground through markUnits), neutral at the start, its border on the map (demo_tank), taken by AI tanks too
CAPTURE_ZONE = {"army": 0, "name_for_respawn_base": "", "timeMultiplier": 1.5, "disableZone": False, "canCaptureOnGround": True,
                "playAirfieldSound": False, "canCaptureInAir": False, "canCaptureByGM": True, "onlyPlayersCanCapture": False,
                "useHUDMarkers": True, "showBorderOnMap": True, "markUnitPreset": "tank_decal", "zoneDefenders": {},
                "capture_tags": {"vtol_jet": True, "type_attack_helicopter": True, "type_utility_helicopter": True, "tank": True}}


TICKETS = 10000  # scoreLimit, as demo_tank: the game takes a share of it a minute, so it doesn't make a battle longer
# the map's Ticket loss: the share a side loses a minute while the other holds more zones (gameplay.blk cta
# ctaCaptureZoneDominationPenalty 28: 2000 and 10000 tickets both ran out ~3 min after one side led, in game 2026-11-25);
# none: no loss to deaths either (deathPenaltyMul, as cta missions set it)
# shortcut: slow / vslow barely change when the battle ends (2 zones to 1: 130 s as the game, 117 s very slow, in game
# 2026-11-26), the bar can't be read on 8111
TICKET_LOSS = {"slow": {"ctaCaptureZoneDominationPenalty": 14}, "vslow": {"ctaCaptureZoneDominationPenalty": 7}}
# none: both sides topped up (gameMPChangeScore, as the game's missions give tickets back). With tickets off the battle
# still ended ~120 s after one side held more zones (in game 2026-11-26): a hidden drain, or the game's own rule.
# shortcut: unchecked in game whether this keeps the battle going
REFILL_EVERY, REFILL_PCT = 5.0, 5


BASE_HP = 4000.0  # a base's hp: the game's Air RB missions set 4000 to 25900 (bdt_base_hp) by era


def _base_targets(units: dict) -> list:
    """The bases an air battle map still has: their AI target (builder.build_air_battle_scenarios), not removed."""
    return [u for u in _as_list(units.get("structures")) if isinstance(u, dict) and str(u.get("name", "")).startswith(BASE_PREFIX)
            and u["name"].endswith("_target")]


def apply_bases(m: dict):
    """Air battle maps (issue #35): each base the editor kept (its target still there) made a bombing area with hp, its
    buildings woken up, as the game's Air RB template does (bdt_bases_destroy_template: unitWakeUp of the base's object,
    missionSetBombingArea on its zone). Without it the buildings stayed asleep: no target on the ground (in game 2026-12-18)."""
    units = m.get("units") or {}
    areas = m.get("areas") or {}
    marks, wake = [], []
    for u in _base_targets(units):
        zone = u["name"][:-len("_target")]
        if zone not in areas:
            continue
        marks.append({"army": (u.get("props") or {}).get("army", 2), "target": zone, "hp": BASE_HP, "hpFireMult": 0.1, "fireSpeed": 0.03})
        wake += [b["name"] for b in _as_list(units.get("objectGroups")) if isinstance(b, dict) and str(b.get("name", "")).startswith(zone + "_")]
    if not marks:
        return
    actions = {"unitWakeUp": {"target": wake}} if wake else {}
    actions["missionSetBombingArea"] = marks if len(marks) > 1 else marks[0]
    m.setdefault("triggers", {"isCategory": True, "is_enabled": True})["wtftd_bases"] = _trigger({"initMission": {}}, actions, False)


def apply_capture_zones(m: dict, loss=None):
    """Ground battle maps: A, B, C made capture zones, with tickets, as demo_tank does in a single mission (issue #28),
    each with the game's capture_zone_circle on the ground. loss: the map's Ticket loss (TICKET_LOSS), else the game's."""
    zones = _capture_zones(m.get("areas"))
    triggers = m.setdefault("triggers", {"isCategory": True, "is_enabled": True})
    if not zones or not isinstance(triggers, dict):
        return
    marks = []
    for z, pos in zones.items():
        circle = f"wtftd_cz_circle_{z[len('wtftd_capture_'):]}"
        _append_unit(m.setdefault("units", {}), "objectGroups", {"name": circle, "tm": _yaw_tm(0.0, *pos), "unit_class": "capture_zone_circle",
                                                                 "objLayer": 2, "props": {"army": 0, "active": True}})
        marks.append(dict(CAPTURE_ZONE, target=z, markUnits=circle))
    triggers["wtftd_capture"] = _trigger({"initMission": {}}, {"missionMarkAsCaptureZone": marks if len(marks) > 1 else marks[0]}, False)
    m.setdefault("mission_settings", {}).setdefault("mission", {}).update(
        {"gt_mp_tickets": True, "gt_mp_capture": True, "scoreLimit": TICKETS, "ctaCaptureZoneEqualPenaltyMul": 0.0, "allowEmptyTeams": True,
         **TICKET_LOSS.get(loss if isinstance(loss, str) else "", {})})
    if loss == "none":
        triggers["wtftd_tickets_refill"] = _trigger({"periodicEvent": {"time": REFILL_EVERY}}, {"gameMPChangeScore": [
            {"value": REFILL_PCT, "valueSystem": "percentage", "team": team, "ignoreSingleMissions": False} for team in ("A", "B")]}, True)


def apply_waves(m: dict, waves: dict, edits: dict, stay: list, passive: list, shooting: dict | None = None):
    """Enemies by wave (waves: {number: [unit]}): the first is there at the start, each next one comes when the one
    before is destroyed, the way the game's test flights bring their targets in: delayed units, unitRespawn in a zone
    of their own. waveLoop: after the last one, the first again. shooting: {unit: how it shoots}, set again on coming in."""
    triggers = m.setdefault("triggers", {"isCategory": True, "is_enabled": True})
    if not isinstance(triggers, dict):
        return
    order = sorted(waves)
    loop = bool(edits.get("waveLoop"))
    text = _clean_text(edits.get("waveText"), "Wave {n}")
    for k, n in enumerate(order):
        _append_unit(m["units"], "squad", {"name": f"wtftd_wave_{n}", "tm": copy.deepcopy(waves[n][0]["tm"]),
                                           "props": {"squad_members": [u["name"] for u in waves[n]]}})
        for u in waves[n]:
            if k:
                u["props"]["isDelayed"] = True
            if k or loop:
                area = {"type": "Sphere", "objLayer": 0, "props": {}}
                _place_area(area, u["tm"])
                m.setdefault("areas", {})[f"wtftd_wave_{u['name']}"] = area

    def bring(k: int) -> dict:
        names = [u["name"] for u in waves[order[k]]]
        actions: dict = {"wait": {"time": WAVE_PAUSE}}
        if loop:  # they were destroyed: back to life first
            actions["unitRestore"] = {"target": names, "fullRestore": True, "ressurectIfDead": True, "ammoRestore": True}
        spawns = [{"delay": 0.0, "offset": [0.0, 0.0, 0.0], "object": x, "target": f"wtftd_wave_{x}"} for x in names]
        actions["unitRespawn"] = spawns if len(spawns) > 1 else spawns[0]
        # lost on coming in: the game's scripts set their targets passive again too
        held = [{"object": [x for x in names if x in group], flag: True} for group, flag in ((stay, "cannotMove"), (passive, "cannotShoot"))
                if set(names) & set(group)]
        held += [{"object": [x], **(shooting or {})[x]} for x in names if (shooting or {}).get(x)]
        if held:
            actions["unitSetProperties"] = held if len(held) > 1 else held[0]
        actions["playHint"] = _hint(text.replace("{n}", str(k + 1)))
        return actions

    for k, n in enumerate(order):
        after = k + 1 if k + 1 < len(order) else 0 if loop else None
        if after is None:
            break
        actions = bring(after)
        if after != k and (after + 1 < len(order) or loop):
            actions["triggerEnable"] = {"target": [f"wtftd_wave_{order[after]}_end"]}
        t = _trigger({"periodicEvent": {"time": 2.0}}, actions, after == k)
        t["is_enabled"] = k == 0
        t["conditions"] = {"unitWhenCountMatches": {"object_type": "isAlive", "object_marking": 0, "func": "less", "value": 1,
                                                    "object": f"wtftd_wave_{n}"}}
        triggers[f"wtftd_wave_{n}_end"] = t


def ai_props(e) -> dict:
    """How an AI unit shoots, as the editor sets it (the map's edits.ai or a unit's ai), checked: a share can hold anything."""
    out = {}
    for k, v in e.items() if isinstance(e, dict) else ():
        if k in AI_PROPS and type(v) in (int, float) and math.isfinite(v):
            out[k] = max(AI_PROPS[k][0], min(float(v), AI_PROPS[k][1]))
        elif k == "checkVisibilityTarget" and isinstance(v, bool):
            out[k] = v
    return out


def _ai_units(units: dict, wing: str) -> set:
    """The mission's own units but the player (assets have no crew, squads are names for others)."""
    return {u["name"] for block, e in units.items() if block not in ("squad", "objectGroups")
            for u in _as_list(e) if isinstance(u, dict) and isinstance(u.get("name"), str) and u["name"] != wing}


def _template_names(sid: str | None) -> set:
    """The units the scenario's game templates bring (data/scenarios/<sid>.units.json), as the editor lists them."""
    try:
        tpl = json.loads((DATA / "scenarios" / f"{sid}.units.json").read_text(encoding="utf-8")) if sid else []
    except (OSError, ValueError):
        return set()
    return {u["name"] for u in tpl if isinstance(u, dict) and isinstance(u.get("name"), str)} if isinstance(tpl, list) else set()


def _wave_units(units: dict) -> set:
    return {n for s in _as_list(units.get("squad")) if isinstance(s, dict) and str(s.get("name")).startswith("wtftd_wave_")
            for n in _as_list((s.get("props") or {}).get("squad_members"))}


def apply_edits(m: dict, wing: str, edits: dict, sid: str | None = None, mesh=None):
    """Map editor changes:
    units: {name: {cls, count, attack, behavior, remove, side, x, y, z}}   existing units of the scenario
    add:   [{block, cls, x, y, z, yaw, count, attack, behavior, speed, side, loadout}]   new units
    loadout: {vehicle, preset, ammo, _groups, _unitClass}   an AI unit's weapons / belts (server._prepare_ai)
    player: {x, y, z, yaw}   moves the player's start
    side:     "ally" | "enemy" (default for added units: enemy)
    behavior: "" | "stay" (cannotMove) | "hunt" (unitAttackTarget on the player)
              | "follow" (unitMoveTo following the player: escort) | "route" (route, routeSpeed, routeLoop: _route)
    wave:     1..9 on enemies (apply_waves; waveLoop, waveText at the top of edits)
    attack:   "" | fire_at_will | return_fire | hold_fire (+ cannotShoot)
    mesh: () -> the level's navigation mesh, asked only when Free (AI) tanks have zones to drive to (see build)"""
    units = m.setdefault("units", {})
    stay, hunt, passive, sleep, follow, shoot = [], [], [], [], [], []
    waves: dict = {}
    unit_ai: dict = {}  # {name: how it shoots}, set on that unit in the editor
    _, _, pu = _find_player(units, wing)
    my_army = (pu.get("props") or {}).get("army", 1) if pu else 1
    enemy_army = 2 if my_army == 1 else 1

    def apply(u: dict, e: dict):
        name = u["name"]
        set_vehicle(u, e)
        props = u.setdefault("props", {})
        if isinstance(e.get("skin"), str) and _SKIN.match(e["skin"]):
            props["skin"] = e["skin"]
        if e.get("count"):
            props["count"] = max(1, min(int(e["count"]), 12))
        attack = e.get("attack")
        if attack in ATTACK_TYPES:
            props["attack_type"] = attack
            if attack == "hold_fire":
                passive.append(name)
        if e.get("side") in ("ally", "enemy"):
            props["army"] = my_army if e["side"] == "ally" else enemy_army
        if "x" in e and "z" in e and isinstance(u.get("tm"), list) and len(u["tm"]) == 4:
            try:
                pos = u["tm"][3]
                u["tm"][3] = [float(e["x"]), float(e.get("y", pos[1])), float(e["z"])]
            except (TypeError, ValueError, IndexError):
                pass
        if e.get("yaw") is not None and isinstance(u.get("tm"), list) and len(u["tm"]) == 4:
            try:
                u["tm"] = _yaw_tm(float(e["yaw"]), *(float(c) for c in u["tm"][3]))
            except (TypeError, ValueError):
                pass
        behavior(name, e)
        if ai_props(e.get("ai")):
            unit_ai[name] = ai_props(e["ai"])
        if e.get("behavior") == "route":
            _route(u, e)
        if e.get("wave") in range(1, 10) and props.get("army") != my_army:
            waves.setdefault(int(e["wave"]), []).append(u)

    def behavior(name: str, e: dict):
        b = e.get("behavior")
        if b == "stay":
            stay.append(name)
        elif b == "hunt":
            hunt.append(name)
        elif b == "follow":
            follow.append(name)

    edits_units = edits.get("units") or {}
    own = {u.get("name") for entries in units.values() for u in _as_list(entries) if isinstance(u, dict)}
    for name, e in edits_units.items():
        if name in own or not isinstance(e, dict) or not _CLASS.match(str(name).replace(" ", "_")):
            continue
        if e.get("remove"):  # unit from an imported game template
            sleep.append(name)
            continue
        behavior(name, e)
        if ai_props(e.get("ai")):
            unit_ai[name] = ai_props(e["ai"])
        if e.get("attack") == "hold_fire":
            passive.append(name)
        elif e.get("attack") == "fire_at_will":  # a template unit: made to fire by a start trigger
            shoot.append(name)
    for block in [b for b in OBJECT_BLOCKS if b in units]:  # the scenario's own buildings removed in the editor (an air
        # battle map's bases): out of the mission
        kept = [u for u in _as_list(units[block]) if not (isinstance(u, dict) and isinstance(edits_units.get(u.get("name")), dict)
                                                         and edits_units[u.get("name")].get("remove"))]
        if len(kept) != len(_as_list(units[block])):
            units[block] = kept
    for block, entries in units.items():
        if block not in EDITABLE_BLOCKS:
            continue
        for u in _as_list(entries):
            if not isinstance(u, dict) or u.get("name") == wing:
                continue
            e = edits_units.get(u.get("name"))
            if not isinstance(e, dict):
                continue
            if e.get("remove"):
                sleep.append(u["name"])
                continue
            apply(u, e)

    moved = {n for n, e in edits_units.items() if isinstance(e, dict) and "x" in e and "z" in e and not e.get("remove")}
    if isinstance(edits.get("player"), dict):
        moved.add(wing)
    if moved:  # placed on the map: drop the scenario's teleports at mission start (respawns later are kept)
        for _, t, a in _trigger_actions(m):
            if _is_start_trigger(t):
                _strip_unit_moves(a, moved)

    free = []  # tanks added on "Free (AI)"
    planes = []  # aircraft added on "Free (AI)": (unit, role: fighter / assault / bomber, server._prepare_ai)
    solid = []  # tanks added: the player drove through them (in game, 2026-11-25)
    back: dict = {}  # tanks added with "When destroyed: Comes back at its start": {name: delay}
    for i, a in enumerate((edits.get("add") or [])[:300]):
        if not isinstance(a, dict) or a.get("block") not in EDITABLE_BLOCKS + OBJECT_BLOCKS or not _CLASS.match(str(a.get("cls", ""))):
            continue
        block = a["block"]
        try:
            x, y, z = float(a.get("x", 0)), float(a.get("y", 0)), float(a.get("z", 0))
            yaw = float(a.get("yaw", 0))
        except (TypeError, ValueError):
            continue
        army = my_army if a.get("side") == "ally" else enemy_army
        if block == "objectGroups":  # an asset, as the game's own missions place them: no crew, no orders
            _append_unit(units, block, {"name": f"wtftd_unit_{i + 1:02d}", "tm": _yaw_tm(yaw, x, y, z), "unit_class": a["cls"], "objLayer": 2,
                                        "props": {"army": army, "active": True}})
            continue
        props = copy.deepcopy(UNIT_DEFAULTS.get(block, UNIT_DEFAULTS["tankModels"]))
        props["army"] = army
        props["attack_type"] = "fire_at_will"
        u = {"name": f"wtftd_unit_{i + 1:02d}", "tm": _yaw_tm(yaw, x, y, z), "unit_class": a["cls"], "objLayer": 1,
             "closed_waypoints": False, "isShipSpline": False, "shipTurnRadius": 100.0,
             "weapons": "", "bullets0": "", "bullets1": "", "bullets2": "", "bullets3": "",
             "bulletsCount0": 0, "bulletsCount1": 0, "bulletsCount2": 0, "bulletsCount3": 0,
             "crewSkillK": 0.0, "applyAllMods": False, "props": props, "way": {}}
        if block == "armada":
            try:
                props["speed"] = float(a.get("speed", 400))
            except (TypeError, ValueError):
                props["speed"] = 400.0
        _append_unit(units, block, u)
        apply(u, a)
        if block == "tankModels":
            solid.append(u["name"])
            if a.get("respawn"):
                back[u["name"]] = a["respawn"]
            if not a.get("behavior"):
                free.append((u, a.get("routeSpeed")))
        elif block == "armada" and not a.get("behavior"):
            if a.get("respawn"):
                back[u["name"]] = a["respawn"]
            planes.append((u, a.get("role") if a.get("role") in ("fighter", "assault", "bomber") else "fighter"))

    for name, e in (edits.get("areas") or {}).items():  # zones moved in the editor
        a = (m.get("areas") or {}).get(name)
        try:
            pos = a["tm"][3]
            a["tm"][3] = [float(e["x"]), float(e.get("y", pos[1])), float(e["z"])]
        except (TypeError, KeyError, IndexError, ValueError):
            continue
    # after the zones moved: where they really are. A side's Free tanks share the zones out: each in turn takes the
    # nearest of the zones fewest of its side head for, as a team spreads (all to the nearest, they queued at the same
    # corner, in game 2026-12-18, #32); one alone still takes the nearest
    zones = list(_capture_zones(m.get("areas")).values())
    mesh = mesh() if mesh and free and zones else None
    loads: dict = {}  # {army: [tanks heading for each zone]}
    for u, speed in free:
        army = u["props"]["army"]
        load = loads.setdefault(army, [0] * len(zones))
        target = None
        if zones:
            x, z = float(u["tm"][3][0]), float(u["tm"][3][2])
            i = min((i for i in range(len(zones)) if load[i] == min(load)), key=lambda i: (zones[i][0] - x) ** 2 + (zones[i][2] - z) ** 2)
            load[i] += 1
            target = zones[i]
        _to_nearest_zone(m, u, army, speed, mesh, target)
    fighters: dict = {}  # {army: Free (AI) tanks} on a map with zones, to fight each other
    if _capture_zones(m.get("areas")):
        for u, _ in free:
            fighters.setdefault(u["props"]["army"], []).append(u["name"])
    player = edits.get("player")
    if isinstance(player, dict):
        _strip_airfield_spawn(m.get("triggers"), wing)  # the start was placed on the map: no runway spawn
        if pu:
            try:
                pu["tm"] = _yaw_tm(float(player.get("yaw", 0)), float(player["x"]), float(player["y"]), float(player["z"]))
            except (KeyError, TypeError, ValueError):
                pass
            else:
                _hold_start(m, wing, pu["tm"], player, zone_info(sid) if sid else None)

    # how they shoot: the map's setting on every AI unit (its own, added, the templates'), a unit's own over it
    shooting = {n: ai_props(edits.get("ai")) for n in _ai_units(units, wing) | _template_names(sid)} if ai_props(edits.get("ai")) else {}
    for name, p in unit_ai.items():
        shooting[name] = {**shooting.get(name, {}), **p}
    for name in sleep:
        shooting.pop(name, None)
    if waves:
        apply_waves(m, waves, edits, stay, passive, shooting)
    actions: dict = {}
    if sleep:
        actions["unitPutToSleep"] = {"target": sleep}
    props_actions = []
    if stay:
        props_actions.append({"object": stay, "cannotMove": True})
    if passive:
        props_actions.append({"object": passive, "cannotShoot": True})
    if solid:  # collisions on (the player drove through them); stuck, they no longer drive through walls (a stuck AI
        # ignores obstacles, they went through unbreakable walls in game 2026-11-26) and they test buildings on their way,
        # both as the game's missions set them on units of theirs. shortcut: the last two unchecked in game
        props_actions.append({"object": solid, **SOLID})
    same: dict = {}  # units sharing a setting: one action
    for name in sorted(shooting):
        same.setdefault(json.dumps(shooting[name], sort_keys=True), []).append(name)
    props_actions += [{"object": names, **json.loads(k)} for k, names in same.items()]
    if props_actions:
        actions["unitSetProperties"] = props_actions if len(props_actions) > 1 else props_actions[0]
    if follow:
        actions["unitMoveTo"] = {"target": wing, "follow_target": True, "object": follow, "shouldKeepFormation": False,
                                 "teleportHeightType": "absolute", "useUnitHeightForTele": True, "teleportHeightValue": 0.0,
                                 "horizontalDirectionForTeleport": True, "object_marking": 0, "target_marking": 0,
                                 "waypointReachedDist": 10.0, "recalculatePathDist": -1.0, "follow_radius": 60.0,
                                 "follow_offset": [-60.0, 0.0, 40.0]}
    triggers = m.setdefault("triggers", {"isCategory": True, "is_enabled": True}) if actions or shoot or hunt else None
    if actions and isinstance(triggers, dict):
        triggers["wtftd_editor"] = _trigger({"initMission": {}}, actions, False)
    if shoot and isinstance(triggers, dict):
        # template units made to attack: the templates' scripts set their targets passive again when they
        # (re)spawn them (cannotShoot), so this holds every 3 s
        triggers["wtftd_attack"] = _trigger({"periodicEvent": {"time": 3.0}}, {"unitSetProperties": {
            "object": shoot, "attack_type": "fire_at_will", "cannotShoot": False}}, True)
    if hunt and isinstance(triggers, dict):
        # units hunting you: the order is given again every 10 s. At start you may not be there yet (test flights: the
        # templates' scripts spawn you a moment later, the order is lost), template units come in later on a route
        # of their own (aircraft on it engage no one)
        attacks = [{"playerAttracted": True, "object": n, "target": wing, "fireRandom": False} for n in hunt]
        triggers["wtftd_hunt"] = _trigger({"periodicEvent": {"time": 10.0}},
                                          {"unitAttackTarget": attacks if len(attacks) > 1 else attacks[0]}, True)
    if solid:  # sent again every SOLID_EVERY s: something in the battle undoes them (in game 2026-11-26, after the AI
        # came back and fought, the player drove through them and they through unbreakable walls again)
        m.setdefault("triggers", {"isCategory": True, "is_enabled": True})["wtftd_solid"] = _trigger(
            {"periodicEvent": {"time": SOLID_EVERY}}, {"unitSetProperties": {"object": solid, **SOLID}}, True)
    if len(fighters) > 1:
        _fight(m, m.setdefault("triggers", {"isCategory": True, "is_enabled": True}), wing, fighters, my_army)
    if planes:
        _air_fight(m, m.setdefault("triggers", {"isCategory": True, "is_enabled": True}), wing, planes, my_army, sleep)
    in_waves = {u["name"] for us in waves.values() for u in us}  # a wave brings its units itself
    back = {n: d for n, d in back.items() if n not in in_waves}
    if back:  # after wtftd_editor: what it sets on them is sent again when they come back
        _back_home(m, m.setdefault("triggers", {"isCategory": True, "is_enabled": True}), back)


def _test_flight_spawn(m: dict) -> tuple[dict, str] | None:
    """Test flights (the game's test_flight_template): (mission settings, base name of the air start zone)."""
    mission = (m.get("mission_settings") or {}).get("mission") or {}
    try:
        base = f"spawn_area0{int(mission['air_spawn_point'])}"
    except (KeyError, TypeError, ValueError):
        return None
    return (mission, base) if base in (m.get("areas") or {}) else None


def _place_area(a: dict, tm: list):
    """Puts an area at tm (position and heading), keeping the size of each of its axes."""
    try:
        old = a["tm"]
        sx, sy, sz = (math.hypot(*(float(c) for c in old[k])) or 10.0 for k in range(3))
    except (KeyError, TypeError, ValueError, IndexError):
        sx = sy = sz = 10.0
    a["tm"] = [[c * sx for c in tm[0]], [0.0, sy, 0.0], [c * sz for c in tm[2]], list(tm[3])]


def _move_air_spawn(m: dict, tm: list) -> bool:
    """Test flights: the player spawns in the air in zone "spawn_area0" + the mission's air_spawn_point
    (+ "_high" / "_low" / "_heli" variants), unless the mission asks for an airfield / carrier / water
    start. Asks for an air start and puts that zone (all its variants) at the start set in the editor,
    turned the same way: the game spawns the player right there, after a crash too (checked in game
    2026-10-09). False when the mission doesn't work that way."""
    tf = _test_flight_spawn(m)
    if not tf:
        return False
    mission, base = tf
    areas = m["areas"]
    for flag in ("is_airfield_spawn", "is_ship_spawn", "is_water_spawn"):
        if flag in mission:
            mission[flag] = False
    for n in [n for n in areas if n == base or n.startswith(base + "_")]:
        _place_area(areas[n], tm)
    return True


def _ground_airfield(m: dict, wing: str, tm: list) -> bool:
    """Test flights, ground start: the template spawns the player on the runway its variable airfield_spawn
    names (spawnOnAirfield, after a crash too). A runway of WTFTD's own (addAirfield, as the template
    itself does for seaplanes) at the start set in the editor, heading its way, and that variable kept on
    it: the game parks the player right there."""
    tf = _test_flight_spawn(m)
    if not tf:
        return False
    triggers = m.setdefault("triggers", {"isCategory": True, "is_enabled": True})
    if not isinstance(triggers, dict):
        return False
    mission, _ = tf
    mission["is_airfield_spawn"] = True
    mission["is_ship_spawn"] = False
    mission["is_water_spawn"] = False
    x, y, z = tm[3]
    fx, fz = float(tm[0][0]), float(tm[0][2])
    areas = m.setdefault("areas", {})
    for name, pos in (("wtftd_runway", [x, y, z]), ("wtftd_runway_end", [x + fx * 600.0, y, z + fz * 600.0]),
                      ("wtftd_runway_spawn", [x, y, z])):
        areas[name] = {"type": "Point", "tm": [list(tm[0]), [0.0, 1.0, 0.0], list(tm[2]), pos], "objLayer": 0, "props": {}}
    _, _, pu = _find_player(m.get("units") or {}, wing)
    army = ((pu or {}).get("props") or {}).get("army", 1)
    triggers["wtftd_runway"] = _trigger({"initMission": {}}, {"addAirfield": {
        "runwayStart": "wtftd_runway", "runwayEnd": "wtftd_runway_end", "runwayWidth": 50.0, "army": army,
        "spawnPoint": "wtftd_runway_spawn", "visibleOnHud": True}}, False)
    # the template picks its runway over its first ticks (rank, seaplane, helicopter): ours wins every time
    triggers["wtftd_runway_use"] = _trigger({"periodicEvent": {"time": 0.01}}, {"varSetString": [
        {"value": "wtftd_runway", "var": "airfield_spawn"},
        {"value": "wtftd_runway_spawn", "var": "airfield_spawn_reload"}]}, True)
    triggers["wtftd_runway_use"]["conditions"] = {
        "varCompareString": {"var_value": "airfield_spawn", "value": "wtftd_runway", "comparasion_func": "notEqual"}}
    return True


def _move_player_zones(m: dict, tm: list, info: dict) -> bool:
    """Zones the scenario's scripts respawn / teleport the player into (after a crash: tank test drives'
    spawn01): put at the start set in the editor. Only when no other unit uses them."""
    areas = m.get("areas") or {}
    zones = [z for z in info.get("player") or [] if z in areas]
    if not zones or info.get("playerOther") or any((info.get("spawns") or {}).get(z) for z in zones):
        return False
    for z in zones:
        _place_area(areas[z], tm)
    return True


def _hold_start(m: dict, wing: str, tm: list, player: dict, info: dict | None = None):
    """The game templates a scenario imports may respawn the player in a zone of their own (test flights:
    @player -> @air_spawn as the mission starts, tank test drives: spawn01 after a crash). Their own zones /
    runway are moved to the start set in the editor when WTFTD knows them (no jump); else a WTFTD zone and a
    respawn into it once their scripts have run (1 s in, and after a crash). An air start gets its speed."""
    if not m.get("imports"):
        return  # nothing else places the player: the unit's own position is the start
    x, y, z = tm[3]
    air = player.get("mode") == "air"
    actions = {}
    if air and _move_air_spawn(m, tm):
        pass  # the scenario itself now spawns the player there: only the speed is left to set
    elif player.get("mode") == "ground" and _ground_airfield(m, wing, tm):
        return  # parked on WTFTD's runway by the template itself
    elif info is not None and _move_player_zones(m, tm, info):
        pass
    elif info is not None and not info.get("player") and not info.get("playerOther"):
        return  # the templates never move the player
    else:
        m.setdefault("areas", {})["wtftd_start"] = {
            "type": "Sphere", "tm": [[c * 10.0 for c in tm[0]], [0.0, 10.0, 0.0], [c * 10.0 for c in tm[2]], [x, y, z]],
            "objLayer": 0, "props": {}}
        actions["unitRespawn"] = {"delay": 0.0, "offset": [0.0, 0.0, 0.0], "object": wing, "target": "wtftd_start",
                                  "resetFormation": True}
    if air:
        try:
            speed = max(0.0, min(float(player.get("speed") or 450), 3000.0))
        except (TypeError, ValueError):
            speed = 450.0
        actions["unitSetProperties"] = {"object": wing, "speed": speed}
    triggers = m.setdefault("triggers", {"isCategory": True, "is_enabled": True})
    if not isinstance(triggers, dict) or not actions:
        return
    triggers["wtftd_start"] = _trigger({"periodicEvent": {"time": 1.0}}, actions, False)
    # after a crash the scripts respawn the player in their zone again: once back alive (and placed by them,
    # 1 s), back to the WTFTD start
    if isinstance(m.setdefault("variables", {}), dict):
        m["variables"]["wtftd_dead"] = False
    triggers["wtftd_start_killed"] = _trigger(
        {"periodicEvent": {"time": 0.5}}, {"varSetBool": {"value": True, "var": "wtftd_dead"}}, True)
    triggers["wtftd_start_killed"]["conditions"] = {"playersWhenStatus": {"players": "isKilled", "check_players": "any"}}
    triggers["wtftd_start_back"] = _trigger(
        {"periodicEvent": {"time": 0.5}}, {"varSetBool": {"value": False, "var": "wtftd_dead"}, "wait": {"time": 1.0}, **actions}, True)
    triggers["wtftd_start_back"]["conditions"] = {
        "playersWhenStatus": {"players": "isAlive", "check_players": "any"},
        "varCompareBool": {"var_value": "wtftd_dead", "value": True, "comparasion_func": "equal"}}


def _trigger(event: dict, actions: dict, repeat: bool) -> dict:
    return {
        "is_enabled": True, "comments": "WTFTD",
        "props": {"actionsType": "PERFORM_ONE_BY_ONE", "conditionsType": "ALL", "enableAfterComplete": repeat},
        "events": event, "conditions": {}, "actions": actions, "else_actions": {},
    }


def _enemy_units(units: dict) -> list[str]:
    names = []
    for block, entries in units.items():
        if block == "squad":
            continue
        for u in _as_list(entries):
            if isinstance(u, dict) and (u.get("props") or {}).get("army") == 2 and u.get("name"):
                names.append(u["name"])
    return names


def make_hostile(m: dict, edits: dict) -> list[str]:
    """"Targets shoot": the scenario's enemies set to hold fire (the test-drive targets) fire at will,
    except units whose fire setting was chosen in the map editor. Returns the units changed."""
    chosen = {n for n, e in (edits.get("units") or {}).items() if isinstance(e, dict) and e.get("attack")}
    changed = []
    for block, entries in (m.get("units") or {}).items():
        if block not in EDITABLE_BLOCKS:
            continue
        for u in _as_list(entries):
            if not isinstance(u, dict) or u.get("name") in chosen:
                continue
            props = u.get("props")
            if isinstance(props, dict) and props.get("army") == 2 and props.get("attack_type") in ("hold_fire", "dont_aim"):
                props["attack_type"] = "fire_at_will"
                changed.append(u["name"])
    return changed


def apply_cheats(m: dict, wing: str, ch: dict, air: bool = False):
    """Game-rule options, built only from actions the official missions use, and stacked so
    that one working mechanism is enough:
      immortal    unitSetProperties isImmortal (re-applied every 1 s); no invulnerabilityTimer any more: that is
                  the spawn protection, and AI aircraft leave a protected player alone (checked in game 2026-10-09)
                  + unitRestore full repair / resurrect every 1 s as a fallback (not for aircraft /
                  helicopters: the repair restarts the engines, the MiG-29SMT's never got going; checked
                  in game 2026-10-08. Custom aircraft also get raised hit points.)
      infAmmo     mission isLimitedAmmo:no + unitRestore ammoRestore every 1 s (not a SAM battery's launchers, units of
                  their own: supportPlanesRestore on the radar doesn't refill them either, checked in game 2026-11-01)
      noReload    unitForceRearmSpeed x1000 + ammo restore every 1 s (+ gun shotFreq in custom vehicles)
      infFuel     mission isLimitedFuel:no
      repairEvery unitRestore full repair every N s
      passiveEnemies / ghost  unitSetProperties cannotShoot / ignoreCollisions
      hostileEnemies  enemies on hold fire set to fire at will (make_hostile) + cannotShoot:no
    A hint shows the active options when the mission starts, to confirm the triggers run."""
    mission = m["mission_settings"]["mission"]
    if ch.get("infAmmo"):
        mission["isLimitedAmmo"] = False
    if ch.get("infFuel"):
        mission["isLimitedFuel"] = False

    keys = bool(ch.get("hotkeys"))  # invulnerable / no reload switched by keys: kept on by apply_hotkeys' triggers
    props = {"object": wing}
    if ch.get("immortal") and not keys:
        props["isImmortal"] = True
    if ch.get("ghost"):
        props["ignoreCollisions"] = True

    active = [label for key, label in (("immortal", "invulnerable"), ("infAmmo", "unlimited ammo"), ("noReload", "no reload"),
                                       ("infFuel", "unlimited fuel"), ("passiveEnemies", "passive targets"), ("hostileEnemies", "targets shoot"),
                                       ("ghost", "no collisions"), ("noOverload", "unbreakable airframe"),
                                       ("superMobility", "super mobility")) if ch.get(key)]
    every = float(ch.get("repairEvery") or 0)
    if every > 0:
        active.append(f"repair every {int(every)} s")

    init: dict = {}
    if len(props) > 1:
        init["unitSetProperties"] = [dict(props)]
    if ch.get("noReload") or float(ch.get("rearmSpeed") or 0) > 0:
        rearm = 1000.0 if ch.get("noReload") else float(ch.get("rearmSpeed"))
        init["unitForceRearmSpeed"] = {"rearmSpeedK": min(rearm, 1000.0), "target": wing}
    if ch.get("passiveEnemies"):
        enemies = _enemy_units(m.get("units") or {})
        if enemies:
            init.setdefault("unitSetProperties", []).append({"object": enemies, "cannotShoot": True})
    elif ch.get("_hostile"):  # undo a cannotShoot the scenario may set on them
        init.setdefault("unitSetProperties", []).append({"object": ch["_hostile"], "cannotShoot": False})
    if "unitSetProperties" in init and len(init["unitSetProperties"]) == 1:
        init["unitSetProperties"] = init["unitSetProperties"][0]
    if active:
        init["playHint"] = {"hintType": "standard", "name": "WTFTD cheats: " + ", ".join(active), "action": "show",
                            "shouldFadeOut": True, "time": 8.0, "priority": 0, "isOverFade": False, "target_marking": 0,
                            "object_var_name": "", "object_var_comp_op": "equal", "object_var_value": 0, "team": "Both"}

    triggers = m.setdefault("triggers", {"isCategory": True, "is_enabled": True})
    if not isinstance(triggers, dict):
        return
    if init:
        triggers["wtftd_rules_init"] = _trigger({"initMission": {}}, init, False)

    # every second: keep the player immortal / topped up
    fast: dict = {}
    restore = {}
    if ch.get("immortal") and not air and not keys:
        restore.update({"fullRestore": True, "ressurectIfDead": True, "partRestore": True})
    if ch.get("infAmmo") or ch.get("noReload") and not keys:
        restore["ammoRestore"] = True
    if restore:
        fast["unitRestore"] = {"target": wing, "fullRestore": restore.get("fullRestore", False),
                               "ressurectIfDead": restore.get("ressurectIfDead", False), **restore}
    if len(props) > 1:
        fast["unitSetProperties"] = dict(props)  # re-apply after the scenario respawns the player
    if fast:
        triggers["wtftd_rules_fast"] = _trigger({"periodicEvent": {"time": 1.0}}, fast, True)

    if every > 0 and not ch.get("immortal"):
        repair = {"unitRestore": {"target": wing, "fullRestore": True, "ammoRestore": True, "ressurectIfDead": False}}
        triggers["wtftd_rules_repair"] = _trigger({"periodicEvent": {"time": max(1.0, every)}}, repair, True)


# ---------------------------------------------------------------------------- in-mission keys
# The game's "Quick radio message #n" controls (ID_FAST_VOICE_MESSAGE_n, set in the game's controls) are read by
# the mission's triggers (playerShortcutPressed, as the game's own tutorials read keys). A key either runs an
# action (repair, targets back, back to the start) or switches an option: the key's trigger asks a second,
# disabled one to check its conditions (triggerActivate), which turns the option on (actions) or off
# (else_actions) by a mission variable; while an option is on, a third trigger keeps it applied.
HOTKEYS = {"immortal": 1, "reload": 2, "passive": 3, "repair": 4, "targets": 5, "start": 6, "restart": 7, "help": 9}
HOTKEY_TEXTS = {  # English fallback; the app sends them in the player's language
    "on": "{what}: on", "off": "{what}: off",
    "immortal": "Invulnerable", "reload": "No reload", "passive": "Passive targets", "repair": "Repaired",
    "targets": "Targets back", "start": "Back to the start",
    "help": "WTFTD keys (Quick radio messages): #1 invulnerable · #2 no reload · #3 passive targets · #4 repair · "
            "#5 targets back · #6 back to the start · #9 this help",
    "intro": "WTFTD keys: Quick radio message #9 shows them",
}
TARGETS_BACK_EVERY = 20.0  # s, "Targets come back"


def _key_cond(name: str) -> dict:
    return {"playerShortcutPressed": {"control": f"ID_FAST_VOICE_MESSAGE_{HOTKEYS[name]}"}}


def _hint(text: str, time: float = 4.0) -> dict:
    return {"hintType": "standard", "name": text, "action": "show", "shouldFadeOut": True, "time": time,
            "priority": 0, "isOverFade": False, "target_marking": 0, "object_var_name": "",
            "object_var_comp_op": "equal", "object_var_value": 0, "team": "Both"}


def _clean_text(s, default: str) -> str:
    s = " ".join(str(s or "").replace('"', "'").split())[:300]
    return s or default


FIGHT_EVERY = 10.0  # s between two attack orders
# added tanks: collide with the player, don't drive through walls when stuck, test buildings on their way (lost during the
# battle: they drove through unbreakable walls without a crash, in game 2026-11-26), and crush what they bump into (with
# movementTraceRI alone they kept clear of fences too), as the game's Reichstag mission sets its city tanks
SOLID = {"ignoreCollisions": False, "ignoresObstaclesAfterTime": False, "movementTraceRI": True, "destroyRIByCollision": True}
SOLID_EVERY = 3.0


def _fight(m: dict, triggers: dict, wing: str, fighters: dict, my_army: int):
    """Free (AI) tanks of both sides on a battle map attack each other: AI ground units left other AI alone (in game
    2026-11-26); the game's solo missions order them to (singlemissions/moscow/ussr_moscow_the_last_stand: unitAttackTarget
    squad on squad, fireRandom). Each side's target is a squad of the other side's tanks, the player with the allies so
    that enemies don't leave them alone. Given again every FIGHT_EVERY s: a tank coming back has lost it.
    shortcut: whether the order pulls them off their zone routes is unchecked in game"""
    units = m["units"]
    where = {u.get("name"): u for e in units.values() for u in _as_list(e) if isinstance(u, dict)}
    sides = {}
    for army, names in fighters.items():
        sides[army] = f"wtftd_side_{army}"
        _append_unit(units, "squad", {"name": sides[army], "tm": copy.deepcopy(where[names[0]]["tm"]),
                                      "props": {"squad_members": names + ([wing] if army == my_army and wing in where else [])}})
    orders = [{"playerAttracted": False, "object": names, "target": sides[other], "fireRandom": True}
              for army, names in fighters.items() for other in sides if other != army]
    triggers["wtftd_fight"] = _trigger({"periodicEvent": {"time": FIGHT_EVERY}}, {"unitAttackTarget": orders}, True)


AIR_FIGHT_EVERY = 30.0  # s between two orders to Free (AI) fighters: each one picks a target again
STRIKE_EVERY = 120.0  # s between two orders to Free (AI) bombers: given again mid-run, a bomber may drop its target


def _air_fight(m: dict, triggers: dict, wing: str, planes: list, my_army: int, asleep: list):
    """Free (AI) aircraft (issue #35): every side's planes, and you with your side, make a squad the other side's
    fighters attack (unitAttackTarget squad on squad, as _fight); bombers and attack aircraft go for the other side's
    bases on an air battle map (a squad of their hidden targets, builder.build_air_battle_scenarios), bombs only for bombers,
    as the game's PvE missions send their bombers (unitAttackTarget weaponType bombs on a squad of ground targets).
    No enemy bases: they fight as fighters. shortcut: how the game's AI flies these orders is unchecked in game"""
    units = m["units"]
    where = {u.get("name"): u for e in units.values() for u in _as_list(e) if isinstance(u, dict)}
    members: dict = {}
    for u, _ in planes:
        members.setdefault(u["props"]["army"], []).append(u["name"])
    if wing in where:
        members.setdefault(my_army, []).append(wing)
    sides = {}
    for army, names in members.items():
        sides[army] = f"wtftd_air_side_{army}"
        _append_unit(units, "squad", {"name": sides[army], "tm": copy.deepcopy(where[names[0]]["tm"]), "props": {"squad_members": names}})
    bases: dict = {}  # {army: its bases' AI targets}
    for u in _base_targets(units):
        if u["name"] not in asleep:
            bases.setdefault((u.get("props") or {}).get("army"), []).append(u["name"])
    targets = {}
    for army, names in bases.items():
        targets[army] = f"wtftd_bases_{army}"
        _append_unit(units, "squad", {"name": targets[army], "tm": copy.deepcopy(where[names[0]]["tm"]), "props": {"squad_members": names}})
    fight, strike = [], []
    for army in members:
        foe = next((a for a in sides if a != army), None)
        mine = [(u["name"], role) for u, role in planes if u["props"]["army"] == army]
        hit = targets.get(3 - army if army in (1, 2) else None)
        for weapon, names in (("bombs", [n for n, r in mine if r == "bomber"]), ("", [n for n, r in mine if r == "assault"])):
            if names and hit:
                strike.append({"playerAttracted": False, "object": names, "target": hit, "fireRandom": True, **({"weaponType": weapon} if weapon else {})})
        air = [n for n, r in mine if r == "fighter" or not hit]
        if air and foe:
            fight.append({"playerAttracted": False, "object": air, "target": sides[foe], "fireRandom": True})
    if fight:
        triggers["wtftd_air_fight"] = _trigger({"periodicEvent": {"time": AIR_FIGHT_EVERY}}, {"unitAttackTarget": fight if len(fight) > 1 else fight[0]}, True)
        triggers["wtftd_air_fight_start"] = _trigger({"initMission": {}}, {"wait": {"time": 2.0}, "unitAttackTarget": fight if len(fight) > 1 else fight[0]}, False)
    if strike:
        triggers["wtftd_strike"] = _trigger({"periodicEvent": {"time": STRIKE_EVERY}}, {"unitAttackTarget": strike if len(strike) > 1 else strike[0]}, True)
        triggers["wtftd_strike_start"] = _trigger({"initMission": {}}, {"wait": {"time": 2.0}, "unitAttackTarget": strike if len(strike) > 1 else strike[0]}, False)


def _back_home(m: dict, triggers: dict, delays: dict):
    """Tanks added in the editor coming back at their start (issue #31): {name: s} from their "When destroyed" setting, or
    TARGETS_BACK_EVERY for the enemies "Targets come back" brings back. That long after their unit is destroyed
    they come back at their start, the way waves come in (unitRestore, then unitRespawn in a zone of their own), with the
    properties the editor gave them sent again (solid, how they shoot). Not repaired on the spot while alive. The game
    doesn't drive a respawned unit's own route again (in game 2026-11-26): a copy of it (route wtftd_homeway_<unit>, not
    the area's name) is given back 1 s later (wtftd_home_<unit>_go: wait, unitSetRoute), as its missions give an order
    after a wait following unitRespawn."""
    units = {u.get("name"): u for blk in ("tankModels", "armada") for u in _as_list((m.get("units") or {}).get(blk)) if isinstance(u, dict)}
    given = (((triggers.get("wtftd_editor") or {}).get("actions") or {}).get("unitSetProperties"))
    for name, delay in delays.items():
        try:
            delay = max(1.0, min(float(delay), 3600.0))
        except (TypeError, ValueError):
            delay = TARGETS_BACK_EVERY
        area = {"type": "Sphere", "objLayer": 0, "props": {}}
        _place_area(area, units[name]["tm"])
        m.setdefault("areas", {})[f"wtftd_home_{name}"] = area
        actions = {"wait": {"time": delay},
                   "unitRestore": {"target": [name], "fullRestore": True, "ressurectIfDead": True, "ammoRestore": True},
                   "unitRespawn": {"delay": 0.0, "offset": [0.0, 0.0, 0.0], "object": name, "target": f"wtftd_home_{name}"}}
        again = [{**p, "object": [name]} for p in _as_list(given) if isinstance(p, dict) and name in _as_list(p.get("object"))]
        if again:
            actions["unitSetProperties"] = again if len(again) > 1 else again[0]
        way = units[name].get("way")
        if isinstance(way, dict) and way:  # its route: to the zones (Free AI) or the one drawn in the editor
            route = f"wtftd_homeway_{name}"
            m.setdefault("wayPoints", {})[route] = {
                "closed_waypoints": bool(units[name].get("closed_waypoints")), "isShipSpline": False, "shipTurnRadius": 100.0,
                "way": {f"{route}_wp_{i + 1:02d}": copy.deepcopy(w) for i, w in enumerate(way.values())}}
            go = _trigger({"periodicEvent": {"time": 1.0}}, {"wait": {"time": 1.0}, "unitSetRoute": {
                "object": name, "route": route, "teleportToStart": False, "object_var_name": "", "object_var_comp_op": "equal"}}, False)
            looks = [_zone_look(name, z) for z in _capture_zones(m.get("areas")) if _zone_look(name, z) in triggers]
            if looks:  # a Free (AI) tank: the zones it left are looked at again
                go["actions"]["triggerEnable"] = {"target": looks}
            go["is_enabled"] = False  # run by the respawn only
            triggers[f"wtftd_home_{name}_go"] = go
            actions["triggerActivate"] = {"target": f"wtftd_home_{name}_go", "activate_type": "checkConidtions", "check_trigger_status": False,
                                          "after_activation": "disable"}
        t = _trigger({"periodicEvent": {"time": 2.0}}, actions, True)
        t["conditions"] = {"unitWhenCountMatches": {"object_type": "isAlive", "object_marking": 0, "func": "less", "value": 1,
                                                    "object": name}}
        triggers[f"wtftd_home_{name}"] = t


def apply_hotkeys(m: dict, wing: str, ch: dict, air: bool, texts: dict | None, start_tm: list | None):
    """In-mission keys (cheat "hotkeys") and "Targets come back" (cheat "targetsBack"): see HOTKEYS."""
    triggers = m.setdefault("triggers", {"isCategory": True, "is_enabled": True})
    variables = m.setdefault("variables", {})
    if not isinstance(triggers, dict) or not isinstance(variables, dict):
        return
    enemies = _enemy_units(m.get("units") or {})
    waves = _wave_units(m.get("units") or {})
    revive = [n for n in enemies if n not in waves]  # a wave only ends with its units destroyed, the next ones wait for that
    if ch.get("targetsBack"):
        added = {u.get("name") for u in _as_list((m.get("units") or {}).get("tankModels")) if isinstance(u, dict)
                 and str(u.get("name", "")).startswith("wtftd_unit_")}
        home = [n for n in revive if n in added]
        in_place = [n for n in revive if n not in added]
        if in_place:
            triggers["wtftd_targets_back"] = _trigger({"periodicEvent": {"time": TARGETS_BACK_EVERY}}, {"unitRestore": {
                "target": in_place, "fullRestore": True, "ressurectIfDead": True, "ammoRestore": True}}, True)
        _back_home(m, triggers, {n: TARGETS_BACK_EVERY for n in home if f"wtftd_home_{n}" not in triggers})
    if not ch.get("hotkeys"):
        return
    tx = {k: _clean_text((texts or {}).get(k), v) for k, v in HOTKEY_TEXTS.items()}
    on = lambda what: tx["on"].replace("{what}", tx[what])  # noqa: E731
    off = lambda what: tx["off"].replace("{what}", tx[what])  # noqa: E731

    def toggle(name: str, initial: bool, on_actions: dict, off_actions: dict, hold: dict | None = None):
        var = f"wtftd_hk_{name}"
        variables[var] = initial
        triggers[f"wtftd_key_{name}"] = _trigger({"periodicEvent": {"time": 0.1}}, {
            "wait": {"time": 0.3},
            "triggerActivate": {"target": f"wtftd_key_{name}_switch", "activate_type": "checkConidtions",
                                "check_trigger_status": False, "after_activation": "doNotChange"}}, True)
        triggers[f"wtftd_key_{name}"]["conditions"] = _key_cond(name)
        sw = _trigger({"periodicEvent": {"time": 1.0}}, {"varSetBool": {"value": True, "var": var}, **on_actions,
                                                         "playHint": _hint(on(name))}, False)
        sw["is_enabled"] = False
        sw["conditions"] = {"varCompareBool": {"var_value": var, "value": False, "comparasion_func": "equal"}}
        sw["else_actions"] = {"varSetBool": {"value": False, "var": var}, **off_actions, "playHint": _hint(off(name))}
        triggers[f"wtftd_key_{name}_switch"] = sw
        if hold:
            h = _trigger({"periodicEvent": {"time": 1.0}}, hold, True)
            h["conditions"] = {"varCompareBool": {"var_value": var, "value": True, "comparasion_func": "equal"}}
            triggers[f"wtftd_key_{name}_hold"] = h

    def action(name: str, actions: dict):
        t = _trigger({"periodicEvent": {"time": 0.1}}, {**actions, "playHint": _hint(tx[name]), "wait": {"time": 1.0}}, True)
        t["conditions"] = _key_cond(name)
        triggers[f"wtftd_key_{name}"] = t

    restore = {"target": wing, "fullRestore": True, "ressurectIfDead": True, "partRestore": True, "ammoRestore": True}
    immortal_hold = {"unitSetProperties": {"object": wing, "isImmortal": True}}
    if not air:  # aircraft: a full repair restarts the engines (apply_cheats)
        immortal_hold["unitRestore"] = dict(restore)
    toggle("immortal", bool(ch.get("immortal")), {"unitSetProperties": {"object": wing, "isImmortal": True}},
           {"unitSetProperties": {"object": wing, "isImmortal": False}}, immortal_hold)
    toggle("reload", bool(ch.get("noReload")), {"unitForceRearmSpeed": {"rearmSpeedK": 1000.0, "target": wing}},
           {"unitForceRearmSpeed": {"rearmSpeedK": 1.0, "target": wing}},
           {"unitRestore": {"target": wing, "fullRestore": False, "ressurectIfDead": False, "ammoRestore": True}})
    if enemies:
        toggle("passive", bool(ch.get("passiveEnemies")), {"unitSetProperties": {"object": enemies, "cannotShoot": True}},
               {"unitSetProperties": {"object": enemies, "cannotShoot": False}})
        if revive:
            action("targets", {"unitRestore": {"target": revive, "fullRestore": True, "ressurectIfDead": True, "ammoRestore": True}})
    action("repair", {"unitRestore": restore})
    if start_tm:
        m.setdefault("areas", {})["wtftd_key_start"] = {
            "type": "Sphere", "tm": [[c * 5.0 for c in start_tm[0]], [0.0, 5.0, 0.0], [c * 5.0 for c in start_tm[2]], list(start_tm[3])],
            "objLayer": 0, "props": {}}
        back = {"unitRespawn": {"delay": 0.0, "offset": [0.0, 0.0, 0.0], "object": wing, "target": "wtftd_key_start",
                                "resetFormation": True}}
        _, _, pu = _find_player(m.get("units") or {}, wing)
        speed = ((pu or {}).get("props") or {}).get("speed")
        if air and isinstance(speed, (int, float)) and speed > 0:
            back["unitSetProperties"] = {"object": wing, "speed": float(speed)}
        action("start", back)
    action("help", {})
    triggers["wtftd_key_help"]["actions"]["playHint"] = _hint(tx["help"], 12.0)
    intro = _trigger({"periodicEvent": {"time": 3.0}}, {"playHint": _hint(tx["intro"], 8.0)}, False)
    triggers["wtftd_key_intro"] = intro


# ---------------------------------------------------------------------------- challenges
# A scored mission (wtftd/challenges.py makes the units, this the rules): one objective, a countdown, a real end. Block
# shapes as in the game's own single missions: malta_s02 (timer, end), free_flight_preset01 (points to fly through),
# aircraft_countermeasures_flares (an aircraft told to fire at the player), aircraft_aam_mclos (restart).
CH_END_WAIT = 3.0  # s between the objective's result and the end: the app reads the result then
CH_TIME, CH_NO_TIME = "wtftd_ch_time", "wtftd_ch_no_time"  # s left; a variable at 0 hides the game's timer
CH_TEXTS = {"goal": "Challenge", "start": "", "gate": "Gate {n} of {total}"}  # English fallback; the app sends them in the player's language


def _ch_objective(m: dict, goal: str):
    """The game shows an objective's name as its text: a name no language file knows shows as it is written."""
    m.setdefault("mission_objectives", {"isCategory": True, "is_enabled": True})[goal] = {
        "is_enabled": False, "comments": "WTFTD", "type": "abstractMissionObjective",
        "props": {"isPrimary": True, "timeLimit": 1800, "scoreConst": 100, "scoreTime": 400}, "onSuccess": {}, "onFailed": {}}


def _ch_end(goal: str, won: bool, others: list) -> dict:
    """The objective's result, the timer gone, the game's own end of mission."""
    end = {"missionCompleted": {"timer": False, "debriefingTimer": 2}} if won else {"missionFailed": {"timer": False, "debriefingTimer": 5}}
    return {"triggerDisable": {"target": others}, "moSetObjectiveStatus": {"target": goal, "status": 2 if won else 3},
            "missionSetTimeIndicator": {"var": CH_NO_TIME}, "wait": {"time": CH_END_WAIT}, **end}


def _ch_mark(area: str, visible: bool) -> dict:
    return {"visible": visible, "primary": False, "scale": 1.0, "oriented": False, "ignoreDifficulty": True, "target": area}


def _ch_gates(m: dict, gates: list, radius: float, text: str) -> list:
    """Points to fly through in order, the next one marked on the map and the HUD. -> their triggers, first enabled."""
    names = [f"wtftd_ch_gate_{i + 1}" for i in range(len(gates))]
    out = []
    for i, name in enumerate(names):
        m.setdefault("areas", {})[name] = {"type": "Point", "tm": [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0], list(gates[i])], "objLayer": 0, "props": {}}
        following = names[i + 1:i + 2]
        t = _trigger({"periodicEvent": {"time": 0.25}}, {
            "missionMarkAsWaypoint": [_ch_mark(name, False), *(_ch_mark(x, True) for x in following)],
            "playHint": _hint(text.replace("{n}", str(i + 1)).replace("{total}", str(len(gates))), 2.0)}, False)
        t["is_enabled"] = i == 0
        t["conditions"] = {"playersDistanceBetween": {"value": float(radius), "math": "3D", "players": "isAlive", "target_type": "isAlive",
                                                      "check_players": "any", "check_targets": "any", "target": name}}
        if following:
            t["actions"]["triggerEnable"] = {"target": [f"{following[0]}_passed"]}
        out.append((f"{name}_passed", t))
    return out


def apply_challenge(m: dict, wing: str, ch: dict):
    """ch (challenges.plan): limit (s), rule, texts (see CH_TEXTS), and by rule
      destroy  targets: units to destroy
      waves    the enemies of apply_waves: the last wave destroyed wins
      gates    gates: [[x, y, z]], radius
      survive  the timer running out wins; attackers: aircraft told to fire at the player
    Time out and death end it. A bare map's respawn goes: a death is the end here."""
    triggers = m.setdefault("triggers", {"isCategory": True, "is_enabled": True})
    tx = {k: _clean_text((ch.get("texts") or {}).get(k), v) for k, v in CH_TEXTS.items()}
    triggers.pop("wtftd_respawn", None)
    goal, rule = tx["goal"], ch["rule"]
    _ch_objective(m, goal)
    m.setdefault("variables", {}).update({CH_TIME: int(ch["limit"]), CH_NO_TIME: 0})
    units = m.setdefault("units", {})
    start: dict = {"moAddMissionObjective": {"target": goal, "object_var_comp_op": "equal", "object_var_name": ""},
                   "missionSetTimeIndicator": {"var": CH_TIME}}
    clock: dict = {"varModify": {"var": CH_TIME, "operator": "subAB", "value": 1.0}, "missionSetTimeIndicator": {"var": CH_TIME}}
    won = None  # the trigger that wins, when it isn't the timer
    squad = None
    if rule == "destroy":
        squad = "wtftd_ch_targets"
        first = next(u for v in units.values() for u in _as_list(v) if isinstance(u, dict) and u.get("name") == ch["targets"][0])
        _append_unit(units, "squad", {"name": squad, "tm": copy.deepcopy(first["tm"]), "props": {"squad_members": list(ch["targets"])}})
        start["unitSetIndication"] = {"set": True, "target": squad, "target_marking": 0, "object_var_name": "", "object_var_comp_op": "equal", "object_var_value": 0}
        clock["missionSetTargetsIndicator"] = {"target_type": "isAlive", "target_marking": 0, "delta": 0, "icon": ch.get("icon", "tank"), "icon army": 2,
                                               "set": True, "object_var_name": "", "object_var_comp_op": "equal", "object_var_value": 0, "target": squad}
    elif rule == "waves":
        numbers = sorted(int(s["name"].rsplit("_", 1)[1]) for s in _as_list(units.get("squad")) if str(s.get("name")).startswith("wtftd_wave_"))
        squad = f"wtftd_wave_{numbers[-1]}"
        triggers[f"wtftd_wave_{numbers[-2]}_end"]["actions"]["triggerEnable"] = {"target": ["wtftd_ch_won"]}  # absent at the start: it'd count as destroyed
    if squad:
        won = _trigger({"periodicEvent": {"time": 1.0}}, {}, False)
        won["is_enabled"] = rule == "destroy"
        won["conditions"] = {"unitWhenCountMatches": {"object_type": "isAlive", "object_marking": 0, "func": "less", "value": 1, "object": squad}}
    gates = []
    if rule == "gates":
        gates = _ch_gates(m, ch["gates"], ch["radius"], tx["gate"])
        start["missionMarkAsWaypoint"] = _ch_mark("wtftd_ch_gate_1", True)
        won = gates[-1][1]
    triggers["wtftd_ch_start"] = _trigger({"initMission": {}}, start, False)
    triggers.update(gates)
    triggers["wtftd_ch_clock"] = _trigger({"periodicEvent": {"time": 1.0}}, clock, True)
    if tx["start"]:
        triggers["wtftd_ch_hint"] = _trigger({"periodicEvent": {"time": 3.0}}, {"playHint": _hint(tx["start"], 10.0)}, False)
    if ch.get("attackers"):  # lost when they turn or lose sight: given again
        attacks = [{"playerAttracted": False, "object": n, "attack_type": "attack_target", "target": wing, "weaponType": "all"} for n in ch["attackers"]]
        triggers["wtftd_ch_attack"] = _trigger({"periodicEvent": {"time": 10.0}}, {"unitAttackTarget": attacks if len(attacks) > 1 else attacks[0]}, True)

    time_up = _trigger({"periodicEvent": {"time": 1.0}}, {}, False)
    time_up["conditions"] = {"varCompareInt": {"var_value": CH_TIME, "value": 1, "comparasion_func": "less"}}
    dead = _trigger({"periodicEvent": {"time": 0.5}}, {}, False)
    dead["conditions"] = {"playersWhenStatus": {"players": "isKilled", "check_players": "any"}}
    ending = {"wtftd_ch_time_up": (time_up, rule == "survive"), "wtftd_ch_dead": (dead, False)}
    if won:
        ending[gates[-1][0] if gates else "wtftd_ch_won"] = (won, True)
    stop = ["wtftd_ch_clock", *ending]
    for name, (t, result) in ending.items():
        t["actions"].update(_ch_end(goal, result, [x for x in stop if x != name]))
        triggers[name] = t
    restart = _trigger({"periodicEvent": {"time": 0.1}}, {"missionRestart": {}}, False)
    restart["conditions"] = _key_cond("restart")
    triggers["wtftd_ch_restart"] = restart


def safe_name(s: str) -> str:
    name = re.sub(r"[^A-Za-z0-9_\-]+", "_", s).strip("_")[:80] or "mission"
    if not s.isascii():  # "Тигр" and "虎式" both gave mission.blk: the one made second replaced the first
        name = f"{name[:71]}_{zlib.crc32(s.encode()):08x}"
    return name


def _count(v) -> int:
    try:
        return max(0, min(int(v or 0), 100000))
    except (TypeError, ValueError):
        return 0


def write_bullets(unit: dict, ammo: list, groups: list | None = None):
    """The player's bullet slots: belt / shell set id and count per slot.

    groups: the vehicle's ammo groups (details.json "am", same order as ammo). For aircraft and
    helicopters, slots are written the way the game itself spawns them (respawn.nut): one after the other,
    each tagged with its weapon (bulletsWeapon<i> = weapon blk name), a countermeasure launcher as two sets
    (flares, then chaff), counts per launcher. Without the weapon tag the game binds slots in an order of its
    own that differs between aircraft (checked in game, 2026-10-08).
    Without groups (tanks, ships): 4 slots, slot = ammo index, chaff in the first slot no weapon uses.
    Ground groups with a "set": a second weapon that only fires that named set takes a free slot, full (the game's
    slots run one after the other; the panel's are the main gun's)."""
    groups = [g if isinstance(g, dict) else {} for g in groups or []]
    tagged = any(g.get("p") for g in groups)
    for i in range(6 if tagged else 4):
        unit[f"bullets{i}"] = ""
        unit[f"bulletsCount{i}"] = 0
        if tagged:
            unit[f"bulletsWeapon{i}"] = ""
    sets = []  # (slot index or None, id, count, weapon)
    for i, a in enumerate(ammo):
        a = a if isinstance(a, dict) else {}
        g = groups[i] if i < len(groups) else {}
        # countermeasures: the mission gives each launcher its count (n launchers share the total)
        n = max(1, int(g.get("n", 1) or 1)) if g.get("trig") == "countermeasures" else 1
        weapon = re.sub(r"\.blk$", "", str(g.get("p", "")).rsplit("/", 1)[-1], flags=re.I)
        count = _count(a.get("count"))
        ch = a.get("chaff")
        cid = str(ch.get("id", "")) if isinstance(ch, dict) else ""
        if not re.fullmatch(r"[A-Za-z0-9_\-]+", cid):
            sets.append((i, str(a.get("id", "") or ""), -(-count // n), weapon))
            continue
        # flares + chaff on one launcher: two linked sets; a set left at 0 is not written (as the game does)
        if count:
            sets.append((i if not tagged else None, "", count // n, weapon))
        sets.append((None, cid, _count(ch.get("count")) // n, weapon))
    if tagged:
        for s, (_, sid, cnt, weapon) in enumerate(sets[:6]):
            unit[f"bullets{s}"] = sid
            unit[f"bulletsCount{s}"] = cnt
            unit[f"bulletsWeapon{s}"] = weapon
        return
    free = list(range(len(ammo), 4))
    for slot, sid, cnt, _ in sets:
        if slot is None:
            if not free:
                continue
            slot = free.pop(0)
        if slot < 4:
            unit[f"bullets{slot}"] = sid
            unit[f"bulletsCount{slot}"] = cnt
    unused = [i for i in range(4) if not unit[f"bulletsCount{i}"]]
    for g in groups[1:]:
        if g.get("set") and unused:
            slot = unused.pop(0)
            unit[f"bullets{slot}"] = g["set"]
            unit[f"bulletsCount{slot}"] = _count(g.get("cap"))


def build(cfg: dict) -> tuple[str, str]:
    """Returns (file_name, blk_text)."""
    sid = cfg.get("scenario", "")
    vid = cfg.get("vehicle", "")
    block = cfg.get("block", "")
    if not vid or not re.fullmatch(r"[A-Za-z0-9_\-.]+", vid):
        raise MissionError("Invalid vehicle id")
    if block not in UNIT_DEFAULTS:
        raise MissionError("Invalid unit block")

    m = copy.deepcopy(load_scenario(sid))
    ms = m.setdefault("mission_settings", {})
    mission = ms.setdefault("mission", {})
    wing = (ms.get("player") or {}).get("wing")
    units = m.setdefault("units", {})
    old_block, idx, unit = _find_player(units, wing)
    if unit is None:
        raise MissionError("Scenario has no player unit")

    # ---- player unit
    if old_block != block:
        _remove_unit(units, old_block, idx)
        props = copy.deepcopy(UNIT_DEFAULTS[block])
        props["army"] = (unit.get("props") or {}).get("army", 1)
        unit = {
            "name": wing, "tm": unit["tm"], "unit_class": vid, "objLayer": 1,
            "closed_waypoints": False, "isShipSpline": False, "shipTurnRadius": 100.0,
            "weapons": "", "bullets0": "", "bullets1": "", "bullets2": "", "bullets3": "",
            "bulletsCount0": 0, "bulletsCount1": 0, "bulletsCount2": 0, "bulletsCount3": 0,
            "crewSkillK": 0.0, "applyAllMods": False, "props": props, "way": {},
        }
        _append_unit(units, block, unit)

    unit_class = cfg.get("unitClass") or vid
    if not re.fullmatch(r"([A-Za-z0-9_\-.]+/)?[A-Za-z0-9_\-.]+", unit_class):  # userVehicles/..., a mod's folder/...
        raise MissionError("Invalid unit class")
    own = unit.get("unit_class") == unit_class
    unit["unit_class"] = unit_class
    unit["weapons"] = cfg.get("preset", "") or ""
    if cfg.get("ammo") or cfg.get("_ammoGroups") or not own:
        write_bullets(unit, cfg.get("ammo") or cfg.get("_shells") or [], cfg.get("_ammoGroups"))
    # else nothing picked for the mission's own vehicle: its shells stay. A mod's T-14 has no load of the game's to fall
    # back on (empty slots gave it one round, checked in game): elsewhere it gets its package's (_shells)
    unit["applyAllMods"] = bool(cfg.get("allMods", True))
    mods = cfg.get("_mods")
    if unit["applyAllMods"] and isinstance(mods, list) and mods:
        # aircraft (server._flyer_mods): applyAllMods fits every belt too, the last one winning (a stealth belt, #23)
        unit["applyAllMods"] = False
        unit["modification"] = [str(x) for x in mods if re.fullmatch(r"[A-Za-z0-9_\-.]+", str(x))]
    ch = cfg.get("cheats") or {}
    crew = ch.get("crew") or ("expert" if ch.get("expertCrew") else "")
    if crew in ("expert", "ace"):
        unit["crewSkillK"] = 1.0  # 0..1, 1 = fully trained crew
        # same block official event missions use to hand out fully trained crews (2 = ace, 1 = expert)
        slot = {"crewSkillsPercent": 100, "crewSpecialization": 2 if crew == "ace" else 1}
        edit = {"keepOwnUnits": True}
        for country, unit_ids in (cfg.get("_crewUnits") or {}).items():
            if re.fullmatch(r"country_[a-z]+", country):
                edit[country] = {uid: dict(slot) for uid in unit_ids if re.fullmatch(r"[A-Za-z0-9_\-.]+", uid)}
        if len(edit) > 1:
            mission["editSlotbar"] = edit

    # ---- start position
    start = cfg.get("start", "scenario")
    if start == "air" and block == "armada":
        tm = unit["tm"]
        alt = float(cfg.get("altitude", 1500))
        speed = float(cfg.get("speed", 450))
        start_y = float(tm[3][1])
        # absolute altitude (ASL); keep a margin above ground starts on high airfields
        tm[3][1] = alt if start_y >= 300 else max(alt, start_y + 100.0)
        unit.setdefault("props", {})["speed"] = speed
        _strip_airfield_spawn(m.get("triggers"), wing)
    fuel = cfg.get("fuel")
    if block == "armada" and fuel not in (None, ""):
        pct = max(1.0, min(float(fuel), 100.0))
        unit.setdefault("props", {})["fuel"] = pct  # % of the tanks, as official missions set it on AI aircraft
        mission["fuelAmount"] = round(pct / 100.0, 3)
        if not (cfg.get("cheats") or {}).get("infFuel"):
            mission["isLimitedFuel"] = True
    if cfg.get("heading") not in (None, ""):
        yaw = math.radians(float(cfg["heading"]))
        x, y, z = unit["tm"][3]
        unit["tm"] = [[math.cos(yaw), 0.0, math.sin(yaw)], [0.0, 1.0, 0.0], [-math.sin(yaw), 0.0, math.cos(yaw)], [x, y, z]]

    # a bare map's air start (no game script places the player): at the speed the app picked for the aircraft
    if block == "armada" and not m.get("imports") and not (cfg.get("edits") or {}).get("player"):
        props = unit.get("props") or {}
        try:
            if float(props.get("speed") or 0) > 0 and cfg.get("speed"):
                props["speed"] = max(50.0, min(float(cfg["speed"]), 3000.0))
        except (TypeError, ValueError):
            pass

    start_y = float(unit["tm"][3][1])
    level = Path(str(((m.get("mission_settings") or {}).get("mission") or {}).get("level") or "")).stem
    # Free (AI) tanks' routes: round the buildings on the level's navigation mesh, or left to the game (map setting AI routes).
    # Read only if they need it (apply_edits): on some air and naval maps it takes many seconds and gigabytes of memory
    mesh = lambda: nav.Pathfinder() if cfg.get("aiRoutes") == "game" else nav.load(str(cfg["_gameDir"]), level) if cfg.get("_gameDir") and level else None
    apply_edits(m, wing, cfg.get("edits") or {}, sid, mesh)
    for name in [n for n in (m.get("areas") or {}) if n.startswith(SLOT_PREFIX)]:  # the editor's, not the game's
        del m["areas"][name]
    pl = (cfg.get("edits") or {}).get("player")
    if block == "armada" and isinstance(pl, dict):
        # the start set in the editor: in the air at its speed, or parked on the ground
        mode = pl.get("mode") or ("air" if float(unit["tm"][3][1]) > start_y + 50 else "")
        if mode == "air":
            try:
                speed = float(pl.get("speed") or cfg.get("speed") or 450)
            except (TypeError, ValueError):
                speed = 450.0
            unit.setdefault("props", {})["speed"] = max(0.0, min(speed, 3000.0))
        elif mode == "ground":
            unit.setdefault("props", {})["speed"] = 0.0
    if isinstance(cfg.get("skin"), str) and _SKIN.match(cfg["skin"]):  # your vehicle's skin (issue #39)
        unit.setdefault("props", {})["skin"] = cfg["skin"]
    cheats = dict(cfg.get("cheats") or {})
    if cheats.get("hostileEnemies") and not cheats.get("passiveEnemies"):
        cheats["_hostile"] = make_hostile(m, cfg.get("edits") or {})
    else:
        cheats.pop("hostileEnemies", None)
    apply_cheats(m, wing, cheats, air=block == "armada")
    apply_hotkeys(m, wing, cheats, block == "armada", cfg.get("hotkeyTexts"), unit.get("tm"))
    if isinstance(cfg.get("_challenge"), dict):
        apply_challenge(m, wing, cfg["_challenge"])
    elif block == "tankModels":  # zones to take in a tank; in the air they would only bleed your tickets
        apply_capture_zones(m, cfg.get("ticketLoss"))
    if not isinstance(cfg.get("_challenge"), dict):
        apply_bases(m)

    # ---- template units given another vehicle in the editor: the mission declares them itself
    eu = (cfg.get("edits") or {}).get("units") or {}
    swaps = {n: e for n, e in eu.items() if isinstance(e, dict) and not e.get("remove")
             and (e.get("cls") or isinstance(e.get("loadout"), dict))}
    brought = take_over_units(m, set(swaps)) if swaps else set()
    for blk_name in EDITABLE_BLOCKS if brought else ():
        for u in _as_list(units.get(blk_name)):
            if isinstance(u, dict) and u.get("name") in brought and u["name"] in swaps:
                set_vehicle(u, swaps[u["name"]])
                if swaps[u["name"]].get("attack") in ATTACK_TYPES:
                    u.setdefault("props", {})["attack_type"] = swaps[u["name"]]["attack"]

    # ---- mission settings
    mtype = cfg.get("missionType") or "singleMission"
    if mtype in MISSION_TYPES:
        mission["type"] = mtype
    title = _clean_text(cfg.get("title"), f"Test Drive: {vid}")[:120]  # one line, as the other texts: a share code may hold any
    mission["locName"] = title
    # shown under the mission in the game's list (else it shows the missing key "missions//objective")
    desc = " ".join(str(cfg.get("description") or "").split())[:1000]
    if desc:
        mission["locDesc"] = desc
    if cfg.get("crewCountry") in COUNTRIES:  # what the crew's language follows, with the game's Crew language on Auto or Crew country
        mission["country_allies"] = mission["country_axis"] = cfg["crewCountry"]
    if cfg.get("environment") in ENVIRONMENTS:
        mission["environment"] = cfg["environment"]
    if cfg.get("weather") in WEATHERS:
        mission["weather"] = cfg["weather"]
    if cfg.get("difficulty") in DIFFICULTIES:
        kind = "air" if block == "armada" else "ship" if block == "ships" else "tank"
        own = difficulty_block(cfg["difficulty"], cfg.get("difficultySettings"), kind)
        # the game's briefing would put the player's pick over it: it no longer asks, and the engine takes the block
        # (checked in game 2026-11-07: Realistic with aim prediction and the cockpit view locked)
        mission.update({"difficulty": "custom", "openDiffLevels": False, "netDifficultyBlk": own} if own else {"difficulty": cfg["difficulty"]})
    # test flights: their templates pick targets and airfield by the rank the hangar passes them (a user mission keeps
    # the file's value, 1: low, a dirt strip and old targets); from rank V (jets) on, the high ones
    if "target_rank_index" in mission and isinstance(cfg.get("_rank"), int):
        mission["target_rank_index"] = 2 if cfg["_rank"] >= 5 else 1

    header = {"selected_tag": "", "bin_dump_file": ""}
    body = {k: v for k, v in m.items() if k not in header}
    text = blk.dumps({**header, **body})
    fname = cfg.get("fileName") or f"wtftd_{vid}"
    return safe_name(fname) + ".blk", text
