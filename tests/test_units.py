"""Units picked in Settings (#38): web/units.js turns the app's metric values into the units shown."""
import json
import shutil
import subprocess
import unittest
from pathlib import Path

WEB = Path(__file__).resolve().parent.parent / "web"
RUN = """
const fs = require('fs'), vm = require('vm');
const out = {};
globalThis.I18N = { num: String };
for (const set of ['metric', 'imperial', 'aviation', 'nonsense']) {
  globalThis.store = { get: (k, d) => (k === 'units' ? set : d), set() {} };
  vm.runInThisContext(fs.readFileSync(process.argv[1], 'utf8').replace(/^const /gm, 'var '));
  out[set] = [ufmt(100, 'km/h'), ufmt(1000, 'm'), ufmt(10, 'vs', 1), ufmt(10, 'm/s', 1), ufmt(1000, 'kg'), udist(5000), udist(300),
    ufmt(5, 'mm'), ufmt(null, 'm'), ulabel('vs'), +ufactor('km/h').toFixed(4), uin(1000, 'm'), +uout(uin(1000, 'm'), 'm').toFixed(1), uin(null, 'km/h'),
    ufmt(58, 't'), ufmt(20, 'hp/t'), ufmt(5000, 'disp')];
}
console.log(JSON.stringify(out));
"""


@unittest.skipUnless(shutil.which("node"), "node not installed")
class Units(unittest.TestCase):
    def test_conversions(self):
        out = json.loads(subprocess.run(["node", "-e", RUN, str(WEB / "units.js")], capture_output=True, encoding="utf-8",
                                        check=True).stdout)
        self.assertEqual(out["metric"], ["100 km/h", "1000 m", "10 m/s", "10 m/s", "1000 kg", "5 km", "300 m", "5 mm", "—", "m/s", 1, 1000, 1000, "", "58 t", "20 hp/t", "5000 t"])
        self.assertEqual(out["imperial"], ["62 mph", "3281 ft", "32.8 ft/s", "32.8 ft/s", "2205 lb", "3.1 mi", "984 ft", "5 mm", "—",
                                           "ft/s", 0.6214, 3281, 1000, "", "64 sh tn", "18 hp/sh tn", "5000 t"])
        self.assertEqual(out["aviation"], ["54 kn", "3281 ft", "1969 ft/min", "32.8 ft/s", "2205 lb", "2.7 nm", "984 ft", "5 mm",
                                           "—", "ft/min", 0.54, 3281, 1000, "", "64 sh tn", "18 hp/sh tn", "5000 t"])
        self.assertEqual(out["nonsense"], out["metric"])  # a value saved by another version: metric


class UnitsInTexts(unittest.TestCase):
    # texts whose value the app formats with its unit (ufmt) or whose field label takes {u}: no metric unit written in
    UNIT_AFTER = r"\{(v|b|m|n|h|far|d)\}\s?(km/h|km|m|kg|м|км/ч|км|кг)(?![A-Za-zА-Яа-я])"
    FORMATTED = ["bn.why.low", "bn.why.late", "bn.why.slow", "bn.why.entry", "bn.why.rate", "bn.why.noStall", "bn.fig.accel",
                 "fl.rep.climbTo", "compare.upTo", "editor.groundHere", "editor.agl", "cg.range.rule", "cg.moving.rule", "cg.heli.rule"]
    DISTANCES = ["editor.fill.gapHint", "editor.fill.lanesHint", "cg.bombing.rule"]  # a fixed distance passed as {d}
    LABELS = ["bn.f.altitude", "bn.f.speed", "bn.f.from", "bn.f.to", "editor.height", "editor.fill.gap", "editor.fill.reach",
              "ammo.penAxis"]

    def test_every_locale(self):
        import re
        for f in sorted((WEB / "locales").glob("*.json")):
            if f.name == "index.json":
                continue
            d = json.loads(f.read_text(encoding="utf-8"))
            for k in self.FORMATTED:
                self.assertIsNone(re.search(self.UNIT_AFTER, d[k]), f"{f.name} {k}: {d[k]}")
            for k in self.LABELS:
                self.assertIn("{u}", d[k], f"{f.name} {k}")
            for k in self.DISTANCES:
                self.assertIn("{d}", d[k], f"{f.name} {k}")

    def test_no_long_dashes(self):  # the project writes "-", never an em or en dash
        for f in sorted((WEB / "locales").glob("*.json")):
            if f.name == "index.json":
                continue
            bad = [k for k, v in json.loads(f.read_text(encoding="utf-8")).items() if isinstance(v, str) and ("\u2014" in v or "\u2013" in v)]
            self.assertEqual(bad, [], f.name)


if __name__ == "__main__":
    unittest.main()
