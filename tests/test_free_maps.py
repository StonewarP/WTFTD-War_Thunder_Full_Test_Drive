"""The game's other maps: a bare scenario (the player alone) facing the way the game's own unit did."""
import math
import unittest

from wtftd import builder


class FreeMaps(unittest.TestCase):
    def test_start_heading_is_levelled(self):
        # a unit facing +z, slightly nose-up: the start keeps the heading, not the pitch
        rot = builder._unit_rot([[0.0, 0.2, 0.98], [0.0, 1.0, 0.0], [-1.0, 0.0, 0.0], [10.0, 5.0, 20.0]])
        self.assertEqual(rot[1], [0.0, 1.0, 0.0])
        self.assertAlmostEqual(rot[0][2], 1.0)
        self.assertAlmostEqual(rot[0][1], 0.0)
        self.assertIsNone(builder._unit_rot(None))

    def test_bare_mission(self):
        m = builder._hangar_mission("avg_ireland", "tankModels", [1.0, 2.0, 3.0], "WTFTD", [[0.0, 0.0, 1.0], [0.0, 1.0, 0.0], [-1.0, 0.0, 0.0]])
        self.assertEqual(m["mission_settings"]["mission"]["level"], "levels/avg_ireland.bin")
        unit = m["units"]["tankModels"]
        self.assertEqual(unit["tm"], [[0.0, 0.0, 1.0], [0.0, 1.0, 0.0], [-1.0, 0.0, 0.0], [1.0, 2.0, 3.0]])
        self.assertEqual(list(m["units"]), ["tankModels"])  # the player alone
        air = builder._hangar_mission("air_africa_desert", "armada", [0.0, 1500.0, 0.0], "WTFTD", speed=450.0)
        self.assertEqual(air["units"]["armada"]["props"]["speed"], 450.0)


class TemplatePlacements(unittest.TestCase):
    """Where the scenario's scripts really put the units of the game templates it imports."""

    def test_teleports_variables_squads_and_sleepers(self):
        from unittest import mock
        start = {"is_enabled": True, "events": {"initMission": {}}, "conditions": {}}
        later = {"is_enabled": True, "events": {"periodicEvent": {"time": 1.0}}, "conditions": {}}
        mission = {"areas": {"zone_a": {"tm": [[1, 0, 0], [0, 1, 0], [0, 0, 1], [100.0, 5.0, 200.0]]}},
                   "variables": {"where": "zone_a"}}
        template = {
            "variables": {"aa_zone": ""},  # set while the mission runs
            "units": {"squad": [{"name": "targets_squad", "props": {"squad_members": ["t1", "t2"]}}]},
            "triggers": {"isCategory": True,
                         "init": dict(start, actions={"unitPutToSleep": {"target": ["targets_squad"]}}),
                         "move": dict(later, actions={"unitRespawn": {"object": "tank", "target": "@where"}}),
                         "aa": dict(later, actions={"unitRespawn": {"object": "aa", "target": "@aa_zone"}})}}
        with mock.patch.object(builder, "_import_chain", return_value=[mission, template]):
            place = builder.template_placements(mission)
        self.assertEqual(place["tank"], {"area": "zone_a", "x": 100.0, "y": 5.0, "z": 200.0})
        self.assertEqual(place["aa"], {"runtime": 1})
        self.assertEqual(place["t1"], {"runtime": 1})
        self.assertEqual(place["t2"], {"runtime": 1})


class EditorEdits(unittest.TestCase):
    def test_template_unit_made_to_fire_and_zone_moved(self):
        from wtftd import mission
        m = {"units": {"armada": [{"name": "me", "tm": [[1, 0, 0], [0, 1, 0], [0, 0, 1], [0, 0, 0]], "props": {"army": 1}}]},
             "areas": {"zone_a": {"tm": [[1, 0, 0], [0, 1, 0], [0, 0, 1], [10.0, 5.0, 20.0]]}},
             "triggers": {"isCategory": True, "is_enabled": True}}
        mission.apply_edits(m, "me", {"units": {"tpl_aa": {"attack": "fire_at_will"}, "tpl_tank": {"attack": "hold_fire"}},
                                      "areas": {"zone_a": {"x": 110.0, "z": 220.0}}})
        props = m["triggers"]["wtftd_editor"]["actions"]["unitSetProperties"]
        self.assertEqual({"object": ["tpl_tank"], "cannotShoot": True}, props)
        # made to attack: held every 3 s (the templates' scripts set their targets passive when they respawn them)
        attack = m["triggers"]["wtftd_attack"]
        self.assertEqual(attack["actions"]["unitSetProperties"], {"object": ["tpl_aa"], "attack_type": "fire_at_will", "cannotShoot": False})
        self.assertEqual(attack["events"], {"periodicEvent": {"time": 3.0}})
        self.assertTrue(attack["props"]["enableAfterComplete"])
        self.assertEqual(m["areas"]["zone_a"]["tm"][3], [110.0, 5.0, 220.0])


    def test_start_held_against_template_respawns(self):
        from wtftd import mission
        m = {"imports": {"import_record": [{"file": "x.blk"}]},
             "units": {"armada": [{"name": "me", "tm": [[1, 0, 0], [0, 1, 0], [0, 0, 1], [0, 0, 0]], "props": {"army": 1}}]},
             "triggers": {"isCategory": True, "is_enabled": True}}
        mission.apply_edits(m, "me", {"player": {"x": 5.0, "y": 3000.0, "z": 7.0, "yaw": 0, "mode": "air", "speed": 600}})
        self.assertEqual(m["areas"]["wtftd_start"]["tm"][3], [5.0, 3000.0, 7.0])
        acts = m["triggers"]["wtftd_start"]["actions"]
        self.assertEqual(acts["unitRespawn"]["target"], "wtftd_start")
        self.assertEqual(acts["unitSetProperties"], {"object": "me", "speed": 600.0})
        # after a crash: noted when killed, back to the start once alive again
        self.assertEqual(m["triggers"]["wtftd_start_killed"]["conditions"]["playersWhenStatus"]["players"], "isKilled")
        back = m["triggers"]["wtftd_start_back"]
        self.assertTrue(back["props"]["enableAfterComplete"])
        self.assertEqual(list(back["actions"]), ["varSetBool", "wait", "unitRespawn", "unitSetProperties"])
        bare = {"units": {"armada": [{"name": "me", "tm": [[1, 0, 0], [0, 1, 0], [0, 0, 1], [0, 0, 0]], "props": {}}]}}
        mission.apply_edits(bare, "me", {"player": {"x": 1.0, "y": 2.0, "z": 3.0, "yaw": 0}})
        self.assertNotIn("wtftd_start", (bare.get("triggers") or {}))  # nothing else places the player


    def test_test_flight_air_start_moves_the_scenarios_own_zone(self):
        from wtftd import mission
        ident = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
        m = {"imports": {"import_record": [{"file": "test_flight_template.blk"}]},
             "mission_settings": {"mission": {"air_spawn_point": 1, "is_airfield_spawn": True, "is_ship_spawn": False}},
             "units": {"armada": [{"name": "me", "tm": [*ident, [0, 0, 0]], "props": {"army": 1}}]},
             "areas": {"spawn_area01": {"tm": [[200, 0, 0], [0, 230, 0], [0, 0, 200], [1, 2, 3]]},
                       "spawn_area01_heli": {"tm": [*ident, [4, 5, 6]]}, "spawn_area02": {"tm": [*ident, [7, 8, 9]]}},
             "triggers": {"isCategory": True, "is_enabled": True}}
        mission.apply_edits(m, "me", {"player": {"x": 50.0, "y": 3000.0, "z": 60.0, "yaw": 90, "mode": "air", "speed": 600}})
        a = m["areas"]["spawn_area01"]["tm"]
        self.assertEqual(a[3], [50.0, 3000.0, 60.0])
        self.assertAlmostEqual(a[0][2], 200.0)  # turned to the heading, size kept
        self.assertEqual(m["areas"]["spawn_area01_heli"]["tm"][3], [50.0, 3000.0, 60.0])
        self.assertEqual(m["areas"]["spawn_area02"]["tm"][3], [7, 8, 9])  # another start: untouched
        self.assertFalse(m["mission_settings"]["mission"]["is_airfield_spawn"])
        self.assertNotIn("wtftd_start", m["areas"])  # no second spawn: no jump
        self.assertEqual(m["triggers"]["wtftd_start"]["actions"], {"unitSetProperties": {"object": "me", "speed": 600.0}})

    def test_test_flight_ground_start_gets_its_own_runway(self):
        from wtftd import mission
        ident = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
        m = {"imports": {"import_record": [{"file": "test_flight_template.blk"}]},
             "mission_settings": {"mission": {"air_spawn_point": 1, "is_airfield_spawn": False, "is_ship_spawn": True}},
             "units": {"armada": [{"name": "me", "tm": [*ident, [0, 0, 0]], "props": {"army": 1}}]},
             "areas": {"spawn_area01": {"tm": [*ident, [1, 2, 3]]}},
             "triggers": {"isCategory": True, "is_enabled": True}}
        mission.apply_edits(m, "me", {"player": {"x": 50.0, "y": 10.0, "z": 60.0, "yaw": 90, "mode": "ground", "speed": 0}})
        ms = m["mission_settings"]["mission"]
        self.assertEqual((ms["is_airfield_spawn"], ms["is_ship_spawn"], ms["is_water_spawn"]), (True, False, False))
        self.assertEqual(m["areas"]["wtftd_runway_spawn"]["tm"][3], [50.0, 10.0, 60.0])
        end = m["areas"]["wtftd_runway_end"]["tm"][3]
        self.assertAlmostEqual(end[0], 50.0, 3)
        self.assertAlmostEqual(end[2], 660.0, 3)  # 600 m down the heading (yaw 90: +z)
        self.assertEqual(m["triggers"]["wtftd_runway"]["actions"]["addAirfield"]["spawnPoint"], "wtftd_runway_spawn")
        use = m["triggers"]["wtftd_runway_use"]
        self.assertTrue(use["props"]["enableAfterComplete"])
        self.assertEqual(use["actions"]["varSetString"][0], {"value": "wtftd_runway", "var": "airfield_spawn"})
        self.assertNotIn("wtftd_start", m["triggers"])  # no respawn: no jump
        self.assertEqual(m["areas"]["spawn_area01"]["tm"][3], [1, 2, 3])

    def test_known_player_zones_move_with_the_start(self):
        from wtftd import mission
        ident = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]

        def scen():
            return {"imports": {"import_record": [{"file": "testFlight_template.blk"}]},
                    "units": {"tankModels": [{"name": "me", "tm": [*ident, [0, 0, 0]], "props": {"army": 1}}]},
                    "areas": {"spawn01": {"tm": [*ident, [1, 2, 3]]}, "tanks": {"tm": [*ident, [4, 5, 6]]}},
                    "triggers": {"isCategory": True, "is_enabled": True}}
        start = {"x": 50.0, "y": 10.0, "z": 60.0, "yaw": 0}
        m = scen()  # tank test drive: respawned in spawn01 after a crash
        mission._hold_start(m, "me", mission._yaw_tm(0, 50.0, 10.0, 60.0), start, {"player": ["spawn01"], "spawns": {"tanks": ["t1"]}})
        self.assertEqual(m["areas"]["spawn01"]["tm"][3], [50.0, 10.0, 60.0])
        self.assertEqual(m["areas"]["tanks"]["tm"][3], [4, 5, 6])
        self.assertNotIn("wtftd_start", m["triggers"])
        m = scen()  # nothing moves the player: nothing to do
        mission._hold_start(m, "me", mission._yaw_tm(0, 50.0, 10.0, 60.0), start, {"player": [], "spawns": {}})
        self.assertEqual(list(m["triggers"]), ["isCategory", "is_enabled"])
        m = scen()  # a zone other units use too: not moved, held by a respawn instead
        mission._hold_start(m, "me", mission._yaw_tm(0, 50.0, 10.0, 60.0), start, {"player": ["spawn01"], "spawns": {"spawn01": ["t1"]}})
        self.assertEqual(m["areas"]["spawn01"]["tm"][3], [1, 2, 3])
        self.assertEqual(m["triggers"]["wtftd_start"]["actions"]["unitRespawn"]["target"], "wtftd_start")


class AiLoadouts(unittest.TestCase):
    def test_added_and_scenario_units_get_their_loadout(self):
        from wtftd import mission
        ident = [[1, 0, 0], [0, 1, 0], [0, 0, 1], [0, 0, 0]]
        m = {"units": {"armada": [{"name": "me", "tm": ident, "props": {"army": 1}},
                                  {"name": "bandit", "tm": ident, "unit_class": "mig_29_9_13", "weapons": "", "props": {"army": 2}}]}}
        groups = [{"p": "gameData/Weapons/gsh_301.blk"}, {"p": "gameData/Weapons/cm.blk", "n": 2, "trig": "countermeasures"}]
        mission.apply_edits(m, "me", {
            "units": {"bandit": {"loadout": {"vehicle": "mig_29_9_13", "preset": "mig_29_9_13_r73", "ammo": [{"id": "belt_ap", "count": 150}], "_groups": groups}}},
            "add": [{"block": "armada", "cls": "rafale_c_f3", "x": 1, "y": 2, "z": 3, "loadout": {
                "vehicle": "rafale_c_f3", "preset": "wtftd_custom", "_unitClass": "wtftd_rafale_c_f3_ai1", "ammo": []}}]})
        bandit = m["units"]["armada"][1]
        self.assertEqual(bandit["weapons"], "mig_29_9_13_r73")
        self.assertEqual((bandit["bullets0"], bandit["bulletsCount0"], bandit["bulletsWeapon0"]), ("belt_ap", 150, "gsh_301"))
        added = m["units"]["armada"][2]
        self.assertEqual((added["unit_class"], added["weapons"]), ("wtftd_rafale_c_f3_ai1", "wtftd_custom"))


class FreeTanks(unittest.TestCase):
    """Issue #29: a tank added on Free (AI) gets a route to the nearest capture zone, else stays as it was."""

    def test_nearest_zone_after_the_zones_moved(self):
        from wtftd import mission
        at = lambda x, z: [[1, 0, 0], [0, 1, 0], [0, 0, 1], [x, 5.0, z]]
        m = {"units": {"tankModels": [{"name": "me", "tm": at(0, 0), "props": {"army": 1}}]},
             "areas": {"wtftd_capture_A": {"tm": at(100, 0)}, "wtftd_capture_B": {"tm": at(900, 0)}, "wtftd_spawn": {"tm": at(1000, 0)}}}
        mission.apply_edits(m, "me", {"add": [{"block": "tankModels", "cls": "t_72a", "x": 950, "z": 0},
                                              {"block": "tankModels", "cls": "t_72a", "x": 950, "z": 0, "behavior": "stay"},
                                              {"block": "ships", "cls": "us_fletcher", "x": 950, "z": 0},
                                              {"block": "tankModels", "cls": "t_72a", "x": 50, "z": 0, "routeSpeed": 25}],
                                      "areas": {"wtftd_capture_A": {"x": 960, "z": 10}}})
        free, stay, slow = m["units"]["tankModels"][1:]
        spot = lambda name, x, z: [mission._spot(name, [x, 5.0, z])[0], 5.0, mission._spot(name, [x, 5.0, z])[1]]
        # A, moved next to it: to its own spot in A (not the centre all of them pushed each other round, #30)
        self.assertEqual([w["tm"][3] for w in free["way"].values()], [spot("wtftd_unit_01", 960, 10)])
        self.assertTrue(10 <= math.dist(free["way"]["wtftd_unit_01_wp_01"]["tm"][3], [960, 5, 10]) <= 26)
        self.assertEqual([w["props"]["speed"] for w in free["way"].values()], [mission.ZONE_SLOW_SPEED])  # already near: slow in
        self.assertEqual(free["way"]["wtftd_unit_01_wp_01"]["props"]["waypointReachedDist"], mission.SPOT_REACHED)
        # the side's second Free tank: B, the zone no other of its side heads for (#32); the speed picked up to 60 m
        # before its spot, then slowly into it
        way = [w["tm"][3] for w in slow["way"].values()]
        self.assertEqual(way[-1], spot("wtftd_unit_04", 900, 0))
        self.assertAlmostEqual(math.dist(way[0], way[1]), mission.ZONE_SLOW)
        self.assertEqual([w["props"]["speed"] for w in slow["way"].values()], [25.0, mission.ZONE_SLOW_SPEED])
        self.assertFalse(stay["way"])
        self.assertFalse(m["units"]["ships"]["way"])

    def test_after_its_zone_the_next_one_not_held(self):
        from wtftd import mission
        at = lambda x, z: [[1, 0, 0], [0, 1, 0], [0, 0, 1], [x, 5.0, z]]
        m = {"units": {"tankModels": [{"name": "me", "tm": at(0, 0), "props": {"army": 1}}]},
             "areas": {f"wtftd_capture_{k}": {"tm": at(x, 0)} for k, x in (("A", 0), ("B", 400), ("C", 1000))}}
        mission.apply_edits(m, "me", {"add": [{"block": "tankModels", "cls": "t_72a", "x": 380, "z": 500}]})
        tr = m["triggers"]
        look = tr["wtftd_wtftd_unit_01_B"]  # in B, B ours: then A (nearer), then C
        self.assertEqual(look["conditions"]["unitWhenInArea"]["target"], "wtftd_capture_B")
        self.assertEqual(look["conditions"]["missionIsZoneCaptured"], {"target": "wtftd_capture_B", "army": 2})
        self.assertEqual(look["actions"]["triggerActivate"]["target"], "wtftd_wtftd_unit_01_B_1")
        first, last = tr["wtftd_wtftd_unit_01_B_1"], tr["wtftd_wtftd_unit_01_B_2"]
        self.assertFalse(first["is_enabled"])
        self.assertEqual(first["conditions"]["missionIsZoneCaptured"]["target"], "wtftd_capture_A")
        self.assertEqual(first["else_actions"]["unitSetRoute"]["route"], "wtftd_wtftd_unit_01_B_to_A")
        # given once per stay (again every look, it went back to the route's first point and round): B's look stops,
        # the other zones' wait for it
        self.assertEqual(first["else_actions"]["triggerDisable"], {"target": "wtftd_wtftd_unit_01_B"})
        self.assertEqual(first["else_actions"]["triggerEnable"], {"target": ["wtftd_wtftd_unit_01_A", "wtftd_wtftd_unit_01_C"]})
        self.assertEqual(first["actions"]["triggerActivate"]["target"], "wtftd_wtftd_unit_01_B_2")
        self.assertEqual((last["else_actions"]["unitSetRoute"]["route"], last["actions"]), ("wtftd_wtftd_unit_01_B_to_C", {}))
        way = list(m["wayPoints"]["wtftd_wtftd_unit_01_B_to_C"]["way"].values())  # from B's centre, slowly to its spot in C
        sx, sz = mission._spot("wtftd_unit_01", [1000.0, 5.0, 0.0])
        self.assertEqual(way[-1]["tm"][3], [sx, 5.0, sz])
        self.assertAlmostEqual(math.dist(way[0]["tm"][3], way[1]["tm"][3]), mission.ZONE_SLOW)
        self.assertEqual([w["props"]["speed"] for w in way], [mission.FREE_SPEED, mission.ZONE_SLOW_SPEED])
        # straight, as the game's own ground routes: with the pathfinder wheeled vehicles circled (#30, in game)
        self.assertFalse(any(w["props"]["canUsePathFinder"] for w in way))
        self.assertEqual({w["props"]["moveType"] for w in way}, {"MOVETO_STRAIGHT"})
        solid = m["triggers"]["wtftd_editor"]["actions"]["unitSetProperties"]
        self.assertIn({"object": ["wtftd_unit_01"], **mission.SOLID}, solid if isinstance(solid, list) else [solid])
        self.assertTrue(mission.SOLID["movementTraceRI"] and mission.SOLID["destroyRIByCollision"])
        again = m["triggers"]["wtftd_solid"]  # and every few seconds: something in the battle undoes it
        self.assertEqual(again["actions"]["unitSetProperties"], {"object": ["wtftd_unit_01"], **mission.SOLID})
        self.assertTrue(again["props"]["enableAfterComplete"])

    def test_no_zone_no_route(self):
        from wtftd import mission
        m = {"units": {"tankModels": {"name": "me", "tm": [[1, 0, 0], [0, 1, 0], [0, 0, 1], [0, 0, 0]], "props": {"army": 1}}}}
        mission.apply_edits(m, "me", {"add": [{"block": "tankModels", "cls": "t_72a", "x": 50, "z": 0}]})
        self.assertFalse(m["units"]["tankModels"][1]["way"])


def battle_map():
    """A ground battle map as builder.build_battle_scenarios writes one (the real ones live in data/, not in CI)."""
    at = lambda x, z: [[40.0, 0, 0], [0, 30.0, 0], [0, 0, 40.0], [x, 8.0, z]]
    return {"mission_settings": {"player": {"army": 1, "wing": "t1_player01"}, "mission": {"type": "singleMission", "level": "levels/x.bin"}},
            "units": {"tankModels": {"name": "t1_player01", "tm": [[1, 0, 0], [0, 1, 0], [0, 0, 1], [0, 8.0, 0]], "unit_class": "",
                                     "props": {"army": 1}, "way": {}}},
            "areas": {"wtftd_spawn": {"tm": at(0, 0)}, "wtftd_capture_A": {"tm": at(350, 500)}, "wtftd_capture_B": {"tm": at(0, 500)},
                      "wtftd_capture_C": {"tm": at(-400, 500)}, "wtftd_enemy_spawn": {"tm": at(0, 1000)}},
            "triggers": {"isCategory": True, "is_enabled": True}}


class CaptureZones(unittest.TestCase):
    """Issue #28: on a ground battle map, in a tank, A, B, C are capture zones with tickets."""

    def test_battle_map_in_a_tank(self):
        from wtftd import mission
        m = battle_map()
        mission.apply_capture_zones(m)
        marks = m["triggers"]["wtftd_capture"]["actions"]["missionMarkAsCaptureZone"]
        self.assertEqual([z["target"] for z in marks], ["wtftd_capture_A", "wtftd_capture_B", "wtftd_capture_C"])
        self.assertTrue(all(z["army"] == 0 and z["useHUDMarkers"] and not z["onlyPlayersCanCapture"] and not z["playAirfieldSound"] for z in marks))
        circles = {u["name"]: u for u in m["units"]["objectGroups"] if u.get("unit_class") == "capture_zone_circle"}
        self.assertEqual([z["markUnits"] for z in marks], ["wtftd_cz_circle_A", "wtftd_cz_circle_B", "wtftd_cz_circle_C"])
        self.assertEqual(circles["wtftd_cz_circle_B"]["tm"][3], m["areas"]["wtftd_capture_B"]["tm"][3])  # on its zone
        self.assertTrue(m["mission_settings"]["mission"]["gt_mp_capture"] and m["mission_settings"]["mission"]["gt_mp_tickets"])
        self.assertEqual(m["mission_settings"]["mission"]["scoreLimit"], mission.TICKETS)
        self.assertNotIn("ctaCaptureZoneDominationPenalty", m["mission_settings"]["mission"])  # the game's own loss
        for loss, got in (("slow", 14), ("vslow", 7), ("none", None), ("x", None)):  # the map's Ticket loss
            m = battle_map()
            mission.apply_capture_zones(m, loss)
            self.assertEqual(m["mission_settings"]["mission"].get("ctaCaptureZoneDominationPenalty"), got)
            self.assertTrue(m["mission_settings"]["mission"]["gt_mp_tickets"] and m["mission_settings"]["mission"]["gt_mp_capture"])
            refill = m["triggers"].get("wtftd_tickets_refill")
            self.assertEqual(bool(refill), loss == "none")  # none: both sides topped up
            if refill:
                self.assertEqual([(x["team"], x["value"], x["valueSystem"]) for x in refill["actions"]["gameMPChangeScore"]],
                                 [("A", mission.REFILL_PCT, "percentage"), ("B", mission.REFILL_PCT, "percentage")])

    def test_only_in_a_tank_on_a_map_with_zones(self):
        from unittest import mock
        from wtftd import mission
        with mock.patch.object(mission, "load_scenario", side_effect=lambda sid: battle_map()):
            air = {"scenario": "battle_x_a_air", "vehicle": "p_51d_5", "block": "armada"}
            self.assertNotIn("missionMarkAsCaptureZone", mission.build(air)[1])
            tank = {"scenario": "battle_x_a_ground", "vehicle": "us_m4a2_sherman", "block": "tankModels", "ticketLoss": "none"}
            text = mission.build(tank)[1]
        self.assertIn("missionMarkAsCaptureZone", text)
        self.assertIn("wtftd_tickets_refill", text)  # the map's Ticket loss reaches the mission
        m = {"areas": {"spawn": {"tm": []}}, "triggers": {"isCategory": True}}
        mission.apply_capture_zones(m)
        self.assertNotIn("wtftd_capture", m["triggers"])


class BackHome(unittest.TestCase):
    """Issue #31: with Targets come back, an enemy tank added in the editor comes back at its start, not in place."""

    def test_added_enemy_tanks_respawn_at_their_start(self):
        from wtftd import mission
        m = battle_map()
        at = lambda x: [[1, 0, 0], [0, 1, 0], [0, 0, 1], [x, 8.0, 900]]
        m["units"]["tankModels"] = [m["units"]["tankModels"], {"name": "target", "tm": at(50), "unit_class": "t_72a", "props": {"army": 2}}]
        mission.apply_edits(m, "t1_player01", {"add": [{"block": "tankModels", "cls": "t_72a", "x": 100, "z": 900},
                                                       {"block": "tankModels", "cls": "m1a1", "x": 200, "z": 900, "side": "ally"}]})
        start = [float(c) for c in m["units"]["tankModels"][2]["tm"][3]]
        mission.apply_hotkeys(m, "t1_player01", {"targetsBack": True}, False, None, None)
        tr = m["triggers"]
        self.assertEqual(tr["wtftd_targets_back"]["actions"]["unitRestore"]["target"], ["target"])  # the scenario's: in place
        home = tr["wtftd_home_wtftd_unit_01"]
        self.assertEqual(home["conditions"]["unitWhenCountMatches"]["object"], "wtftd_unit_01")
        self.assertEqual(home["actions"]["unitRespawn"]["target"], "wtftd_home_wtftd_unit_01")
        self.assertEqual(m["areas"]["wtftd_home_wtftd_unit_01"]["tm"][3], start)  # where it started
        self.assertEqual(home["actions"]["unitSetProperties"]["ignoreCollisions"], False)  # still solid on coming back
        self.assertNotIn("wtftd_home_wtftd_unit_02", tr)  # allies don't come back
        # its route given back 1 s after it comes back (the game doesn't drive it again): a copy of its own
        go = tr["wtftd_home_wtftd_unit_01_go"]
        self.assertFalse(go["is_enabled"])
        self.assertEqual(home["actions"]["triggerActivate"]["target"], "wtftd_home_wtftd_unit_01_go")
        self.assertEqual(go["actions"]["unitSetRoute"]["route"], "wtftd_homeway_wtftd_unit_01")  # not the area's name
        own = [w["tm"][3] for w in m["units"]["tankModels"][2]["way"].values()]
        self.assertEqual([w["tm"][3] for w in m["wayPoints"]["wtftd_homeway_wtftd_unit_01"]["way"].values()], own)
        self.assertTrue(own)
        looks = go["actions"]["triggerEnable"]["target"]  # the zones it left are looked at again (each route given once)
        self.assertTrue(looks and all(n.startswith("wtftd_wtftd_unit_01_") and n in tr for n in looks))
        m2 = battle_map()
        mission.apply_edits(m2, "t1_player01", {"add": [{"block": "tankModels", "cls": "t_72a", "x": 100, "z": 900}]})
        mission.apply_hotkeys(m2, "t1_player01", {}, False, None, None)
        self.assertFalse([n for n in m2["triggers"] if n.startswith("wtftd_home_")])  # only with Targets come back


class Fight(unittest.TestCase):
    """Free (AI) tanks of both sides on a battle map get orders to attack each other, the player in the allies' squad."""

    def test_both_sides_attack_each_other(self):
        from wtftd import mission
        m = battle_map()
        mission.apply_edits(m, "t1_player01", {"add": [{"block": "tankModels", "cls": "t_72a", "x": 100, "z": 900},
                                                       {"block": "tankModels", "cls": "m1a1", "x": 200, "z": 300, "side": "ally"},
                                                       {"block": "tankModels", "cls": "t_72a", "x": 300, "z": 900, "behavior": "stay"}]})
        squads = {sq["name"]: sq["props"]["squad_members"] for sq in m["units"]["squad"]}
        self.assertEqual(squads, {"wtftd_side_2": ["wtftd_unit_01"], "wtftd_side_1": ["wtftd_unit_02", "t1_player01"]})
        orders = m["triggers"]["wtftd_fight"]["actions"]["unitAttackTarget"]
        self.assertEqual([(o["object"], o["target"]) for o in orders],
                         [(["wtftd_unit_01"], "wtftd_side_1"), (["wtftd_unit_02"], "wtftd_side_2")])
        self.assertTrue(m["triggers"]["wtftd_fight"]["props"]["enableAfterComplete"])  # given again

    def test_not_with_one_side_or_no_zones(self):
        from wtftd import mission
        m = battle_map()
        mission.apply_edits(m, "t1_player01", {"add": [{"block": "tankModels", "cls": "t_72a", "x": 100, "z": 900}]})
        self.assertNotIn("wtftd_fight", m["triggers"])
        m = battle_map()
        m["areas"] = {"wtftd_spawn": m["areas"]["wtftd_spawn"]}
        mission.apply_edits(m, "t1_player01", {"add": [{"block": "tankModels", "cls": "t_72a", "x": 100, "z": 900},
                                                       {"block": "tankModels", "cls": "m1a1", "x": 200, "z": 300, "side": "ally"}]})
        self.assertNotIn("wtftd_fight", m["triggers"])


class WhenDestroyed(unittest.TestCase):
    """An added tank's own "When destroyed: Comes back at its start" and its delay, allies included, without the cheat."""

    def test_own_setting_and_delay(self):
        from wtftd import mission
        m = battle_map()
        mission.apply_edits(m, "t1_player01", {"add": [
            {"block": "tankModels", "cls": "t_72a", "x": 100, "z": 900, "respawn": 45},
            {"block": "tankModels", "cls": "m1a1", "x": 200, "z": 900, "side": "ally", "respawn": 5},
            {"block": "tankModels", "cls": "t_72a", "x": 300, "z": 900, "respawn": 30, "wave": 2},
            {"block": "tankModels", "cls": "t_72a", "x": 400, "z": 900}]})
        tr = m["triggers"]
        self.assertEqual(tr["wtftd_home_wtftd_unit_01"]["actions"]["wait"]["time"], 45.0)
        self.assertEqual(tr["wtftd_home_wtftd_unit_02"]["actions"]["wait"]["time"], 5.0)  # an ally too
        self.assertNotIn("wtftd_home_wtftd_unit_03", tr)  # a wave brings its units itself
        self.assertNotIn("wtftd_home_wtftd_unit_04", tr)  # stays destroyed
        mission.apply_hotkeys(m, "t1_player01", {"targetsBack": True}, False, None, None)
        self.assertEqual(tr["wtftd_home_wtftd_unit_01"]["actions"]["wait"]["time"], 45.0)  # its own delay kept
        self.assertEqual(tr["wtftd_home_wtftd_unit_04"]["actions"]["wait"]["time"], mission.TARGETS_BACK_EVERY)  # the cheat's


class Placeholders(unittest.TestCase):
    """Issue #24: an imported multiplayer mission's player slots (dummy_plane) aren't vehicles to edit."""

    def test_player_slots_are_placeholders(self):
        from unittest import mock
        from wtftd import mission
        m = battle_map()
        ident = lambda x: [[1, 0, 0], [0, 1, 0], [0, 0, 1], [x, 5.0, 0]]
        m["units"]["armada"] = [{"name": "t1_player02", "tm": ident(10), "unit_class": "dummy_plane", "props": {"army": 1}},
                                {"name": "bomber", "tm": ident(20), "unit_class": "b_17g", "props": {"army": 2}}]
        with mock.patch.object(mission, "load_scenario", return_value=m), mock.patch.object(mission, "zone_info", return_value=None, create=True):
            units = {u["name"]: u for u in mission.scenario_units("usr_x")["units"]}
        self.assertEqual((units["t1_player02"].get("slot"), units["t1_player02"]["edit"]), (1, False))
        self.assertEqual((units["bomber"].get("slot"), units["bomber"]["edit"]), (None, True))


class ZoneRoles(unittest.TestCase):
    def test_what_each_zone_gets(self):
        from unittest import mock
        ident = [[1, 0, 0], [0, 1, 0], [0, 0, 1], [0, 0, 0]]
        mission = {"mission_settings": {"player": {"wing": "me"}},
                   "areas": {n: {"tm": ident} for n in ("spawn_area01", "spawn_area02", "tank_zone", "reload")}}
        template = {
            "variables": {"air_spawn": "spawn_area0", "player": ""},
            "units": {"tankModels": [{"name": "t1"}, {"name": "t2"}], "squad": [{"name": "sq", "props": {"squad_members": ["t1", "t2"]}}]},
            "triggers": {"isCategory": True,
                         "a": {"actions": {"varSetString": {"value": "me", "var": "player"}, "varAddString": {"var": "air_spawn", "input_var": "n"}}},
                         "b": {"actions": {"unitRespawn": {"object": "@player", "target": "@air_spawn"}}},
                         "c": {"actions": {"unitRespawn": {"object": "sq", "target": "tank_zone"}}},
                         "d": {"actions": {"unitRespawn": {"object": "@player", "target": "@later"}}}}}
        with mock.patch.object(builder, "_import_chain", return_value=[mission, template]):
            r = builder.zone_roles(mission)
        self.assertEqual(r["player"], ["spawn_area01", "spawn_area02"])
        self.assertEqual(r["spawns"]["tank_zone"], ["t1", "t2"])
        self.assertTrue(r["playerOther"])  # @later: only known while the mission runs


class FreeTankSpeed(unittest.TestCase):
    """At 200 km/h the Free (AI) tanks drove through walls: the server gives each its own top speed."""

    def test_top_speed_unless_one_is_picked(self):
        from unittest import mock
        from wtftd import server
        vehicles = {"us_m4a2_sherman": {"id": "us_m4a2_sherman", "c": "ground", "s": {"spd": 47}}}
        add = [{"block": "tankModels", "cls": "us_m4a2_sherman"}, {"block": "tankModels", "cls": "us_m4a2_sherman", "routeSpeed": 20},
               {"block": "tankModels", "cls": "us_m4a2_sherman", "behavior": "stay"}, {"block": "tankModels", "cls": "unknown"}]
        with mock.patch.object(server.STATE, "get_vehicles", return_value=vehicles):
            body, _ = server._prepare_ai({"edits": {"add": add}})
        self.assertEqual([a.get("routeSpeed") for a in body["edits"]["add"]], [47, 20, None, None])
        self.assertNotIn("routeSpeed", add[0])  # the saved setup keeps what the app sent


if __name__ == "__main__":
    unittest.main()


class FillWithAI(unittest.TestCase):
    """Issue #32: a battle map's multiplayer tank spawn points, for the editor's Fill with AI."""

    def test_every_spawn_of_the_side_in_turn(self):
        at = lambda x, z, yaw=0: {"tm": [[math.cos(math.radians(yaw)), 0, math.sin(math.radians(yaw))], [0, 1, 0],
                                         [-math.sin(math.radians(yaw)), 0, math.cos(math.radians(yaw))], [x, 8.0, z]]}
        areas = {**{f"t1_tankSpawn02_zone{i:02d}": at(i * 10, 400) for i in range(1, 6)},  # the side's second spawn
                 **{f"t1_tankSpawn01_zone{i:02d}": at(i * 10, 0, 90) for i in range(1, 6)},
                 **{f"t1_tankSpawn_realistic_zone{i:02d}": at(i * 10, 50) for i in range(1, 6)},  # another mode
                 **{f"t2_tankSpawn01_zone{i:02d}": at(i * 10, 1000, -90) for i in range(1, 6)},
                 **{f"t1_air_spawn{i:02d}": at(0, 0) for i in range(1, 6)}}  # aircraft: not tanks
        slots = builder.battle_slots(areas, {1: [0, 8, 0], 2: [0, 8, 1000]})
        # realistic battles' spawns when the map has them, as most battles
        self.assertEqual({p[2] for p, _ in slots[1]}, {50})
        del_rb = {n: a for n, a in areas.items() if "realistic" not in n}
        slots = builder.battle_slots(del_rb, {1: [0, 8, 0], 2: [0, 8, 1000]})
        # both spawns, in turn, the main one (nearest the side's spawn marker) first, as a team spreads
        self.assertEqual([(p[0], p[2]) for p, _ in slots[1]][:4], [(10, 0), (10, 400), (20, 0), (20, 400)])
        self.assertEqual(len(slots[1]), 10)
        self.assertEqual(slots[1][0][1], 90.0)
        self.assertEqual({p[2] for p, _ in slots[2]}, {1000})

    def test_for_the_editor_not_the_game(self):
        from unittest import mock
        from wtftd import mission
        m = battle_map()
        m["areas"]["wtftd_slot_ally_01"] = {"type": "Sphere", "tm": [[4, 0, 0], [0, 4, 0], [0, 0, 4], [10, 8, 5]]}
        m["areas"]["wtftd_slot_enemy_01"] = {"type": "Sphere", "tm": [[0, 0, 4], [0, 4, 0], [-4, 0, 0], [10, 8, 995]]}
        with mock.patch.object(mission, "load_scenario", return_value=m):
            data = mission.scenario_units("battle_x_a_ground")
        self.assertEqual(data["slots"], {"ally": [{"x": 10.0, "y": 8.0, "z": 5.0, "yaw": 0.0}], "enemy": [{"x": 10.0, "y": 8.0, "z": 995.0, "yaw": 90.0}]})
        self.assertFalse([z for z in data["areas"] if z["name"].startswith("wtftd_slot_")])
        with mock.patch.object(mission, "load_scenario", return_value=battle_map() | {"areas": {**battle_map()["areas"], **{k: v for k, v in m["areas"].items() if k.startswith("wtftd_slot_")}}}):
            _, text = mission.build({"scenario": "battle_x_a_ground", "vehicle": "t_72a", "block": "tankModels", "fileName": "wtftd_t"})
        self.assertNotIn("wtftd_slot_", text)


class SpreadOut(unittest.TestCase):
    """Issue #32: a side's Free tanks share the zones out (all to the nearest, they queued at the same corner)."""

    def test_each_side_round_the_zones(self):
        from wtftd import mission
        m = battle_map()
        add = [{"block": "tankModels", "cls": "t_72a", "x": 20 * i, "z": 0, "side": "ally"} for i in range(5)]
        add += [{"block": "tankModels", "cls": "t_72a", "x": 20 * i, "z": 1000} for i in range(2)]
        mission.apply_edits(m, "t1_player01", {"add": add})
        zone = {n: min("ABC", key=lambda k: math.dist(w["tm"][3][::2], m["areas"][f"wtftd_capture_{k}"]["tm"][3][::2]))
                for n, w in ((u["name"], list(u["way"].values())[-1]) for u in m["units"]["tankModels"] if u.get("way"))}
        self.assertEqual([zone[f"wtftd_unit_{i:02d}"] for i in range(1, 6)], ["B", "A", "C", "B", "A"])  # nearest first, then round
        self.assertEqual([zone["wtftd_unit_06"], zone["wtftd_unit_07"]], ["B", "A"])  # the other side counts its own


SPREAD = """
const src = require('fs').readFileSync(process.argv[1], 'utf8');
eval(src.match(/function edSpread[\\s\\S]*?\\r?\\n}\\r?\\n/)[0]);
const line = Array.from({ length: 16 }, (_, i) => ({ x: i * 15, z: 0 }));  // a spawn's points, 15 m apart
const xs = (n, gap) => edSpread(line, n, gap).map(p => p.x);
console.log(JSON.stringify([xs(4, 0), xs(4, 40), xs(8, 100), xs(30, 0).length]));
"""


@unittest.skipUnless(__import__("shutil").which("node"), "node not installed")
class FillSpacing(unittest.TestCase):
    """Issue #32: Fill with AI's spacing picks the map's spawn points at least that far apart."""

    def test_spacing(self):
        import json, subprocess
        from pathlib import Path
        out = json.loads(subprocess.run(["node", "-e", SPREAD, str(Path(__file__).resolve().parent.parent / "web" / "editor.js")],
                                        capture_output=True, encoding="utf-8", check=True).stdout)
        self.assertEqual(out[0], [0, 15, 30, 45])  # 0: the game's points in turn
        self.assertEqual(out[1], [0, 45, 90, 135])  # every third point, 45 m >= 40
        self.assertEqual(out[2][:3], [0, 105, 210])  # too few that far: then the farthest from those taken
        self.assertEqual(len(set(out[2])), 8)
        self.assertEqual(out[3], 16)  # no more than the points


class SpawnRoom(unittest.TestCase):
    """Issue #32: the ground round a side's spawn points, for Fill with AI's spacing: on the navmesh, off walls."""

    def test_room(self):
        from wtftd import mission

        class Mesh:  # ground west of a wall at x = 100
            on_mesh = staticmethod(lambda x, z: x < 100)

        pts = [{"x": 50.0, "y": 8.0, "z": 0.0, "yaw": 40.0}, {"x": 65.0, "y": 8.0, "z": 0.0, "yaw": 40.0}]
        room = mission._spawn_room(Mesh(), pts)
        self.assertTrue(room)
        self.assertTrue(all(p["x"] + mission.ROOM_CLEAR < 100 for p in room))  # never against the wall
        near = [min(math.hypot(p["x"] - q["x"], p["z"] - q["z"]) for q in pts) for p in room]
        self.assertEqual(near, sorted(near))  # nearest the spawn first
        self.assertTrue(mission.ROOM_STEP / 2 < near[0] and near[-1] <= mission.ROOM)  # not on a point, not far
        self.assertEqual({p["yaw"] for p in room}, {40.0})
        anywhere = mission._spawn_room(None, pts, 100)  # any ground (AI ground only off): past the wall too, a wider grid
        self.assertTrue(any(p["x"] > 100 for p in anywhere))
        self.assertLessEqual(max(min(math.hypot(p["x"] - q["x"], p["z"] - q["z"]) for q in pts) for p in anywhere), 100)
        self.assertEqual(mission._spawn_room(Mesh(), pts, 0), [])
        self.assertLess(len(mission._spawn_room(None, pts, 10_000)), 1000)  # capped at ROOM_MAX


class Skins(unittest.TestCase):
    """Issue #39: a unit's skin in the mission (props skin), a built-in camouflage or a UserSkins folder."""

    def test_added_unit(self):
        from wtftd import mission
        m = battle_map()
        mission.apply_edits(m, "t1_player01", {"add": [
            {"block": "tankModels", "cls": "ussr_t_90a", "x": 20, "z": 0, "skin": "T_90A_Shinomiya_Kaguya"},
            {"block": "tankModels", "cls": "ussr_t_90a", "x": 40, "z": 0, "skin": "My T-90 skin (v2)"},
            {"block": "tankModels", "cls": "ussr_t_90a", "x": 60, "z": 0, "skin": "../../evil"},
            {"block": "tankModels", "cls": "ussr_t_90a", "x": 70, "z": 0, "skin": ".."},
            {"block": "tankModels", "cls": "ussr_t_90a", "x": 80, "z": 0}]})
        skins = [u["props"].get("skin") for u in m["units"]["tankModels"][1:]]
        self.assertEqual(skins, ["T_90A_Shinomiya_Kaguya", "My T-90 skin (v2)", None, None, None])

    def test_an_ai_copy_keeps_its_skin(self):  # an AI aircraft with weapons of its own is a copy, wtftd_<id>_aiN
        from unittest import mock
        from wtftd import cdk, server
        lo = {"vehicle": "f_15a", "pylons": {"1": "aim9"}}
        add = [{"block": "armada", "cls": "f_15a", "behavior": "follow", "skin": "Ellen", "loadout": dict(lo)},
               {"block": "armada", "cls": "f_15a", "behavior": "follow", "loadout": dict(lo)}]
        with mock.patch.object(server.STATE, "get_vehicles", return_value={"f_15a": {"id": "f_15a", "c": "air"}}), \
                mock.patch.object(server.STATE, "get_details", return_value={"f_15a": {}}), \
                mock.patch.object(server.STATE, "cdk_enabled", return_value=True), \
                mock.patch.object(server.STATE, "settings", return_value={}), \
                mock.patch.object(server.STATE, "get_catalog", return_value={}), \
                mock.patch.object(cdk, "build_files", side_effect=lambda vid, *a, tag="", **k: ({}, "", f"wtftd_{tag}", "pkg_user")):
            body, _ = server._prepare_ai({"edits": {"add": add}})
        self.assertEqual(body["_aiSkins"], [("Ellen", "f_15a", "wtftd_f_15a_ai1")])  # the second has none
