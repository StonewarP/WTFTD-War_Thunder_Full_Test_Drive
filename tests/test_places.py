"""The interface: places, style guide and shared pieces of web/, read statically or run in node."""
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
    "--foot-h": "68px",
    "--accent-line": "color-mix(in srgb, var(--accent) 55%, transparent)",
    "--ok-soft": "color-mix(in srgb, var(--ok) 14%, transparent)",
    "--danger-soft": "color-mix(in srgb, var(--danger) 13%, transparent)",
    "--warn-soft": "color-mix(in srgb, var(--warn) 12%, transparent)",
    "--info-soft": "color-mix(in srgb, var(--info) 12%, transparent)",
    "--clan": "#7fd1a8",
    "--fs-xs": "13px", "--fs-sm": "14px", "--fs-md": "14px", "--fs-base": "14px", "--fs-lg": "17px", "--fs-xl": "24px", "--fs-hero": "26px",
    "--sp-1": "4px", "--sp-2": "8px", "--sp-3": "12px", "--sp-4": "16px", "--sp-5": "20px", "--sp-6": "24px", "--sp-8": "32px",
    "--r-xs": "4px", "--r-lg": "8px",
    "--shadow-hover": "0 4px 14px rgba(0, 0, 0, .3)",
    "--bg": "#0a0d11", "--accent": "#f3b33d",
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
    m = re.search(r'<div class="(?:mission )?ptabs" data-place="%s"[^>]*>(.*?)</div>\s*(?=<div class="ptabs|<nav|</nav>)' % place, html, re.S)
    return m[1] if m else ""


ORDER = ["drive", "library", "ingame", "game"]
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

    def test_every_page_is_one_click_away(self):  # the rail lists every group at once: nothing opens or closes a group
        css = read("app.css")
        self.assertIn("display: flex;", rule(css, ".ptabs"))
        self.assertNotRegex(css, r"\.ptabs\.on\b")
        rail = inner(self.html, "rail")
        for place in ORDER:
            self.assertIn(f'data-place="{place}"', rail)
        self.assertIn("scrollIntoView", fn(read("app.js"), "showView"))  # a low window: the rail scrolls to the open page

    def test_unknown_page_falls_back_to_vehicles(self):
        app = read("app.js")
        body = fn(app, "showView")
        self.assertLess(body.index("if (!placeOf(name)) name = 'vehicles';"), body.index("S.menuPage["))
        self.assertNotIn("MENUS", app)
        for gone in ("'view-weapons'", "'view-maps'"):  # foundation 6.1 item 4: no CSS reads them
            self.assertNotIn(gone, body)

    def test_place_attribute_only_on_places_and_groups(self):
        tags = re.findall(r"<[^>]*\sdata-place=[^>]*>", self.html)
        self.assertEqual(len(tags), 8)  # four places, four groups
        for tag in tags:
            self.assertRegex(tag, r'class="(tab|(mission )?ptabs)"')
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

    def test_mods_tabs_live_on_the_page(self):
        tabs = re.search(r'<div [^>]*id="moTabs"[^>]*>(.*?)</div>', inner(self.html, "view-mods"), re.S)
        self.assertTrue(tabs)
        self.assertNotIn("subtab", tabs[0])
        self.assertIn('id="modsCount"', re.search(r'data-view="mods".*?</button>', group(self.html, "game"), re.S)[0])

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
        self.assertEqual(json.loads(out), ["place.library > nav.myVehicles", "place.game", None])


FRAME = ("place.drive", "place.library", "place.ingame", "place.game", "drive.vehicle", "drive.prepare", "drive.map",
         "drive.launch", "drive.chooseOne", "drive.needVehicle", "drive.launchSum", "drive.created", "drive.next.prepare",
         "drive.next.map", "drive.dblHint", "drive.where", "drive.allSections", "drive.foldSections",
         "prepare.title", "prepare.keepHint", "prepare.sheet", "prepare.sheetSum", "app.menu", "launch.title", "filters.open", "status.running", "status.notFound", "battle.macNote",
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
"step.mods": ("Characteristics", "Caractéristiques"),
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
        self.assertEqual(app.replace(fn(app, "openMissionsFolder"), "").count("'game.notFound'"), 1)  # its error toast is the other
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
vm.runInThisContext(fs.readFileSync(process.argv[1], 'utf8').replace(/\r\n/g, '\n').match(/\n\/\/ -+ arming\n([\s\S]*?)\n\/\/ -+ /)[1]);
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
  globalThis.document = { activeElement: null };  // focus is on nothing in the list
  disarmOnLeave({ addEventListener: (type, fn) => { if (type === 'focusout') leave = fn; }, contains: el => !!el && !!el.inList });
  // Chromium, seen in M4: a redraw blurs the focused button while it is still in the page, then removes it
  const redraw = () => { const btn = { isConnected: true }; leave({ target: btn, relatedTarget: null }); btn.isConnected = false; };
  armed('c', { ms: 1000 });
  leave({ target: { isConnected: true }, relatedTarget: { inList: true } });
  await wait(5);
  out.inside = isArmed('c');
  leave({ target: { isConnected: false }, relatedTarget: null });
  await wait(5);
  out.removed = isArmed('c');
  redraw();  // not run by the helper: a poll, a ping, an install
  await wait(5);
  out.otherRedraw = isArmed('c');
  leave({ target: { isConnected: true }, relatedTarget: null });
  await wait(5);
  out.left = isArmed('c');
  armed('d', { render: redraw });
  await wait(5);
  out.ownRedraw = isArmed('d');
  leave({ target: { isConnected: true }, relatedTarget: null });  // a click on another list's Delete: focus leaves on mousedown,
  armed('e');  // and the click arms it before the check
  await wait(5);
  out.armedMeanwhile = isArmed('e');
  disarm();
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

    def test_its_own_redraw_blurring_the_button_keeps_it(self):  # Chromium blurs it while still connected, in the redraw
        self.assertTrue(self.got["ownRedraw"])

    def test_another_redraw_blurring_the_button_keeps_it(self):  # foundation 4.15: a poll, a ping, an install
        self.assertTrue(self.got["otherRedraw"])

    def test_leaving_spares_a_key_armed_since(self):  # the check after the redraw is for the key armed when focus left
        self.assertTrue(self.got["armedMeanwhile"])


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

    def test_rail_is_a_sheet_on_phones(self):  # the menu button opens it, the veil and Escape close it
        block = "".join(media_blocks(read("app.css"), "760px"))
        self.assertRegex(block, r"body\.rail-open \.rail \{[^}]*visibility: visible")
        self.assertRegex(block, r"#btnNav \{[^}]*display: inline-grid")
        app = read("app.js")
        self.assertIn("closeRail();", fn(app, "showView"))
        self.assertIn("#railVeil", app)
        self.assertRegex(read("index.html"), r'<button [^>]*id="btnNav"[^>]*data-i18n-title="app\.menu"')

    def test_next_step_stays_in_reach_on_phones(self):  # the rail is away, its button is not
        block = "".join(media_blocks(read("app.css"), "760px"))
        self.assertRegex(block, r"\.mission-go \{[^}]*visibility: visible; position: fixed")

    def test_small_rail_names_its_icons(self):  # 761-1180 px: icons only, so each page has its name as a tooltip
        rail = inner(read("index.html"), "rail")
        for tag in re.findall(r'<button class="subtab[^>]*>', rail):
            self.assertIn("data-i18n-title=", tag)

    def test_game_button_says_what_a_click_does(self):  # shell 1.3
        app = read("app.js")
        paint, status = fn(app, "paintGame"), fn(app, "renderStatus")
        self.assertIn("'action.launch'", paint)
        self.assertIn("'status.running'", paint)
        self.assertNotIn("status.gameFound", status)  # the button says the action
        self.assertRegex(paint, r"el\.title = .*status\.gameClosed.*status\.gameFound.*gameDir")  # its tooltip the game's state and folder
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
        self.assertRegex(css, r"body:has\(#view-vehicles:not\(\.hidden\)\):has\(\.layout\.drawer-open\) "
                              r"\{ --toast-bottom: calc\(var\(--foot-h\) \+ 34px\); \}")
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
        self.assertRegex(read("app.css"), r"body\.onboarding \.rail > :not\(\.brand, \.rail-foot\)[^{]*\{[^}]*pointer-events: none")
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
               "drive.launchSum", "drive.created", "drive.where"]


class LaunchStep(unittest.TestCase):
    def test_step_bar_in_order(self):
        bar = inner(read("index.html"), "pickbar")
        self.assertTrue(bar.startswith('<div class="mission ptabs" data-place="drive" id="pickbar">'))
        self.assertEqual(re.findall(r'<button class="subtab step-tab[^"]*" data-view="(\w+)"', bar),
                         ["vehicles", "prepare", "maps", "launch"])
        self.assertEqual(re.findall(r'<b id="(st\w+)"></b>', bar), ["stVehicle", "stPrepare", "stMap", "stLaunch"])
        self.assertEqual(re.findall(r'<small data-i18n="(drive\.\w+)"', bar),
                         ["drive.vehicle", "drive.prepare", "drive.map", "drive.launch"])
        drive = re.search(r"drive: \[([^\]]*)\]", read("app.js"))[1].replace("'", "").replace(" ", "").split(",")
        self.assertIn("launch", drive)
        self.assertEqual(drive, [p for p in ("vehicles", "prepare", "maps", "launch") if p in drive])

    def test_one_next_step_button_always_on_screen(self):
        html, launch = read("index.html"), fn(read("maps.js"), "renderLaunch")
        self.assertEqual(html.count("data-pk-go"), 1)
        self.assertRegex(inner(html, "pickbar"), r"<button[^>]*data-pk-go[^>]*>.*?<span")
        self.assertIn("const next = !v ? 'vehicles' : !s ? 'maps' : '';", launch)
        for key in ("pick.chooseVehicle", "drive.next.map", "action.generate", "action.createAgain"):
            self.assertIn(f"'{key}'", launch)

    def test_mission_options_live_in_launch(self):
        launch = inner(read("index.html"), "view-launch")
        self.assertIn('id="missionDlgBody"', inner(launch, "launchOptions"))  # open at once: nothing to unfold
        self.assertNotIn("<details", launch)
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
        self.assertIn("key: extra.challenge ? '' : missionKey()", g)

    def test_create_stays_off_while_creating(self):  # a second click during a generate created twice
        self.assertRegex(fn(read("maps.js"), "renderLaunch"), r"go\.disabled = [^;\n]*S\.generating")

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
        self.assertEqual((en["mission.title"], fr["mission.title"]), ("Title, difficulty and type", "Titre, difficulté et type"))
        self.assertEqual((en["launch.title"], fr["launch.title"]), ("Mission options", "Options de la mission"))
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


PREPARE_KEYS = ["prepare.change", "prepare.keepHint", "prepare.sumCheats", "prepare.sumNoCheats", "prepare.sumChars",
                "loadout.customHint", "loadout.saveThis", "loadout.emptyPylon", "ammo.emptyOpt", "ammo.defaultOpt",
                "ammo.sum", "ammo.sumDefault", "ammo.sumSight", "ammo.swapped", "sight.howTitle", "sight.how",
                "mods.offShort", "mods.offText", "mods.resetDone", "cheat.sum", "cheat.mapNote", "cond.startEdit",
                "cond.sumFuel", "cond.sumStart", "adv.allModsHint", "ch.vehicleSee", "compare.added", "bn.measureIt",
                "loadout.default", "loadout.new", "loadout.note", "mods.stockShort", "mods.resetAll", "cheat.repair",
                "adv.allModsOn", "adv.allModsOff", "sight.hint", "cond.startMoved", "drive.next.prepare",
                "drive.next.map", "drive.dblHint", "drive.allSections", "drive.foldSections", "prepare.title",
                "vp.favorite", "vp.owned", "vp.compare", "vp.model", "vp.wiki", "action.view",
                "ammo.sumOverCap", "cheat.sumCrew", "cheat.sumRepair"]

PREP_SUMS = r"""
const t = (k, v) => (v ? k + JSON.stringify(v) : k), cdkOn = () => true, fuelLabel = x => String(x), presetLabel = (v, p) => p.id;
const mainGun = d => d.am[0], defaultAmmo = (v, d) => d.def, countMods = m => Object.keys(m || {}).length;
const I18N = { bullet: b => b, btype: x => x, mod: m => m }, CHEATS = [['immortal', 'cheat.immortal']];
const v = { c: 'ground' }, d = { pr: [{ id: 'p0' }], am: [{ cap: 40, opts: [{ id: 'ap', b: ['ap'] }] }], def: [{ id: 'ap', count: 40 }] };
const c = { preset: 'p0', ammo: [{ id: 'ap', count: 40 }], mods: {}, cheats: {}, allMods: true, fuel: 0 };
console.log(JSON.stringify([prepSummaries(v, d, c), prepSummaries(v, d, { ...c, ammo: [{ id: 'ap', count: 50 }], cheats: { crew: 'ace' } })]));
"""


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
        self.assertRegex(read("app.css"), r"body\.ai-on \.rail \{[^}]*pointer-events: none")

    def test_compare_tray_shows_on_prepare(self):
        rule = re.search(r"body\.no-sidebar \.layout\.drawer-page #compareTray \{([^}]*)\}", read("app.css"))[1]
        for v in ("display: flex", "right: 22px", "bottom: 14px"):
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


@unittest.skipUnless(shutil.which("node"), "needs node")
class PrepareSummaries(unittest.TestCase):
    """prepSummaries of app.js alone, on a stock ground setup and on a changed one."""
    @classmethod
    def setUpClass(cls):
        cls.stock, cls.changed = json.loads(node(fn(read("app.js"), "prepSummaries") + PREP_SUMS))

    def test_stock_sets_nothing(self):
        self.assertFalse(any(self.stock["set"].values()))
        self.assertEqual(self.stock["warn"], {"ammo": False})

    def test_changed_setup_is_set_and_warned(self):
        self.assertTrue(self.changed["set"]["cheats"])
        self.assertTrue(self.changed["warn"]["ammo"])
        self.assertTrue(self.changed["ammo"].endswith("ammo.sumOverCap"))
        self.assertIn('cheat.sumCrew{\\"level\\":\\"cheat.crew.ace\\"}', self.changed["cheats"])


VEHICLE_KEYS = ["filters.modesHint", "filters.nationsHint", "filters.treeNation", "filters.modNation",
                "filters.modNationHint", "filters.typeNeedCat", "filters.premiumHint",
                "filters.sum.ranks", "filters.sum.br", "filters.sum.types", "filters.sum.stats", "filters.sum.options",
                "filters.brRange", "filters.show", "drive.stepValue", "chip.rank", "chip.br", "chip.range", "chip.min",
                "chip.max", "chip.carries", "chip.search", "tree.count", "view.treeHint", "sort.statsGroup",
                "results.noFav", "setups.show", "filters.open", "filters.gameMode", "filters.gameModeHint",
                "upg.everywhere", "action.clearFilters", "action.removeFilter", "action.openTab", "action.done",
                "filters.weapon", "filters.premium", "wpick.title", "wpick.hint", "wpick.more", "tree.pickNation",
                "wpick.button"]


class VehicleStep(unittest.TestCase):
    def test_sidebar_ids_once(self):
        html = read("index.html")
        for i in ("sidebar cats nations ranks brMode brMin brMax brFill brMinLabel brMaxLabel roleSection roles "
                  "statFilters optFav optOwned optPrem optHidden btnReset resultsCount viewMode sortWrap sort tree grid "
                  "gridEmpty gridHangar gridClear sentinel filterChips setupChips btnFilters stepValue upgSide "
                  "filtersDone").split():
            self.assertEqual(html.count(f'id="{i}"'), 1, i)
        stats = read("stats.js")
        self.assertEqual(stats.count('id="btnWeapons"'), 1)
        self.assertEqual(stats.count('id="wpSelSide"'), 1)

    def test_filter_groups_fold_without_script(self):
        side = inner(read("index.html"), "sidebar")
        groups = re.findall(r'<details class="step side-group" data-group="(\w+)"( open)?', side)
        self.assertEqual([g for g, _ in groups], ["ranks", "br", "type", "stats", "options"])
        self.assertEqual([g for g, o in groups if o], [])  # menus: each opens over the page, one at a time
        self.assertIn('id="nations"', side)  # the flags are always on screen
        self.assertIn("closeGroups();", fn(read("app.js"), "showView"))
        self.assertIn('<details class="step side-group" data-group="type" id="roleSection">', side)
        for sum_id, inside in (("sumRanks", "ranks"), ("sumBr", "brRange"),
                               ("sumTypes", "roles"), ("sumStats", "statFilters"), ("sumOptions", "optFav")):
            self.assertLess(side.index(f'id="{sum_id}"'), side.index(f'id="{inside}"'))
        self.assertNotIn("classList.toggle('hidden'", fn(read("app.js"), "renderRoles"))

    def test_one_chip_renderer_two_rows(self):
        app = read("app.js")
        self.assertEqual(sum(s.count("function renderFilterChips(") for s in JS().values()), 1)
        self.assertIn("renderFilterChips($('#filterChips'))", fn(app, "renderFilterSummary"))
        setups = fn(read("library.js"), "renderSetups")
        self.assertIn("chips = $('#setupChips')", setups)
        self.assertIn("renderFilterChips(chips)", setups)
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
        self.assertEqual((en["wpick.button"], fr["wpick.button"]), ("Choose…", "Choisir…"))
        self.assertEqual((en["filters.premium"], fr["filters.premium"]),
                         ("Premium and event only", "Premium et événement uniquement"))
        self.assertEqual((en["tree.pickNation"], fr["tree.pickNation"]), ("Choose a nation", "Choisissez une nation"))
        self.assertEqual((en["setups.show"], fr["setups.show"]), ("Show {n} setups", "Voir {n} configurations"))


TREE_CLICK = r"""
let S;
const buildSidebar = () => {}, applyFilters = () => {}, renderDrawer = () => {};
const onView = %s;
const tree = nations => {
  S = { f: { cat: 'all', view: 'grid', nations } };
  onView({ target: { closest: () => ({ dataset: { v: 'tree' } }) } });
  return [currentView(), S.f.nations];
};
console.log(JSON.stringify([[], ['other'], ['ussr'], ['other', 'usa']].map(tree)));
"""


@unittest.skipUnless(shutil.which("node"), "needs node")
class TreeClick(unittest.TestCase):
    def test_tree_shows_a_nation_or_the_picker(self):  # Mods ('other') has no tree: Tree with Mods alone did nothing
        app = read("app.js")
        on = re.search(r"\$\('#viewMode'\)\.addEventListener\('click', (e => \{.*?\n  \})\);", app, re.S)[1]
        cur = re.search(r"\nconst currentView = .*?\n\};\n", app, re.S)[0]
        got = json.loads(node(fn(app, "setFilter") + cur + TREE_CLICK % on))
        self.assertEqual(got, [["tree", []], ["tree", []], ["tree", ["ussr"]], ["tree", ["usa"]]])  # [] is the picker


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
        for bit in ('id="mapSecs"', 'id="mapKinds"', 'id="mapKindHint"', 'class="mp-layout"', 'id="mapSide"',
                    'id="mapDlgName"', 'id="mapDlgBody"'):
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
        self.assertNotIn("(RB)", read("editor.js"))  # the mode is the filters.mode.rb key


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


# the pre-checkpoint fixes in node: maps.js alone, an element per selector, words as their keys
PRECHECK_MAPS = r"""
const fs = require('fs'), vm = require('vm');
const els = {}, el = () => ({ dataset: {}, setAttribute() {}, classList: { toggle() {}, contains: () => true }, closest: el, querySelector: el });
globalThis.S = {}; globalThis.store = { get: (k, d) => d, set() {} }; globalThis.t = k => k; globalThis.$ = sel => (els[sel] ||= el());
vm.runInThisContext(fs.readFileSync(process.argv[1], 'utf8'));
Object.assign(globalThis, { esc: String, icon: () => '', $$: () => [], genNote: () => '', renderPickbar() {}, autoTitleFor: c => 'auto ' + c.vehicle });
const out = {};
S.scenarios = [{ id: 's1', map: 'm', kind: 'ground', title: 'T' }];
S.byId = new Map(); S.status = {};
S.variants = [{ id: 'my', sid: 's1', name: 'Mine', edits: { sid: 's1', n: 'saved' }, map: { weather: 'clear' } }];
S.pick = { vehicle: '', scenario: 's1', variant: 'my' };
S.cfg = { vehicle: 'v1', scenario: 's1', edits: { sid: 's1', n: 'unsaved' } };
S.map.weather = 'rain';
pickScenario('s1', 'my');  // the chosen saved map again
out.again = [S.cfg.edits.n, S.map.weather];
S.pick.variant = '';
pickScenario('s1', 'my');  // chosen anew
out.anew = [S.cfg.edits.n, S.map.weather];
S.pick.variant = '';
out.title = autoMissionTitle();  // no picked vehicle, only an open setup's
S.pick.vehicle = 'gone'; S.cfg = null;  // the pair's mission was created, then its vehicle left the data
S.lastGen = { key: missionKey(), sig: 'x', file: 'f', title: 'T' };
renderLaunch();
out.gone = [$('#stLaunch').textContent, $('[data-pk-go]').dataset.next, $('[data-mo="title"]').placeholder];
(async () => {
  S.byId = new Map([['v1', { id: 'v1' }]]); S.pick = { vehicle: 'v1', scenario: 's1', variant: '' };
  const fetches = [], drawn = [];
  let made = 0;
  Object.assign(globalThis, { renderLaunch: () => drawn.push(!!S.generating), pickedCfg: () => new Promise(r => fetches.push(r)),
    generate: async () => { made++; S.generating = false; } });  // as generate's finally
  const clicks = [createFromPick({}), createFromPick({})];  // a double click during the first details fetch
  fetches.forEach(r => r({ vehicle: 'v1' }));
  await Promise.all(clicks);
  out.double = [made, drawn[0], !!S.generating];
  globalThis.pickedCfg = async () => null;  // the fetch failed
  await createFromPick({});
  out.failed = [made, !!S.generating, drawn.at(-1)];
  globalThis.pickedCfg = async () => ({ vehicle: 'v1' });
  globalThis.generate = async () => { throw new Error('before its try'); };
  await createFromPick({}).catch(() => {});
  out.threw = [!!S.generating, drawn.at(-1)];
  console.log(JSON.stringify(out));
})();
"""

# prepSummaries, currentView and closeFilters of app.js alone
PRECHECK_APP = r"""
let S, cdk = true;
const t = (k, v) => (v ? `${k}(${Object.values(v).join(',')})` : k), cdkOn = () => cdk, fuelLabel = String, presetLabel = (v, p) => p.id;
const mainGun = d => d.am[0], defaultAmmo = (v, d) => d.def, countMods = m => Object.keys(m || {}).length;
const I18N = { bullet: String, btype: String, mod: String }, CHEATS = [];
const done = [], document = { body: { classList: { remove: c => done.push('-' + c) } } };
const $$ = () => [{ offsetParent: null, focus: () => done.push('hidden') }, { offsetParent: {}, focus: () => done.push('shown') }];
const v = { c: 'ground' }, d = { pr: [{ id: 'p0' }], am: [{ cap: 40, opts: [{ id: 'ap' }] }], def: [{ id: 'ap', count: 40 }, { id: null, count: 0 }] };
const c = { preset: 'p0', ammo: d.def, mods: {}, cheats: {}, allMods: true, fuel: 0 };
const out = {
  emptied: prepSummaries(v, d, { ...c, ammo: [{ id: 'ap', count: 40 }, { id: null, count: 12 }] }).set.ammo,  // its count left behind
  repair: prepSummaries(v, d, { ...c, cheats: { repairEvery: 20 } }).cheats,
};
cdk = false;
const off = prepSummaries(v, d, { ...c, mods: { m1: 1 } });  // characteristics kept in the setup
out.off = [off.set.mods, off.step];
out.views = [['other'], ['ussr']].map(nations => { S = { f: { cat: 'ground', view: 'tree', nations }, pickNation: false }; return currentView(); });
closeFilters();
out.closed = done;
console.log(JSON.stringify(out));
"""

# a saved Carries filter at start: weaponMatch runs before arsenal.json is in, renderStatFilters loads it
PRECHECK_STATS = r"""
const fs = require('fs'), vm = require('vm');
globalThis.S = { f: { cat: 'all', wsel: ['T:APFSDS'] } }; globalThis.store = { get: (k, d) => d, set() {} }; globalThis.t = k => k;
globalThis.$ = () => ({}); globalThis.document = { addEventListener() {} };
vm.runInThisContext(fs.readFileSync(process.argv[1], 'utf8'));  // units.js: the filters show the units picked
vm.runInThisContext(fs.readFileSync(process.argv[2], 'utf8'));
let applied = 0;
Object.assign(globalThis, { esc: String, icon: () => '', getData: async () => ({ s1: { t: 'apds_fs_long', c: 'ammo' } }), applyFilters: () => { applied++; } });
S.vehicles = [{ wa: ['s1'] }];
const before = weaponMatch(S.vehicles[0]);
renderStatFilters();
setTimeout(() => console.log(JSON.stringify([before, applied, weaponMatch(S.vehicles[0])])));
"""

# fixes whose function cannot run alone: (file, top-level function or '' for the whole file, the fix's own code)
PRECHECK_SOURCE = [
    ("app.js", "renderTree", "n: I18N.num(ids.filter(id => S.byId.has(id)).length)"),  # the count of vehicles it has data for
    ("app.js", "renderTree", '<button class="btn" data-v="grid">'),  # an empty tree offers Grid
    ("app.js", "onTreeClick", "if (b.dataset.v) return setFilter({ view: 'grid' });"),
    ("app.js", "generate", "S.generating = true;"),  # Launch's Create stays off through a redraw meanwhile
    ("app.js", "generate", "finally { S.generating = false;"),
    ("maps.js", "renderLaunch", "t(S.generating ? 'action.generating'"),  # and says Creating...
    ("app.js", "stepHTML", "${warn ? ' warn' : ''}"),  # over capacity in the warn colour
    ("app.js", "renderDrawer", "sum.set[key], sum.warn[key])"),
    ("app.js", "stepHTML", 'title="${summary}"'),  # a cut summary reads on hover
    ("app.js", "onUninstallClick", "if (!$('#dlgUninstall').open) return toastErr("),  # its reopen failed too
    ("app.js", "renderUpdateBanner", "matches('input:not([type]), input[type=text]"),  # waits for text entry only
    ("app.js", "showOnboarding", "$('#search').title = t('search.title', { key: searchKey() });"),  # the welcome language switch
    ("app.js", "", "if (S.status) renderLaunch();"),  # the first ping before the status is in
    ("app.js", "syncModes", "$(`#upgSide [data-upgset=\"${up}\"]`)?.focus();"),  # a keyboard toggle keeps its focus
    ("app.js", "renderFilterSummary", "(S.f.view === 'tree' && S.f.cat !== 'all' && !S.f.nations.length)"),  # Nations hint after Mods
    ("app.js", "", "new ResizeObserver(() => syncStickyOffset()).observe($('.results-bar'));"),  # the tree head follows the bar
    ("app.js", "openUnitLoadout", "$('#view-maps').inert = true;"),  # the page is inert while an AI unit's loadout is open
    ("app.js", "aiEnd", "$('#view-maps').inert = false;"),
    ("app.js", "loadSights", "if (S.sel?.c === 'ground' && $('#drawer .step[data-step=\"ammo\"].open')) renderDrawer();"),  # every section open
    ("app.js", "saveSetting", "if (S.status.dataReady) { if (S.sel) renderDrawer(); renderPickbar(); }"),  # Launch after Settings
    ("app.js", "openSettings", ".step-body button:not(#btnCdkCleanup)"),
    ("editor.js", "edBind", "const c = S.ai ? S.ai.cfg : S.cfg;"),  # Reset's Undo reaches the map's setup
    ("maps.js", "onMapSettings", "renderMapDialog();\n  renderLaunch();"),  # step 4 follows map changes
    ("maps.js", "bindMaps", "renderMaps(); renderLaunch(); });"),
    ("maps.js", "bindMaps", "renderMapDialog();\n      if (matchMedia('(max-width: 1100px)').matches) $('#mapSide').scrollIntoView"),
    ("maps.js", "bindMaps", "'#mapDlgBody [data-mset-weather]' : '#mapDlgBody [data-mset-env]')?.focus();"),  # selects keep focus
    ("i18n.js", "", "if (!el.matches('[data-i18n]') && !el.querySelector('[data-i18n]')) el.setAttribute('aria-label'"),
]


@unittest.skipUnless(shutil.which("node"), "needs node")
class PrecheckFixes(unittest.TestCase):
    """The fixes of the pre-checkpoint and review commits: undone, a test here fails."""
    @classmethod
    def setUpClass(cls):
        app = read("app.js")
        cur = re.search(r"\nconst currentView = .*?\n\};\n", app, re.S)[0]
        cls.maps = json.loads(node(PRECHECK_MAPS, WEB / "maps.js"))
        cls.app = json.loads(node(fn(app, "prepSummaries") + cur + fn(app, "closeFilters") + PRECHECK_APP))
        cls.stats = json.loads(node(PRECHECK_STATS, WEB / "units.js", WEB / "stats.js"))

    def test_the_chosen_saved_map_again_keeps_its_changes(self):  # map-1
        self.assertEqual(self.maps["again"], ["unsaved", "rain"])
        self.assertEqual(self.maps["anew"], ["saved", "clear"])

    def test_created_needs_a_vehicle_and_a_map(self):  # launch-2, and the reason names the missing vehicle
        self.assertEqual(self.maps["gone"], ["drive.launchSum", "vehicles", "Test Drive: …"])

    def test_title_hint_follows_a_removed_pick(self):
        self.assertEqual(self.maps["title"], "Test Drive: …")

    def test_an_emptied_ammo_slot_is_not_a_change(self):  # prepare-3
        self.assertFalse(self.app["emptied"])

    def test_custom_vehicles_off_count_no_characteristics(self):  # prepare-1
        self.assertEqual(self.app["off"], [False, "p0, prepare.sumNoCheats"])

    def test_repair_summary_reads_every_n_s(self):
        self.assertEqual(self.app["repair"], "cheat.sum(1,cheat.sumRepair(20))")

    def test_mods_alone_has_no_tree(self):  # vehicle-1
        self.assertEqual(self.app["views"], ["grid", "tree"])

    def test_a_saved_carries_filter_applies_once_the_arsenal_is_in(self):  # vehicle-2
        self.assertEqual(self.stats, [False, 1, True])

    def test_escape_closes_filters_as_show_does(self):  # focus back on the visible Filters (n), not on a hidden control
        self.assertEqual(self.app["closed"], ["-filters-open", "shown"])
        ui = fn(read("app.js"), "bindUI")
        self.assertIn("$('#filtersDone').addEventListener('click', closeFilters);", ui)
        self.assertIn("if (document.body.classList.contains('filters-open')) closeFilters();", ui)
        self.assertNotIn("classList.remove('filters-open')", ui)

    def test_a_double_click_creates_once(self):  # the first click's details fetch: the second creates nothing
        self.assertEqual(self.maps["double"], [1, True, False])

    def test_create_clears_its_flag_on_every_exit(self):
        self.assertEqual(self.maps["failed"], [1, False, False])
        self.assertEqual(self.maps["threw"], [False, False])

    def test_fixes_that_cannot_run_alone(self):
        for f, name, bit in PRECHECK_SOURCE:
            with self.subTest(f=f, fn=name, bit=bit[:40]):
                src = read(f).replace("\r\n", "\n")
                self.assertIn(bit, fn(src, name) if name else src)
