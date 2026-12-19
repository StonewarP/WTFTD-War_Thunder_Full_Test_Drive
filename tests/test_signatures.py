"""What 2.63 added to the top tier's cards: radar and IR signatures, the RCS a pylon adds, MITL missiles."""
import unittest

from wtftd import armament as A
from wtftd import builder


class Names:
    """Stands in for builder.WeaponCache: no file, a weapon named after its blk."""
    def get(self, blk):
        return None

    def weapon_name(self, blk):
        return blk.rsplit("/", 1)[-1].removesuffix(".blk").lower()


class Signatures(unittest.TestCase):
    def test_stealth_and_ir(self):
        f35 = {"radarCrossSectionAspectMultFront": 0.006923, "radarCrossSectionAspectMultSide": 0.01384,
               "radarCrossSectionAspectMultRear": 0.069}
        self.assertEqual(builder.signatures(f35), {"rcs": [0.0069, 0.0138, 0.069]})
        heli = {"engineInfraRedBrightnessAspectMultFront": 0.001, "engineInfraRedBrightnessAspectMultSide": 2.604,
                "engineInfraRedBrightnessAspectMultRear": 2.948, "airframeInfraRedBrightnessMult": 190.6}
        self.assertEqual(builder.signatures(heli), {"ir": [0.001, 2.604, 2.948, 190.6]})
        self.assertEqual(builder.signatures({"radarCrossSectionAspectMultFront": 0.1}), {})  # all three or none
        self.assertEqual(builder.signatures({}), {})

    def test_rcs_a_pylon_adds(self):
        missile = lambda rcs=None: {"trigger": "missiles", "blk": "gameData/Weapons/rocketGuns/us_aim_120d.blk", "bullets": 1,
                                    **({"rcs": rcs} if rcs is not None else {})}
        u = {"WeaponSlots": {"WeaponSlot": [{"index": 2, "WeaponPreset": [
            {"name": "aim_120d_x2", "Weapon": [missile(0.0125), missile(0.0125)]},
            {"name": "aim_120d", "Weapon": [missile()]}]}]}}
        opts = builder.weapon_slots(u, Names())[0]["o"]
        self.assertEqual([(o["n"], o.get("rcs")) for o in opts], [("aim_120d_x2", 0.025), ("aim_120d", None)])


class Mitl(unittest.TestCase):
    def test_man_in_the_loop(self):
        p = {"guidanceType": "optical", "guidance": {}, "fpvModeSettings": {"hasFPVMode": True}}
        self.assertEqual(A._stats("agm", "tv", p, {"tnt": 1.0}).get("mitl"), 1)
        self.assertNotIn("mitl", A._stats("agm", "tv", {**p, "fpvModeSettings": {"hasFPVMode": False}}, {"tnt": 1.0}))
        self.assertNotIn("mitl", A._stats("agm", "tv", {"guidanceType": "optical", "guidance": {}}, {"tnt": 1.0}))


if __name__ == "__main__":
    unittest.main()
