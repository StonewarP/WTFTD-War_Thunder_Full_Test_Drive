"""Issue #35: Air RB and air duel maps (builder.air_layout), Free (AI) aircraft on them (mission._air_fight), the
preset a Free bomber gets (server.strike_preset)."""
import math
import unittest
from unittest import mock

from wtftd import builder, mission

at = lambda x, y, z: {"type": "Sphere", "tm": [[10, 0, 0], [0, 10, 0], [0, 0, 10], [x, y, z]]}  # noqa: E731


def rb_mission():
    areas = {"t1_common_fighters_mid_spawn": at(0, 500, 0), "t1_common_fighters_high_spawn": at(0, 900, 0),
             "t1_main_bomber_mid_spawn": at(0, 3500, -2000), "t2_common_fighters_spawn": at(0, 500, 20000),
             "t2_assault_spawn": at(0, 1000, 21000), "bdt_t2_bomb_zone_01": {"type": "Sphere", "tm": [[400, 0, 0], [0, 400, 0], [0, 0, 400], [5000, 50, 15000]]},
             "t2_airfield_mid_bombing_zone": at(0, 40, 22000), "battle_area": at(0, 0, 10000)}
    objects = [{"name": "bdt_t2_bomb_object_01", "tm": [[1, 0, 0], [0, 1, 0], [0, 0, 1], [5100, 50, 15100]], "unit_class": "dynBase_fuel_storage_square"},
               {"name": "bdt_t2_bomb_object_02", "tm": [[1, 0, 0], [0, 1, 0], [0, 0, 1], [9000, 50, 9000]], "unit_class": "dynBase_hangar"}]
    return {"areas": areas, "units": {"objectGroups": objects}}


class AirLayout(unittest.TestCase):
    def test_air_rb(self):
        lay = builder.air_layout(rb_mission())
        self.assertEqual(lay["spawn"][1]["fighter"][1], 500)  # the mid spawn first
        self.assertEqual(lay["spawn"][2]["assault"], [0, 1000, 21000])
        (zone, buildings), = lay["bases"][2]
        self.assertEqual([c for c, _ in buildings], ["dynBase_fuel_storage_square"])  # the one inside the zone
        self.assertIn(2, lay["airfield"])
        roles = [r for _, _, r in lay["slots"][1]]
        self.assertEqual((roles.count("fighter"), roles.count("bomber")), (builder.AIR_SLOTS["fighter"], builder.AIR_SLOTS["bomber"]))
        fighters = [p for p, _, r in lay["slots"][1] if r == "fighter"]
        self.assertTrue(all(p[1] == 500 for p in fighters))
        gaps = [min(math.dist(a, b) for b in fighters if b is not a) for a in fighters]
        self.assertGreaterEqual(min(gaps), builder.AIR_SLOT_GAP - 1e-6)  # never on top of each other
        self.assertEqual({p[1] for p, _, r in lay["slots"][2] if r == "bomber"}, {1000})  # no bomber spawn: the attack one
        self.assertAlmostEqual(lay["slots"][1][0][1], 90.0)  # facing the other side (+z)

    def test_duel_and_none(self):
        d = {"areas": {**{f"t1_air_spawn_{i:02d}": at(i * 100, 2000, 0) for i in range(1, 5)},
                       **{f"t2_air_spawn_{i:02d}": at(i * 100, 2000, 9000) for i in range(1, 5)}}}
        lay = builder.air_layout(d, duel=True)
        self.assertEqual(len(lay["slots"][2]), 4)
        self.assertEqual(lay["bases"], {})
        self.assertIsNone(builder.air_layout({"areas": {"t1_common_fighters_spawn": at(0, 500, 0)}}))


def air_map(side_bases=True):
    """An air battle map as builder.build_air_battle_scenarios writes one."""
    m = {"mission_settings": {"player": {"army": 1, "wing": "t1_player01"}, "mission": {"type": "singleMission", "level": "levels/x.bin"}},
         "units": {"armada": [{"name": "t1_player01", "tm": [[1, 0, 0], [0, 1, 0], [0, 0, 1], [0, 500, 0]], "unit_class": "", "props": {"army": 1}}]},
         "areas": {"wtftd_spawn": at(0, 500, 0), "wtftd_enemy_spawn": at(0, 500, 20000),
                   "wtftd_slot_ally_fighter_01": at(100, 500, 0), "wtftd_slot_enemy_bomber_01": at(0, 3500, 21000)},
         "triggers": {"isCategory": True, "is_enabled": True}}
    if side_bases:
        m["areas"]["wtftd_base_ally_01"] = at(0, 50, 3000)
        m["units"]["objectGroups"] = [{"name": "wtftd_base_ally_01_1", "tm": [[1, 0, 0], [0, 1, 0], [0, 0, 1], [0, 50, 3000]],
                                       "unit_class": "dynBase_hangar", "props": {"army": 1, "active": False}}]
        m["units"]["structures"] = [{"name": "wtftd_base_ally_01_target", "tm": [[1, 0, 0], [0, 1, 0], [0, 0, 1], [0, 50, 3000]],
                                     "unit_class": "dummy_immortal", "props": {"army": 1, "setStealth": True}}]
    return m


class FreeAircraft(unittest.TestCase):
    def test_slots_with_roles(self):
        with mock.patch.object(mission, "load_scenario", return_value=air_map()):
            d = mission.scenario_units("airbattle_x_a")
        self.assertEqual(d["slots"]["ally"][0]["role"], "fighter")
        self.assertEqual(d["slots"]["enemy"][0]["role"], "bomber")
        labels = {z["name"]: z.get("label") for z in d["areas"]}
        self.assertEqual(labels["wtftd_base_ally_01"], "@editor.baseAlly")

    def test_orders(self):
        m = air_map()
        add = [{"block": "armada", "cls": "bf-109f-4", "x": 100, "y": 500, "z": 0, "side": "ally", "role": "fighter", "respawn": 20},
               {"block": "armada", "cls": "yak-3", "x": 0, "y": 500, "z": 20000, "role": "fighter"},
               {"block": "armada", "cls": "b_25j_1", "x": 0, "y": 3500, "z": 21000, "role": "bomber"},
               {"block": "armada", "cls": "il_2_1942", "x": 50, "y": 1000, "z": 21000, "role": "assault"}]
        mission.apply_edits(m, "t1_player01", {"add": add})
        squads = {u["name"]: u["props"]["squad_members"] for u in m["units"]["squad"]}
        self.assertEqual(squads["wtftd_air_side_1"], ["wtftd_unit_01", "t1_player01"])  # you with your side
        self.assertEqual(squads["wtftd_air_side_2"], ["wtftd_unit_02", "wtftd_unit_03", "wtftd_unit_04"])
        self.assertEqual(squads["wtftd_bases_1"], ["wtftd_base_ally_01_target"])  # what they aim at
        fight = {o["target"]: o["object"] for o in m["triggers"]["wtftd_air_fight"]["actions"]["unitAttackTarget"]}
        self.assertEqual(fight, {"wtftd_air_side_2": ["wtftd_unit_01"], "wtftd_air_side_1": ["wtftd_unit_02"]})  # fighters only
        strike = m["triggers"]["wtftd_strike"]["actions"]["unitAttackTarget"]
        self.assertEqual([(o["object"], o.get("weaponType")) for o in strike], [(["wtftd_unit_03"], "bombs"), (["wtftd_unit_04"], None)])
        self.assertTrue(all(o["target"] == "wtftd_bases_1" for o in strike))
        self.assertIn("wtftd_strike_start", m["triggers"])
        self.assertIn("wtftd_home_wtftd_unit_01", m["triggers"])  # comes back

    def test_no_bases_bombers_fight(self):
        m = air_map(side_bases=False)
        mission.apply_edits(m, "t1_player01", {"add": [{"block": "armada", "cls": "b_25j_1", "x": 0, "y": 3500, "z": 21000, "role": "bomber"}]})
        self.assertNotIn("wtftd_strike", m["triggers"])
        self.assertEqual(m["triggers"]["wtftd_air_fight"]["actions"]["unitAttackTarget"]["target"], "wtftd_air_side_1")  # they go for you


class StrikePreset(unittest.TestCase):
    def test_most_bombs(self):
        from wtftd import server
        cat = {"b100": {"t": "bombs", "m": 50}, "b500": {"t": "bombs", "m": 230}, "r": {"t": "rockets", "m": 60}, "aam": {"t": "aam", "m": 90}}
        det = {"pr": [{"id": "guns", "w": [["aam", 2]]}, {"id": "small", "w": [["b100", 6]]}, {"id": "big", "w": [["b500", 4]], "req": "mod"},
                      {"id": "rockets", "w": [["r", 10]]}]}
        self.assertEqual(server.strike_preset(det, cat, True), "small")  # no modification needed first
        self.assertEqual(server.strike_preset(det, cat, False), "rockets")  # attack aircraft: rockets count
        self.assertEqual(server.strike_preset({"pr": [{"id": "guns", "w": [["aam", 2]]}]}, cat, True), "")


if __name__ == "__main__":
    unittest.main()


class RemovedBases(unittest.TestCase):
    def test_removed_in_the_editor(self):
        m = air_map()
        mission.apply_edits(m, "t1_player01", {"units": {"wtftd_base_ally_01_1": {"remove": True}, "wtftd_base_ally_01_target": {"remove": True}},
                                              "add": [{"block": "armada", "cls": "b_25j_1", "x": 0, "y": 3500, "z": 21000, "role": "bomber"}]})
        self.assertEqual((m["units"]["objectGroups"], m["units"]["structures"]), ([], []))
        self.assertNotIn("wtftd_strike", m["triggers"])  # nothing left to bomb: it fights
        mission.apply_bases(m)
        self.assertNotIn("wtftd_bases", m["triggers"])


class Bases(unittest.TestCase):
    def test_bombing_areas(self):
        m = air_map()
        mission.apply_bases(m)
        a = m["triggers"]["wtftd_bases"]["actions"]
        self.assertEqual(a["unitWakeUp"], {"target": ["wtftd_base_ally_01_1"]})  # the building shown
        self.assertEqual((a["missionSetBombingArea"]["target"], a["missionSetBombingArea"]["army"]), ("wtftd_base_ally_01", 1))
        self.assertGreater(a["missionSetBombingArea"]["hp"], 0)


# web/maps.js renderMaps with the page stubbed: which section each map's tile goes to
MAPS_JS = r"""
const fs = require('fs'), vm = require('vm');
const els = {};
globalThis.$ = sel => (els[sel] ||= { innerHTML: '', textContent: '' });
globalThis.$$ = () => [];
globalThis.store = { get: (k, d) => d, set() {} };
const free = (id, map, kind, battle) => ({ id, map, kind, free: 1, tags: [], start: 'air', ...(battle ? { battle } : {}) });
globalThis.S = { byId: new Map(), pick: {}, scenarios: [
  free('battle_x_a_ground', 'avg_x', 'ground', { side: 'a', layout: 1 }), free('battle_x_a_air', 'avg_x', 'air', { side: 'a', layout: 1 }),
  free('airbattle_y_a', 'air_y', 'air', { side: 'a', layout: 1, mode: 'rb' }), free('free_y', 'air_y', 'air'),
  free('airbattle_z_duel_a', 'air_z', 'air', { side: 'a', layout: 1, mode: 'duel' }),
  free('battle_m_a_ground', 'avg_m', 'ground', { side: 'a', layout: 1 }), free('airbattle_m_a', 'avg_m', 'air', { side: 'a', layout: 1, mode: 'rb' }),
  free('free_o', 'other_o', 'air')] };
globalThis.t = k => k;
globalThis.esc = s => String(s ?? '');
globalThis.icon = () => '';
globalThis.norm = s => s.toLowerCase();
globalThis.I18N = { map: String };
globalThis.CAT_ICON = {};
globalThis.kindsFor = c => [c];
vm.runInThisContext(fs.readFileSync(process.argv[1], 'utf8'));
renderMaps();
const out = {};
for (const sec of els['#mapGrid'].innerHTML.split('<div class="mp-section">').slice(1)) {
  out[sec.match(/<h3>(\S+)/)[1]] = [...sec.matchAll(/data-mmap="([^"]+)"/g)].map(m => m[1]);
}
console.log(JSON.stringify(out));
"""


@unittest.skipUnless(__import__("shutil").which("node"), "node not installed")
class MapSections(unittest.TestCase):
    def test_air_battle_maps_have_their_own_section(self):
        import json
        import subprocess
        from wtftd.paths import WEB
        out = json.loads(subprocess.run(["node", "-e", MAPS_JS, str(WEB / "maps.js")], capture_output=True, encoding="utf-8",
                                        check=True).stdout)
        self.assertEqual(out["maps.airBattles"], ["air_y", "air_z"])  # Air RB and duel layouts only
        self.assertEqual(sorted(out["maps.battles"]), ["avg_m", "avg_x"])  # a tank battle map, even with an Air RB layout
        self.assertEqual(out["maps.others"], ["other_o"])
