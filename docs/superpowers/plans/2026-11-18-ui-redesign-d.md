# WTFTD UI redesign D Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Reorganise the WTFTD web UI into five places (Test drive, My library, In battle, My game, Mods) with one tab row each, a 4-step Test drive path (Vehicle, Prepare, Map, Launch), one style guide, one vocabulary and one destructive-action rule, without losing any of the 598 inventory items or any saved user data.

**Architecture:** One router in `web/app.js` (`PLACES`, `placeOf`, `where`, `showView`, `goStep`) replaces `MENUS` and the floating pickbar; existing views, ids and functions are moved into the places and the step bar rather than rewritten, and the drawer becomes the Prepare page by geometry only. Shared pieces have one owner and every place calls them (`toast`, `promptText`, `armed`/`isArmed`/`disarm`, `noGameHTML`, `openSettings`, `where`, `goStep`, `prepSummaries`). Each task is a small move that leaves the app working, guarded by static and node checks in `tests/test_places.py`; the only server change is the Settings route fix.

**Tech Stack:** Python 3.10+ stdlib server (`wtftd/server.py`), vanilla HTML/JS/CSS in `web/` (no framework, no build step), `unittest` with `node` for JS checks, i18n JSON in `web/locales/` (en.json source + 10 locales).

**Spec:** `docs/superpowers/specs/2026-11-18-ui-redesign-d-design.md` (entry), detailed design in `docs/superpowers/specs/2026-11-18-ui-redesign-d/`. Order of authority: `decisions.md`, then `review.md` fixes, then `foundation.md`, then the place documents.

---

## Global Constraints

- Work only in `C:\Users\pierr\Downloads\WTFTD\experimental`, branch `experimental`; commit there, never push; commit messages in English with no Co-Authored-By and no "Generated with" line.
- `python -m unittest discover -s tests -t .` is green at every commit; a task's own tests run first with `python -m unittest tests.test_places -v` (or the file named in the task).
- Vanilla HTML/JS/CSS, no build step, no new dependency; no inline `on*=` and no inline `<script>` in `web/` (`tests/test_safety.py` ThePage); every new control is bound by id or by a delegated `data-*` in JS, once, in a path that works before data exists (the welcome screen returns before `bindUI`).
- No long dash (U+2014, U+2013) in any UI text, doc or commit; only two exceptions: the page `<title>` prefix ("WTFTD", space, U+2014, space, "War Thunder", read by `wtftd/tray.py` and `wtftd/xwindow.py`) and the table "no value" glyph in weapons.js, hangar.js, history.js, changes.js and challenges.js's results table.
- Every UI string is an i18n key; a place task adds its new and changed keys to `web/locales/en.json` and `web/locales/fr.json` with the same `{placeholders}`; Task 15 (Words) completes de, ru, pl, es, pt, it, cs, zh, ja; tasks after Task 15 add every key to all 11 locales.
- Keys that an existing test checks in all 11 locales go into all 11 in the task that adds or changes them: `compare.*` (test_compare), `cg.*`, `nav.challenges`, `share.kind.challenge`, `share.importedHint.*` (test_challenges), `bv.*` (test_best_page), `ch.group.*` (test_patches), the `ov.*`/`overlay.*` keys test_alarms lists.
- `data-i18n` sits on a leaf `<span>`, never on a button that holds an `<svg>` (i18n.js replaces textContent); tooltips use `data-i18n-title`.
- Keep every key a test or the server reads (`nav.challenges`, `nav.best`, `bv.*`, `cg.*`, `compare.*`, `ch.group.*`, `ov.v.*`, `overlay.*`, `editor.enemySpawn`, `editor.battleArea`, `share.kind.challenge`, `share.importedHint.challenge`); never prune unused keys.
- French says "vous" everywhere; French "stock" is "Série" (EN stays "Stock"); French writes "paramètres" in lower case inside a sentence or button; never name other community tools.
- User data stays compatible: `user/*.json` shapes unchanged; `wtftd.*` browser keys keep names and shapes (`filters`, `startView`, `drawerW`, `drawerFull`, `modsTab`, `hangarTab`, `overlayTab`, `flightSel`, `benchSel`, `mission`, `pick`, `mapset`, `theme`, `lang`); a new key only adds (`wtftd.battles`); all 17 old page names keep working through `showView`.
- Every `#view-<name>` keeps its id; each count id appears exactly once in index.html: `#setupCount #myMapCount #missionCount #myWeaponCount #hangarCount #changeCount #modsCount`.
- Server: only the `settings` route change of shell-settings 12.5 (Task 4); nothing else in `wtftd/`.
- Files node tests load alone get no new top-level DOM code: stats.js, compare.js, duel.js, best.js, hangar.js, model3d.js, map3d.js, editor.js, lzdecode.js, and maps.js and library.js (new node tests stub only `S`, `store`, `t`, `$`).
- Script order kept: hangar.js < duel.js < best.js; lzdecode.js < model3d.js < map3d.js; compare.js before model3d.js; `<html translate="no">` and `<meta name="google" content="notranslate">` kept.
- Code goes to Prepare, Map and Launch only through `goStep(name, { vehicle, section })`; no literal `showView('prepare' | 'maps' | 'launch')` in `web/*.js` once Task 8 lands.
- Shared pieces have one owner and are never redefined by a place: `toast`, `toastErr`, `promptText`, `openShareObj`, `openImport`, `importErr`, `armed`, `isArmed`, `disarm`, `disarmOnLeave`, `noGameHTML`, `openSettings`, `where`, `goStep`, `toPicked`, `prepSummaries`, `renderFilterChips`.
- Values: `--foot-h: 72px`; the new rules use only the breakpoints 1960, 1500 and 1220, written `max-width: 1959px`, `1499px`, `1219px` so a 1960 px window shows everything (foundation 3.6), and 1100 (content) and 760, written `max-width: 1100px`, `760px` (existing media queries are left unless a task moves them); control heights 36 / 30 / 44 px; radii 6 / 8 / 12 / 16 / 999 px; type scale 11 / 12 / 13 / 14 / 16 / 20 / 22 px; toasts 6 s plain, 10 s with Undo and for errors; `armed()` 4000 ms, 10000 ms for Mods' vehicle packages.
- My overlay, Flight data and Test bench stay Windows and Linux only (gates on the first `.subtab[data-view=X]`).
- No new feature beyond the spec; keep today's behaviour unless a design document changes it; a known limit gets a `// shortcut: <the limit>, <when to upgrade>` comment.
- Manual checks run in the Edge app window on a scratchpad copy of the app (code from the experimental folder, a copy of its `data/` and `user/`, its `.cache` reached through a junction, its own port), never on this checkout's `user/` (the launch.json previews write into it); game-only behaviours go to `docs/ingame-checklist.md`. In the copy the game folder and `.cache` are the real ones: confirm a delete only on an item the check itself made, and remove what a check installs in the game folder. The copy, from `C:\Users\pierr\Downloads\WTFTD\experimental` (PowerShell; code mirrored at each run, `data/` and `user/` copied once):

  ```powershell
  $copy = Join-Path $env:TEMP 'wtftd-d'
  foreach ($d in 'wtftd', 'web') { robocopy $d (Join-Path $copy $d) /MIR /XD __pycache__ /NFL /NDL /NJH /NJS | Out-Null }
  foreach ($d in 'data', 'user') { if (-not (Test-Path "$copy\$d")) { robocopy $d "$copy\$d" /E /NFL /NDL /NJH /NJS | Out-Null } }
  if (-not (Test-Path "$copy\.cache")) { New-Item -ItemType Junction -Path "$copy\.cache" -Target (Resolve-Path .cache) | Out-Null }
  Push-Location $copy; python -m wtftd --port 8790; Pop-Location
  ```
- README, wiki, screenshots and `docs/demo.gif` are not touched (redone at the merge to main, decisions builder answers 2 and 6).
- Test helpers of `tests/test_places.py`, each defined once by the task named and reused by the later ones (a task never redefines one): `WEB`, `read(name)`, `LANGS`, `DONE` (`("en", "fr")`, `LANGS` from Task 15), `LONG`, `rule(css, head)` (Task 1); `words(lang)`, `marks(s)`, `keys_ok(test, keys, langs=DONE)`, `fn(js, name)` (a top-level function's source from its leading newline, `''` when none), `dialogs(html)` (`{id: inner markup}` of every modal), `submits(markup)` (Task 2); `node(script, *paths)` (raises `AssertionError` with node's stderr; classes using it carry `@unittest.skipUnless(shutil.which("node"), "needs node")`), `places()`, `group(html, place)` (Task 3); `media_blocks(css, width)` (Task 5); `inner(html, id_)`, `JS()` (Task 7); `view_part(name)` (Task 10); `code(name)` (Task 11); `TU`, `TU_IMP` (Task 13); `calls(src, name)` (Task 16).
- Checkpoints: after Task 10 the owner looks at the app (Test drive done); after Task 18, the second look. Tasks 1-10 are Test drive and the frame (foundation 6.7 steps 1-6 plus the shell and the Map step), Tasks 11-14 the other places, Task 15 the words, Tasks 16-17 the destructive rule and icon pass (step 8), Task 18 the inventory pass (step 9).

## Review Focus

1. Typing in Launch's Mission options: `onMissionInput()` ends with `renderLaunch()`, so if `renderLaunch()` ever writes `#missionDlgBody` the title field loses focus at every key; Task 7 pins it with `LaunchStep.test_launch_never_rewrites_mission_options`.
2. Arming across a re-render: `render` rebuilds the list, Chromium fires `focusout` for the removed Delete button, and a naive listener disarms on the first click so the second click only arms again (Mods 7.5 trap, every delete of Mods, My missions, flight logs, bench runs); Task 4 pins it with `ArmedHelper.test_a_removed_button_losing_focus_keeps_it` and `test_focus_moving_inside_the_list_keeps_it`.
3. A stored `wtftd.drawerFull = true` or a wide `wtftd.drawerW` from today's version: the step 1 preview would open as a full window or beat the <= 760 px width rule; Task 8 pins it with `PrepareStep.test_full_window_only_on_prepare` and `test_saved_width_cannot_beat_the_phone_rule`.
4. The Name prompt keeps its last `returnValue`: after one OK, closing the next prompt with Esc or X would still save or rename; Task 2 pins it with `Dialogs.test_prompt_forgets_its_last_answer`.
5. A reload on Prepare (`wtftd.startView = 'prepare'`) whose picked vehicle (`wtftd.pick`) left the game data in an update: `openVehicle` of an unknown id leaves a dead page; Task 8 pins the guard `if (name === 'prepare' && !S.byId.has(S.pick.vehicle)) name = 'vehicles';` with `PrepareStep.test_start_on_prepare_needs_a_known_vehicle`.

---

### Task 1: Style tokens and components (CSS only)

**Goal:** Give today's look its roles: derived colour tokens, type and spacing scales, one height for buttons and fields, one card "on" recipe, one switch, chip variants, choice chips and `details.step` support. No markup and no JS change.

**Design:** foundation 4.1-4.12 (4.3 `--foot-h`), 6.7 step 1. Inventory: visual only; I590 (light theme), I597 (selected card).

**Files:**
- Create: `tests/test_places.py` (module docstring, helpers `WEB`, `read`, `LANGS`, `DONE`, `LONG`, `rule`, class `StyleGuide`)
- Modify: `web/app.css` - `:root` (lines 2-45), the light block (707-740), `.btn` family (78-108), `.search:focus-within` (145), `.switch .sw` (245-251), `.card:hover` (276), `.tagx.hid` (311), `.step*` (362-374), `.opt.active` (384), `.chip*` (396-403), `.slot select` / `.stepper` (421-422), `.field` (460-462), `.dr-foot` (468), `.toast-ic` (550), `.tcard.clan` / `.tcard.removed` (619-621), `.mod.changed` (647), `.cheat*` (675-680), `.chipbtn` (873-875), `.ar-cats .chipbtn .n` (1121), `.ar-tag.nk` (1158), `.we-in input.bad` (1279), `.we-ain input.bad` (1303), `.ch-d.up/.down` (1632-1633)

**Interfaces:**
- Consumes: nothing.
- Produces: CSS tokens on `:root`: `--foot-h: 72px`, `--accent-line: color-mix(in srgb, var(--accent) 55%, transparent)`, `--ok-soft` 14 %, `--danger-soft` 13 %, `--warn-soft` 12 %, `--info-soft` 12 % (same `color-mix` form), `--clan: #7fd1a8` (light `#1d8a5c`), `--fs-xs: 11px`, `--fs-sm: 12px`, `--fs-md: 13px`, `--fs-base: 14px`, `--fs-lg: 16px`, `--fs-xl: 20px`, `--fs-hero: 22px`, `--sp-N` = 4N px for N in 1, 2, 3, 4, 5, 6, 8 (no `--sp-7`), `--r-xs: 6px`, `--r-lg: 16px`, `--shadow-hover` (dark `0 12px 30px rgba(0, 0, 0, .35)`, light `0 10px 24px rgba(20, 30, 45, .12)`); classes `.chip.ok`, `.chip.danger`, `.chip.fchip` (with its 18 px `button`), `.chipbtn.active` and `.chipbtn[aria-pressed="true"]`, `.chipbtn .n`, `.tab-count.new`, `.field.err` (a message line: under a field or in a dialog foot; empty or `hidden` = not shown), `.field-default`, `.foot-left`, `.btn-danger` (text `--danger` always), `.btn-danger-solid` (exists, kept); added: `.btn[aria-pressed="true"]` (the Toggle kind of foundation 4.4, needed by Tasks 8-9), `details.help` and `details.help > summary` (the "How it works" fold of foundation 3.1, used from Task 8 on); selector `.step.open, details.step[open]`; `.dr-foot { min-height: var(--foot-h); box-sizing: border-box }`. Test helper `rule(css, head) -> str`.

- [ ] **Step 1: Write the failing tests**

Create `tests/test_places.py`:

```python
"""UI redesign D: places, style guide and shared pieces of web/, read statically or run in node."""
import json
import re
import shutil
import subprocess
import unittest

from wtftd.paths import WEB

LANGS = ("en", "fr", "de", "ru", "pl", "es", "pt", "it", "cs", "zh", "ja")
DONE = ("en", "fr")  # the locales a place task writes; Task 15 sets it to LANGS
LONG = ("\u2014", "\u2013")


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
```

- [ ] **Step 2: Run them and see them fail**

Run: `python -m unittest tests.test_places -v`
Expected: every `StyleGuide` test FAILS (`'--foot-h: 72px;' not found`, `'rgba(255,100,100,.13)' unexpectedly found`, `'height: 36px;' not found`, `'' is not true : .chip.ok`, ...).

- [ ] **Step 3: Add the tokens**

`web/app.css` `:root`: add every `TOKENS` entry, one per line, exactly as the test reads them (`name: value;`). Light block `:root[data-theme="light"]`: add `--clan: #1d8a5c;` and `--shadow-hover: 0 10px 24px rgba(20, 30, 45, .12);`.

- [ ] **Step 4: Replace the hard-coded colours**

| rule | new declaration |
|---|---|
| `.heart:hover` | `color: var(--danger)` |
| `.search:focus-within` | `border-color: var(--accent-line); box-shadow: 0 0 0 3px var(--accent-soft)` |
| `.tagx.hid` | `background: var(--danger-soft); color: var(--danger)` |
| `.chip.warn` / `.chip.info` | `background: var(--warn-soft)` / `var(--info-soft)` |
| `.toast-ic` | `background: var(--ok-soft)` |
| `.tcard.clan .tcard-name` | `color: var(--clan)` |
| `.tcard.removed .tcard-meta i` | `color: var(--danger)` |
| `.ar-tag.nk` | `color: var(--danger); border-color: color-mix(in srgb, var(--danger) 40%, transparent)` |
| `.we-in input.bad`, `.we-ain input.bad` | `border-color: var(--danger)` (selectors kept) |
| `.ch-d.up` / `.ch-d.down` | `background: var(--warn-soft)` / `var(--info-soft)` |
| `.card:hover` | `box-shadow: var(--shadow-hover)` |
| `.cheat.on`, `.mod.changed`, `.opt.active` | the three rules become one: `.cheat.on, .mod.changed, .opt.active { border-color: var(--accent-line); background: var(--accent-soft); }` |

- [ ] **Step 5: Heights, switch, components**

- Heights: the `select, input[type=text], ...` rule, `.slot select` and `.stepper` go from `height: 34px` to `height: 36px` (`.btn` 36, `.btn-sm` 30, `.btn-lg` 44 already).
- One switch: `.switch .sw`, `.switch .sw::after`, `.switch input:checked + .sw`, `.switch input:checked + .sw::after` gain the `.cheat` twin in the same selector list (`.switch .sw, .cheat .sw { ... }` and so on, today's `.switch` values: 32 x 18, knob 14, translateX(14px)); the four `.cheat .sw*` rules go, leaving only `.cheat .sw { margin-top: 2px; }`.
- Buttons: `.btn-danger:hover` at line 97 moves below `.icon-btn.on svg` and becomes `.btn-danger { color: var(--danger); border-color: color-mix(in srgb, var(--danger) 35%, transparent); }` plus `.btn-danger:hover { color: var(--danger); background: var(--danger-soft); border-color: var(--danger); }`; new `.btn[aria-pressed="true"] { background: var(--accent-soft); border-color: var(--accent); color: var(--accent-2); }`.
- Fields: after `.field-row`: `.field.err { display: block; margin: 0; color: var(--danger); font-size: var(--fs-sm); font-weight: 400; }`, `.field.err:empty, .field.err[hidden] { display: none; }` (`.field` sets `display: flex`, which would beat the `hidden` attribute), `.field-default { display: flex; align-items: center; gap: var(--sp-2); color: var(--muted); font-size: var(--fs-sm); }`, `.foot-left { margin-right: auto; }`.
- Chips: `.chip.ok { background: var(--ok-soft); color: var(--ok); }`, `.chip.danger { background: var(--danger-soft); color: var(--danger); }`, `.chip.fchip { height: 26px; padding: 0 2px 0 8px; gap: 4px; }`, `.chip.fchip button { width: 18px; height: 18px; padding: 0; display: grid; place-items: center; border: 0; border-radius: var(--r-xs); background: transparent; color: var(--muted); }`, `.chip.fchip button:hover { color: var(--text); background: var(--surface-2); }`.
- Choice chips: `.chipbtn` font-size `var(--fs-sm)`; `.chipbtn.active` becomes `.chipbtn.active, .chipbtn[aria-pressed="true"]` (values kept); `.ar-cats .chipbtn .n` becomes `.chipbtn .n { font-size: var(--fs-xs); color: var(--muted); font-weight: 600; }` (`.ar-cats .chipbtn` 30 px size kept).
- `.tab-count.new { background: var(--accent); color: var(--accent-ink); }` after `.tab-count:empty`.
- Help folds (foundation 3.1: `<details class="help">` under a page head; Tasks 8 and 11-14 print them): `details.help { margin: 0 0 var(--sp-3); }`, `details.help > summary { cursor: pointer; color: var(--muted); font-size: var(--fs-sm); }`.
- Folds: `.step.open .step-body` becomes `.step.open .step-body, details.step[open] .step-body`; `.step.open .step-chev` becomes `.step.open .step-chev, details.step[open] .step-chev`; add `details.step > summary { list-style: none; cursor: pointer; }` and `details.step > summary::-webkit-details-marker { display: none; }`.
- `.dr-foot`: add `min-height: var(--foot-h); box-sizing: border-box;` to the existing rule.

- [ ] **Step 6: Run them and see them pass**

Run: `python -m unittest tests.test_places -v` -> all `StyleGuide` tests PASS.
Run: `python -m unittest discover -s tests -t .` -> OK (test_best_page's CSS checks unchanged).

- [ ] **Step 7: Manual check M1 (Look)**

In the scratchpad copy of the app (Global Constraints), both themes: Vehicles (a squadron vehicle name in the tree, a hidden or removed vehicle tag), the drawer (a cheat on and off, a changed characteristic, the foot 72 px tall), Settings, My overlay, What changed (BR up and down chips), the Weapon catalogue (nuclear tag). Nothing moved but control heights; the cheat switch matches the filter switches; Delete buttons read red at rest.

- [ ] **Step 8: Commit**

```bash
git add web/app.css tests/test_places.py
git commit -m "UI D: style tokens and components"
```

---

### Task 2: Dialog template, toasts over dialogs, the Name prompt

**Goal:** One dialog structure (a named X in every head, X and Cancel `type="button" data-close`, the primary the only submit, foot order), toasts drawn inside the topmost open dialog, the Name prompt that forgets its last answer, and the in-dialog messages: Import's error line, Share's in-button answers, the weapon editor's foot line.

**Design:** foundation 3.3, 4.14, 6.7 step 2; shell-settings 8, 10.1-10.5 (feet and X), 12.1 (`promptText`, `toast`, `bindShare`), 12.2 step 1; library 5.3 and 8.4 (weapon editor X/Cancel, `returnValue`, `#weErr`, `close('ok')`, `#weAdvSearch` Enter), 8.8 step 2; review 1; decisions 1, SH Q3, Q5. Inventory: I036, I051, I052, I273-I281, I567, I572, I574, I576, I577, I579, I581, I583, I587 (no inline handler: tests/test_safety.py ThePage stays green).

**Files:**
- Modify: `web/index.html` - the 18 `<dialog class="modal...">` (lines 569-850)
- Modify: `web/app.js` - `[data-close]` listener (103), `toast` / `toastErr` (120-141), `promptText` (1443-1454), `onUninstallClick` (1755)
- Modify: `web/share.js` - `openImport` (65), `bindShare` (71-95), new `importErr`
- Modify: `web/library.js` - catch of `importShared` (316) and `importGameMission` (339)
- Modify: `web/myweapons.js` - `openWeaponEditor` (80), `simpleEditorHTML` (113), `advRowHTML` (171), `advInput` (200), `saveWeaponEditor` (252), `bindMyWeapons` (286-335)
- Modify: `web/app.css` - one rule for the weapon editor's field lines
- Modify: `web/locales/en.json`, `web/locales/fr.json`
- Test: `tests/test_places.py` (helpers `words`, `marks`, `keys_ok`, `fn`, `dialogs`; class `Dialogs`)

**Interfaces:**
- Consumes: `.field.err`, `.foot-left` (Task 1).
- Produces: `toast({ title, sub = '', err = false, actions = [], ms = 6000 }) -> () => void` (same signature; `role="status"`, `role="alert"` when `err`; X `data-tclose`, never `data-close`, titled `action.close`; `#toasts` appended to `toastHost()` before each toast); added: `toastHost() -> Element` (`document.activeElement?.closest('dialog[open]') || [...$$('dialog[open]')].pop() || document.body`), shared by `toast` and one capture `close` listener on `document` that moves `#toasts` to the next host; `toastErr(e)` with `ms: 10000`; `promptText(title, value, okLabel = t('action.save')) -> Promise<string | null>` (`dlg.returnValue = ''` before `showModal()`, input `required` with `prompt.empty`, no `onkeydown`); `importErr(msg) -> void` (share.js; fills `#importErr`, `''` hides it); ids `#importErr`, `#weErr`; changed: `MW.edit.bad` is not added - Save reads the fields on screen (`#weBody input.bad`), because every re-render rebuilds the fields from their last valid values, so a Set would go stale; local `weErr(msg) -> void` in myweapons.js. Test helpers `words(lang) -> dict`, `marks(s) -> set`, `keys_ok(test, keys, langs=DONE) -> None`, `fn(js, name) -> str`, `dialogs(html) -> dict`.

**Review focus 4** (the Name prompt keeps its last `returnValue`) is pinned here by `Dialogs.test_prompt_forgets_its_last_answer`.

- [ ] **Step 1: Write the failing tests**

Add to `tests/test_places.py` (helpers after `rule`, class after `StyleGuide`):

```python
def words(lang):
    return json.loads(read(f"locales/{lang}.json"))


def marks(s):
    return set(re.findall(r"\{\w+\}", s))


def keys_ok(test, keys, langs=DONE):
    """Each key in each language, with English's {placeholders} and no long dash."""
    en = words("en")
    for lang in langs:
        d = words(lang)
        for k in keys:
            with test.subTest(lang=lang, key=k):
                test.assertTrue(k in d, k)  # assertIn would print the whole locale
                test.assertEqual(marks(d[k]), marks(en[k]))
                test.assertFalse(any(c in d[k] for c in LONG), d[k])


def fn(js, name):
    """A top-level function's source, `function name(` to its closing brace at column 0 ('' when none)."""
    m = re.search(r"\n(?:async )?function " + name + r"\(.*?\n}\n", js, re.S)
    return m[0] if m else ""


def dialogs(html):
    """{id: inner markup} of every <dialog class="modal...">."""
    return dict(re.findall(r'<dialog class="modal[^"]*" id="(\w+)">(.*?)</dialog>', html, re.S))


def submits(markup):
    return [b for b in re.findall(r"<button\b[^>]*>", markup) if 'type="button"' not in b]


class Dialogs(unittest.TestCase):
    html = read("index.html")
    app = read("app.js")

    def test_enter_means_the_primary(self):
        for form in re.findall(r'<form method="dialog"[^>]*>(.*?)</form>', self.html, re.S):
            found = submits(form)
            self.assertLessEqual(len(found), 1, found)
            for b in found:
                self.assertIn("btn-primary", b)

    def test_every_modal_has_a_named_x(self):
        found = dialogs(self.html)
        self.assertTrue(found)
        for name, body in found.items():
            buttons = re.findall(r"<button\b[^>]*>", body)
            self.assertTrue(any("data-close" in b and 'data-i18n-title="action.close"' in b for b in buttons), name)
        self.assertNotIn("data-un-close", self.html + self.app)

    def test_dialog_markup_balanced(self):
        for name, body in dialogs(self.html).items():
            self.assertEqual(body.count("<form"), body.count("</form>"), name)
            self.assertEqual(len(re.findall(r"<div\b", body)), body.count("</div>"), name)

    def test_weapon_editor_has_one_submit(self):
        found = submits(dialogs(self.html)["dlgWeaponEdit"])
        self.assertEqual(len(found), 1)
        self.assertIn('id="weSave"', found[0])

    def test_no_i18n_on_an_icon_button(self):
        for tag, inner in re.findall(r'<(\w+)\b[^>]*\sdata-i18n="[^"]*"[^>]*>(.*?)</\1>', self.html, re.S):
            self.assertNotIn("<svg", inner, tag)

    def test_toast_lives_in_the_open_dialog(self):
        self.assertIn("document.activeElement?.closest('dialog[open]') || [...$$('dialog[open]')].pop() || document.body",
                      fn(self.app, "toastHost"))
        self.assertIn("toastHost()", fn(self.app, "toast"))
        self.assertRegex(self.app, r"document\.addEventListener\('close', .*toastHost\(\).*, true\);")

    def test_toast_close_is_not_a_dialog_close(self):
        body = fn(self.app, "toast")
        self.assertIn("data-tclose", body)
        self.assertNotIn("data-close", body)
        self.assertIn("'alert' : 'status'", body)
        self.assertIn("ms: 10000", re.search(r"const toastErr = .*", self.app)[0])

    def test_prompt_forgets_its_last_answer(self):
        body = fn(self.app, "promptText")
        self.assertIn("function promptText(title, value, okLabel = t('action.save'))", body)
        self.assertLess(body.index("dlg.returnValue = '';"), body.index("dlg.showModal()"))
        self.assertNotIn("onkeydown", body)
        self.assertRegex(self.html, r'<input id="promptInput"[^>]*\srequired\b')

    def test_modal_never_transformed(self):
        css = re.sub(r"@media[^{]*\{", "", read("app.css"))
        for sel, decl in re.findall(r"([^{}]+)\{([^}]*)\}", css):
            for part in sel.split(","):
                last = part.split()[-1] if part.split() else ""
                if ".modal" in last and "::backdrop" not in last:
                    self.assertNotRegex(decl, r"(^|[;\s])(transform|filter|backdrop-filter):", part)

    def test_weapon_editor_says_why_in_its_foot(self):
        foot = re.search(r'<div class="modal-foot">(.*?)</div>', dialogs(self.html)["dlgWeaponEdit"], re.S)[1]
        self.assertIn('id="weErr"', foot)
        mw = read("myweapons.js")
        self.assertIn("returnValue = ''", fn(mw, "openWeaponEditor"))
        for bit in ("weErr(t('myw.fixFirst'))", "weErr(t('myw.noChange'))", "dlg.close('ok')", "$('#weBody input.bad')"):
            self.assertIn(bit, mw)

    def test_import_error_shows_in_the_dialog(self):
        self.assertIn('id="importErr"', dialogs(self.html)["dlgImport"])
        self.assertIn("importErr(", fn(read("library.js"), "importShared"))
        self.assertIn("importErr('')", fn(read("share.js"), "openImport"))

    def test_every_page_key_exists(self):
        keys = set(re.findall(r'data-i18n(?:-ph|-title)?="([^"]+)"', self.html))
        self.assertTrue(keys)
        keys_ok(self, sorted(keys))

    def test_dialog_keys(self):
        keys_ok(self, ("myw.fixFirst", "myw.badValue", "myw.noChange", "prompt.empty", "share.fileSavedShort"))
```

- [ ] **Step 2: Run them and see them fail**

Run: `python -m unittest tests.test_places.Dialogs -v`
Expected FAIL: `test_enter_means_the_primary` (Settings' X `value="close"` is a submit without `btn-primary`), `test_every_modal_has_a_named_x` (`False is not true : dlgUninstall`), `test_weapon_editor_has_one_submit` (`3 != 1`), `test_toast_lives_in_the_open_dialog`, `test_toast_close_is_not_a_dialog_close`, `test_prompt_forgets_its_last_answer` (`ValueError: substring not found`), `test_weapon_editor_says_why_in_its_foot`, `test_import_error_shows_in_the_dialog`, `test_every_page_key_exists` (fr `search.placeholder`, `settings.cdkHint`, `settings.languageHint` hold a long dash), `test_dialog_keys` (`'myw.fixFirst' not found`). Already PASS (guards): `test_dialog_markup_balanced`, `test_no_i18n_on_an_icon_button`, `test_modal_never_transformed`.

- [ ] **Step 3: Dialog markup (index.html)**

The X of every `<dialog class="modal...">` reads `<button type="button" class="icon-btn" data-close data-i18n-title="action.close"><svg class="ic"><use href="#i-x"/></svg></button>` (ids kept: `#wpClose` keeps its id and gets the three attributes). Per dialog:

| dialog | change |
|---|---|
| `#dlgUninstall` | X and Cancel: `data-un-close` -> `type="button" data-close` |
| `#dlgSettings` | X (`value="close"`) and Cancel (`value="cancel"`) -> `type="button" data-close` (the rest is Task 4's) |
| `#dlgPreview` | `<form>` -> `<div class="modal-inner">`; `#btnCopyPreview` (with `type="button"`) moves from the head into a new `<div class="modal-foot">` after `#previewText` |
| `#dlgWeapons`, `#dlgMission`, `#dlgMap`, `#dlgLive`, `#dlgFix`, `#dlgSkin`, `#dlgModel`, `#dlgCompare`, `#dlgWcmp` | the X only |
| `#dlgShare` | X; the button row leaves the body for `<div class="modal-foot">`: `#shareFile` (`type="button" class="btn btn-ghost"`, save icon, span `share.file`), then `#shareCopy` (`type="button" class="btn btn-primary"`, span `share.copy`, no `check` icon) |
| `#dlgImport` | X; `<p class="field err" id="importErr" hidden></p>` right after `#importCode`; the button row leaves the body for `<div class="modal-foot">`: the `share.openFile` label (with `#importFile` inside) gets class `foot-left`, then `<button type="button" class="btn btn-ghost" data-close data-i18n="action.cancel"></button>`, then `#importGo` (`type="button"`) |
| `#dlgWeaponEdit` | X and Cancel: `value="cancel" formnovalidate` -> `type="button" data-close`; `<p class="field err foot-left" id="weErr" hidden></p>` first in `.modal-foot`; `#weSave` stays the only submit (`value="ok"`) |
| `#dlgFeedback` | X added after the `app.feedback` title; Cancel `value="cancel"` -> `type="button" data-close` |
| `#dlgPrompt` | X added after `#promptTitle`; Cancel -> `type="button" data-close`; `<input id="promptInput" type="text" spellcheck="false" required>` |
| `#dlgEditor` | X added after `#edDone` (closing = Done = Esc: the editor's own `close` listener runs) |

- [ ] **Step 4: toast, toastErr, promptText, Uninstall (app.js)**

- New, above `toast`: `function toastHost()` returning the host expression of the Interfaces, on three lines (`fn()` needs the closing brace at column 0), comment `// a toast shows over the topmost open dialog (the top layer hides the page), else on the page`.
- Next to the `[data-close]` listener (line 103): `document.addEventListener('close', () => { const host = toastHost(); if ($('#toasts').parentElement !== host) host.appendChild($('#toasts')); }, true);  // a live toast (an Undo) is not hidden with its dialog`.
- `toast`: `el.setAttribute('role', err ? 'alert' : 'status')`; the X is `<button class="icon-btn" data-tclose title="${esc(t('action.close'))}" aria-label="${esc(t('action.close'))}">`, its click test `b.hasAttribute('data-tclose')`; before `appendChild(el)`: `const box = $('#toasts'), host = toastHost(); if (box.parentElement !== host) host.appendChild(box);`.
- `const toastErr = e => toast({ title: t('toast.error', { msg: e.message || e }), err: true, ms: 10000 });`
- `promptText(title, value, okLabel = t('action.save'))`: `$('#promptOk').textContent = okLabel`; `inp.oninput = () => inp.setCustomValidity('')`; `inp.oninvalid = () => inp.setCustomValidity(t('prompt.empty'))`; `dlg.onclose` as today; `dlg.returnValue = '';` with the comment `// a closed dialog keeps its last value: Esc or X after one OK would still answer`, then `dlg.showModal()`; the `onkeydown` line and its comment go (Enter presses the only submit).
- `onUninstallClick`: its first line (`data-un-close`) goes; the global `[data-close]` listener closes the dialog.

- [ ] **Step 5: Import and Share messages (share.js, library.js)**

- share.js: `function importErr(msg)`: `$('#importErr').textContent = msg; $('#importErr').hidden = !msg;`. `openImport()` calls `importErr('')` before `showModal()`.
- `bindShare`: one local `const say = (b, key, ms) => { const s = b.querySelector('span'); s.textContent = t(key); setTimeout(() => { s.textContent = t(s.dataset.i18n); }, ms); };`. `#shareCopy` click: copy as today, then `say($('#shareCopy'), 'action.copied', 1500)` (no toast). `#shareFile` click: `saveShareFile()` then `say($('#shareFile'), 'share.fileSavedShort', 2000)`; `saveShareFile` loses its `share.fileSaved` toast (key left unused).
- library.js `importShared` catch: `catch (e) { if ($('#dlgImport').open) importErr(e.message || String(e)); else toastErr(e); }` (a dropped file has no dialog: toast as today). `importGameMission` catch: same rule with its own message (`share.gameErr.<code>` or `toast.error`); the toast branch keeps `ms: 9000`.

- [ ] **Step 6: The weapon editor (myweapons.js, app.css)**

- Top of the file: `const weErr = msg => { $('#weErr').textContent = msg; $('#weErr').hidden = !msg; };`.
- `openWeaponEditor`: before `showModal()`: `$('#dlgWeaponEdit').returnValue = '';` (a closed dialog keeps its last value) and `weErr('')`.
- `simpleEditorHTML` rows and `advRowHTML` rows end with `<small class="field err"></small>`; app.css `.we-row > .field.err, .we-arow > .field.err { grid-column: 1 / -1; }`.
- The two places that toggle `.bad` (the dialog `input` handler for `data-wefield`, `advInput`) also set the row's `.field.err` text: `t('myw.badValue')` when bad, `''` when not. The `input` handler starts with `weErr('')`.
- `saveWeaponEditor`: the `myw.noChange` toast becomes `weErr(t('myw.noChange')); return false;`.
- Submit handler: after `e.preventDefault()`: `const bad = $('#weBody input.bad'); if (bad) { weErr(t('myw.fixFirst')); bad.focus(); return; }`, then `if (await saveWeaponEditor()) dlg.close('ok');`.
- `bindMyWeapons`: `dlg.addEventListener('keydown', e => { if (e.key === 'Enter' && e.target.id === 'weAdvSearch') e.preventDefault(); });` (Enter while searching would save).

- [ ] **Step 7: Words (en.json, fr.json)**

New: `myw.fixFirst` "Some values aren't valid: fix the ones in red first." / "Certaines valeurs ne sont pas valides : corrigez d'abord celles en rouge."; `myw.badValue` "Not a valid value." / "Valeur non valide."; `prompt.empty` "Type a name first" / "Tapez d'abord un nom"; `share.fileSavedShort` "Saved to Downloads" / "Enregistré dans Téléchargements".
Changed (long dash gone, shell 13 texts; Tasks 4 and 5 find them done): `search.placeholder` "Search a vehicle" / "Rechercher un véhicule"; `settings.languageHint` "WTFTD reloads in the new language. Translations other than English are machine-assisted: corrections are welcome on GitHub." / "WTFTD se recharge dans la nouvelle langue. Les traductions autres que l'anglais sont faites avec l'aide d'une IA : les corrections sont les bienvenues sur GitHub."; `settings.cdkHint` "Test any vehicle, even one you don't own, and change its characteristics. WTFTD only adds files to the game, never replaces one. Not endorsed by Gaijin: at your own risk." / "Essayez n'importe quel véhicule, même non possédé, et changez ses caractéristiques. WTFTD ajoute seulement des fichiers au jeu, n'en remplace aucun. Non approuvé par Gaijin : à vos risques."

- [ ] **Step 8: Run them and see them pass**

Run: `python -m unittest tests.test_places -v` -> `StyleGuide` and `Dialogs` PASS.
Run: `python -m unittest discover -s tests -t .` -> OK (test_safety's no-inline check: `inp.oninput =` is a property, not an attribute).

- [ ] **Step 9: Manual check M2 (Dialogs)**

In the scratchpad copy: the weapon editor with "abc" in a value: "Not a valid value." under the field, Save shows "Some values aren't valid: fix the ones in red first." in its foot and the dialog stays; Enter in the Advanced search does not save; Enter in a value field saves; X and Cancel close without saving. Save a setup through the Name prompt, then open the prompt again and close it with Esc, then with X: nothing saved; Save with an empty name shows "Type a name first". Import a bad code: the red line shows in the dialog. Share: Copy code says "Copied", Save as file says "Saved to Downloads". In the map editor, a "copied" toast shows above the editor and its X leaves the editor open; raise a toast with an action in a dialog, close the dialog: the toast stays on the page. Settings: Enter in the game folder field presses Save, no longer the X (Task 4 then makes Settings live).

- [ ] **Step 10: Commit**

```bash
git add web/index.html web/app.js web/share.js web/library.js web/myweapons.js web/app.css web/locales/en.json web/locales/fr.json tests/test_places.py
git commit -m "UI D: one dialog template, toasts over dialogs, prompt reset"
```

---

### Task 3: Router, five places and the sub-bar

**Goal:** Replace `MENUS` with `PLACES`: five places in the top bar, one sub-bar group per place (the existing `.subtab` buttons and `#moTabs` moved unchanged), constant `--top-h`, unknown page names fall back to `vehicles`, the account pill moves to My battles, Ctrl K and search typing switch to the Vehicle page, What changed's unseen rows show as a dot on My game; the floating pickbar still works. The account pill stays in the top bar and keeps opening My battles (decisions.md, builder answers 3).

**Design:** foundation 1.1-1.5, 2.1-2.3, 2.6 (Ctrl K and search typing only), 4.8, 5.4 (new shared keys and frame keys), 6.1 items 2-3, 6.4, 6.6 (test_best_page, test_places items 1, 4-7), 6.7 step 3; shell-settings 2, 7, 12.2 step 3 (router part); in-battle 1.1, 1.2, 11.1, 11.2 item 3 (`data-hud`); library 8.1 (sub-bar); my-game 1.1, 12.1, 12.4 step 1; mods 7.1 items 1-2 (move only); orphans I005; review 3, 18. Inventory: I002-I027, I048, I087 (keeps working), I245-I247, I309, I310, I321, I322, I352, I353, I361, I362, I387, I388, I401-I407, I584, I588, I595, I598.

**Files:**
- Modify: `web/index.html` - top bar tabs and the `#btnAccount` tooltip (60-83), sub-bar (85-103), `#moTabs` out of `#view-mods` (189), `#ovHudPlace` (339), `#view-battle` head (459-460), `#view-history` head (500)
- Modify: `web/app.js` - `MENUS` (16-17), `#search` input and tab bindings (649-652), Ctrl K (681-684), `menuPages` (691), `showView` head (693-700), `showOnboarding` (1949)
- Modify: `web/app.css` - `--sub-h`/`--top-h` (30-31), `.tabs`/`.tab` (128-133), `@media (max-width: 1000px)` `#accountName` (564), light `.tab.active` (742), `.bt-log` (1466), `.subtabs`/`.subtab` (1482-1488)
- Modify: `web/overlay.js` (77, 597, 860, 862), `web/flight.js` (256), `web/bench.js` (405), `web/battle.js` (`bindBattle`, 54), `web/history.js` (127), `web/changes.js` (`chUnseen`, 270-275)
- Modify: `web/locales/en.json`, `web/locales/fr.json`
- Test: `tests/test_places.py` (helpers `node`, `places`, `group`; classes `Places`, `Router`, `Words`), `tests/test_best_page.py` (`Wiring.test_page_is_wired`)

**Interfaces:**
- Consumes: `toast` (Task 2); `.tab-count.new` (Task 1); test helpers `read`, `rule`, `fn`, `words`, `keys_ok` (Tasks 1-2).
- Produces: `const PLACES = { drive: ['vehicles', 'maps'], library: ['setups', 'mymaps', 'missions', 'myweapons', 'challenges'],` / `ingame: ['overlay', 'flight', 'battle', 'bench'], game: ['hangar', 'history', 'best', 'weapons', 'changes'], mods: ['mods'] };` (two lines, the break after library's array; Task 7 adds `launch`, Task 8 `prepare`); `placeOf(name) -> string | undefined`; `menuPages(place) -> string[]`; `where(page) -> string` (`t('place.' + placeOf(page)) + ' > ' + t(<data-i18n of the page's .subtab leaf>)`, `where('mods')` = `t('place.mods')`); `showView(name) -> void` (same signature; head `if (!placeOf(name)) name = 'vehicles';`, `.tab[data-place]` active, `.ptabs` `.on`, `.subtab` active, `S.menuPage[place] = name`; `pick-on` kept for `vehicles maps mymaps setups missions`); CSS `.ptabs { display: none }`, `.ptabs.on { display: flex }`, `body.onboarding .subtabs > * { visibility: hidden }`, `--top-h: calc(var(--bar-h) + var(--sub-h))` on `:root`; added: `--sub-h: 48px` (foundation 2.1, 4.8), `.tab.has-new` toggled by `chUnseen` and `#changeCount.tab-count.new` (foundation 1.4; no task owned them); attribute `data-hud` (`#ovHudPlace`); id `#btMacNote`; i18n keys `place.drive|library|ingame|game|mods`, `drive.*`, `prepare.title`, `prepare.purpose`, `launch.title`, `filters.open`, `status.running`, `status.notFound`, `battle.macNote`, `vp.*`, the new shared keys `action.done saveLibrary saveTo saved rename armDelete deleted saveChanges undo remove retry reset change clearFilters removeFilter view createAgain openTab openInDrive openSettings setGameDir`, `game.notFound`, `filters.gameMode`, `filters.gameModeHint`, `upg.everywhere`. Test helpers (moved here from Task 4: `node`) `node(script, *paths) -> str`, `places() -> dict`, `group(html, place) -> str`.

- [ ] **Step 1: Write the failing tests**

`tests/test_best_page.py` `Wiring.test_page_is_wired`: the two order assertions become

```python
        game = re.search(r'<div class="ptabs[^"]*" data-place="game"[^>]*>(.*?)</div>', html, re.S)[1]
        self.assertIn('data-view="best"', game)
        ...
        menu = re.search(r"PLACES = \{ drive: \[[^\]]*\], library: \[[^\]]*\],\s*ingame: \[[^\]]*\], game: \[([^\]]*)\]", app)[1]
        self.assertIn("best", menu.replace("'", "").replace(" ", "").split(","))
```

(the `tabs = re.findall(...)` line goes; `id="view-best"`, script order, `bindBest`, `openBestView` and `hgSet` assertions kept as they are).

Add to `tests/test_places.py`:

```python
def node(script, *paths):
    run = subprocess.run(["node", "-e", script, *map(str, paths)], capture_output=True, text=True, encoding="utf-8")
    if run.returncode:
        raise AssertionError(run.stderr)
    return run.stdout


def places():
    """PLACES of app.js, {place: [pages]} in order."""
    block = re.search(r"const PLACES = \{(.*?)\};", read("app.js"), re.S)[1]
    return {p: re.findall(r"'(\w+)'", pages) for p, pages in re.findall(r"(\w+): \[([^\]]*)\]", block)}


def group(html, place):
    """The markup of a place's sub-bar group ('' when none)."""
    m = re.search(r'<div class="ptabs[^"]*" data-place="%s"[^>]*>(.*?)</div>\s*(?=<div class="ptabs|</nav>)' % place, html, re.S)
    return m[1] if m else ""


ORDER = ["drive", "library", "ingame", "game", "mods"]
COUNTS = ("setupCount", "myMapCount", "missionCount", "myWeaponCount", "hangarCount", "changeCount", "modsCount")


class Places(unittest.TestCase):
    html = read("index.html")

    def test_places_in_order(self):
        self.assertEqual(list(places()), ORDER)
        self.assertEqual(re.findall(r'<button class="tab" data-place="(\w+)"', self.html), ORDER)

    def test_every_page_has_its_view_and_one_tab(self):
        for place, pages in places().items():
            grp = group(self.html, place)
            for page in pages:
                self.assertIn(f'id="view-{page}"', self.html)
                if page == "mods":
                    continue
                self.assertEqual(self.html.count(f'data-view="{page}"'), 1, page)
                tab = re.search(r'<button class="subtab[^"]*" data-view="%s"[^>]*>(.*?)</button>' % page, grp, re.S)
                self.assertTrue(tab, page)
                self.assertIn("data-i18n=", tab[1])

    def test_count_ids_once(self):
        for i in COUNTS:
            self.assertEqual(self.html.count(f'id="{i}"'), 1, i)

    def test_window_title_keeps_its_prefix(self):
        tray = (WEB.parent / "wtftd" / "tray.py").read_text(encoding="utf-8")
        prefix = re.search(r'^TITLE = "(.*)"$', tray, re.M)[1]
        self.assertTrue(re.search(r"<title>(.*?)</title>", self.html)[1].startswith(prefix))

    def test_no_tab_group_shows_by_default(self):
        css = read("app.css")
        self.assertIn("display: none;", rule(css, ".ptabs"))
        self.assertIn("display: flex;", rule(css, ".ptabs.on"))
        self.assertNotRegex(self.html, r'class="ptabs[^"]*\bon\b')
        self.assertIn("visibility: hidden;", rule(css, "body.onboarding .subtabs > *"))
        self.assertIn("--top-h: calc(var(--bar-h) + var(--sub-h));", rule(css, ":root"))
        self.assertNotIn("sub-on", css + read("app.js"))

    def test_unknown_page_falls_back_to_vehicles(self):
        app = read("app.js")
        body = fn(app, "showView")
        self.assertLess(body.index("if (!placeOf(name)) name = 'vehicles';"), body.index("S.menuPage["))
        self.assertNotIn("MENUS", app)
        for gone in ("'view-weapons'", "'view-maps'"):  # foundation 6.1 item 4: no CSS reads them
            self.assertNotIn(gone, body)

    def test_place_attribute_only_on_places_and_groups(self):
        tags = re.findall(r"<[^>]*\sdata-place=[^>]*>", self.html)
        self.assertEqual(len(tags), 10)  # five places, five groups
        for tag in tags:
            self.assertRegex(tag, r'class="(tab|ptabs[^"]*)"')
        overlay = read("overlay.js")
        self.assertNotIn("dataset.place", overlay)
        self.assertNotIn("[data-place]", overlay)
        self.assertEqual(len(re.findall(r'<button data-hud="', self.html)), 2)

    def test_platform_gates_hit_the_tab(self):
        for f, page in (("overlay.js", "overlay"), ("flight.js", "flight"), ("bench.js", "bench")):
            self.assertIn(f"$('.subtab[data-view=\"{page}\"]').classList.toggle('hidden'", read(f))
        for f in WEB.glob("*.js"):
            self.assertNotIn("$('[data-view=", f.read_text(encoding="utf-8"), f.name)

    def test_library_tabs_in_order(self):
        grp = group(self.html, "library")
        self.assertEqual(re.findall(r'data-view="(\w+)"', grp), ["setups", "mymaps", "missions", "myweapons", "challenges"])
        self.assertIn('id="missionCount"', re.search(r'data-view="missions".*?</button>', grp, re.S)[0])

    def test_mods_tabs_live_in_the_sub_bar(self):
        tabs = re.search(r'<div id="moTabs"[^>]*>(.*?)</div>', group(self.html, "mods"), re.S)
        self.assertTrue(tabs)
        self.assertNotIn("subtab", tabs[0])
        self.assertIn('id="modsCount"', re.search(r'<button class="tab" data-place="mods".*?</button>', self.html, re.S)[0])

    def test_unseen_changes_show_on_my_game(self):
        self.assertIn('class="tab-count new" id="changeCount"', group(self.html, "game"))
        self.assertIn("$('.tab[data-place=\"game\"]')?.classList.toggle('has-new'", fn(read("changes.js"), "chUnseen"))
        self.assertTrue(rule(read("app.css"), ".tab.has-new::after"))


@unittest.skipUnless(shutil.which("node"), "needs node")
class Router(unittest.TestCase):
    def test_where_names_place_and_tab(self):
        app = read("app.js")
        code = "\n".join((re.search(r"const PLACES = \{.*?\};", app, re.S)[0], re.search(r"const placeOf = .*", app)[0], fn(app, "where")))
        stubs = "const t = k => k; const $ = s => ({ '.subtab[data-view=\"setups\"] [data-i18n]': { dataset: { i18n: 'nav.myVehicles' } } })[s] || null;\n"
        out = node(stubs + code + "\nconsole.log(JSON.stringify([where('setups'), where('mods'), placeOf('inflight') ?? null]));")
        self.assertEqual(json.loads(out), ["place.library > nav.myVehicles", "place.mods", None])


FRAME = ("place.drive", "place.library", "place.ingame", "place.game", "place.mods", "drive.vehicle", "drive.prepare", "drive.map",
         "drive.launch", "drive.chooseOne", "drive.needVehicle", "drive.launchSum", "drive.created", "drive.back", "drive.next.prepare",
         "drive.next.map", "drive.next.launch", "drive.dblHint", "drive.where", "drive.allSections", "drive.foldSections",
         "prepare.title", "prepare.purpose", "launch.title", "filters.open", "status.running", "status.notFound", "battle.macNote",
         "vp.favorite", "vp.owned", "vp.compare", "vp.model", "vp.wiki")
SHARED = tuple("action." + k for k in (
    "close cancel done save saveLibrary saveTo saved rename delete armDelete deleted saveChanges undo remove retry reset change "
    "clearFilters removeFilter view generate createAgain launch openFolder openTab openInDrive openSettings setGameDir").split()) + (
    "game.notFound", "settings.howto", "filters.gameMode", "filters.gameModeHint", "upg.everywhere")
TEXTS = {  # foundation 1.2 and 5.4 "Changed texts (key kept)": (EN, FR)
    "place.drive": ("Test drive", "Test drive"), "place.library": ("My library", "Ma bibliothèque"), "place.ingame": ("In battle", "En partie"),
    "place.game": ("My game", "Mon jeu"), "place.mods": ("Mods", "Mods"),
    "nav.myVehicles": ("My setups", "Mes configurations"), "nav.myWeapons": ("My weapons", "Mes armes"),
    "nav.battle": ("Chat and log", "Chat et journal"), "nav.weapons": ("Weapon catalogue", "Catalogue d'armes"),
    "arm.title": ("Weapon catalogue", "Catalogue d'armes"), "step.mods": ("Characteristics", "Caractéristiques"),
    "step.start": ("Fuel and start", "Carburant et départ"), "mo.vehicles": ("Mod vehicles", "Véhicules mods"),
    "mo.hangars": ("Hangar scenes", "Décors de hangar"), "maps.title": ("Choose the map", "Choisissez la carte"),
    "settings.title": ("Settings", "Paramètres"), "upg.stock": ("Stock", "Série"), "myw.modify": ("Make my version", "Créer ma version"),
    "editor.configure": ("Edit loadout", "Modifier l'armement"), "filters.stats": ("Stats and armament", "Stats et armement"),
}


class Words(unittest.TestCase):
    def test_frame_and_shared_keys(self):
        keys_ok(self, FRAME + SHARED)

    def test_changed_texts(self):
        en, fr = words("en"), words("fr")
        for k, (e, f) in TEXTS.items():
            self.assertEqual((en.get(k), fr.get(k)), (e, f), k)
```

- [ ] **Step 2: Run them and see them fail**

Run: `python -m unittest tests.test_places tests.test_best_page -v`
Expected FAIL or ERROR: `Wiring.test_page_is_wired` (`'NoneType' object is not subscriptable`: no ptabs group), `test_places_in_order`, `test_every_page_has_its_view_and_one_tab`, `Router.test_where_names_place_and_tab` (no `const PLACES`), `test_no_tab_group_shows_by_default`, `test_unknown_page_falls_back_to_vehicles`, `test_place_attribute_only_on_places_and_groups` (`data-place="cockpit"` on `#ovHudPlace`), `test_platform_gates_hit_the_tab`, `test_library_tabs_in_order`, `test_mods_tabs_live_in_the_sub_bar`, `test_unseen_changes_show_on_my_game`, `Words.test_frame_and_shared_keys` (`'place.drive' not found`), `Words.test_changed_texts`. Already PASS (guards): `test_count_ids_once`, `test_window_title_keeps_its_prefix`.

- [ ] **Step 3: Markup (index.html)**

- Top bar `<nav class="tabs" role="tablist">`: five `<button class="tab" data-place="<id>" role="tab"><span data-i18n="place.<id>"></span></button>` in the order `drive library ingame game mods` (none `active`); the mods one ends with `<span class="tab-count" id="modsCount"></span>`. The old `data-menu` tabs and `#missionCount` there go. `#btnAccount` STAYS in `.top-actions` as today (decisions.md, builder answers 3: it keeps opening My battles in one click); it keeps its tooltip `data-i18n-title="mb.title"` ("My battles" / "Mes batailles"), which says where it goes.
- Sub-bar `<nav class="subtabs" role="tablist">` holds five `<div class="ptabs" data-place="<id>">` groups, in that order, holding today's buttons unchanged (same `data-view`, `role`, count spans, `hidden` classes):
  - `drive`: `vehicles` (label key becomes `drive.vehicle`), `maps` (label key `drive.map`);
  - `library`: `setups` (`#setupCount`), `mymaps` (`#myMapCount`), `missions` (gains `<span class="tab-count" id="missionCount"></span>`), `myweapons` (`#myWeaponCount`), `challenges`;
  - `ingame`: `overlay`, `flight`, `battle`, `bench`;
  - `game`: `hangar` (`#hangarCount`), `history`, `best`, `weapons`, `changes` (its span becomes `<span class="tab-count new" id="changeCount"></span>`);
  - `mods`: `<div id="moTabs" role="tablist">` moved from `#view-mods` with its six buttons as they are (they never had class `subtab`; the `seg hg-tabs` classes go). The `.subtab[data-view="mods"]` button is deleted.
- `#view-battle`: under its `.page-head`, `<p class="muted hidden" id="btMacNote" data-i18n="battle.macNote"></p>`.
- `#ovHudPlace`: `<button data-hud="cockpit" data-i18n="ov.hudCockpit"></button><button data-hud="outside" data-i18n="ov.hudOutside"></button>`.

- [ ] **Step 4: Router (app.js)**

- `MENUS` and its comment become `PLACES` as in Interfaces, comment `// the top bar's five places and the tabs of each, in order; a tab is a page .view#view-<name>`, followed by `const placeOf = name => Object.keys(PLACES).find(p => PLACES[p].includes(name));`.
- `menuPages` and the new `where` (next to `showView`; `where` stays multi-line, `fn()` reads it):

```js
const menuPages = place => PLACES[place].filter(v => !$(`.subtab[data-view="${v}"]`)?.classList.contains('hidden'));  // Windows and Linux only pages

// "My library > My setups": a page's path built from the keys, for help texts ({where})
function where(page) {
  const key = $(`.subtab[data-view="${page}"] [data-i18n]`)?.dataset.i18n;
  return t('place.' + placeOf(page)) + (key ? ' > ' + t(key) : '');
}
```
- `showView(name)` head, in this order: `if (!placeOf(name)) name = 'vehicles';  // an old or broken wtftd.startView, a typo`; today's `S.drawerFull` line (kept until Task 8); `const place = placeOf(name); S.menuPage[place] = name;`; `.tab[data-place]` toggles `active` by `dataset.place === place` (scrollIntoView kept); `$$('.ptabs').forEach(g => g.classList.toggle('on', g.dataset.place === place));`; `.subtab` toggles `active` only (the `off` toggle and the `sub-on` line go). The `view-weapons` and `view-maps` body class lines go too (no CSS reads them, foundation 6.1 item 4). Everything else from the `.view` toggle down stays word for word.
- `bindUI`: tab click `showView(S.menuPage[b.dataset.place] || menuPages(b.dataset.place)[0])` on `$$('.tab[data-place]')`; a second `#search` listener, not debounced: `$('#search').addEventListener('input', () => { if ($('#view-vehicles').classList.contains('hidden') && $('#view-setups').classList.contains('hidden')) showView('vehicles'); });` (the search filters vehicles only).
- Ctrl K branch: `e.preventDefault(); if (S.ai) return; if ($('#view-setups').classList.contains('hidden')) showView('vehicles'); $('#search').focus(); $('#search').select();` (My setups is filtered by the same field).
- `showOnboarding()` first line: `document.body.classList.add('onboarding');` (the welcome screen reloads the page when done).

- [ ] **Step 5: The pages that read the bars**

- `overlay.js:597`, `flight.js:256`, `bench.js:405`: `$('[data-view="X"]')` -> `$('.subtab[data-view="X"]')`.
- `overlay.js`: line 77 `b.dataset.place` -> `b.dataset.hud`; lines 860 and 862 `closest('[data-place]')` -> `closest('[data-hud]')`, `b.dataset.place` -> `b.dataset.hud` (`OV.hudPlace` and `wtftd.overlayHudPlace` keep their names and values).
- `battle.js bindBattle`: `$('#btMacNote').classList.toggle('hidden', !!(S.status?.alarms || S.status?.flight));`.
- `history.js:127`: the `#btnAccount` click listener stays (it now reaches `showView('history')` in My game, same page name).
- `changes.js chUnseen`: after writing `#changeCount`: `$('.tab[data-place="game"]')?.classList.toggle('has-new', n > 0);  // What changed is not visible from other places`.

- [ ] **Step 6: Bars (app.css)**

- `:root`: `--sub-h: 48px;`, `--top-h: calc(var(--bar-h) + var(--sub-h));`. The `body.sub-on` rules (1483-1484) and `.subtab.off` go; `.subtabs` gets `display: flex; align-items: stretch;` (rest kept).
- `.ptabs { display: none; gap: 2px; }`, `.ptabs.on { display: flex; }`, `#moTabs { display: flex; gap: 2px; }`, `body.onboarding .subtabs > * { visibility: hidden; }`.
- Tabs (foundation 4.8), pill group look gone: `.tabs { display: flex; gap: 2px; align-self: stretch; }`; `.tab { height: 100%; padding: 0 14px; border: 0; border-bottom: 3px solid transparent; border-radius: 0; background: transparent; color: var(--muted); font-weight: 600; font-size: var(--fs-base); }` (inline-flex, gap, transition kept); `.tab.active { color: var(--text); border-bottom-color: var(--accent); }`; `.tab.has-new::after { content: ""; width: 6px; height: 6px; border-radius: 50%; background: var(--accent); }`; the light `.tab.active` box-shadow rule (742) goes.
- `.subtab, #moTabs button { height: 100%; padding: 0 12px; border: 0; border-bottom: 2px solid transparent; border-radius: 0; background: transparent; color: var(--muted); font-weight: 600; font-size: var(--fs-md); }` (flex, nowrap, inline-flex, gap kept); `.subtab:hover, #moTabs button:hover { color: var(--text); }`; `.subtab.active, #moTabs button.active { color: var(--text); border-bottom-color: var(--accent); }`.
- `.bt-log { height: calc(100vh - var(--top-h) - 230px); }` (230 px = today's chrome under the old 100 px top; measured in M3).
- `@media (max-width: 1000px)`: the `#accountName` hiding rule stays (the pill stays in the top bar).

- [ ] **Step 7: Words (en.json, fr.json)**

Add every `FRAME` and new `SHARED` key with the EN / FR texts of foundation 1.2, 1.3 and 5.4 (shared keys table and "Keys of the frame" table, word for word, e.g. `action.saved` "Saved to {name}: {item}" / "Enregistré dans {name} : {item}", `drive.where` "In War Thunder: Single missions > User missions > {title}" / "Dans War Thunder : Missions solo > Missions utilisateur > {title}", `battle.macNote` "My overlay, Flight data and Test bench need Windows or Linux." / "Mon overlay, Données de vol et Banc d'essai demandent Windows ou Linux."). Change the `TEXTS` keys to their values. Left to the tasks that own them (not changed here): `status.data` (Task 5), `action.launch`, `action.openFolder`, `mission.title` (Task 7), `cond.startMoved` (Task 8), `wpick.button` (Task 9, with its "Carries:" label), `myw.modifyHint` and `share.text` (placeholders change: Tasks 13 and 6). `nav.vehicles`, `nav.maps`, `nav.inFlight`, `nav.mods` stay in the locales, unread.

- [ ] **Step 8: Run them and see them pass**

Run: `python -m unittest tests.test_places tests.test_best_page -v` -> PASS (Router skipped only without node).
Run: `python -m unittest discover -s tests -t .` -> OK (test_alarms, test_challenges, test_platform unchanged).

- [ ] **Step 9: Manual check M3 (Places)**

In the scratchpad copy: every place and every tab opens its page; a place reopens the tab last used in this session; the floating vehicle + map bar still shows on Vehicle, Map, My maps, My setups and My missions. In DevTools `localStorage.setItem('wtftd.startView', JSON.stringify('history'))`, F5: My game > My battles; with `JSON.stringify('inflight')`: Test drive > Vehicle. My battles shows the player pill (with replays). Ctrl K from My hangar goes to Vehicle with the search selected, from My setups stays there; typing in the search on My game switches to Vehicle. Chat and log: the log box ends just above the window's bottom edge with no page scroll (adjust the 230 px once if not). My game shows the accent dot while What changed has unseen rows; the Mods place shows the Mods count. First launch on an empty copy (no `data/`): the 48 px sub-bar is empty above the welcome screen. macOS note: read in code (`bindBattle`), not checkable on Windows.

- [ ] **Step 10: Commit**

```bash
git add web/index.html web/app.js web/app.css web/overlay.js web/flight.js web/bench.js web/battle.js web/history.js web/changes.js web/locales/en.json web/locales/fr.json tests/test_places.py tests/test_best_page.py
git commit -m "UI D: five places and the sub-bar"
```

---

### Task 4: Settings saved at each change, the Settings door, the arming helper, the no-game block

**Goal:** Settings becomes a live dialog (seven folded sections, each control saves its own key, one Done), with the one way into it (`openSettings(sec)` and `data-open-settings`), the server fix that lets one key save while the stored folder is gone, the app's one state-based arming helper and the shared no-game block.
**Design:** shell-settings 6.1-6.10, 10.1 (Uninstall arming and failure line), 11.2, 11.4, 12.1, 12.2 step 2, 12.3, 12.4 items 10-12, 12.5, 13.3, 13.4 (`uninstall.*` rows); foundation 3.5, 4.15 (the helper), 4.17 (Game not found -> `openSettings('game')`); mods 7.5 (focusout trap); decisions SH Q1, Q2, MG Q6.
**Inventory:** I040-I047, I088 (boot order), I166, I548-I566, I567 (arming).

**Files:**
- Modify: `wtftd/server.py` (route `settings`, lines 1354-1364)
- Modify: `web/index.html` (`#dlgSettings` at 580-652 rewritten; `#dlgUninstall` at 569-578: any `data-un-close` left by Task 2 becomes `type="button" data-close`, new `#unAppCloses` line in `#uninstallFoot`)
- Modify: `web/app.js` (new arming block after `toastErr` at ~139; `boot` at 167-226; `dataMenu` at 235 uses `dataName`; `bindUI` at 653-674 loses its Settings lines; `showView` at 693 calls `disarm()`; `cdkCleanup` at 1704; Uninstall at 1714-1781; Settings at 1831-1920 and 1995-2014 replaced; `showOnboarding` at 1968-1969 loses two lines; `renderSource` at 1976 passes `{ where }`; `where()` of Task 3 gets the `settings:` branch)
- Modify: `web/appinfo.js` (`bindAppInfo` at 96 split, `REPO_URL`, `#btnWiki`)
- Modify: `web/app.css` (Settings sections, `.src-card`, `.chip.info`, `details.step.flash`, gated rows; `.opt-list.flash` at 182 removed)
- Modify: `web/locales/en.json`, `web/locales/fr.json`
- Test: `tests/test_safety.py` (class `SettingsRoute`), `tests/test_places.py` (classes `Settings`, `ArmedHelper`; helpers `fn`, `dialogs` of Task 2 and `node` of Task 3)

**Interfaces:**
- Consumes: `where(page)`, `showView(name)` (Task 3); `toast`, `toastErr` (Task 2); keys `action.done`, `action.delete`, `action.armDelete`, `action.setGameDir`, `game.notFound` (Task 3); CSS `.field.err`, `.chip.ok`, `.btn-danger`, `.btn-danger-solid`, `details.step`, `.step-head`, `.step-sum` (Task 1).
- Produces (skeleton, unchanged): `openSettings(sec) -> Promise<void>` (`sec` one of `general game start source cdk help uninstall`; no `sec` or an Event opens it folded; `game` opens and focuses `#setGameDir`; callers never await); `fillSettings() -> void`; `saveSetting(body, field) -> Promise<void>` (one key per call; the error goes under `field` as `.field.err`, a toast when the dialog is closed; language reloads through `reloadOnPage()`); `renderSources() -> void`; `bindSettings() -> void` (one delegated `document` click for `[data-open-settings]` -> `openSettings(el.dataset.openSettings)`; Settings and Uninstall handlers); `dataName(m) -> string`; `armed(key, { ms = 4000, render } = {}) -> boolean`; `isArmed(key) -> boolean`; `disarm() -> void`; `disarmOnLeave(list) -> void`; `noGameHTML(extraKey) -> string`; `where('settings:<sec>') -> string` (`t('settings.title') + ' > ' + t('settings.sec.' + sec)`); `bindAppInfo() -> void` (buttons, before the welcome-screen return) and `watchAppVersion() -> void` (timers, where `bindAppInfo` ran); arming keys `settings:source`, `settings:datamine`, `settings:cdkFiles`, `uninstall`; server answers 400 `{ "error": ..., "code": "network" | "notGame" }` and validates `gameDir` only when the body holds it.
- Produces (added): `renderCdkFiles() -> void` (paints `#cdkFiles` and `#btnCdkCleanup` from `isArmed('settings:cdkFiles')`; the `render` of that key); `searchKey() -> string` (`'⌘ K'` on `darwin`, else `'Ctrl K'`; Task 5 reuses it); `S.dev` (the `api('dev')` answer read by `renderSources`, fetched by `openSettings`); `REPO_URL` (appinfo.js); ids `#btnGameDirAuto`, `#btnWiki`, `#setKeys`, `#unAppCloses`; attributes `data-src-act="update|use|keep|delete|datamine|progress"` (source cards), `data-gate="flight|windowControl|win32"` and `data-gate-why` (Start and close rows).

**Review Focus 2 (arming across a re-render)** is pinned here by `ArmedHelper.test_a_removed_button_losing_focus_keeps_it` and `ArmedHelper.test_focus_moving_inside_the_list_keeps_it`.

- [ ] **Step 1: Write the failing server tests**

Append to `tests/test_safety.py`:

```python
class SettingsRoute(unittest.TestCase):
    """Settings saves one key per change: the stored folder is checked only when the change sends it."""

    def post(self, user, body):
        handler = mock.Mock()
        with mock.patch.object(server, "USER", user), mock.patch.object(server, "api_status", dict), \
                mock.patch.object(server, "apply_alarm_settings"):
            server.Handler.post_api(handler, "settings", body)
        return handler.send_json.call_args.args

    def test_a_change_saves_while_the_stored_folder_is_gone(self):
        with tempfile.TemporaryDirectory() as d:
            user, gone = Path(d), str(Path(d) / "gone")
            server.write_json(user / "settings.json", {"gameDir": gone})
            self.assertEqual(self.post(user, {"theme": "light"}), ({},))
            self.assertEqual(server.read_json(user / "settings.json", {}), {"gameDir": gone, "theme": "light"})

    def test_a_folder_that_is_not_the_game_answers_not_game(self):
        with tempfile.TemporaryDirectory() as d:
            user = Path(d)
            server.write_json(user / "settings.json", {"gameDir": "D:/War Thunder"})
            payload, status = self.post(user, {"gameDir": d})
            self.assertEqual((status, payload["code"]), (400, "notGame"))
            self.assertEqual(server.read_json(user / "settings.json", {})["gameDir"], "D:/War Thunder")

    def test_a_network_folder_answers_network(self):
        with tempfile.TemporaryDirectory() as d:
            payload, status = self.post(Path(d), {"gameDir": r"\\host\share\War Thunder"})
            self.assertEqual((status, payload["code"]), (400, "network"))
            self.assertFalse((Path(d) / "settings.json").exists())
```

- [ ] **Step 2: Run them and see them fail**

Run: `python -m unittest tests.test_safety.SettingsRoute -v`
Expected: `test_a_change_saves_while_the_stored_folder_is_gone` FAIL (`({'error': 'This folder does not look like a War Thunder install.'}, 400) != ({},)`); the other two ERROR with `KeyError: 'code'`.

- [ ] **Step 3: Fix the route**

In `wtftd/server.py` route `settings`: wrap the two folder checks in `if "gameDir" in body:` and add `"code": "network"` and `"code": "notGame"` to their two 400 answers (English `error` texts kept for logs). The whitelist, the `SAVING` lock and the `dataSource` checks are unchanged; nothing else in `wtftd/` changes.

- [ ] **Step 4: Run them and see them pass**

Run: `python -m unittest tests.test_safety -v`
Expected: all pass, `SavedFiles.test_two_setting_changes_at_once_keep_both` included.

- [ ] **Step 5: Write the failing page tests**

In `tests/test_places.py` (helpers `fn`, `dialogs` from Task 2, `node` from Task 3), add the constants and the classes:

```python
SECTIONS = ["general", "game", "start", "source", "cdk", "help", "uninstall"]
SHELL = ("settings.", "status.", "app.", "theme.", "onboard.", "uninstall.", "share.", "update.", "data.menu.", "source.",
         "search.", "prompt.", "game.")
SETTINGS_NEW = ("settings.live", *(f"settings.sec.{s}" for s in SECTIONS), "settings.err.network", "settings.err.notGame",
                "action.more", "theme.hint", "settings.findAuto", "settings.sum.notFound", "settings.steamMore",
                "settings.needDesktop", "settings.needWindowControl", "settings.needWindows", "settings.sum.none",
                "source.kept", "source.building", "source.use", "source.keep", "settings.sum.auto", "settings.sum.manual",
                "settings.dataFirst", "settings.cdkMore", "settings.hosts", "settings.hostDefault", "settings.cdkOff",
                "settings.hostsLater", "settings.airMethodHint", "settings.cdkCleanupHint", "settings.sum.on", "settings.sum.off",
                "settings.sum.hosts", "settings.sum.defaultHosts", "settings.wiki", "settings.keys", "settings.sum.uninstall",
                "uninstall.appCloses", "uninstall.failed")


class Settings(unittest.TestCase):
    def test_settings_is_not_a_form(self):  # shell 12.4 item 10
        html, app = read("index.html"), read("app.js")
        dlg = dialogs(html)["dlgSettings"]
        self.assertNotIn("<form", dlg)
        self.assertNotIn("btnSaveSettings", html)
        self.assertNotIn("btnSaveSettings", app)
        self.assertEqual(re.findall(r'<details class="step" data-sec="(\w+)"', dlg), SECTIONS)
        self.assertIn('data-i18n="settings.live"', dlg)
        self.assertIn('<button type="button" class="btn btn-primary" data-close data-i18n="action.done"></button>', dlg)
        self.assertEqual(len(re.findall(r"<button\b[^>]*\bdata-close\b", dlg)), 2)  # the X and Done, no Cancel
        self.assertIn("function saveSetting(body, field)", app)
        self.assertNotIn("function saveSettings(", app)
        self.assertNotIn("function renderKeep(", app)

    def test_settings_ids_kept(self):  # shell 12.1
        dlg, app = dialogs(read("index.html"))["dlgSettings"], read("app.js")
        for i in ("setLang setTheme setGameDir setGameDirHint rowSteam setSteam btnSteamCopy setSource setAutoUpdate updateLog "
                  "setWindow setStartMinimized setTray setCloseWithGame setLaunchGame setCdk setHosts setAirMethod btnCdkCleanup "
                  "cdkFiles btnUninstall btnReportBug btnSuggest btnSupport2 appVersion").split():
            self.assertEqual(dlg.count(f'id="{i}"'), 1, i)
        self.assertIn('<div class="seg" id="setTheme"', dlg)
        self.assertIn('<div class="seg" id="setAirMethod"', dlg)
        cards = fn(app, "renderSources")
        for i in ("btnUpdate", "dataVersion", "rowDatamine", "btnRemoveDatamine"):
            self.assertIn(f'id="{i}"', cards, i)

    def test_every_settings_door_names_a_section(self):  # shell 12.4 item 11
        html = read("index.html")
        secs = set(re.findall(r'data-sec="(\w+)"', dialogs(html)["dlgSettings"]))
        self.assertEqual(secs, set(SECTIONS))
        srcs = [html] + [f.read_text(encoding="utf-8") for f in WEB.glob("*.js")]
        doors = {d for s in srcs for d in re.findall(r"openSettings\('([^']*)'\)", s) + re.findall(r'data-open-settings="([^"]*)"', s)}
        self.assertTrue({"source", "game"} <= doors)  # the Game data menu, the no-game block
        self.assertLessEqual(doors, secs)
        for s in srcs:
            self.assertNotIn("data-un-close", s)
            self.assertNotIn("function arm(", s)

    def test_shell_keys(self):  # shell 12.4 item 12, in DONE until Task 15
        en = words("en")
        keys_ok(self, [*SETTINGS_NEW, *(k for k in en if k.startswith(SHELL))])
        self.assertEqual(en["settings.live"], "Changes are saved as you make them.")
        self.assertEqual(marks(en["uninstall.go"]), {"{n}"})
        self.assertEqual(marks(en["uninstall.confirm"]), {"{n}"})
        self.assertEqual(marks(en["source.issue.game"]), {"{where}"})
        self.assertEqual(marks(en["hg.hostNotOwned"]), {"{where}"})

    def test_no_game_block_is_one_helper(self):
        app = read("app.js")
        helper = fn(app, "noGameHTML")
        for part in ("t('game.notFound')", 'data-open-settings="game"', "t('action.setGameDir')", "t(extraKey)"):
            self.assertIn(part, helper)
        self.assertEqual(app.count("'game.notFound'"), 1)
        others = {f.name for f in WEB.glob("*.js") if f.name != "app.js" and "'game.notFound'" in f.read_text(encoding="utf-8")}
        self.assertLessEqual(others, {"maps.js", "bench.js"})  # the reason lines beside a disabled Create mission

    def test_where_reaches_settings_sections(self):
        self.assertIn("t('settings.title') + ' > ' + t('settings.sec.' + ", read("app.js"))

    def test_settings_work_on_the_welcome_screen(self):  # shell 6.10, 12.3
        boot = fn(read("app.js"), "boot")
        self.assertLess(boot.index("bindSettings();"), boot.index("showOnboarding();"))
        self.assertLess(boot.index("bindAppInfo();"), boot.index("showOnboarding();"))
        self.assertLess(boot.index("showOnboarding();"), boot.index("watchAppVersion();"))
        self.assertNotIn("checkAppVersion", fn(read("appinfo.js"), "bindAppInfo"))

    def test_arming_ends_on_leaving(self):  # foundation 4.15: page change, dialog close
        app = read("app.js")
        self.assertIn("disarm();", fn(app, "showView"))
        self.assertIn("document.addEventListener('close', () => disarm(), true);", fn(app, "bindSettings"))


ARMING = r"""
const fs = require('fs'), vm = require('vm');
vm.runInThisContext(fs.readFileSync(process.argv[1], 'utf8').match(/\n\/\/ -+ arming\n([\s\S]*?)\n\/\/ -+ /)[1]);
const out = {}, n = { a: 0, b: 0 }, ra = () => n.a++, rb = () => n.b++;
const wait = ms => new Promise(r => setTimeout(r, ms));
(async () => {
  out.first = [armed('a', { ms: 30, render: ra }), isArmed('a'), n.a];
  out.second = [armed('a', { ms: 30, render: ra }), isArmed('a'), n.a];
  armed('a', { ms: 30, render: ra });
  out.swap = [armed('b', { ms: 30, render: rb }), isArmed('a'), isArmed('b'), n.a, n.b];
  await wait(80);
  out.timeout = [isArmed('b'), n.b];
  disarm();
  out.noop = [n.a, n.b];
  let leave;
  disarmOnLeave({ addEventListener: (type, fn) => { if (type === 'focusout') leave = fn; }, contains: el => !!el && !!el.inList });
  armed('c', { ms: 1000 });
  leave({ target: { isConnected: true }, relatedTarget: { inList: true } });
  out.inside = isArmed('c');
  leave({ target: { isConnected: false }, relatedTarget: null });
  out.removed = isArmed('c');
  leave({ target: { isConnected: true }, relatedTarget: null });
  out.left = isArmed('c');
  console.log(JSON.stringify(out));
})();
"""


@unittest.skipUnless(shutil.which("node"), "needs node")
class ArmedHelper(unittest.TestCase):
    """The arming block of app.js alone (ms 30), with a fake list element."""
    got = None

    @classmethod
    def setUpClass(cls):
        cls.got = json.loads(node(ARMING, WEB / "app.js"))

    def test_first_click_arms_and_draws(self):
        self.assertEqual(self.got["first"], [False, True, 1])

    def test_second_click_confirms_and_clears(self):
        self.assertEqual(self.got["second"], [True, False, 1])  # no redraw: the caller's delete follows

    def test_one_key_at_a_time(self):
        self.assertEqual(self.got["swap"], [False, False, True, 3, 1])  # the old row is drawn back first

    def test_disarms_after_ms(self):
        self.assertEqual(self.got["timeout"], [False, 2])

    def test_disarm_without_key_is_a_no_op(self):
        self.assertEqual(self.got["noop"], [3, 2])

    def test_focus_moving_inside_the_list_keeps_it(self):
        self.assertTrue(self.got["inside"])

    def test_a_removed_button_losing_focus_keeps_it(self):  # Review Focus 2, mods 7.5: the re-render removed it
        self.assertTrue(self.got["removed"])

    def test_focus_leaving_the_list_disarms(self):
        self.assertFalse(self.got["left"])
```

- [ ] **Step 6: Run them and see them fail**

Run: `python -m unittest tests.test_places.Settings tests.test_places.ArmedHelper -v`
Expected: `Settings` tests FAIL (`'<form' unexpectedly found`, `"t('game.notFound')" not found in ''` from `fn` on `noGameHTML` / `renderSources`, `ValueError: substring not found` for `bindSettings();`); `ArmedHelper` ERROR in `setUpClass` (`AssertionError` carrying node's `TypeError`: it cannot read `[1]` of null, there is no arming block yet).

- [ ] **Step 7: Write the arming block (exact body: foundation 4.15 and the mods 7.5 trap)**

In `web/app.js`, right after `toastErr`, a block that holds nothing else and ends at the next `// ---...--- theme` heading:

```js
// ------------------------------------------------------------------ arming
// the app's one arming helper (foundation 4.15): one armed key app-wide, kept in state, so a re-render keeps the label
const ARM = { key: '', render: null, timer: 0 };
function armed(key, { ms = 4000, render } = {}) {
  if (ARM.key === key) { clearTimeout(ARM.timer); Object.assign(ARM, { key: '', render: null, timer: 0 }); return true; }
  disarm();  // one key at a time: the row armed before is drawn back first
  Object.assign(ARM, { key, render, timer: setTimeout(disarm, ms) });
  render?.();
  return false;
}
function isArmed(key) { return ARM.key === key; }
function disarm() {
  if (!ARM.key) return;
  const render = ARM.render;
  clearTimeout(ARM.timer);
  Object.assign(ARM, { key: '', render: null, timer: 0 });
  render?.();
}
// focus leaving the list disarms; a move inside it, or the armed button removed by its own re-render (Chromium fires
// focusout for it), does not
function disarmOnLeave(list) {
  list.addEventListener('focusout', e => { if (e.target.isConnected && !list.contains(e.relatedTarget)) disarm(); });
}
```

Also in `app.js`: first line of `showView` after Task 3's fallback line: `disarm();`.

- [ ] **Step 8: Rewrite the Settings dialog markup**

`#dlgSettings` (index.html 580-652) becomes `<dialog class="modal" id="dlgSettings"><div class="modal-inner">`, head `<h3><svg class="ic"><use href="#i-gear"/></svg><span data-i18n="settings.title"></span></h3>` + the X `<button type="button" class="icon-btn" data-close data-i18n-title="action.close">`; body starts with `<p class="muted settings-live" data-i18n="settings.live"></p>`, then seven sections built on this exact shape, in this order:

```html
<details class="step" data-sec="game">
  <summary class="step-head"><span class="step-title" data-i18n="settings.sec.game"></span><span class="step-sum"></span><svg class="step-chev"><use href="#i-chev"/></svg></summary>
  <div class="step-body">...</div>
</details>
```

The foot is only `<button type="button" class="btn btn-primary" data-close data-i18n="action.done"></button>`. No `<form>`, no Cancel, no `#btnSaveSettings`. Every control below sits in a `.field` (label 12 px, help `small.muted`); every id of the old dialog keeps its name.

| `data-sec` (extra attribute) | Body, top to bottom (keys and texts: shell 6.3-6.9 and 13.3) |
|---|---|
| `general` | `#setLang` select + `settings.languageHint`; `<div class="seg" id="setTheme" role="group">` with buttons `type="button" data-v="dark|light|system"` (`theme.dark`, `theme.light`, `theme.system` spans) + `theme.hint` |
| `game` | `settings.gameDir` label, `#setGameDir` text field, ghost `btn-sm` `#btnGameDirAuto` (`settings.findAuto`, hidden while the field is empty), `#setGameDirHint` |
| `start` (`id="setWindow"`) | `#rowSteam` (hidden unless `status.steamLaunch`): `settings.steam`, `#setSteam` read-only + ghost `#btnSteamCopy` (`settings.steamCopy`), `settings.steamHint`, `<details class="more"><summary data-i18n="action.more"></summary><p data-i18n="settings.steamMore"></p></details>`; then four `label.switch`, each followed by its reason line: `#setLaunchGame` (`data-gate="flight"`, why `settings.needDesktop`), `#setCloseWithGame` and `#setStartMinimized` (`data-gate="windowControl"`, why `settings.needWindowControl`), `#setTray` (`data-gate="win32"`, why `settings.needWindows`); each why is `<small class="muted" data-gate-why="<gate>" data-i18n="...">` |
| `source` | `<p class="muted" data-i18n="settings.dataHint">`, `<div id="setSource"></div>` (cards drawn by `renderSources()`), `<pre class="log hidden" id="updateLog"></pre>` (static, so a redraw never detaches the running log), switch `#setAutoUpdate` (`settings.autoUpdate`) |
| `cdk` | switch `#setCdk` (`settings.cdkEnable`) + `settings.cdkHint` + `details.more` with `settings.cdkMore`; `settings.hosts` label, `#setHosts`, `settings.hostsHint`, `<small class="muted" id="cdkOffWhy" data-i18n="settings.cdkOff" hidden>`; `settings.airMethod` label, `<div class="seg" id="setAirMethod" role="group">` with `data-v="custom|userVehicles"` (`settings.airMethod.custom`, `.userVehicles`) + `settings.airMethodHint`; `.btn-danger` `#btnCdkCleanup` (trash icon, `<span>` label) + `#cdkFiles` + `settings.cdkCleanupHint` |
| `help` | `settings.howto` label + `settings.howtoText`; ghost `#btnWiki` (ext icon, `settings.wiki`); `<p class="muted" id="setKeys"></p>`; `app.feedbackHint` + `#btnReportBug` (no icon), `#btnSuggest` (no icon), `#btnSupport2` (heart, kept); `<small class="muted" id="appVersion"></small>` |
| `uninstall` | its `.step-sum` carries `data-i18n="settings.sum.uninstall"`; body `uninstall.settingsHint` + `.btn-danger` `#btnUninstall` (`uninstall.open`) |

`#dlgUninstall`: X and Cancel are `type="button" data-close` (if Task 2 left a `data-un-close`); `#uninstallFoot` gets `<small class="muted foot-left" id="unAppCloses" data-i18n="uninstall.appCloses" hidden></small>` before Cancel.

- [ ] **Step 9: Write the Settings functions in app.js (replacing `openSettings`, `saveSettings`, `renderKeep`)**

Signatures and decisions (one Settings section of app.js, after the update banner):
- `function searchKey()` returns `S.status?.platform === 'darwin' ? '⌘ K' : 'Ctrl K'`.
- `function dataName(m)`: the `ahead` and `name` lambdas of `dataMenu()` moved out unchanged (reads `S.status`); `dataMenu()` calls it. `dataName({ source })` (no version) names a source not built yet.
- `async function openSettings(sec)`: `if (typeof sec !== 'string') sec = '';` then `S.dev = S.status.dataReady ? await api('dev').catch(() => ({})) : {};`, `fillSettings()`, every `details[data-sec]` gets `open = (dataset.sec === sec)`, `showModal()` when not open; with a `sec`: scroll its section into view (`block: 'nearest'`), focus `#setGameDir` for `game` else the section's first `input, select, button` of `.step-body`, and add `.flash` to the `details` for 1600 ms. The locale list comes from `LOCALES` (no second fetch of `locales/index.json`).
- `function fillSettings()`: today's filling lines of `openSettings` (1836-1866) plus: theme and air method `.seg` buttons get `.active` from `themePref()` and `st.cdk?.airMethod || 'custom'`; gates `{ flight: !!st.flight, windowControl: !!st.windowControl, win32: st.platform === 'win32' }` disable the input of each `[data-gate]` label (class `off`) and show its `[data-gate-why]` line, nothing hidden; `#setHosts` is redrawn only when it holds no focus (`!$('#setHosts').contains(document.activeElement)`), its empty option reads `t('settings.hostDefault', { name: I18N.unit(st.cdk.defaultHosts[cat]) })` and is the selected one when `hosts[cat]` is unset; with `S.vehicles` empty the hosts are replaced by `settings.hostsLater`; hosts and air method buttons `disabled` and `#cdkOffWhy` shown while `#setCdk` is off; `#btnGameDirAuto` hidden when `#setGameDir` is empty; `#setKeys` = `t('settings.keys', { key: searchKey() })`; `renderSources()`; `renderCdkFiles()`; then the seven `.step-sum` texts (and `title` = same text):
  - general: `${LOCALES.find(l => l.code === I18N.code)?.name} · ${t('theme.' + themePref())}`
  - game: `st.gameDir`, else `t('settings.sum.notFound')` with class `warn` on the summary
  - start: the labels of the checked, enabled switches joined by `', '`; none: `settings.sum.none`; no gate on (macOS): `settings.needDesktop`
  - source: `${dataName(st.data)} ${st.data.version} · ${t(st.settings?.autoUpdate !== false ? 'settings.sum.auto' : 'settings.sum.manual')}`; no data yet: `settings.dataFirst`
  - cdk: off `settings.sum.off`; on `${t('settings.sum.on')} · ${n ? t('settings.sum.hosts', { n }) : t('settings.sum.defaultHosts')}` with `n` = number of keys in `st.settings.hosts`
  - help: `$('#appVersion').textContent` (Task 5 adds "· Up to date" there)
  - uninstall: static (`data-i18n`)
- `async function saveSetting(body, field)`: clears the `small.field.err` line right after `field` (if any); `S.status = await api('settings', body)`; when `'lang' in body`: `store.set('lang', body.lang)` and `return reloadOnPage()`; else `renderStatus()`, `fillSettings()`, `if (!S.status.dataReady) renderOnboardInfo()`, `if (S.status.dataReady && S.sel) renderDrawer()`, and for `'gameDir' in body` with data `refreshMissions()`. On error: message `e.data?.code ? t('settings.err.' + e.data.code) : e.message`; when `$('#dlgSettings').open`, it goes into a `<small class="field err">` kept right after `field` (created on the first error) and `field` keeps the typed value; else `toastErr(e)`.
- `function renderSources()`: draws `#setSource` from `S.status` and `S.dev`. No data yet: one `<p class="muted">` with `settings.dataFirst`. Else two `.src-card` (in use first). In-use card: `dataName`, `#dataVersion` (`settings.version`), `source.<src>Hint`, badge `.chip.ok` `source.inUse`, button `#btnUpdate` (`settings.update`, `data-src-act="update"`). Other card: game source with `st.gameSourceIssue` -> `.src-card.off` with `t('source.issue.' + issue, { where: where('settings:game') })`; `S.dev.running` -> badge `.chip.info` `t('source.building', { n: Math.round((S.dev.progress || 0) * 100) })` + `data.menu.progress` (`data-src-act="progress"`); built -> badge `.chip` `source.kept`, `.btn-primary` `source.use` (`use`) and Delete (`delete`: `.btn-danger` `action.delete`, or `.btn-danger-solid` `action.armDelete` when `isArmed('settings:source')`); not built -> `source.keep` (`keep`) + `data.menu.buildHint`. On the datamine card when `st.datamineCopy && st.data?.source === 'game'`: `#rowDatamine` with `#btnRemoveDatamine` (`datamine`, armed look from `isArmed('settings:datamine')`, label `settings.removeDatamine`) + `settings.removeDatamineHint`. After drawing, the button that had focus before the redraw gets it back (same `data-src-act`), so the second click and the keyboard still reach it.
- `function renderCdkFiles()`: `#cdkFiles` = `t('settings.cdkFiles', { n })`; `#btnCdkCleanup` label `settings.cdkCleanup` or `action.armDelete`, `.btn-danger-solid` toggled from `isArmed('settings:cdkFiles')`, `disabled` when `n` is 0. `cdkCleanup()` ends with `renderCdkFiles()`.
- `function noGameHTML(extraKey = '')`: `<div class="empty">${icon('folder', 'ic-xl')}<p>game.notFound</p>` + `<p class="muted">t(extraKey)</p>` when given + `<button type="button" class="btn" data-open-settings="game">action.setGameDir</button></div>`, texts through `esc(t(...))`. The only `'game.notFound'` in app.js.
- `hostWarnings()`: a row's vehicle is `select.value || S.status.cdk?.defaultHosts?.[cat]`; text `t('hg.hostNotOwned', { where: where('hangar') })`.
- `renderSource()` (welcome screen, kept): its `source.issue.` text gets `{ where: where('settings:game') }`.
- `where()` (Task 3): first line `if (page.startsWith('settings:')) return t('settings.title') + ' > ' + t('settings.sec.' + page.slice(9));`.

- [ ] **Step 10: Bind Settings once, before the welcome screen**

`function bindSettings()` in app.js holds every Settings and Uninstall binding (the lines leave `bindUI` 653, 654-656, 661-674 and `showOnboarding` 1968-1969):
- `#btnSettings` click -> `() => openSettings()`; `document` click: `const b = e.target.closest('[data-open-settings]'); if (b) openSettings(b.dataset.openSettings);`
- `#dlgSettings` `change`: `#setLang` -> `saveSetting({ lang }, el)`; `#setGameDir` -> `saveSetting({ gameDir: el.value.trim() }, el)`; `#setHosts select` -> `saveSetting({ hosts }, el)` (all non-empty selects, as today) then `hostWarnings()`; switches by a table `const SETTING_SWITCHES = { setCdk: 'cdk', setAutoUpdate: 'autoUpdate', setStartMinimized: 'startMinimized', setTray: 'trayMinimize', setCloseWithGame: 'closeWithGame', setLaunchGame: 'launchGame' }` -> `saveSetting({ [key]: el.checked }, el)`.
- `#setGameDir` `keydown` Enter: `e.preventDefault(); e.target.blur();` (the blur fires `change`); `input`: toggles `#btnGameDirAuto`; `#btnGameDirAuto` click: empties the field and `saveSetting({ gameDir: '' }, $('#setGameDir'))`.
- `#setTheme [data-v]` click: `applyTheme(v)` at once, then `saveSetting({ theme: v }, $('#setTheme'))`; `#setAirMethod [data-v]` click: `saveSetting({ airMethod: v }, $('#setAirMethod'))`.
- `#btnSteamCopy`: copies `#setSteam` and its `<span>` reads `action.copied` for 1500 ms (no toast; on a clipboard error the field is selected, as today).
- `#setSource` click on `[data-src-act]`: `update` -> `startUpdate($('#updateLog'), button)`; `use` -> `S.status = await api('data-switch', {}); reloadOnPage();`; `keep` -> `await api('dev-build', {}); S.dev = { running: true, progress: 0 }; renderSources();`; `delete` -> `if (!armed('settings:source', { render: renderSources })) return;` then `api('dev-remove', {})`, `S.status = await api('status')`, `renderStatus()`, `fillSettings()`; `datamine` -> `if (!armed('settings:datamine', { render: renderSources })) return;` then `S.status = await api('remove-datamine', {})`, `renderSources()`, toast `settings.datamineRemoved`; `progress` -> `$('#dlgSettings').close(); showView('changes');`. Errors: `toastErr` (drawn inside the dialog by Task 2).
- `#btnCdkCleanup` click: `if (!armed('settings:cdkFiles', { render: renderCdkFiles })) return; cdkCleanup();`
- `disarmOnLeave($('#dlgSettings details[data-sec="source"]'))`, the same for `[data-sec="cdk"]` and for `#uninstallFoot` (the armed Go button sits there); `document.addEventListener('close', () => disarm(), true);`
- `#btnUninstall` -> `openUninstall`; `#dlgUninstall` click -> `onUninstallClick`, change -> `renderUninstallState`.

`appinfo.js`: `const REPO_URL = 'https://github.com/StonewarP/WTFTD-War_Thunder_Full_Test_Drive';` used by `sendFeedback` and `#btnWiki` (`openUrl(`${APP.info?.repo || REPO_URL}/wiki`)`, bound in `bindAppInfo`); `bindAppInfo()` keeps its button lines only; `function watchAppVersion()` holds the two timer lines (`setTimeout(checkAppVersion, 2500)`, `setInterval(checkAppVersion, 6 * 3600 * 1000)`).

`boot()` order (shell 12.3): `renderStatus(); bindSettings(); bindAppInfo();` then `if (!S.status.dataReady) { showOnboarding(); return; }`; `watchAppVersion();` takes the place of today's `bindAppInfo();` at line 208.

- [ ] **Step 11: Arm Uninstall on the shared helper**

`unArmed` goes. `openUninstall()` calls `disarm()` where it reset `unArmed`; on an `api('uninstall')` failure: `await openUninstall()` then append `<p class="field err">t('uninstall.failed', { msg })</p>` to `#uninstallBody` (no toast). `renderUninstallState(ev)`: with an `ev` (a tick changed) it calls `disarm()` first; it paints the Go `<span>` with `t(isArmed('uninstall') ? 'uninstall.confirm' : 'uninstall.go', { n })` and shows `#unAppCloses` when `'app'` is ticked. `onUninstallClick`: the `data-un-close` branch goes; `if (!armed('uninstall', { render: renderUninstallState })) return;` replaces the `unArmed` block. Busy, goodbye and reload code unchanged.

- [ ] **Step 12: Style and words**

`web/app.css`: `.settings-live { margin: 0 0 8px }`; `.src-card` (foundation 4.5 card: `--line` border, radius 12px, padding 12px 14px, gap 6px) with `.src-card.on` border `var(--accent-line)` and `.src-card.off` opacity .55; `.src-acts` (flex, `justify-content: flex-end`, gap 8px); `.chip.info { background: var(--info-soft); color: var(--info) }`; `#dlgSettings details.step.flash { outline: 2px solid var(--accent); outline-offset: -2px }`; `label.switch.off { opacity: .55 }`; `.step-sum.warn { color: var(--warn) }`; the `.opt-list.flash` rule (182) goes.
`web/locales/en.json` and `fr.json`: every row of shell-settings 13.3 and the `uninstall.*` rows of 13.4 (`uninstall.hint`, `.go`, `.confirm`, `.modsKept`, `.appCloses`, `.failed`, `.user`, `.userHint`), EN and FR verbatim from those tables, "vous" in French, no long dash.

- [ ] **Step 13: Run the tests and see them pass**

Run: `python -m unittest tests.test_places tests.test_safety -v`, then `python -m unittest discover -s tests -t .`
Expected: all green (`test_uninstall`, `test_platform` and `test_best_page` included).

- [ ] **Step 14: Manual check M4 (Settings), in the scratchpad copy**

Never confirm a delete in the copy: the game folder and the `.cache` junction are the real ones; arm, then let it disarm.
1. Gear: seven folded sections, each summary filled, "Changes are saved as you make them." under the title.
2. War Thunder: type a folder that is not the game and press Enter: the red line "This folder doesn't look like a War Thunder install." under the field, the dialog stays open; type the real folder and press Enter: the summary shows it. Toggle Start minimized, close with X; reopen: kept. The same with Esc and with Done.
3. Theme seg Light: applies at once; Language Français while on My library > My maps: reloads on My maps in French; back to English.
4. Custom vehicles off: hosts and method disabled with "Used only with custom vehicles on."; back on.
5. Delete custom vehicle files (when its count is not 0) and the other game data's Delete (when built): the first click reads "Click again to delete", back after 4 s; armed, then Tab out of the section: back at once; armed, then click the same button's neighbour inside the section: still armed.
6. Uninstall: tick one part: "Delete 1 part(s)"; first click: "Click again to delete 1 part(s)"; tick another: "Delete 2 part(s)"; arm, wait 4 s: back; tick "The app itself": "WTFTD closes when it's done." shows; Cancel.
7. Game data menu > "Game data in Settings": Settings opens on Game data, the section flashes.
8. An empty copy (no `data/`, new port; do not press Accept): Settings opens, theme and folder save, Report a bug opens the Feedback dialog.

- [ ] **Step 15: Commit**

```
git add wtftd/server.py web/index.html web/app.js web/appinfo.js web/app.css web/locales/en.json web/locales/fr.json tests/test_safety.py tests/test_places.py
git commit -m "UI D: live Settings, one Settings door, arming helper, no-game block"
```
(No Co-Authored-By or "Generated with" line; never push.)

---

### Task 5: Top bar and narrow windows

**Goal:** The top bar of D: Game as a button with three states, Game data as a worded button, Feedback, Support, Theme and Settings with words or named tooltips, the Ctrl K hint, and the narrow-window table so navigation never disappears.
**Design:** foundation 2.1, 3.6 (top bar column, sub-bar, sidebar and drawer columns that need no page markup), 4.17; shell-settings 1.1-1.4, 4 (top-bar button and Settings version line), 12.1 (`paintGame`, `renderStatus`, `applyTheme`, `renderAppVersion`), 12.2 step 3 (top bar), 13.1; review 20.
**Inventory:** I001, I025, I028, I030-I040, I552, I570, I573, I589.

**Files:**
- Modify: `web/index.html` (top bar at 59-84: `#btnFeedback` and `#btnSettings` get a `<span class="top-word">` label, `#btnTheme` `data-i18n-title="theme.toLight"`, `<kbd id="kbdSearch">`; Settings Help section: `#btnAppUpdate` after `#appVersion`)
- Modify: `web/app.js` (`applyTheme` at 145, `boot` after `renderStatus()`, `paintGame` at 276, `renderStatus` at 286)
- Modify: `web/appinfo.js` (`renderAppVersion` at 45, `bindAppInfo` binds `#btnAppUpdate`)
- Modify: `web/app.css` (top bar states; the top bar rules at 558-571, 1005-1027, 1043-1044, 1476 moved to the widths of shell 1.4)
- Modify: `web/locales/en.json`, `web/locales/fr.json`
- Modify: `docs/ingame-checklist.md` (one line: the running state)
- Test: `tests/test_places.py` (helper `media_blocks`; class `TopBar`)

**Interfaces:**
- Consumes: `openSettings(sec)`, `searchKey()` (Task 4); `PLACES`, `showView`, keys `status.running`, `status.notFound` (Task 3); `launchGame()` (kept).
- Produces (skeleton, unchanged): `paintGame() -> void` (closed: "Open War Thunder" `action.launch` -> `launchGame`; running: status `.pill` `status.running`; not found: `.btn-danger` `status.notFound` -> `openSettings('game')`); `applyTheme(pref) -> void` sets `#btnTheme` title and aria-label from `theme.toLight` / `theme.toDark`; id `#kbdSearch` ("Ctrl K", "⌘ K" on macOS).
- Produces (added): `#btnAppUpdate` (Settings > Help and feedback, shown when a newer WTFTD exists); class `.top-word` (the words of Feedback and Settings); test helper `media_blocks(css, width) -> list[str]`.
- Note: `#pillPlay`, `#pillGame`, `#pillData` are written by `renderStatus()`, not index.html, so `test_top_bar_ids_kept` checks them in `renderStatus`; `action.launch` gets its text "Open War Thunder" here (Task 7's locale list then finds it done).

- [ ] **Step 1: Write the failing tests**

```python
def media_blocks(css, width):
    """The bodies of every `@media (max-width: <width>)` block of css."""
    out, i = [], 0
    while (i := css.find(f"@media (max-width: {width})", i)) >= 0:
        j = k = css.index("{", i) + 1
        depth = 1
        while depth:
            depth += {"{": 1, "}": -1}.get(css[k], 0)
            k += 1
        out.append(css[j:k - 1])
        i = k
    return out


TOP_BAR = ("search.title", "search.placeholder", "status.notFoundHint", "status.noData", "status.dataHint", "status.src.game",
           "status.src.gamedev", "status.data", "status.running", "status.notFound", "theme.toLight", "theme.toDark",
           "app.newVersionShort", "app.downloadShort", "app.updateNow", "app.newVersionHintAuto", "app.upToDate",
           "action.launch", "app.feedback", "settings.title")


class TopBar(unittest.TestCase):
    def test_top_bar_ids_kept(self):
        html, app = read("index.html"), read("app.js")
        for i in ("status", "dataMenu", "btnSettings", "btnFeedback", "btnSupport", "btnTheme", "updateBanner", "kbdSearch", "search"):
            self.assertEqual(html.count(f'id="{i}"'), 1, i)
        self.assertLess(html.index('id="updateBanner"'), html.index('<main class="layout"'))
        status = fn(app, "renderStatus")
        for i in ("pillPlay", "pillGame", "pillData"):
            self.assertEqual(status.count(f'id="{i}"'), 1, i)
        self.assertRegex(status, r'<button [^>]*id="pillGame"')  # was a span the keyboard could not reach

    def test_navigation_never_disappears(self):  # app.css:568-571 hid the whole top menu at 760 px
        for block in media_blocks(read("app.css"), "760px"):
            for sel, body in re.findall(r"([^{}]+)\{([^{}]*)\}", block):
                if re.search(r"display:\s*none", body):
                    self.assertNotRegex(sel, r"\.(sub)?tabs?(?![\w-])", sel)

    def test_bar_height_doubles_on_phones(self):
        self.assertTrue(any(re.search(r":root\s*\{[^}]*--bar-h:\s*104px", b) for b in media_blocks(read("app.css"), "760px")))

    def test_game_button_says_what_a_click_does(self):  # shell 1.3
        app = read("app.js")
        paint, status = fn(app, "paintGame"), fn(app, "renderStatus")
        self.assertIn("'action.launch'", paint)
        self.assertIn("'status.running'", paint)
        self.assertNotIn("status.gameFound", paint + status)  # the old "Game found" pill words
        self.assertIn("'status.notFound'", status)
        self.assertIn("openSettings('game')", status)

    def test_theme_tooltip_names_the_result(self):
        body = fn(read("app.js"), "applyTheme")
        self.assertIn("'theme.toLight'", body)
        self.assertIn("'theme.toDark'", body)
        self.assertNotRegex(body, r"\bconst t\b")  # t() is the translator here
        self.assertRegex(read("index.html"), r'<button [^>]*id="btnTheme"[^>]*data-i18n-title="theme\.toLight"')

    def test_top_bar_keys(self):
        keys_ok(self, TOP_BAR)
        en, fr = words("en"), words("fr")
        self.assertEqual((en["action.launch"], fr["action.launch"]), ("Open War Thunder", "Ouvrir War Thunder"))
        self.assertEqual((en["status.data"], fr["status.data"]), ("Game data v{version}", "Données du jeu v{version}"))
        self.assertEqual(en["search.title"], "Search a vehicle by name or ID ({key})")
```

- [ ] **Step 2: Run them and see them fail**

Run: `python -m unittest tests.test_places.TopBar -v`
Expected: FAIL: `kbdSearch` count 0, `pillGame` is a span, `.tabs` hidden at 760 px, no `--bar-h: 104px`, `'status.running'` not in `paintGame`, `'theme.toLight'` not in `applyTheme`, missing key `theme.toLight`.

- [ ] **Step 3: Top bar markup**

`index.html`: `#btnFeedback` becomes `class="btn btn-ghost btn-sm"` with its chat icon and `<span class="top-word" data-i18n="app.feedback"></span>` (its `data-i18n-title` kept for the icon-only widths); `#btnSettings` the same with `settings.title`; `#btnSupport` keeps `data-i18n-title="app.support"` ("Support WTFTD"); `#btnTheme` `data-i18n-title="theme.toLight"` (dark is the default theme); the `<kbd>` becomes `<kbd id="kbdSearch">Ctrl K</kbd>`; in Settings > Help and feedback, after `#appVersion`: `<button type="button" class="btn btn-sm hidden" id="btnAppUpdate"><span></span></button>`.

- [ ] **Step 4: Game, Game data, theme and update button in JS**

- `renderStatus()`: game found -> `<button class="btn btn-sm" id="pillPlay" title="${esc(st.gameDir)}"><span class="dot"></span>${icon('play', 'ic-sm play')}<span></span></button>`; not found -> `<button class="btn btn-sm btn-danger" id="pillGame" title="${esc(t('status.notFoundHint'))}"><span>${esc(t('status.notFound'))}</span></button>` and its click is `() => openSettings('game')`; `#pillData` -> `class="btn btn-sm pill-data${dev ? ' warn' : ''}"` with the existing `.pill-word` (`status.data`), `.pill-short` (`v{version}`), `.pill-src` (`status.src.*`) and caret, `aria-haspopup`/`aria-expanded` kept; no data -> `<span class="pill bad">` with `status.noData`.
- `paintGame()`: `S.gameRunning === true` -> class `pill ok`, label `t('status.running')`, `aria-disabled="true"`, no play icon; otherwise (`false` or `null`) -> class `btn btn-sm`, label `t('action.launch')`, `aria-disabled="false"`; the title is always `S.status.gameDir`. The click handler stays `if (S.gameRunning !== true) launchGame()`.
- `applyTheme(pref)`: the local `const t = resolveTheme(pref)` is renamed `mode` (it hid the translator); it then sets `$('#btnTheme').dataset.i18nTitle = mode === 'light' ? 'theme.toDark' : 'theme.toLight'` and the button's `title` and `aria-label` to `t(that key)`, so a later `I18N.apply()` keeps the right words.
- `boot()`, right after `renderStatus()`: `$('#kbdSearch').textContent = searchKey(); $('#search').title = t('search.title', { key: searchKey() });`
- `renderAppVersion()`: `#pillNewVersion` becomes `<button class="btn btn-sm btn-new" id="pillNewVersion">` with `icon(canUpdate ? 'refresh' : 'ext', 'ic-sm')` and `t(canUpdate ? 'app.newVersionShort' : 'app.downloadShort', { v: tag })` (still inserted first in `#status`); `#appVersion` text = `t('app.version', { v })` + `' · '` + `t('app.upToDate')`, or `+ ' · ' + t('app.newVersion', { v: tag })` when newer; `#btnAppUpdate` shown when newer, its span `app.newVersionShort` or `app.downloadShort`; `bindAppInfo()` binds `#btnAppUpdate` to `() => (APP.info.canUpdate ? updateApp() : openUrl(APP.info.latest.url))`.

- [ ] **Step 5: Top bar CSS and the narrow table (shell 1.4)**

The rules sit at the table's own widths (Global Constraints: `max-width` one pixel under each breakpoint, so ">= 1960 everything" holds):
- `@media (max-width: 1959px)`: `.brand-text span` (tagline) and `.pill-data .pill-src` hidden.
- `@media (max-width: 1499px)`: `.brand-text` hidden (logo only); `.top-word` hidden (Feedback and Settings icon-only); `#kbdSearch` hidden; `.topbar .search { min-width: 180px }`.
- `@media (max-width: 1219px)`: `.pill-data .pill-word` hidden and `.pill-data .pill-short { display: inline }`; `#btnSupport, #btnTheme` hidden; the places row keeps `overflow-x: auto` (rule at 1478).
- `@media (max-width: 760px)`: `:root { --bar-h: 104px }`; `.topbar { flex-wrap: wrap; align-content: center; row-gap: 6px }`; row 2 = `.topbar .tabs { order: 9; flex: 1 0 100%; overflow-x: auto }`; hidden: `#btnFeedback, #btnSupport, #btnTheme, #pillData, #pillNewVersion`. In the block at 568-571, `.tabs { display: none; }` goes (`.sidebar` stays until Task 9's Filters sheet).
- Removed: the `#pillPlay` lines of the 1960 block (the game button never becomes a dot), the `.pill-data .pill-word/.pill-short` lines of the 1700 block, `.brand-text { display: none }` of the 1220 block, `.search kbd` of the 1280 block and line 1476, `.brand-text span` of the 1000 block (`#accountName` keeps its hiding rule there: the pill stays in the top bar).
- Looks: `#pillPlay.pill.ok` keeps the `--ok` dot; `.btn #pillPlay .dot` hidden in the button state (the play icon says it); `.btn-new { border-color: var(--accent); color: var(--accent-2) }` replaces `.pill.new` (1043-1044).

- [ ] **Step 6: Words**

`en.json`, `fr.json`: the rows of shell-settings 13.1 except `data.menu.*` and `settings.keepBuilding` (Task 6), EN and FR verbatim; `action.launch` "Open War Thunder" / "Ouvrir War Thunder" (foundation 5.4); `status.data`, `search.placeholder`, `settings.title` FR as foundation 5.4 says (Task 3 may have set them: keep its text).

- [ ] **Step 7: Run the tests and see them pass**

Run: `python -m unittest tests.test_places -v`, then `python -m unittest discover -s tests -t .`
Expected: all green.

- [ ] **Step 8: Manual check M5 (Top bar), in the scratchpad copy**

1. Edge app window at 1960, 1600, 1300, 1000 and 700 px wide: every place reachable (at 700 px the places are a second row that scrolls sideways); Feedback and Settings show their words down to 1500 px and keep a tooltip below; Support and Theme gone below 1220 px; Game data reads "Game data v..." down to 1220 px, then "v...".
2. Game closed: "Open War Thunder" with the play icon; a click shows "Starting War Thunder..." (do not leave the game running in the copy session if not wanted).
3. Not found, forced in DevTools: `S.status.gameFound = false; renderStatus()`: "War Thunder not found" in red; a click opens Settings on War Thunder with the folder field focused (the check moved here from M4).
4. Theme button tooltip in dark: "Switch to the light theme"; after a click: "Switch to the dark theme"; the Ctrl K hint and the search tooltip say "Ctrl K".
5. Add to `docs/ingame-checklist.md`: "Top bar with War Thunder running: 'War Thunder is running' with a green dot, not clickable."

- [ ] **Step 9: Commit**

```
git add web/index.html web/app.js web/appinfo.js web/app.css web/locales/en.json web/locales/fr.json docs/ingame-checklist.md tests/test_places.py
git commit -m "UI D: top bar buttons and narrow windows"
```

---

### Task 6: Share and Import texts, updates, Game data menu, welcome screen, toast offset

**Goal:** The shell's shared dialogs say where things land (`{where}`), the update banner and Game data menu stop jumping pages, the game data update reloads on the page in use, the welcome screen disables places and search, and toasts rise above a Test drive foot.
**Design:** foundation 3.3 (shared dialogs table), 4.14 (offset); shell-settings 3, 5, 8 (offset), 9, 10.4, 10.5, 12.1, 12.2 step 4 (all but the drop overlay, Task 14), 13.1 (`data.menu.*`, `settings.keepBuilding`), 13.2, 13.4 (`share.*`, `onboard.*`); library 7.1, 7.3.
**Inventory:** I029, I049, I050, I149, I150, I337-I340, I399, I568, I569, I571, I576, I577, I580.

**Files:**
- Modify: `web/index.html` (`#dlgShare` at 690: the `<p data-i18n="share.text">` becomes `<p class="muted" id="shareHow"></p>`; `#dlgImport` at 704: `<p class="muted" id="importWhere"></p>` after `share.importText`, `<p class="muted" data-i18n="share.dropHint"></p>` after Task 2's `#importErr`)
- Modify: `web/share.js` (`openShareObj` at 35, `openImport` at 65)
- Modify: `web/library.js` (`importShared` at 289, `addImportedMissions` toast at 370-373)
- Modify: `web/app.js` (`dataMenu` at 235, `dataMenuPick` at 262, `renderUpdateBanner` at 1786, `startUpdate` at 1943, `showOnboarding` at 1949, `renderOnboardInfo` at 2016)
- Modify: `web/app.css` (toast offset; `body.onboarding` disabled look)
- Modify: `web/locales/*.json` (`share.text`, `share.importWhere`, `share.importedHint.vehicle|map|mission|challenge` in all 11; the other keys of this task in en and fr)
- Test: `tests/test_places.py` (class `ShellPieces`); `tests/test_challenges.py` unchanged and green

**Interfaces:**
- Consumes: `where(page)` (Task 3); `importErr(msg)`, `toast` (Task 2); `openSettings(sec)`, `dataName(m)`, `where('settings:<sec>')`, keys `source.use`, `source.inUse` (Task 4); `action.retry`, `action.setGameDir`, `place.library` (Task 3); `--foot-h` (Task 1); `.layout.drawer-page` (Task 8) and `.td-foot` (Task 7) are matched by the offset rule before they exist (inert until then).
- Produces (skeleton, unchanged): `openShareObj(obj, label) -> Promise<void>` (fills `#shareHow` with `t('share.text', { where: t('place.library') })`); `openImport() -> void` (fills `#importWhere` with `share.importWhere`, empties `#importErr`); `renderUpdateBanner(st) -> void` (Try again `action.retry`; ahead state -> `openSettings('source')`); `startUpdate(logEl, btn, barEl)` reloads with `reloadOnPage()`; `dataMenuPick(e)` build: toast with "See progress" instead of `showView('changes')`; CSS `body:has(.layout.drawer-page), body:has(.view:not(.hidden) .td-foot) { --toast-bottom: calc(var(--foot-h) + 12px) }` and `.toasts { bottom: var(--toast-bottom, 22px) }`.
- Produces (added): `updateReload` (module `let` beside `updatePoll`: the one pending auto-reload timer); the welcome screen's "Set War Thunder's folder" button is drawn by `renderOnboardInfo()` (app.js), not index.html.

- [ ] **Step 1: Write the failing tests**

```python
class ShellPieces(unittest.TestCase):
    def test_share_text_names_my_library(self):
        for lang in LANGS:
            self.assertIn("{where}", words(lang)["share.text"], lang)
        self.assertIn("t('share.text', { where: t('place.library') })", fn(read("share.js"), "openShareObj"))
        share = dialogs(read("index.html"))["dlgShare"]
        self.assertIn('id="shareHow"', share)
        self.assertNotIn('data-i18n="share.text"', share)

    def test_import_says_where_it_lands(self):
        imp = dialogs(read("index.html"))["dlgImport"]
        self.assertIn('id="importErr"', imp)
        self.assertLess(imp.index('data-i18n="share.importText"'), imp.index('id="importWhere"'))
        opener = fn(read("share.js"), "openImport")
        self.assertIn("t('share.importWhere', { setups: where('setups'), maps: where('mymaps'), missions: where('missions'), "
                      "challenges: where('challenges') })", opener)
        self.assertIn("importErr('')", opener)
        self.assertIn("where: where(", fn(read("library.js"), "importShared"))

    def test_toasts_rise_above_a_foot(self):
        css = read("app.css")
        self.assertIn("body:has(.layout.drawer-page), body:has(.view:not(.hidden) .td-foot) "
                      "{ --toast-bottom: calc(var(--foot-h) + 12px); }", css)
        self.assertRegex(css, r"\n\.toasts \{[^}]*bottom: var\(--toast-bottom, 22px\)")
        self.assertNotRegex(css, r"\n\.toasts \{[^}]*bottom: 22px")

    def test_update_reloads_on_the_page(self):
        app = read("app.js")
        update = fn(app, "startUpdate")
        self.assertIn("reloadOnPage", update)
        self.assertNotIn("location.reload", update)
        banner = fn(app, "renderUpdateBanner")
        for part in ("reloadOnPage()", "openSettings('source')", "t('action.retry')", "t('update.autoReload')"):
            self.assertIn(part, banner)
        self.assertNotIn("view = 'vehicles'", banner)  # the old reload helper that landed on Vehicles
        pick = fn(app, "dataMenuPick")
        self.assertIn("t('data.menu.progress')", pick)
        self.assertNotRegex(pick, r"'build'\)[^\n]*return showView")

    def test_welcome_screen_disables_places_and_search(self):
        app = read("app.js")
        onboard = fn(app, "showOnboarding")
        self.assertIn("$('#search').disabled = true", onboard)
        self.assertIn("'aria-disabled', 'true'", onboard)
        self.assertRegex(read("app.css"), r"body\.onboarding \.tab\[data-place\][^{]*\{[^}]*pointer-events: none")
        self.assertIn('data-open-settings="game"', fn(app, "renderOnboardInfo"))

    def test_shell_dialog_keys(self):
        keys_ok(self, ("share.text", "share.importWhere", *(f"share.importedHint.{k}" for k in ("vehicle", "map", "mission", "challenge"))), LANGS)
        keys_ok(self, ("share.importText", "share.dropHint", "share.kind.vehicle", "share.unknownVehicle", "share.unknownMap",
                       "update.now", "update.autoReload", "update.ahead", "data.menu.settings", "data.menu.building",
                       "data.menu.progress", "data.menu.game", "data.menu.gameDev", "data.menu.buildGame", "settings.keepBuilding",
                       "onboard.whereRemove", "onboard.gameNotFound"))
        en = words("en")
        for k in ("share.importedHint.vehicle", "share.importedHint.challenge", "share.unknownVehicle", "share.unknownMap",
                  "onboard.whereRemove", "onboard.gameNotFound"):
            self.assertIn("{where}", en[k], k)
        self.assertEqual(marks(en["share.importWhere"]), {"{setups}", "{maps}", "{missions}", "{challenges}"})
        self.assertEqual(en["update.now"], "Update game data")
```

- [ ] **Step 2: Run them and see them fail**

Run: `python -m unittest tests.test_places.ShellPieces -v`
Expected: FAIL: no `{where}` in `share.text` (en), `id="shareHow"` missing, `share.importWhere` missing, no `--toast-bottom` rule, `location.reload` in `startUpdate`, `return showView` in the build branch, `#search` not disabled.

- [ ] **Step 3: Share and Import**

- `index.html`: `#shareHow` and `#importWhere` and the `share.dropHint` line as listed in Files (the Import order is: `share.importText`, `#importWhere`, the code field, `#importErr`, `share.dropHint`).
- `openShareObj`: `$('#shareHow').textContent = t('share.text', { where: t('place.library') });` before `showModal()`.
- `openImport`: `$('#importWhere').textContent = t('share.importWhere', { setups: where('setups'), maps: where('mymaps'), missions: where('missions'), challenges: where('challenges') }); importErr('');`
- `importShared`: the success sub is `t('share.importedHint.' + kind, { where: where({ vehicle: 'setups', map: 'mymaps', mission: 'missions', challenge: 'challenges' }[kind]) })`; `share.unknownVehicle` and `share.unknownMap` get `where: where('settings:source')`.
- `addImportedMissions`: `t('nav.missions')`, `t('nav.myMaps')`, `t('nav.myVehicles')` become `where('missions')`, `where('mymaps')`, `where('setups')` (the three `share.importedHint.game*` texts are unchanged).

- [ ] **Step 4: Update banner, Game data menu, data update reload**

- `renderUpdateBanner(st)`: done state: when `stale`, a muted `update.autoReload` line; Reload button -> `reloadOnPage()`; "See what changed" while stale keeps `store.set('startView', 'changes'); location.reload();`, otherwise `showView('changes')`; the old `reload(view = 'vehicles')` helper goes; the auto reload: `if (stale && !updateReload) updateReload = setTimeout(later, 2500)` where `later` reloads with `reloadOnPage()` unless `S.sel`, `document.querySelector('dialog[open]')` or a focused `input, select, textarea`, in which case it waits 2500 ms more (one timer at a time). Error state: a `btn btn-sm` `action.retry` running the Update call (`api('update', {})` then `watchUpdates()`, `toastErr` on failure). Available: button text `update.now` (its key text changes). Ahead: `onclick = () => openSettings('source')`.
- `dataMenu()`: each row ends with its verb: `source.inUse` on the row in use, `source.use` on the other kept one (names from `dataName`, Task 4); the foot reads `data.menu.settings`.
- `dataMenuPick(e)` build branch: `await api('dev-build', {}); toast({ title: t('data.menu.building'), sub: t('settings.keepBuilding'), actions: [{ label: t('data.menu.progress'), run: () => showView('changes') }] }); return;`
- `startUpdate`: done -> `setTimeout(reloadOnPage, 800)` instead of `location.reload()`.

- [ ] **Step 5: Welcome screen and toast offset**

- `showOnboarding()`: `$$('.tab[data-place]').forEach(b => b.setAttribute('aria-disabled', 'true')); $('#search').disabled = true;` (Task 3 already adds `body.onboarding`).
- `renderOnboardInfo()`: when `!st.gameDir`, the War Thunder line reads `t('onboard.whereGame', { path: esc(t('onboard.gameNotFound', { where: where('settings:game') })) })` and ends with `<button type="button" class="btn btn-ghost btn-sm" data-open-settings="game">${esc(t('action.setGameDir'))}</button>` (bound by Task 4's delegated listener); `onboard.whereRemove` gets `{ where: where('settings:uninstall') }`.
- `app.css`: `body.onboarding .tab[data-place], body.onboarding .topbar .search { opacity: .4; pointer-events: none; }`; in `.toasts` (541) `bottom: 22px` becomes `bottom: var(--toast-bottom, 22px)`; the new line `body:has(.layout.drawer-page), body:has(.view:not(.hidden) .td-foot) { --toast-bottom: calc(var(--foot-h) + 12px); }`.

- [ ] **Step 6: Words**

All 11 locales: `share.text` (EN and FR of foundation 3.3), `share.importWhere` (shell 13.4), `share.importedHint.vehicle|map|mission|challenge` (shell 13.4), each with the same placeholders as en ("level" for challenges; the 9 other locales in their own majority register). en and fr: `share.importText`, `share.dropHint`, `share.kind.vehicle`, `share.unknownVehicle`, `share.unknownMap`, `onboard.whereRemove`, `onboard.gameNotFound` (shell 13.4); `update.now`, `update.autoReload`, `update.ahead` FR (13.2); `data.menu.game`, `.gameDev`, `.buildGame` FR, `data.menu.settings`, `data.menu.building`, `data.menu.progress`, `settings.keepBuilding` (13.1). Texts verbatim from those tables, no long dash.

- [ ] **Step 7: Run the tests and see them pass**

Run: `python -m unittest tests.test_places tests.test_challenges -v`, then `python -m unittest discover -s tests -t .`
Expected: all green (`Texts.test_every_challenge_is_worded_in_every_language` included).

- [ ] **Step 8: Manual check M6 (Shell), in the scratchpad copy**

1. My maps > Import: the dialog lists where setups, maps, missions and challenges land; paste `abc` and Import: the red line in the dialog, nothing else; paste a code made by Share on a saved map: the dialog closes, My maps shows it, the toast says "Find it in My library > My maps: ...".
2. Share on a setup: the text says "In WTFTD, they press Import in My library ..."; Copy code answers "Copied" in its button.
3. Banner, forced in DevTools: `renderUpdateBanner({ error: 'x' })` shows Try again; `S.status.dataAhead = { data: '2.99', game: '2.51' }; renderUpdateBanner({})` then "Read my game instead" opens Settings on Game data. The "Keep ... too" menu row is not clicked in the copy (it builds into the shared cache); its toast is held by the static test.
4. An empty copy (no `data/`, new port; do not press Accept): places and search disabled, sub-bar empty; in DevTools `S.status.gameDir = ''; renderOnboardInfo()`: "Set War Thunder's folder" shows and opens Settings on War Thunder.
5. The toast offset is seen again in M7 and M8 (the feet come with Tasks 7 and 8).

- [ ] **Step 9: Commit**

```
git add web/index.html web/share.js web/library.js web/app.js web/app.css web/locales tests/test_places.py
git commit -m "UI D: shared dialog texts, updates and welcome screen"
```

---

### Task 7: Launch page and the step bar (foundation step 4)

**Goal:** Test drive gets its step bar (id `pickbar`, values painted by `renderPickbar`) and the Launch page (recap, Mission options moved in from `#dlgMission`, Save to my library, Create mission, the created state saying where the mission is in the game); the floating bar and `pick-on` go; `goStep` and `toPicked` land; `generate` keeps its button's own label.

**Design:** foundation 2.4, 2.5, 3.2, 6.1 items 4 and 7, 6.3, 6.7 step 4; try-map-launch 4.1-4.5, 6.1, 6.2, 6.3, 6.6 items 1-3, 6.7 first bullet, 9; library 8.2 (`#btnOpenFolder`); review 13, 15.

**Inventory:** I087, I146, I155-I161, I163, I165, I189-I199, I324, I329, I575, I585 (the `ping` line).

**Files:**
- Modify: `web/index.html` (Test drive group of `<nav class="subtabs">` becomes the step bar; new `#view-launch` after `#view-challenges`; the floating `<div class="pickbar" id="pickbar">` (line ~547) and `<dialog id="dlgMission">` (lines ~674-679) removed)
- Modify: `web/maps.js` (`renderPickbar` 146-166, `onPickbarClick` 180-197, `openMissionDialog` 200-204 becomes `openLaunchView`, `renderMissionDialog` 206-217, `onMissionInput` 255-262, `bindMaps` 459-465; new `renderLaunch`, `genState`, `autoMissionTitle`)
- Modify: `web/app.js` (`PLACES`; `goStep`, `toPicked` next to `showView`; `showView` hook and the `pick-on` line; `generate` 1403-1426; new `genNote`, `openMissionsFolder`; `#btnOpenFolder` at ~660; `.gen-done` block 1047-1049 and `case 'genDone'` 1271 removed; the `ping` running line at ~2043)
- Modify: `web/bench.js:169` (toast action `run: openMissionsFolder`)
- Modify: `web/app.css` (pickbar block 1185-1191, 1204-1207 `.pk-warn/.pk-clear/.pk-plus` kept only where Launch uses them, 1232-1235, 1237, `.mp-grid` and `#view-maps ... .mp-grid` `padding-bottom: 90px` at 1210/1252; `.gen-done` 948-953 renamed `.ln-done`; new `.step-tab`, `.st-n`, `.st-sep`, `.td-foot`, `.td-why`, `.ln-card`, `.ic-back`)
- Modify: `web/locales/en.json`, `web/locales/fr.json`
- Test: `tests/test_places.py` (classes `LaunchStep`, `LaunchState`; new helpers `inner`, `JS`)
- Not touched: `web/library.js`. The skeleton said `toPicked` moves out of it, but no `toPicked` exists there today (grep): `toPicked` is new in app.js.

**Interfaces:**
- Consumes: `showView`, `PLACES`, `placeOf`, `where` (Task 3); `data-open-settings` delegated listener, `game.notFound`, `action.setGameDir` (Task 4); `toast`, `toastErr`, `promptText` (Task 2); `--foot-h` (Task 1); the frame keys `drive.*`, `launch.title`, `status.running` and shared keys `action.change remove createAgain saveLibrary saveTo openInDrive` (Task 3).
- Produces:
  - `goStep(name, { vehicle, section } = {}) -> Promise<void>` (app.js, foundation 2.5 body verbatim: `if (S.ai) return showView(name); if (vehicle) selectVehicle(vehicle); await toPicked(); if (section) S.openStep = section; showView(name); if (section) renderDrawer({ reveal: section });`)
  - `toPicked() -> Promise<void>` (app.js: `if (S.pick.vehicle && S.sel?.id !== S.pick.vehicle) await openVehicle(S.pick.vehicle);`)
  - `renderPickbar() -> void` (maps.js; paints `#stVehicle #stMap` (Task 8 adds `#stPrepare`), `.done` on their `.step-tab`, then calls `renderLaunch()`)
  - `renderLaunch() -> void` (maps.js; paints `#stLaunch`, `#launchRecap`, `#missionSum`, `#launchWhere`, the foot (`[data-pk-go]` label, class and `disabled`, `[data-pk-save]` `disabled` and `title`), `#launchWhy`; never writes `#missionDlgBody`)
  - `genState(g, key, sig) -> '' | 'created' | 'changed'` (maps.js, a function declaration)
  - `openMissionsFolder() -> Promise<void>` (app.js)
  - `generate(btn, extra = {}) -> Promise<void>` (keeps its own label; toast only when `#view-launch` is hidden)
  - `S.lastGen = { vid, file, title, key, sig, cdk, sight }`
  - attributes `data-go`, `data-pk-fit`; ids `#launchRecap #launchOptions #missionSum #launchWhere #launchWhy #stVehicle #stPrepare #stMap #stLaunch`
  - `PLACES.drive = ['vehicles', 'maps', 'launch']`
  - **Added here (not in the skeleton):** `openLaunchView() -> void` (maps.js, replaces `openMissionDialog`; the `launch` hook calls it: `renderMissionDialog(); renderLaunch();` plus the one-time `difficulty.json` load); `autoMissionTitle() -> string` (maps.js, today's placeholder expression of `renderMissionDialog`, shared with `renderLaunch`); `genNote(g) -> string` (app.js, the custom-files and sight lines, shared by the toast and the created card); attributes `data-ln-launch`, `data-ln-folder` (the created card's two buttons, handled in `onPickbarClick`).

- [ ] **Step 1: Write the failing tests**

Add to `tests/test_places.py` two helpers (`fn` of Task 2 and `node` of Task 3 are used as they are), then the two classes.

```python
def inner(html, id_):
    """The element whose id is id_, from its opening tag to its matching closing tag (same-tag depth count)."""
    s = html.rindex("<", 0, html.index(f'id="{id_}"'))
    tag, depth = re.match(r"<(\w+)", html[s:])[1], 0
    for m in re.finditer(rf"<(/?){tag}\b", html[s:]):
        depth += -1 if m[1] else 1
        if not depth:
            return html[s:s + m.end()]
    return html[s:]


JS = lambda: {p.name: p.read_text(encoding="utf-8") for p in WEB.glob("*.js")}

LAUNCH_KEYS = ["launch.purpose", "launch.recap", "launch.fitMap", "launch.changed", "launch.title",
               "mission.this", "mission.thisHint", "mission.every", "mission.everyHint", "mission.title",
               "maps.needMap", "combo.needBoth", "action.launch", "action.openFolder", "action.generate",
               "action.createAgain", "action.change", "action.remove", "action.saveLibrary", "action.saveTo",
               "action.openInDrive", "action.setGameDir", "game.notFound", "status.running", "drive.vehicle",
               "drive.prepare", "drive.map", "drive.launch", "drive.chooseOne", "drive.needVehicle",
               "drive.launchSum", "drive.created", "drive.back", "drive.where"]


class LaunchStep(unittest.TestCase):
    def test_step_bar_in_order(self):
        bar = inner(read("index.html"), "pickbar")
        self.assertTrue(bar.startswith('<div class="ptabs steps" data-place="drive" id="pickbar">'))
        self.assertEqual(re.findall(r'<button class="subtab step-tab[^"]*" data-view="(\w+)"', bar),
                         ["vehicles", "prepare", "maps", "launch"])
        self.assertEqual(re.findall(r'<b id="(st\w+)"></b>', bar), ["stVehicle", "stPrepare", "stMap", "stLaunch"])
        self.assertEqual(re.findall(r'<small data-i18n="(drive\.\w+)"', bar),
                         ["drive.vehicle", "drive.prepare", "drive.map", "drive.launch"])
        drive = re.search(r"drive: \[([^\]]*)\]", read("app.js"))[1].replace("'", "").replace(" ", "").split(",")
        self.assertIn("launch", drive)
        self.assertEqual(drive, [p for p in ("vehicles", "prepare", "maps", "launch") if p in drive])

    def test_one_create_button_inside_launch(self):
        html = read("index.html")
        self.assertEqual(html.count("data-pk-go"), 1)
        self.assertRegex(inner(html, "view-launch"), r"<button[^>]*data-pk-go[^>]*>.*?<span")

    def test_mission_options_live_in_launch(self):
        launch = inner(read("index.html"), "view-launch")
        self.assertIn('id="missionDlgBody"', inner(launch, "launchOptions"))
        self.assertTrue(inner(launch, "launchOptions").startswith('<details class="step" id="launchOptions">'))
        self.assertNotIn("style=", launch)

    def test_no_mission_dialog_left(self):
        self.assertNotIn('id="dlgMission"', read("index.html"))
        for name, src in JS().items():
            for gone in ("#dlgMission", "openMissionDialog", "data-pk-mission", "genDone"):
                self.assertNotIn(gone, src, name)

    def test_launch_never_rewrites_mission_options(self):  # Review Focus 1
        maps = read("maps.js")
        self.assertNotIn("missionDlgBody", fn(maps, "renderLaunch"))
        self.assertNotIn("renderMissionDialog", fn(maps, "renderLaunch"))
        self.assertTrue(fn(maps, "onMissionInput").rstrip().endswith("renderLaunch();\n}"))

    def test_go_links_win_over_the_row(self):
        body = fn(read("maps.js"), "onPickbarClick")
        row = body.index("closest('[data-pk]')")
        self.assertLess(body.index("closest('[data-go]')"), row)
        self.assertLess(body.index("closest('[data-pk-fit]')"), row)
        self.assertNotIn("showView('maps')", body)

    def test_generate_keeps_its_own_label(self):
        g = fn(read("app.js"), "generate")
        self.assertIn("const span = btn.querySelector('span'), label = span.textContent;", g)
        fin = g[g.index("finally"):]
        self.assertIn("span.textContent = label;", fin)
        self.assertIn("renderPickbar();", fin)
        self.assertNotIn("t('action.generate')", g)
        self.assertIn("$('#view-launch').classList.contains('hidden')", g)

    def test_missions_folder_has_one_door(self):
        js = JS()
        self.assertEqual([n for n, s in js.items() for _ in re.finditer(r"api\('open-folder'", s)], ["app.js"])
        self.assertIn("api('open-folder'", fn(js["app.js"], "openMissionsFolder"))
        self.assertIn("$('#btnOpenFolder').addEventListener('click', openMissionsFolder)", js["app.js"])

    def test_no_floating_bar(self):
        self.assertNotIn("pick-on", read("app.js"))
        self.assertNotIn("pick-on", read("app.css"))
        self.assertNotIn('class="pickbar"', read("index.html"))
        self.assertNotRegex(read("app.css"), r"\.pickbar\b")

    def test_launch_keys(self):
        keys_ok(self, LAUNCH_KEYS)
        en, fr = words("en"), words("fr")
        self.assertEqual((en["action.launch"], fr["action.launch"]), ("Open War Thunder", "Ouvrir War Thunder"))
        self.assertEqual((en["action.openFolder"], fr["action.openFolder"]),
                         ("Open the missions folder", "Ouvrir le dossier des missions"))
        self.assertEqual((en["mission.title"], fr["mission.title"]), ("Mission options", "Options de la mission"))
        self.assertEqual(en["combo.needBoth"], "Choose a vehicle and a map first.")


GEN_STATE = r"""
const fs = require('fs'), vm = require('vm');
globalThis.S = {}; globalThis.store = { get: (k, d) => d, set() {} }; globalThis.t = k => k; globalThis.$ = () => null;
vm.runInThisContext(fs.readFileSync(process.argv[1], 'utf8'));
const g = { key: 'v|s|', sig: 'A' };
console.log(JSON.stringify([genState(null, 'v|s|', 'A'), genState(g, 'w|s|', 'A'), genState(g, 'v|s|', 'A'),
  genState(g, 'v|s|', 'B'), genState(g, 'v|s|', null)]));
"""


@unittest.skipUnless(shutil.which("node"), "needs node")
class LaunchState(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.got = json.loads(node(GEN_STATE, WEB / "maps.js"))

    def test_nothing_created(self):
        self.assertEqual(self.got[:2], ["", ""])

    def test_created_for_this_pair(self):
        self.assertEqual(self.got[2], "created")

    def test_changed_since_created(self):
        self.assertEqual(self.got[3], "changed")

    def test_a_pair_answer_without_sig(self):
        self.assertEqual(self.got[4], "created")
```

- [ ] **Step 2: Run them and see them fail**

Run: `python -m unittest tests.test_places.LaunchStep tests.test_places.LaunchState -v`
Expected: every `LaunchStep` test FAILs (`ValueError: substring not found` from `inner(..., "view-launch")` / `"pickbar"`, `AssertionError` on `#dlgMission`, `pick-on`, the label) and `LaunchState` errors in `setUpClass` (`ReferenceError: genState is not defined` from node).

- [ ] **Step 3: Markup (`web/index.html`)**

- The Test drive group of the sub-bar becomes (exact attribute order, the tests read it):
  ```html
  <div class="ptabs steps" data-place="drive" id="pickbar">
    <button class="subtab step-tab" data-view="vehicles" role="tab"><i class="st-n"><span>1</span><svg class="ic-sm"><use href="#i-check"/></svg></i><span class="st-txt"><small data-i18n="drive.vehicle"></small><b id="stVehicle"></b></span></button>
    <svg class="ic-sm st-sep"><use href="#i-chev"/></svg>
    <button class="subtab step-tab hidden" data-view="prepare" role="tab"> ...2... drive.prepare ... <b id="stPrepare"></b></button>
    <svg class="ic-sm st-sep hidden"><use href="#i-chev"/></svg>
    <button class="subtab step-tab" data-view="maps" role="tab"> ...3... drive.map ... <b id="stMap"></b></button>
    <svg class="ic-sm st-sep"><use href="#i-chev"/></svg>
    <button class="subtab step-tab" data-view="launch" role="tab"> ...4... drive.launch ... <b id="stLaunch"></b></button>
  </div>
  ```
  The Prepare tab and the separator before it carry class `hidden` until Task 8 (prepare is not in `PLACES` yet; `showView('prepare')` falls back to `vehicles`).
- New view, after `#view-challenges`:
  ```html
  <div class="view hidden" id="view-launch">
    <div class="page-head"><div><h2 data-i18n="launch.title"></h2><p class="muted" data-i18n="launch.purpose"></p></div></div>
    <section class="ln-card"><h3 data-i18n="launch.recap"></h3><div id="launchRecap"></div></section>
    <details class="step" id="launchOptions"><summary class="step-head"><span class="step-title" data-i18n="mission.title"></span><span class="step-sum" id="missionSum"></span><svg class="step-chev"><use href="#i-chev"/></svg></summary><div class="step-body" id="missionDlgBody"></div></details>
    <div id="launchWhere"></div>
    <div class="dr-foot td-foot">
      <button class="btn btn-ghost" data-go="maps"><svg class="ic ic-back"><use href="#i-chev"/></svg><span data-i18n="drive.back"></span></button>
      <span class="muted td-why" id="launchWhy"></span>
      <button class="btn" data-pk-save><svg class="ic"><use href="#i-save"/></svg><span data-i18n="action.saveLibrary"></span></button>
      <button class="btn btn-primary btn-lg" data-pk-go><svg class="ic"><use href="#i-file"/></svg><span></span></button>
    </div>
  </div>
  ```
  The Create span has no `data-i18n`: `renderLaunch` writes "Create mission" or "Create again" and `generate` restores what it read. `#missionDlgBody` loses its inline `style` (test).
- Remove `<div class="pickbar" id="pickbar"></div>` from `main.layout` and the whole `<dialog class="modal" id="dlgMission">`.

- [ ] **Step 4: `web/maps.js`**

- `function genState(g, key, sig) { return !g || g.key !== key ? '' : sig && g.sig !== sig ? 'changed' : 'created'; }` (try-map-launch 6.2, exact; a declaration so node sees it).
- `autoMissionTitle() -> string`: today's `auto` expression from `renderMissionDialog` (`vid && S.cfg?.vehicle === vid ? autoTitle() : \`Test Drive: ${v ? I18N.unit(v.id) : '…'}\``); `renderMissionDialog` uses it for the title placeholder.
- `renderPickbar()`: no markup any more. Paints `#stVehicle` (`I18N.unit(v.id)` or `t('drive.chooseOne')`), `#stMap` (`sv ? sv.name : scenarioName(s)` or `drive.chooseOne`, plus ` <span class="pk-warn">pick.mismatch</span>` when `!scenarioFits(s, v)`), toggles `.done` on the `.step-tab` of each (vehicle picked, map picked), then `renderLaunch()`.
- `renderLaunch()`:
  - `state`: `const key = missionKey(); const sig = S.lastGen?.key === key && S.cfg?.vehicle === S.pick.vehicle && S.cfg?.scenario === S.pick.scenario ? JSON.stringify(missionPayload()) : null; const state = genState(S.lastGen, key, sig);` (the payload is built only when a creation of this pair exists).
  - `#stLaunch`: `drive.created` when `state === 'created'`, else `drive.launchSum`; `.done` on its tab when created.
  - `#launchRecap`: two `.pk-slot` rows (today's `slot()` helper moved here). Vehicle: thumb `unitImgTag`, `<small>pick.vehicle</small>`, name or `pick.chooseVehicle`, sub `className(v.k)` then `<button class="mb-link" data-go="prepare">drive.prepare</button>`; map: thumb `<span class="pk-map" data-level>`, `pick.map`, name or `pick.chooseMap`, sub as today (kind, `· scenarioName` for a saved map, `editor.changes {n}` when edits), and when it does not fit: `<span class="chip warn">pick.mismatch</span> <button class="btn btn-sm" data-pk-fit>launch.fitMap</button>`. A filled row ends with `<button class="btn btn-sm pk-change">action.change</button><button class="btn btn-ghost btn-sm" data-pk-clear="vehicle|map">action.remove</button>` (Change has no attribute of its own: the row's `[data-pk]` branch handles it). The recap markup string is kept in a module variable and written only when it changed, then `observeThumbs($('#launchRecap'))`, so typing in Mission options does not blink the pictures.
  - `#missionSum`: `(missionOpts().title || autoMissionTitle()) + ' · ' + (S.mission.difficulty ? I18N.diff(S.mission.difficulty) : t('mission.diffInGame'))`.
  - `#launchWhere`: state `''`: `<p class="muted">drive.where {title}</p>`; `created` / `changed`: card `<div class="ln-done[ warn]">` with check icon, `toast.generated {file}`, `drive.where {title: S.lastGen.title}`, `genNote(S.lastGen)` when not empty, `launch.changed` when changed, then `[Open War Thunder]` (`data-ln-launch`, play icon, `btn-primary` only when created; replaced by `<span class="pill ok"><span class="dot"></span>status.running</span>` when `S.gameRunning === true`) and `[Open the missions folder]` (`data-ln-folder`, folder icon).
  - Foot: `[data-pk-go]` span `action.createAgain` and class `btn` (no primary) when created, else `action.generate` and `btn-primary`; `disabled` when `!v || !s || !S.status?.gameFound`. `[data-pk-save]` `disabled` when `!v || !s`, `title = t('action.saveTo', { name: t('nav.missions') })`. `#launchWhy`: `combo.needBoth` / `drive.needVehicle` / `maps.needMap`, else without a game folder `${esc(t('game.notFound'))} <button class="btn btn-sm" data-open-settings="game">action.setGameDir</button>`, else empty.
- `onPickbarClick(e)`, branches in this order: `[data-go]` -> `goStep(el.dataset.go)`; `[data-pk-fit]` -> `MP.kind = 'fit'; MP.touched = true; goStep('maps')`; `[data-pk-clear]` (unchanged); `[data-pk-go]` (unchanged); `[data-pk-save]` -> `saveCombo()`; `[data-ln-launch]` -> `launchGame()`; `[data-ln-folder]` -> `openMissionsFolder()`; then the row `closest('[data-pk]')`: map -> `goStep('maps')`, vehicle unchanged (`showView('vehicles')` then `openVehicle(S.pick.vehicle)` or focus `#search`). The `data-pk-mission` branch goes.
- `openMissionDialog` becomes `openLaunchView()`: `renderMissionDialog(); renderLaunch(); if (!S.difficulty) getData('difficulty.json').catch(() => ({})).then(d => { S.difficulty = d; if (!$('#view-launch').classList.contains('hidden')) renderMissionDialog(); });` (no `showModal`).
- `renderMissionDialog()`: same fields, `data-mo` and `data-mdiff*` attributes; regrouped as try-map-launch 4.1: `<h4>mission.this</h4><p class="hint">mission.thisHint</p>` + title, file name, description; `<h4>mission.every</h4><p class="hint">mission.everyHint</p>` + mission type + `difficultyHTML(v)`. `mission.hint` is no longer printed.
- `onMissionInput(e)`: unchanged body, last line `renderLaunch();`.
- `bindMaps()`: the two `#pickbar` listener lines (461-462) bind `#view-launch` instead (the step bar has no `data-pk`); the three `#missionDlgBody` listeners stay as they are.

- [ ] **Step 5: `web/app.js` and `web/bench.js`**

- `PLACES.drive = ['vehicles', 'maps', 'launch']`.
- `toPicked` and `goStep` right after `showView`, bodies as in Interfaces.
- `showView`: hook `if (name === 'launch') openLaunchView();` next to the other open hooks; delete the `pick-on` toggle line.
- `generate(btn, extra = {})`: first line `const span = btn.querySelector('span'), label = span.textContent;`; `S.lastGen = { vid: S.cfg.vehicle, file: r.file, title: body.title, key: missionKey(), sig: JSON.stringify(body), cdk: r.cdkFiles?.length || 0, sight: r.sight || null };`; the `renderDrawer()` call after it goes; the toast only `if ($('#view-launch').classList.contains('hidden'))`, with `title: t('toast.generated', { file })`, `sub: t('drive.where', { title }) + genNote(S.lastGen)`, `ms` as today (`r.sight ? 20000 : 12000`), actions `[{ label: t('action.launch'), icon: 'play', primary: true, run: launchGame }, { label: t('action.openInDrive'), run: () => { showView('vehicles'); openVehicle(vid); } }]` with `vid` captured before the toast; `finally { btn.disabled = false; span.textContent = label; renderPickbar(); }`.
- `genNote(g) -> string`: `(g.cdk ? ' ' + t('toast.cdkHint', { n: g.cdk }) : '') + (g.sight?.error ? ' ' + t('sight.failed', ...) : g.sight?.vehicles?.length ? ' ' + t('sight.installed', ...) : '')` (today's toast text, moved).
- `openMissionsFolder()`: `try { const r = await api('open-folder', {}); if (!r.ok) toast({ title: t('game.notFound'), err: true, ms: 10000, actions: [{ label: t('action.setGameDir'), run: () => openSettings('game') }] }); } catch (e) { toastErr(e); }` (the server answers `{ ok: false }` only when no game folder is set, `server.py:1347-1353`).
- `$('#btnOpenFolder').addEventListener('click', openMissionsFolder);`
- `renderDrawer`: remove the `.gen-done` block; `bindDrawer`: remove `case 'genDone'`.
- `ping`: `if (p.running !== S.gameRunning) { S.gameRunning = p.running; paintGame(); renderLaunch(); }` (the created card swaps its button for the running pill).
- `web/bench.js:169`: the second toast action becomes `{ label: t('action.openFolder'), icon: 'folder', run: openMissionsFolder }` (one door for the missions folder; today a missing folder is silent there too).

- [ ] **Step 6: `web/app.css`**

- Remove: `.pickbar` rules (1185-1189, 1232-1234), `body.pick-on .compare-tray` (1190), `body.pick-on #view-...` paddings (1237), `padding-bottom: 90px` of `.mp-grid` (1210) and the `#view-maps .mp-section:last-child .mp-grid` rule (1252), `.pk-plus`, `.pk-clear` (Remove is a worded button now). Keep `.pk-slot`, `.pk-thumb`, `.pk-txt`, `.pk-warn` (Challenges and the recap).
- Rename `.gen-done*` to `.ln-done*` with `--ok` border and `--ok-soft` fill; `.ln-done.warn` with `--warn` / `--warn-soft`.
- Add: `.step-tab` (row, gap 8 px, 48 px), `.st-n` (24 px circle, `--line-2` border, `--fs-sm` 700); `.st-n svg { display: none }`, `.step-tab.done .st-n { background: var(--ok); border-color: var(--ok); color: var(--accent-ink) }`, `.step-tab.done .st-n span { display: none }`, `.step-tab.done .st-n svg { display: block }`; `.step-tab.active .st-n { border-color: var(--accent); color: var(--accent) }`; `.step-tab[aria-disabled="true"] { opacity: .5 }`; `.st-txt small` (`--fs-xs`, muted), `.st-txt b` (`--fs-md`, ellipsis); `@media (max-width: 1219px) { .st-txt b { max-width: 140px } }`, `@media (max-width: 760px) { .st-txt b { display: none } }`; `.ic-back { transform: rotate(180deg) }`.
- `.td-foot { position: sticky; bottom: 0; margin: 24px -22px -40px; min-height: var(--foot-h); z-index: 5 }`, `.td-why { margin-left: auto; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; font-size: var(--fs-sm) }` (margins match `.view` padding 18 22 40); `.ln-card` (surface card, radius 12 px, padding 16 px); `#launchRecap .pk-slot { width: auto; height: auto }`.
- `@media (max-width: 760px)`: recap rows wrap (Change and Remove on their own line), `#view-launch .td-foot { flex-wrap: wrap }`, `#view-launch [data-pk-save] { order: -1; flex-basis: 100% }`, `body:has(#view-launch:not(.hidden)) { --foot-h: 116px }` (Task 6's toast offset reads it on `body`).

- [ ] **Step 7: Words (`web/locales/en.json`, `fr.json`)**

New: `launch.purpose` "Check your mission, then create it: War Thunder lists it in its user missions." / "Vérifiez votre mission, puis créez-la : War Thunder la range dans ses missions utilisateur."; `launch.recap` "Your mission" / "Votre mission"; `launch.fitMap` "Choose a map for this vehicle" / "Choisir une carte pour ce véhicule"; `launch.changed` "You changed the mission since it was created: create it again to play these changes." / "Vous avez changé la mission depuis sa création : créez-la à nouveau pour jouer ces changements."; `mission.this` "This mission" / "Cette mission"; `mission.thisHint` "Kept for this vehicle and this map. Automatic until you type." / "Gardés pour ce véhicule et cette carte. Automatiques tant que vous n'écrivez rien."; `mission.every` "Every mission" / "Toutes les missions"; `mission.everyHint` "Used for every mission you create, until you change them." / "Valent pour toutes les missions que vous créez, jusqu'à ce que vous les changiez."; `maps.needMap` "Choose a map first." / "Choisissez d'abord une carte.".
Changed (key kept; skip a line Task 3 or 5 already wrote): `combo.needBoth` "Choose a vehicle and a map first." / "Choisissez d'abord un véhicule et une carte."; `action.launch` "Open War Thunder" / "Ouvrir War Thunder"; `action.openFolder` "Open the missions folder" / "Ouvrir le dossier des missions"; `mission.title` "Mission options" / "Options de la mission".
Left unused, not deleted: `mission.hint`, `combo.save`, `pick.clear`, `pick.select`, `pick.selected`, `toast.generatedHint` (still In battle's).

- [ ] **Step 8: Run and see them pass**

Run: `python -m unittest tests.test_places -v` then `python -m unittest discover -s tests -t .`
Expected: `LaunchStep` and `LaunchState` OK; the whole suite OK (`test_safety` ThePage: no inline handler or script; `test_best_page` regex still finds `best` in `PLACES.game`).

- [ ] **Step 9: Manual check M7 (Launch), Edge app window, scratchpad copy of the app**

1. Pick a vehicle and a map, open Launch: recap rows, `#missionSum`, the `drive.where` line; Create mission: created card with the file and `drive.where`, step 4 reads "Mission created", the foot button reads "Create again" (not primary), no toast.
2. Type in Mission options' title: the field keeps focus at every key, the recap pictures do not blink, the card turns warn ("You changed the mission...") and the foot button is primary "Create mission" again.
3. Change the map on Map: back on Launch the card warns.
4. Vehicle row Change: step 1 with the preview on the picked vehicle; its Prepare link opens step 1 too (Prepare page comes with Task 8); map row Change: Map; a map not made for the vehicle: warn chip and "Choose a map for this vehicle" goes to Map with the fit switch on.
5. With War Thunder running (or `S.gameRunning = true` from the console): the card shows the "War Thunder is running" pill instead of Open War Thunder.
6. Open the missions folder with the game folder unset in Settings: error toast "War Thunder wasn't found on this PC." with "Set War Thunder's folder" opening Settings on its folder field; the reason line beside the disabled Create says the same.
7. My hangar's one-click Create mission: toast with Open War Thunder and Open in Test drive, the page stays; Challenges "Play again" keeps its own label after creating.
8. Reload on Launch: it comes back on Launch.

- [ ] **Step 10: Commit**

```bash
git add web/index.html web/maps.js web/app.js web/bench.js web/app.css web/locales/en.json web/locales/fr.json tests/test_places.py
git commit -m "UI D: Launch page and step bar"
```

---

### Task 8: Prepare page and the preview (foundation step 5)

**Goal:** The drawer is the step 1 preview (hero only, labelled actions, "Prepare this vehicle") and, on `.layout.drawer-page`, the Prepare page (hero column, folded sections with summaries, one foot); every jump to a step goes through `goStep`; AI unit mode is guarded; one function builds a setup's summary.

**Design:** foundation 2.4 (step 2 value), 2.5, 2.6 (Escape order, Ctrl K in AI mode), 3.2 (Prepare foot), 3.6 (`--drawer-user`), 6.1 items 1, 2, 4, 5, 6, 6.2, 6.7 step 5; try-vehicle-prepare 0, 1.6, 1.7, 2.1-2.6, 3, 7.1, 7.2 (all but the sidebar and results-bar items of Task 9), 8; in-battle Q8; review 2, 4, 7, 11, 12, 14; decisions TV Q1-Q8.

**Inventory:** I085, I089-I145, I147, I148, I151-I153, I162, I164, I283, I284, I582 (Escape and Ctrl K), I597.

**Files:**
- Modify: `web/index.html` (the Prepare step tab and its separator lose class `hidden`; `<div class="view hidden" id="view-prepare"></div>` after `#view-vehicles`)
- Modify: `web/app.js` (`PLACES.drive`; `showView` head and classes; `openUnitLoadout` 770, `aiEnd` 786; the keydown at ~681; drawer drag 598-615; `stepHTML` 981; `renderDrawer` 989; new `prepSummaries`; `bindDrawer` 1227; `saveSetup` 1456; `fuelLabel` 1209; `cheatsSummary` 1515 removed; `ammoBody`, `modsBody`, `cheatsBody`, `conditionsBody`, `advancedBody`)
- Modify: `web/maps.js` (`renderPickbar` paints `#stPrepare`; `renderLaunch` vehicle sub; `setupForScenario` 438)
- Modify: `web/library.js:121`, `web/history.js:121` (literal `showView('maps')` -> `goStep('maps')`)
- Modify: `web/stats.js` (`upgSwitchHTML` 87, `economyHTML` 334: labels and tooltips only)
- Modify: `web/compare.js` (`compareButtonHTML` 20, `toggleCompare` 9), `web/changes.js` (`chPanelLine` 296), `web/mods.js` (`moPanelHTML` 50), `web/bench.js` (`bnPanelHTML`: label `bn.measureIt`), `web/loadout.js` (bar labels, saved rows `save` icon, "Leave empty", merged hint)
- Modify: `web/app.css` (drawer geometry, `.drawer-away`, `body.ai-on`, compare tray on Prepare, `.btn-tile`, `.hero .br.cur`, `.prep-head`, grip, `.step-num` rules 367 and 372 removed)
- Modify: `web/locales/en.json`, `fr.json`; `compare.added` in all 11 `web/locales/*.json`
- Test: `tests/test_places.py` (class `PrepareStep`)

**Interfaces:**
- Consumes: `goStep`, `toPicked`, `renderPickbar`, `renderLaunch`, `data-go` (Task 7); `openSettings`, `data-open-settings="cdk"`, `disarm`, `where('settings:cdk')` (Task 4); `promptText`, `toast` (Task 2); `--foot-h` (Task 1); frame keys `drive.next.prepare drive.next.map drive.dblHint drive.allSections drive.foldSections prepare.title prepare.purpose vp.*`, `action.view saveLibrary saveTo saved openTab reset openSettings close` (Task 3).
- Produces:
  - `prepSummaries(v, d, c) -> { loadout, ammo, mods, cheats, conditions, advanced, step, set }` (app.js; plain text, callers escape; `step` = "<loadout>, <n> cheat(s)" or "<loadout>, no cheats", plus ", {n} characteristic(s) changed" when any; with `d` or `c` missing it returns the defaults, `step` "Stock, no cheats" / "Série, aucune triche"). **Change from the skeleton:** it also returns `set: { loadout, ammo, mods, cheats, conditions, advanced }` (booleans: the section differs from its default), which `stepHTML`'s `set` needs.
  - `stepHTML(key, title, summary, body, set) -> string` (no number; open when `$('#drawer').classList.contains('full') || S.openStep === key`; `.set` on `.step-sum`)
  - `renderDrawer({ keepScroll = true, reveal = null } = {}) -> void` (three modes; `const page = $('.layout').classList.contains('drawer-page')`, `const full = S.drawerFull && !S.ai && page`)
  - `showView` head: `if (S.ai) { if (name !== 'maps') aiEnd(false); return; }` then `if (!placeOf(name)) name = 'vehicles';` then `if (name === 'prepare' && !S.byId.has(S.pick.vehicle)) name = 'vehicles';`
  - classes `.layout.drawer-page`, `.layout.drawer-away`, `body.ai-on` (with `#search` disabled); `data-act="startEdit"`; CSS var `--drawer-user` (fed once from the kept key `wtftd.drawerW`); `PLACES.drive = ['vehicles', 'prepare', 'maps', 'launch']`
  - **Changed here:** `fuelLabel(pct, c = S.cfg)` (reads `c`, so `prepSummaries` works on any setup); `cheatsSummary` removed (`prepSummaries` is the only summary). **Moved to Task 9:** the `setUpgrade` guard line (it calls Task 9's `syncModes`).

- [ ] **Step 1: Write the failing tests**

Add to `tests/test_places.py` (Task 5's `media_blocks` and Task 7's `JS` are reused):

```python
PREPARE_KEYS = ["prepare.change", "prepare.keepHint", "prepare.sumCheats", "prepare.sumNoCheats", "prepare.sumChars",
                "loadout.customHint", "loadout.saveThis", "loadout.emptyPylon", "ammo.emptyOpt", "ammo.defaultOpt",
                "ammo.sum", "ammo.sumDefault", "ammo.sumSight", "ammo.swapped", "sight.howTitle", "sight.how",
                "mods.offShort", "mods.offText", "mods.resetDone", "cheat.sum", "cheat.mapNote", "cond.startEdit",
                "cond.sumFuel", "cond.sumStart", "adv.allModsHint", "ch.vehicleSee", "compare.added", "bn.measureIt",
                "loadout.default", "loadout.new", "loadout.note", "mods.stockShort", "mods.resetAll", "cheat.repair",
                "adv.allModsOn", "adv.allModsOff", "sight.hint", "cond.startMoved", "drive.next.prepare",
                "drive.next.map", "drive.dblHint", "drive.allSections", "drive.foldSections", "prepare.title",
                "prepare.purpose", "vp.favorite", "vp.owned", "vp.compare", "vp.model", "vp.wiki", "action.view"]


class PrepareStep(unittest.TestCase):
    def test_every_drawer_action_has_a_case(self):
        app = read("app.js")
        src = app.replace(fn(app, "renderUpdateBanner"), "")  # the update banner's data-act are its own
        src += "".join(read(f) for f in ("compare.js", "changes.js", "mods.js", "bench.js", "stats.js"))
        acts = set(re.findall(r'data-act="([\w-]+)"', src))
        cases = set(re.findall(r"case '([\w-]+)'", fn(app, "bindDrawer")))
        self.assertEqual(acts - cases, set())
        self.assertIn("startEdit", acts)

    def test_no_literal_step_in_show_view(self):
        pages = set(re.findall(r"'(\w+)'", re.search(r"const PLACES = \{(.*?)\};", read("app.js"), re.S)[1]))
        for name, src in JS().items():
            for page in re.findall(r"showView\('(\w+)'\)", src):
                self.assertIn(page, pages - {"prepare", "maps", "launch"}, f"{name}: showView('{page}')")

    def test_ai_mode_cancels_any_other_page(self):
        app = read("app.js")
        self.assertEqual(fn(app, "showView").split("\n")[2].strip(),  # [0] is empty, [1] the signature
                         "if (S.ai) { if (name !== 'maps') aiEnd(false); return; }")
        self.assertIn("if (S.ai) return showView(name);", fn(app, "goStep"))
        self.assertIn("document.body.classList.add('ai-on');", fn(app, "openUnitLoadout"))
        self.assertIn("$('#search').disabled = true;", fn(app, "openUnitLoadout"))
        self.assertIn("document.body.classList.remove('ai-on');", fn(app, "aiEnd"))
        self.assertIn("$('#search').disabled = false;", fn(app, "aiEnd"))
        self.assertRegex(read("app.css"), r"body\.ai-on :is\(\.tabs, \.subtabs\) \{[^}]*pointer-events: none")

    def test_compare_tray_shows_on_prepare(self):
        rule = re.search(r"body\.no-sidebar \.layout\.drawer-page #compareTray \{([^}]*)\}", read("app.css"))[1]
        for v in ("display: flex", "left: 18px", "bottom: calc(var(--foot-h) + 12px)", "max-width: 284px"):
            self.assertIn(v, rule)
        tc = fn(read("compare.js"), "toggleCompare")
        self.assertIn("$('#compareTray').offsetParent === null", tc)
        self.assertIn("'compare.added'", tc)

    def test_full_window_only_on_prepare(self):  # Review Focus 3
        app = read("app.js")
        dr = fn(app, "renderDrawer")
        self.assertIn("const page = $('.layout').classList.contains('drawer-page')", dr)
        self.assertIn("const full = S.drawerFull && !S.ai && page", dr)
        self.assertIn("$('#drawer').classList.toggle('full', full)", dr)
        self.assertNotIn("S.drawerFull", fn(app, "stepHTML"))

    def test_saved_width_cannot_beat_the_phone_rule(self):  # Review Focus 3
        app, css = read("app.js"), read("app.css")
        self.assertIn("setProperty('--drawer-user'", app)
        self.assertNotIn("setProperty('--drawer-w'", app)
        self.assertIn("store.get('drawerW', 0)", app)  # the stored width keeps its key
        self.assertRegex(css, r"\n\.drawer \{[^}]*width: var\(--drawer-user, var\(--drawer-w\)\)")
        self.assertRegex("".join(media_blocks(css, "760px")), r"\.drawer \{[^}]*width: 100vw")

    def test_start_on_prepare_needs_a_known_vehicle(self):  # Review Focus 5
        sv = fn(read("app.js"), "showView")
        guard = "if (name === 'prepare' && !S.byId.has(S.pick.vehicle)) name = 'vehicles';"
        self.assertIn(guard, sv)
        self.assertLess(sv.index("if (!placeOf(name)) name = 'vehicles';"), sv.index(guard))

    def test_one_summary_source(self):
        js = JS()
        self.assertEqual(sum(s.count("function prepSummaries(") for s in js.values()), 1)
        self.assertIn("prepSummaries(", fn(js["app.js"], "renderDrawer"))
        self.assertIn("prepSummaries(", fn(js["maps.js"], "renderPickbar"))
        self.assertIn("prepSummaries(", fn(js["maps.js"], "renderLaunch"))
        self.assertFalse([n for n, s in js.items() if "cheatsSummary" in s])

    def test_prepare_keys(self):
        keys_ok(self, PREPARE_KEYS)
        en, fr = words("en"), words("fr")
        self.assertEqual((en["loadout.default"], fr["loadout.default"]), ("Stock", "Série"))
        self.assertEqual(fr["mods.stockShort"], "Série")
        self.assertEqual((en["adv.allModsOn"], en["adv.allModsOff"]),
                         ("All modifications unlocked: on", "All modifications unlocked: off"))
        self.assertEqual(en["cond.startMoved"],
                         "Where and how you start (ground or air, altitude, speed, heading) is set on the map.")
```

- [ ] **Step 2: Run them and see them fail**

Run: `python -m unittest tests.test_places.PrepareStep -v`
Expected: FAIL on every test (`startEdit` missing and `genDone`-free cases; `showView('maps')` in history.js and library.js; no AI guard; no tray rule; `S.drawerFull` in `stepHTML`; `setProperty('--drawer-w'`; no prepare guard; `cheatsSummary` still used; missing keys).

- [ ] **Step 3: Router, AI guard, keyboard (`web/index.html`, `web/app.js`)**

- index.html: drop `hidden` from the Prepare step tab and the separator before it; add `<div class="view hidden" id="view-prepare"></div>`.
- `PLACES.drive = ['vehicles', 'prepare', 'maps', 'launch']`.
- `showView(name)`: remove today's first line (leaving full screen); the head is the three lines of Interfaces, in that order (Review Focus 5); keep Task 3's state lines; then `$('.layout').classList.toggle('drawer-page', name === 'prepare')`, `$('.layout').classList.toggle('drawer-away', name !== 'vehicles' && name !== 'prepare')`; then the picked-vehicle fallback `if (['prepare', 'maps', 'launch'].includes(name) && S.pick.vehicle && S.sel?.id !== S.pick.vehicle) openVehicle(S.pick.vehicle);`; then `if (S.sel && S.cfg?.vehicle === S.sel.id && (name === 'vehicles' || name === 'prepare')) renderDrawer({ keepScroll: false });` (the `S.cfg` test skips a vehicle whose details are still loading: `openVehicle` sets `S.sel` before its `await` and renders itself when done); `if (name === 'weapons') openWeaponsView();` without `closeDrawer()`.
- `openUnitLoadout`: after `S.ai = ...` add `document.body.classList.add('ai-on'); $('#search').disabled = true;`. `aiEnd`: after `S.ai = null;` add `document.body.classList.remove('ai-on'); $('#search').disabled = false;`. The X of the AI panel keeps `data-act="close"` (-> `aiEnd(false)`), tooltip `ai.cancel`.
- keydown (app.js ~681): Ctrl/Cmd K starts with `if (S.ai) return;`. Escape, after the dialog test, in foundation 2.6 order: `if (e.target.closest('input, select, textarea')) return; if (S.ai) return aiEnd(false); const page = $('.view:not(.hidden)')?.id; if (page === 'view-prepare') { if (S.drawerFull) toggleDrawerFull(); } else if (page === 'view-vehicles' && S.sel) closeDrawer();` (Task 9 inserts the Filters sheet before the preview).

- [ ] **Step 4: The drawer (`web/app.js`)**

- Drag (598-615): `setDrawerW` writes `--drawer-user` (not `--drawer-w`); the boot line still reads `store.get('drawerW', 0)` and applies it as `--drawer-user` (same clamp `Math.min(savedW, innerWidth - 320)`); `up` stores `parseInt(getComputedStyle(document.documentElement).getPropertyValue('--drawer-user'), 10)` under the same key `drawerW`.
- `prepSummaries(v, d, c)`: loadout = today's expression (`c.pylons ? boundLoadout(c)?.name || loadout.customShort : preset ? presetLabel(v, preset) : loadout.default`); ammo = ground `ammo.sum {used, cap, list}` (list "30 DM53, 12 DM12A1" from the filled slots' shell names) else `ammo.sumDefault` or the belt names joined, + `ammo.sumSight` when `c.sight`; mods = `cdkOn() ? (countMods(c.mods) ? mods.count : mods.stockShort) : mods.offShort`; cheats = `cheat.sum {n, names}` or `cheat.none` (count rule of today's `cheatsSummary`, on `c`; names = the labels the Cheats section prints for each active card, the crew level and the repair interval, joined with ", "); conditions = `cond.sumFuel {v: fuelLabel(c.fuel, c)}` + `cond.sumStart` when `c.edits?.player`; advanced = `adv.allModsOn` / `adv.allModsOff`; step = loadout + ", " + (`prepare.sumCheats {n}` or `prepare.sumNoCheats`) + (countMods ? ", " + `prepare.sumChars {n}` : ""); set = loadout: custom pylons or a non-default preset, ammo: a sight or ammo different from `defaultCfg(v, d).ammo`, mods: countMods > 0, cheats: n > 0, conditions: `c.fuel` or a start on the map, advanced: `!c.allMods`.
- `stepHTML(key, title, summary, body, set)`: no `.step-num`; open rule of Interfaces.
- `renderDrawer`, modes per foundation 6.2 and try-vehicle-prepare 1.6, 2.1-2.5, 3:
  - preview (not page, not AI): head row chips + X (`data-act="close"`, `action.close`); five `.btn.btn-tile` (icon above the word, `aria-pressed` on the first three): `data-act="fav"` `vp.favorite` (title `drawer.favorite`/`drawer.unfavorite`), `data-act="own"` `vp.owned` (`hg.mark`/`hg.unmark`), `compareButtonHTML(v)`, `data-act="model3d"` `vp.model` (`model.view`), `<a class="btn btn-tile">` `vp.wiki` (`drawer.wiki`, not printed when `v.mod`); picture, identity, BR tiles labelled `t('filters.mode.' + MODES[i])` with `.cur` on `S.f.brMode`; `statsBlockHTML(v)`; lines `chPanelLine`, `moPanelHTML`, `limitsHTML`, `bnPanelHTML`; no sections; foot `<button class="btn btn-primary btn-lg" data-act="select">` chevron + `drive.next.prepare`, then `<p class="muted dbl-hint">drive.dblHint</p>`.
  - page: the same hero with `<button class="btn btn-ghost btn-sm" data-go="vehicles">prepare.change</button>` in the X slot; `<div class="prep-head">` (h2 `prepare.title`, `<p class="muted prep-step">` the step value, `<p class="muted">prepare.purpose`, `<button class="btn btn-ghost btn-sm" data-act="full" aria-pressed>` `drive.allSections` / `drive.foldSections`); sections in order loadout, ammo, mods (always), cheats, conditions (flyers), advanced, summaries and `set` from `prepSummaries`; foot left `[Back]` (`data-go="vehicles"`, `ic-back`), `[View .blk file]` (`data-act="preview"`, eye icon, `action.view`), `[Share]` (`data-act="share"`, `share.button`); `<span class="muted td-why">prepare.keepHint</span>`; right `[Save to my library]` (`data-act="save"`, save icon, `action.saveLibrary`, title `t('action.saveTo', { name: t('nav.myVehicles') })`), `[Choose the map]` (`btn-primary btn-lg`, `data-go="maps"`, `drive.next.map`).
  - AI: as today (banner, loadout and ammo only, Cancel / Apply), no expand button.
  - `scrollTop` zones and `reveal` unchanged; `if (reveal && !full)`.
- Section bodies: Loadout with CDK off: `loadout.note` (`{where}` = `where('settings:cdk')`) + `<button class="btn btn-sm" data-open-settings="cdk">action.openSettings</button>`; CDK on: one `loadout.customHint` line above the grid. Ammunition: option texts `ammo.emptyOpt` / `ammo.defaultOpt`; aircraft gun "Replace with" leaves `ammoBody` and a replaced gun's belt shows `ammo.swapped {gun}`; sight hint `sight.hint` (`{where}` = `t('place.mods') + ' > ' + t('mo.sights')`) + `<details class="help"><summary>sight.howTitle</summary>sight.how</details>`. Characteristics (always printed): CDK off body `mods.offText` (`{where}` = `where('settings:cdk')`) + the `data-open-settings="cdk"` button; CDK on: `gunSwapHTML` under each air or helicopter gun group (same `data-modswap`, same `cfg.mods.guns.<i>.swap`), per-field reset worded `action.reset` ghost `btn-sm` (same `data-modreset`). Cheats: last line `cheat.mapNote` + `<button class="btn btn-sm" data-go="maps">drive.next.map</button>`. Fuel and start: `cond.startMoved` + `<button class="btn btn-sm" data-act="startEdit">cond.startEdit</button>`. Advanced: `adv.allModsHint` under the switch. Heads: `step.start` on conditions (not `step.fuel`).
- `bindDrawer`: before the `switch`, `if (b.dataset.go) return goStep(b.dataset.go);`; `case 'select': return goStep('prepare', { vehicle: v.id });`; `case 'startEdit': return goStep('maps').then(() => S.pick.scenario && setupForScenario(S.pick.scenario, S.pick.variant).then(ok => ok && openEditor()));`; `case 'reset-mods'`: keep `const was = c.mods`, `c.mods = {}`, `renderDrawer()`, `toast({ title: t('mods.resetDone'), ms: 10000, actions: [{ label: t('action.undo'), run: () => { c.mods = was; if (S.cfg === c) renderDrawer(); } }] })`. No case for `data-open-settings` (Task 4's listener).
- `saveSetup`: toast `t('action.saved', { name: t('nav.myVehicles'), item: name })`, action `{ label: t('action.openTab', { name: t('nav.myVehicles') }), run: () => showView('setups') }`, default `ms`.
- `fuelLabel(pct, c = S.cfg)` reads `c` instead of `S.cfg`; `cheatsSummary` deleted.

- [ ] **Step 5: Other files**

- `web/maps.js`: `renderPickbar` paints `#stPrepare` with `prepSummaries(v, S.details.get(v.id), S.cfg?.vehicle === v.id ? S.cfg : S.cfgs.get(v.id)).step` (defaults when no vehicle), sets its tab `aria-disabled="true"` and `title = t('drive.needVehicle')` when no vehicle is picked, `.done` when one is; `renderLaunch`'s vehicle sub = `className(v.k) + ' · ' + <the same .step>` before the Prepare link; `setupForScenario(sid, variantId)` first line `await toPicked();`.
- `web/library.js:121` -> `await goStep('maps');` (the handler is already async); `web/history.js:121` -> `if (b.dataset.mbmap) goStep('maps').then(() => openMapDialog(b.dataset.mbmap));`.
- `web/stats.js` (no new top-level code): `upgSwitchHTML` prints a visible `<span class="upg-label">upg.label</span>` and `title="upg.everywhere"` on its `.seg` (the `.vstat` tiles untouched: test_best_duel); `economyHTML`'s seg gets the visible label `filters.gameMode` and `title` `filters.gameModeHint`.
- `web/compare.js`: `compareButtonHTML(v)` -> `<button class="btn btn-tile[ on]" data-act="compare" aria-pressed title="compare.add|remove">` sliders icon, `vp.compare`, `<span class="tab-count">n</span>` when `S.compare.length`; `toggleCompare` after adding: `if ($('#compareTray').offsetParent === null) toast({ title: t('compare.added', { v: I18N.unit(id), n: S.compare.length, max: CMP_MAX }), actions: S.compare.length >= 2 ? [{ label: t('compare.button', { n: S.compare.length }), run: () => openCompare() }] : [] });`.
- `web/changes.js`: `chPanelLine` -> the muted line `ch.vehicleLine` + `<button class="btn btn-sm" data-act="changes">ch.vehicleSee</button>`.
- `web/mods.js`: `moPanelHTML` buttons worded `mo.preview` / `mo.openFolder` (same `data-act`), still `''` without skins.
- `web/bench.js`: `bnPanelHTML` button text `bn.measureIt` (same `data-act="bench"`).
- `web/loadout.js`: bar buttons worded `loadout.saveThis`, `action.rename`, `loadout.new`, `action.delete`; saved rows `star` icon -> `save`; the pylon picker's empty button `loadout.emptyPylon`; the custom-mode grid hint is the one `loadout.customHint` line (`loadout.dragHint` no longer printed). The `edit` icon waits for Task 17 (no `#i-edit` yet); the delete Undo is Task 16's.

- [ ] **Step 6: `web/app.css`**

- `.drawer { width: var(--drawer-user, var(--drawer-w)) }`, `.layout.drawer-open .content { margin-right: var(--drawer-user, var(--drawer-w)) }` and the same in `.layout.drawer-open .compare-tray`'s `max-width`; inside `@media (max-width: 760px)`: `.drawer { width: 100vw }`.
- `.layout.drawer-page .drawer { left: 0; width: auto; transform: none; box-shadow: none; border-left: 0 }`, `.drawer-page .drawer-resize { display: none }`, `.drawer-page .dr-foot .btn-primary { flex: none }`; page, not full: `.drawer-page .drawer:not(.full) .dr-scroll { display: grid; grid-template-columns: 320px minmax(0, 1fr); align-items: start }` with `.hero { grid-column: 1; grid-row: 1 / span 20; position: sticky; top: 0; max-height: 100%; overflow-y: auto }` and every other child in column 2; full: today's `.drawer.full` rules plus `.drawer.full .prep-head { grid-column: 2 / -1; grid-row: 1 }`; under 1100 px one column (the existing 1100 rule, extended to the page). `.prep-step { display: none }` and `@media (max-width: 760px) { .prep-step { display: block } }`.
- `body:not(.ai-on) .drawer-away .drawer { display: none } body:not(.ai-on) .drawer-away .content { margin-right: 0 }`; `body.ai-on :is(.tabs, .subtabs) { pointer-events: none; opacity: .5 }`.
- `body.no-sidebar .layout.drawer-page #compareTray { display: flex; left: 18px; bottom: calc(var(--foot-h) + 12px); max-width: 284px }`.
- `.btn-tile` (column, icon above the word, `--fs-xs`, `[aria-pressed="true"]` with Task 1's "on" recipe); `.hero .br.cur` (accent ring); `.dbl-hint`; `.drawer-resize { cursor: ew-resize }` and its `::after` 4 px wide; remove `.step-num` (367) and `.step.open .step-num` (372).

- [ ] **Step 7: Words**

en and fr: every row of try-vehicle-prepare 8 "New" except the filter group (`filters.*`, `drive.stepValue`, `chip.*`, `tree.count`, `view.treeHint`, `sort.statsGroup`, `results.noFav`: Task 9) and `hg.markedOne` / `hg.unmarkedOne` (Task 16); `loadout.defaultPreset` only if the preset list reads wrong with "Stock" (check three aircraft). Every row of its "Changed texts" except `filters.weapon`, `filters.premium`, `wpick.*`, `tree.pickNation` (Task 9), plus `loadout.default` "Stock" / "Série". `sight.how` = the second sentence of today's `sight.hint` in each language, every "→" written " > ". `cond.startMoved` = foundation 5.4 text. `bn.measureIt` "Measure on the Test bench" / "Mesurer au banc d'essai". `compare.added` "{v} added to the comparison ({n}/{max})" / "{v} ajouté à la comparaison ({n}/{max})" in all 11 locales (test_compare), translated in de, ru, pl, es, pt, it, cs, zh, ja with the same placeholders.

- [ ] **Step 8: Run and see them pass**

Run: `python -m unittest tests.test_places -v` then `python -m unittest discover -s tests -t .`
Expected: `PrepareStep` OK, earlier classes still OK; `test_compare` (`compare.added` in all 11), `test_best_duel`, `test_best_page`, `test_safety` OK.

- [ ] **Step 9: Manual check M8 (Prepare), Edge app window, scratchpad copy**

try-vehicle-prepare 7.3's list without the step 1 filters:
1. Double-click is Task 9: here click a card, then "Prepare this vehicle": Prepare shows that vehicle, no flash of the previous one; step 2 value in the step bar.
2. Prepare at 1440 px (two columns), "Show every section" (three columns, Escape turns it off, nothing else closes), under 1100 px (one column), at 700 px (one column, the step value under the title).
3. Every section with custom vehicles on and off: Characteristics always listed; off, "Open Settings" lands on Custom vehicles; Reset all characteristics then Undo.
4. A ground vehicle and an aircraft with pylons; Set it on the map with and without a picked map (editor over Map, or Map asking for a map).
5. AI unit mode from the map editor: Cancel, Apply, Escape; with the loadout open, a toast's "Open {name}" and Ctrl K: loadout cancelled, the editor back over Map, no other page; place tabs and step bar inert, search disabled.
6. Compare tray above the Prepare foot, no "added" toast there; adding from Best vehicles toasts "added".
7. View .blk file, Share, Save to my library (toast "Saved to My setups: ..." with "Open My setups").
8. With `wtftd.drawerFull = true` and `wtftd.drawerW = 1400` stored (DevTools), reload on Vehicles: the preview is a side panel, at 700 px it is full width (Review Focus 3).
9. `wtftd.startView = "prepare"` with `wtftd.pick.vehicle` set to an id that is not in the data: reload opens Vehicles, no dead page (Review Focus 5).

- [ ] **Step 10: Commit**

```bash
git add web/index.html web/app.js web/maps.js web/library.js web/history.js web/stats.js web/compare.js web/changes.js web/mods.js web/bench.js web/loadout.js web/app.css web/locales tests/test_places.py
git commit -m "UI D: Prepare page and preview"
```

---

### Task 9: Step 1 Vehicle: folded filters, chips, Filters sheet (foundation step 6)

**Goal:** The filter sidebar folds into groups whose head shows the value, active filters show as removable chips above the grid (and on My setups), Game mode and Upgrades get their own block, the Filters sheet serves narrow windows, and a double click on a card prepares it.

**Design:** foundation 3.4, 3.6 (Filters sheet, step value at <= 760 px), 4.6, 4.12, 4.16, 6.7 step 6; try-vehicle-prepare 1.1-1.5, 1.8, 7.2 (sidebar, results bar, `#gridEmpty`, `clearFilters`, `renderFilterSummary`, chip delegation, `buildSidebar`, `renderRoles`, `applyFilters`, `dblclick`, `#btnFilters`, stats.js), 8 (filter keys); library 2.2 (`#setupChips`, `setups.show`), 8.8 step 6; review 19.

**Inventory:** I054-I084, I086, I294-I296, I311, I376.

**Files:**
- Modify: `web/index.html` (`#sidebar` 107-150: head, modes block, six `<details>` groups, the sheet's `#filtersDone`; `.results-bar` ~154: `#btnFilters`, `#stepValue`, `#filterChips`; `#viewMode` Tree button `data-i18n-title="view.treeHint"`; `#gridEmpty` ~171: `#gridClear`, `#gridHangar` without `data-i18n`; `#wpDone` `action.done`; `#view-setups`: `<button class="btn btn-sm filters-btn" data-fopen></button><div class="fchips" id="setupChips"></div>` before `#setupList`)
- Modify: `web/app.js` (`renderRoles` 320, `buildSidebar` 332, `applyFilters` 390, `renderTree`'s count at ~555, `bindUI` 581-648 (grid and tree `dblclick`, `#btnReset` 648), keydown Escape; new `clearFilters`, `renderFilterSummary`, `renderFilterChips`, `syncModes`)
- Modify: `web/stats.js` (`setUpgrade` 96 one line; `renderStatFilters` 272, `updateSortOptions` 261, `renderWeaponChosen` 218)
- Modify: `web/library.js` (`renderSetups` 38: `setupsShown()`, `renderFilterChips($('#setupChips'))`)
- Modify: `web/app.css`, `web/locales/en.json`, `fr.json`
- Test: `tests/test_places.py` (class `VehicleStep`)

**Interfaces:**
- Consumes: `goStep` (Task 7); `prepSummaries`, `.layout.drawer-page` (Task 8); `setFilter`, `applyFilters`, `setUpgrade`, `vehicleFilter`, `upgSwitchHTML` (kept); `filters.open`, `filters.gameMode`, `filters.gameModeHint`, `upg.everywhere`, `action.clearFilters`, `action.removeFilter`, `action.openTab`, `action.done` (Task 3).
- Produces:
  - `clearFilters() -> void` (body = today's `#btnReset` arrow: `setFilter({ cat: 'all', nations: [], ranks: [], brMin: BR_MIN, brMax: BR_MAX, fav: false, owned: false, prem: false, hidden: false, q: '', stats: {}, wsel: [], roles: [] })`; keeps `brMode`, `S.upg`, `sort`, `view`); bound to `#btnReset`, `#gridClear` and the chips rows' Clear button
  - `renderFilterSummary() -> void` (first line of `applyFilters()`, before `syncStickyOffset()` and the tree return)
  - `renderFilterChips(el) -> void` (one renderer: chips in sidebar order + Clear filters at the end; called with `$('#filterChips')` by `renderFilterSummary` and with `$('#setupChips')` by `renderSetups`)
  - `syncModes() -> void` (`$('#upgSide').innerHTML = upgSwitchHTML();`; called by `buildSidebar` and by `setUpgrade` under `if (typeof syncModes === 'function')`)
  - `data-fchip` patches `cat | nations | ranks | br | roles | stat:<k> | w:<k> | fav | owned | prem | hidden | q`
  - ids `#filterChips #setupChips #btnFilters #stepValue #gridClear #upgSide`
  - **Added here (not in the skeleton):** ids `#filtersDone` (the sheet's "Show {n} vehicles|setups" primary), `#nationsHint`, `#sumNations #sumRanks #sumBr #sumTypes #sumStats #sumOptions`; attribute `data-fopen` (`#btnFilters` and My setups' Filters button, one delegated listener); `setupsShown() -> object[]` (library.js, the setups `renderSetups` lists, also counted by the sheet). Task 11 keeps the `renderFilterChips($('#setupChips'))` line and `setupsShown()` when it rewrites `renderSetups`.
  - **Skeleton correction:** `#wpSelSide` (and `#btnWeapons`) are printed by `renderStatFilters` inside `#statFilters`; they were never in index.html. The test checks them in stats.js.

- [ ] **Step 1: Write the failing tests**

```python
VEHICLE_KEYS = ["filters.modesHint", "filters.nationsHint", "filters.treeNation", "filters.modNation",
                "filters.modNationHint", "filters.typeNeedCat", "filters.premiumHint", "filters.sum.nations",
                "filters.sum.ranks", "filters.sum.br", "filters.sum.types", "filters.sum.stats", "filters.sum.options",
                "filters.brRange", "filters.show", "drive.stepValue", "chip.rank", "chip.br", "chip.range", "chip.min",
                "chip.max", "chip.carries", "chip.search", "tree.count", "view.treeHint", "sort.statsGroup",
                "results.noFav", "setups.show", "filters.open", "filters.gameMode", "filters.gameModeHint",
                "upg.everywhere", "action.clearFilters", "action.removeFilter", "action.openTab", "action.done",
                "filters.weapon", "filters.premium", "wpick.title", "wpick.hint", "wpick.more", "tree.pickNation"]


class VehicleStep(unittest.TestCase):
    def test_sidebar_ids_once(self):
        html = read("index.html")
        for i in ("sidebar cats nations ranks brMode brMin brMax brFill brMinLabel brMaxLabel roleSection roles "
                  "statFilters optFav optOwned optPrem optHidden btnReset resultsCount viewMode sortWrap sort tree grid "
                  "gridEmpty gridHangar gridClear sentinel filterChips setupChips btnFilters stepValue upgSide "
                  "filtersDone nationsHint").split():
            self.assertEqual(html.count(f'id="{i}"'), 1, i)
        stats = read("stats.js")
        self.assertEqual(stats.count('id="btnWeapons"'), 1)
        self.assertEqual(stats.count('id="wpSelSide"'), 1)

    def test_filter_groups_fold_without_script(self):
        side = inner(read("index.html"), "sidebar")
        groups = re.findall(r'<details class="step side-group" data-group="(\w+)"( open)?', side)
        self.assertEqual([g for g, _ in groups], ["nations", "ranks", "br", "type", "stats", "options"])
        self.assertEqual([g for g, o in groups if o], ["nations", "ranks", "br"])
        self.assertIn('<details class="step side-group" data-group="type" id="roleSection">', side)
        for sum_id, inside in (("sumNations", "nations"), ("sumRanks", "ranks"), ("sumBr", "brRange"),
                               ("sumTypes", "roles"), ("sumStats", "statFilters"), ("sumOptions", "optFav")):
            self.assertLess(side.index(f'id="{sum_id}"'), side.index(f'id="{inside}"'))
        self.assertNotIn("classList.toggle('hidden'", fn(read("app.js"), "renderRoles"))

    def test_one_chip_renderer_two_rows(self):
        app = read("app.js")
        self.assertEqual(sum(s.count("function renderFilterChips(") for s in JS().values()), 1)
        self.assertIn("renderFilterChips($('#filterChips'))", fn(app, "renderFilterSummary"))
        self.assertIn("renderFilterChips($('#setupChips'))", fn(read("library.js"), "renderSetups"))
        af = fn(app, "applyFilters")
        self.assertLess(af.index("renderFilterSummary();"), af.index("syncStickyOffset();"))

    def test_clear_filters_keeps_the_modes(self):
        app = read("app.js")
        body = fn(app, "clearFilters")
        self.assertNotIn("brMode", body)
        self.assertNotIn("upg", body)
        for k in ("cat: 'all'", "nations: []", "ranks: []", "brMin: BR_MIN", "brMax: BR_MAX", "q: ''", "stats: {}",
                  "wsel: []", "roles: []"):
            self.assertIn(k, body)
        for i in ("btnReset", "gridClear"):
            self.assertIn(f"$('#{i}').addEventListener('click', clearFilters)", app)

    def test_double_click_prepares(self):
        ui = fn(read("app.js"), "bindUI")
        self.assertIn("addEventListener('dblclick'", ui)
        self.assertIn("goStep('prepare', { vehicle:", ui)

    def test_vehicle_step_keys(self):
        keys_ok(self, VEHICLE_KEYS)
        en, fr = words("en"), words("fr")
        self.assertEqual((en["filters.weapon"], fr["filters.weapon"]), ("Carries", "Emporte"))
        self.assertEqual((en["filters.premium"], fr["filters.premium"]),
                         ("Premium and event only", "Premium et événement uniquement"))
        self.assertEqual((en["tree.pickNation"], fr["tree.pickNation"]), ("Choose a nation", "Choisissez une nation"))
        self.assertEqual((en["setups.show"], fr["setups.show"]), ("Show {n} setups", "Voir {n} configurations"))
```

- [ ] **Step 2: Run them and see them fail**

Run: `python -m unittest tests.test_places.VehicleStep -v`
Expected: FAIL (`gridClear`, `filterChips`... count 0; no `<details ... side-group`; `renderFilterChips` absent; `clearFilters` absent; no `dblclick`; missing keys).

- [ ] **Step 3: Markup (`web/index.html`)**

Sidebar, top to bottom (try-vehicle-prepare 1.2 and 7.2; every existing id kept):
- `<div class="side-head"><h3 data-i18n="filters.title"></h3><button class="btn btn-ghost btn-sm" id="btnReset"><span data-i18n="action.clearFilters"></span></button></div>` (moved from the foot; sticky).
- `#cats` section unchanged.
- `<div class="side-section side-modes">`: `<div class="side-title" data-i18n="filters.gameMode"></div>` + `#brMode` (moved out of the BR title, `data-i18n-title="filters.gameModeHint"`), `<div id="upgSide"></div>`, `<p class="hint" data-i18n="filters.modesHint"></p>`.
- Six groups `<details class="step side-group" data-group="X"[ open]><summary class="step-head"><span class="step-title" data-i18n="..."></span><span class="step-sum" id="sum..."></span><svg class="step-chev"><use href="#i-chev"/></svg></summary><div class="step-body">(existing markup)</div></details>`: `nations` open (`#nations` + `<p class="hint" id="nationsHint"></p>`), `ranks` open, `br` open (`#brRange`, labels), `type` with `id="roleSection"` on the `<details>` (no class `hidden`), `stats` (`#statFilters`), `options` (the four switches; `<p class="hint" data-i18n="filters.premiumHint">` under `#optPrem`, `<p class="hint" data-i18n="filters.hiddenHint">` under `#optHidden`).
- Last: `<button class="btn btn-primary btn-block" id="filtersDone"></button>` (the sheet's close; shown at <= 760 px only).
Results bar: `<button class="btn btn-sm" id="btnFilters" data-fopen></button><span class="muted" id="stepValue"></span>` before `#resultsCount`, `<div class="fchips" id="filterChips"></div>` after it. `#gridEmpty`: `<button class="btn btn-sm" id="gridClear"><span data-i18n="action.clearFilters"></span></button>`; `#gridHangar` loses `data-i18n`. `#wpDone` `data-i18n="action.done"`. `#view-setups`: the Filters button and `#setupChips` before `#setupList`.

- [ ] **Step 4: `web/app.js`**

- `clearFilters()` as Interfaces; `#btnReset` and `#gridClear` call it.
- `renderFilterSummary()`: `#sum*` texts (defaults `filters.sum.*`; set: nations names joined with `new Intl.ListFormat(I18N.code).format`, ranks `ROMAN` joined the same way, BR `filters.brRange {min, max}`, types role names, stats and carried weapons names, options the labels on) with `.set` when not default; `#nationsHint` `filters.nationsHint` or (tree view) `filters.treeNation`; `#btnReset.disabled` when no chip; every `[data-fopen]` labelled `t('filters.open', { n: chips })`; `#stepValue` `t('drive.stepValue', { step: t('drive.vehicle'), value: picked short name or t('drive.chooseOne') })`; `#filtersDone` `t('filters.show', { n: S.vehicles.filter(vehicleFilter()).length })` on Vehicles, `t('setups.show', { n: setupsShown().length })` on My setups; then `renderFilterChips($('#filterChips'))`.
- `renderFilterChips(el)`: one `<span class="chip fchip">text<button data-fchip="patch" aria-label title="action.removeFilter {name}">x icon</button></span>` per active group in sidebar order (texts of try-vehicle-prepare 1.3: `cat.*`, nation list, `chip.rank {list}`, `chip.br {min, max, mode}` with `mode` = `t('filters.mode.' + MODES[S.f.brMode])`, role list, per stat `chip.range` / `chip.min` / `chip.max` with the unit after the value, per weapon `chip.carries {name: wpName(k)}`, option labels, `chip.search {q}`), then `<button class="btn btn-ghost btn-sm" data-fclear>action.clearFilters</button>` when any chip; empty string when none. Over three nations the list stays a list (no "{n} nations" key exists; the summary ellipsis handles length).
- One delegated `$('.content')` click: `[data-fchip]` -> `setFilter(patch)` (`cat` -> `{ cat: 'all', roles: [] }`, `nations` / `ranks` / `roles` / `wsel` entries -> emptied or filtered, `br` -> `{ brMin: BR_MIN, brMax: BR_MAX }`, `stat:<k>` -> `stats` without `k`, `w:<k>` -> `wsel` without `k`, options -> `false`, `q` -> `''`); `[data-fclear]` -> `clearFilters()`; `[data-fopen]` -> `document.body.classList.add('filters-open')`. `#filtersDone` click -> remove `filters-open`.
- `syncModes()` as Interfaces; `buildSidebar()` calls it and prints the "Mods" nation button `<button class="nation nation-mods" data-n="other" title="filters.modNationHint">filters.modNation</button>` after the flags when `S.vehicles.some(v => v.mod)`.
- `renderRoles()`: no `hidden` toggle; with `cat === 'all'` prints `<p class="hint">filters.typeNeedCat</p>` in `#roles`.
- `applyFilters()`: first line `renderFilterSummary();`; `#gridEmpty`: `f.fav && !S.favs.size` -> `results.noFav`, owned none -> `hg.emptyGrid` with `#gridHangar` text `t('action.openTab', { name: t('nav.hangar') })`, else `results.empty`; `#gridClear` shown whenever the grid is empty. `renderTree`'s count -> `t('tree.count', { n: <vehicles in this tree>, m: <those the filters keep, the undimmed ones> })`.
- `bindUI()`: `grid` and `tree` `dblclick` -> `const c = e.target.closest('.card[data-id], .tcard[data-id]'); if (c && !e.target.closest('[data-own]')) goStep('prepare', { vehicle: c.dataset.id });` (a tree folder is `.tcard.tfolder` with `data-group` and no `data-id`, so the selector skips it).
- Escape (Task 8's chain): before the preview close, `else if (document.body.classList.contains('filters-open')) document.body.classList.remove('filters-open');`.

- [ ] **Step 5: `web/stats.js` and `web/library.js`**

- `setUpgrade`: after `store.set(...)`, `if (typeof syncModes === 'function') syncModes();` (node tests load stats.js without app.js; same guard as `bvRefresh`).
- `renderStatFilters`: label `filters.weapon` ("Carries"), stat label with its unit (`statLabel(k) + unit` in the `<span>`, not only the title); `renderWeaponChosen` and the side chips' x: `title="action.removeFilter {name}"`.
- `updateSortOptions`: the stat options in `<optgroup label="sort.statsGroup">`, no arrows.
- library.js: `const setupsShown = () => { const pass = vehicleFilter({ hidden: true }); return S.setups.filter(s => { const v = S.byId.get(s.vehicle); return !v || pass(v); }); };` (today's two lines of `renderSetups`, moved); `renderSetups` uses it and calls `renderFilterChips($('#setupChips'))` first.

- [ ] **Step 6: `web/app.css`**

`.side-head` (sticky top 0, row between); `.side-group .step-head` (foundation 4.12 look, Task 1's `details.step` rules); `.step-sum.set { color: var(--accent-2) }`; `.fchips { display: flex; flex-wrap: wrap; gap: 6px; align-items: center }`; `.nation-mods` (text button, flag size); `#btnFilters, #stepValue, #filtersDone, .filters-btn { display: none }`; `@media (max-width: 760px)`: `.sidebar { display: none }` (once, whichever task left it), `body.filters-open .sidebar { display: block; position: fixed; inset: var(--top-h) auto 0 0; width: min(320px, 90vw); z-index: 25; overflow-y: auto }`, and `#btnFilters, #stepValue, #filtersDone, .filters-btn { display: inline-flex }`.

- [ ] **Step 7: Words**

en and fr: the filter rows of try-vehicle-prepare 8 "New" (`filters.modesHint` to `filters.show`, `drive.stepValue`, `chip.*`, `tree.count`, `view.treeHint`, `sort.statsGroup`, `results.noFav`, texts as written there), `setups.show` "Show {n} setups" / "Voir {n} configurations" (library 9.1); changed `filters.weapon` "Carries" / "Emporte", `filters.premium` "Premium and event only" / "Premium et événement uniquement", `wpick.title` "Vehicles that carry…" / "Véhicules qui emportent…", `wpick.hint` (try-vehicle-prepare 1.8), `wpick.more` FR "{n} de plus - affinez la recherche", `tree.pickNation` "Choose a nation" / "Choisissez une nation". `filters.reset` left unused.

- [ ] **Step 8: Run and see them pass**

Run: `python -m unittest tests.test_places -v` then `python -m unittest discover -s tests -t .`
Expected: `VehicleStep` OK with the earlier classes; `test_best_duel` OK (`setUpgrade` without app.js); `test_safety` OK.

- [ ] **Step 9: Manual check M9 (Vehicle step), Edge app window, scratchpad copy**

1. Groups fold and unfold, each head shows its value (accent when set); Type with category All says it needs a category.
2. Set a nation, ranks, a BR range, a stat, a carried weapon, Favorites only and a search text: one chip each, the x of each removes that one filter; Clear filters removes all but keeps Game mode, Upgrades, Sort and Tree/Grid.
3. Favorites only with no favorite: own sentence and Clear filters; Owned only with none: "Open My hangar" and Clear filters.
4. Upgrades switched in the sidebar repaints the preview's switch, and the reverse.
5. At 700 px: "Filters (n)" opens the sheet, "Show n vehicles" and Escape close it; the step value sits before the count.
6. My setups shows the same chips; at 700 px its Filters button opens the sheet ending with "Show n setups".
7. Double-click a card not yet previewed: Prepare opens on it; a double click on the owned check does not.

- [ ] **Step 10: Commit**

```bash
git add web/index.html web/app.js web/stats.js web/library.js web/app.css web/locales/en.json web/locales/fr.json tests/test_places.py
git commit -m "UI D: step 1 filters and chips"
```

---

### Task 10: Map step and map editor

**Goal:** The Map step holds the map panel inline (variants, Map settings fold, Units and routes, Save) right of the tile grid; a tile click chooses the map's best variant; Create my map; the map editor gets its words, Esc in a field, Reset with Undo shown inside the editor, the WebGL message and Game mode in its vehicle picker. Then the owner's first checkpoint (Test drive done).

**Design:** try-map-launch 2.1-2.9, 3.1-3.3, 6.1 (`#view-maps`, `#dlgMap`, `#dlgEditor`), 6.2 (maps.js rows, editor.js, map3d.js), 6.3, 6.5, 6.6, 6.7 bullets 2-3, 8.1, 9; foundation 2.5, 3.6 (step 3 value), 6.3; review 1, 12; decisions TM Q1, Q2, Q6, Q7, Q9, Q11.

**Inventory:** I011, I167-I188, I200-I244, I359, I593.

**Files:**
- Modify: `web/index.html` (`#view-maps` at 210-218; `#dlgMap` at 682-688 removed; `#dlgEditor` head and `#edTools` at 812-835)
- Modify: `web/maps.js` (`MP` at 8; `pickScenario` line 98; `renderMaps` 323-350; `openMapDialog` 352-357; `renderMapDialog` 359-411; `mapSettingsHTML` 414-425; `openMapsView` 453-457; `bindMaps` 459-505; `onVariantClick` 508-551; `renderLaunch` map row)
- Modify: `web/editor.js` (`openEditor` 257; `#edTools` click 1036-1048; `#dlgEditor` keydown 1055; menu items 1112, 1119, 1150; inspector 1407, 1428, 1477, 1570; `edAutoHTML` 1317-1325; `edVehicleField` 1517-1525; `edFilterHTML` 1528-1556; the My setups tab's empty line 1683; the inspector click delegation at ~1772)
- Modify: `web/map3d.js` (`m3Toggle` 963-991)
- Modify: `web/app.css` (maps block 1208-1253)
- Modify: `docs/ingame-checklist.md` (new section after `## 2an.`)
- Modify: `web/locales/en.json`, `web/locales/fr.json`; `mapset.title` in all 11 `web/locales/*.json`
- Test: `tests/test_places.py` (helper `view_part`, classes `MapStep`, `BestVariant`)

**Interfaces:**
- Consumes: `goStep`, `toPicked`, `renderLaunch`, `data-go` (Task 7); `promptText(title, value, okLabel)` with `t('action.rename')`, `toast` in dialogs (Task 2); `where('mymaps')` (Task 3); `setFilter`.
- Produces: `bestScenario(map) -> object | undefined` (the chosen variant on this map, else the first installed in panel order: fits the vehicle, game test drive before free, then battle layout, then side); `chooseMap(map) -> Promise<void>`; `createMyMap() -> Promise<void>`; `mapSetSum() -> string` ("As in the scenario" or non-default values joined with " · "); `openMapDialog(map) -> Promise<void>` (shows without choosing; first line `if ($('#view-maps').classList.contains('hidden')) await goStep('maps');`); state `MP.sec`, `MP.secTouched`, `MP.setOpen`; attributes `data-mmap`, `data-mvtile`, `data-mcreate`, `data-mset-env`, `data-mfold`, `data-edbr`.
- Added by this part (not in the skeleton): `variantOrder(v) -> (a, b) => number` (the one comparator of `bestScenario` and the panel rows); `mapSec(list) -> 'official' | 'battles' | 'others'` (the kind that holds a map); attribute `data-mfix="search | fit"` (the two empty-state buttons); id `#mapValue` (the step value at <= 760 px, foundation 3.6); test helper `view_part(name) -> str` in `tests/test_places.py` (Tasks 11 and 12 use it); keys `library.imported` (added here in en/fr, Task 11 reuses it) and `editor.titleOf` ("Map editor: {map}" / "Éditeur de carte : {map}", one sentence for translators instead of two spans).

**Review Focus touched:** Task 7's `LaunchStep.test_launch_never_rewrites_mission_options` stays green: this task edits `renderLaunch()`'s map row only.

- [ ] **Step 1: Write the failing tests** in `tests/test_places.py`:

```python
def view_part(name):
    """The markup of #view-<name> (Task 7's inner)."""
    return inner(read("index.html"), f"view-{name}")


MAP_NEW = ("maps.officialHint maps.mineHint badge.beta maps.kindLabel maps.allTypes maps.none maps.noneFit maps.showAllTypes "
           "maps.clearSearch maps.chooseTile maps.create maps.createFrom maps.createPick maps.createHow maps.panelEmpty "
           "maps.variantTitle maps.viewOnly maps.units maps.unitsScenario maps.editsElsewhere maps.backTo maps.nothingToSave "
           "maps.savedIn variant.noChange mapset.sumEnemies library.imported editor.titleOf editor.doneHint editor.cancelHint "
           "editor.resetDone editor.newUnits editor.perClick editor.auto.titleMap editor.auto.titleSel editor.map3dNo").split()
MAP_CHANGED = ("maps.hint maps.battles maps.battlesHint maps.others maps.othersHint mapset.title mapset.hint mapset.pickFirst "
               "variant.modified variant.saveTitle editor.title editor.reset editor.waveEnd editor.myVehicles editor.noMine ai.hint").split()
MAP_VOUS = "editor.tplNoteSwap editor.auto.fireHint editor.auto.followHint editor.auto.following editor.auto.followed".split()


class MapStep(unittest.TestCase):
    def test_map_panel_lives_in_the_step(self):
        part = view_part("maps")
        for bit in ('id="mapValue"', 'id="mapSecs"', 'id="mapKinds"', 'id="mapKindHint"', 'class="mp-layout"', 'id="mapSide"',
                    'id="mapDlgName"', 'id="mapDlgBody"', 'data-go="prepare"', 'id="mapWhy"', 'id="mapNext"', 'data-go="launch"'):
            self.assertIn(bit, part)

    def test_no_map_dialog_left(self):
        html = read("index.html")
        for gone in ('id="dlgMap"', 'id="mapCount"', "modal-map"):
            self.assertNotIn(gone, html)
        self.assertNotIn(".modal-map", read("app.css"))
        for f in WEB.glob("*.js"):
            src = f.read_text(encoding="utf-8")
            self.assertNotIn("'#dlgMap'", src, f.name)  # a stale .open test would throw on null
            self.assertNotIn("'#mapCount'", src, f.name)

    def test_a_tile_chooses_and_the_editor_names_its_map(self):
        self.assertIn("chooseMap(b.dataset.mmap)", read("maps.js"))
        ed = read("index.html").split('id="dlgEditor"', 1)[1].split("</dialog>", 1)[0]
        self.assertIn('id="edMapName"', ed)
        done = re.search(r'<button[^>]*id="edDone"[^>]*>', ed)[0]
        self.assertIn('data-i18n="action.done"', done)
        self.assertIn('data-i18n-title="editor.doneHint"', done)
        self.assertIn('data-i18n-title="editor.cancelHint"', re.search(r'<button[^>]*id="edCancel"[^>]*>', ed)[0])

    def test_esc_in_an_editor_field_only_leaves_it(self):
        head = read("editor.js").split("$('#dlgEditor').addEventListener('keydown', ev => {", 1)[1][:220]
        self.assertIn("ev.preventDefault()", head)
        self.assertIn("ev.target.blur()", head)

    def test_map_step_keys(self):
        keys_ok(self, MAP_NEW + MAP_CHANGED + MAP_VOUS)
        for lang in LANGS:
            self.assertNotIn("{name}", words(lang)["mapset.title"], lang)  # the caller passes no name any more
        for k in MAP_VOUS:
            self.assertNotRegex(words("fr")[k].lower(), r"\b(tu|toi|ton|tes)\b", k)
        self.assertEqual(words("en")["editor.reset"], "Reset the map")
        self.assertEqual(words("fr")["maps.create"], "Créer ma carte")


BEST = r"""
const fs = require('fs'), vm = require('vm');
const c = JSON.parse(process.argv[2]);
globalThis.S = { ...c.S, byId: new Map(Object.entries(c.S.byId)) };
globalThis.store = { get: (k, d) => d, set() {} };
globalThis.t = k => k;
globalThis.$ = () => null;
globalThis.kindsFor = cat => [cat];  // app.js's fallback, called at run time by scenarioFits
vm.runInThisContext(fs.readFileSync(process.argv[1], 'utf8'));
console.log(JSON.stringify(vm.runInThisContext('bestScenario')(c.map)?.id ?? null));
"""


@unittest.skipUnless(shutil.which("node"), "needs node")
class BestVariant(unittest.TestCase):
    SCEN = [  # one map, four variants, shuffled
        {"id": "free_b", "map": "m", "kind": "ground", "free": True, "battle": {"layout": 1, "side": "b"}},
        {"id": "air_td", "map": "m", "kind": "air", "free": False},
        {"id": "gnd_td", "map": "m", "kind": "ground", "free": False},
        {"id": "free_a", "map": "m", "kind": "ground", "free": True, "battle": {"layout": 1, "side": "a"}},
    ]

    def best(self, kind, pick="", levels=("m",)):
        s = {"scenarios": self.SCEN, "status": {"levels": list(levels)}, "byId": {"v1": {"id": "v1", "c": kind}},
             "pick": {"vehicle": "v1", "scenario": pick, "variant": ""}}
        return json.loads(node(BEST, str(WEB / "maps.js"), json.dumps({"map": "m", "S": s})))

    def test_the_chosen_variant_wins(self):
        self.assertEqual(self.best("air", pick="free_b"), "free_b")

    def test_a_fitting_installed_variant_next(self):
        self.assertEqual(self.best("air"), "air_td")

    def test_test_drive_before_free(self):
        self.assertEqual(self.best("ground"), "gnd_td")

    def test_nothing_installed_gives_none(self):
        self.assertIsNone(self.best("ground", levels=("other",)))
```

- [ ] **Step 2: Run them and see them fail.** `python -m unittest tests.test_places.MapStep tests.test_places.BestVariant -v`. Expected: `MapStep` FAILs (`'id="mapValue"' not found`, `'id="dlgMap"' unexpectedly found`, `chooseMap(` missing, `KeyError: 'maps.officialHint'`), `BestVariant` ERRORs with `AssertionError` carrying node's `ReferenceError: bestScenario is not defined`.

- [ ] **Step 3: Markup of the step and the editor** (`web/index.html`, try-map-launch 6.1):
  - `#view-maps`: page head unchanged (keys `maps.title`, `maps.hint`); then `<p class="muted mp-value" id="mapValue"></p>`; `.mp-bar` = `<div class="seg" id="mapSecs"></div>`, `<div class="mp-kinds" id="mapKinds"></div>` (no longer a `.seg`), the search label with `#mapSearch` (kept), and `#mapCount` removed; `<p class="muted mp-kindhint" id="mapKindHint"></p>`; `<div class="mp-layout">` holding `#mapGrid` and `<aside class="mp-side" id="mapSide"><h3 id="mapDlgName"></h3><div id="mapDlgBody"></div></aside>` (both ids moved from `#dlgMap`); last child `<div class="dr-foot td-foot"><button class="btn btn-ghost" data-go="prepare"><span data-i18n="drive.back"></span></button><span class="muted td-why" id="mapWhy"></span><button class="btn btn-primary btn-lg" id="mapNext" data-go="launch"><span data-i18n="drive.next.launch"></span></button></div>`.
  - `#dlgMap` removed whole.
  - `#dlgEditor` head: the title span becomes `<span id="edMapName" data-i18n="editor.title"></span>`; `#edCancel` gets `data-i18n-title="editor.cancelHint"`; `#edDone` gets `data-i18n="action.done"` (was `editor.done`) and `data-i18n-title="editor.doneHint"`; `#edTools` gets `<span class="ed-label muted" data-i18n="editor.newUnits"></span>` before the first `data-edmode="add"` button and `<span class="muted" data-i18n="editor.perClick"></span>` after `#edAddN` inside `.ed-qty`; the Reset button keeps `data-i18n="editor.reset"` (its text changes). No id changes.

- [ ] **Step 4: The step in `web/maps.js`** (try-map-launch 2.2-2.8, 6.2):
  - `const MP = { kind: '', q: '', sec: 'official', secTouched: false, setOpen: false, thumbs: new Map(), observer: null };`
  - `variantOrder(v)`: fits `v` first (`scenarioFits`), then `!s.free` before free, then `battle.layout`, then `battle.side`; `renderMapDialog` sorts its rows with it (replaces the comparator at 365-366).
  - `bestScenario(map)`: `S.scenarios.find(s => s.id === S.pick.scenario && s.map === map)`, else the first of `S.scenarios.filter(s => s.map === map).sort(variantOrder(pickedVehicle()))` that is installed (`!levels.size || levels.has(s.map)`, `levels = new Set(S.status.levels || [])`, the test `renderMapDialog` uses today); `undefined` when none.
  - `chooseMap(map)`: `MP.map = map`; `const s = bestScenario(map)`; no `s`: `renderMapDialog()`; `s.id === S.pick.scenario`: `renderMapDialog()` only (a chosen saved map keeps its edits and settings); else `await setupForScenario(s.id)`. Under 1100 px (`matchMedia('(max-width: 1100px)').matches`) it scrolls `#mapSide` into view.
  - `mapSec(list)`: `'official'` when some scenario is not free, `'battles'` when all are free and some has `battle`, else `'others'` (today's three filters at 340-342, now one function).
  - `renderMaps()`: `#mapValue` copies `#stMap`'s HTML (the step bar's Map value); `#mapSecs` = four buttons `data-v="official|battles|others|mine"`, labels `maps.official`, `maps.battles` + `<span class="tagx">` holding `t('badge.beta')`, `maps.others` + the same badge, `nav.myMaps`, each with `<span class="tab-count">` of its tiles for the current fit and search, `.active` on `MP.sec`; `#mapKinds` = with a picked vehicle the switch `<label class="switch"><input type="checkbox" data-mkind="fit"><span class="sw"></span><span>maps.fit</span></label>` (checked when `MP.kind === 'fit'`), and when it is off or no vehicle the `<label>maps.kindLabel <select data-mkind>` (`''` = `maps.allTypes`, then `MAP_KINDS` with `kind.<k>`); `#mapKindHint` = `maps.officialHint | maps.battlesHint | maps.othersHint | maps.mineHint` (`mineHint` with `{ where: where('mymaps') }`); `#mapGrid` = only `MP.sec`'s tiles in one `.mp-grid` (tile markup as today plus `title="maps.chooseTile"`); in `mine`: one `data-mvtile="<sv.id>"` tile per saved map whose base scenario is shown or whose name matches the search (star, name, `variant.of`, `editor.changes`, `library.imported` chip when `sv.imported`), then the dashed `<button class="mp-tile create" data-mcreate>` (`maps.create` + sub `maps.createFrom {name}` / `maps.createPick` per 2.7). Empty states of 2.4: `maps.none` + `<button class="btn" data-mfix="search">maps.clearSearch</button>`; `maps.noneFit {vehicle}` + `data-mfix="fit"` `maps.showAllTypes`; `mine` empty: `mymaps.empty` next to the create tile. Foot: `#mapNext.disabled = !pickedScenario()`, `#mapWhy` = `maps.needMap` or empty. Last line: `renderMapDialog()`.
  - `openMapsView()`: keeps the fit auto-on line; `MP.map = pickedScenario()?.map || MP.map`; unless `MP.secTouched`, `MP.sec = S.pick.variant ? 'mine' : pickedScenario() ? mapSec(S.scenarios.filter(s => s.map === MP.map)) : 'official'`.
  - `openMapDialog(map)` (async): the skeleton's first line, then `MP.map = map; renderMapDialog(); $('#mapSide').scrollIntoView({ block: 'nearest' });` (no `showModal`).
  - `renderMapDialog()`: no `MP.map`: `#mapDlgName` empty, body `maps.panelEmpty`. Else body in this order: `.mv-thumb`; `maps.viewOnly` hint when no row of this map is chosen but `S.pick.scenario` is set; `maps.variantTitle` title and `.mv-list` with `role="radiogroup"`: every row is the choice itself (`data-mpick` / `data-mvar` on `.mv-row`, `role="radio"`, `aria-checked`, `.active` when chosen, `.disabled` + `aria-disabled` with `scenario.notInstalled` as today), the per-row Choose / Edit / Save / Rename / Delete buttons leave the rows; then (a variant of this map chosen) `mapSettingsHTML(chosen)`, else `mapset.pickFirst`; the Units and routes section: `maps.units` + summary (`editor.changes {n}` or `maps.unitsScenario`) + `<button class="btn btn-sm" data-medit="<sid>">` (or `data-mvedit="<svid>"` for a saved map) labelled `maps.edit`, and the 2.8 warn line `maps.editsElsewhere {name}` + `<button class="btn btn-sm" data-mpick="<A's sid>">maps.backTo {name}</button>` when `S.cfg.edits` holds changes for another scenario that no saved map holds (`sameEdits` against `S.variants`); the Save section: chip `maps.savedIn { name: t('nav.myMaps') }` (`.chip.ok`, saved map unchanged) or `variant.modified` (`.chip.warn`, changes not saved), then for a game variant `<button class="btn btn-sm" data-msave title="action.saveTo {name: nav.myMaps}">action.saveLibrary</button>` disabled with the line `maps.nothingToSave` when nothing changed, for a saved map `data-mvsave` (`variant.update`, disabled with `variant.noChange`), `data-mvren` (`action.rename`) and, unless `sv.imported`, `<button class="btn btn-sm btn-danger" data-mvdel>` (`action.delete`).
  - `mapSetSum()`: `[m.environment && t('env.' + m.environment), m.weather && t('weather.' + m.weather), m.enemies && t('mapset.sumEnemies', { v: t('mapset.enemies.' + m.enemies) })].filter(Boolean).join(' · ') || t('maps.unitsScenario')`, with `m = S.map`.
  - `mapSettingsHTML(s)`: `<details class="step" data-mfold="set"${MP.setOpen ? ' open' : ''}><summary class="step-head"><span class="step-title">mapset.title</span><span class="step-sum">mapSetSum()</span></summary><div class="step-body">` + `mapset.hint` + the enemies `.seg` (kept) + time as `<select data-mset-env>` (`cond.keep`, then `ENVS` with `env.<x>`) + weather select (kept) `</div></details>`.
  - `onVariantClick`: save toast `action.saved { name: t('nav.myMaps'), item: sv.name }` with `actions: [{ label: t('action.openTab', { name: t('nav.myMaps') }), run: () => showView('mymaps') }]` (Save and Update); Rename `promptText(t('action.rename'), sv.name, t('action.rename'))`; Delete toast `action.deleted { name }`, `ms: 10000`, action `action.undo` (same run as today).
  - `pickScenario`: line 98 goes (line 97's `renderMaps()` now draws the panel). `bindMaps`: the `#mapKinds` click listener becomes a `change` listener (`[data-mkind]`: checkbox gives `'fit'` or `''`, select its value; `MP.touched = true; renderMaps()`); `#mapSecs` click (`[data-v]` -> `MP.sec`, `MP.secTouched = true`, `renderMaps()`); `#mapGrid` click: `[data-mmap]` -> `chooseMap(b.dataset.mmap)`, `[data-mvtile]` -> `setupForScenario(sv.sid, sv.id)` then `MP.map` = its base map and `renderMapDialog()`, `[data-mcreate]` -> `createMyMap()`, `[data-mfix]` -> `search`: empty `#mapSearch` and `MP.q`, `fit`: `MP.kind = ''`, then `renderMaps()`; the `[data-mpick]` branch sets `MP.map` to that scenario's map before `setupForScenario`; the `#mapDlgBody` change listener handles `data-mset-env` like weather and loses the dead `msetHeading` / `msetBr` branches; one capture listener `$('#mapDlgBody').addEventListener('toggle', e => { if (e.target.dataset.mfold === 'set') MP.setOpen = e.target.open; }, true)`; `$('#view-maps').addEventListener('click', onPickbarClick)` (the foot's `data-go`); the editor `close` listener keeps only `if (!hidden) renderMaps()`; line 503 becomes `loadVariants().then(() => { renderPickbar(); if (!$('#view-maps').classList.contains('hidden')) renderMaps(); })`.
  - `createMyMap()` (2.7): a saved map chosen: `await setupForScenario(savedVariant().sid)` then `openEditor()`; a game variant chosen: `if (await setupForScenario(S.pick.scenario)) openEditor()`; nothing chosen: `MP.sec = 'official'; MP.secTouched = true; renderMaps(); toast({ title: t('maps.createHow') })`.
  - `renderLaunch()` map row sub: `[t('kind.' + s.kind), sv && t('variant.of', { name: scenarioName(s) }), mapSetSum(), n && t('editor.changes', { n })].filter(Boolean).join(' · ')` (`n` = edits of the picked pair).

- [ ] **Step 5: The editor's words and three behaviours** (`web/editor.js`, `web/map3d.js`, try-map-launch 3.3):
  - `openEditor()`: `$('#edMapName').textContent = t('editor.titleOf', { map: mapName(s?.map || ED.data.level, s ? [s] : []) })` with `s` its scenario.
  - `#edTools` `reset`: `const before = S.cfg.edits ? JSON.stringify(S.cfg.edits) : null;` before the wipe, then `toast({ title: t('editor.resetDone'), ms: 10000, actions: [{ label: t('action.undo'), run: () => { S.cfg.edits = before && JSON.parse(before); if ($('#dlgEditor').open) { edSelect([]); edRenderPanel(); edDraw(); } else renderMaps(); } }] })` (drawn inside the editor by Task 2's `toast()`).
  - `#dlgEditor` keydown, first line: `if (ev.target.closest('input, select, textarea')) { if (ev.key === 'Escape') { ev.preventDefault(); ev.target.blur(); } return; }`.
  - Menu item 1119 label `t('editor.configure')` alone; the "Back to stock" resets at 1112, 1150, 1407, 1428 read `action.reset`; the unit loadout's icon-only reset at 1570 becomes `<button class="btn btn-ghost btn-sm" data-edact="loadoutReset">action.reset</button>`; `edFilterHTML`'s clear button reads `action.clearFilters`.
  - `edAutoHTML(selection)`: summary `t(selection ? 'editor.auto.titleSel' : 'editor.auto.titleMap')`; its BR field label `BR (RB)`; the unit title chip at 1477 reads `${fmtBR(v.br[1])} (RB)` (both use `br[1]`, `edBR`).
  - `edFilterHTML(cats)`: before the BR title, `<div class="side-title" title="filters.gameModeHint">filters.gameMode</div><div class="seg">` with three `<button data-edbr="0|1|2">AB|RB|SB</button>`, `.active` on `S.f.brMode`; the inspector click delegation (the one that reads `data-edtab`): `if (b.dataset.edbr) { setFilter({ brMode: +b.dataset.edbr }); edRenderPanel(); return; }`.
  - Line 1683: `t('editor.noMine', { where: where('prepare') })`.
  - `m3Toggle()`: when `getContext('webgl2')` gives null, also `toast({ title: t('editor.map3dNo'), err: true })`; the `level-ground` and `m3LoadObjects` catches write `t('editor.map3dNo')` into `#m3Status` and show it (instead of hiding it).

- [ ] **Step 6: Style** (`web/app.css`, try-map-launch 6.3): add `.mp-layout { display: grid; grid-template-columns: minmax(0, 1fr) clamp(340px, 28vw, 440px); gap: 20px; align-items: start }`, `.mp-side { position: sticky; top: 0; max-height: calc(100vh - var(--top-h) - var(--foot-h) - 68px); overflow: auto }` with the surface card look, `.mp-tile.create` (dashed `--line-2`, centred), `.mv-row` selected = `--accent` border + ring (foundation 4.5 recipe), `.mp-value` hidden above 760 px; `@media (max-width: 1100px) { .mp-layout { grid-template-columns: minmax(0, 1fr) } .mp-side { order: -1; position: static; max-height: none } }`; `@media (max-width: 760px)` (2.9): `.mp-value` shown, `#mapSecs` on its own row scrolling sideways, `.mp-grid { grid-template-columns: repeat(auto-fill, minmax(160px, 1fr)) }`, `#mapWhy` above the two foot buttons. Remove `.modal-map`, `.mp-section` rules, the two `.mp-grid` 90 px paddings, `.mv-acts`.

- [ ] **Step 7: Words and the in-game checks.** `web/locales/en.json` and `fr.json`: every key of `MAP_NEW` and `MAP_CHANGED` with the EN and FR texts of try-map-launch 6.5 (`library.imported` "Imported" / "Importée" from library 9.1; `editor.titleOf` "Map editor: {map}" / "Éditeur de carte : {map}"); the five `MAP_VOUS` FR values rewritten with "vous"; `mapset.title` without `{name}` in all 11 files ("Map settings", "Réglages de la carte", and each language's words for it). `docs/ingame-checklist.md`: new `## 2ao. Map step (UI redesign D, new)` with the three unchecked items of try-map-launch 8.1, worded as there: a variant marked "Map not installed" played (download, refusal or back to the menu?); a mission created while War Thunder is running (does the user missions list show it without a restart?); the map editor's 3D view (does a right drag also open the right-click menu?). Task 18's `Coverage` test looks for "Map not installed", "without a restart" and "right drag".

- [ ] **Step 8: Run and see them pass.** `python -m unittest tests.test_places -v` then `python -m unittest discover -s tests -t .`: all green (`tests/test_models.py` and `tests/test_experimental.py` unchanged and green).

- [ ] **Step 9: Manual check M10 (Map)** in the scratchpad copy of the app (never this checkout's `user/`): a tile click changes the step bar's Map value and shows the panel; Reset the map in the editor, then Undo on its toast with the editor still open: the edits come back; with an AI unit's loadout open, a toast's "Open {name}" and Ctrl K cancel it and the editor comes back over Map; Create my map with a game variant, a saved map and nothing chosen; the unsaved-elsewhere line and its Back to; Esc in an editor field only leaves the field, Esc again closes the editor keeping the edits; 3D with WebGL2 off says why; My battles' map link shows the map in the panel without choosing it; at 1000 px the panel sits above the grid, at 700 px the step value line shows. Then stop for the owner's first look (Test drive done).

- [ ] **Step 10: Commit.** `git add web/index.html web/maps.js web/editor.js web/map3d.js web/app.css web/locales docs/ingame-checklist.md tests/test_places.py` then `git commit -m "UI D: Map step and map editor"`.

---

### Task 11: My library

**Goal:** My setups, My maps, My missions, My weapons and Challenges on one page template and one row anatomy (worded Choose, Create mission, Rename, Share, Delete), each Choose landing on its Test drive step through `goStep`, empty states with their fixing button, the no-game note on My missions, the custom-vehicles note on My weapons, the Challenges vehicle slot with Change and Prepare.

**Design:** library 1-7, 8.1-8.6 (not `takeOut`/Undo, Task 16; not created-mission arming, Task 17; not the `edit`/`import` icons, Task 17), 8.7, 8.9 items 1, 3, 4, 9.1, 9.2, 10; foundation 3.4, 2.5 (Choose); decisions ML Q1-Q9.

**Inventory:** I003, I007, I012, I014-I016, I154, I163, I200, I206, I267-I272, I282, I309-I351, I359.

**Files:**
- Modify: `web/index.html` (`#view-myweapons` 236-239, `#view-mymaps` 513-517, `#view-setups` 519-523, `#view-missions` 525-535, `#view-challenges` 537-544; `#weSave` at 778 loses its `data-i18n`)
- Modify: `web/library.js` (`renderSetups` 39-59, `chooseVehicleSetup` 62-76, `onSetupListClick` 78-87, `renderMyMaps` 90-108, `onMyMapsClick` 110-131, `saveCombo` toast 159, `refreshMissions` 184-201, `renderGameMissions` 204-223, `onMissionListClick` 238-269, `bindLibrary` 386-392)
- Modify: `web/myweapons.js` (`renderMyWeapons` 48-62, `packageWeaponsHTML` 64-76, `openWeaponEditor` 80-99, `renderWeaponEditor` 101-111, `simpleEditorHTML` 113-133, `advBlock` 140-144, `advListHTML` 166, `advRowHTML` 184, `advInput` 210, `saveWeaponEditor` 264-265, `bindMyWeapons` 269+)
- Modify: `web/challenges.js` (`cgRow` 30-40, `cgResults` 42-53, `cgRender` 55-65, `bindChallenges` 104-106)
- Modify: `web/app.css` (`.list-actions`, `.we-tabs`/`.we-tab` at 1286-1289 removed, `#cgVehicle`)
- Modify: `web/locales/en.json`, `web/locales/fr.json`; `cg.hint`, `cg.level`, `cg.again`, `cg.diffLabel`, `cg.needVehicle` in all 11
- Test: `tests/test_places.py` (class `Library`)

**Interfaces:**
- Consumes: `goStep` (Task 7); `prepSummaries` (Task 8); `renderFilterChips` (Task 9, already wired to `#setupChips`); `noGameHTML('missions.needGame')`, `data-open-settings="cdk"`, `where('settings:cdk')` (Task 4); `where(page)` (Task 3); `openImport`, `openShareObj` (Task 6); `promptText(title, value, t('action.rename'))` (Task 2); `openMapDialog` (Task 10).
- Produces: `chooseVehicleSetup(st) -> Promise<void>` (the `open` parameter goes; ends with `await goStep('prepare', { vehicle: v.id })`); `data-mchoose` = `await setupForScenario(sv.sid, sv.id); await goStep('maps'); openMapDialog(...)`; `data-cchoose` = `if (await applyCombo(cb)) await goStep('launch');`; created mission Choose = `missionSetup` + `openVehicle(vid, cfg, { select: true })` + `goStep('launch')`; attributes `data-vchoose data-vshare data-vdel data-mren data-libgo data-cg-change data-cg-prep` (`data-vopen`, `data-mopen` removed); ids `#missionNote #mwNote #btnMwLoadout #btnImportChallenges`.
- Added by this part: `data-libgo` values `vehicles | maps | weapons | clear` (`clear` = `clearFilters()`, the "filters hide everything" empty state); attribute `data-weadvsee` (the weapon editor's See them); test helper `code(name) -> str` (a `web/` file without its comments; Task 12 uses it); `share.dropHint` and `library.imported` are consumed (Tasks 6 and 10), not added here.

**Review Focus touched:** none assigned; `chooseVehicleSetup` now changes the page, so the handlers await their load (`applyCombo`, `openVehicle(..., { select: true })`, `setupForScenario`) before `goStep` (library 12.2).

- [ ] **Step 1: Write the failing tests** in `tests/test_places.py`:

```python
LIB_NEW = ("library.deletePicked library.pickAll library.imported library.unknown library.vehicleChosen library.chosenChip "
           "library.showing library.sameFilters library.toPrepare library.toMap library.toDrive library.toCatalogue "
           "library.savedNone setups.help mymaps.help missions.help missions.needGame myw.help myw.toLoadout myw.cdkOff "
           "myw.newTitle myw.advWins myw.advSee myw.advNone").split()
LIB_CHANGED = ("nav.myVehicles nav.myWeapons share.setupsHint setups.empty setups.noMatch mymaps.hint mymaps.empty "
               "missions.hint missions.created missions.empty combo.empty myw.hint myw.empty myw.modify myw.editTitle "
               "myw.editHint myw.fromPackages myw.fromPackagesHint myw.original myw.noBase").split()
CG_WORDS = "cg.hint cg.level cg.again cg.diffLabel cg.needVehicle".split()


def code(name):
    """A web/ file without its comments: what the user can see is in what is left."""
    src = re.sub(r"/\*.*?\*/", "", read(name), flags=re.S)
    return re.sub(r"^\s*//.*$", "", src, flags=re.M)


class Library(unittest.TestCase):
    def test_choose_goes_through_go_step(self):
        lib = read("library.js")
        for bit in ("await goStep('prepare', { vehicle: v.id })", "await goStep('maps')", "await goStep('launch')"):
            self.assertIn(bit, lib)
        for gone in ("data-vopen", "data-mopen", "t('library.open')", "t('action.load')", "'library.chosen'"):
            self.assertNotIn(gone, lib)
        self.assertIn("goStep('prepare', { section: 'loadout' })", read("myweapons.js"))
        self.assertIn("goStep('prepare')", read("challenges.js"))

    def test_library_strings_have_no_long_dash(self):
        for name in ("library.js", "myweapons.js"):
            self.assertNotIn("\u2014", code(name), name)
        cg = code("challenges.js")
        results = re.search(r"\nfunction cgResults\(\) \{.*?\n\}\n", cg, re.S)[0]
        self.assertEqual(cg.count("\u2014"), results.count("\u2014"))  # only the table's "no value" cell

    def test_heads_notes_and_the_slot(self):
        for page, bits in {"setups": ('data-i18n="nav.myVehicles"', 'class="help"', 'data-i18n-title="share.dropHint"'),
                           "mymaps": ('data-i18n="nav.myMaps"', 'class="help"'),
                           "missions": ('data-i18n="nav.missions"', 'class="help"', 'id="missionNote"'),
                           "myweapons": ('data-i18n="nav.myWeapons"', 'class="help"', 'id="btnMwLoadout"', 'id="mwNote"'),
                           "challenges": ('id="btnImportChallenges"', 'data-i18n="cg.diffLabel"')}.items():
            for bit in bits:
                self.assertIn(bit, view_part(page), page)
        slot = re.search(r'<div[^>]*id="cgVehicle"[^>]*>', read("index.html"))[0]
        self.assertNotIn('role="button"', slot)
        self.assertNotIn("tabindex", slot)
        cg = read("challenges.js")
        for bit in ("data-cg-change", "data-cg-prep", "prepSummaries("):
            self.assertIn(bit, cg)
        self.assertNotIn("'keydown'", cg)  # real buttons answer Enter
        self.assertIn("noGameHTML('missions.needGame')", read("library.js"))
        self.assertIn('data-open-settings="cdk"', read("myweapons.js"))

    def test_library_keys(self):
        keys_ok(self, LIB_NEW + LIB_CHANGED)
        keys_ok(self, CG_WORDS, LANGS)  # tests/test_challenges.py reads cg.* in all 11
        self.assertEqual(words("en")["nav.myVehicles"], "My setups")
        self.assertEqual(words("fr")["library.vehicleChosen"], "Véhicule choisi")
```

- [ ] **Step 2: Run them and see them fail.** `python -m unittest tests.test_places.Library -v`. Expected FAILs: `"await goStep('prepare', { vehicle: v.id })" not found`, a U+2014 found in `myweapons.js` (the Advanced root block), `'data-i18n="nav.myVehicles"' not found`, `KeyError: 'library.deletePicked'`.

- [ ] **Step 3: Page heads** (`web/index.html`, library 1.2 and 8.1): each head's `h2` uses its tab key (`nav.myVehicles`, `nav.myMaps`, `nav.missions`, `nav.myWeapons`; Challenges keeps `nav.challenges`); purpose lines keep their keys (`share.setupsHint`, `mymaps.hint`, `missions.hint`, `myw.hint`, `cg.hint`); under the four first heads `<details class="help"><summary><span data-i18n="settings.howto"></span></summary><p class="muted"></p></details>` (the paragraph is filled by the page's render function: its text has placeholders); `#btnImport`, `#btnImportMaps`, `#btnImportMissions` get `data-i18n-title="share.dropHint"`; My missions: `<div id="missionNote"></div>` under the head; My weapons: head `<div class="row gap"><button class="btn btn-ghost" id="btnMwLoadout"><span data-i18n="myw.toLoadout"></span></button></div>` and `<div id="mwNote"></div>`; Challenges: head `<button class="btn" id="btnImportChallenges" data-i18n-title="share.dropHint">` (share icon + `<span data-i18n="share.import">`), `#cgVehicle` as `<div class="pk-slot" id="cgVehicle"></div>`, and `<span class="muted" data-i18n="cg.diffLabel"></span>` just before `#cgDiff` (a `<label>` would pass its clicks to the first seg button); `#weSave` loses `data-i18n` (its label is set on open). The share icon stays on the Import buttons until Task 17 adds `#i-import`.

- [ ] **Step 4: Rows and Choose in `web/library.js`** (library 1.3-1.5, 2-4, 8.3 without takeOut and arming):
  - One row anatomy: actions `.btn.btn-sm`, in the order Choose (no icon, never primary), Create mission (`file` icon), Rename (word only until Task 17's `edit` icon), Share (`share` icon + `share.button`), Delete (`.btn.btn-sm.btn-danger`, `trash` icon + `action.delete`); title chips `library.vehicleChosen` (`.chip.ok` + `check`, when `S.pick.vehicle === s.vehicle`), `library.chosenChip` (`.chip.ok` + `check`, when `S.pick.variant === sv.id`), `library.imported` (`.chip.info`, when `x.imported`), `library.unknown` (`.chip.warn`, when the vehicle or map is unknown; Choose disabled).
  - `renderSetups()`: help `t('setups.help', { prepare: where('prepare') })`; empty `setups.empty` + `<button class="btn" data-libgo="vehicles">library.toPrepare</button>`; filtered out `setups.noMatch {n}` + `data-libgo="clear"` (`action.clearFilters`); rows `data-vchoose`, `data-vshare`, `data-vdel`; the `setups.hidden` footnote goes; the `renderFilterChips($('#setupChips'))` call and `setupsShown()` of Task 9 stay (one call); right after that call, when `shown.length < S.setups.length`, `library.showing { shown, n }` is inserted first in `#setupChips` and `library.sameFilters { where: where('vehicles') }` last.
  - `chooseVehicleSetup(st)`: lines 72-75 become `await goStep('prepare', { vehicle: v.id });`; `onSetupListClick` loses the `vopen` branch.
  - `renderMyMaps()`: help `t('mymaps.help', { map: where('maps') })`; empty `mymaps.empty` + `data-libgo="maps"` (`library.toMap`); rows `data-mchoose`, `data-mren`, `data-mshare` (enabled on imported entries), `data-mdel`; `onMyMapsClick`: `mchoose` as the skeleton's Produces with `S.scenarios.find(x => x.id === sv.sid)?.map`; `mren`: `const name = await promptText(t('action.rename'), sv.name, t('action.rename')); if (name) { sv.name = name.slice(0, 80); await persistVariants(); renderPickbar(); }`; `mshare` on `sv.imported`: `toast({ title: t('share.importedNoShare') })` instead of the dialog; `mdel` unchanged.
  - `saveCombo()` toast: `action.saved { name: t('nav.missions'), item: name }` with `action.openTab { name: t('nav.missions') }` -> `showView('missions')` when `#view-missions` is hidden.
  - `refreshMissions()`: help `t('missions.help', { launch: where('launch') })`; `$('#missionNote').innerHTML = S.status.gameDir ? '' : noGameHTML('missions.needGame')`; `#btnOpenFolder.disabled = !S.status.gameDir`; saved rows: Choose `data-cchoose`, Create mission `data-ccreate` (secondary, `file` icon, also disabled without a game folder), Share `data-cshare` (imported: the info toast), Delete `data-cdel`; empty states of library 4.3: both empty = one `.empty` `combo.empty` + `data-libgo="vehicles"` (`library.toDrive`); saved empty only = muted `library.savedNone { where: where('launch') }`; created empty only = muted `missions.empty`; no game folder: the created list shows nothing.
  - `renderGameMissions()`: the `data-open` button reads `maps.choose`; `cat.all` -> `library.pickAll`; the bulk label `library.deletePicked { n }` (the armed label stays on `S.missionArm` until Task 17); Share and Delete worded.
  - `onMissionListClick`: `cchoose` as the skeleton's Produces (the "chosen" toast goes); `cshare` on `cb.imported`: the info toast; `data-open`: `const cfg = await missionSetup(b.dataset.file); await openVehicle(b.dataset.open, cfg?.vehicle === b.dataset.open ? cfg : null, { select: true }); await goStep('launch');`.
  - `bindLibrary()`: `document.addEventListener('click', e => { const b = e.target.closest('[data-libgo]'); if (!b) return; const n = b.dataset.libgo; n === 'clear' ? clearFilters() : n === 'maps' ? goStep('maps') : showView(n); });`.

- [ ] **Step 5: My weapons** (`web/myweapons.js`, library 5, 8.4 without the discard Undo):
  - `renderMyWeapons()`: help `t('myw.help', { catalogue: where('weapons'), loadout: `${where('prepare')} > ${t('step.loadout')} > ${t('loadout.custom')}` })`; `#mwNote` = `cdkOn() ? '' :` a warn note `myw.cdkOff { where: where('settings:cdk') }` + `<button class="btn btn-sm" data-open-settings="cdk"><span>action.openSettings</span></button>`; Edit keeps `data-mwedit` with its word; Delete worded (one click until Task 16); empty `myw.empty` + `data-libgo="weapons"` (`library.toCatalogue`); packages hint `myw.fromPackagesHint { where: `${t('place.mods')} > ${t('mo.vehicles')}` }`.
  - `bindMyWeapons()`: `#btnMwLoadout` click = `S.pick.vehicle ? goStep('prepare', { section: 'loadout' }) : showView('vehicles')`.
  - `openWeaponEditor()`: title `t(cw ? 'myw.editTitle' : 'myw.newTitle', { name: wname })`; `#weSave` text `t(cw ? 'action.saveChanges' : 'action.saveLibrary')`, title `cw ? '' : t('action.saveTo', { name: t('nav.myWeapons') })`; the weapon-base error toast `myw.noBase { where: where('settings:source') }` with `actions: [{ label: t('action.openSettings'), run: () => openSettings('source') }]`.
  - `renderWeaponEditor()`: `.we-tabs` becomes `<div class="seg we-view">` with the same `data-wetab` buttons and `#weAdvCount`; Simple, after Quick settings, when `n = Object.keys(ed.adv).length` > 0: `myw.advWins { n }` + `<button type="button" class="btn btn-ghost btn-sm" data-weadvsee>myw.advSee</button>`, whose click sets `ed.tab = 'adv'; ed.changedOnly = true; renderWeaponEditor();`; the Quick settings and the x2 x5 x10 buttons become `btn btn-ghost btn-sm` (actions are never choice chips, foundation 4.6), same `data-wepreset` / `data-wemul` / `data-weset`; the `data-wereset` and `data-weadvreset` icons become `<button type="button" class="btn btn-ghost btn-sm" ...>action.reset</button>` rendered `hidden` when the value is the game's (`advInput` at 210 toggles `hidden` instead of `disabled`).
  - `advListHTML()`: `results.empty` -> `myw.advNone`; `advBlock` root returns `'-'`.
  - `saveWeaponEditor()` toast: `action.saved { name: t('nav.myWeapons'), item: name }`, action `action.openTab { name: t('nav.myWeapons') }` when the page is hidden.

- [ ] **Step 6: Challenges** (`web/challenges.js`, library 6, 8.5):
  - `cgRender()`: `#cgVehicle` = picture, `pick.vehicle` label, name, class, `<button class="btn btn-ghost btn-sm" data-cg-change>action.change</button>`, and under the name the step 2 value `prepSummaries(v, d, c).step` (the same `d` and `c` `renderPickbar()` uses for `#stPrepare`) + `<button class="btn btn-ghost btn-sm" data-cg-prep>drive.prepare</button>`; no vehicle: one `data-cg-change` button labelled `pick.chooseVehicle`; then `cg.needVehicle` as a muted line when no vehicle is picked.
  - `cgRow()`: a vehicle that doesn't fit shows `cg.needs { kinds }` as `.chip.warn` in the title (else today's result chip); the map select inside `<label class="cg-map-l"><span>mb.map</span><select ...></label>`; Create mission `btn btn-sm` (not primary) with `file` icon; Share `btn btn-sm` with icon + `share.button`.
  - `cgResults()`: Create again keeps `cg.again` with the `file` icon; the empty Best time cell keeps its table glyph.
  - `bindChallenges()`: `#btnImportChallenges` -> `openImport`; `#cgVehicle` click delegated: `[data-cg-change]` runs today's body (`showView('vehicles'); if (S.pick.vehicle) openVehicle(S.pick.vehicle); else $('#search').focus();`), `[data-cg-prep]` -> `goStep('prepare')`; the `keydown` listener goes.

- [ ] **Step 7: Style and words.** `web/app.css`: `.list-actions { flex-wrap: wrap }` and under the text at <= 760 px; `.we-tabs`/`.we-tab` rules removed; `#cgVehicle` loses hover and `cursor: pointer`; `body.pick-on` library paddings are already gone (Task 7). `web/locales/en.json` and `fr.json`: `LIB_NEW` and `LIB_CHANGED` with library 9.1 and 9.2's EN and FR (`library.imported` already added by Task 10); `CG_WORDS` in all 11 files with the same placeholders as en (none added).

- [ ] **Step 8: Run and see them pass.** `python -m unittest tests.test_places -v` then `python -m unittest discover -s tests -t .` (`tests/test_challenges.py` Texts green).

- [ ] **Step 9: Manual check M11 (Library)** in the scratchpad copy: Choose on a setup, a saved map, a saved mission and a created mission lands on Prepare, Map (map shown in the panel), Launch with the item chosen and no flash of the previous vehicle; each empty state's button; My setups' chips row with a filter set; My maps Rename; Share on an imported map shows the info toast; My missions with no game folder (block, disabled Create and folder button, saved list usable); My weapons with custom vehicles off (note, Open Settings lands on Custom vehicles) and Open the loadout with and without a picked vehicle; the weapon editor's See them; Challenges slot Change and Prepare, a non-fitting row's chip, Create again keeps its label.

- [ ] **Step 10: Commit.** `git add web/index.html web/library.js web/myweapons.js web/challenges.js web/app.css web/locales tests/test_places.py` then `git commit -m "UI D: My library"`.

---

### Task 12: In battle

**Goal:** My overlay in five sections (Display and keys default, old stored tabs mapped) with its "What shows in game" card, Flight data, Chat and log and Test bench on the page template, the Test bench's "Prepare this aircraft" through `goStep`, the cockpit window's title, one door and its two-button switch.

**Design:** in-battle 1-10, 11.2-11.6 (not 2.9 Undo and `ov.resetDone`, Task 16; not the arming of flight logs and bench runs, Task 17), 11.8; foundation 1.5, 2.6 (key capture step); decisions IB Q1-Q12.

**Inventory:** I109, I403-I494, I591 (the damaged bench file toast keeps working), I596.

**Files:**
- Modify: `web/index.html` (`#view-overlay` 241-428, `#view-flight` 430-456, `#view-battle` 458-472, `#view-bench` 474-497)
- Modify: `web/overlay.js` (`ovRender` 429-436, `ovTab` 527-531, profile add 609-615, `ovTab(store.get(...))` 634, the `#view-overlay` click delegation 743, `#ovEnabled` change 818, key capture 826-836, `ovRenderLines` move buttons 386, `ovRuleHTML`, `ovRenderBlocks` 336-345, `ovMoreHTML`, `ovShowClears` 425)
- Modify: `web/flight.js` (`flSheet` 36, `flState` 144-149, `flRenderViews` 231-235, `flRenderValues` 251-253, `bindFlight` 255-320)
- Modify: `web/battle.js` (`btPoll` state line 36, `bindBattle` 54-66)
- Modify: `web/bench.js` (long dashes 59, 62, 70, 117; `bnRenderForm` 130-148; `bnRenderResults` 362-380; `bnFrom` 398-402; `bindBench` 404-450)
- Modify: `web/cockpit.html` (title at 6, header at 39, its `<style>`), `web/cockpit.js` (9, 27, 54, `setHud` 63-70, after `I18N.apply()` 108)
- Modify: `web/app.css` (`.ov-tabs` 1315-1316, `.ov-top` 1334, `.bt-grid` 1464-1475, `.bn-grid` 1654-1655, new `.rec-dot`, `.ov-shows`)
- Modify: `docs/ingame-checklist.md` (new section after Task 10's)
- Modify: `web/locales/en.json`, `web/locales/fr.json`; the changed keys test_alarms lists in all 11
- Test: `tests/test_places.py` (class `InBattle`)

**Interfaces:**
- Consumes: `goStep` (Task 7); `prepSummaries` (Task 8, `.step` for `bn.setup`); `disarm` (Task 4); `noGameHTML` and the `game.notFound` + `action.setGameDir` reason line words (Task 4); `toast`; `data-hud` and the `.subtab[data-view="X"]` gates (Task 3); `action.openInDrive`, `action.reset`, `action.delete`, `action.change`, `action.saveChanges`, `action.generate` (Task 3).
- Produces: `ovTab(tab) -> void` (`tab = { look: 'blocks', alarms: 'lines', behaviour: 'display' }[tab] || tab`, fallback `'display'`, default `store.get('overlayTab', 'display')`, calls `disarm()`); `ovRenderShows() -> void`; `openCockpit() -> void` (the existing `window.open('cockpit.html', 'wtftd-cockpit', 'popup,width=960,height=560')`); `flViewLabel() -> void`; attributes `data-ovgo` (`enable | hudKey | cockpit | <section>`), `data-bnprep`, `data-hud` (Task 3); ids `#ovAudio #ovGameState #ovShows #ovEnabledHint #flCockpit #bnCreateWhy #bnNoChart`.
- Added by this part: ids `#ovTiming` (the Reading the game fold), `#ovHudKeyNow` (HUD > Where's key line), `#ovNewErr` (the create field's error line), `#modeInst` / `#modeHud` (cockpit.html, named by in-battle 6); `OV.enabled` (kept from `st.enabled`). Keys `ov.lineN`, `ov.blockMoved` and `ov.resetDone` are left to Task 16 (only its Undo toasts read them); `bn.measureIt` is Task 8's.

**Review Focus touched:** none assigned; `ovTab` calls `disarm()` (Task 4's `ArmedHelper` tests cover the helper).

- [ ] **Step 1: Write the failing tests** in `tests/test_places.py`:

```python
IB_NEW = ("ov.global ov.enabledOn ov.enabledOff ov.how ov.onScreenHint ov.tab.display ov.profileNewLabel ov.showCard "
          "ov.thisOverlay ov.showHint ov.offWarn ov.turnOn ov.row.text ov.sum.text ov.notDrawn ov.airOnly ov.keysHint "
          "ov.sum.timing ov.pollHint ov.logHint ov.sum.focus ov.sum.engine ov.linesIntro ov.linesHelp ov.addAlarmPick "
          "ov.sum.none ov.sum.hideNA ov.sum.colours ov.sum.right ov.sum.if ov.opacityHint ov.blockMain ov.addLineHere "
          "ov.noLines ov.hudEditing ov.hudKeyNow ov.hudKeyNone ov.hudKeySet ov.cockpitHint fl.how fl.source fl.minutes "
          "fl.values fl.viewNone fl.viewsHint bt.saveHint bt.clearHint bn.how bn.setup bn.prepare bn.pylonsHint "
          "bn.needAircraft bn.resultsOf bn.noChart bn.openLog ck.instruments ck.hud").split()
IB_CHANGED = ("bt.title ov.hint ov.enable ov.onScreen ov.reset ov.profileNew ov.profileAdd ov.profileHint ov.lines ov.blocks "
              "ov.sounds ov.show ov.keys ov.hotkey ov.holdKey ov.hudKey ov.muteKey ov.logKey ov.hotkeyPh ov.hotkeyHint "
              "ov.timing ov.pctAlways ov.when ov.lineSize ov.payload ov.test ov.pitch ov.length ov.repeat ov.flashMs ov.more "
              "ov.textCard ov.textSize ov.opacity ov.blocksHint ov.hudKeyHint ov.hudX ov.hudY fl.hint fl.empty fl.cockpit "
              "fl.viewNew bt.filter bt.save bt.clear bn.hint bn.step.test bn.idle bn.waiting ck.mode").split()
IB_ALARMS = ("ov.redFrom ov.beepFrom ov.after ov.gap ov.fullAtPct ov.barStep ov.pickValue ov.showAs ov.sheetKey "
             "ov.profileKey ov.try ov.glowSize").split()  # listed by tests/test_alarms.py: changed in all 11 at once
IB_VOUS = "ov.hudHint ov.mapHint ov.mapTrail ov.mapUp.heading".split()


class InBattle(unittest.TestCase):
    def test_every_overlay_section_has_one_panel(self):
        part = view_part("overlay")
        tabs = re.findall(r'data-tab="(\w+)"', re.search(r'id="ovTabs".*?</div>', part, re.S)[0])
        panels = re.findall(r'class="ov-panel[^"]*" data-panel="(\w+)"', part)
        self.assertEqual(tabs, ["display", "lines", "blocks", "hud", "map"])
        self.assertEqual(sorted(panels), sorted(tabs))
        for bit in ('id="ovAudio"', 'id="ovGameState"', 'id="ovShows"', 'id="ovEnabledHint"', 'id="ovTiming"', 'id="ovHudKeyNow"'):
            self.assertIn(bit, part)
        self.assertNotIn('id="ovAlarms"', part)  # tests/test_alarms.py forbids it

    def test_old_overlay_tabs_still_open(self):
        ov = read("overlay.js")
        self.assertIn("{ look: 'blocks', alarms: 'lines', behaviour: 'display' }[tab] || tab", ov)
        self.assertIn("store.get('overlayTab', 'display')", ov)
        self.assertIn("disarm()", re.search(r"\nfunction ovTab\(tab\) \{.*?\n\}\n", ov, re.S)[0])

    def test_key_capture_esc_keeps_the_key(self):
        ov = read("overlay.js")
        self.assertIn("if (e.key === 'Escape') return field.blur();", ov)
        self.assertIn("none = e.key === 'Backspace' || e.key === 'Delete'", ov)

    def test_cockpit_window_title_does_not_match(self):
        title = re.search(r"<title>(.*?)</title>", read("cockpit.html"))[1]
        main = re.search(r'TITLE = "(.*?)"', (WEB.parent / "wtftd" / "tray.py").read_text(encoding="utf-8"))[1]
        self.assertEqual(title, "WTFTD - Cockpit")
        self.assertFalse(title.startswith(main))  # tray.py and xwindow.py look for the main window by this prefix

    def test_one_cockpit_door(self):
        opens = [f.name for f in WEB.glob("*.js") if "window.open('cockpit.html'" in f.read_text(encoding="utf-8")]
        self.assertEqual(opens, ["flight.js"])
        self.assertIn("function openCockpit()", read("flight.js"))
        self.assertIn("openCockpit()", read("overlay.js"))

    def test_bench_prepares_through_go_step(self):
        bench = read("bench.js")
        self.assertIn("goStep('prepare', { vehicle: BN.vehicle })", bench)
        self.assertNotIn("closeDrawer()", re.search(r"\nfunction bnFrom\(v\) \{.*?\n\}\n", bench, re.S)[0])
        for bit in ('id="bnCreateWhy"', 'id="bnNoChart"', 'data-i18n="action.generate"'):
            self.assertIn(bit, view_part("bench"))

    def test_no_long_dash_left(self):
        for name in ("flight.js", "bench.js", "cockpit.js"):
            self.assertFalse(set(LONG) & set(code(name)), name)

    def test_in_battle_keys(self):
        keys_ok(self, IB_NEW + IB_CHANGED + IB_VOUS)
        keys_ok(self, IB_ALARMS, LANGS)
        for k in IB_VOUS:
            self.assertNotRegex(words("fr")[k].lower(), r"\b(tu|toi|ton|tes)\b", k)
        for name in ("overlay.js", "flight.js", "battle.js", "bench.js"):
            self.assertNotIn("help.how", read(name), name)
```

- [ ] **Step 2: Run them and see them fail.** `python -m unittest tests.test_places.InBattle -v`. Expected FAILs: tabs `['lines', 'blocks', 'look', 'hud', 'map', 'alarms', 'behaviour']` != the five, the `ovTab` map missing, `"if (e.key === 'Escape') return field.blur();"` not found, `'WTFTD \u2014 Cockpit' != 'WTFTD - Cockpit'`, `openCockpit` missing, `goStep('prepare'` missing in bench.js, a U+2014 in flight.js, `KeyError: 'ov.global'`.

- [ ] **Step 3: My overlay markup** (`web/index.html`, in-battle 2.2-2.7, 11.2 items 1-2), moves inside `#view-overlay` only, every control id and `data-ov*` hook kept:
  - Head: `<details class="help"><summary><span data-i18n="settings.howto"></span></summary><p data-i18n="ov.how"></p></details>` under it; `#ovReset` leaves the head.
  - `.ov-bar`: the `#ovEnabled` switch (`ov.enable`) + `<span class="chip dim" data-i18n="ov.global"></span>` + `<p class="muted" id="ovEnabledHint"></p>`; `#ovOnScreen` moves under `.ov-shot` with `<small class="muted" data-i18n="ov.onScreenHint">`.
  - `.ov-profiles`: after `#ovProfile`, `<button class="btn btn-sm" id="ovReset" data-i18n-title="ov.reset">` (refresh icon + `<span data-i18n="action.reset">`) and `<button class="btn btn-sm btn-danger hidden" id="ovProfileDelete" data-i18n-title="ov.profileDelete">` (trash icon + `<span data-i18n="action.delete">`); `<label for="ovNewProfile" data-i18n="ov.profileNewLabel">` before `#ovNewProfile`; `<p class="field err" id="ovNewErr" hidden></p>` under the create row.
  - `#ovTabs` (`.seg`, inline): `display` (`ov.tab.display`), `lines`, `blocks`, `hud`, `map`.
  - New `<section class="ov-panel hidden" data-panel="display">` (class before `data-panel`, as the other panels, the test reads that order): card `ov.showCard` with `<div id="ovGameState"></div>`, the `data-ov="show"` switch + `<small class="muted" data-i18n="ov.showHint">`, `<div class="ov-shows" id="ovShows"></div>`, the `showWreck` and `hideUnknown` switches; card `ov.keys` with `<p class="muted" data-i18n="ov.keysHint">`, the seven fields in this order `#ovHotkey #ovHoldKey #ovSheetKey #ovProfileKey #ovHudKey #ovMuteKey #ovLogKey` (`#ovHudKey` moved from HUD), one `<small class="muted" data-i18n="ov.hotkeyHint">` under the card; `<details class="step" id="ovTiming"><summary class="step-head"><span class="step-title" data-i18n="ov.timing"></span><span class="step-sum"></span></summary><div class="step-body">` `#ovPollMs` + `ov.pollHint`, `#ovLogMs` + `ov.logHint` `</div></details>`.
  - `data-panel="lines"`: first `<details class="step" id="ovAudio">` (summary `ov.sounds` + `.step-sum`; body = the old alarms panel's card: `#ovDevice` + `ov.global` chip, volume, `soundFocus`, `soundEngine`, `#ovSoundFile`); then `<p class="muted" data-i18n="ov.linesIntro">`, `<details class="help"><summary><span data-i18n="ov.linesHelp"></span></summary><p data-i18n="ov.linesHint"></p></details>`, the lines (kept), `#ovAddLine`, then the `pctAlways` switch.
  - `data-panel="blocks"`: the Look panel's two cards merged as the first card (`ov.textCard`), `ov.opacityHint` under `#ovOpacity`, each colour `x` (`data-ovclear`) a ghost `btn-sm` `action.reset`; then the blocks (kept).
  - `data-panel="hud"`: Where card gets `<p class="muted" data-i18n="ov.hudKeyHint">`, `<span id="ovHudKeyNow"></span>`, `<button class="btn btn-sm btn-ghost" data-ovgo="hudKey"><span data-i18n="ov.hudKeySet"></span></button>`, `<span data-i18n="ov.hudEditing">` before `#ovHudPlace`; under the cards `<p class="muted"><span data-i18n="ov.cockpitHint"></span> <button class="btn btn-sm" data-ovgo="cockpit"><span data-i18n="fl.cockpit"></span></button></p>`.
  - Panels `look`, `alarms`, `behaviour` removed.

- [ ] **Step 4: My overlay code** (`web/overlay.js`, in-battle 11.2):
  - `ovTab(tab)`: first line the skeleton's map, then `if (!$(`#view-overlay .ov-panel[data-panel="${tab}"]`)) tab = 'display';`, the two toggles and `store.set` as today, `disarm()`; line 634 `ovTab(store.get('overlayTab', 'display'))`.
  - `ovRenderShows()`: `#ovEnabledHint` = `ov.enabledOn | ov.enabledOff` from `OV.enabled`; `#ovGameState` = empty, or when off a warn note `ov.offWarn` + `<button class="btn btn-sm" data-ovgo="enable">ov.turnOn</button>`; `#ovShows` = the line `ov.thisOverlay { name: ovProfileName(OV.profile) }` and four rows (label, value, `<button class="btn btn-sm btn-ghost" data-ovgo="...">action.change</button>`): Text `ov.row.text` / `ov.sum.text { lines: cfg.lines.length, blocks: 1 + cfg.blocks.length }` -> `lines`; Fighter HUD `ov.hudCard` / `ov.hudMode.<cfg.hudMode>` -> `hud`; Minimap `ov.mapCard` / `ov.mapMode.<cfg.mapMode>` -> `map`; Alarms `ov.lineAlarms` / count of `cfg.lines.flatMap(l => l.rules || [])` -> `lines`; rows get `.dim` and the value + " " + `ov.notDrawn` when `!cfg.show`; HUD and Minimap values read `ov.airOnly` when `OV.profile` is `type:tank` or `type:ship`; `#ovAudio .step-sum` = device label · `{volume} %` · `ov.sum.focus` (when `soundFocus`) · `ov.sum.engine` (when `soundEngine`); `#ovTiming .step-sum` = `ov.sum.timing { poll: cfg.pollMs, log: cfg.logMs }`; `#ovHudKeyNow` = `ov.hudKeyNow { key: cfg.hudKeyName }` or `ov.hudKeyNone`. Called at the end of `ovRender` and `ovShow`; `ovRender` sets `OV.enabled = st.enabled`, the `#ovEnabled` change handler sets it and calls `ovRenderShows()`.
  - The `#view-overlay` click delegation (743): `[data-ovgo]` branch: `enable` = check `#ovEnabled` and dispatch `change`; `hudKey` = `ovTab('display')` then focus `#ovHudKey`; `cockpit` = `openCockpit()`; else `ovTab(value)` and focus `#ovHudMode` (`hud`), `#ovMapMode` (`map`) or the first `.ov-tpl` (`lines`).
  - Profile create: `const key = OV.keys.get(field.value.trim()) ?? [...OV.keys].find(([n]) => norm(n) === norm(field.value))?.[1];`; no key: `#ovNewErr` shows `ov.noSuch` and `#ovNewProfile`'s field gets `.err` (cleared on its next `input`), no toast.
  - Key capture keydown (826-836): after the modifiers line, `if (e.key === 'Escape') return field.blur();` and `none = e.key === 'Backspace' || e.key === 'Delete'`.
  - Renderers: the move buttons hold `icon('chev', 'ic-sm')` (CSS turns them up and down) instead of the two triangle glyphs; the alarm delete tooltip `action.delete`; colour resets (`data-ovnocolor`, `data-orclear`, `data-olclear`, `data-ovclear`) as ghost `btn-sm` `action.reset` keeping their `title`; the block delete `<button class="btn btn-sm btn-danger" data-obdel>` (trash + `action.delete`); block 1 title `ov.blockMain`; block `X`/`Y` labels `ov.mapX`/`ov.mapY`; `data-obline` labelled `ov.addLineHere`; the `data-oradd` first option `ov.addAlarmPick`; the `.ov-more` summary: `ov.more` + the joined `ov.sum.hideNA`, `ov.sum.colours`, `ov.sum.right`, `ov.sum.if { cond }` or `ov.sum.none`; `#ovLines` empty: `.empty` `ov.noLines` + a button that runs `#ovAddLine`'s handler. The Undo of these deletes and of Reset stays as today until Task 16.

- [ ] **Step 5: Flight data, Chat and log, Test bench, cockpit** (in-battle 3-6, 11.3-11.6):
  - `#view-flight` markup: help fold (`fl.how`); head buttons `#flCockpit` (moved from the toolbar, `<span data-i18n="fl.cockpit">`), `#flFolder`, `#flRecord` last with `<span class="rec-dot"></span>` before `#flRecordLabel`; `<label for="flSource" data-i18n="fl.source">` (the `aria-label` goes); `#flDelete` and `#flViewDelete` as `.btn.btn-sm.btn-danger` with trash + `<span data-i18n="action.delete">` (their `data-i18n-title` goes); `<h3 class="ov-h" data-i18n="fl.values">` before the views row; `<small class="muted" data-i18n="fl.viewsHint">` after it; `#flViewSave`'s span loses `data-i18n`.
  - `web/flight.js`: `flState()` adds `rec.classList.toggle('btn-primary', !FL.recording);`; `flSheet` button text `action.openInDrive`; `flRenderViews` empty option `fl.viewNone`, then `flViewLabel()`; `flViewLabel()`: name typed = `fl.viewSave` enabled, name empty and a view chosen = `action.saveChanges` enabled, both empty = disabled, called on `#flViewName` `input` and `#flView` `change`; `#flSpan` buttons with `data-s` 60/300/1800 get `t('fl.minutes', { n: s / 60 })` in `bindFlight`; `flRenderValues` buttons `class="chipbtn${on ? ' active' : ''}"` with `aria-pressed` (the `#flValues` click toggles `.active`); `function openCockpit() { window.open('cockpit.html', 'wtftd-cockpit', 'popup,width=960,height=560'); }` used by `#flCockpit`.
  - `#view-battle` markup and `web/battle.js`: `#btState` moves to the head as `<span class="pill" id="btState">` (btPoll writes `<span class="dot"></span>` + `bt.on`/`bt.off` and toggles `ok`); `#btClear` moves to the toolbar end without its trash icon, `data-i18n-title="bt.clearHint"`; `<output for="btSize"></output>` after `#btSize`, `bindBattle` writes `${size} px` into it on load and input; `<small class="muted" data-i18n="bt.saveHint">` under `#btSave`.
  - `#view-bench` markup: help fold (`bn.how`); `#bnCreate` = file icon + `<span data-i18n="action.generate">`; `<p class="muted" id="bnCreateWhy"></p>` beside it; `#bnView` becomes `<div class="ar-cats" id="bnView">` with `<span class="muted" data-i18n="bn.resultsOf">` before it; `<label for="bnOnly" data-i18n="mb.vehicle">` (the tooltip goes); `<p class="muted hidden" id="bnNoChart" data-i18n="bn.noChart"></p>` in `#bnChart`.
  - `web/bench.js`: `bnRenderForm()` adds the line `bn.setup { summary: prepSummaries(v, d, c).step }` + `<button class="btn btn-sm btn-ghost" data-bnprep>bn.prepare</button>`, `bn.pylonsHint` under the Loadout select when `c.pylons`; `#bnCreateWhy` = `S.status.gameFound ? (v ? '' : t('bn.needAircraft')) :` `game.notFound` + `<button class="btn btn-sm" data-open-settings="game">action.setGameDir</button>`; `$('#bnCreate').disabled = !v || !d || !S.status.gameFound`; `#bnSetup` click: `[data-bnprep]` -> `goStep('prepare', { vehicle: BN.vehicle })`; `#bnView` buttons `class="chipbtn"`, `bnRenderResults` toggles `.active` and `aria-pressed` and toggles `#bnNoChart` with `!BN_AXES[BN.view]`; table `data-bnlog` text `bn.openLog`, `data-bndel` a `.btn.btn-sm.btn-danger` word button (`action.delete`, one click until Task 17); `bnFrom` loses `closeDrawer()`; the U+2014 and U+2013 placeholders at 59, 62, 70, 117 become "-".
  - `web/cockpit.html`: `<title>WTFTD - Cockpit</title>`; the header button becomes `<span class="seg" data-i18n-title="ck.mode"><button id="modeInst" data-i18n="ck.instruments"></button><button id="modeHud" data-i18n="ck.hud"></button></span>` with its `.seg` rules in the page's own `<style>`. `web/cockpit.js`: `num()` and the strip use "-"; `setHud(on)` toggles `.on` on both buttons; `#modeInst` / `#modeHud` clicks call `setHud(false)` / `setHud(true)`; `setHud(hudOn)` runs again after `I18N.apply()`.

- [ ] **Step 6: Style, words and the in-game check.** `web/app.css`: `.ov-tabs` loses `grid-template-columns: repeat(7, ...)` and `width: 100%`; `#view-overlay [data-ovkey]:focus { border-color: var(--accent); background: var(--accent-soft) }`; `.ov-shows` rows (label, value, button) on the `--sp-*` scale, `.ov-shows .dim { opacity: .5 }`; `.rec-dot` shown only inside `#flRecord.btn-danger`, pulsing with `--danger`; the dead `.ov-panel #ovAlarms` selector goes; one `@media (max-width: 1100px) { .ov-top, .bt-grid, .bn-grid { grid-template-columns: minmax(0, 1fr) } .bt-log { height: 320px } }` replaces the 1000 px (1475) and 860 px (1655) rules. `web/locales/en.json` and `fr.json`: `IB_NEW`, `IB_CHANGED` and the FR-only `IB_VOUS` with in-battle 2-6 and 9's EN and FR; `IB_ALARMS` with the new texts in all 11 files. `docs/ingame-checklist.md`: `## 2ap. My overlay (UI redesign D, new)` with the unchecked item of in-battle Q5: with "Draw the overlay over the game" off, does the alarm glow still show in game?

- [ ] **Step 7: Run and see them pass.** `python -m unittest tests.test_places -v` then `python -m unittest discover -s tests -t .` (`tests/test_alarms.py`, `test_replays.py`, `test_hud.py`, `test_platform.py`, `test_safety.py` unchanged and green).

- [ ] **Step 8: Manual check M12 (In battle)** in the scratchpad copy, on Windows: a stored `wtftd.overlayTab` of `"look"` opens Text and blocks, `"behaviour"` Display and keys; the master switch off shows the warning and Turn it on works; each Change of What shows in game lands on its control; key capture: Esc keeps the key, Backspace and Delete remove it, the focused field shows it waits; a create name typed in lower case finds its type, an unknown one shows the line under the field; Record shows the pulsing dot and Stop recording; Save this view / Save changes / disabled; Cockpit opens once from Flight data and from HUD (a second click focuses it), its switch reads Instruments / HUD; Chat and log's Clear the page and its tooltip; Test bench's Prepare this aircraft lands on Prepare with that aircraft; Create mission's reason line without a game folder; This test has no chart on Acceleration; at 1000 px every two-column layout is one column.

- [ ] **Step 9: Commit.** `git add web/index.html web/overlay.js web/flight.js web/battle.js web/bench.js web/cockpit.html web/cockpit.js web/app.css web/locales docs/ingame-checklist.md tests/test_places.py` then `git commit -m "UI D: In battle"`.

---

### Task 13: My game

**Goal:** My hangar, My battles, Best vehicles, Weapon catalogue and What changed on one page template: page-own modes named apart from the global Game mode, choice chips, worded buttons, a one-click Create mission that stays on the page, a typed research plan goal, kept My battles filters, the comparison dialog's Game mode and pair line, the 3D viewer's Reset view and no-game block.

**Design:** my-game.md 1-11 and 12.1-12.3 (not the Undo items: Task 16; not `armed('ch:dev')` and the datamine copy's Delete label: Task 17; not the `edit` icon on Make my version and the research plan's chevron move buttons: Task 17); foundation 4.16, 2.5 (one-click); decisions MG Q1-Q10. Inventory I006, I008, I009, I013, I020, I245-I266, I283-I308, I352-I402.

**Files:** (line numbers at 896c77e, they move with Tasks 1-12)
- Modify `web/index.html`: `#view-hangar` (181-185), `#view-best` (175-179), `#view-changes` (195-209), `#view-weapons` (220-234), `#view-history` (499-511), `#changeCount` (where Task 3 put it; `#btnAccount` stays in the top bar), `#dlgModel` (745-753).
- Modify `web/hangar.js` (122-130 owned bar, 134 `hgRange`, 138-183 lineups, 186-196 `hgTestDrive`, 199-219 plan, 81-85 `hgAddGoal`, 245-301 handlers); `hgSet` (60-68) untouched (test_best_page reads it).
- Modify `web/history.js` (5 `MB`, 11-12 `mbVehicle`, 55-63 `mbTeamkills`, 81-100 `mbRender`, 125-140 `bindHistory`).
- Modify `web/best.js` (77-89 details, 91-97 name cell, 133-147 `bvBarHTML`, 149-155 `bvBody`, 201-230 `bvClick`).
- Modify `web/weapons.js` (108-128 `openWeaponsView` no-data state, 174-194 `renderWeapons`, 203-215 guide, 217-240 `renderWeaponTable`, 242-261 `weaponDetailHTML`, 282-310 `renderWeaponCompare`, 311-356 `bindWeapons`, 43-56 `renderBasePanel`).
- Modify `web/changes.js` (220-245 `chRender`, 271-276 `chUnseen`, 301-308 `chShowVehicle`, 331-352 `chDev`, 364-394 `bindChanges`).
- Modify `web/compare.js` (204-217 `renderCompareTable` head and top line, 219-227 `bindCompare`).
- Modify `web/model3d.js` (750-772 `mdCovBar`, 794-810 `mdControls`, 812-835 `openModel`; new `mdResetView`).
- Modify `web/app.css` (1511 `.hg-tabs`; copy of 1703-1705 for `.ar-table`; chevron turn; `.cmp-top`).
- Modify `web/locales/en.json`, `fr.json` (my-game 9.1, 9.2, 9.3); `de ru pl es pt it cs zh ja` only for the new `bv.*` and `compare.*` keys.
- Test: `tests/test_hangar.py` (new class `GoalFind`), `tests/test_best_duel.py` (APP script and two tests), `tests/test_places.py` (constants `TU`, `TU_IMP`, class `MyGame`).

**Interfaces:**
- Consumes: `goStep`, `generate`, `createFromPick` (Task 7); `noGameHTML`, `data-open-settings` (Task 4); `where(page)` (Task 3), `where('settings:source')` (Task 4); `toast`; `setFilter`, `selectVehicle`, `renderPickbar`; keys `action.generate`, `action.openInDrive`, `action.openTab`, `action.clearFilters`, `action.remove`, `action.openSettings`, `filters.gameMode`, `filters.gameModeHint`, `place.drive`, `vp.compare` (Task 3); `.chipbtn.active`, `.tab-count.new`, `.field.err` (Task 1).
- Produces: `hgTestDrive(id, btn) -> Promise<void>` (my-game 3.6 body: picks, picks a scenario when none, `await createFromPick(btn || $('[data-pk-go]'))`, stays on the page); `hgGoalFind(text) -> object | null` (exact datalist entry, else the one vehicle whose short name equals the text ignoring case; none or several -> null); `mdResetView() -> void`; `chReset() -> void`; storage `wtftd.battles`; attributes `data-bvclear`, `data-artoggle`, `data-arcmpopen`, `data-cmpmode`.
- Also produced here (internal to this task, no other task reads them): ids `#mbClear #chClear #arJump #mdReset #mdNoGame`; attributes `data-hggoaladd data-hgunignore data-bvhangar data-arallcar data-arclear data-mbclear data-chclear`; helper `hgGoalTyped(text) -> void` (hangar.js: adds the goal `hgGoalFind` returns, else shows the error line); state `HG.goalErr`, `AR.jump`, `AR.allCarriers`, `AR.baseHelp`; test constants `TU`, `TU_IMP` in `tests/test_places.py` (Tasks 14 and 15 reuse them).

**Review focus:** none of the skeleton's five items is assigned to this task.

- [ ] **Step 1: Write the failing tests**

`tests/test_hangar.py`, after `LineupRating`:

```python
GOAL = """
const fs = require('fs'), vm = require('vm');
const stub = new Proxy(function () {}, { get: () => stub, apply: () => stub });
globalThis.$ = globalThis.$$ = globalThis.window = stub;
globalThis.store = { get: (k, d) => d, set() {} };
globalThis.debounce = f => f;
const NAMES = { tiger_de: 'Tiger', tiger_uk: 'Tiger', m1: 'M1A2 Abrams', gone: 'Secret', event: 'Event tank' };
globalThis.S = { vehicles: [{ id: 'tiger_de', n: 'germany', r: 4, c: 'ground' }, { id: 'tiger_uk', n: 'britain', r: 4, c: 'ground' },
  { id: 'm1', n: 'usa', r: 8, c: 'ground' }, { id: 'gone', n: 'usa', r: 2, c: 'ground', h: 1 }, { id: 'event', n: 'usa', r: 3, c: 'ground', ra: 6 }] };
globalThis.I18N = { unit: id => NAMES[id] };
globalThis.nationName = n => n;
globalThis.ROMAN = ['', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII'];
globalThis.t = k => k;
vm.runInThisContext(fs.readFileSync(process.argv[1], 'utf8'));
const find = text => vm.runInThisContext('hgGoalFind')(text)?.id ?? null;
console.log(JSON.stringify({ exact: find('Tiger (germany, IV, cat.ground)'), short: find('  m1a2 ABRAMS '), ambiguous: find('tiger'),
  unknown: find('Maus'), empty: find(''), hidden: find('Secret'), event: find('Event tank') }));
"""


@unittest.skipUnless(shutil.which("node"), "needs node")
class GoalFind(unittest.TestCase):
    """A research plan goal typed by hand: the list entry, else a short name only one vehicle has."""
    got = None

    @classmethod
    def setUpClass(cls):
        cls.got = json.loads(subprocess.run(["node", "-e", GOAL, str(WEB / "hangar.js")], capture_output=True, text=True, check=True).stdout)

    def test_exact_list_entry(self):
        self.assertEqual(self.got["exact"], "tiger_de")

    def test_unique_short_name_any_case(self):
        self.assertEqual(self.got["short"], "m1")

    def test_ambiguous_name_is_none(self):
        self.assertIsNone(self.got["ambiguous"])  # a Tiger in two nations

    def test_unknown_name_is_none(self):
        for k in ("unknown", "empty", "hidden", "event"):  # the datalist leaves out hidden and event-only vehicles
            self.assertIsNone(self.got[k], k)
```

`tests/test_best_duel.py`, in the `APP` script right before `console.log(JSON.stringify(out));`:

```js
  // the dialog's own Game mode: the global one (setFilter is app.js's), drawn again at once
  const set = [];
  globalThis.setFilter = p => { set.push(p); Object.assign(S.f, p); };
  await openCompare(['x', 'y']);
  $('#dlgCompare').on.click({ target: { closest: () => ({ dataset: { cmpmode: '2' } }) } });
  out.cmpmode = { set, html: table() };
  await openCompare();
  out.cmpmode.tray = table();
```

and in `StatsInTheApp`:

```python
    def test_compare_mode_switch_redraws(self):
        m = self.got["cmpmode"]
        self.assertEqual(m["set"], [{"brMode": 2}])
        self.assertIn('class="active" aria-pressed="true" data-cmpmode="2"', m["html"])
        self.assertIn('title="filters.gameModeHint"', m["html"])
        self.assertIn("filters.gameMode<", m["html"])  # the label says it is the global mode

    def test_pair_from_best_vehicles_says_so(self):
        self.assertIn("compare.temp", self.got["cmpmode"]["html"])
        self.assertNotIn("compare.temp", self.got["cmpmode"]["tray"])  # the user's own list has no such line
```

`tests/test_places.py`: next to `LONG`, the two French "tu" patterns (Tasks 14 and 15 reuse them), then class `MyGame`:

```python
TU = re.compile(r"\b(tu|toi|ton|tes)\b|(^|\s)t'", re.I)
TU_IMP = re.compile(r"(^|[.:;!?]\s+)(Choisis|Clique|Coche|Compare|Redémarre|Ferme|Mets|Indique|Laisse|Ouvre|Garde|Désactive"
                    r"|Ajoute|Supprime|Utilise|Vide le|Installe|Lance|Sélectionne|Trouve)\b")  # sentence-initial: no false hit at 896c77e


class MyGame(unittest.TestCase):
    KEYS = """arm.hint arm.compareTitle arm.noData arm.nukeCustom arm.colh.need myw.modifyHint hg.hint hg.tableHint hg.see hg.played
        hg.stockSum hg.newName hg.planning hg.noLineupHint hg.noVehicle hg.noGoalHint hg.goalAdded mb.offline mb.autosave mb.tkHint bv.hint
        ch.hint ch.mine ch.devHint ch.gameHint compare.clear hg.newLineup hg.ignored hg.unignore hg.goalAddBtn hg.goalPick hg.modeLabel
        mb.tkMac bv.modeLabel bv.styleLabel bv.how arm.guideSum arm.jumped arm.scoreHint arm.colMine arm.none ch.how
        ch.modeLabel ch.devSize ch.gameSize ch.unseenHint compare.temp model.reset model.coverage""".split()
    MARKS = {"hg.see": {"{place}"}, "arm.noData": {"{where}"}, "arm.nukeCustom": {"{where}"}, "myw.modifyHint": {"{where}"},
             "mb.tkHint": {"{where}"}, "mb.tkMac": {"{where}"}, "arm.jumped": {"{from}", "{to}"}, "compare.temp": {"{a}", "{b}"},
             "hg.ignored": {"{n}"}, "hg.stockSum": {"{v}"}}

    def test_my_game_keys(self):
        keys_ok(self, self.KEYS)
        keys_ok(self, [k for k in self.KEYS if k.startswith(("bv.", "compare."))], LANGS)  # test_best_page and test_compare read every locale
        en, fr = words("en"), words("fr")
        self.assertEqual({k: marks(en[k]) for k in self.MARKS}, self.MARKS)
        self.assertEqual((fr["compare.clear"], fr["hg.stockSum"]), ("Effacer", "Série : {v}"))

    def test_my_game_french_says_vous(self):
        groups = ("hg.", "ch.", "bv.", "arm.", "mb.", "compare.", "model.")
        bad = [k for k, v in words("fr").items() if isinstance(v, str) and k.startswith(groups) and k != "hg.hostNotOwned"  # Task 4's key
               and (TU.search(v) or TU_IMP.search(v))]
        self.assertEqual(bad, [])

    def test_page_modes_are_not_game_mode(self):
        for k in ("bv.modeLabel", "hg.modeLabel", "ch.modeLabel"):
            self.assertIn(k, words("en"))
        for f in ("best.js", "hangar.js", "changes.js"):
            self.assertNotIn("filters.gameMode", read(f), f)
        self.assertIn("t('bv.modeLabel')", read("best.js"))
        self.assertIn("t('hg.modeLabel')", read("hangar.js"))
        self.assertIn('data-i18n="ch.modeLabel"', read("index.html"))
        self.assertNotIn("S.f.brMode", read("hangar.js"))  # a new lineup no longer takes the hidden sidebar's mode

    def test_one_click_stays_on_the_page(self):
        body = re.search(r"\nasync function hgTestDrive\(id, btn\) \{\n(.*?)\n\}\n", read("hangar.js"), re.S)[1]
        self.assertNotIn("showView(", body)
        self.assertNotIn("openVehicle(", body)
        self.assertIn("createFromPick(btn || $('[data-pk-go]'))", body)
        self.assertIn("hgTestDrive(d.bvtest, b)", read("best.js"))
        self.assertIn("hgTestDrive(d.hgtest, b)", read("hangar.js"))
        for f in ("hangar.js", "best.js"):
            self.assertNotIn("hg.test", read(f), f)
            self.assertNotIn("icon('play'", read(f), f)

    def test_three_help_folds(self):
        html = read("index.html")
        for view, key in (("history", "mb.limits"), ("best", "bv.how"), ("changes", "ch.how")):
            head = html[html.index(f'id="view-{view}"'):]
            head = head[:head.index("</details>")]
            self.assertRegex(head, r'<details class="help">\s*<summary><span data-i18n="settings.howto"></span></summary>', view)
            self.assertIn(f'data-i18n="{key}"', head, view)
        self.assertNotIn("mb.limits", read("history.js"))

    def test_battles_filters_are_kept(self):
        hi = read("history.js")
        for s in ("store.get('battles'", "store.set('battles'", "noGameHTML()", "where('overlay')"):
            self.assertIn(s, hi)
        self.assertNotIn("t('mb.noGame')", hi)
        self.assertIn("t('action.openInDrive')", re.search(r"const mbVehicle = .*?;\n", hi, re.S)[0])
        self.assertEqual(read("index.html").count('id="mbClear"'), 1)

    def test_what_changed_count_and_dot(self):
        html = read("index.html")
        self.assertRegex(html, r'<span class="tab-count new" id="changeCount" data-i18n-title="ch.unseenHint">')
        self.assertIn("has-new", re.search(r"\nfunction chUnseen\(\) \{\n.*?\n\}\n", read("changes.js"), re.S)[0])
        self.assertIn("function chReset()", read("changes.js"))
        self.assertEqual(html.count('id="chClear"'), 1)

    def test_3d_viewer_reset_and_no_game(self):
        md = read("model3d.js")
        reset = re.search(r"\nfunction mdResetView\(\) \{\n(.*?)\n\}\n", md, re.S)[1]
        for part in ("yaw: 0.7", "pitch: 0.3", "MD.mesh.radius * 2.2", "spin: true"):
            self.assertIn(part, reset)
        opener = re.search(r"\nasync function openModel\(.*?\n\}\n", md, re.S)[0]
        self.assertLess(opener.index("noGameHTML()"), opener.index("fetch("))
        self.assertIn("$('#mdReset').onclick = mdResetView", opener)
        html = read("index.html")
        dlg = html[html.index('id="dlgModel"'):]
        dlg = dlg[:dlg.index("</dialog>")]
        self.assertIn('id="mdReset" data-i18n="model.reset"', dlg)
        self.assertLess(dlg.index('id="mdCanvas"'), dlg.index('id="mdNoGame"'))
```

- [ ] **Step 2: Run them and see them fail**

Run: `python -m unittest tests.test_hangar.GoalFind tests.test_best_duel.StatsInTheApp tests.test_places.MyGame -v`
Expected: `GoalFind` errors in `setUpClass` (`CalledProcessError`: node throws "hgGoalFind is not defined"); `test_compare_mode_switch_redraws` fails on `[] != [{'brMode': 2}]`; `test_pair_from_best_vehicles_says_so` fails ("compare.temp" not found); every `MyGame` test fails (first on a missing key such as `hg.newLineup`, on French "ton" in `ch.devHint`, on `S.f.brMode` in hangar.js, on `showView(` in `hgTestDrive`, on the missing help folds, on `store.get('battles'`, on `class="tab-count new"`, on `function mdResetView`).

- [ ] **Step 3: My hangar (`web/hangar.js`, `web/app.css`)**

- `hgTestDrive(id, btn)`: the body my-game 3.6 fixes, exactly:
  ```js
  async function hgTestDrive(id, btn) {
    selectVehicle(id);
    if (!pickedScenario()) { S.pick.scenario = (scenariosFor(S.byId.get(id), false)[0] || S.scenarios[0])?.id || ''; savePick(); renderPickbar(); }
    await createFromPick(btn || $('[data-pk-go]'));
  }
  ```
  `onHangarClick`: `else if (d.hgtest) return hgTestDrive(d.hgtest, b);`. The lineup row button: `btn btn-sm` (not primary), `icon('file', 'ic-sm')` then `<span>` with `t('action.generate')`; `generate` (Task 7) writes and restores that span; its created toast already offers Open War Thunder and Open in Test drive.
- `hgGoalFind(text)` (new, next to `hgGoalName`), the algorithm:
  ```js
  function hgGoalFind(text) {
    const s = String(text || '').trim(), pool = S.vehicles.filter(v => !v.h && v.ra !== 6);  // the datalist's vehicles
    if (!s) return null;
    const same = pool.filter(v => I18N.unit(v.id).toLowerCase() === s.toLowerCase());
    return pool.find(v => hgGoalName(v) === s) || (same.length === 1 ? same[0] : null);
  }
  ```
- `hgGoalTyped(text)`: `const v = hgGoalFind(text); HG.goalErr = !v && !!String(text).trim();` then, when `v`, push it to `HG.goals` if absent, `hgSave()`; always `hgRender()`. Called by the `#hgGoal` change (replaces today's exact-match lookup at 282-286), by Enter in `#hgGoal` (one `keydown` listener on `#hgBody`, `e.target.id === 'hgGoal' && e.key === 'Enter'`), and by the new `[data-hggoaladd]` button (`hgGoalTyped($('#hgGoal').value)`).
- Plan form (`hgPlanHTML`): after the search field, `<button class="btn btn-sm" data-hggoaladd>` with `t('hg.goalAddBtn')`; while `HG.goalErr`, the form row is a `.field.err` (Task 1's look) holding `<small>` with `t('hg.goalPick')`. The field keeps `#hgGoal` and `#hgGoals`.
- `hgAddGoal(id)`: toast without `ms` (6 s default); action `{ label: t('action.openTab', { name: t('hg.tab.plan') }), run: () => { HG.tab = 'plan'; store.set('hangarTab', 'plan'); showView('hangar'); } }`.
- Owned (`hgOwnedHTML`): `#hgCats` becomes `<div class="ar-chips" id="hgCats">` of `<button class="chipbtn[ active]" aria-pressed="true|false" data-hgcat="...">` (same `data-hgcat`, same `HG.cat`); `[data-hgsee]` is `btn btn-sm btn-ghost hg-see` with `t('hg.see', { place: t('place.drive') })`; `[data-hgplayed]` "Mark all" is `btn btn-sm` (no `btn-primary`); after `hgPlayedHTML()`, when `HG.ignored.size`: `<p class="hint">` with `t('hg.ignored', { n })` and a ghost `btn-sm` `[data-hgunignore]` with `t('hg.unignore')`; its click: `HG.ignored.clear(); hgSave(); hgRender();` (no toast).
- Lineups: `hgLineupBar` gets `<span class="ar-lbl">` `t('hg.newLineup')` before `#hgNewName`; `#hgNewNation` default `line?.nation || NATIONS[0]`; `onHangarClick` `hgnew` uses `mode: line?.mode || 'rb'` (no `S.f.brMode` left in hangar.js); `<span class="ar-lbl">` `t('hg.modeLabel')` before `#hgMode`; `hgRange` and the "Can meet" tile join with `' - '` (no U+2013 left in hangar.js; the table's no-value glyph stays).
- `app.css`: the `.hg-tabs` rule (1511-1512) becomes `#hgTabs { display: inline-flex; width: auto; margin-bottom: 12px; }` plus `#hgTabs button { height: 34px; font-weight: 600; }`; the `#moTabs` grid rule stays until Task 14.

- [ ] **Step 4: My battles (`web/history.js`, `web/index.html`)**

- `MB` keeps `mode vehicle map from to result offline` in `wtftd.battles`: `const MB_KEEP = ['mode', 'vehicle', 'map', 'from', 'to', 'result', 'offline'];` read once after `MB` (`const saved = store.get('battles', {}) || {}; for (const k of MB_KEEP) if (typeof saved[k] === typeof MB[k]) MB[k] = saved[k];`: a stored value of another type is ignored); `mbRender` ends with `store.set('battles', Object.fromEntries(MB_KEEP.map(k => [k, MB[k]])))` when rows exist (after `mbSelect` has reset a choice that no longer exists).
- `bindHistory` sets `#mbFrom`, `#mbTo`, `#mbOffline` and the `#mbResult` active button from `MB`; drops nothing else (the `#btnAccount` listener stays: the top-bar pill keeps opening My battles).
- `#mbClear` (index.html, last child of `#mbBar`): `<button type="button" class="btn btn-sm btn-ghost hidden" id="mbClear"><span data-i18n="action.clearFilters"></span></button>`; `mbRender` toggles `hidden` with `!MB_KEEP.some(k => MB[k])`; click and `[data-mbclear]` (the button under `mb.none` in the Battles section) reset all to `''` / `false`, sync the controls, `mbRender()`.
- `mbRender`: the no-replay state with no game is `noGameHTML()` (no `mb.noGame`); `mb.limits` leaves the body.
- `mbTeamkills`: the hint is `t(S.status.alarms ? 'mb.tkHint' : 'mb.tkMac', { where: where('overlay') })`.
- `mbVehicle`: the link button gets `title="${esc(t('action.openInDrive'))}"`. `mbFollow` is Task 8's (already `goStep`).
- index.html `#view-history .page-head`: under the head, `<details class="help"><summary><span data-i18n="settings.howto"></span></summary><p class="hint" data-i18n="mb.limits"></p></details>`; the top-bar player pill (`#btnAccount`) keeps its `mb.title` tooltip (it opens this page); `mb.player` is not used; `<span data-i18n="mb.offline">` keeps its key (text changes).

- [ ] **Step 5: Best vehicles (`web/best.js`, `web/index.html`)**

- `bvBarHTML`: a `<span class="ar-lbl">` label before each group: type `filters.type`, mode `bv.modeLabel` (no "applies everywhere" tooltip), BR `filters.br`, style chips `bv.styleLabel`, ranks `filters.rank`, nations `filters.nations`; Upgrades keeps `upgSwitchHTML` (its label and `upg.everywhere` are Task 8's). At the end of the switches row, when `f.ranks.length || f.nations.length || f.owned || f.removed`: `<button type="button" class="btn btn-sm btn-ghost" data-bvclear>` with `t('action.clearFilters')`.
- `bvClick`: `if ('bvclear' in d) { Object.assign(f, { ranks: [], nations: [], owned: false, removed: false }); return bvChanged(b); }` (type, mode, style and BR stay); `if ('bvhangar' in d) return showView('hangar');`; `if (d.bvtest) return hgTestDrive(d.bvtest, b);` (`d.bvopen` keeps `showView('vehicles'); openVehicle(...)`: test_best_page reads it).
- `bvRowHTML`: `icon('chev', 'ic-sm ic-chev')` first in the `bv-name` button (it already has `aria-expanded`).
- `bvMatchupsHTML`: `[data-bvopen]` `btn btn-sm` with `t('action.openInDrive')`; `[data-bvtest]` `btn btn-sm` (not primary) with `icon('file', 'ic-sm')` and `<span>` `t('action.generate')`; `[data-bvcmp]` `btn btn-sm btn-ghost` with `icon('sliders', 'ic-sm')`, `<span>` `t('vp.compare')`, `title` `bv.compare`.
- `bvBody` empty states keep `<div class="empty"><p>KEY</p>` first (test_best_page reads it), then: `results.empty` gets `[data-bvclear]` "Clear filters"; `hg.emptyGrid` gets `<button type="button" class="btn btn-sm" data-bvhangar>` with `t('action.openTab', { name: t('nav.hangar') })`.
- index.html `#view-best`: after the head, `<details class="help"><summary><span data-i18n="settings.howto"></span></summary><p class="hint" data-i18n="bv.how"></p></details>`.

- [ ] **Step 6: Weapon catalogue (`web/weapons.js`, `web/index.html`, `web/app.css`)**

- `renderWeapons`: the category chip counts follow the search: `count = c => AR.data.items.filter(it => it.c === c && (!q || arFound(it, q))).length` with `q = norm(AR.q)`; `#arGuid` starts with `<span class="ar-lbl">` `t('arm.col.type')` when it has chips; `#arUses` ends with `<p class="hint">` `t('arm.scoreHint')` while `AR.use`; `#arJump` shows `t('arm.jumped', { from: t('arm.cat.' + AR.jump[0]), to: t('arm.cat.' + AR.jump[1]) })` while `AR.jump`, else hidden.
- `#arSearch` input: on a jump `AR.jump = [AR.cat, hit.c]` then `AR.cat = hit.c`, else `AR.jump = null`; both branches call `renderWeapons()` (the chip counts change with the text). A `[data-arcat]` click sets `AR.jump = null`.
- `[data-aropen]` (guide pick) also sets `AR.nat = ''`.
- `renderWeaponTable`: `th()` becomes `<th class="sortable[ sorted]"><button type="button" data-arsort="k" title="...">label ▲|▼</button></th>`; first header `t('vp.compare')`, last header `t('arm.colMine')`; the name cell holds `<button type="button" class="mb-link" data-artoggle="id" aria-expanded="true|false">` with `icon('chev', 'ic-sm ic-chev')`, the ammo icon, name and flags; `[data-armod]` keeps its icon (Task 17 swaps it) and gets `title` `t('myw.modifyHint', { where: where('myweapons') })`; an empty list shows `.empty` with `t('arm.none')` and `<button type="button" class="btn btn-sm" data-arclear>` `t('action.clearFilters')`.
- `bindWeapons`: `d.artoggle` toggles `AR.open` and calls `renderWeaponTable()` (before the `d.arsort` branch); `d.arclear` empties `AR.q`, `#arSearch`, `AR.nat`, `AR.g`, `AR.use`, sets `AR.sort = 'br'`, `AR.dir = 1`, `AR.jump = null`, `renderWeapons()`; `d.arallcar` sets `AR.allCarriers = d.arallcar` and redraws the table.
- `weaponDetailHTML`: `shown = AR.allCarriers === it.id ? car : car.slice(0, 60)`; the "+N" text becomes `<button type="button" class="btn btn-sm btn-ghost" data-arallcar="id">` `t('ch.more', { n })`; each `[data-arveh]` title is `` `${I18N.unitFull(v.id)} · ${t('action.openInDrive')}` ``; `arm.nukeCustom` takes `{ where: where('prepare') }`.
- `openWeaponsView` with no data: `.empty` with `t('arm.noData', { where: where('settings:source') })` and `<button type="button" class="btn btn-sm" data-open-settings="source">` `t('action.openSettings')` (the shell's listener; nothing bound here).
- `renderBasePanel`: `arm.base.note` moves into `<details class="help"[ open]><summary>` `t('settings.howto')` `</summary><p class="hint">...</p></details>`; its open state lives in `AR.baseHelp`, kept by one capture `toggle` listener on `#arBase` (the panel redraws at each change).
- `renderWeaponCompare`: each column head gets `<button type="button" class="btn btn-sm btn-ghost" data-arcmpopen="id">` `t('compare.open')` and the remove becomes `btn btn-sm btn-ghost` `[data-arcmprm]` with `t('action.remove')` (title `compare.remove`); `trayClick` handles `data-arcmpopen`: `$('#dlgWcmp').close(); openWeapon(id);`.
- index.html: `<p class="hint hidden" id="arJump"></p>` right after `.ar-bar`.
- app.css: `.ar-table th.sortable` and `.ar-table th.sortable button` copies of the `.bv-table` rules (1703-1705); `[aria-expanded="true"] > .ic-chev { transform: rotate(90deg); }` with a 0.15 s transition.

- [ ] **Step 7: What changed (`web/changes.js`, `web/index.html`, `web/app.css`)**

- `chReset()` (new): `Object.assign(CH, { q: '', nat: '', cat: '', mode: '', mine: false });` and the controls (`#chSearch`, `#chNation`, `#chCat` empty, `#chMine` off, the `#chMode` "All" button active); the chosen version (`CH.id`) stays. `chShowVehicle(v)` becomes `chReset(); CH.q = I18N.unit(v.id); CH.id = ''; $('#chSearch').value = CH.q; showView('changes');`. `#chClear` and the `[data-chclear]` button under `ch.none` (in `chRender`) call `chReset(); chFilters();`.
- `chRender` toggles `#chShare` with `#chBar`, and `#chClear` hidden while `!(CH.q || CH.nat || CH.cat || CH.mode || CH.mine)`.
- `chUnseen`'s `has-new` toggle on the My game place and its `.tab.has-new::after` dot are Task 3's; nothing to add.
- `chDev`, not built, not running: under the start button a muted line `t(game ? 'ch.gameSize' : 'ch.devSize')` (class `ch-size`). The built copy's Delete is Task 17's.
- index.html `#view-changes`: `#chShare` leaves `#chBar` for the head's right side as `<div class="row gap" id="chShare">` with two `<button type="button" class="btn btn-sm" data-share="discord|reddit"><span data-i18n="ch.shareDiscord|ch.shareReddit"></span></button>` (Discord first, `data-i18n-title="ch.shareHint"` on the div); help fold `<details class="help"><summary><span data-i18n="settings.howto"></span></summary><p class="hint" data-i18n="ch.how"></p></details>` under the head; `#chDev` moves after `#chBar`; `<span class="ar-lbl" data-i18n="ch.patch"></span>` before `#chPatch`; `<span class="ar-lbl" data-i18n="ch.modeLabel"></span>` before `#chMode` (its `data-i18n-title="ch.brRows"` stays); `<button type="button" class="btn btn-sm btn-ghost hidden" id="chClear"><span data-i18n="action.clearFilters"></span></button>` last in `#chBar`; the What changed tab's count (`<span class="tab-count new" id="changeCount">` since Task 3) gets `data-i18n-title="ch.unseenHint"`.

- [ ] **Step 8: Comparison and 3D viewer (`web/compare.js`, `web/model3d.js`, `web/index.html`, `web/app.css`)**

- `renderCompareTable`: the top line is `<div class="row gap cmp-top">${upg}${mode}</div>${pair}`; `mode` = `<span class="ar-lbl">` `t('filters.gameMode')` + `<div class="seg seg-sm" role="group" title="${esc(t('filters.gameModeHint'))}">` with, for `MODES[i]`, `<button type="button" class="${i === S.f.brMode ? 'active' : ''}" aria-pressed="${i === S.f.brMode}" data-cmpmode="${i}">` `t('filters.mode.' + m)`; `pair` = `<p class="hint">` `t('compare.temp', { a: I18N.unit(list[0].id), b: I18N.unit(list[1].id) })` only when `S.cmpTemp && list.length === 2`. Column head: picture, name, kind, then `[data-ctopen]` (title `t('action.openInDrive')`) and `[data-ctrm]` as `btn btn-sm btn-ghost` with `t('action.remove')` (title `compare.remove`); `CMP_SECTIONS` and the cell markup unchanged; no top-level code added (node loads compare.js alone).
- `bindCompare` `onClick`: `else if (b.dataset.cmpmode) { setFilter({ brMode: +b.dataset.cmpmode }); renderCompareTable(); }`.
- `mdResetView()` (new, model3d.js): `if (MD.mesh) Object.assign(MD, { yaw: 0.7, pitch: 0.3, dist: MD.mesh.radius * 2.2, spin: true });`.
- `openModel`: after `mdClear()` and the title, `const none = !S.status.gameDir;` toggles `#mdCanvas` and `#mdReset` `hidden` with `none` and `#mdNoGame` with `!none`; `#mdNoGame.innerHTML = none ? noGameHTML() : ''`; `$('#mdReset').onclick = mdResetView;` (a property, set here: model3d.js gets no top-level DOM code); when `none`: empty `#mdInfo`, `showModal()`, `return` before the `fetch(`.
- `mdCovBar`: a first row `<span class="ar-lbl">` `t('model.coverage')`; each sensor button gets `aria-pressed="${x.on}"`. `mdControls`: part buttons get `aria-pressed`.
- index.html `#dlgModel`: after `#mdCanvas`, `<div class="md-nogame hidden" id="mdNoGame"></div>`; `#mdBar` stays; the hint goes into `<div class="modal-foot"><span class="md-hint muted foot-left" data-i18n="model.hint"></span><button type="button" class="btn btn-sm btn-ghost" id="mdReset" data-i18n="model.reset"></button></div>`; ids queried at load stay before the scripts.
- app.css: `.cmp-top { align-items: center; flex-wrap: wrap; margin-bottom: 8px; }`.

- [ ] **Step 9: Words (`web/locales/*.json`)**

- en and fr: every key of `MyGame.KEYS` with the EN and FR texts of my-game.md 9.1 (changed) and 9.2 (new), verbatim, except `hg.notMineDone` and `hg.goalRemoved` (Task 16); `myw.modifyHint` takes foundation 5.4's text ("Make your own version of this weapon for custom pylons of aircraft and helicopters: it goes to {where}." / "Créez votre version de cette arme pour les pylônes personnalisés des avions et hélicoptères : elle va dans {where}."); `arm.noData` and `arm.nukeCustom` with `{where}`; `mb.tkHint` "… so it takes {where} on and Autosave Replays …" (rest of today's text kept, FR the same way).
- `ch.devSize` / `ch.gameSize` ship with 9.2's no-number texts ("A large download the first time." / "Un gros téléchargement la première fois.", "Unpacked from your game: it takes a lot of disk space." / "Extrait de votre jeu : cela prend beaucoup de place sur le disque."): checking "About 1 GB" and "About 650 MB" needs a real first download and unpack, which the scratchpad copy cannot do without writing into this checkout's `.cache` (its junction), and 9.2 says an unchecked number is left out. The numbered texts come back only after the owner measures them.
- fr "vous" pass of my-game 9.3: every fr value of `hg. ch. bv. arm. mb. compare. model.` that `TU` or `TU_IMP` matches (today `arm.colh.ob arm.guide.aam_radar arm.guide.sam arm.guide.atgm arm.guide.agm arm.guide.bomb arm.note.su_r_27er arm.note.il_aspide_1a arm.note.spike_er arm.guide.nuke arm.fh.iw ch.devOption ch.dmOption ch.dmNewer ch.devNote ch.devBehind ch.devHint ch.devClient ch.devIsGame ch.gameHave ch.gameHint ch.gameBuilding hg.hint hg.goalAdded hg.played hg.noLineupHint hg.noGoalHint bv.gate.refuse bv.hint`), plus the imperatives without a pronoun `arm.noData arm.guide.aam_ir arm.note.us_gbu_12_paveway_2` ("garde" -> "gardez", "te garde" -> "vous garde", "prends" -> "prenez"); pronouns and verbs only, so test_best_page's `bv.styleh.*` language checks stay green.
- de ru pl es pt it cs zh ja: `bv.modeLabel`, `bv.styleLabel`, `bv.how`, `compare.temp` (same placeholders, no long dash, each locale's register of Task 15 Step 4). Every other key of this task waits for Task 15 (English fallback meanwhile).

- [ ] **Step 10: Run the tests and see them pass**

Run: `python -m unittest tests.test_hangar tests.test_best_duel tests.test_best_page tests.test_compare tests.test_patches tests.test_places -v`
Expected: all pass (test_best_page `ThePage.test_actions` still gets `["test", "t1"]`: the node stub takes the id first).
Run: `python -m unittest discover -s tests -t .`
Expected: OK.

- [ ] **Step 11: Manual check M13 (My game), Edge app window on the scratchpad copy**

1. My hangar > Lineups: Create mission on a row: the page stays, the button shows its busy label then its own words again, the toast offers "Open War Thunder" and "Open in Test drive"; the step bar's Vehicle and Map show the new pair.
2. Best vehicles: open a row (chevron turns), Create mission: same as 1; Clear filters shows only with a rank, nation, Owned only or removed vehicles set, and keeps type, mode, style and BR; the comparison from a row shows the pair line, its Game mode changes the BR rows and the Vehicles grid's BRs.
3. My battles: a map link opens Test drive > Map with that map shown, not chosen; set filters, reload: they come back; Clear filters; with the game folder unset in the copy, the shared no-game block.
4. Research plan: type "abrams" style short names (unique one adds, an ambiguous one shows "Choose a vehicle from the list."), Enter and Add to the plan do the same; a goal added from the preview: its toast's "Open Research plan" lands on the plan and a reload stays there.
5. 3D: with the folder unset, the block replaces the canvas and its button opens Settings on the War Thunder section; with it set, drag, then Reset view brings angle, zoom and spin back.
6. Weapon catalogue: search a name of another category: the jump line, chip counts follow the text; "Show {n} more" lists every carrier; guide pick with a nation set opens a visible row.
7. What changed: Copy for Discord / Reddit in the head copy what is shown; Clear filters keeps the version; the size line shows under "Compare with the datamine" (no build started).

- [ ] **Step 12: Commit**

```bash
git add web/index.html web/hangar.js web/history.js web/best.js web/weapons.js web/changes.js web/compare.js web/model3d.js web/app.css web/locales/*.json tests/test_hangar.py tests/test_best_duel.py tests/test_places.py
git commit -m "UI D: My game"
```

---

### Task 14: Mods and the window drop

**Goal:** The six Mods tabs as the place's tab row with counts (place count = their sum, Sights = WTFTD's own library), each tab on one page template rendered in `#moBody`, deletes on `armed()`, the shared no-game block, toast durations, and a window drop that goes where the current tab's Install would put it, with an overlay saying so.

**Design:** mods.md 1-9 (7.1 items 3-6, 7.2-7.6); shell-settings 11.1 (drop overlay), 12.2 step 4 (drop part), 13.4 (`share.drop*`); foundation 1.3, 1.4, 3.3 (window drop row), 4.15; review 25; decisions Mods Q1-Q8. Inventory I010, I053, I341, I495-I547, I578, I592.

**Files:**
- Modify `web/index.html`: `#moTabs` buttons (in the Mods sub-bar group since Task 3), `#view-mods` (187-193: static `.page-head` removed), `#dlgLive` foot (721), `#dlgFix` (731-736), `#dlgSkin` (738-743), new drop overlay before `#toasts` (855).
- Modify `web/mods.js` (5 `MO`, 8 `moErr`, 19-25 `moRefresh`, 50-56 `moPanelHTML`, 67-70 `moRemoveButton`, 72-211 the five tab renderers, 116-120 `moGameClosed`, 169-195 `moSightFiles`, 213-220 `moRender`, 236-244 `moSendMany`, 272-278 `moAsk`, 304-332 `moAskFix`, 344-369 `moFinish`/`moCopy`, 371-481 `bindMods`).
- Modify `web/wtlive.js` (6 `WL_TYPES`, new `WL_GAME`, 52-56 `wlButton`, 67-79 `wlHTML`, 82-84 `wlEndHTML`, 103-115 `wlOpen`, 199 and 210-211 toasts, 222-274 `bindLive`).
- Modify `web/share.js` (84-97: the drop handler, new `dragenter`/`dragleave`).
- Modify `web/app.js` (`importSight` at 1181-1195, `ping` at 2042-2044).
- Modify `web/app.css` (1511-1513 `#moTabs`, 1543-1546 and 1592-1593 `.mo-actions`/`.mo-warn`, 1562 `.mo-fix-row` media, 1564-1565 `.wl-bar`; new `.mo-run`, `.mo-group`, `.wl-done`, `.mo-ask-row.err`, `.mo-steps`, `.drop-over`).
- Modify `web/locales/en.json`, `fr.json` (mods 6.1, 6.2, 6.3; `share.dropImport`, `share.dropMods`, `share.dropSights`, `share.dropHangars`).
- Test: `tests/test_places.py` (classes `ModsPlace`, `ModsCountAndDrop`).

**Interfaces:**
- Consumes: `armed`, `isArmed`, `disarm`, `disarmOnLeave` (Task 4); `noGameHTML`, `data-open-settings="game"`, `where('settings:game')` (Task 4); `showView`, `PLACES.mods`, `where(page)` (Task 3); `where('prepare')` (Task 8); `toast`; `TU`, `TU_IMP` (Task 13, tests); keys `place.mods`, `action.delete`, `action.armDelete`, `action.openTab`, `action.openInDrive`, `action.retry`, `action.setGameDir`, `game.notFound`, `settings.howto`.
- Produces: `moHead(tab, actions, drop) -> string` (`actions`: the head buttons' HTML, `''` for none; `drop`: the drop-hint key `'mo.dropHint'`, `'mo.dropHintSight'` or `''`); `moRunHTML(kind) -> string` (`kind` `'sound' | 'vehicle' | 'hangar'`, `''` while the game is closed); `moShow(tab, wlType) -> void`; `moWhere(tab) -> string` ("Mods > {tab label}"); `moSightWhere() -> string` ("Test drive > Prepare > Ammunition > Custom sight"); `moPicked(files, kind) -> Promise<void>` (with a busy guard); `moDrop(files) -> boolean` (synchronous); `moDropKey() -> string`; `WL_GAME = new Set(['skin', 'sound', 'vehicle', 'hangar'])`; arming keys `mod:<kind>|<name>` (`ms: 10000` for `vehicle`); `MO.help`; `store.get('modsTab', 'live')`.
- Also produced (internal): ids `#dropOver`, `#dropText`, `#wlWhy`; attributes `data-mocount`, `data-wlgo`, `data-wlsearch`, `data-wlclear`; helper `moFold(text) -> string` (the tab's "How it works" fold); `const MO_TAB = { skin: 'skins', sound: 'sounds', vehicle: 'vehicles', hangar: 'hangars', sight: 'sights' }`; CSS `body.dropping`. mods.js joins the files a node test loads alone: no top-level DOM code in it.

**Review focus:** none of the skeleton's five items is assigned to this task; item 2 (arming across a re-render) is met here by calling Task 4's `disarmOnLeave($('#moBody'))`, never a listener of Mods' own.

- [ ] **Step 1: Write the failing tests**

`tests/test_places.py`:

```python
MODS_NODE = r"""
const fs = require('fs'), vm = require('vm');
const els = {}, counts = ['skins', 'sounds', 'vehicles', 'sights', 'hangars'].map(k => ({ dataset: { mocount: k }, textContent: '' }));
globalThis.$ = sel => (els[sel] ||= { textContent: '', classList: { contains: c => c === 'hidden' } });  // every view hidden
globalThis.$$ = sel => (sel === '#moTabs [data-mocount]' ? counts : []);
globalThis.store = { get: (k, d) => d, set() {} };
globalThis.S = {};
globalThis.t = k => k;
globalThis.I18N = { num: String };
vm.runInThisContext(fs.readFileSync(process.argv[1], 'utf8'));
Object.assign(MO, { skins: [{}, {}], sounds: [{}], vehicles: [], hangars: [{}],
  sights: { dir: 'x', sights: [{ id: 'a' }, { id: 'b' }, { id: 'c', folder: 'all_tanks' }, { id: 'd', folder: 'us_m1' }] } });
moRefresh();
const calls = [];
globalThis.moPicked = (list, kind) => { calls.push([list.map(f => f.name), kind]); return Promise.resolve(); };
const drop = (tab, names) => { MO.tab = tab; return moDrop(names.map(name => ({ name }))); };
const took = [drop('hangars', ['a.zip', 'b.blk']), drop('sights', ['a.zip', 'b.BLK', 'c.wtftd']), drop('skins', ['x.wtftd']), drop('live', ['m.ZIP'])];
const keys = ['live', 'skins', 'sounds', 'vehicles', 'sights', 'hangars'].map(tab => { MO.tab = tab; return moDropKey(); });
console.log(JSON.stringify({ place: String($('#modsCount').textContent), took, calls, keys,
  tabs: Object.fromEntries(counts.map(c => [c.dataset.mocount, String(c.textContent)])) }));
"""


@unittest.skipUnless(shutil.which("node"), "needs node")
class ModsCountAndDrop(unittest.TestCase):
    """mods.js alone: the counts of review 25 and the drop of mods 7.2."""
    got = None

    @classmethod
    def setUpClass(cls):
        cls.got = json.loads(node(MODS_NODE, WEB / "mods.js"))

    def test_sights_count_only_the_library(self):
        self.assertEqual(self.got["tabs"], {"skins": "2", "sounds": "1", "vehicles": "", "sights": "2", "hangars": "1"})

    def test_place_count_is_the_sum(self):
        self.assertEqual(self.got["place"], "6")

    def test_drop_goes_where_install_would(self):
        self.assertEqual(self.got["took"], [True, True, False, True])
        self.assertEqual(self.got["calls"], [[["a.zip"], "hangar"], [["a.zip", "b.BLK"], "sight"], [["m.ZIP"], "auto"]])

    def test_drop_overlay_names_the_tab(self):
        self.assertEqual(self.got["keys"], ["share.dropMods"] * 4 + ["share.dropSights", "share.dropHangars"])


class ModsPlace(unittest.TestCase):
    TABS = ["live", "skins", "sounds", "vehicles", "sights", "hangars"]
    WORDS = """mo.purpose.live mo.purpose.skins mo.purpose.sounds mo.purpose.vehicles mo.purpose.sights mo.purpose.hangars mo.dropHint
        mo.dropHintSight mo.findLive mo.useSoundsHelp mo.soundNeedOne mo.waitClosed mo.hangarRunning mo.repairRunning mo.hangarHow
        mo.hangarStep1 mo.hangarStep2 mo.hangarStep3 mo.sightGroupGame mo.sightLibHint mo.sightGameHint mo.sightLibEmpty mo.askNoMatch
        mo.noGameLive wl.searchGo wl.noMatch wl.clearSearch wl.needGame mo.vehicles mo.hangars wl.type.model wl.type.location mo.fromZip
        mo.fromFolder mo.fromZipBlk mo.fixEdit mo.fixEditHint mo.fixLoading mo.fixHint mo.repairedHint mo.noHangar mo.hangarInstalled
        mo.hangarRemoveRunning mo.hangarWarning mo.noSkinHint mo.vehicleWarning mo.vehicleInstalledHint mo.weaponsIn mo.weaponsUsed
        mo.sightWarning mo.err.running mo.err.noGame wl.hint wl.hintHangar wl.missionHint wl.sightsHint mo.vehicleRunning
        mo.vehicleRestart mo.vehicleRemoveRunning mo.soundRunning mo.soundRestart mo.soundRemoveRunning mo.stops mo.err.noSightDir
        mo.hangarLine mo.copyByHand mo.onByHand mo.err.byHand mo.err.noSkin uninstall.modsHint uninstall.modsConfigHint
        share.dropImport share.dropMods share.dropSights share.dropHangars""".split()
    MARKS = {"wl.noMatch": {"{q}"}, "wl.needGame": {"{where}"}, "mo.vehicleWarning": {"{vehicle}", "{missions}"},
             "mo.vehicleInstalledHint": {"{vehicle}", "{missions}"}, "mo.weaponsIn": {"{where}", "{names}"}, "mo.sightWarning": {"{where}"},
             "mo.err.noGame": {"{where}"}, "wl.hintHangar": {"{where}"}, "wl.missionHint": {"{missions}", "{maps}", "{setups}"},
             "wl.sightsHint": {"{where}"}, "mo.fixEdit": {"{n}"}}

    def test_mods_tabs_in_order_with_counts(self):  # mods 7.6 item 1
        grp = group(read("index.html"), "mods")
        tabs = grp[grp.index('id="moTabs"'):]
        buttons = re.findall(r"<button[^>]*>.*?</button>", tabs, re.S)[:6]
        self.assertEqual([re.search(r'data-tab="(\w+)"', b)[1] for b in buttons], self.TABS)
        for tab, b in zip(self.TABS, buttons):
            self.assertNotIn("subtab", b)
            self.assertIn('role="tab"', b)
            self.assertIn(f'<span data-i18n="mo.{tab}"></span>', b)
            self.assertEqual(b.count(f'data-mocount="{tab}"'), int(tab != "live"))
        self.assertNotIn("hg-tabs", tabs[:tabs.index(">")])

    def test_mods_count_once_on_the_place(self):  # item 2
        html = read("index.html")
        self.assertEqual(html.count('id="modsCount"'), 1)
        self.assertIn('id="modsCount"', re.search(r'<button[^>]*data-place="mods"[^>]*>.*?</button>', html, re.S)[0])

    def test_every_bound_id_exists(self):  # item 3
        html = read("index.html")
        for i in ("moTabs moBody moZip moFolder moAskGo moFixGo dlgFix dlgSkin wlImages dlgZoom wlWeb wlGo moFix moAsk moVehicles "
                  "wlTitle wlMeta wlText wlZoomImg wlZoomN wlWhy dropOver dropText").split():
            self.assertEqual(html.count(f'id="{i}"'), 1, i)
        self.assertRegex(html, r'id="wlGo"[^>]*>\s*<span>')

    def test_mods_dialog_feet(self):
        live = dialogs(read("index.html"))["dlgLive"]
        foot = live[live.index('class="modal-foot"'):]
        self.assertNotIn('data-i18n="action.close"', foot)  # an info dialog: the X, no Close button
        self.assertLess(foot.index('id="wlWhy"'), foot.index('id="wlWeb"'))
        self.assertLess(foot.index('id="wlWeb"'), foot.index('id="wlGo"'))
        self.assertNotIn("<svg", foot[foot.index('id="wlGo"'):])  # play means Open War Thunder only
        for i in ("dlgFix", "dlgSkin", "dlgLive"):
            for b in re.findall(r"<button[^>]*data-close[^>]*>", dialogs(read("index.html"))[i]):
                self.assertIn('type="button"', b, i)
        self.assertIn('id="moFixGo" data-i18n="mo.install"', dialogs(read("index.html"))["dlgFix"])

    def test_every_mods_word_exists(self):  # item 4
        src = read("mods.js") + read("wtlive.js")
        keys = set(re.findall(r"""['"]((?:mo|wl)\.[A-Za-z0-9_.]*[A-Za-z0-9_])['"]""", src)) | set(self.WORDS)
        named = lambda name: re.findall(r"'(\w+)'", re.search(name + r" = \[([^\]]*)\]", src)[1])
        keys |= {f"wl.type.{k}" for k in named("WL_TYPES")} | {f"wl.sort.{k}" for k in named("WL_SORTS")} | {f"wl.err.{k}" for k in named("WL_ERRORS")}
        keys |= {f"mo.{tab}" for tab in self.TABS} | {f"mo.purpose.{tab}" for tab in self.TABS}
        py = "".join((WEB.parent / "wtftd" / f).read_text(encoding="utf-8") for f in ("mods.py", "server.py"))
        keys |= {f"mo.err.{c}" for c in re.findall(r'ModsError\("(\w+)"', py)}  # noGame and noSightDir are raised by server.py
        keys_ok(self, keys)
        en = words("en")
        self.assertEqual({k: marks(en[k]) for k in self.MARKS}, self.MARKS)
        self.assertEqual([k for k, v in words("fr").items() if isinstance(v, str) and k.startswith(("mo.", "wl."))
                          and (TU.search(v) or TU_IMP.search(v))], [])

    def test_mods_use_the_shared_pieces(self):  # item 5
        src = read("mods.js") + read("wtlive.js")
        for s in ("armed(", "isArmed(", "disarmOnLeave(", "noGameHTML(", "where('settings:game')", "moSightWhere()"):
            self.assertIn(s, src)
        for s in ("MO.arm", "armTimer", "data-mosettings", "mo.openTab", "mb.noGame", "game.noFolder", "wl.more", "uninstall.confirm"):
            self.assertNotIn(s, src)

    def test_mods_toasts_follow_the_rule(self):  # foundation 4.14; the 8 to 14 s, 15 s and 30 s ones are mods 9's
        self.assertLessEqual(set(re.findall(r"\bms: (\d+)", read("mods.js") + read("wtlive.js"))), {"6000", "8000", "10000", "14000", "15000", "30000"})

    def test_drop_follows_the_tab(self):
        share = read("share.js")
        drop = share[share.index("addEventListener('drop'"):]
        self.assertLess(drop.index("moDrop(files)"), drop.index("await"))  # preventDefault before any await
        for s in ("moDropKey()", "'share.dropImport'", "document.body.classList.add('dropping')", "document.body.classList.remove('dropping')"):
            self.assertIn(s, share)
        self.assertNotIn("moSendMany", share)
        self.assertIn("body.dropping .drop-over", read("app.css"))

    def test_game_state_and_prepare_sights_reach_mods(self):
        app = read("app.js")
        self.assertIn("moLoad()", re.search(r"\nconst ping = .*?\n\}\)\.catch", app, re.S)[0])
        sight = re.search(r"\nfunction importSight\(\) \{\n.*?\n\}\n", app, re.S)[0]
        self.assertIn("MO.sights = S.sights", sight)
        self.assertIn("moRefresh()", sight)
```

- [ ] **Step 2: Run them and see them fail**

Run: `python -m unittest tests.test_places.ModsCountAndDrop tests.test_places.ModsPlace -v`
Expected: `ModsCountAndDrop` errors in `setUpClass` (node: "moDrop is not defined"); `ModsPlace` fails on the tab buttons without `<span data-i18n="mo.live">`, on a missing `id="wlWhy"`, on the Close button of `#dlgLive`, on missing keys such as `mo.purpose.live`, on `MO.arm` in mods.js, on `ms: 9000`, on `moSendMany` in share.js, on `moLoad()` missing in `ping`.

- [ ] **Step 3: Markup (`web/index.html`)**

- Each `#moTabs` button: `<button type="button" data-tab="skins" role="tab" aria-selected="false"><span data-i18n="mo.skins"></span><span class="tab-count" data-mocount="skins"></span></button>` (WT Live without the count span); `#moTabs` itself keeps `role="tablist"` and loses `seg hg-tabs`.
- `#view-mods`: remove its static `.page-head`; keep `#moBody`, `#moZip`, `#moFolder`.
- `#dlgLive` foot: `<span class="muted foot-left" id="wlWhy"></span>`, `#wlWeb` (ghost, its external icon, no `foot-left`), `<button type="button" class="btn btn-primary" id="wlGo"><span></span></button>`; the Close button goes.
- `#dlgFix`, `#dlgSkin`, `#dlgLive`: every `data-close` button gets `type="button"` (Task 2 already named the X); `#moFixGo` `data-i18n="mo.install"`.
- Before `#toasts`: `<div class="drop-over" id="dropOver" aria-hidden="true"><p id="dropText"></p></div>`.

- [ ] **Step 4: The place's shared pieces (`web/mods.js`)**

- `MO`: `tab: store.get('modsTab', 'live')`, `help: {}`, no `arm`.
- `moRefresh`: `const n = { skins: MO.skins.length, sounds: MO.sounds.length, vehicles: (MO.vehicles || []).length, sights: (MO.sights?.sights || []).filter(s => !s.folder).length, hangars: (MO.hangars || []).length };` `#modsCount` = their sum or `''`; `$$('#moTabs [data-mocount]').forEach(el => { el.textContent = n[el.dataset.mocount] || ''; })`; the rest as today.
- `moHead(tab, actions = '', drop = '')`: `<div class="page-head"><div><h2>` `t('mo.' + tab)` `</h2><p class="muted">` `t('mo.purpose.' + tab)` `</p></div><div class="mo-head-acts"><div class="row gap">` busy pill (`<span class="pill"><span class="spin"></span>` `moWorking()` `</span>` while `MO.busy`) + `actions` `</div>` + `<p class="muted mo-drop">` `t(drop)` `</p>` when `drop` `</div></div>`.
- `moFold(text)`: `<details class="help"${MO.help[MO.tab] ? ' open' : ''}><summary>` `t('settings.howto')` `</summary><p class="hint">` text `</p></details>`; bindMods keeps `MO.help[MO.tab] = e.target.open` from one capture `toggle` listener on `#moBody` (`details.help` only).
- `moRunHTML(kind)`: `''` unless `MO.running`, else `<div class="mo-run"><i></i><span>` `t({ sound: 'mo.soundRunning', vehicle: 'mo.vehicleRunning', hangar: 'mo.hangarRunning' }[kind])` `</span></div>`.
- `moRender`: `.active` and `aria-selected` on `#moTabs button`; `#moTabs` never hidden; `!MO.game && MO.tab !== 'live'` -> `moHead(MO.tab) + noGameHTML()`, else the tab's renderer; `wlWatch()` whenever the tab is `live`.
- `moRemoveButton(kind, name)`: key `` `mod:${kind}|${name}` ``; `btn btn-sm btn-danger` with `t('action.delete')`, or `btn-danger-solid` with `t('action.armDelete')` while `isArmed(key)`; for `vehicle`, `sound`, `hangar` while `MO.running`: `disabled` and `title` `mo.vehicleRemoveRunning` / `mo.soundRemoveRunning` / `mo.hangarRemoveRunning`.
- `moErr`: `t('mo.err.' + code, { name, where: where('settings:game') })`, `ms: 10000`.
- `moGameClosed(kind)`: key map gains `repair: 'mo.repairRunning'`; its toast `ms: 10000`.
- `moShow(tab, wlType)`: `MO.tab = tab; store.set('modsTab', tab);` with `wlType`: `WL.type = wlType; store.set('wlType', wlType);`; Mods hidden -> `showView('mods')` (AI unit mode cancels there, foundation 6.1 item 1), else `disarm(); moRender();`.
- `moWhere(tab)` = `` `${t('place.mods')} > ${t('mo.' + tab)}` ``; `moSightWhere()` = `` `${where('prepare')} > ${t('step.ammo')} > ${t('sight.label')}` ``.
- `moPicked` and `moDrop` are function declarations (`async function moPicked(files, kind)`, `function moDrop(files)`): the node test replaces the global `moPicked`, which a `const` would shadow.
- `moPicked(files, kind)`: `if (MO.busy) return toast({ title: moWorking() });` then today's `#moZip` change body: `sight` -> `moSightFiles(files)`, `hangar` -> one `await moSend([{ file, path: file.name }], 'hangar')` per file, else `moSendMany(files)`.
- `moDrop(files)`: `const sight = MO.tab === 'sights', list = files.filter(f => (sight ? /\.(zip|blk)$/i : /\.zip$/i).test(f.name));` if none, `return false`; `moPicked(list, sight ? 'sight' : MO.tab === 'hangars' ? 'hangar' : 'auto');` (not awaited) `return true;`.
- `moDropKey()`: `share.dropSights` on `sights`, `share.dropHangars` on `hangars`, else `share.dropMods`.
- `bindMods`: `#moTabs` click uses `e.target.closest('[data-tab]')` -> `moShow(tab)`; `#moZip` change -> `moPicked(files, MO.pickKind)`; `disarmOnLeave($('#moBody'))`; `#moBody` click: `d.wlgo` -> `moShow('live', d.wlgo)`; Repair runs `moGameClosed('repair')` first; `d.morm` (after today's game-running check): ``const key = `mod:${d.kind}|${d.morm}`; if (!armed(key, { ms: d.kind === 'vehicle' ? 10000 : 4000, render: moRender })) { if (d.kind === 'vehicle') moWeaponsGo(d.morm); return $(`[data-morm="${CSS.escape(d.morm)}"]`)?.focus(); }`` then the remove as today; `#moAskGo`: every row whose input matches no vehicle gets `.err` on its `.mo-ask-row` (message `<small class="mo-ask-err">` `t('mo.askNoMatch')`, rendered by `moAsk` in each row), the first one gets the focus, no toast.

- [ ] **Step 5: The six tabs (`web/mods.js`, `web/wtlive.js`)**

Each renderer = `moHead` + `moFold` + `moRunHTML` (Sounds, Mod vehicles, Hangar scenes) + the tab's own setting + the list or the empty state; `.mo-actions`, `.mo-warn` and the per-tab count text go. Head buttons, ghost then secondary then the primary last: `data-moroot`, `data-mopick="folder"`, `data-mopick="zip" data-kind="..."` as today (labels `mo.openFolder`, `mo.fromFolder`, `mo.fromZip` / `mo.fromZipBlk`, disabled while `MO.busy`). Empty states: `.empty` with the tab's `mo.no*` sentence and `<button type="button" class="btn btn-sm" data-wlgo="camouflage|sound|model|sight|location">` `t('mo.findLive')`.
- Skins (mods 2.2): actions Open the folder (ghost), Install from a folder…, Install from .zip… (primary, `data-kind="skin"`); drop `mo.dropHint`; fold `t('mo.noSkinHint')`; the row folder button gets its word (`icon('folder', 'ic-sm')` + `<span>` `mo.openFolder`); the vehicle link is `mbVehicle` (Task 13 gave it its tooltip).
- Sounds (2.3): actions Open the folder, Install from .zip… (primary, `sound`); drop `mo.dropHint`; fold `t('mo.soundWarning')`; `moRunHTML('sound')`; a `.field` card: `#moSound` switch `mo.useSounds`, `<small class="muted">` `mo.useSoundsHelp`, the state line (`mo.onByHand` when on by hand, `mo.onHint`, `mo.offHint`), and while locked the reason in `<small class="warn">` with the warn icon: `mo.waitClosed` (running), `mo.err.noBlock` (no block), `mo.soundNeedOne` (off and no sound mod).
- Mod vehicles (2.4): action Install from .zip… (primary, `vehicle`); drop `mo.dropHint`; fold `t('mo.vehicleWarning', { vehicle: where('vehicles'), missions: where('missions') })`; `moRunHTML('vehicle')`; thumbnail `v0?.pic ? listThumb(v0.id) : <div class="list-thumb">${icon(CAT_ICON[v0?.c] || 'air')}</div>` with `v0 = S.byId.get(p.vehicles[0]?.id)`; row buttons `<button type="button" class="btn btn-sm" data-mbvehicle="<first id>">` `action.openInDrive` (the click's `mbFollow(e)` handles it), Repair `btn btn-sm` (not primary; `disabled` + title `mo.repairRunning` while running), Edit replacements `mo.fixEdit`, Delete.
- Sights (2.5): action Install from .zip or .blk… (primary, `sight`); drop `mo.dropHintSight`; fold `t('mo.sightWarning', { where: moSightWhere() })`; group 1 `.mo-group` head `mo.sightLibrary` + count, hint `mo.sightLibHint`, rows `!s.folder` with Delete, empty `mo.sightLibEmpty`; group 2 head `mo.sightGroupGame` + count + Open the folder (`data-moroot="sight"`, only with `st.dir`), hint `mo.sightGameHint` or, without `st.dir`, `<p class="warn">` `sight.noDir`; rows `s.folder` with no action and no "Added by hand" chip; both groups empty -> the empty state `mo.noSight`.
- Hangar scenes (2.6): action Install from .zip… (primary, `hangar`); drop `mo.dropHint`; fold `t('mo.hangarWarning')`; `moRunHTML('hangar')`; with at least one scene, `<div class="mo-steps"><b>` `mo.hangarHow` `</b><ol>` three `<li>` `mo.hangarStep1..3` `</ol></div>`; Copy the line `btn btn-sm` without icon.
- `moPanelHTML`: the two buttons become `btn btn-sm` with words (`mo.preview`, `mo.openFolder`), same `data-act`; still `''` without skins.
- `moAskFix`: `go.textContent = t(apply ? 'mo.repair' : 'mo.install')` when it opens; the `#moFixGo` handler restores `t('mo.repair')`.
- `moFinish`: each install toast gets, when `MO_TAB[kind] !== MO.tab`, the action `{ label: t('action.openTab', { name: t('mo.' + MO_TAB[kind]) }), run: () => moShow(MO_TAB[kind]) }` (hangar keeps Copy the line first: two actions at most); `mo.vehicleInstalledHint` with `{ vehicle: where('vehicles'), missions: where('missions') }`, `mo.weaponsIn` with `{ names, where: where('myweapons') }`.
- Toast durations (foundation 4.14, mods 9): plain toasts lose their `ms` (6 s default: `moSightFiles` busy and done, `moSendMany` busy, `mo.installed`, `mo.lineCopied`, `mo.repaired`); errors `ms: 10000`; kept: the package install toast (8000 / 14000), the hangar line (30000), copy by hand (15000). `wl.sightsHint` takes `{ where: moSightWhere() }` in `moSightFiles` and `wlInstall`.
- wtlive.js: `WL_TYPES = ['camouflage', 'sound', 'model', 'sight', 'location', 'mission']` (default stays `'model'`); `WL_GAME`; `wlButton`: doing -> disabled `btn btn-sm` progress; installed -> `<span class="wl-done">` `icon('check', 'ic-sm')` `wl.installed` `</span>`; else `<button type="button" class="btn btn-sm" data-wlinstall>` `<span>` `mo.install` (no icon), disabled while `MO.busy || (!MO.game && WL_GAME.has(p.kind))`; `wlHTML`: `moHead('live')`, `moFold(t('wl.hint'))`, without a game folder `<div class="mo-run info">` `mo.noGameLive` + `<button type="button" class="btn btn-sm" data-open-settings="game">` `action.setGameDir`; toolbar `<div class="wl-types">` of `chipbtn` + `aria-pressed` (`data-wltype` kept), `<label>` `wl.sortBy` + `#wlSort`, `#wlSearch`, `<button type="button" class="btn btn-sm" data-wlsearch>` `wl.searchGo`; kind line (muted 12 px) `t('wl.hintHangar', { where: moWhere('hangars') })` on `location`, `t('wl.missionHint', { missions: where('missions'), maps: where('mymaps'), setups: where('setups') })` on `mission`; empty states `wl.none`, `t('wl.noMatch', { q: WL.q })` + `[data-wlclear]` `wl.clearSearch`, first-page error + `[data-wlmore]` `action.retry`; `wlEndHTML` reads `t('action.retry')`; `wlOpen`: `#wlGo` disabled for the same two reasons, `#wlWhy` = `t('mo.working')` while busy, `t('wl.needGame', { where: where('settings:game') })` without a folder, else `''`; error toasts `ms: 10000`, the busy toast and `wl.sightsDone` lose their `ms` (3000, 8000 today); `bindLive`: `data-wlsearch` does what Enter does, `data-wlclear` sets `WL.q = ''` and `moRender()`.

- [ ] **Step 6: The window drop and the game state (`web/share.js`, `web/app.js`)**

- share.js `bindShare`: `dragenter` with a file item sets `$('#dropText').textContent = t($('#view-mods').classList.contains('hidden') ? 'share.dropImport' : moDropKey())` and `document.body.classList.add('dropping')`; `dragleave` without `e.relatedTarget` and `drop` (first line) run `document.body.classList.remove('dropping')`; the drop handler's Mods branch, first and before any `await`: `const files = [...(e.dataTransfer?.files || [])]; if (!$('#view-mods').classList.contains('hidden') && moDrop(files)) { e.preventDefault(); return; }` (replaces the zip-only `moSendMany` branch); the import branch below is unchanged.
- app.js `ping`: inside `if (p.running !== S.gameRunning)`, `if (!$('#view-mods').classList.contains('hidden') && MO.tab !== 'live') moLoad().catch(() => {});`.
- app.js `importSight`: `MO.sights = S.sights; moRefresh();` in place of `renderDrawer()` (moRefresh redraws the hero).

- [ ] **Step 7: Look (`web/app.css`)**

Remove `#moTabs { grid-template-columns: ... }`, `.mo-actions` (1546, 1592-1593) and `.mo-warn` (1543-1544); add `#moTabs > button` to the selectors of Task 3's sub-bar tab rule and its active state; `.wl-types` a wrapping row of `.chipbtn`; `.mo-run` (`--warn-soft` fill, `--warn` 35 % border, `i` = 8 px `--warn` dot, 13 px), `.mo-run.info` (`--info-soft`, `--info`); `.mo-head-acts` (right column, `.mo-drop` 12 px right-aligned, wraps under the title at <= 760 px); `.mo-group` (11 px uppercase label, count, action on the right); `.wl-done` (`--ok` text); `.mo-ask-row.err` (danger border, `.mo-ask-err` shown; hidden otherwise); `.mo-steps` (24 px number circles); `.mo-fix-row`'s one-column rule from 640 px to 760 px; `.drop-over { position: fixed; inset: 0; z-index: 90; display: none; align-items: center; justify-content: center; pointer-events: none; background: color-mix(in srgb, var(--bg) 75%, transparent); border: 2px dashed var(--accent); }`, `body.dropping .drop-over { display: flex; }`, `#dropText` `--fs-lg` 600.

- [ ] **Step 8: Words (`web/locales/en.json`, `fr.json`)**

EN and FR verbatim from mods.md 6.1 (new), 6.2 (changed), 6.3 (FR "vous" and `uninstall.modsHint` / `uninstall.modsConfigHint` with "hangar scene(s)"); `share.dropImport`, `share.dropMods`, `share.dropSights`, `share.dropHangars` from shell-settings 13.4. FR "vous" also for the `mo.`/`wl.` values the test still flags that no table rewrites (`mo.hint`, `mo.onHint`, `mo.noVehicleHint`, `mo.noSightHint`, `mo.noHangarHint`: verbs and pronouns only). The other 9 locales wait for Task 15.

- [ ] **Step 9: Run the tests and see them pass**

Run: `python -m unittest tests.test_places tests.test_mods tests.test_wtlive tests.test_safety -v`
Expected: all pass.
Run: `python -m unittest discover -s tests -t .`
Expected: OK.

- [ ] **Step 10: Manual check M14 (Mods), Edge app window on the scratchpad copy**

The game folder is the real one: confirm a delete only on what this check installed, and remove what it installed before leaving.
1. Delete on a skin this check installed from a .zip: "Click again to delete"; it survives a game start or stop (the ping redraw), goes back after 4 s, on a Mods tab change and when focus leaves the list; the second click deletes; Tab then Enter on the armed button confirms.
2. A vehicle package: first click arms for 10 s and shows the weapons toast; with the game running Delete and Repair are disabled with their reason, the running notice shows on Sounds, Mod vehicles and Hangar scenes.
3. Drag a hangar .zip over Hangar scenes: "Drop to install these hangar scenes", it installs as a hangar scene; a .blk on Sights: "Drop to add these sights", it adds a sight; a .zip on WT Live installs as today; any other page: "Drop to import into My library".
4. Tab counts and the Mods count agree; a sight added from Prepare's "Add a sight file" shows in Mods > Sights and in both counts at once.
5. Without a game folder: WT Live browses, its notice's button opens Settings on the War Thunder folder field, a skin card's Install is disabled and its post says why in the foot; the five other tabs show the shared block.
6. Install a sound mod from Skins: the toast offers "Open Sounds" and lands there; a stored `wtftd.modsTab` of `"skins"` still opens Skins, an empty one opens WT Live.

- [ ] **Step 11: Commit**

```bash
git add web/index.html web/mods.js web/wtlive.js web/share.js web/app.js web/app.css web/locales/en.json web/locales/fr.json tests/test_places.py
git commit -m "UI D: Mods and the window drop"
```

---

### Task 15: Words in 11 locales

**Goal:** Every key added or changed by Tasks 1-14 exists in all 11 locales with the same placeholders and a fresh translation; French says "vous" everywhere; no long dash in any locale; texts that point by position, name an old place or write a path with an arrow are rewritten; from here every key check runs over the 11 locales.

**Design:** foundation 5.1-5.4, 6.7 step 7; every place's words section (try-vehicle-prepare 8, try-map-launch 6.5, library 9, in-battle 9, my-game 9, mods 6, shell-settings 13); decisions builder answers 5; inventory I586, I594, I596 and the Coupling lists.

**Inventory:** I586, I594, I596.

**Files:**
- Modify `web/locales/de.json`, `ru.json`, `pl.json`, `es.json`, `pt.json`, `it.json`, `cs.json`, `zh.json`, `ja.json` (every key of Tasks 1-14).
- Modify `web/locales/fr.json` (the "vous" pass of the keys no place task rewrote) and `web/locales/en.json` (texts the Register tests still flag).
- Modify the `web/*.js` caller of any key that Step 7 gives a `{where}` (it passes `where(...)`).
- Test: `tests/test_places.py` (`DONE = LANGS`, class `Register`).

**Interfaces:**
- Consumes: `where(page)` and `where('settings:<sec>')` (Tasks 3-4); every key of Tasks 1-14; `TU`, `TU_IMP` (Task 13).
- Produces: `DONE = LANGS` in `tests/test_places.py`, so every `keys_ok` check of Tasks 2-14 now covers the 11 locales.

**Review focus:** none of the skeleton's five items is assigned to this task.

- [ ] **Step 1: Write the failing tests**

In `tests/test_places.py`, `DONE = ("en", "fr")` becomes `DONE = LANGS`, and:

```python
class Register(unittest.TestCase):
    LEFT_UNUSED = {"vehicle.save", "vehicle.saved", "mo.noVehicleHint", "mo.noSightHint", "mo.noHangarHint"}  # foundation 5.4, mods 6.3: kept, shown nowhere
    NOT_UI = {"mo.err.hangarPlace", "ch.shareTitle"}  # "at the top" of a .zip's folders; "{from} → {to}" is a version change, not a path
    FR_NAMES = set()  # a French value that is a name, not a "tu" (none today)
    POSITION = ("the button above", "the bottom bar", "at the top", "side panel", "its panel")
    OLD_PLACES = ("My vehicles", "bottom bar", "Data button", "Weapons tab", "the WT Live tab", "vehicle panel", "in Vehicles", "disk icon")

    def texts(self, lang):
        return {k: v for k, v in words(lang).items() if isinstance(v, str)}  # _meta is a block

    def en_hits(self, test):
        return sorted(k for k, v in self.texts("en").items() if k not in self.LEFT_UNUSED | self.NOT_UI and test(v))

    def test_every_english_key_in_every_locale(self):
        en = self.texts("en")
        for lang in LANGS:
            self.assertEqual(sorted(set(en) - set(self.texts(lang))), [], lang)

    def test_placeholders_match_english(self):
        en = self.texts("en")
        for lang in LANGS:
            self.assertEqual([k for k, v in self.texts(lang).items() if k in en and marks(v) != marks(en[k])], [], lang)

    def test_no_long_dash_in_any_locale(self):
        for lang in LANGS:
            self.assertEqual([k for k, v in self.texts(lang).items() if any(c in v for c in LONG)], [], lang)

    def test_french_says_vous(self):
        self.assertEqual([k for k, v in self.texts("fr").items() if k not in self.FR_NAMES and (TU.search(v) or TU_IMP.search(v))], [])

    def test_no_text_points_by_position(self):
        self.assertEqual(self.en_hits(lambda v: any(p in v.lower() for p in self.POSITION)), [])

    def test_no_text_names_an_old_place(self):
        self.assertEqual(self.en_hits(lambda v: any(p in v for p in self.OLD_PLACES)), [])

    def test_paths_use_greater_than(self):  # foundation 5.3: "Test drive > Prepare > Loadout"
        self.assertEqual(self.en_hits(lambda v: "→" in v), [])
```

- [ ] **Step 2: Run them and see them fail**

Run: `python -m unittest tests.test_places -v`
Expected: every `keys_ok` test of Tasks 2-14 now fails on its first key missing in `de` (or another of the 9) or on a long dash there; `Register` fails on missing keys, on long dashes (26 keys at 896c77e, `search.placeholder` and `settings.cdkHint` among them), on French "tu" outside the place tasks' groups (`status.src.game`, `uninstall.userHint`, `editor.auto.followHint`, `ov.hudHint` and the rest), and on English leftovers (arrows in `sight.hint`, `settings.howtoText`, `toast.generatedHint`; any key a place task did not rewrite).

- [ ] **Step 3: List the work (a scratchpad script, not committed)**

```bash
python - <<'EOF'
import json, subprocess
L = "en fr de ru pl es pt it cs zh ja".split()
load = lambda b: {k: v for k, v in json.loads(b).items() if isinstance(v, str)}
cur = {l: load(open(f"web/locales/{l}.json", encoding="utf-8").read()) for l in L}
old = {l: load(subprocess.check_output(["git", "show", f"896c77e:web/locales/{l}.json"])) for l in L}
changed = [k for k, v in cur["en"].items() if old["en"].get(k) != v]
for l in L[1:]:
    todo = [k for k in changed if cur[l].get(k) in (None, old[l].get(k))]
    print(l, len(todo), " ".join(todo))
EOF
```
Expected: per locale, the keys Tasks 1-14 added or changed in English whose translation is missing or still the 896c77e one (fr: only keys whose French was right already, such as "Mods").

- [ ] **Step 4: Translate (de ru pl es pt it cs zh ja)**

Every key the Step 3 script prints, written fresh from the new English (and French, for the meaning), same `{placeholders}`, no long dash, `{where}` texts as full sentences that read with a "Place > Tab" path. Register (decisions builder answer 5: each locale's majority, counted on 896c77e): de "du", ru "вы", pl "ty", es "tú", pt "você", it "tu", cs "ty" (50 against 37), zh "你", ja です/ます. Untouched strings stay as they are. Game names follow each locale's existing words for them (`nav.*`, `place.*` already chosen by the earlier tasks in en and fr: "Test drive" stays English in every locale, as in French).

- [ ] **Step 5: Long dashes, every locale (mechanical, then reread)**

```bash
python - <<'EOF'
import re, pathlib
for p in sorted(pathlib.Path("web/locales").glob("*.json")):
    s = p.read_text(encoding="utf-8")
    n = len(re.findall("[\u2013\u2014]", s))
    if n:
        p.write_text(re.sub("[ \u00a0]*[\u2013\u2014]+[ \u00a0]*", " - ", s), encoding="utf-8", newline="")
        print(p.name, n)
EOF
```
Then reread each changed value (`git diff -U0 web/locales`): a range reads "a - b", a pause reads " - " or ":" where the English has ":"; JSON formatting and key order are unchanged (raw text replace).

- [ ] **Step 6: French "vous" pass (`web/locales/fr.json`)**

Rewrite every key `test_french_says_vous` names: tu/toi/ton/ta/tes -> vous/votre/vos, "toi-même" -> "vous-même", imperatives in "-ez" ("Choisis" -> "Choisissez", "Ferme-le" -> "Fermez-le", "Garde" -> "Gardez"); meaning, placeholders and the words the tests read unchanged (test_best_page's `bv.*` checks, test_alarms' `overlay.*`); "paramètres" lower case inside a sentence. A value that is a name goes into `Register.FR_NAMES` with a comment saying why.

- [ ] **Step 7: Texts that point by position, name an old place or write an arrow path**

For each key `test_no_text_points_by_position`, `test_no_text_names_an_old_place` or `test_paths_use_greater_than` names: the text comes from the design document that names the key (`grep -rn "<key>" docs/superpowers/specs/2026-11-18-ui-redesign-d`), in en and the 10 other locales; where no design names it, a game menu path takes " > " (`sight.hint`, `settings.howtoText`, `toast.generatedHint` in every locale) and a WTFTD place is named through `{where}` filled by `where(page)` or `where('settings:<sec>')` at its caller in `web/*.js` (same commit). A key the design leaves unused goes into `Register.LEFT_UNUSED` citing the design line, never deleted (foundation 5.3).

- [ ] **Step 8: Run the tests and see them pass**

Run: `python -m unittest tests.test_places tests.test_best_page tests.test_compare tests.test_challenges tests.test_patches tests.test_alarms -v`
Expected: all pass.
Run: `python -m unittest discover -s tests -t .`
Expected: OK. Run the Step 3 script again: each line lists only keys whose translation reads the same as before (checked by eye, one by one).

- [ ] **Step 9: Manual check M15 (Languages), Edge app window on the scratchpad copy**

Switch the app to each of the 11 languages (Settings > General) and look at Vehicles, Prepare, Launch, Settings (every section open), My hangar, Mods > Sights (its help names "Test drive > Prepare > Ammunition > Custom sight" in that language) and Mods > Mod vehicles: no raw key, no "{where}" or other brace left, no long dash, French in "vous".

- [ ] **Step 10: Commit**

```bash
git add web/locales/*.json web/*.js tests/test_places.py
git commit -m "UI D: words in 11 locales, French vous"
```

---

### Task 16: Undo where WTFTD can put it back (destructive rule, part 1)

**Goal:** Every delete or reset of something WTFTD saves whole happens at once with a 10 s Undo toast (`action.deleted` / `action.undo`), the Owned mark included; the superseded keys and hooks are gone from `web/`.
**Design:** foundation 4.15 (Undo half), 5.4, 6.6 item 3 (superseded half), 6.7 step 8; library 1.4, 8.3 (`takeOut`, delayed clean-up), 8.4 (My weapons delete, discard Undo), 8.9 item 2; in-battle 2.4 and 2.5 (delete names), 2.9 (`ovUndoable`), 11.3 (`#flViewDelete`); my-game 3.2, 3.3, 3.4, 12.2 (lineup, goal, Not mine, marks); try-vehicle-prepare 1.4 (owned check), 7.2 (loadout delete, `reset-mods`), 8 (keys); review 9.
**Inventory:** I074, I096, I119, I140, I182, I270, I311-I320, I326-I329, I342, I363-I375, I408-I456 (overlay deletes and Reset), I465-I470 (saved chart views).
**Review Focus:** none of the plan's five lines is assigned to this task.

**Files:**
- Modify: `web/library.js` (new `takeOut`; `onSetupListClick` `data-vdel`; `onMyMapsClick` `data-mdel`; `onMissionListClick` `data-cdel`; the two delayed `forgetImported` calls with their `shortcut:` comment)
- Modify: `web/myweapons.js` (`openWeaponEditor` records `MW.edit.was`; the `#myWeaponList` click `data-mwdel`; a `close` listener on `#dlgWeaponEdit` in `bindMyWeapons`)
- Modify: `web/maps.js` (the map panel's `data-mvdel` branch, today's maps.js:535-546)
- Modify: `web/loadout.js` (`loadoutBar('delete')`, today's loadout.js:116-125; the `loadout.replaced` toast in `loadoutRowClick`, today's 339)
- Modify: `web/overlay.js` (new `ovUndoable`; line delete `ovdel`, alarm delete `ordel`, block delete `obdel` in the view click handler; `#ovProfileDelete` and `#ovReset` listeners in `bindOverlay`)
- Modify: `web/flight.js` (`#flViewDelete` listener in `bindFlight`)
- Modify: `web/hangar.js` (`hgMarkMany`; new `hgMarkOne`; `onHangarClick` branches `hgno`, `hgdel`, `hggoalrm`)
- Modify: `web/app.js` (`onTreeClick` and the `#grid` click in `bindUI`: `hgToggle(own.dataset.own)` -> `hgMarkOne(own.dataset.own)`)
- Modify (only where `Superseded.test_superseded_keys_and_hooks_unused` names a hit left by Tasks 8-14): `web/wtlive.js`, `web/editor.js`, `web/app.js`, `web/index.html`
- Modify: `web/locales/*.json` (all 11: the keys of `UNDO_TEXTS` below)
- Test: `tests/test_places.py` (classes `UndoRule`, `Superseded`, `UndoSites`; helper `calls`; constants `TAKE_OUT`, `SUPERSEDED`, `UNDO_TEXTS`)

**Interfaces:**
- Consumes: `toast({ title, sub, ms, actions })` drawn in the topmost dialog (Task 2); `promptText`, `dlg.close('ok')` on the weapon editor's save and `returnValue = ''` at its open (Task 2); `action.deleted`, `action.undo` (Task 3); `persistSetups`, `persistVariants`, `persistCombos`, `persistMyWeapons`, `persistLoadouts`, `api('overlay', ...)`, `hgSet`, `hgSave`, `hgRender`, `forgetImported`, `renderMapDialog`, `renderPickbar`; `ov.blockN` (exists), `mods.resetDone` (Task 8).
- Produces: `takeOut(get, item) -> () => void` (library.js, body fixed by library 8.3); `ovUndoable(title, sub) -> () => void` (overlay.js, body fixed by in-battle 2.9). Added by this part: `hgMarkOne(id) -> void` (hangar.js, the card and tree owned check with its Undo); `MW.edit.was: string` (myweapons.js, `JSON.stringify([weMod(), MW.edit.name])` at open); test helper `calls(src, name) -> list[str]` and constants `SUPERSEDED`, `UNDO_TEXTS` in `tests/test_places.py`.

- [ ] **Step 1: Write the failing tests**

Append to `tests/test_places.py` (it already has `WEB`, `read`, `LANGS`, `DONE`, `words`, `keys_ok`, `node`, and imports `json`, `re`, `shutil`, `unittest`):

```python
TAKE_OUT = r"""
const fs = require('fs'), vm = require('vm');
globalThis.S = {}; globalThis.store = { get: (k, d) => d, set() {} }; globalThis.t = k => k; globalThis.$ = () => null;
vm.runInThisContext(fs.readFileSync(process.argv[1], 'utf8'));
{  // a block: no name of this script may clash with a top-level one of library.js
  const take = vm.runInThisContext('takeOut'), out = {};
  let a = ['x', 'y', 'z']; const back = take(() => a, 'y'); out.removed = [...a]; back(); out.back = a;
  let l = ['x', 'y', 'z']; const back2 = take(() => l, 'y'); l = ['x', 'z', 'w']; back2(); out.replaced = l;
  let d = ['x', 'y', 'z']; const back3 = take(() => d, 'y'); back3(); back3(); out.twice = d;
  console.log(JSON.stringify(out));
}
"""


@unittest.skipUnless(shutil.which("node"), "needs node")
class UndoRule(unittest.TestCase):
    """library 8.3 and 8.9 item 2: takeOut and its undo, library.js alone with S = {}."""

    @classmethod
    def setUpClass(cls):
        cls.got = json.loads(node(TAKE_OUT, WEB / "library.js"))

    def test_take_out_removes_the_item(self):
        self.assertEqual(self.got["removed"], ["x", "z"])

    def test_undo_puts_it_back_at_its_place(self):
        self.assertEqual(self.got["back"], ["x", "y", "z"])

    def test_undo_goes_into_a_replaced_list(self):
        self.assertEqual(self.got["replaced"], ["x", "y", "z", "w"])

    def test_a_second_undo_does_not_duplicate(self):
        self.assertEqual(self.got["twice"], ["x", "y", "z"])


SUPERSEDED = ("game.noFolder", "settings.open", "library.noGame", "help.how", "filters.modeEverywhere",
              "library.openTab", "mo.openTab", "data-mosettings", 'data-act="cdkSettings"', "wl.more",
              "filters.reset", "mods.reset", "ov.undo", "variant.undo", "hg.undo", "model.needGame")


def calls(src, name):
    """The text of each `name(...)` call in src, up to its matching parenthesis."""
    out = []
    for m in re.finditer(r"(?<![\w.$])" + re.escape(name) + r"\(", src):
        depth, j = 0, m.end() - 1
        while True:
            depth += {"(": 1, ")": -1}.get(src[j], 0)
            j += 1
            if not depth:
                break
        out.append(src[m.start():j])
    return out


class Superseded(unittest.TestCase):
    """foundation 4.15 and 6.6 item 3: one Undo key, 10 s each; the superseded keys and hooks are gone."""

    def test_superseded_keys_and_hooks_unused(self):
        files = {p.name: p.read_text(encoding="utf-8") for p in WEB.glob("*.js")} | {"index.html": read("index.html")}
        for key in SUPERSEDED:
            pat = re.compile(r"(?<![\w.-])" + re.escape(key) + r"(?![\w.-])")  # mods.reset, not mods.resetAll
            for name, src in files.items():
                with self.subTest(key=key, file=name):
                    self.assertIsNone(pat.search(src))

    def test_every_undo_lasts_ten_seconds(self):
        n = 0
        for p in WEB.glob("*.js"):
            for call in calls(p.read_text(encoding="utf-8"), "toast"):
                if "t('action.undo')" in call:
                    n += 1
                    with self.subTest(file=p.name, call=call[:90]):
                        self.assertIn("ms: 10000", call)
        self.assertGreaterEqual(n, 12)  # the scanner sees them: 17 Undo toasts once this task is in


UNDO_TEXTS = {  # EN, FR from library 9.1, my-game 9.2, in-battle 9, try-vehicle-prepare 8
    "myw.discarded": ("Changes not saved: {name}", "Changements non enregistrés : {name}"),
    "hg.goalRemoved": ("{v} removed from the plan", "{v} retiré du plan"),
    "hg.notMineDone": ("{v} set aside: not yours", "{v} mis de côté : pas à vous"),
    "hg.markedOne": ("{v} marked as owned", "{v} marqué comme possédé"),
    "hg.unmarkedOne": ("{v} removed from owned", "{v} retiré des possédés"),
    "mods.resetDone": ("Characteristics reset", "Caractéristiques réinitialisées"),
    "ov.resetDone": ("Overlay reset: {name}", "Overlay réinitialisé : {name}"),
    "ov.lineN": ("Line {n}", "Ligne {n}"),
    "ov.blockMoved": ("Its lines went to block 1.", "Ses lignes sont allées au bloc 1."),
}


class UndoSites(unittest.TestCase):
    def test_overlay_deletes_share_one_undo(self):
        ov = read("overlay.js")
        self.assertEqual(ov.count("function ovUndoable("), 1)
        self.assertGreaterEqual(ov.count("ovUndoable("), 6)  # the helper, line, alarm, block, overlay, Reset
        self.assertRegex(ov, r"// shortcut: [^\n]*\n(?:[^\n]*\n)?function ovUndoable\(")
        self.assertNotIn("ov.profileDeleted", ov)

    def test_imported_copy_goes_after_the_undo_window(self):
        lib = read("library.js")
        self.assertEqual(len(re.findall(r"setTimeout\(\(\) => forgetImported\([\w.]+\), 10500\)", lib)), 2)
        self.assertEqual(lib.count("forgetImported("), 3)  # its definition and the two timers
        self.assertIn("// shortcut: the copy goes when the Undo window ends", lib)

    def test_owned_check_has_its_undo(self):
        app, hg = read("app.js"), read("hangar.js")
        self.assertEqual(app.count("hgMarkOne(own.dataset.own)"), 2)  # grid and tree
        self.assertRegex(app, r"case 'own':[^\n]*hgToggle\(")  # the preview's labelled Owned stays silent
        body = re.search(r"\nfunction hgMarkOne\(.*?\n}\n", hg, re.S)[0]
        for part in ("hg.markedOne", "hg.unmarkedOne", "t('action.undo')", "ms: 10000"):
            self.assertIn(part, body)

    def test_undo_keys(self):
        keys_ok(self, ("action.deleted", "action.undo", *UNDO_TEXTS))
        for key, (en, fr) in UNDO_TEXTS.items():
            self.assertEqual((words("en")[key], words("fr")[key]), (en, fr))
```

- [ ] **Step 2: Run them and see them fail**

Run: `python -m unittest tests.test_places.UndoRule tests.test_places.Superseded tests.test_places.UndoSites -v`
Expected: `UndoRule` errors in `setUpClass` (node: `ReferenceError: takeOut is not defined`); `test_superseded_keys_and_hooks_unused` fails on `ov.undo` (overlay.js), `variant.undo` (loadout.js), `hg.undo` (hangar.js); `test_every_undo_lasts_ten_seconds` fails on `n >= 12` or on a toast without `ms: 10000`; the four `UndoSites` tests fail (`ovUndoable`, the timers, `hgMarkOne` missing; `ov.resetDone` text differs).

- [ ] **Step 3: library.js: `takeOut` and the three library deletes**

Add `takeOut` before `onSetupListClick`, copied from library 8.3:

```js
// the item out of its list; the returned function puts it back where it was (get: the live array, it can be replaced meanwhile)
function takeOut(get, item) {
  const i = get().indexOf(item);
  if (i >= 0) get().splice(i, 1);
  return () => { const l = get(); if (!l.includes(item)) l.splice(Math.min(i, l.length), 0, item); };
}
```

Each delete below becomes: `const back = takeOut(<get>, <item>);` then the save, then `toast({ title: t('action.deleted', { name }), ms: 10000, actions: [{ label: t('action.undo'), run }] })`:

| site | get, item | save (as today) | name | Undo `run` | after the toast |
|---|---|---|---|---|---|
| `onSetupListClick` `data-vdel` | `() => S.setups`, `st` | `persistSetups()` | `st.name` | `() => { back(); persistSetups(); }` | - |
| `onMyMapsClick` `data-mdel` | `() => S.variants`, `sv` | unpick as today, `await persistVariants(); renderMyMaps();` | `sv.name` | `async () => { back(); await persistVariants(); }` | `setTimeout(() => forgetImported(sv.imported), 10500);` |
| `onMissionListClick` `data-cdel` | `() => S.combos`, `cb` | `persistCombos()` | `cb.name` | `() => { back(); persistCombos(); }` | `setTimeout(() => forgetImported(cb.imported), 10500);` |

Above the first of the two timers, the comment fixed by library 8.3:
`// shortcut: the copy goes when the Undo window ends; if WTFTD closes within those 10 s, the scenario stays in Test drive > Map until that mission is imported again and deleted`
No other `forgetImported(` call is left (it already returns early when Undo brought an entry of that import back).

- [ ] **Step 4: myweapons.js: delete with Undo, discard with Undo**

- `#myWeaponList` click, the `data-mwdel` branch: `const back = takeOut(() => MW.list, cw); await persistMyWeapons(); renderMyWeapons();` then the toast of Step 3 with name `myWeaponName(cw)` and `run: async () => { back(); await persistMyWeapons(); renderMyWeapons(); }` (replaces `myw.deleted`, `ms: 3000`).
- `openWeaponEditor`: right after `MW.edit = { ... }` is built, `MW.edit.was = JSON.stringify([weMod(), MW.edit.name]);` (compared like with like: a saved weapon's `cw.mod` re-read through the rounding of `vals` could differ from `weMod()` and toast a false "not saved").
- `bindMyWeapons`: one `close` listener on `#dlgWeaponEdit`: `const ed = MW.edit; if (!ed || dlg.returnValue === 'ok' || JSON.stringify([weMod(), ed.name]) === ed.was) return;` then `toast({ title: t('myw.discarded', { name: ed.name }), ms: 10000, actions: [{ label: t('action.undo'), run: () => { MW.edit = ed; renderWeaponEditor(); dlg.showModal(); } }] })`. Task 2's capture `close` listener has already moved `#toasts` back to `body`, so the toast shows on the page.

- [ ] **Step 5: maps.js and loadout.js: the two other saved lists**

- maps.js map panel `data-mvdel`: `const back = takeOut(() => S.variants, sv)` replaces the index and `splice`; unpick, `await persistVariants(); renderMapDialog(); renderPickbar();` as today; toast name `sv.name`, `run: async () => { back(); await persistVariants(); renderMapDialog(); }`, `ms: 10000` (Task 10 already gave it `action.deleted` / `action.undo`; this step adds the helper and the 10 s).
- loadout.js `loadoutBar('delete')`: `const back = takeOut(() => S.loadouts, sl); await persistLoadouts();` then the toast with name `sl.name` (replaces `loadout.deleted`), `run: async () => { back(); await persistLoadouts(); if (S.sel) renderDrawer(); }`.
- loadout.js `loadoutRowClick`, the `loadout.replaced` toast: label `t('action.undo')` (was `variant.undo`) and `ms: 10000`; its `run` unchanged.

- [ ] **Step 6: overlay.js: `ovUndoable` and its five callers**

Add before `bindOverlay`, body fixed by in-battle 2.9, with the limit as a `shortcut:` line:

```js
// shortcut: Undo writes back the whole overlay, so an edit made within its 10 s goes too; restore only the deleted part if users lose edits that way
// the overlay as it was, put back by the toast's Undo
function ovUndoable(title, sub) {
  const before = JSON.parse(JSON.stringify(OV.cfg)), profile = OV.profile;
  return () => toast({ title, sub, ms: 10000, actions: [{ label: t('action.undo'), run: async () => { OV.profile = profile; ovRender(await api('overlay', { cfg: before, profile })); } }] });
}
```

Each caller takes `const done = ovUndoable(...)` before it changes `OV.cfg` or `OV.profile`, and calls `done()` right after its `ovSave()` (or after the successful `api` call):

| caller | title | sub |
|---|---|---|
| line delete (`'ovdel' in b.dataset`) | `t('action.deleted', { name: (lines[i].text \|\| '').trim().slice(0, 40) \|\| t('ov.lineN', { n: i + 1 }) })` | - |
| alarm delete (`'ordel' in b.dataset`) | `t('action.deleted', { name: r.limit ? t('ov.alarm.' + r.limit) : t('ov.alarmValue') })`, `r = lines[i].rules[j]` (the name `ovRuleHTML` shows) | - |
| block delete (`'obdel' in b.dataset`) | `t('action.deleted', { name: t('ov.blockN', { n: at + 1 }) })` | `t('ov.blockMoved')` |
| `#ovProfileDelete` | `t('action.deleted', { name: ovProfileName(OV.profile) })` | - |
| `#ovReset` | `t('ov.resetDone', { name: ovProfileName(OV.profile) })` | - |

The two old toasts of `#ovProfileDelete` and `#ovReset` (`ov.profileDeleted`, `ov.resetDone` without a name, `ov.undo`) go; a failed `api` call still returns through `toastErr` before `done()`.

- [ ] **Step 7: flight.js: a saved chart view**

`#flViewDelete` listener: `const views = store.get('flightViews', {}), name = $('#flView').value, view = views[name];` delete it, `store.set`, `flRenderViews()` as today, then `toast({ title: t('action.deleted', { name }), ms: 10000, actions: [{ label: t('action.undo'), run: () => { store.set('flightViews', { ...store.get('flightViews', {}), [name]: view }); flRenderViews(name); } }] })`.

- [ ] **Step 8: hangar.js and app.js: My hangar and the owned check**

- `hgMarkMany`: its toast gets `ms: 10000` (was 4000) and `label: t('action.undo')` (was `hg.undo`); `HG.toast` handling unchanged.
- New, next to `hgMarkMany` (hangar.js gets no top-level code, the node tests load it alone):

```js
// a card's or the tree's owned check: one vehicle, with its Undo (the preview's labelled Owned stays silent)
function hgMarkOne(id) {
  const on = !HG.owned.has(id);
  hgSet([id], on);
  toast({ title: t(on ? 'hg.markedOne' : 'hg.unmarkedOne', { v: I18N.unit(id) }), ms: 10000, actions: [{ label: t('action.undo'), run: () => hgSet([id], !on) }] });
}
```

- `onHangarClick` (each branch returns after its toast instead of falling through to the shared `hgSave(); hgRender();`):

| branch | change | toast title | Undo `run` |
|---|---|---|---|
| `d.hgno` | `HG.ignored.add(id); hgSave(); hgRender();` | `t('hg.notMineDone', { v: I18N.unit(id) })` | `() => { HG.ignored.delete(id); hgSave(); hgRender(); }` |
| `d.hgdel` | `const back = takeOut(() => HG.lineups, line); hgSave(); hgRender();` | `t('action.deleted', { name: line.name })` | `() => { back(); HG.line = line.id; hgSave(); hgRender(); }` |
| `d.hggoalrm` | `const back = takeOut(() => HG.goals, id); hgSave(); hgRender();` | `t('hg.goalRemoved', { v: I18N.unit(id) })` | `() => { back(); hgSave(); hgRender(); }` |

All three with `ms: 10000` and `label: t('action.undo')`. `hgSet` is not touched (test_best_page asserts its body).
- app.js `onTreeClick` and the `#grid` click in `bindUI`: `if (own) return hgMarkOne(own.dataset.own);` (was `hgToggle`). `bindDrawer` `case 'own'` keeps `hgToggle(v.id)`.
- app.js `bindDrawer` `case 'reset-mods'`: Task 8 already toasts `mods.resetDone` with `action.undo` and `ms: 10000`; `test_every_undo_lasts_ten_seconds` counts it, nothing to change.

- [ ] **Step 9: Remove what is left of the superseded keys and hooks**

Run `python -m unittest tests.test_places.Superseded -v`. For every hit it names outside Steps 3-8, use the shared piece of foundation 5.4:

| hit | replace with |
|---|---|
| `ov.undo`, `variant.undo`, `hg.undo` | `action.undo`, with `ms: 10000` on that toast |
| `wl.more` | `action.retry` |
| `filters.reset` | `action.clearFilters` |
| `mods.reset` | `action.reset` |
| `game.noFolder`, `library.noGame`, `model.needGame` | `noGameHTML()` |
| `settings.open`, `data-mosettings`, `data-act="cdkSettings"` | a `data-open-settings="<sec>"` button labelled `action.openSettings` |
| `help.how` | `settings.howto` |
| `library.openTab`, `mo.openTab` | `action.openTab` |
| `filters.modeEverywhere` | `filters.gameModeHint` |

The old keys stay in the locales (foundation 5.3: never prune).

- [ ] **Step 10: Words in the 11 locales**

In `web/locales/en.json` and `fr.json` set every key of `UNDO_TEXTS` to its EN and FR text (all new here except `mods.resetDone`, which Task 8 added with the same text). `ov.resetDone` changes text and gains `{name}`: set it in all 11 locales at once. In de, ru, pl, es, pt, it, cs, zh, ja: each key of `UNDO_TEXTS` translated from EN with the same placeholders, in that file's own register (decisions builder answer 5), no long dash.

- [ ] **Step 11: Run the tests and see them pass**

Run: `python -m unittest tests.test_places.UndoRule tests.test_places.Superseded tests.test_places.UndoSites -v`
Expected: all pass.
Run: `python -m unittest discover -s tests -t .`
Expected: all green (test_alarms still finds `ov.removeAlarm` and every key it lists; test_best_page's `hgSet` body unchanged).

- [ ] **Step 12: Manual check M16 (Undo), in the scratchpad copy**

In the scratchpad copy (Global Constraints). In the Edge app window: delete, then press Undo within 10 s, on a setup (My setups), a map (My maps, and the Map step's panel), a saved mission, a My weapon, a lineup, a research goal, a "Not mine" vehicle, a whole-rank cell of the owned table, an overlay line, an alarm, a text block (its lines come back to it), an overlay, My overlay's Reset, a saved chart view, a saved loadout, Reset all characteristics, the owned check on a card and in the tree: each comes back where it was, and each toast stays about 10 s. In the weapon editor change a value, close with Esc: "Changes not saved: {name}"; Undo reopens the editor with the change. Import a War Thunder mission on My missions, delete its saved mission and its map, wait 11 s: its map leaves the Map step; do it again and press Undo: the map stays.

- [ ] **Step 13: Commit**

```bash
git add web tests/test_places.py
git commit -m "UI D: Undo for every delete WTFTD can put back"
```

---

### Task 17: Arming and the icon pass (destructive rule, part 2)

**Goal:** Every delete of files WTFTD cannot restore arms on the shared helper (created missions, bulk, flight logs, bench runs, the datamine copy), every icon-only button outside foundation 4.4's six cases gets its word, and the new `edit` and `import` icons replace the sliders and share icons where 4.4 says.
**Design:** foundation 4.4 (rules, icon table), 4.15 (arming half), 6.7 step 8; library 1.4, 8.3 (`armed('mission:' + file)`, `'bulk:missions'`), 8.9 item 4 (`S.missionArm`); in-battle 11.3 (`#flDelete`), 11.5 (bench runs); my-game 7, 12.2 (`armed('ch:dev', { render: chDev })`); shell-settings 12.4 item 11; review 21, 22, 23.
**Inventory:** I098, I099, I320, I333-I335, I389, I470, I489, I558, I563, I567, and every button of I001-I598 that was icon-only.
**Review Focus:** line 2 (arming across a re-render) is pinned by Task 4's `ArmedHelper` tests; this task binds every new armed list through `disarmOnLeave` and pins that with `ArmingAndIcons.test_lists_disarm_through_the_helper`.

**Files:**
- Modify: `web/library.js` (`renderGameMissions`, `onMissionPick`, `onMissionListClick` at today's 204-268; `bindLibrary`; `S.missionArm` removed)
- Modify: `web/flight.js` (new `flDeleteLabel`; `flSource`; `#flDelete` listener; `bindFlight`)
- Modify: `web/bench.js` (`bnRenderResults` row delete; `#bnTable` click; `bindBench`)
- Modify: `web/changes.js` (`chDev` built line; `bindChanges`)
- Modify: `web/index.html` (sprite symbols `i-edit`, `i-import` after `i-eye`; the four Import buttons and `#dlgImport`'s head on `#i-import`; `#dlgWeaponEdit`'s head on `#i-edit`; `data-i18n-title` on any `.icon-btn` still without it, e.g. `#wpClose` with `action.close`)
- Modify: `web/overlay.js`, `web/hangar.js` (the move glyphs as `icon('chev', 'ic-sm')`)
- Modify (icon swaps and words the tests below still name after Tasks 8-14): `web/loadout.js` (Custom row `edit`), `web/maps.js` (`data-mvren` `edit`; the map settings head loses its sliders icon), `web/myweapons.js` (Edit, Make my version `edit`), `web/weapons.js` (`data-armod` `edit`), `web/editor.js` (Edit loadout `edit` at today's 1119 and 1569), `web/app.js` (View .blk `eye`), `web/best.js`, `web/challenges.js`, `web/hangar.js`, `web/library.js` (Create mission `file`, not `play`)
- Modify: `web/app.css` (`.ov-move` chevron rotation)
- Test: `tests/test_places.py` (class `ArmingAndIcons`; constants `ARMED_KEYS`, `ICON_ONLY_OK`, `CREATE_HOOKS`)
- No locale change: every word used exists (`action.armDelete`, `action.delete`, `library.deletePicked`, `library.pickAll`, `action.close`).

**Interfaces:**
- Consumes: `armed(key, { ms = 4000, render } = {}) -> boolean`, `isArmed(key) -> boolean`, `disarm() -> void`, `disarmOnLeave(list) -> void` (Task 4); `action.armDelete`, `action.delete`, `action.rename` (Task 3); `library.deletePicked`, `library.pickAll` (Task 11, all 11 locales by Task 15); `icon(id, cls)` (app.js).
- Produces: `flDeleteLabel() -> void`; arming keys `mission:<file>`, `bulk:missions`, `fllog:<log>`, `bnrun:<id>`, `ch:dev`; icons `#i-edit`, `#i-import`. Added by this part: test constants `ARMED_KEYS`, `ICON_ONLY_OK`, `CREATE_HOOKS` in `tests/test_places.py`.

- [ ] **Step 1: Write the failing tests**

Append to `tests/test_places.py`:

```python
ARMED_KEYS = {"library.js": ("mission:", "bulk:missions"), "flight.js": ("fllog:",), "bench.js": ("bnrun:",), "changes.js": ("ch:dev",)}
ICON_ONLY_OK = {  # foundation 4.4: the hook of each icon-only button web/*.js may print, and its case
    "data-tclose": 1, 'data-act="close"': 1, 'data-act="hide"': 1, "data-lclose": 1,
    "data-ovdel": 4, "data-ordel": 4, "data-ocdel": 4, "data-ovmove": 4, "data-hgmove": 4,
    "data-fchip": 5, "data-ctrm": 5, "data-arcmprm": 5,  # the x inside a filter or comparison chip
    'data-edact="routeBack"': 6, 'data-edact="routeClear"': 6,
}
CREATE_HOOKS = ("action.generate", "action.createAgain", "cg.again", "hg.test", "pick.select", "data-pk-go",
                "data-cggo", "data-ccreate", "data-hgtest", "data-bvtest", "data-cgagain")
ICON_BTN = re.compile(r"<(?:button|a)\b[^>]*\bclass=\"[^\"]*\bicon-btn\b[^>]*>")


class ArmingAndIcons(unittest.TestCase):
    def scripts(self):
        return {p.name: p.read_text(encoding="utf-8") for p in WEB.glob("*.js")}

    def test_one_arming_helper(self):
        files = self.scripts() | {"index.html": read("index.html")}
        for pat in (r"S\.missionArm", r"MO\.arm\b", r"armTimer", r"function arm\(", r"data-un-close"):
            for name, src in files.items():
                with self.subTest(pat=pat, file=name):
                    self.assertNotRegex(src, pat)

    def test_every_file_delete_arms(self):
        for name, keys in ARMED_KEYS.items():
            src = read(name)
            for key in keys:
                with self.subTest(file=name, key=key):
                    self.assertRegex(src, r"(?<![\w.])armed\('" + re.escape(key))
                    self.assertIn("isArmed('" + key, src)

    def test_lists_disarm_through_the_helper(self):  # Review Focus 2 at the call sites
        for name in ARMED_KEYS:
            src = read(name)
            with self.subTest(file=name):
                self.assertIn("disarmOnLeave(", src)
                self.assertNotIn("'focusout'", src)

    def test_solid_red_means_armed(self):  # review 23: solid red is the armed click only
        for name, src in self.scripts().items():
            if "btn-danger-solid" in src:
                with self.subTest(file=name):
                    self.assertIn("isArmed(", src)
        self.assertNotIn("btn-danger-solid", re.search(r"\nfunction flState\(.*?\n}\n", read("flight.js"), re.S)[0])

    def test_every_icon_only_button_is_named(self):
        for tag in ICON_BTN.findall(read("index.html")):
            with self.subTest(tag=tag[:100]):
                self.assertIn("data-i18n-title=", tag)

    def test_icon_only_buttons_in_scripts_are_allowed(self):
        for name, src in self.scripts().items():
            for tag in ICON_BTN.findall(src):
                with self.subTest(file=name, tag=tag[:100]):
                    self.assertTrue(any(h in tag for h in ICON_ONLY_OK))
                    self.assertIn("title=", tag)

    def test_new_icons_exist(self):
        html = read("index.html")
        for sym in ("i-edit", "i-import"):
            self.assertEqual(html.count(f'id="{sym}"'), 1)

    def test_import_shows_the_import_icon(self):
        html = read("index.html")
        buttons = re.findall(r'<button[^>]*id="btnImport\w*".*?</button>', html, re.S)
        self.assertEqual(len(buttons), 4)  # My setups, My maps, My missions, Challenges
        for b in buttons:
            self.assertIn('href="#i-import"', b)
        self.assertIn('href="#i-import"', re.search(r'id="dlgImport".*?</h3>', html, re.S)[0])

    def test_sliders_only_means_compare(self):
        for name, src in self.scripts().items():
            for line in src.splitlines():
                if "'sliders'" in line:
                    with self.subTest(file=name, line=line.strip()[:90]):
                        self.assertIn("compare", line.lower())
        for line in read("index.html").splitlines():
            if 'href="#i-sliders"' in line:
                with self.subTest(line=line.strip()[:90]):
                    self.assertIn("compare", line.lower())

    def test_play_only_opens_the_game(self):
        for name, src in self.scripts().items():
            for line in src.splitlines():
                if "icon('play'" in line:
                    with self.subTest(file=name, line=line.strip()[:90]):
                        self.assertEqual([h for h in CREATE_HOOKS if h in line], [])
                if 'data-act="preview"' in line:
                    with self.subTest(file=name, line=line.strip()[:90]):
                        self.assertNotIn("icon('file'", line)
        self.assertIn('href="#i-file"', re.search(r'<button[^>]*id="bnCreate".*?</button>', read("index.html"), re.S)[0])

    def test_no_triangle_glyphs(self):
        for name in ("overlay.js", "hangar.js"):
            src = read(name)
            with self.subTest(file=name):
                self.assertNotIn("\u25b2", src)
                self.assertNotIn("\u25bc", src)
        self.assertRegex(read("app.css"), r"\.ov-move button:first-child \.ic-sm \{ transform: rotate\(-90deg\); \}")

    def test_arming_keys(self):
        keys_ok(self, ("action.armDelete", "action.delete", "library.deletePicked", "library.pickAll"))
```

- [ ] **Step 2: Run them and see them fail**

Run: `python -m unittest tests.test_places.ArmingAndIcons -v`
Expected failures: `test_one_arming_helper` (`S.missionArm` in library.js), `test_every_file_delete_arms` and `test_lists_disarm_through_the_helper` (the four files), `test_new_icons_exist` (count 0), `test_import_shows_the_import_icon` (`#i-share`), `test_sliders_only_means_compare` (`#dlgWeaponEdit` head, editor.js, loadout.js), `test_no_triangle_glyphs` (CSS rule missing), and whatever icon-only buttons and `play` icons Tasks 8-14 left. `test_arming_keys` passes.

- [ ] **Step 3: library.js: created missions on `armed()`**

- `renderGameMissions`: per row, `const on = isArmed('mission:' + m.file)`; the delete is `<button class="btn btn-sm ${on ? 'btn-danger-solid' : 'btn-danger'}" data-delm="${esc(m.file)}">${icon('trash', 'ic-sm')}<span>${esc(t(on ? 'action.armDelete' : 'action.delete'))}</span></button>`. Bulk bar: select-all label `library.pickAll` (was `cat.all`); `const bulk = isArmed('bulk:missions')`; label `bulk ? t('action.armDelete') + ' ' + I18N.num(pick.size) : pick.size ? t('library.deletePicked', { n: I18N.num(pick.size) }) : t('action.delete')`; class `btn btn-sm` + `btn-danger-solid` when `bulk`, else `btn-danger`; `disabled` with nothing picked (as today).
- `onMissionPick`: `S.missionArm = false;` becomes `disarm();` (the count changed).
- `onMissionListClick`: bulk branch starts `if (!armed('bulk:missions', { render: renderGameMissions })) return;` (replaces the two `S.missionArm` lines); the `data-delm` branch starts `if (!armed('mission:' + b.dataset.delm, { render: renderGameMissions })) return;` before its `api('delete-mission', ...)`.
- `bindLibrary`: `disarmOnLeave($('#missionList'));`.

- [ ] **Step 4: flight.js: the saved log**

- New, after `flSource`: `function flDeleteLabel() -> void`: `const on = isArmed('fllog:' + FL.log);` sets `$('#flDelete span').textContent` to `t(on ? 'action.armDelete' : 'action.delete')` and toggles `btn-danger-solid` (on) and `btn-danger` (off) on `#flDelete`.
- `flSource(name)`: first line `disarm();`; after its `#flDelete` hidden toggle, `flDeleteLabel();` (a confirmed delete clears the key without a redraw, so the next log must not show a stale label).
- `#flDelete` listener: first line `if (!armed('fllog:' + FL.log, { render: flDeleteLabel })) return;`.
- `bindFlight`: `disarmOnLeave($('#flDelete').closest('.fl-bar'));`.

- [ ] **Step 5: bench.js: a run**

- `bnRenderResults`, the row's delete: `const on = isArmed('bnrun:' + r.id)`; `<button class="btn btn-sm ${on ? 'btn-danger-solid' : 'btn-danger'}" data-bndel="${esc(r.id)}">${icon('trash', 'ic-sm')}<span>${esc(t(on ? 'action.armDelete' : 'action.delete'))}</span></button>`.
- `#bnTable` click: inside `if (del)`, first line `if (!armed('bnrun:' + del, { render: bnRenderResults })) return;` before the existing `bench-delete` call. The poll redraws through `bnRenderResults`, which reads `isArmed`, so the label survives it.
- `bindBench`: `disarmOnLeave($('#bnTable'));`.

- [ ] **Step 6: changes.js: the datamine copy**

- `chDev`, the built line: `ch.devRemove` becomes `<button class="btn btn-sm ${isArmed('ch:dev') ? 'btn-danger-solid' : 'btn-danger'}" data-dev="dev-remove">${icon('trash', 'ic-sm')}<span>${esc(t(isArmed('ch:dev') ? 'action.armDelete' : 'action.delete'))}</span></button>`.
- `bindChanges`, the `#chDev` click: before `b.disabled = true;`, `if (b.dataset.dev === 'dev-remove' && !armed('ch:dev', { render: chDev })) return;`.
- `bindChanges`: `disarmOnLeave($('#chDev'));`.

- [ ] **Step 7: index.html: two new icons and their first uses**

After `<symbol id="i-eye" ...>` (skip a symbol an earlier task already added; `test_new_icons_exist` wants each id once):

```html
    <symbol id="i-edit" viewBox="0 0 24 24"><path d="M4 20l1.2-4.6L15.5 5.1a2.1 2.1 0 0 1 3 0l.4.4a2.1 2.1 0 0 1 0 3L8.6 18.8z"/><path d="M13.5 7.1l3.4 3.4"/></symbol>
    <symbol id="i-import" viewBox="0 0 24 24"><path d="M12 3.5v11M7.5 10l4.5 4.5 4.5-4.5"/><path d="M4.5 14.5v4a2 2 0 0 0 2 2h11a2 2 0 0 0 2-2v-4"/></symbol>
```

`#btnImport`, `#btnImportMaps`, `#btnImportMissions`, `#btnImportChallenges` and the `#dlgImport` head: `#i-share` -> `#i-import`. `#dlgWeaponEdit` head: `#i-sliders` -> `#i-edit`. Every `.icon-btn` that `test_every_icon_only_button_is_named` names gets its `data-i18n-title` (a dialog or picker X: `action.close`).

- [ ] **Step 8: The icon swaps and words the tests still name**

Fix each line the failing tests name, by these rules (foundation 4.4):
- `sliders` stays only on Compare. Edit, Rename, Make my version, Edit loadout and the loadout's Custom row take `edit` (`icon('edit', 'ic-sm')`, editor.js's menu item `icon: 'edit'`); a fold head (the map settings card) takes no icon.
- `play` stays only on Open War Thunder (`action.launch`). Create mission and Create again take `file`; View .blk takes `eye`.
- An icon-only button outside `ICON_ONLY_OK` becomes `.btn.btn-sm` (+ `.btn-ghost` or `.btn-danger` by its kind) with its icon and `<span>` word from foundation 5.4 (`action.delete`, `action.remove`, `action.rename`, `action.reset`, `share.button`); a hook a 4.4 case really covers goes into `ICON_ONLY_OK` with that case number, nothing else does.
- overlay.js and hangar.js: the two `.ov-move` buttons print `${icon('chev', 'ic-sm')}` instead of the triangle glyphs (tooltips `ov.up`, `ov.down` kept). app.css, next to the `.ov-move` rules: `.ov-move button:first-child .ic-sm { transform: rotate(-90deg); }` and `.ov-move button:last-child .ic-sm { transform: rotate(90deg); }`.

- [ ] **Step 9: Run the tests and see them pass**

Run: `python -m unittest tests.test_places.ArmingAndIcons -v`
Expected: all pass.
Run: `python -m unittest discover -s tests -t .`
Expected: all green (test_alarms: overlay.js still holds every hook it lists; test_best_page and test_hangar unchanged).

- [ ] **Step 10: Manual check M17 (Arming), in the scratchpad copy (Global Constraints)**

Confirm a delete only on a created mission, a flight log and a bench run this session made; What changed's datamine copy sits in the real `.cache` (junction): arm it and let it disarm, never confirm it. For a created mission, the bulk delete (pick 3), a flight log, a Test bench run, What changed's datamine copy: the first click reads "Click again to delete" in solid red (bulk: "Click again to delete 3"); it comes back after 4 s, when Tab or a click leaves the list, and on a page change; the second click deletes (except the datamine copy, above). With a mission row armed, wait for the 5 s ping, and with a bench run armed during a running test, wait for a poll: the label stays. Flight data recording: "Stop recording" is red text with the dot, never solid. Look at My setups, My maps, My missions and Challenges' Import (tray icon), My weapons' Edit and the Weapon catalogue's Make my version (pencil), My overlay's lines and the research plan (chevrons up and down), the map editor's Edit loadout (pencil); hover every remaining icon-only button: each names itself.

- [ ] **Step 11: Commit**

```bash
git add web tests/test_places.py
git commit -m "UI D: arming everywhere and worded buttons"
```

---

### Task 18: Inventory pass

**Goal:** Walk the inventory (I001-I598) and check each item in the running app or by a named test, record how and the result, fix what fails in the task's own commit, and hand the game-only checks to `docs/ingame-checklist.md`; then the owner's second checkpoint.
**Design:** entry document 6 (Safety); foundation 6.6 (manual checks), 6.7 step 9; decisions builder answers 2 and 7; the coverage tables (try-map-launch 7, in-battle 13.1, mods 11, orphans) and each place document's claims.
**Inventory:** I001-I598.
**Review Focus:** none of the plan's five lines is assigned to this task; the walk re-runs M2, M4, M7 and M8, which cover lines 4, 2, 1, 3 and 5.

**Files:**
- Create: `docs/superpowers/plans/2026-11-18-ui-redesign-d-inventory-pass.md` (the pass record)
- Modify: `docs/ingame-checklist.md` (any game-only item the walk finds, beside the items Tasks 10 and 12 added)
- Modify: any `web/` file a failed item needs (the smallest change, with a static or node test when one can reach it)
- Test: `tests/test_places.py` (class `Coverage`; constants `ROOT`, `INVENTORY`, `RECORD`, `ROW`, `HOW`; `import importlib`)

**Interfaces:**
- Consumes: every task above; the manual checks M1-M17; the test names of Tasks 1-17.
- Produces: the pass record, a Markdown table `| id | name | home | checked by | result |` with one row per inventory id: `home` = the item's place in D written as `where()` writes it ("Test drive > Vehicle > sidebar", "My library > My setups", "Shell > Settings > Game"); `checked by` = `test <module>.<Class>.<method>`, `manual M<n>` (n 1-18) or `code (macOS)`, optionally followed by ` + code (macOS)` or ` + ingame-checklist`; `result` = `ok` or `fixed` then a few words (what was wrong and the fix). The `name` column is added by this part (the owner reads the record at the checkpoint).

- [ ] **Step 1: Write the failing tests**

Add `import importlib` to the imports of `tests/test_places.py`, then append:

```python
ROOT = WEB.parent
INVENTORY = ROOT / "docs/superpowers/specs/2026-11-18-ui-redesign-d/inventory.md"
RECORD = ROOT / "docs/superpowers/plans/2026-11-18-ui-redesign-d-inventory-pass.md"
ROW = re.compile(r"^\| (I\d{3}) \| ([^|]+?) \| ([^|]+?) \| ([^|]+?) \| ([^|]+?) \|$", re.M)
HOW = re.compile(r"(?:test \w+\.\w+\.\w+|manual M(?:[1-9]|1[0-8])|code \(macOS\))(?: \+ (?:code \(macOS\)|ingame-checklist))*")


class Coverage(unittest.TestCase):
    """entry document 6 and foundation 6.7 step 9: every inventory item checked, how, and the result."""

    @classmethod
    def setUpClass(cls):
        cls.ids = re.findall(r"^\| (I\d{3}) \|", INVENTORY.read_text(encoding="utf-8"), re.M)
        cls.rows = ROW.findall(RECORD.read_text(encoding="utf-8"))

    def test_every_inventory_item_is_checked(self):
        self.assertEqual(len(self.ids), 598)
        self.assertEqual(sorted(r[0] for r in self.rows), sorted(self.ids))  # each once, none extra
        for id_, _name, _home, how, result in self.rows:
            with self.subTest(id=id_):
                self.assertTrue(HOW.fullmatch(how), how)
                self.assertIn(result.split()[0], ("ok", "fixed"))

    def test_every_named_test_exists(self):
        for id_, _name, _home, how, _result in self.rows:
            m = re.match(r"test (\w+)\.(\w+)\.(\w+)", how)
            if m:
                with self.subTest(id=id_, test=m[0]):
                    case = getattr(importlib.import_module("tests." + m[1]), m[2], None)
                    self.assertTrue(callable(getattr(case, m[3], None)))

    def test_game_only_items_are_on_the_checklist(self):  # try-map-launch 8.1 (Task 10), in-battle Q5 (Task 12)
        text = (ROOT / "docs/ingame-checklist.md").read_text(encoding="utf-8")
        for phrase in ("Map not installed", "without a restart", "right drag", "Draw the overlay over the game"):
            self.assertIn(phrase, text)
```

- [ ] **Step 2: Run them and see them fail**

Run: `python -m unittest tests.test_places.Coverage -v`
Expected: errors in `setUpClass`: `FileNotFoundError` for `2026-11-18-ui-redesign-d-inventory-pass.md`.

- [ ] **Step 3: Write the record's frame**

Run this once from the experimental folder (a scratch script in the session's scratchpad, not committed); it writes one row per inventory id with its name (a `|` in a name becomes `/`):

```python
import pathlib, re
inv = pathlib.Path("docs/superpowers/specs/2026-11-18-ui-redesign-d/inventory.md").read_text(encoding="utf-8")
rows = re.findall(r"^\| (I\d{3}) \| ([^|]+) \|", inv, re.M)
head = ["# UI redesign D - inventory pass", "",
        "One row per item of the inventory (I001-I598): its home in D, how it was checked (test <module>.<Class>.<method>,",
        "manual M<n> of the plan, or code (macOS)), and the result (ok, or fixed and what). Walked on Windows, at 1920 px and",
        "700 px, dark and light, in a scratchpad copy of the app.", "",
        "| id | name | home | checked by | result |", "|---|---|---|---|---|"]
out = pathlib.Path("docs/superpowers/plans/2026-11-18-ui-redesign-d-inventory-pass.md")
out.parent.mkdir(exist_ok=True)
out.write_text("\n".join(head + [f"| {i} | {n.strip()} | - | - | - |" for i, n in rows]) + "\n", encoding="utf-8")
```

- [ ] **Step 4: Fill `home` and `checked by` for each row**

- `home`: from the place document that claims the item (its coverage table or the section that moves it; orphans.md for the orphans), written as `where()` names pages, with " > " between levels.
- `checked by`, in this order of preference: `test <module>.<Class>.<method>` when a test of Tasks 1-17 (or an existing test file) asserts the item's id, key, hook or behaviour; else `manual M<n>`, the manual check of the task that moved the item (M1-M17) or `manual M18` (this walk) when no task's check covers it; `code (macOS)` only for what exists on macOS alone (its gate read in code). Add ` + code (macOS)` to a Windows check whose macOS branch is read in code, and ` + ingame-checklist` when the item's effect shows only in War Thunder (its line goes to `docs/ingame-checklist.md` in Step 6).

- [ ] **Step 5: Main since the inventory's commit**

Run: `git log --oneline 896c77e..main -- web/`
Expected: empty, or the commits main merged into experimental since the inventory (decisions builder answer 2). For each UI item they added, add a row after the table in a second table `| id | name | home | checked by | result |` with ids `N01`, `N02`, ... (not read by `Coverage`; walked like the others).

- [ ] **Step 6: Manual check M18 (Pass): the walk**

In the scratchpad copy (Global Constraints, code mirrored first), on Windows, in the Edge app window at 1920 px and at 700 px wide, in the dark and the light theme: for each row in order, do what the inventory's `what` column describes, in its new home, and see it work; run every `test ...` row through `python -m unittest discover -s tests -t .` (all green). Write `ok`, or fix the item (Step 7) and write `fixed <what was wrong, the fix>`. macOS-only items: read their gate in code (`S.status.alarms`, `S.status.flight`, `.subtab[data-view=X]`) and say so in the row. A game-only behaviour: add a line to `docs/ingame-checklist.md` beside the items of Tasks 10 and 12 (what to do in the game, what to look for), worded neutrally until checked.

- [ ] **Step 7: Fix what failed**

Each failed item gets the smallest change in its `web/` file, keeping the plan's Global Constraints (i18n keys in all 11 locales, no inline handler, no long dash, user data shapes and `wtftd.*` keys unchanged); when a static or node check can reach it, add the assertion to the `tests/test_places.py` class of the task that owned the item and name that test in the row.

- [ ] **Step 8: Run the tests and see them pass**

Run: `python -m unittest tests.test_places.Coverage -v`
Expected: 3 tests pass.
Run: `python -m unittest discover -s tests -t .`
Expected: all green.

- [ ] **Step 9: Commit**

```bash
git add docs/superpowers/plans/2026-11-18-ui-redesign-d-inventory-pass.md docs/ingame-checklist.md tests/test_places.py web
git commit -m "UI D: inventory pass"
```

- [ ] **Step 10: Owner's second checkpoint**

Stop here. Give the owner the record's path, the number of `fixed` rows, the new `docs/ingame-checklist.md` lines, and the scratchpad copy command of the Global Constraints; nothing is pushed.

---

## Errata (pre-flight rulings, 2026-11-19)

The pre-flight scan of this plan found 12 points; each ruling below amends the task it names (the task briefs carry them too).

- 1 (tasks 7) - T4's test requires exactly one 'game.notFound' in app.js; T7's openMissionsFolder toast adds a second. Task 7 changes Task 4's assertion to count 'game.notFound' outside fn(app, "openMissionsFolder") (Task 7 owns that test edit, in its own commit). - cost if wrong: a suite red at T7 if wrong
- 2 (tasks 4) - Task 4 changes uninstall.confirm to "Click again to delete {n} part(s)"; library.js:208 (My missions bulk delete) and mods.js:69 (Mods delete) reuse that key without {n}. Task 4 switches both callers to t('action.armDelete') (shared key added by Task 3) and adds web/library.js and web/mods.js to its files and its commit. - cost if wrong: a raw '{n}' label between T4 and T14/T17
- 3 (tasks 12, 17) - Task 12 adds the two .ov-move rotation rules (up chevron rotated 180deg for 'move up', none for 'move down', so they point opposite ways) together with the chevron change; Task 17 only checks they exist. - cost if wrong: both chevrons pointing the same way between T12 and T16
- 4 (tasks 2, 7) - Toast durations: Task 2's error toast uses 10000 ms (toastErr), not 9000. Task 7 keeps the Create mission toast's today's 12000 ms / 20000 ms (it carries where the mission is in game): an explicit exception to the 6 s / 10 s rule, written in Global Constraints line 19. - cost if wrong: a reviewer loop over durations
- 5 (tasks 13) - #hgTabs button height is 36px (style guide control height), not 34px. - cost if wrong: one inconsistent control height
- 6 (tasks 16) - Task 16 adds one helper in web/app.js next to toast(): undoToast({ title, sub = '', undo }) -> () => void, which calls toast({ title, sub, actions: [{ label: t('action.undo'), run: undo }], ms: 10000 }). Every Undo site calls undoToast; test_every_undo_lasts_ten_seconds asserts undoToast passes ms: 10000 and the action.undo label, and counts undoToast( call sites (>= 10) instead of raw toast( calls. undoToast joins the shared pieces (Global Constraints line 18). - cost if wrong: duplicated Undo code flagged by every reviewer
- 7 (tasks 4, 14, 17) - Task 4 adds, in the arming block beside armed(), armClass(key) -> string: 'btn-danger-solid' when isArmed(key) else 'btn-danger'. Every armed Delete button (Tasks 4, 14, 17 and any other) builds its class with it instead of repeating the ternary. - cost if wrong: nine copies of the same ternary
- 8 (tasks 12, 14, 16, 17) - Absence tests whose target does not exist at HEAD stay as guards against reintroduction, with a one-line comment '# guard: absent today, must stay absent'. Task 16 Step 9 drops its rows for keys that exist nowhere (it keeps ov.undo, variant.undo, hg.undo, wl.more, filters.reset, mods.reset, MO.arm, S.missionArm, data-un-close). - cost if wrong: reviewers flagging guards as asserting nothing
- 9 (tasks 2) - Manual check M2 is reworded: after Task 2, Enter in Settings' game folder field does not close the dialog (no submit button left), and nothing is saved by Enter until Task 4 makes Settings live; check that Settings stays open and nothing is lost. - cost if wrong: a false manual check
- 10 (tasks 8) - loadout.note gains {where}: both callers, web/app.js (around line 1085) and web/loadout.js (around line 92), pass { where: where('settings:cdk') }; loadout.js joins Task 8's files and commit. - cost if wrong: a raw {where} in the loadout note
- 11 (tasks 14) - From Task 14 on, mods.js is loaded alone by a node test: no new top-level DOM code in web/mods.js (added to Global Constraints line 15). - cost if wrong: a node test crashing on DOM access
- 12 (tasks 1, 3, 4, 7, 8, 10, 11, 14, 17) - Changes written in two tasks: the FIRST task owns each, the second only checks it is there (and does not rewrite it): Ctrl K AI guard T3 (T8 checks), .chip.info T1 (T4 checks), .mp-grid paddings T7 (T10 checks), moPanelHTML T8 (T14 checks), library.pickAll and the file icon T11 (T17 checks), #wpClose T2 (T17 checks), #moTabs classes T3 (T14 checks). - cost if wrong: double edits fighting each other
