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
