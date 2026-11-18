"""UI redesign D: places, style guide and shared pieces of web/, read statically or run in node."""
import json
import re
import shutil
import subprocess
import unittest

from wtftd.paths import WEB

LANGS = ("en", "fr", "de", "ru", "pl", "es", "pt", "it", "cs", "zh", "ja")
DONE = ("en", "fr")  # the locales a place task writes; Task 15 sets it to LANGS
LONG = ("—", "–")


def read(name):
    return (WEB / name).read_text(encoding="utf-8")


def rule(css, head):
    """The declarations of the first rule whose whole selector is `head` ('' when none)."""
    m = re.search(r"(?:^|[\n}])\s*" + re.escape(head) + r" \{([^}]*)\}", css)
    return m[1] if m else ""


TOKENS = {
    "--foot-h": "72px",
    "--accent-line": "color-mix(in srgb, var(--accent) 55%, transparent)",
    "--ok-soft": "color-mix(in srgb, var(--ok) 14%, transparent)",
    "--danger-soft": "color-mix(in srgb, var(--danger) 13%, transparent)",
    "--warn-soft": "color-mix(in srgb, var(--warn) 12%, transparent)",
    "--info-soft": "color-mix(in srgb, var(--info) 12%, transparent)",
    "--clan": "#7fd1a8",
    "--fs-xs": "11px", "--fs-sm": "12px", "--fs-md": "13px", "--fs-base": "14px", "--fs-lg": "16px", "--fs-xl": "20px", "--fs-hero": "22px",
    "--sp-1": "4px", "--sp-2": "8px", "--sp-3": "12px", "--sp-4": "16px", "--sp-5": "20px", "--sp-6": "24px", "--sp-8": "32px",
    "--r-xs": "6px", "--r-lg": "16px",
    "--shadow-hover": "0 12px 30px rgba(0, 0, 0, .35)",
}


class StyleGuide(unittest.TestCase):
    css = read("app.css")

    def test_tokens_on_root(self):
        root = rule(self.css, ":root")
        for name, value in TOKENS.items():
            self.assertIn(f"{name}: {value};", root, name)
        self.assertNotIn("--sp-7", self.css)

    def test_light_theme_clan(self):
        light = rule(self.css, ':root[data-theme="light"]')
        self.assertIn("--clan: #1d8a5c;", light)
        self.assertIn("--shadow-hover: 0 10px 24px rgba(20, 30, 45, .12);", light)

    def test_hard_coded_colours_replaced(self):
        flat = re.sub(r"\s+", "", self.css)
        for c in ("rgba(255,100,100,.13)", "rgba(90,184,255,.12)", "rgba(255,181,71,.12)", "rgba(95,207,138,.15)",
                  "rgba(243,179,61,.55)", "#ff8b8b", "#e5484d"):
            self.assertNotIn(c, flat)
        self.assertEqual(self.css.count("#7fd1a8"), 1)
        self.assertIn("#7fd1a8", rule(self.css, ":root"))
        self.assertIn("color: var(--clan);", rule(self.css, ".tcard.clan .tcard-name"))

    def test_fields_and_buttons_share_heights(self):
        fields = "select, input[type=text], input[type=number], input[type=date], input[type=search]:not(.search input)"
        for head in (fields, ".stepper", ".slot select", ".btn"):
            self.assertIn("height: 36px;", rule(self.css, head), head)
        self.assertIn("height: 30px;", rule(self.css, ".btn-sm"))
        self.assertIn("height: 44px;", rule(self.css, ".btn-lg"))

    def test_danger_button_reads_red(self):
        danger = rule(self.css, ".btn-danger")
        self.assertIn("color: var(--danger);", danger)
        self.assertIn("border-color: color-mix(in srgb, var(--danger) 35%, transparent);", danger)
        self.assertLess(self.css.index("\n.icon-btn {"), self.css.index("\n.btn-danger {"))  # an icon Delete reads red too

    def test_folds_open_both_ways(self):
        self.assertIn("display: block;", rule(self.css, ".step.open .step-body, details.step[open] .step-body"))
        self.assertIn("transform: rotate(90deg);", rule(self.css, ".step.open .step-chev, details.step[open] .step-chev"))
        self.assertIn("list-style: none;", rule(self.css, "details.step > summary"))
        self.assertIn("display: none;", rule(self.css, "details.step > summary::-webkit-details-marker"))

    def test_choice_chip_pressed_state(self):
        on = rule(self.css, '.chipbtn.active, .chipbtn[aria-pressed="true"]')
        self.assertIn("background: var(--accent-soft);", on)
        self.assertIn("border-color: var(--accent);", on)
        self.assertIn("color: var(--muted);", rule(self.css, ".chipbtn .n"))

    def test_one_switch_one_on_recipe(self):
        self.assertIn("width: 32px;", rule(self.css, ".switch .sw, .cheat .sw"))
        self.assertEqual(rule(self.css, ".cheat .sw::after"), "")  # the knob is drawn once, by the merged rule
        on = rule(self.css, ".cheat.on, .mod.changed, .opt.active")
        self.assertIn("border-color: var(--accent-line);", on)
        self.assertIn("background: var(--accent-soft);", on)

    def test_components_exist(self):
        for head in (".chip.ok", ".chip.danger", ".chip.fchip", ".tab-count.new", ".field.err", ".field-default",
                     ".foot-left", ".btn-danger-solid", '.btn[aria-pressed="true"]', "details.help > summary"):
            self.assertTrue(rule(self.css, head), head)
        self.assertIn("margin-right: auto;", rule(self.css, ".foot-left"))
        self.assertIn("display: none;", rule(self.css, ".field.err:empty, .field.err[hidden]"))
        foot = rule(self.css, ".dr-foot")
        self.assertIn("min-height: var(--foot-h);", foot)
        self.assertIn("box-sizing: border-box;", foot)
