"""Free (AI) tanks' routes round the buildings, on a level's navigation mesh (a Detour tile, wtftd/nav.py, issue #30)."""
import math
import struct
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from wtftd import blk, mission, nav

SIZE = 10.0


def tile(cells, islands=()):
    """A Detour tile of SIZE m square cells (x, z), wound as the game's (clockwise from above), neighbours joined."""
    verts, index, polys = [], {}, []

    def vid(x, z):
        if (x, z) not in index:
            index[(x, z)] = len(verts)
            verts.append((x * SIZE, 0.0, z * SIZE))
        return index[(x, z)]

    for cx, cz in [*cells, *islands]:
        polys.append([vid(cx, cz), vid(cx, cz + 1), vid(cx + 1, cz + 1), vid(cx + 1, cz)])
    edges = {(p[e], p[(e + 1) % 4]): i for i, p in enumerate(polys) for e in range(4)}
    out = struct.pack("<4s14i", nav.MAGIC, nav.VERSION, 0, 0, 0, 0, len(polys), len(verts), 0, 0, 0, 0, 0, 0, 0)
    out += struct.pack("<10f", 3.0, 1.25, 0.1, 0, 0, 0, 100, 10, 100, 0.67)
    out += b"".join(struct.pack("<3f", *v) for v in verts)
    for p in polys:
        nei = [edges.get((p[(e + 1) % 4], p[e]), -1) + 1 for e in range(4)]
        out += struct.pack("<I6H6HHBB", 0, *p, 0, 0, *nei, 0, 0, 1, 4, 0)
    return out


RING = [(x, z) for x in range(3) for z in range(3) if (x, z) != (1, 1)]  # round a building in the middle cell


def through(pts, x0=10.0, x1=20.0):
    """Does the line through these (x, z) points cross the middle cell?"""
    for a, b in zip(pts, pts[1:]):
        for k in range(101):
            x, z = a[0] + (b[0] - a[0]) * k / 100, a[1] + (b[1] - a[1]) * k / 100
            if x0 < x < x1 and x0 < z < x1:
                return True
    return False


class Mesh(unittest.TestCase):
    def setUp(self):
        self.mesh = nav.NavMesh(tile(RING, islands=[(5, 5)]))

    def test_round_the_building(self):
        pts = self.mesh.path((15, 5), (15, 25))
        self.assertEqual((pts[0], pts[-1]), ((15, 5), (15, 25)))
        self.assertFalse(through(pts))
        self.assertEqual(len(pts), 4)  # round the two corners of the building's side
        self.assertTrue(all(math.dist(a, b) > 0.5 for a, b in zip(pts, pts[1:])))  # no corner twice

    def test_corners_moved_off_the_building(self):
        pts = nav.clear_corners(self.mesh, self.mesh.path((15, 5), (15, 25)))
        corners = pts[1:-1]
        self.assertTrue(all(self.mesh.on_mesh(*c) for c in corners))
        self.assertTrue(all(min(abs(c[0] - 10), abs(c[0] - 20)) >= 2 for c in corners))  # off its walls
        self.assertFalse(through(pts))

    def test_ground_only(self):
        self.assertIsNone(self.mesh.find(55, 55, strict=True))  # a roof: an island of its own
        self.assertIn(self.mesh.find(55, 55), self.mesh.ground)
        self.assertIsNone(self.mesh.find(15, 15, strict=True))  # in the building

    def test_from_the_level_chunk(self):
        from compression import zstd
        data = tile(RING)
        chunk = struct.pack("<I", len(data) | 0x40000000) + zstd.compress(data) + b"\0" * 6
        self.assertEqual(len(nav.from_level(chunk).polys), 8)
        self.assertIsNone(nav.from_level(b"\0" * 40))

    def test_clear_line(self):
        self.assertTrue(self.mesh.clear((5, 5), (5, 25)))  # along the left side
        self.assertFalse(self.mesh.clear((5, 5), (25, 25)))  # through the building

    def test_turn(self):
        self.assertAlmostEqual(nav.turn((0, 0), (10, 0), (20, 0)), 0)
        self.assertAlmostEqual(nav.turn((0, 0), (10, 0), (10, 10)), 90)


class ZoneWay(unittest.TestCase):
    def test_a_free_tank_goes_round_and_slows_into_the_zone(self):
        mesh = nav.NavMesh(tile(RING))
        way = list(mission._zone_way("t", 15, 5, [15.0, 2.0, 25.0], 90.0, mesh).values())
        pts = [(15, 5)] + [(w["tm"][3][0], w["tm"][3][2]) for w in way]
        self.assertFalse(through(pts))
        self.assertEqual(way[-1]["tm"][3], [15.0, 2.0, 25.0])
        self.assertEqual(way[-1]["props"]["speed"], mission.ZONE_SLOW_SPEED)
        self.assertTrue(all(w["props"]["speed"] <= 40 for w in way[:2]))  # sharp corners: slower into them
        self.assertTrue(not any(w["props"]["canUsePathFinder"] for w in way))
        self.assertEqual({w["props"]["moveType"] for w in way}, {"MOVETO_STRAIGHT"})

    def test_left_to_the_game_s_pathfinder(self):  # the map setting AI routes: Game's pathfinder
        way = list(mission._zone_way("t", 0, 0, [0.0, 2.0, 100.0], 50.0, nav.Pathfinder(), (0.0, 90.0)).values())
        self.assertEqual([w["tm"][3] for w in way], [[0.0, 2.0, 30.0], [0.0, 2.0, 90.0]])
        self.assertTrue(all(w["props"]["canUsePathFinder"] for w in way))
        self.assertEqual(way[-1]["props"]["waypointReachedDist"], mission.SPOT_REACHED)

    def test_no_mesh_straight_as_before(self):
        way = list(mission._zone_way("t", 0, 0, [0.0, 2.0, 100.0], 50.0).values())
        self.assertEqual([(w["tm"][3], w["props"]["speed"]) for w in way],
                         [([0.0, 2.0, 40.0], 50.0), ([0.0, 2.0, 100.0], mission.ZONE_SLOW_SPEED)])


class OnDemand(unittest.TestCase):
    """A mission reads its level's mesh only for Free (AI) tanks with zones to drive to: some take gigabytes of memory."""

    def setUp(self):
        from compression import zstd
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.game, data = tmp.name, tile(RING)
        mesh = struct.pack("<I", len(data) | 0x40000000) + zstd.compress(data)
        (Path(self.game) / "levels").mkdir()
        (Path(self.game) / "levels" / "x.bin").write_bytes(
            b"DBLD" + bytes(8) + struct.pack("<I", len(mesh) + 4) + b"Lnav" + mesh + struct.pack("<I", 4) + b"\0END")

    def make(self, add=(), zones=(("A", 15, 25), ("B", 15, 200)), block="tankModels", **cfg) -> tuple:
        """A mission made on a level with a building in its middle: (how many meshes were built for it, its units by name)."""
        at = lambda x, z: [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0], [x, 2.0, z]]
        scenario = {"mission_settings": {"player": {"army": 1, "wing": "me"}, "mission": {"type": "singleMission", "level": "levels/x.bin"}},
                    "units": {block: {"name": "me", "tm": at(5, 15), "unit_class": "", "props": {"army": 1}, "way": {}}},
                    "areas": {f"wtftd_capture_{k}": {"tm": at(x, z)} for k, x, z in zones},
                    "triggers": {"isCategory": True, "is_enabled": True}}
        edits = {"add": [{"block": "tankModels", "cls": "t_72a", "x": 15, "y": 2, "z": 5, **a} for a in add], **cfg.pop("edits", {})}
        nav.load.cache_clear()
        with mock.patch.object(mission, "load_scenario", return_value=scenario), mock.patch.object(nav, "NavMesh", wraps=nav.NavMesh) as built:
            _, text = mission.build({"scenario": "x", "vehicle": "t_72a", "block": block, "_gameDir": self.game, "edits": edits, **cfg})
        units = blk.loads(text)["units"]
        return built.call_count, {u["name"]: u for v in units.values() for u in (v if isinstance(v, list) else [v])}

    def route(self, unit: dict) -> list:
        return [(15, 5)] + [(w["tm"][3][0], w["tm"][3][2]) for w in unit["way"].values()]

    def test_left_alone_without_free_tanks(self):
        for case, kw in {"no edits": {}, "an aircraft": {"block": "armada"}, "a ship": {"block": "ships"},
                         "the player's start moved": {"edits": {"player": {"x": 25, "y": 2, "z": 25, "yaw": 0}}},
                         "tanks with orders": {"add": [{"behavior": b} for b in ("stay", "hunt", "follow")]},
                         "a drawn route": {"add": [{"behavior": "route", "route": [{"x": 25, "y": 2, "z": 25}]}]},
                         "a Free aircraft, a ship, an asset": {"add": [{"block": "armada", "cls": "f_14b", "y": 900}, {"block": "ships", "cls": "us_pt6"},
                                                                       {"block": "objectGroups", "cls": "ammunition_box_a"}]},
                         "a tank that isn't added": {"add": [{"cls": "../t_72a"}]}}.items():
            with self.subTest(case):
                self.assertEqual(self.make(**kw)[0], 0)

    def test_left_alone_without_zones(self):  # a Free tank then stays where it is (issue #29)
        built, units = self.make([{}], zones=())
        self.assertEqual(built, 0)
        self.assertFalse(units["wtftd_unit_01"]["way"])

    def test_read_for_free_tanks(self):
        for case, add in {"one": [{}], "an ally": [{"side": "ally"}], "in a wave": [{"wave": 1}],
                          "after one with orders": [{"behavior": "stay", "x": 5}, {}]}.items():
            with self.subTest(case):
                built, units = self.make(add)
                self.assertEqual(built, 1)
                way = self.route(units[f"wtftd_unit_{len(add):02d}"])
                self.assertGreater(len(way), 2)
                self.assertFalse(through(way))  # round the building

    def test_read_once_for_all(self):
        self.assertEqual(self.make([{}, {"side": "ally"}, {"x": 25}])[0], 1)

    def test_not_for_the_game_s_pathfinder(self):
        built, units = self.make([{}], aiRoutes="game")
        self.assertEqual(built, 0)
        self.assertTrue(all(w["props"]["canUsePathFinder"] for w in units["wtftd_unit_01"]["way"].values()))

    def test_no_game_or_no_mesh_straight(self):
        for case, cfg in {"no game": {"_gameDir": ""}, "no such level": {"_gameDir": self.game + "/none"}}.items():
            with self.subTest(case):
                built, units = self.make([{}], **cfg)
                self.assertEqual(built, 0)
                self.assertTrue(through(self.route(units["wtftd_unit_01"])))


if __name__ == "__main__":
    unittest.main()
