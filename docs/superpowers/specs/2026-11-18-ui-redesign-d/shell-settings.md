# WTFTD direction D - the shell and global things

Place: everything that is not one of the five places. The top bar (brand, five places, vehicle search, Game and Game data buttons, one-click app update, Feedback, Support, Theme, Settings), the update banner, keyboard shortcuts, toasts, the first-launch welcome, the Settings dialog, the Uninstall, Feedback, Name prompt, Share and Import dialogs, the window-wide file drop, and switching where the game data comes from.

Written 2026-11-18 from `foundation.md` (followed, no deviation left: section 14), the inventory (I001-I598, its Coupling and Confusing lists) and today's code (`web/index.html`, `app.js`, `appinfo.js`, `share.js`, `i18n.js`, `boot.js`, `app.css`, `wtftd/server.py`).

Revised the same day after the harmony review (`review.md`: issues 1, 2, 3, 5, 6, 9, 10, 19, 20, 22, 24 touch this place) and the lead's calls (`decisions.md`). Order of authority: `decisions.md`, then the review's fixes, then the foundation, then this document. Open questions and their answers: section 17.

The foundation names this place as the owner of the shared pieces: `toast()` and its dialog rule, the Share, Import and Name prompt dialogs, the window drop, the no-game block `noGameHTML()`, `openSettings(sec)` and the `armed()` helper. Other places call them and never redesign them; their one definition is here (sections 8, 10, 11, 12.1).

Owner's test for every line below: readable and intuitive menus and settings; no lost feature and no bug; harmonious and logical; one consistent, constant style.

---

## 0. Decisions at a glance

| Topic | Decision | Why |
|---|---|---|
| Settings saving | **Every change is saved when it is made.** No Save, no Cancel: the dialog ends with **Done**. Recommended; the owner confirms it (6.1, which also says what the Save / Cancel variant would need). | Today some fields wait for Save while buttons beside them act at once, and X, Esc, Cancel and even Enter (the bug) drop typed values silently. One rule removes all four traps. The app already works this way in Mission options and My overlay. |
| Settings layout | 7 named folded sections, each showing its value when folded | Today one long list of 9 blocks with no grouping. Folded with summaries, the whole dialog reads in one glance. |
| Game data | Two source cards (Your installed game, Community datamine), each with its state and its verbs: **Use this one**, **Keep it too**, **Delete**, **Update game data** | Today "in use" is picked in the top-bar menu and "kept" is ticked in Settings with Save; the words differ and a tick locks itself. The cards and the top-bar menu now use the same words. |
| Deletes in shell | Deleting files WTFTD can't put back arms first ("Click again to delete", disarms after 4 s), through the app's one `armed()` helper, built here (12.1) | Foundation 4.15. Today "Remove the datamine copy" and "Remove custom vehicle files" delete on the first click. |
| Messages and dialogs | A message caused by a dialog shows in that dialog (button label "Copied", a red line under the field). Any toast raised while a dialog is open is drawn inside the topmost open dialog, so it is seen and its buttons work (8). | Today `#toasts` sits under the modal backdrop: "Copied" in Share, the Steam line copy, every Import or Settings error, and the map editor's toasts are hidden behind the dialog. |
| Shared pieces | `toast()`, Share, Import, Name prompt, the window drop, `noGameHTML()`, `openSettings(sec)`, `armed()`: one definition each, here | Foundation 0 and 3.3: places call them, so the same piece never reads or behaves two ways. |
| Top bar | brand, 5 places, vehicle search, Game button, Game data button, Feedback, Support, Theme, Settings. Account leaves (to My battles). | Foundation 4.17. Every control says a word except the two universal glyphs (heart, sun/moon). |
| First launch | Places and search shown disabled, the sub-bar empty; Feedback, Support, Theme and the whole of Settings work | Today the bar looks alive but tabs, search, Feedback, Support and half of Settings do nothing. Nothing is fetched from the internet before the user accepts (kept). |
| One word per update | "Update game data" (data), "Update WTFTD" (app) | Today three wordings for the data ("Update now", "Update game data", the auto switch) and "Update now" also for the app. |

---

## 1. Top bar

### 1.1 Wireframe (window >= 1500 px)

```
+--------------------------------------------------------------------------------------------------------------------------------------+
| [logo] WTFTD | Test drive | My library | In battle | My game (.) | Mods 7 | (Q Search a vehicle    Ctrl K) | [Update to 0.35.0]         |
|              |  ======                                                                                     [> Open War Thunder]         |
|              |                                                                                             [Game data v2.51.0.12 v]     |
|              |                                                                                             [chat Feedback] (heart) (sun) [gear Settings] |
+--------------------------------------------------------------------------------------------------------------------------------------+
| sub-bar: the current place's tabs, or the Test drive step bar (foundation 1.3, 2.4)                                                   |
+--------------------------------------------------------------------------------------------------------------------------------------+
| #updateBanner (only when there is something to say)                                                                                   |
+--------------------------------------------------------------------------------------------------------------------------------------+
```
(Drawn on several lines for width: it is one 60 px row. Left to right: brand | places | search | update button when any | Game | Game data | Feedback | Support | Theme | Settings.)

### 1.2 Every control, left to right

| # | Control | EN | FR | Kind | Click / behaviour | Id kept |
|---|---|---|---|---|---|---|
| 1 | Brand | logo, "WTFTD", "War Thunder Full Test Drive" | same | information, not clickable | - | `.brand` (unchanged) |
| 2 | Places | Test drive, My library, In battle, My game, Mods | Test drive, Ma bibliothèque, En partie, Mon jeu, Mods | place tabs (`.tab[data-place]`, foundation 1.2) | opens the place's last tab this session, else its first visible tab. My game shows a 6 px accent dot when What changed has unseen rows; Mods shows `#modsCount` | `#modsCount` moves onto the Mods place |
| 3 | Vehicle search | placeholder "Search a vehicle", hint `Ctrl K` (macOS `⌘ K`), tooltip "Search a vehicle by name or ID (Ctrl K)" | "Rechercher un véhicule", tooltip "Rechercher un véhicule par nom ou ID (Ctrl K)" | search field; `disabled` on the welcome screen and in AI unit mode | section 2 | `#search`, new `#kbdSearch` on the `<kbd>` |
| 4 | App update (only when GitHub has a newer release) | "Update to {v}" (one-click update possible) or "Download {v}" | "Mettre à jour en {v}" / "Télécharger la {v}" | `.btn btn-sm` with accent border, refresh or ext icon | section 4 | `#pillNewVersion` (id kept, now a button look; still inserted first in `#status`) |
| 5 | Game | closed or unknown: "Open War Thunder" (play icon); running: "War Thunder is running" (green dot, not clickable); not found: "War Thunder not found" (danger) | "Ouvrir War Thunder" / "War Thunder est lancé" / "War Thunder introuvable" | button / status pill / danger button | Open: `launchGame()` (toast "Starting War Thunder..."). Not found: `openSettings('game')` (War Thunder section open, folder field focused). Tooltip: the game folder found. | `#pillPlay` (last child = label, `paintGame` writes it), `#pillGame` (now a `<button>`, today a `<span>` that the keyboard can't reach) |
| 6 | Game data | "Game data v{version}" + caret; from 1960 px also " · your game" / " · datamine" / " · dev server (datamine)"; warn colour when the data is the dev server's | "Données du jeu v{version}", " · votre jeu" ... | `.btn btn-sm` opening a menu | section 5 | `#pillData` (`aria-expanded` kept), `#dataMenu` |
| 6b | Game data, no database | "No game data yet" | "Pas encore de données du jeu" | status pill, not clickable | - | (span inside `#status`) |
| 7 | Feedback | chat icon + "Feedback" | "Retours" | ghost button | opens the Feedback dialog (section 10.2) | `#btnFeedback` |
| 8 | Support | heart, tooltip "Support WTFTD" | "Soutenir WTFTD" | icon-only (foundation 4.4 case 2) | opens the Ko-fi page through `/api/open-url` | `#btnSupport` |
| 9 | Theme | sun (in dark) / moon (in light); tooltip names the result: "Switch to the light theme" / "Switch to the dark theme" | "Passer au thème clair" / "Passer au thème sombre" | icon-only (case 2) | switches at once and saves `theme` (writes over "Same as system", which Settings then shows as replaced) | `#btnTheme` |
| 10 | Settings | gear + "Settings" | "Paramètres" | ghost button | `openSettings()` | `#btnSettings` |

Removed from the top bar: the account name button (`#btnAccount`, `#accountName`) moves into My game > My battles' page head with the same ids (foundation 4.17), so `history.js` keeps working. `#missionCount` moves to the My library > My missions tab (foundation 1.3).

Primary action of the top bar: none. It navigates and shows state; the only accent-coloured control is the app update button when one exists.

### 1.3 Game button states (paintGame)

| State (`S.gameRunning`, `status.gameFound`) | Look | Label | Click | Tooltip |
|---|---|---|---|---|
| found, closed (`false`) | `.btn btn-sm`, play icon | Open War Thunder | `launchGame()` | game folder path |
| found, unknown (`null`, macOS) | same | Open War Thunder | `launchGame()` | game folder path |
| found, running (`true`) | `.pill` with `--ok` dot, `aria-disabled="true"` | War Thunder is running | nothing | game folder path |
| not found | `.btn btn-sm btn-danger` | War Thunder not found | `openSettings('game')` | "Set War Thunder's folder in Settings" |

Why: today below 1960 px the game control is a bare coloured dot whose colours mean three things and whose click launches the game (inventory shell Confusing 3). Now it always says what a click does, and a running game is visibly not a button.

### 1.4 Narrow windows (the top bar column of foundation 3.6, owned here)

Foundation 3.6 took this table as its top bar column; the sub-bar, sidebar and drawer columns, the 1100 px content breakpoint and where a step's value goes at <= 760 px are the foundation's.

| Width | Top bar |
|---|---|
| >= 1960 | everything with its words, tagline, data source after the version |
| 1500-1959 | tagline hidden; data source only in the tooltip |
| 1220-1499 | "WTFTD" word hidden (logo only); Feedback and Settings icon-only (tooltip and aria-label stay); `Ctrl K` hint hidden; the search shrinks first (min 180 px) |
| 761-1219 | Game data shows "v{version}" only; Support and Theme hide (both exist with words in Settings); the places row scrolls sideways if it still can't fit |
| <= 760 | two rows (`--bar-h: 104px`): row 1 logo, search, Game, Settings; row 2 the five places, scrolling sideways. Feedback, Support, Theme and Game data hide (all four are in Settings: Help and feedback, General, Game data) |

Arithmetic behind the 1219 px line (French, the longest): logo 38 + places 505 + search 180 + Game 150 + Game data 165 + four 36 px icons 144 + gaps 108 = 1290 px. Without Support and Theme and with the short data label the bar needs about 1140 px, and the search absorbs the rest.

### 1.5 First launch (no game data yet)

- `showOnboarding()` adds `body.onboarding`. Places get `aria-disabled="true"`, `#search` gets `disabled`; CSS draws them at 40 % opacity with `pointer-events: none`.
- The sub-bar keeps its 48 px (so `--top-h` and the welcome overlay's inset stay right) and shows nothing: `body.onboarding .subtabs > * { visibility: hidden }` (foundation 2.1). No `.ptabs` group carries `.on` before the first `showView`, and the tab bindings of `bindUI` are not made there, so without this rule the five groups would show unbound.
- Work as usual: Game button, Feedback, Support, Theme, Settings (all of it, section 6.10).
- Game data shows the "No game data yet" status pill.
- No app version check, no picture, nothing fetched from the internet before the user presses Accept (the welcome screen promises it; kept).

---

## 2. Vehicle search and its scope

Decision (foundation 0, 2.6): it stays a vehicle search, and it now says so.

- Placeholder "Search a vehicle" / "Rechercher un véhicule" (`search.placeholder`, today "Search vehicles - name or ID..." and a long dash in 10 locales).
- Tooltip `search.title` "Search a vehicle by name or ID ({key})", `{key}` = "Ctrl K" or "⌘ K".
- Scope, unchanged in what it filters: the vehicle grid and tree of Test drive > Vehicle, and the My library > My setups list (both show the filter sidebar). Matching rules unchanged (short name, full name, internal id, accent- and punctuation-insensitive, 90 ms debounce).
- New: typing while on any other page switches to Test drive > Vehicle (one line in `app.js` at today's `#search` input listener: `if (!['vehicles', 'setups'].includes(current)) showView('vehicles')`). Today it filters an invisible grid (shell Confusing 1).
- AI unit mode: `#search` is `disabled` while `body.ai-on` (set and cleared with that class, foundation 6.1 item 1), so typing can't leave the Map step under the editor.
- Its text is still saved with the filters (`wtftd.filters.q`, kept for compatibility) and now shows as a removable chip "Search: {text}" in the active filter row of step 1 (Test drive designer's chips row). So an old search that keeps filtering after a restart is visible and one click removes it.
- Esc inside the field: the browser clears it (native `type=search`); the global Escape rule does nothing while focus is in a field (section 7).
- The mockup's "search everywhere" is not part of this move (foundation 0).

---

## 3. Game data button and menu (data source switching, part 1)

Menu `#dataMenu` (unchanged mechanics, new words). Opens under the Game data button, closes on outside click and Escape.

```
+--------------------------------------------------------------+
| (check) Your installed game              In use              |
|         Data version 2.51.0.12 · built 17/11/2026            |
|   ---------------------------------------------------------  |
|         Community datamine               Use this one        |
|         Data version 2.51.0.20 · built 16/11/2026            |
|   (or, when only one is kept:)                               |
|         Keep the datamine's data too                         |
|         Built apart in a few minutes, then one click switches|
|   ---------------------------------------------------------  |
|         Game data in Settings                                |
+--------------------------------------------------------------+
```

| Row | EN | FR | Click |
|---|---|---|---|
| in use | name (`data.menu.game`, `.gameDev`, `.datamine`, `.datamineDev`) + "In use" | "Votre jeu installé" ... + "Utilisée" | none (disabled, checked) |
| the other, kept | name + "Use this one" | + "Utiliser celle-ci" | `data-switch`, then `reloadOnPage()` (unchanged) |
| the other, not kept | "Keep the datamine's data too" / "Keep your installed game's data too" + hint | "Garder aussi les données du datamine" / "Garder aussi les données de votre jeu" | `dev-build`; **changed:** stays on the page and shows the toast "The other game data is being built" + "It takes a few minutes. Then switch to it in the Game data menu." with the action **See progress** (`data.menu.progress`, `showView('changes')`: My game > What changed, where the build shows). Today it jumps to What changed without asking (settings Confusing 19). |
| foot | "Game data in Settings" | "Données du jeu dans les paramètres" | `openSettings('source')` (unchanged call) |

The menu and the Settings cards (section 6.5) take their names from one function, `dataName(m)`, extracted from today's `dataMenu()`, so the two places can't drift apart.

---

## 4. App update (one click)

Unchanged flow (`appinfo.js`: check 2.5 s after start and every 6 h, toast once per release, `updateApp()` downloads, checks SHA-256, restarts; failure toast with the reason and Download). Changed words and one more home:

| Where | EN | FR |
|---|---|---|
| Top-bar button (`#pillNewVersion`) | "Update to {v}" (can update) / "Download {v}" (can't) | "Mettre à jour en {v}" / "Télécharger la {v}" |
| Toast, once per version, 15 s | title "WTFTD {v} is available"; actions **Update WTFTD** (primary) + What's new, or **Download** | "WTFTD {v} est disponible"; **Mettre à jour WTFTD** + Nouveautés, ou **Télécharger** |
| Settings > Help and feedback, version line (new) | "WTFTD 0.34.2 · Up to date", or "WTFTD 0.34.2 · WTFTD {v} is available" + [Update to {v}] | "WTFTD 0.34.2 · À jour" ... |

Why the Settings line: the toast shows once and the top-bar button can be squeezed on a narrow window; the version line is where people look for it.

The check now starts only once the game data exists (`watchAppVersion()`, section 12.3): today `bindAppInfo` starts it only after data too, and the welcome screen promises nothing is fetched before Accept.

---

## 5. Update banner (`#updateBanner`)

Stays a strip between the sub-bar and the page, and a preceding sibling of `main.layout` (its height rule depends on it). Colours move to the derived tokens (`--info-soft`, `--ok-soft`, `--danger-soft`, `--warn-soft`).

| State | Text (EN / FR) | Buttons | Change from today |
|---|---|---|---|
| running | "Updating game data {v}..." + last log line | - | none |
| done, page holds old data | "Game data updated to {v}" · "{n} new vehicle(s)" · "WTFTD reloads in a moment to show them." / "WTFTD se recharge dans un instant pour les afficher." | [See what changed (n)] [Reload] | **auto reload** now (a) reloads onto the page in use (`reloadOnPage()`; today `reload()` defaults to Vehicles and loses the page), (b) waits while a dialog is open, a field has focus or a vehicle is picked or previewed (`S.sel`), and the line says it will happen |
| done, page up to date | same title | [See what changed (n)] or "Nothing changed", X (Close) | none |
| error | "Game data update failed" + message | **[Try again]** (new, `action.retry`, same call as Update) | today no way to retry from here |
| available (auto updates off) | "The game was patched ({v}): WTFTD's data is older" or "WTFTD was updated: its game data needs rebuilding ({v})" | **[Update game data]** (was "Update now") | one wording for the data update everywhere |
| datamine ahead of the game | "Your game data comes from the community datamine ({data}), ahead of your game ({game}): its vehicles and BRs are the dev server's." | [Read my game instead] | now opens Settings **at Game data** (`openSettings('source')`); today it passes the click event and opens Settings at the top (settings Confusing 22) |

Polling unchanged (60 s, 1.5 s while running). `CH.hidden` and `chBannerDue` unchanged.

---

## 6. Settings dialog

### 6.1 The rule: saved as you change it

The owner's answer (2026-11-18, foundation section 8): every change is saved when it is made, and one Done button closes the dialog.

- Every control saves itself on `change` (`api('settings', { <one key> })`, which the server already accepts: it merges the keys it is sent, see `server.py` route `settings`; the theme toggle and the welcome screen already send single keys).
- Under the title, one line: "Changes are saved as you make them." / "Les changements sont enregistrés dès que vous les faites." (`settings.live`).
- The foot holds one button: **Done** / **Terminé** (`action.done`), primary, `type="button" data-close`. X, Esc and Done all just close, and nothing is lost.
- The dialog is no longer a `<form>`: no implicit submission, so **Enter in the War Thunder folder field saves the folder** (its own keydown: `e.preventDefault(); e.target.blur()`, and `change` saves). This removes the bug where Enter pressed the header X (the form's first submit button) and closed without saving (settings Confusing 1).
- Buttons that act (Update game data, Use this one, Keep it too, Delete..., Uninstall WTFTD...) are just buttons among the rows; since fields save at once too, nothing in the dialog waits for anything else (settings Confusing 2).
- An error from a change shows under that control as `.field.err` (foundation 3.5): the dialog is its home (foundation 3.3). If the dialog is already closed when the answer comes, it is a toast.
- Language is the one change that reloads: the page reloads at once **on the page in use** (`reloadOnPage()`), not on Vehicles (settings Confusing 21). Its help line says so.

If the owner keeps Save / Cancel instead, only this part changes: the `<form method="dialog">` and `#btnSaveSettings` stay (12.1's removal of them, its two bindings and test 12.4 item 10 drop); X and Cancel become `type="button" data-close` and Save stays the only submit, so Enter saves (the Enter fix holds in both answers, guarded by test 12.4 item 9); `saveSettings()` stays and puts its errors under their fields after Save; the head line `settings.live` and the Done button go. The cost of that answer stays: X, Esc and Cancel still leave without saving, and the buttons that act at once (Update game data, Use this one, Keep it too, Delete) stay mixed with fields that wait for Save. Everything else in section 6 (sections, summaries, cards, arming, the server change of 12.5) is the same in both.

### 6.2 Wireframe (all sections folded, as it opens)

```
+-- (gear) Settings -------------------------------------------------------- [x] --+
| Changes are saved as you make them.                                              |
|                                                                                  |
|  >  General                         English · Dark                               |
|  >  War Thunder                     D:\SteamLibrary\steamapps\common\War Thunder |
|  >  Start and close                 Start minimized, Close WTFTD when War Thu... |
|  >  Game data                       Your installed game 2.51.0.12 · automatic... |
|  >  Custom vehicles                 On · default hosts                           |
|  >  Help and feedback               WTFTD 0.34.2 · Up to date                    |
|  >  Uninstall WTFTD                 Delete what WTFTD put on this PC             |
+------------------------------------------------------------------------- [Done] -+
```

- Width: the default 560 px. Body scrolls; head and foot stay.
- Each section is `<details class="step" data-sec="...">` with `<summary class="step-head">` = title (16 px 700) + summary (13 px muted, right, ellipsis, full text in its tooltip) + chevron (foundation 4.12, CSS only, CSP-safe). Several can be open at once. Which sections are open is not stored (foundation 4.12).
- All folded on a plain open. `openSettings(sec)` opens one section, scrolls it into view, focuses its first control and flashes it 1.6 s (today's flash, generalised from `#setSource` to the section). `sec` is one of the seven `data-sec` values: `general`, `game`, `start`, `source`, `cdk`, `help`, `uninstall`. `openSettings()` with no section (or with a click event, as today's callers pass) opens it folded.

Entry points (every jump into Settings from anywhere in the app is one of these):

| From | Call | Opens |
|---|---|---|
| top-bar Settings | `openSettings()` | all folded |
| Game button "War Thunder not found" | `openSettings('game')` | War Thunder, folder focused |
| Game data menu foot | `openSettings('source')` | Game data |
| Update banner "Read my game instead" | `openSettings('source')` | Game data |
| welcome screen, "Set War Thunder's folder" | `data-open-settings="game"` | War Thunder, folder focused |
| the no-game block "Set War Thunder's folder" (Mods, My missions, the 3D view, Flight data, My battles) and the reason lines of Launch and the Test bench (section 11.2) | `data-open-settings="game"` | War Thunder, folder focused |
| "Open Settings" (`action.openSettings`) where custom vehicles are off (Prepare's Loadout note, today `loadout.note`) | `data-open-settings="cdk"` | Custom vehicles |
| "Open Settings" (`action.openSettings`) where the game data must be updated (Weapon catalogue without data, `arm.noData`; My weapons without a base value, `myw.noBase`) | `data-open-settings="source"` | Game data |

Every `data-open-settings` click goes through one delegated `document` listener in `bindSettings()` (11.2); places bind nothing.

### 6.3 Section 1: General (`data-sec="general"`)

Summary: "{language name} · {theme}" e.g. "English · Dark", "Français · Comme le système".

| Control | Label EN / FR | Control | Help EN / FR | Saves |
|---|---|---|---|---|
| Language `#setLang` | Language / Langue | select, the 11 languages from `locales/index.json` | "WTFTD reloads in the new language. Translations other than English are machine-assisted: corrections are welcome on GitHub." / "WTFTD se recharge dans la nouvelle langue. Les traductions autres que l'anglais sont faites avec l'aide d'une IA : les corrections sont les bienvenues sur GitHub." | `lang`, `wtftd.lang`, then `reloadOnPage()` |
| Theme `#setTheme` | Theme / Thème | `.seg` of 3: Dark / Light / Same as system (Sombre / Clair / Comme le système) | "The sun and moon button switches dark and light at once. Default: Dark." / "Le bouton soleil et lune bascule entre sombre et clair. Par défaut : Sombre." (the help line ends with the default, foundation 4.11) | `theme`, `wtftd.theme`, `applyTheme()` at once |

Why a `.seg` for the theme: 3 short options (foundation 4.10), all visible; today a select that waited for Save while the top-bar toggle applied at once (settings Confusing 7).

### 6.4 Section 2: War Thunder (`data-sec="game"`)

Summary: the folder in use (`status.gameDir`), or "Not found yet" / "Pas encore trouvé" in warn colour.

| Control | Label EN / FR | Control | Help EN / FR | Saves |
|---|---|---|---|---|
| Folder `#setGameDir` | War Thunder folder / Dossier de War Thunder | text field (placeholder per OS, as today) + ghost `btn-sm` **Find it automatically** / **Le trouver automatiquement** (shown when the field is not empty: empties it and saves) | found: "Detected: {path}" / "Détecté : {path}" (`#setGameDirHint`); empty and not found: "Leave empty to find it automatically (Steam and standalone)." / "Laissez vide pour le trouver automatiquement (Steam et standalone)." | `gameDir` on change (blur or Enter). Then `renderStatus()`, the Steam row, the source cards and (with data) `refreshMissions()` are refreshed; on the welcome screen `renderOnboardInfo()` |
| Error | - | `.field.err` under the field | "Pick a folder on this PC, not on a network path." / "Choisissez un dossier sur ce PC, pas sur un chemin réseau." · "This folder doesn't look like a War Thunder install." / "Ce dossier ne ressemble pas à une installation de War Thunder." | nothing saved, the old folder stays |

"Find it automatically" is this setting's Reset (foundation 4.11: the default is "empty = detect").

### 6.5 Section 3: Start and close (`data-sec="start"`, the element keeps `id="setWindow"`)

Summary: the labels of the options that are on, joined by ", " (ellipsis, full text in the tooltip); "Nothing automatic" / "Rien d'automatique" when none; "Needs Windows or Linux" / "Demande Windows ou Linux" when the platform offers none (macOS).

| Control | Label EN / FR | Control | Help or reason when unavailable | Gate (unchanged) |
|---|---|---|---|---|
| Steam line `#rowSteam` (moved here from under the folder) | Start WTFTD with War Thunder from Steam / Lancer WTFTD avec War Thunder depuis Steam | read-only line `#setSteam` + ghost **Copy** `#btnSteamCopy` (label turns "Copied" / "Copié" for 1.5 s) | "Paste this line in Steam: War Thunder > Properties > General > Launch options." / "Collez cette ligne dans Steam : War Thunder > Propriétés > Général > Options de lancement." + in-row fold `<details class="more">` **More** / **En savoir plus** (`action.more`; a page's "How it works" fold is `details.help` with `settings.howto`, foundation 5.4): "Steam then starts the game and WTFTD with it (or brings the open one forward), and still counts your play time. Empty Steam's field to stop." / "Steam lance alors le jeu et WTFTD avec (ou ramène celui déjà ouvert), et compte toujours votre temps de jeu. Videz le champ de Steam pour arrêter." | shown only when `status.steamLaunch` (Steam copy of the game on Windows or Linux), as today |
| `#setLaunchGame` | Open War Thunder when WTFTD opens, if it isn't running / Ouvrir War Thunder à l'ouverture de WTFTD, s'il n'est pas lancé | switch | off platform: "Needs Windows or Linux." / "Demande Windows ou Linux." | `status.flight` |
| `#setCloseWithGame` | Close WTFTD when War Thunder closes / Fermer WTFTD quand War Thunder se ferme | switch | "Needs Windows, or Linux with X11." / "Demande Windows, ou Linux avec X11." | `status.windowControl` |
| `#setStartMinimized` | Start minimized / Démarrer réduit | switch | same as above | `status.windowControl` |
| `#setTray` | Minimize to the notification area / Réduire dans la zone de notification | switch | "Needs Windows." / "Demande Windows." | `status.platform === 'win32'` |

Each switch saves its key at once (`launchGame`, `closeWithGame`, `startMinimized`, `trayMinimize`); `__main__.py` reads them through `wanted(...)`, so nothing else changes.

Why: today the block and its rows vanish by platform with no word (settings Confusing 10), and the Steam line, which is about starting WTFTD with the game, sat under the folder field with a 4-line hint (Confusing 9). An unavailable option is now shown disabled with its reason, as the data sources already are.

### 6.6 Section 4: Game data (`data-sec="source"`, the cards' container keeps `id="setSource"`)

Summary: "{name of the data in use} {version} · automatic updates" / "· manual updates" ("Votre jeu installé 2.51.0.12 · mises à jour automatiques").

```
v Game data                                Your installed game 2.51.0.12 · automatic updates
   WTFTD reads vehicles, weapons and maps from one of these. It can keep both and switch in one click.
   +--------------------------------------------------------------------------------+
   | Your installed game                                              [In use]      |
   | Data version 2.51.0.12 · built 17/11/2026                                      |
   | No download: WTFTD unpacks the game's own files on this PC (about 650 MB ...)       |
   |                                                       [(refresh) Update game data] |
   | (raw log #updateLog while it runs)                                             |
   +--------------------------------------------------------------------------------+
   +--------------------------------------------------------------------------------+
   | Community datamine                                               [Kept, ready] |
   | Data version 2.51.0.20 · built 16/11/2026                                      |
   | about 1 GB from GitHub with Git, a few minutes. Works without the game ...          |
   | The datamine's download is still on this PC (about 1.2 GB) ...  [Delete the download] |
   |                                                    [Delete]  [Use this one]    |
   +--------------------------------------------------------------------------------+
   (o) Update the game data when the game is patched (checks every 3 hours)
```

Card states (one function `renderSources()` replaces `renderKeep()`; the welcome screen's `renderSource()` is unchanged):

| Card state | Badge (EN / FR) | Buttons | Calls |
|---|---|---|---|
| in use | In use / Utilisée (`.chip.ok`) | **Update game data** / **Mettre à jour les données du jeu** (`#btnUpdate`, moved into this card; `#dataVersion` and `#updateLog` with it) | `startUpdate(#updateLog, #btnUpdate)` as today, then `reloadOnPage()` (today `location.reload()`, which lands on Vehicles) |
| the other, built | Kept, ready / Gardée, prête (`.chip`) | **Use this one** / **Utiliser celle-ci** (primary of the card) · **Delete** / **Supprimer** (`.btn-danger`, armed: `armed('settings:source')`) | `data-switch` then `reloadOnPage()` · `dev-remove` then `api('status')`, cards repainted |
| the other, being built (`api('dev').running`) | Being built: {n} % / En construction : {n} % (`.chip.info`) | **See progress** / **Voir l'avancement** (`data.menu.progress`) | closes Settings, `showView('changes')` (its `#chDev` line shows the progress) |
| the other, not kept | - | **Keep it too** / **La garder aussi** + "Built apart in a few minutes, then one click switches" | `dev-build`, then the card shows "Being built" |
| not available here | disabled card, reason as sub line | - | reasons `source.issue.python` (unchanged) and `source.issue.game` (rewritten, section 13) |
| datamine card, extra row when `status.datamineCopy && data.source === 'game'` (`#rowDatamine`, moved inside) | - | **Delete the download** / **Supprimer le téléchargement** (armed: `armed('settings:datamine')`) + "The datamine's download is still on this PC (about 1.2 GB). Downloaded again if you go back to the datamine." | `remove-datamine` (today deletes on the first click) |

Armed buttons here follow foundation 4.15: the first click turns the button into "Click again to delete" (`action.armDelete`, `.btn-danger-solid`), drawn by `renderSources()` from `isArmed(key)`; it disarms after 4 s, when focus leaves the section, or when the dialog closes.

Below the cards: switch `#setAutoUpdate` "Update the game data when the game is patched (checks every 3 hours)" / "Mettre à jour les données du jeu après un patch (vérification toutes les 3 heures)", saves `autoUpdate` at once. Off: the banner offers [Update game data] (unchanged server behaviour).

The in-use card never offers Delete: what is in use can't go (today a locked tick explained only in a tooltip, `source.keepFirst`). To drop the one in use: **Use this one** on the other, then **Delete** on the old one once it has become "the other". Two plain steps instead of "untick + Save" doing switch, delete and reload in one go.

Why: the same words as the top-bar menu, every state visible, each verb does one thing (settings Confusing 5, 23).

First launch: the section shows one line instead of cards: "The welcome screen gets the game data first." / "L'écran d'accueil récupère d'abord les données du jeu."

### 6.7 Section 5: Custom vehicles (`data-sec="cdk"`)

Summary: "Off" / "Désactivés"; or "On · default hosts" / "Activés · hôtes par défaut"; or "On · {n} host(s) chosen" / "Activés · {n} hôte(s) choisi(s)".

| Control | Label EN / FR | Control | Help EN / FR | Saves |
|---|---|---|---|---|
| `#setCdk` | Use custom vehicles / Utiliser les véhicules personnalisés | switch, on by default | "Test any vehicle, even one you don't own, and change its characteristics. WTFTD only adds files to the game, never replaces one. Not endorsed by Gaijin: at your own risk." / "Essayez n'importe quel véhicule, même non possédé, et changez ses caractéristiques. WTFTD ajoute seulement des fichiers au jeu, n'en remplace aucun. Non approuvé par Gaijin : à vos risques." + in-row fold **More** (`action.more`): "The game loads your vehicle in place of a host vehicle you own (War Thunder's userVehicles, files in content/pkg_local)." / "Le jeu charge votre véhicule à la place d'un véhicule hôte que vous possédez (userVehicles de War Thunder, fichiers dans content/pkg_local)." | `cdk`; then `if (S.sel) renderDrawer()` (as today) |
| Host vehicles `#setHosts` | Host vehicles / Véhicules hôtes | 5 selects (Ground, Aircraft, Helicopters, Boats, Ships), owned first then others (as today). The empty option now reads **"Default: {vehicle}"** / **"Par défaut : {vehicle}"** (from `status.cdk.defaultHosts`), not a long dash. Warning under a host not marked owned (as today, rewritten). | "The game loads your test vehicle in place of one you own: pick one you own for each type. Reserve vehicles are owned." / "Le jeu charge votre véhicule d'essai à la place d'un véhicule que vous possédez : choisissez-en un possédé par type. Les véhicules de réserve sont possédés." | `hosts` (the whole object, as today) on any change; `hostWarnings()` |
| Aircraft and helicopters `#setAirMethod` | Aircraft and helicopters / Avions et hélicoptères | `.seg` of 2: As new aircraft / In place of a host (Comme nouveaux appareils / À la place d'un hôte) | "As new aircraft needs no host (pkg_user). In place of a host uses the host vehicle of its type (userVehicles). Default: As new aircraft." / "Comme nouveaux appareils n'a pas besoin d'hôte (pkg_user). À la place d'un hôte utilise le véhicule hôte de son type (userVehicles). Par défaut : Comme nouveaux appareils." | `airMethod` |
| `#btnCdkCleanup` | **Delete custom vehicle files** / **Supprimer les fichiers des véhicules personnalisés** (armed: `armed('settings:cdkFiles')`, same look and timing as 6.6; disabled when the count is 0) + `#cdkFiles` "{n} file(s) in the game folder" | `.btn-danger` | "Missions with custom vehicles stop working until you create them again." / "Les missions avec véhicules personnalisés ne marchent plus jusqu'à ce que vous les recréiez." | `cdk-cleanup` (today on the first click) |

Hosts and aircraft method are disabled while custom vehicles are off, with "Used only with custom vehicles on." / "Utilisé seulement avec les véhicules personnalisés activés." (the server reads `airMethod` and the hosts only when `cdk_enabled()`; today the method shows even with custom vehicles off, settings Confusing 8).

First launch (`S.vehicles` empty): the host selects are replaced by "Host vehicles can be chosen once the game data is ready." / "Les véhicules hôtes se choisissent une fois les données du jeu prêtes."

### 6.8 Section 6: Help and feedback (`data-sec="help"`)

Summary: "WTFTD {v} · Up to date" / "· WTFTD {new} is available" (accent) / "WTFTD {v}" when the check did not answer.

| Row | EN | FR | Action |
|---|---|---|---|
| How it works (`settings.howto`) | "WTFTD writes a mission file into War Thunder's UserMissions folder. In the game: Single missions > User missions > your mission." | "WTFTD écrit un fichier de mission dans le dossier UserMissions de War Thunder. Dans le jeu : Missions solo > Missions utilisateur > votre mission." | - |
| Guide | **Read the guide on the wiki** | **Lire le guide sur le wiki** | `openUrl(repo + '/wiki')` (the server's open-url already allows every page under the repo) |
| Keyboard | "Keyboard: {key} searches a vehicle, Esc closes a dialog or the preview." | "Clavier : {key} recherche un véhicule, Échap ferme une fenêtre ou l'aperçu." | - |
| Feedback | "Found a bug or have an idea? Tell us on GitHub (a free account is needed)." + **Report a bug** `#btnReportBug`, **Suggest an idea** `#btnSuggest`, **Support WTFTD** `#btnSupport2` (heart) | (existing FR, "vous") | open the Feedback dialog on that kind; Ko-fi |
| Version `#appVersion` | "WTFTD 0.34.2 · Up to date" or "... · WTFTD {v} is available" + [Update to {v}] | "WTFTD 0.34.2 · À jour" ... | `updateApp()` or the release page |

Icons: the bug button loses its `x` icon and the idea button its `star` (x means Close, star means Favourite; foundation 4.4).

Why Feedback and Support stay in two places: the top-bar icons are the quick way and hide on narrow windows; this section is their worded home and the only one on a phone-width window (settings Confusing 11 answered, not removed).

### 6.9 Section 7: Uninstall WTFTD (`data-sec="uninstall"`)

Summary: "Delete what WTFTD put on this PC" / "Supprimez ce que WTFTD a mis sur ce PC" (`settings.sum.uninstall`; "Delete" because files are destroyed, foundation 5.1).
Body: `uninstall.settingsHint` + **Uninstall WTFTD...** `#btnUninstall` (`.btn-danger`), opens the Uninstall dialog (section 10.1). Last on purpose: the only destructive section.

### 6.10 Settings before the game data exists

Today only the gear and Save are bound on the welcome screen, so Update, Uninstall, Remove, Copy and Feedback do nothing and the host lists are empty (settings Confusing 20). Now `bindSettings()` runs in `boot()` before the welcome-screen return, once, for both paths:

- General, War Thunder, Start and close, Custom vehicles (switch and method), Help and feedback, Uninstall: work.
- Game data: the "welcome screen gets the game data first" line.
- Host vehicles: the "once the game data is ready" line.
- Any saved change calls `renderOnboardInfo()` (as `saveSettings` does today), so setting the folder makes "Read my installed game" available on the welcome screen at once.

---

## 7. Keyboard shortcuts

The rules are the foundation's (2.6); this table is how the shell implements them.

| Key | Does | Change |
|---|---|---|
| Ctrl K (⌘ K on macOS) | `showView('vehicles')` unless the page is My setups (`setups`, filtered by the same field, so the user stays on the list), then focus and select `#search`. In AI unit mode it does nothing: the handler returns at once when `S.ai`. | the hint shows "⌘ K" on macOS (`#kbdSearch` set in `boot()` from `status.platform`); it is also in the search tooltip and in Settings > Help and feedback (today hidden below 1500 px and wrong on macOS) |
| Typing in the search | filters vehicles; switches to Test drive > Vehicle from any page but Vehicle and My setups; impossible in AI unit mode (`#search` disabled with `body.ai-on`) | new (section 2) |
| Escape | in this order (foundation 2.6): close the Game data menu; if a dialog is open, the dialog handles it (native close; nothing is lost in Settings now); if a key capture runs (My overlay's key fields), cancel the capture (Backspace and Delete remove the key); if focus is in an input, select or textarea, nothing (the search clears natively); AI unit mode: Cancel (`aiEnd(false)`, the editor comes back); Prepare with "Show every section" on: turn it off; step 1 with the Filters sheet open (narrow windows): close the sheet; step 1 with the preview open: close the preview. Pages never close on Escape. | foundation |
| Any programmatic page change in AI unit mode (a toast's "Open {name}", "See progress", "Open in Test drive") | `showView` cancels the AI unit loadout and stays on Map (foundation 6.1 item 1); the target is ignored | foundation |
| Enter in a form dialog | the primary (Name prompt: Save). Every X and Cancel is `type="button" data-close`. | foundation 3.3 |
| Enter in Settings' folder field | saves the folder | was: closed Settings without saving |

---

## 8. Toasts

`toast({ title, sub, err, actions, ms })` keeps its signature and every caller. The rules are the foundation's (4.14); this place implements them once, in `toast()`.

- Place: bottom centre (unchanged). New: raised above the Test drive sticky foot when one is visible, so a toast never covers Create mission: `body:has(.layout.drawer-page), body:has(.view:not(.hidden) .td-foot) { --toast-bottom: calc(var(--foot-h) + 12px) }`, `.toasts { bottom: var(--toast-bottom, 22px) }`. `--foot-h` is the foundation's (4.3), so a foot that grows on a narrow window lifts the toasts with it.
- Content: icon (check, or x for an error), title (60 characters at most), optional sub, at most two actions (first may be primary), X always. Texts never say where a button is by position.
- X gets `title` and `aria-label` "Close" (`action.close`; today unnamed). Each toast gets `role="status"`, an error toast `role="alert"`.
- Durations: 6 s plain (default, unchanged); 10 s with Undo (callers pass it, foundation 4.15); **10 s for errors** (`toastErr`, today 6 s); 0 (stays) for running work (app download) as today.

Toasts and open dialogs. An open modal `<dialog>` sits in the browser's top layer, so a toast in `body` is drawn under its backdrop with dead buttons (today the map editor's "copied" and "Vehicles by BR applied" toasts are already invisible, and so is every Import or Settings error). One rule, whoever raised the toast:

- Before a toast shows, `#toasts` is appended to the topmost open dialog: `document.activeElement?.closest('dialog[open]') || [...$$('dialog[open]')].pop() || document.body` (a modal makes the rest inert, so focus is in the topmost one). With no dialog open it goes back to `body`.
- One capture `close` listener on `document` moves `#toasts` to the next host when a dialog closes, so a live toast (an Undo) is not hidden with its dialog.
- `.modal` never gets a `transform`, `filter` or `backdrop-filter` (it would become the containing block of the fixed `#toasts`); the 0.18 s `pop` animation's transform is harmless.
- The toast's X loses `data-close` and carries `data-tclose` (its own click handler tests that instead). Reason: the global handler `document.addEventListener('click', e => e.target.closest('[data-close]')?.closest('dialog')?.close())` (app.js:103) would otherwise close the dialog that now holds the toast, so dismissing a toast in the map editor would close the editor. Toast buttons carry no other attribute a dialog's own delegated click handler reads.
- A message caused by a dialog still shows in that dialog where it has a home: Import's `#importErr`, Share's "Copied" and "Saved to Downloads" labels, the Steam line's "Copied", Settings' field errors, the Uninstall failure line, the weapon editor's `myw.fixFirst` and `myw.noChange` lines in its foot. A toast is for what happens after or beside the dialog (an Undo, copied, applied).

---

## 9. First-launch welcome (`#onboard`)

Kept as is: language select switching in place, logo, title, source choice (Read my installed game by default when possible / Download the community datamine, disabled with the reason), "Here is what it will do", where files go, every download source, no tracking, **Accept and read the game files** / **Accept and download** (the primary), progress bar with step and time left, raw log only on error, resume after reload, toast and reload when done. Nothing is downloaded before Accept.

Changes:
1. The top bar around it: places and search visibly disabled, the sub-bar empty; Feedback, Support, Theme and all of Settings work (sections 1.5, 6.10).
2. When War Thunder isn't found, the "War Thunder's folder" line of the info box ends with a ghost `btn-sm` **Set War Thunder's folder** / **Indiquer le dossier de War Thunder** (`action.setGameDir`, `data-open-settings="game"`, the same button as the no-game block). Today the text says "set it in Settings" with no way there but the gear.
3. Texts: "Settings > Uninstall WTFTD deletes all of it." / "Paramètres > Désinstaller WTFTD supprime tout cela." and "not found yet: set it in Settings > War Thunder" / "pas encore trouvé : indiquez-le dans Paramètres > War Thunder"; French moves from "tu" to "vous" (section 13).
4. After the data is built, `startUpdate` reloads with `reloadOnPage()` (lands on Test drive > Vehicle, as today in practice).

```
+--------------------------------------------------- (globe) Language [English v] -+
|                                   [logo]                                         |
|                              Welcome to WTFTD                                    |
|  First launch: WTFTD needs the game data to build its database on your PC.       |
|  Choose where it comes from:                                                     |
|  ( ) Read my installed game     No download: ...                                 |
|  ( ) Download the community datamine   about 1 GB from GitHub ...                     |
|  Here is what it will do:                                                        |
|  +----------------------------------------------------------------------------+  |
|  | Where WTFTD keeps its files                                                 | |
|  |  - Its own folder: ...                                                      | |
|  |  - War Thunder's folder (not found yet: set it in Settings > War Thunder)   | |
|  |    [Set War Thunder's folder]                                               | |
|  |  - Settings > Uninstall WTFTD deletes all of it.                            | |
|  | What it downloads, and from where ...                                       | |
|  +----------------------------------------------------------------------------+  |
|                    [(check) Accept and read the game files]                      |
+----------------------------------------------------------------------------------+
```

---

## 10. Dialogs of this place

All follow foundation 3.3: X in every head (`type="button" data-close`, tooltip "Close"), optional non-closing actions on the left of the foot, then Cancel, then the one primary on the right; destructive primary `.btn-danger-solid`.

Share, Import and the Name prompt are shared dialogs: every place opens them through the functions below and never redesigns them (foundation 3.3).

### 10.1 Uninstall (`#dlgUninstall`)

```
+-- (trash) Uninstall WTFTD ------------------------------------------------ [x] --+
| Choose what to delete from this PC.                                              |
| [ ] Everything            Every part below: nothing of WTFTD is left.            |
| [ ] Custom vehicle files in the game     12 file(s) ...                          |
| [ ] Missions created by WTFTD            8 mission(s) ...                        |
| [ ] Mods installed by WTFTD              3 skin(s), 1 sound mod(s) ...           |
| [ ] Cache                                1.2 GB ...                              |
| [ ] Game database                        650 MB ...                              |
| [ ] Your settings and library            2 MB ... Gone for good: share first.    |
| [ ] The app itself                       C:\...\WTFTD.exe, removed once closed.  |
| War Thunder itself is never touched ...                                          |
| WTFTD closes when it's done.            (only when "The app itself" is ticked)   |
| (red line: The deletion failed: {msg})  (only after a failure)                   |
+----------------------------------------------- [Cancel] [(trash) Delete 2 parts] -+
```

- Parts, sizes, the disabled app part with its reason (source run, macOS translocation), the busy and goodbye screens, the reload or refresh after: unchanged (`UN_PARTS`, `openUninstall`, `onUninstallClick`, `/api/uninstall-info`, `/api/uninstall`).
- The primary says what it will do: "Delete {n} part(s)" / "Supprimer {n} partie(s)" (Delete, not Remove: files are destroyed, foundation 5.1); disabled at 0 (as today).
- First click arms it through `armed('uninstall', { render })`: "Click again to delete {n} part(s)" / "Cliquez encore pour supprimer {n} partie(s)" (`.btn-danger-solid`); it disarms after 4 s, when focus leaves the parts list, on any tick change (the count changed), or when the dialog closes (today: no timeout, and the label change was the only sign; settings Confusing 12).
- A failure shows as a red line in the dialog (`uninstall.failed`), its home in the dialog (foundation 3.3).
- X and Cancel move from `data-un-close` to `data-close` (the global handler), and the `data-un-close` branch of `onUninstallClick` goes.
- "Mods installed by WTFTD" part and its "kept while the game runs" error toast (shown after the dialog closes): unchanged.
- After a removal on the first-launch screen, `refreshMissions()` runs only when data exists.

### 10.2 Feedback (`#dlgFeedback`)

```
+-- (chat) Feedback ------------------------------------------------------- [x] --+
| [ Report a bug | Suggest an idea ]                                              |
| What happened?                                                                  |
| [                                                                         ]     |
| GitHub opens with the form filled in: you read it, then send it yourself ...    |
| Filled in for you: WTFTD 0.34.2 · 2.51.0.12, Steam, game, win32 · Tiger II (H)  |
+---------------------------------------------------- [Cancel] [(ext) Open on GitHub] -+
```

- New: the X. Cancel becomes `type="button" data-close`. "Open on GitHub" stays `type="button"` with its own validation ("Write a few words first" through `setCustomValidity`, shown by the browser next to the field) and closes itself after opening the issue form. Enter in the text area is a new line.
- Fields filled in, 3000 characters, the share code of the current setup (Prepare's or the previewed vehicle's `S.cfg`) under 2000 characters: unchanged.
- Bound before the game data exists (section 12.3), so it works on the welcome screen.

### 10.3 Name prompt (`#dlgPrompt`)

```
+-- Name of this setup ---------------------------------------------------- [x] --+
| [Tiger II (H) · Stock                                                    ]      |
| (Type a name first)       <- only if Save is pressed with an empty name         |
+---------------------------------------------------------------- [Cancel] [Save] -+
```

- `promptText(title, value, okLabel = t('action.save'))`: callers that rename pass `t('action.rename')` "Rename" / "Renommer" (the shared key; `variant.rename` is left unused), so the button says what happens (today always "Save").
- X and Cancel `type="button" data-close`; Save is the only submit (`value="ok"`, kept: `promptText` reads `returnValue`). Enter = Save natively, so the `onkeydown` workaround and its comment go.
- **Bug fix:** `promptText` sets `dlg.returnValue = ''` before `showModal()`. `returnValue` survives between openings and Escape or `close()` without a value don't reset it, so after one saved name a later prompt closed with Escape (and now with X) would still resolve with the typed name. One line, safe either way.
- The input is `required` with the app's message "Type a name first" / "Tapez d'abord un nom" (today an empty Save closes and silently saves nothing).
- Callers unchanged: Save to my library (setup), Save to my library (mission pair), save or rename a loadout, save or rename a saved map.

### 10.4 Share (`#dlgShare`)

```
+-- (share) Share --------------------------------------------------------- [x] --+
| Setup · Tiger II (H) · Stock                                                    |
| Send this code or the .wtftd file to a friend. In WTFTD, they press Import in   |
| My library and paste it or open the file.                                       |
| [WTFTD1.zVTLbtswEP2VhZZ...                                               ]      |
+----------------------------------------------- [(save) Save as file] [Copy code] -+
```

- Show-only dialog: X, no Cancel; actions in the foot, Copy code primary (foundation 3.3). Today both buttons sit in the body.
- Kind words: "Setup" / "Configuration" (was "Vehicle": the item lives in My setups), Map, Mission, Challenge.
- The text is the shared `share.text` with `{where}` (its EN and FR are in foundation 3.3 and 5.4). It can't be a static `data-i18n` any more: the existing `<p>` loses its `data-i18n`, gets the id `#shareHow`, and `openShareObj` fills it with `t('share.text', { where: t('place.library') })` each time it opens the dialog.
- **Copy code** turns into "Copied" / "Copié" (`action.copied`) for 1.5 s (as `#btnCopyPreview` does), instead of a toast. **Save as file** turns into "Saved to Downloads" / "Enregistré dans Téléchargements" (`share.fileSavedShort`) for 2 s instead of the `share.fileSaved` toast. Copy loses the `check` icon (check means done).
- Code format `WTFTD1.` + deflate-raw base64url, file `<name>.wtftd`, code selected on open: unchanged. Every place opens it with `openShareObj(obj, label)` (or `openShare(cfg)` for a setup); callers unchanged: Prepare, My setups, My maps, My missions, Challenges.

### 10.5 Import (`#dlgImport`)

```
+-- (import) Import ------------------------------------------------------- [x] --+
| Paste a code a friend sent you, or open a .wtftd file. A War Thunder user       |
| mission (.zip or .blk) works too: its mission, map and vehicle come in.         |
| Setups go to My library > My setups, maps to My library > My maps, missions to  |
| My library > My missions, challenges to My library > Challenges.                |
| [WTFTD1....                                                              ]      |
| (red line: This is not a WTFTD code.)                                           |
| You can also drop a file anywhere on the window.                                |
+-- [(folder) Open a file...]                                  [Cancel] [Import] -+
```

- Opened by the Import button in the head of My setups, My maps, My missions and Challenges (`#btnImport`, `#btnImportMaps`, `#btnImportMissions` unchanged; `#btnImportChallenges` new, in Challenges' head, bound by My library to `openImport`). New `import` icon (foundation 4.4: share no longer means import).
- The text says up front where each kind lands, in one line `#importWhere` (new paragraph under `share.importText`): `openImport()` fills it with `t('share.importWhere', { setups: where('setups'), maps: where('mymaps'), missions: where('missions'), challenges: where('challenges') })`, and also empties `#importErr`. So being moved to another My library tab after an import is expected (settings Confusing 15). This is the only "where it lands" line: no other place adds one.
- Routing by kind, the War Thunder mission import (1.4 MB limit, `/api/map-import`, map + setup + mission tagged `imported:<sid>`, replace on re-import), unknown vehicle or map refusals: unchanged (`importShared`, `importGameMission`, `addImportedMissions` in library.js).
- **Errors show in the dialog** in a new `#importErr` line (`.field.err` style) when the dialog is open; a file dropped on the window (no dialog) still gets the toast. Today every Import error is a toast behind the modal backdrop, so a bad code seems to do nothing.
- Success: the dialog closes, the page shows the list, the toast says "Imported: {name}" (`share.imported`) with the sub `share.importedHint.<kind>`, `{where}` = `where()` of the kind's tab (one set of four texts, section 13.4). A War Thunder mission keeps its own subs (`share.importedHint.game`, `.gameMapOnly`, `.gameNoPlayer`, texts unchanged), their `{missions}`, `{maps}` and `{vehicles}` filled with `where('missions')`, `where('mymaps')`, `where('setups')`.

---

## 11. Window-wide pieces

### 11.1 Drop a file on the window

Rules (`share.js` `bindShare`): `.wtftd` or `.json` = import a shared code; `.zip` or `.blk` = import a War Thunder mission. On the Mods page a drop goes where the current tab's Install would put it: the drop handler first calls the Mods design's `moDrop(files)` (hangar zips on Hangar scenes, `.zip` and `.blk` on Sights, `.zip` files on the other Mods tabs, all of them, one after the other) and stops when it took any: `if (!$('#view-mods').classList.contains('hidden') && moDrop(files)) { e.preventDefault(); return; }`, still synchronous before any `await`, so `preventDefault` works. Today a dropped hangar zip or sight pack fails on Mods and a `.blk` sight imports a mission. Everywhere else the rules are unchanged.

New: while a file is dragged over the window, a full-window overlay says what releasing will do. A drag does not reveal file names before the drop, so the text follows the page and the Mods tab, the same choice `moDrop` makes:

| page | overlay text EN / FR | key |
|---|---|---|
| Mods, Hangar scenes tab | Drop to install these hangar scenes / Déposez pour installer ces décors de hangar | `share.dropHangars` |
| Mods, Sights tab | Drop to add these sights / Déposez pour ajouter ces viseurs | `share.dropSights` |
| Mods, any other tab (WT Live, Skins, Sounds, Mod vehicles: `moDrop` takes `.zip` files there too) | Drop to install these mods / Déposez pour installer ces mods | `share.dropMods` |
| any other page | Drop to import into My library / Déposez pour importer dans Ma bibliothèque | `share.dropImport` |

`dragenter` with files adds `body.dropping` and sets the text; `dragleave` with no `relatedTarget`, or `drop`, removes it. CSS only for the look. Why: today the gesture is invisible and imports at once (settings Confusing 14, shell Confusing 25). The Mods tabs also say it under their Install button (`mo.dropHint`, `mo.dropHintSight`, Mods design).

### 11.2 "War Thunder wasn't found" block (shared)

One helper for everything that needs the game folder (foundation 3.5): `noGameHTML(extraKey?)` returns the empty-state layout (`.empty`: icon, sentence, one secondary button) with:

- the sentence "War Thunder wasn't found on this PC." / "War Thunder est introuvable sur ce PC." (`game.notFound`);
- when the page needs to say more, one extra muted line `t(extraKey)` under it (My missions: missions can't be created or listed);
- the secondary button **Set War Thunder's folder** / **Indiquer le dossier de War Thunder** (`action.setGameDir`) carrying `data-open-settings="game"`: Settings opens on its War Thunder section with the folder field focused.

Used by Mods (every tab but WT Live), My missions, the 3D view, Flight data and My battles. Launch's reason line and the Test bench's (`#bnCreateWhy`), lines beside a disabled Create mission and not blocks, write the same sentence and the same button. An entry that needs the folder stays enabled and opens its page or dialog, which then shows the block (the preview's 3D tile, the catalogue, Skins and My weapons alike): never a disabled control whose reason is only a tooltip (`model.needGame` goes).

Any other jump into Settings is a button **Open Settings** / **Ouvrir les paramètres** (`action.openSettings`) with `data-open-settings="cdk"` or `"source"` (6.2).

One delegated `document` click listener in `bindSettings()` handles every `[data-open-settings]`: `openSettings(el.dataset.openSettings)`. Place designers call the helper or write the attribute; they bind nothing. Gone from every place: `game.noFolder`, `settings.open`, `library.noGame`, `data-mosettings`, `data-act="cdkSettings"`, and any id map of their own for Settings parts.

### 11.3 Page-level things kept exactly

- `<title>`: unchanged character for character. It must keep starting with "WTFTD", space, U+2014 (em dash), space, "War Thunder": `wtftd/tray.py` and `wtftd/xwindow.py` find the app window by it (tray, start minimized, close with the game, window place; `tests/test_platform.py` checks it). The no-long-dash rule does not apply to it. The Cockpit popup keeps a title that doesn't match.
- `<html translate="no">` and `<meta name="google" content="notranslate">`; `__main__.py` still turns translation off in the app window's profile.
- CSP: no inline `on*=` and no inline `<script>` anywhere in `web/`. Every new control here is bound by id or by a delegated `data-*` in JS (`bindSettings`, `bindShare`, `bindAppInfo`).
- `web/locales/*.json` stay where they are with their names; the `overlay.*` keys stay (the server draws the in-game overlay words from them).
- `boot.js` (theme before first paint, reads `wtftd.theme` raw), `i18n.js` (`data-i18n` on leaf spans, `data-i18n-title` gives title and aria-label).
- `ping` every 5 s and the `/api/bye` beacon on `pagehide`.

### 11.4 `where()` for Settings paths

Foundation 2.2's `where(page)` builds "Place > Tab" from keys. This place adds `where('settings:<sec>')` = `t('settings.title') + ' > ' + t('settings.sec.<sec>')`, e.g. "Settings > War Thunder", "Paramètres > Données du jeu". Texts that send the user into Settings take it as `{where}` (section 13), so renaming a section later changes one key, not 11 sentences.

---

## 12. Implementation (safe, step by step)

### 12.1 Ids and functions: kept, moved, removed, new

| Id / function | Fate |
|---|---|
| `#status`, `#pillPlay` (last child = label), `#pillGame`, `#pillData`, `#dataMenu`, `#pillNewVersion` slot, `#btnFeedback`, `#btnSupport`, `#btnTheme`, `#btnSettings`, `#search`, `#updateBanner`, `#toasts`, `#onboard*` | kept (classes change, ids and structure kept; `#pillGame` span -> button) |
| `#btnAccount`, `#accountName` | moved to My battles' head (foundation) |
| `#missionCount`, `#modsCount` | moved to their tabs (foundation) |
| `#setLang`, `#setGameDir`, `#setGameDirHint`, `#rowSteam`, `#setSteam`, `#btnSteamCopy`, `#setSource`, `#setAutoUpdate`, `#btnUpdate`, `#dataVersion`, `#rowDatamine`, `#btnRemoveDatamine`, `#updateLog`, `#setWindow`, `#setStartMinimized`, `#setTray`, `#setCloseWithGame`, `#setLaunchGame`, `#setCdk`, `#setHosts`, `#btnCdkCleanup`, `#cdkFiles`, `#btnUninstall`, `#btnReportBug`, `#btnSuggest`, `#btnSupport2`, `#appVersion` | kept, moved into their section |
| `#setTheme`, `#setAirMethod` | kept as ids, now on a `.seg` (buttons `data-v`) instead of a `<select>`; only `openSettings`/`saveSettings` read them (checked by grep) |
| `#btnSaveSettings`, `settings.save` | **removed**. Both bindings (`bindUI` today line 661 and `showOnboarding` line 1969) go in the same commit, or `$('#btnSaveSettings')` is null, `bindUI` throws and the app is dead |
| `<form method="dialog">` of `#dlgSettings` | replaced by `<div class="modal-inner">` |
| `saveSettings()` | replaced by `saveSetting(body, field)` (one key at a time, error under its field) |
| `renderKeep()` | replaced by `renderSources()`; `renderSource()` (welcome screen) kept |
| `openSettings(part)` -> `openSettings(sec)` | kept name, `sec` one of `general game start source cdk help uninstall` (the `data-sec` values; the `'source'` part keeps working); split into `fillSettings()` (today's filling lines, reused after each save) + open/scroll/focus; no `sec`, or a click event (today's callers pass one), opens it folded. The only way into Settings for every place |
| new `bindSettings()` | every Settings, Uninstall and `data-open-settings` handler (one delegated `document` listener for all `[data-open-settings]`), bound once, called in `boot()` right after `renderStatus()` and before the welcome-screen return; the matching lines leave `bindUI` (`#btnSettings`, `#btnSteamCopy`, `#btnCdkCleanup`, `#btnUninstall`, `#dlgUninstall` x2, `#setHosts`, `#btnUpdate`, `#btnRemoveDatamine`) and `showOnboarding` (`#btnSettings`) |
| new `armed(key, { ms, render })`, `isArmed(key)`, `disarm()` | the app's one arming helper, exactly as foundation 4.15 defines it: state-based (one armed key app-wide), so a re-render (the 5 s ping, a poll, an install) neither drops nor freezes the armed label; `render` is the caller's own row or list renderer; `ms` 4000 by default (Mods' vehicle packages pass 10000); `disarm()` on `focusout` of the list holding the armed button, in `showView`, on an in-page tab or view switch, on a dialog's `close`, on any tick change in Uninstall. Built in this place's step 2 (12.2); used here with the keys `settings:source`, `settings:datamine`, `settings:cdkFiles`, `uninstall`; Mods (`MO.arm`, `MO.armTimer`), My missions (`S.missionArm`) and In battle drop their own timers and use it. No DOM-based `arm(btn, label)` is written |
| new `noGameHTML(extraKey?)` | the shared no-game block (11.2); the only producer of `game.notFound` + `action.setGameDir` markup, the reason lines of Launch and the Test bench aside |
| `dataName(m)` | extracted from `dataMenu()`, used by the menu and the cards |
| `paintGame()`, `renderStatus()` | new classes and words (section 1.3); `#pillGame` click -> `openSettings('game')` |
| `applyTheme()` | also sets `#btnTheme`'s title and aria-label (`theme.toLight` / `theme.toDark`) |
| `renderUpdateBanner()` | `openSettings('source')` for the ahead state; auto reload through `reloadOnPage()` behind the dialog/focus/`S.sel` guard; Try again on error; new words |
| `dataMenuPick()` | `build`: toast with See progress instead of `showView('changes')` |
| `startUpdate()` | `reloadOnPage()` instead of `location.reload()` |
| `promptText()` | `returnValue` reset, optional OK label (`action.save` by default, `action.rename` for a rename), `required` input, no `onkeydown` workaround |
| `toast()`, `toastErr()` | role, named X (`data-tclose`, not `data-close`), errors 10 s; `#toasts` appended to the topmost open dialog before each toast, plus one capture `close` listener on `document` that moves it to the next host (section 8) |
| Ctrl K handler, `#search` input listener (app.js) | Ctrl K returns at once when `S.ai`, skips `showView('vehicles')` on `setups`; typing switches to `vehicles` except on `vehicles` and `setups` (section 7) |
| `bindAppInfo()` (appinfo.js) | split: `bindAppInfo()` binds the buttons (called before the welcome-screen return), `watchAppVersion()` starts the check timers (called where `bindAppInfo` is today, after the data exists) |
| `renderAppVersion()` | button classes and words; also fills the Settings version line |
| `bindShare()` (share.js) | in-button Copied / Saved; drop overlay with the per-page text of 11.1; the Mods drop branch calls `moDrop(files)`; `importErr(msg)` helper used by library.js's `importShared` and `importGameMission` |
| `openShareObj()`, `openImport()` (share.js) | `openShareObj` fills `#shareHow` (`share.text` with `{where}`); `openImport` fills `#importWhere` and empties `#importErr` (10.4, 10.5) |
| `#shareHow`, `#importWhere`, `#importErr` (index.html) | new: `#shareHow` is the id given to Share's existing text `<p>` (its `data-i18n` goes); the other two are new lines in `#dlgImport` |
| `showOnboarding()` | `body.onboarding` (sub-bar empty by CSS), disabled places and search, the "Set War Thunder's folder" button |

### 12.2 Order of work (fits foundation 6.7)

1. (Foundation step 2, dialog fixes) X and `type="button" data-close` on Feedback, Name prompt, Share, Import, Uninstall; prompt `returnValue` reset, `required` and the OK label; Share and Import feet, `#shareHow`, `#importWhere`, `#btnImportChallenges` bound to `openImport`; in-dialog feedback (Copied, Saved to Downloads, `#importErr`, Uninstall failure line); `toast()` drawn in the topmost open dialog with its `close` listener. Test: `test_places.py` dialog checks (12.4).
2. Settings live: new markup (7 `details.step`), `bindSettings` (with the `[data-open-settings]` listener), `saveSetting`, `fillSettings`, `renderSources`, `armed` / `isArmed` / `disarm` (foundation 4.15), removal of `#btnSaveSettings` and its two bindings, first-launch behaviour, `bindAppInfo` split. Server tweak (12.5) in the same step. Tests: 12.4, 12.5.
3. (Foundation step 3, router and bars) top bar: places, Game and Game data buttons, update button, Feedback and Settings words, theme tooltip, account moved, narrow rules, `#kbdSearch`, search switches page, Ctrl K rules, `body.onboarding` with the empty sub-bar.
4. Update banner fixes, Data menu build toast, `startUpdate` reload, drop overlay and the Mods drop branch (with the Mods step that adds `moDrop`), toasts offset and roles, `noGameHTML()` (before the places that call it switch to it).
5. (Foundation step 7, words) every key of section 13 in the 11 locales, French "vous", long dashes removed.

Each step leaves a working app with the tests green.

### 12.3 Boot order after the change

```
boot():  status -> locales -> I18N.init/apply -> applyTheme -> #btnTheme bound -> renderStatus()
         -> bindSettings()      (new: Settings, Uninstall, data-open-settings; works without data)
         -> bindAppInfo()       (moved up: Feedback, Report a bug, Suggest, Support; no network)
         -> if (!dataReady) { showOnboarding(); return; }   (body.onboarding: places and search disabled, sub-bar empty)
         -> ... data loads, buildSidebar, bindUI (without the Settings lines), ...
         -> watchAppVersion()   (where bindAppInfo() was: the version check, after consent)
         -> showView(startView)
```

### 12.4 Tests

No existing test reads the Settings markup, the shell dialogs or the top-bar status (inventory settings Coupling 32), so this place adds its guards to the foundation's new `tests/test_places.py` (static, no browser), after the foundation's items 1-7 (the `<title>` prefix is its item 5, the empty sub-bar its item 6):

8. Every `data-i18n`, `data-i18n-ph`, `data-i18n-title` key of `index.html` exists in all 11 locales (passes today: 360 keys, none missing, checked).
9. Inside every `<form method="dialog">` of `index.html`, every `<button>` without `type="button"` has `btn-primary`, and there is at most one: Enter always means the primary (guards the Settings bug and the weapon editor's, and the future ones). Every `<dialog class="modal">` head has a `[data-close]` X, and inside each `<dialog>` the `<form>`/`</form>` and `<div>`/`</div>` counts match.
10. `#dlgSettings` contains no `<form` and no `btnSaveSettings`; `app.js` contains no `btnSaveSettings` (dropped if the owner keeps Save / Cancel, 6.1).
11. Every `openSettings('<x>')` and `data-open-settings="<x>"` literal in `web/*.js` and `index.html` names a `data-sec="<x>"` of `index.html`; no `data-un-close` or `function arm(` is left in `web/` (the other superseded hooks are the foundation's item 3).
12. Keys of this place (`settings.`, `status.`, `app.`, `theme.`, `onboard.`, `uninstall.`, `share.`, `update.`, `data.menu.`, `source.`, `search.`, `prompt.`, `game.`) have the same `{placeholders}` in all 11 locales and no long dash (today 28 long dashes in `search.placeholder`, `settings.cdkHint`, `settings.languageHint` across 10 locales; all three are rewritten in section 13). The `action.` keys are checked by the foundation's item 3.

Manual checks, in the Edge app window, in a scratchpad copy of the app (the previews write into the real `user/`):
- A toast over a modal (foundation 4.14): in the map editor, press Reset the map, then Undo on its toast: the toast shows above the editor, Undo works and the edits come back; close a toast with its X: the editor stays open; raise a toast with an Undo, then close the dialog: the toast stays visible on the page.
- Name prompt: save a setup with a name, then open the prompt again and close it with Escape, then with X: nothing is saved (the `returnValue` reset).
- Settings: type a folder and press Enter: it is saved and the dialog stays open; X, Esc and Done keep every change.
- Uninstall and the Settings deletes: the first click arms, the label comes back after 4 s, and ticking another part disarms Uninstall.

Unchanged and expected green: `test_platform` (title), `test_safety` (CSP, settings merge race), `test_uninstall` (server side untouched), `test_alarms`, `test_challenges` (`share.importedHint.challenge` keeps existing in every locale, its new `{where}` placeholder added in all 11 at once), `test_best_page` (foundation's update only).

### 12.5 Server (small, decided)

Lead's call (section 17, Q2): this change is made, with its test.

`wtftd/server.py`, route `settings`:
- Validate `gameDir` only when the request sends it (`if "gameDir" in body and ...`). Today every save re-checks the stored folder, so a folder that has since disappeared makes every other setting change fail with "This folder does not look like a War Thunder install." With one key per change this would block the theme or the language until the folder is fixed.
- Add `"code": "network"` / `"code": "notGame"` to the two 400 answers, so the page shows the translated `settings.err.*` text instead of the server's English sentence.
- Tests in `test_safety.py`: a `{"theme": "light"}` change is saved while the stored `gameDir` points to a missing folder; `{"gameDir": <not a game>}` answers 400 with `code` `notGame` and leaves the stored folder as it was.

No key of `user/settings.json` is renamed or added; `wtftd.theme`, `wtftd.lang`, `wtftd.seenRelease`, `wtftd.startView`, `wtftd.filters` keep their names and shapes.

---

## 13. Words: new and changed keys (EN / FR; the 9 other locales translated the same way)

Keys of the foundation used here and not redefined (texts in foundation 5.4): the shared keys `action.close`, `action.cancel`, `action.done` (Settings' Done), `action.save` and `action.rename` (the Name prompt), `action.delete`, `action.armDelete` (the Settings deletes), `action.launch` (Open War Thunder, top bar and toasts; no `action.openGame`), `action.openSettings`, `action.setGameDir`, `game.notFound`, `settings.howto`, `share.text`; the frame keys `status.running`, `status.notFound`; the changed texts `search.placeholder`, `status.data`, `settings.title`. Existing keys reused as they are: `action.copied`, `share.imported`; `share.fileSaved` is left unused (Save as file answers in its own label).

### 13.1 Top bar, search, game, data, app update

| key | EN | FR | note |
|---|---|---|---|
| `search.title` | Search a vehicle by name or ID ({key}) | Rechercher un véhicule par nom ou ID ({key}) | new |
| `status.notFoundHint` | Set War Thunder's folder in Settings | Indiquez le dossier de War Thunder dans les paramètres | new, tooltip |
| `status.noData` | No game data yet | Pas encore de données du jeu | changed |
| `status.dataHint` | Click to see or change where the game data comes from | Cliquez pour voir ou changer d'où viennent les données du jeu | FR "vous" |
| `status.src.game` / `.gamedev` | your game / your game · dev server | votre jeu / votre jeu · serveur de dev | FR "vous" |
| `data.menu.game` / `.gameDev` | (unchanged) | Votre jeu installé / Votre jeu installé (client du serveur de dev) | FR "vous" |
| `data.menu.buildGame` | (unchanged) | Garder aussi les données de votre jeu | FR "vous" |
| `data.menu.settings` | Game data in Settings | Données du jeu dans les paramètres | changed |
| `data.menu.building` | The other game data is being built | Les autres données du jeu sont en construction | new, toast title |
| `settings.keepBuilding` | It takes a few minutes. Then switch to it in the Game data menu. | Cela prend quelques minutes. Basculez ensuite dessus dans le menu Données du jeu. | changed, toast sub |
| `data.menu.progress` | See progress | Voir l'avancement | new, also on the Settings card being built |
| `theme.toLight` / `theme.toDark` | Switch to the light theme / Switch to the dark theme | Passer au thème clair / Passer au thème sombre | new (`theme.toggle` left unused) |
| `app.newVersionShort` | Update to {v} | Mettre à jour en {v} | changed |
| `app.downloadShort` | Download {v} | Télécharger la {v} | new |
| `app.updateNow` | Update WTFTD | Mettre à jour WTFTD | changed |
| `app.newVersionHintAuto` | You have {v}. Update WTFTD: it downloads the new version from GitHub, checks it and restarts. Your settings stay. | Vous avez la {v}. Mettre à jour WTFTD : il télécharge la nouvelle version depuis GitHub, la vérifie et redémarre. Vos paramètres sont gardés. | changed |
| `app.upToDate` | Up to date | À jour | new |

### 13.2 Update banner

| key | EN | FR | note |
|---|---|---|---|
| `update.now` | Update game data | Mettre à jour les données du jeu | changed |
| `update.autoReload` | WTFTD reloads in a moment to show them. | WTFTD se recharge dans un instant pour les afficher. | new |
| `action.retry` | Try again | Réessayer | new, a shared key (foundation 5.4: also WT Live's feed end and a page that cannot load) |
| `update.ahead` | (unchanged) | Vos données du jeu viennent du datamine communautaire ({data}), en avance sur votre jeu ({game}) : ses véhicules et ses BR sont ceux du serveur de dev. | FR "vous" |

### 13.3 Settings

| key | EN | FR | note |
|---|---|---|---|
| `settings.live` | Changes are saved as you make them. | Les changements sont enregistrés dès que vous les faites. | new (only with live saving, 6.1) |
| `action.more` | More | En savoir plus | new, summary of the shell's in-row folds `details.more` only (Steam line, custom vehicles); a page's help fold uses `settings.howto` |
| `settings.sec.general` | General | Général | new |
| `settings.sec.game` | War Thunder | War Thunder | new |
| `settings.sec.start` | Start and close | Démarrage et fermeture | new |
| `settings.sec.source` | Game data | Données du jeu | new |
| `settings.sec.cdk` | Custom vehicles | Véhicules personnalisés | new |
| `settings.sec.help` | Help and feedback | Aide et retours | new |
| `settings.sec.uninstall` | Uninstall WTFTD | Désinstaller WTFTD | new |
| `settings.languageHint` | WTFTD reloads in the new language. Translations other than English are machine-assisted: corrections are welcome on GitHub. | WTFTD se recharge dans la nouvelle langue. Les traductions autres que l'anglais sont faites avec l'aide d'une IA : les corrections sont les bienvenues sur GitHub. | changed, long dash gone |
| `theme.hint` | The sun and moon button switches dark and light at once. Default: Dark. | Le bouton soleil et lune bascule entre sombre et clair. Par défaut : Sombre. | new |
| `settings.gameDirHint` | Leave empty to find it automatically (Steam and standalone). | Laissez vide pour le trouver automatiquement (Steam et standalone). | changed ("&" gone) |
| `settings.findAuto` | Find it automatically | Le trouver automatiquement | new |
| `settings.err.network` | Pick a folder on this PC, not on a network path. | Choisissez un dossier sur ce PC, pas sur un chemin réseau. | new (with 12.5) |
| `settings.err.notGame` | This folder doesn't look like a War Thunder install. | Ce dossier ne ressemble pas à une installation de War Thunder. | new (with 12.5) |
| `settings.sum.notFound` | Not found yet | Pas encore trouvé | new |
| `settings.steam` | Start WTFTD with War Thunder from Steam | Lancer WTFTD avec War Thunder depuis Steam | changed |
| `settings.steamHint` | Paste this line in Steam: War Thunder > Properties > General > Launch options. | Collez cette ligne dans Steam : War Thunder > Propriétés > Général > Options de lancement. | changed, shorter |
| `settings.steamMore` | Steam then starts the game and WTFTD with it (or brings the open one forward), and still counts your play time. Empty Steam's field to stop. | Steam lance alors le jeu et WTFTD avec (ou ramène celui déjà ouvert), et compte toujours votre temps de jeu. Videz le champ de Steam pour arrêter. | new |
| `settings.launchGame` | Open War Thunder when WTFTD opens, if it isn't running | Ouvrir War Thunder à l'ouverture de WTFTD, s'il n'est pas lancé | changed |
| `settings.closeWithGame` | Close WTFTD when War Thunder closes | Fermer WTFTD quand War Thunder se ferme | changed |
| `settings.needDesktop` | Needs Windows or Linux. | Demande Windows ou Linux. | new |
| `settings.needWindowControl` | Needs Windows, or Linux with X11. | Demande Windows, ou Linux avec X11. | new |
| `settings.needWindows` | Needs Windows. | Demande Windows. | new |
| `settings.sum.none` | Nothing automatic | Rien d'automatique | new |
| `settings.dataHint` | WTFTD reads vehicles, weapons and maps from one of these. It can keep both and switch in one click. | WTFTD lit les véhicules, armes et cartes depuis l'une de ces sources. Il peut garder les deux et basculer en un clic. | changed (no more "Data button at the top") |
| `source.kept` | Kept, ready | Gardée, prête | new |
| `source.building` | Being built: {n} % | En construction : {n} % | new |
| `source.use` | Use this one | Utiliser celle-ci | new |
| `source.keep` | Keep it too | La garder aussi | new |
| `source.issue.game` | Not available yet: War Thunder wasn't found. Set its folder in {where}. | Pas encore disponible : War Thunder est introuvable. Indiquez son dossier dans {where}. | changed, `{where}` = Settings > War Thunder |
| `settings.update` | Update game data | Mettre à jour les données du jeu | FR changed |
| `settings.removeDatamine` | Delete the download | Supprimer le téléchargement | changed |
| `settings.removeDatamineHint` | The datamine's download is still on this PC (about 1.2 GB). Downloaded again if you go back to the datamine. | Le téléchargement du datamine est encore sur ce PC (environ 1,2 Go). Retéléchargé si vous revenez au datamine. | changed |
| `settings.autoUpdate` | Update the game data when the game is patched (checks every 3 hours) | Mettre à jour les données du jeu après un patch (vérification toutes les 3 heures) | changed |
| `settings.sum.auto` / `settings.sum.manual` | automatic updates / manual updates | mises à jour automatiques / mises à jour manuelles | new |
| `settings.dataFirst` | The welcome screen gets the game data first. | L'écran d'accueil récupère d'abord les données du jeu. | new |
| `settings.cdkEnable` | Use custom vehicles | Utiliser les véhicules personnalisés | changed |
| `settings.cdkHint` | Test any vehicle, even one you don't own, and change its characteristics. WTFTD only adds files to the game, never replaces one. Not endorsed by Gaijin: at your own risk. | Essayez n'importe quel véhicule, même non possédé, et changez ses caractéristiques. WTFTD ajoute seulement des fichiers au jeu, n'en remplace aucun. Non approuvé par Gaijin : à vos risques. | changed, long dash gone |
| `settings.cdkMore` | The game loads your vehicle in place of a host vehicle you own (War Thunder's userVehicles, files in content/pkg_local). | Le jeu charge votre véhicule à la place d'un véhicule hôte que vous possédez (userVehicles de War Thunder, fichiers dans content/pkg_local). | new |
| `settings.hosts` | Host vehicles | Véhicules hôtes | new label |
| `settings.hostsHint` | The game loads your test vehicle in place of one you own: pick one you own for each type. Reserve vehicles are owned. | Le jeu charge votre véhicule d'essai à la place d'un véhicule que vous possédez : choisissez-en un possédé par type. Les véhicules de réserve sont possédés. | changed |
| `settings.hostDefault` | Default: {name} | Par défaut : {name} | new, replaces the long-dash option |
| `settings.cdkOff` | Used only with custom vehicles on. | Utilisé seulement avec les véhicules personnalisés activés. | new |
| `settings.hostsLater` | Host vehicles can be chosen once the game data is ready. | Les véhicules hôtes se choisissent une fois les données du jeu prêtes. | new |
| `hg.hostNotOwned` | Not marked as owned in {where}: the game needs a vehicle you own. | Pas marqué comme possédé dans {where} : le jeu demande un véhicule que vous possédez. | changed, `{where}` = My game > My hangar |
| `settings.airMethod` | Aircraft and helicopters | Avions et hélicoptères | changed ("&" gone) |
| `settings.airMethod.custom` / `.userVehicles` | As new aircraft / In place of a host | Comme nouveaux appareils / À la place d'un hôte | changed |
| `settings.airMethodHint` | As new aircraft needs no host (pkg_user). In place of a host uses the host vehicle of its type (userVehicles). Default: As new aircraft. | Comme nouveaux appareils n'a pas besoin d'hôte (pkg_user). À la place d'un hôte utilise le véhicule hôte de son type (userVehicles). Par défaut : Comme nouveaux appareils. | new |
| `settings.cdkCleanup` | Delete custom vehicle files | Supprimer les fichiers des véhicules personnalisés | changed |
| `settings.cdkCleanupHint` | Missions with custom vehicles stop working until you create them again. | Les missions avec véhicules personnalisés ne marchent plus jusqu'à ce que vous les recréiez. | new |
| `settings.sum.on` / `.off` | On / Off | Activés / Désactivés | new |
| `settings.sum.hosts` / `.defaultHosts` | {n} host(s) chosen / default hosts | {n} hôte(s) choisi(s) / hôtes par défaut | new |
| `settings.howtoText` | WTFTD writes a mission file into War Thunder's UserMissions folder. In the game: Single missions > User missions > your mission. | WTFTD écrit un fichier de mission dans le dossier UserMissions de War Thunder. Dans le jeu : Missions solo > Missions utilisateur > votre mission. | changed (" > ", arrows gone) |
| `settings.wiki` | Read the guide on the wiki | Lire le guide sur le wiki | new |
| `settings.keys` | Keyboard: {key} searches a vehicle, Esc closes a dialog or the preview. | Clavier : {key} recherche un véhicule, Échap ferme une fenêtre ou l'aperçu. | new |
| `uninstall.settingsHint` | Delete what WTFTD put on this PC: everything, or only some parts. | Supprimez ce que WTFTD a mis sur ce PC : tout, ou seulement certaines parties. | changed ("Delete", foundation 5.1), FR "vous" |
| `settings.sum.uninstall` | Delete what WTFTD put on this PC | Supprimez ce que WTFTD a mis sur ce PC | new, the folded summary |

### 13.4 Dialogs, drop, first launch

| key | EN | FR | note |
|---|---|---|---|
| `uninstall.hint` | Choose what to delete from this PC. | Choisissez ce qu'il faut supprimer de ce PC. | changed ("Delete"), FR "vous" |
| `uninstall.go` | Delete {n} part(s) | Supprimer {n} partie(s) | changed, takes `{n}` |
| `uninstall.confirm` | Click again to delete {n} part(s) | Cliquez encore pour supprimer {n} partie(s) | changed, takes `{n}` |
| `uninstall.modsKept` | War Thunder is running: sound mods and config.blk stay as they are. Close it and delete this part again. | War Thunder est lancé : les mods de son et config.blk restent tels quels. Fermez-le et supprimez de nouveau cette partie. | changed ("delete"), FR "vous" |
| `uninstall.appCloses` | WTFTD closes when it's done. | WTFTD se ferme une fois terminé. | new |
| `uninstall.failed` | The deletion failed: {msg} | La suppression a échoué : {msg} | new |
| `uninstall.user` / `.userHint` | Your settings and library / {size}: settings, My library (setups, maps, missions, weapons), My hangar, the history of What changed, the Test bench results. Gone for good: share what you want to keep first. | Vos paramètres et votre bibliothèque / {size} : paramètres, Ma bibliothèque (configurations, cartes, missions, armes), Mon hangar, l'historique de Ce qui a changé, les résultats du Banc d'essai. Perdus définitivement : partagez d'abord ce que vous voulez garder. | changed (new names, "vous") |
| `prompt.empty` | Type a name first | Tapez d'abord un nom | new |
| `vehicle.saveName` | Name of this setup | Nom de cette configuration | changed (My setups) |
| `share.kind.vehicle` | Setup | Configuration | changed |
| `share.fileSavedShort` | Saved to Downloads | Enregistré dans Téléchargements | new, in-button |
| `share.importText` | Paste a code a friend sent you, or open a .wtftd file. A War Thunder user mission (.zip or .blk) works too: its mission, map and vehicle come in. | Collez le code envoyé par un ami, ou ouvrez un fichier .wtftd. Une mission utilisateur de War Thunder (.zip ou .blk) marche aussi : sa mission, sa carte et son véhicule arrivent. | changed |
| `share.importWhere` | Setups go to {setups}, maps to {maps}, missions to {missions}, challenges to {challenges}. | Les configurations vont dans {setups}, les cartes dans {maps}, les missions dans {missions}, les défis dans {challenges}. | new, the dialog's one "where it lands" line, each value from `where()` |
| `share.dropHint` | You can also drop a file anywhere on the window. | Vous pouvez aussi déposer un fichier n'importe où sur la fenêtre. | new |
| `share.dropImport` / `share.dropMods` | Drop to import into My library / Drop to install these mods | Déposez pour importer dans Ma bibliothèque / Déposez pour installer ces mods | new |
| `share.dropSights` / `share.dropHangars` | Drop to add these sights / Drop to install these hangar scenes | Déposez pour ajouter ces viseurs / Déposez pour installer ces décors de hangar | new, Mods' Sights and Hangar scenes tabs (11.1) |
| `share.importedHint.vehicle` | Find it in {where}: Choose prepares it. | Retrouvez-la dans {where} : Choisir la prépare. | changed, `{where}` added |
| `share.importedHint.map` | Find it in {where}: Choose makes it the mission's map. | Retrouvez-la dans {where} : Choisir en fait la carte de la mission. | changed |
| `share.importedHint.mission` | Find it in {where}: Create mission, or Choose to change it first. | Retrouvez-la dans {where} : Créer la mission, ou Choisir pour la modifier d'abord. | changed |
| `share.importedHint.challenge` | Find it in {where}: its vehicle, map and level are chosen. | Retrouvez-le dans {where} : son véhicule, sa carte et son niveau sont choisis. | changed, "level" as the Challenges page now says ("Challenge level", foundation 5.2); `{where}` added in all 11 at once (test_challenges) |
| `share.unknownVehicle` / `share.unknownMap` | This vehicle isn't in your game data ({id}): update it in {where}. / This map isn't in your game data ({id}): update it in {where}. | Ce véhicule n'est pas dans vos données du jeu ({id}) : mettez-les à jour dans {where}. / Cette carte ... | changed, `{where}` = Settings > Game data |
| `onboard.whereRemove` | {where} deletes all of it. | {where} supprime tout cela. | changed ("delete", foundation 5.1), `{where}` = Settings > Uninstall WTFTD |
| `onboard.gameNotFound` | not found yet: set it in {where} | pas encore trouvé : indiquez-le dans {where} | changed |

These four `share.importedHint.*` texts are the only ones: no other place rewrites them. Every `{where}` text of this section is filled from JS, never through a static `data-i18n`.

French "tu" to "vous" in this place's keys (text only, keys kept; a few grep hits are false positives to recheck): `status.src.game`, `status.src.gamedev`, `status.dataHint`, `data.menu.game`, `data.menu.gameDev`, `data.menu.buildGame`, `settings.gameDirHint`, `settings.steamHint`, `settings.steamCopied`, `settings.dataHint`, `settings.removeDatamineHint`, `source.keepFirst`, `source.gameHint`, `source.datamineHint`, `source.issue.game`, `source.from.game`, `onboard.text`, `onboard.wait`, `onboard.whereApp`, `onboard.whereGame`, `onboard.srcDataGame`, `onboard.srcImages`, `onboard.srcNone`, `uninstall.settingsHint`, `uninstall.hint`, `uninstall.user`, `uninstall.userHint`, `uninstall.appSource`, `uninstall.appMac`, `uninstall.gameSafe`, `uninstall.confirm`, `uninstall.workingHint`, `uninstall.modsHint`, `uninstall.modsConfigHint`, `uninstall.modsKept`, `update.ahead`, `hg.hostNotOwned`.

Texts of other places that send the user into Settings (their designers rewrite them with `where('settings:<sec>')` and give them the "Open Settings" button of 6.2): `loadout.note` (Custom vehicles, `data-open-settings="cdk"`), `arm.noData` and `myw.noBase` (Game data, `data-open-settings="source"`). `mb.noGame` and `mo.err.noGame` give way to the shared block of 11.2 (My battles, Mods). FR "Réglages" stays only where it means map or game settings (`mapset.title`, `sight.*`, `editor.ai.*`, `mission.diffHint`).

---

## 14. Deviations from the foundation

None left. The four this place had were taken into the revised foundation: live Settings with one Done (foundation 3.3 and section 8, pending the owner: 6.1 here); the narrow top bar column (foundation 3.6 takes 1.4's table); "Set War Thunder's folder" on the no-game block (foundation 3.5); Theme and Aircraft method as `.seg` with their ids kept (foundation 4.10; only `openSettings` and `saveSettings` read them, checked by grep).

Why live saving (the reason given to the owner): foundation 3.3's Enter fix (X and Cancel non-submit) fixes Enter but leaves the mix of instant buttons and Save-only fields, and X, Esc and Cancel still drop typed values silently (settings Confusing 2). Live saving is the clearest single rule, matches Mission options and My overlay, and needs no dirty-state warning code. Data-source moves that are heavy or destructive are explicit buttons (and deletes arm), so nothing big happens on a mere change.

---

## 15. Confusing points of the inventory fixed, one by one

Settings, dialogs and updates area (`settings-dialogs-tests`):

| # | Today | Fix |
|---|---|---|
| 1 | Enter in the War Thunder folder closes Settings without saving | Settings is no longer a form; Enter saves the folder (6.1). Tests 12.4 items 9-10 guard every form dialog. |
| 2 | Instant actions mixed with Save-only fields; X, Esc, Cancel drop fields silently | Everything saves on change, one Done (6.1). |
| 3 | Two gear icons (Settings, Mission) | Gear = Settings only; mission options move to Launch with words (foundation 4.4, Launch designer). |
| 4 | Four icon-only top-bar buttons | Feedback and Settings carry words (icon-only below 1500 px, foundation case 3); heart and sun/moon keep universal glyphs with tooltips that say the action, and both exist with words in Settings. |
| 5 | Game data split between the Data menu ("in use") and Settings ticks ("kept"), locked tick explained only in a tooltip | Same cards and words in both (3, 6.6); no lock: the in-use card simply has no Delete. |
| 6 | Data pill shrinks to "v2.x"; game pill becomes a bare dot | Words kept down to 1220 px; the game button never becomes a dot; tooltips keep the details (1.4). |
| 7 | Theme toggle instant, Settings theme waits for Save, "Same as system" dropped silently | Both instant; Settings shows the theme in use; toggle tooltip says the result (6.3). |
| 8 | Custom vehicles jargon; a long-dash option means "default host"; method shown when off | Plain labels, jargon moved into More, "Default: {vehicle}", method and hosts disabled when off (6.7). |
| 9 | Steam row: read-only box, long hint, only on some setups | Moved to Start and close, one-line help + More, Copy says "Copied" (6.5). Still shown only with a Steam copy of the game. |
| 10 | Window options vanish by platform with no word | Disabled with the reason; summary says it on macOS (6.5). |
| 11 | Feedback and Support in two places; How it works buried | Top bar = quick icons, Settings > Help and feedback = worded home with How it works, wiki, keys, version (6.8). |
| 12 | Uninstall: Remove silently needs two clicks; Everything also removes the app | Button says "Delete {n} part(s)", the armed state says "Click again to delete {n} part(s)" and disarms (`armed()`); "WTFTD closes when it's done." when the app is ticked (10.1). |
| 13 | Mission dialog resets some fields quietly | Launch designer (not this place). |
| 14 | A dropped file imports with no hint; on Mods it installs | Drop overlay says what release will do, per page and Mods tab; on Mods a drop goes where that tab's Install would put it (11.1). |
| 15 | One Import button, result can move to another page | Import text says where each kind lands; toast names it (10.5). |
| 16 | Feedback and name prompt have no X | X added (10.2, 10.3). |
| 17 | <= 760 px the top menu is hidden | Two-row bar, places always reachable (1.4). |
| 18 | Ctrl K only as a small hint, hidden below 1500 px | Also in the search tooltip and Settings > Help; ⌘ on macOS (7). |
| 19 | Auto reload 2.5 s after an update; Keep ... too jumps to What changed | Auto reload stays on the page, waits for dialogs and fields, and says so; Keep ... too stays put with a See progress toast (3, 5). |
| 20 | On the welcome screen, Settings buttons and Feedback/Support do nothing | `bindSettings` and `bindAppInfo` before the welcome-screen return (6.10, 12.3). |
| 21 | Language change reloads onto Vehicles | `reloadOnPage()` (6.1). |
| 22 | "Read my game instead" opens Settings at the top | `openSettings('source')` (5). |
| 23 | Three wordings to update the game data | "Update game data" everywhere; "Update WTFTD" for the app (4, 5, 6.6). |
| 24 | One long list of 9 blocks | 7 folded sections with summaries (6.2). |

Shell and browsing area (`shell-browse`), the points of this place:

| # | Today | Fix |
|---|---|---|
| 1 | Search looks global, filters only vehicles, does nothing visible elsewhere; text kept after restart | Placeholder says "a vehicle"; typing switches to Test drive > Vehicle; the saved text shows as a removable chip (2). |
| 2 | Icon-only top-bar buttons | as settings 4 |
| 3 | Game pill: hidden launch button, unexplained colours | Game button states (1.3). |
| 4 | Data pill "v2.x" switches databases | Named "Game data v{version}", menu with clear verbs (3). |
| 5 | Surprising menu grouping | The five places (foundation 1). |
| 6 | Only My missions' count on a top tab | Counts on tabs (foundation 1.4). |
| 7 | Unlabelled account button | Moved to My battles' head as a status pill (foundation 4.17). |
| 20 | <= 760 px: sidebar and top menu vanish | Two-row bar here; Filters sheet for the sidebar (foundation 3.6, Test drive). |
| 21 | Ctrl K hint shows Ctrl on macOS, hidden below 1500 px | ⌘ K on macOS; tooltip; Settings > Help (7). |
| 22 | First launch: dead-but-alive top bar | Disabled look on places and search, the sub-bar empty; the rest works (1.5). |
| 23 | Update banner reloads by itself | as settings 19 |
| 24 | Theme toggle vs Settings | as settings 7 |
| 25 | Hidden gestures: file drop (and the panel's resize edge) | Drop overlay (11.1); the resize edge is Test drive's (foundation 6.2). |

Bugs found while designing (not in the Confusing lists):
- Toasts raised while a modal dialog is open are hidden behind its backdrop with dead buttons (Import errors, Settings errors, Share "Copied" and "Saved", Steam "Copied", the map editor's toasts). Fixed by in-dialog feedback where the dialog has a home for it, and by drawing every other toast in the topmost open dialog (8).
- `promptText` can resolve a name after Escape because `returnValue` keeps the last "ok" (10.3). Fix is one line; manual check in 12.4.
- The update banner's auto reload and "Update game data" both land on Vehicles, losing the page (5, 6.6).
- `#pillGame` is a `<span>`: not reachable by keyboard (1.2).

---

## 16. What stays exactly as is

- The page `<title>`, `translate="no"`, the notranslate meta, the CSP and its test.
- `boot.js`, `i18n.js`, the locale files' place and names, the `overlay.*` keys.
- `toast()`'s signature and every caller; the `[data-close]` global handler.
- The Data menu's actions (`data-switch`, `dev-build`, `settings`) and `reloadOnPage()`.
- The app update flow (`checkAppVersion`, `updateApp`, `selfupdate.py`), its once-per-version toast and `wtftd.seenRelease`.
- The welcome screen's flow, consent before any download, progress, resume after reload.
- Uninstall's parts, sizes, server API, busy and goodbye screens.
- The share code format and file, Import's routing by kind, the War Thunder mission import, the window drop rules outside the Mods page (on Mods, 11.1).
- `ping` / `bye`, `wtftd.startView`, every `user/settings.json` key and the server's settings whitelist.
- Every setting there is today, with the same default and the same platform condition: Language, Theme (Dark / Light / Same as system), War Thunder folder, Steam launch line, both data sources, automatic updates, Update game data, delete the datamine download, Start minimized, Minimize to the notification area, Close with the game, Open War Thunder at start, Custom vehicles, five host vehicles, aircraft method, delete custom vehicle files, Uninstall, How it works, Report a bug, Suggest an idea, Support, version.

---

## 17. Open questions

Still open (the owner's call):

- **Q1 Settings saving**: saved at each change with one Done (recommended, written in this document) or today's Save / Cancel. Marked in 6.1, which also says what the Save / Cancel variant would need; the Enter fix is in both.

Answered (lead, `decisions.md`, 2026-11-18):

- Q2 May `wtftd/server.py` change? Yes: validate `gameDir` only when sent, error codes `network` / `notGame`, with its test (12.5).
- Q3 Background toasts behind an unrelated modal? Answered by review issue 1: every toast is drawn in the topmost open dialog (8); plus a manual check in the Edge app window (12.4).
- Q4 Narrow top bar from 1219 px? Accepted (review issue 20): foundation 3.6 takes 1.4's table.
- Q5 Prompt `returnValue` after Escape? Yes: reset before `showModal()` (10.3); checked by hand in the app window (12.4).
- Q6 No-game button label? Review issue 6: "Set War Thunder's folder" on the no-game block, "Open Settings" for the other jumps into Settings (11.2, 6.2).
- Q7 Theme and Aircraft method as `.seg`? Yes (6.3, 6.7).
- Q8 Top bar right side? Feedback, Support, Theme and Game data stay in the top bar, as written (1.2), so nothing is lost.
- Q9 Items moving out of the top bar (I003 `#missionCount`, I048 and I353 the account button)? Fine: My library and My game hold their new spots; this document keeps naming the moves (1.2, 12.1).
- Q10 The `#dlgLive` markup slip? Fix it: checked again at 896c77e, every `<dialog>` of `index.html` opens and closes `div` and `form` in balance (`#dlgLive` opens and closes with `div`), so nothing is left to fix in today's markup; test 12.4 item 9 guards the dialogs from here on.
