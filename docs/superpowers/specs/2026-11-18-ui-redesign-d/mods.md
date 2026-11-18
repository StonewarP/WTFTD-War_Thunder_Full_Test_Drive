# WTFTD direction D - the Mods place

Status: design of the fifth place, written 2026-11-18 inside `foundation.md` (place names, tabs, page template, style guide, vocabulary, implementation principles). Ids, keys, classes and functions are the real ones in `web/`. Deviations from the foundation are listed in section 9, each with its reason.

Revised the same day after the harmony review (`review.md`: issues 2, 5, 6, 9, 10, 25, 26 name this place) and the lead's calls (`decisions.md`). Order of authority: `decisions.md`, then the review's fixes, then the foundation, then this document. The shared pieces (no-game block, `openSettings(sec)`, `armed()`, toasts, the window drop, the shared keys of foundation 5.4) are the foundation's and the shell's; this place calls them and never redefines them.

Scope: WT Live, Skins, Sounds, Mod vehicles, Sights, Hangar scenes; install by .zip, folder, drop; Repair; Delete; the game-running guards; the dialogs `#dlgLive`, `#dlgZoom`, `#dlgFix`, `#dlgSkin`; the Mods entries other places show (vehicle preview skins block, Prepare sight picker, Settings > Uninstall).

The owner's four conditions are the test for every line below: readable and intuitive, no lost feature and no bug, harmonious and logical, one consistent style.

---

## 0. Decisions at a glance

| Topic | Decision |
|---|---|
| Place | **Mods** (FR **Mods**), fifth place of the top bar; one page `mods` (`#view-mods`), its six tabs are `#moTabs` moved into the sub-bar |
| Tab order | WT Live, Skins, Sounds, Mod vehicles, Sights, Hangar scenes (foundation 1.3, unchanged) |
| Default tab | WT Live for a new user; a stored `wtftd.modsTab` still wins (foundation 1.2) |
| Counts | one count per tab (Skins, Sounds, Mod vehicles, Sights, Hangar scenes) and `#modsCount` on the place = their sum; the Sights count is WTFTD's own sight library only, never the game's UserSights folder (foundation 1.4) |
| Every tab | the page template: head (title = tab name, one-sentence purpose, page actions right), "How it works" fold, the list, the empty state |
| Primary action | the tab's Install button in the head (one per page); WT Live has no head primary, its cards carry Install as a secondary button |
| Install from a file | same button text everywhere: "Install from .zip…"; it keeps auto-detecting the kind, and the toast offers "Open {name}" (`action.openTab`) when the mod landed in another tab |
| Drop | files dropped on the page go where that tab's Install button would put them (hangar zips on Hangar scenes, .zip/.blk on Sights, auto-detected .zip on the other tabs, as today); the shell's drop overlay says so per tab (foundation 3.3), and a line under the Install button says it too |
| Game running | one notice at the top of Sounds, Mod vehicles and Hangar scenes; the actions that wait for the game closed (Delete, Repair, the sound switch) are disabled with the reason on screen; the click check stays |
| Delete | `.btn-danger` with its word; the first click arms "Click again to delete" through the shared `armed()` helper (foundation 4.15): 4 s, 10 s for a vehicle package (while its weapons warning shows); disarms on a tab or page change and when focus leaves the list |
| No game folder | WT Live stays browsable (missions and sights install; the four game kinds say why they can't, with [Set War Thunder's folder]); the five other tabs show the shell's `noGameHTML()` block (foundation 3.5) |
| Toasts | the shell's `toast()` and durations (foundation 4.14); a toast raised while `#dlgFix` or `#dlgSkin` is open is drawn inside it |
| Dialogs | kept as dialogs, foundation 3.3 structure: X in every head, Close button removed from the WT Live post (X stays), primary named after what it does |
| Server | unchanged: same routes, same token flow, same `wtftd.*` keys |

---

## 1. The place, its tab row, its page

### 1.1 Top bar and sub-bar

```
+------------------------------------------------------------------------------------------------------------+
| [logo] WTFTD | Test drive  My library  In battle  My game  [Mods 7] | Search a vehicle  Ctrl K | Open War Thunder ... |
+------------------------------------------------------------------------------------------------------------+
| WT Live   Skins 4   Sounds 1   Mod vehicles 1   Sights 12   Hangar scenes 1                                 |
|  -------                                                                                                    |
+------------------------------------------------------------------------------------------------------------+
| page of the current tab (inside .content, no sidebar, no drawer)                                            |
```

- Place button: `.tab[data-place="mods"]` with `<span data-i18n="place.mods">` and `<span class="tab-count" id="modsCount">` (the id moves from the old Vehicles sub-tab; `moRefresh` writes it unguarded, so it must exist once).
- Tab row: the existing `#moTabs` element, moved into `<div class="ptabs" data-place="mods">` of the sub-bar. It loses `seg hg-tabs` and looks like every sub-bar tab (13 px 600, 48 px row, current = `--text` + 2 px accent underline, count after the label).
- Tab buttons keep `data-tab` (values stored in `wtftd.modsTab`: `live`, `skins`, `sounds`, `vehicles`, `sights`, `hangars`), get `role="tab"` and `aria-selected`, and carry their label in a leaf span plus a count span:

| `data-tab` | EN | FR | label key | count |
|---|---|---|---|---|
| `live` | WT Live | WT Live | `mo.live` | none (a feed, not a list of what you have) |
| `skins` | Skins | Skins | `mo.skins` | skins in UserSkins (yours and WTFTD's) |
| `sounds` | Sounds | Sons | `mo.sounds` | sound mods in sound/mod |
| `vehicles` | Mod vehicles | Véhicules mods | `mo.vehicles` (text changes) | vehicle packages |
| `sights` | Sights | Viseurs | `mo.sights` | sights in WTFTD's library only (not the game's UserSights folder) |
| `hangars` | Hangar scenes | Décors de hangar | `mo.hangars` (text changes) | hangar scenes |

Why per-tab counts: foundation 1.4 says a count sits on the tab that opens the list; today the numbers are a grey text at the right end of each tab's button row ("{n} sound mod(s) or file(s)"), so a user has to open each tab to see where things are. The place count is the sum of the five, so the two numbers always agree (today sights are left out: confusing point 16). The Sights count counts WTFTD's own library only: the game's UserSights folder holds the user's own files, listed on the tab but never managed by WTFTD, and counting them would make the place read "Mods 312" (foundation 1.4, review 25). The UserSights group shows its own number in its group head (2.5).

### 1.2 One page template for the six tabs

Each tab follows foundation 3.1. The head is rendered by `moRender` inside `#moBody` (not static), because its buttons change per tab and `#moBody`'s delegated click handler must catch them.

```
+------------------------------------------------------------------------------------------------------------+
| Skins                                                         ( o Installing... 2/5 )                       |
| Paint schemes in the game's UserSkins folder, installed       [Open the folder] [Install from a folder...]  |
| by WTFTD or added by hand.                                    [Install from .zip...]  <- primary            |
|                                                               Or drop .zip files on this page.              |
+------------------------------------------------------------------------------------------------------------+
| > How it works                                                                                              |
+------------------------------------------------------------------------------------------------------------+
| (War Thunder is running: ...)          <- Sounds, Mod vehicles, Hangar scenes only, when the game runs      |
+------------------------------------------------------------------------------------------------------------+
| list rows (.list.mo-list .list-item), or the empty state                                                    |
+------------------------------------------------------------------------------------------------------------+
```

Order inside every tab, top to bottom: head; "How it works" fold; running notice (when it applies); the tab's own setting (Sounds: the switch; Hangar scenes: the three steps); the list or the empty state.

Shared pieces (each built once in mods.js, used by every tab):

| piece | look | text (EN / FR) | key | when |
|---|---|---|---|---|
| Page title | `.page-head h2` | the tab's label | `mo.<tab>` | always |
| Purpose | `.page-head p.muted`, one sentence | section 2 per tab | `mo.purpose.<tab>` (new) | always |
| Page actions | `.row.gap` right of the head: ghost, secondary, then the primary last | per tab | - | always |
| Drop hint | 12 px muted line under the buttons, right-aligned | Or drop .zip files on this page. / Ou déposez des fichiers .zip sur cette page. (Sights: Or drop .zip or .blk files on this page. / Ou déposez des fichiers .zip ou .blk sur cette page.) | `mo.dropHint`, `mo.dropHintSight` (new) | tabs with an Install button |
| Drop overlay | the shell's full-window overlay while files are dragged (foundation 3.3, shell 11.1); Mods only gives its text | WT Live, Skins, Sounds, Mod vehicles: Drop to install these mods / Déposez pour installer ces mods; Sights: Drop to add these sights / Déposez pour ajouter ces viseurs; Hangar scenes: Drop to install these hangar scenes / Déposez pour installer ces décors de hangar | the shell's `share.dropMods`, `share.dropSights`, `share.dropHangars` (texts fixed by foundation 3.3), picked by `moDropKey()`. WT Live shares the mods text because a .zip dropped there installs as a mod, as today (foundation 3.3's list names only the three other tabs) | `#view-mods` shown |
| Busy pill | `.pill` with `.spin`, left of the buttons; the install buttons are disabled meanwhile | Installing… 2/5 / Installation… 2/5 (or "12 MB / 40 MB" for a WT Live download) | `mo.working` + `MO.step` | `MO.busy` |
| How it works | `<details class="help"><summary>` | How it works / Comment ça marche | `settings.howto` (exists) | always; its open state is kept per tab for the session (`MO.help[tab]`) so a re-render after an install doesn't close it |
| Running notice | `.mo-run`: `--warn-soft` fill, `--warn` 35 % border, a `--warn` dot, 13 px text | the kind's text (2.3, 2.4, 2.6) | `mo.soundRunning`, `mo.vehicleRunning`, `mo.hangarRunning` (new) | `MO.running` on Sounds, Mod vehicles, Hangar scenes |
| Empty state | `.empty` (icon 42 px, one sentence, one secondary button) | the tab's sentence + [Find some on WT Live] / [En trouver sur WT Live] | `mo.no<Kind>` + `mo.findLive` (new) | the list is empty; the button opens WT Live on the matching kind |
| No game folder | the shell's `noGameHTML()` (foundation 3.5): `.empty` layout, the sentence and a secondary [Set War Thunder's folder] carrying `data-open-settings="game"` (the shell's one listener opens Settings on its War Thunder section, folder field focused; Mods binds nothing). The head keeps its title and purpose, without its buttons | War Thunder wasn't found on this PC. / War Thunder est introuvable sur ce PC. + Set War Thunder's folder / Indiquer le dossier de War Thunder | `game.notFound`, `action.setGameDir` (shared) | `!MO.game`, on every tab except WT Live |
| Delete | `.btn btn-sm btn-danger` with its word; armed: `.btn-danger-solid` | Delete / Supprimer; armed: Click again to delete / Cliquez encore pour supprimer | `action.delete`, `action.armDelete` (shared) | rows WTFTD installed (and library sights); armed state from `isArmed()` (foundation 4.15) |

### 1.3 What the place does not have

- No sidebar (`no-sidebar` as today) and no drawer (`.layout.drawer-away`, foundation 6.1).
- No second tab row: WT Live's kind switch is a row of choice chips inside its toolbar (foundation 3.1: nothing inside a page looks like a tab; 4.6: more than 5 options).
- No Undo for deletes: every Mods delete removes files WTFTD cannot put back (game folder, sight library), so the armed two-click rule applies (foundation 4.15).

### 1.4 Narrow windows

No width of its own (foundation 3.6: the shell's table and the 1100 px content breakpoint only).

- <= 760 px: the Mods tabs scroll sideways like every sub-bar; the page head's buttons and the drop hint wrap under the title and purpose; list row actions wrap under the text (foundation 4.13).
- WT Live: the toolbar wraps: the kind chips on their own row (they wrap, foundation 4.6), then Sort by and the search field with its button; the card grid keeps its auto-fill columns down to one card.
- Dialogs: `#dlgLive` (`.modal-wide`) and `#dlgFix` (`.mo-fix`, 780 px) already shrink with the window (`min(…, 94vw)`); `#dlgFix`'s two columns (file, replacement) stack, today below 640 px, moved to the shared 760 px so no other width remains (`app.css:1562`).

---

## 2. The six tabs

### 2.1 WT Live

```
+------------------------------------------------------------------------------------------------------------+
| WT Live                                                                                                     |
| Mods shared by players on live.warthunder.com, installed in one click.                                      |
+------------------------------------------------------------------------------------------------------------+
| > How it works                                                                                              |
| (You can browse WT Live, but installing ... [Set War Thunder's folder])      <- only without a game folder  |
+------------------------------------------------------------------------------------------------------------+
| (Skins) (Sounds) (Mod vehicles) (Sights) (Hangar scenes) (Missions)   Sort by [Newest v]  [Search by tags...] [Search] |
| Hangar scenes: Install puts their files in the game, then Mods > Hangar scenes gives you the line...  <- kind line |
+------------------------------------------------------------------------------------------------------------+
| +-----------+ +-----------+ +-----------+ +-----------+                                                     |
| |  picture  | |  picture  | |  picture  | |  picture  |                                                     |
| | Title 2 l.| | Title     | | Title     | | Title     |                                                     |
| | author.dt | | author.dt | | author.dt | | author.dt |                                                     |
| | <3 12 . 3k| |           | |           | |           |                                                     |
| | [Install] | |v Installed| |[12/40 MB] | | [Install] |                                                     |
| +-----------+ +-----------+ +-----------+ +-----------+                                                     |
|                          Loading...  |  (error)  [Try again]                                              |
+------------------------------------------------------------------------------------------------------------+
```

Controls:

| control | EN | FR | where | key | behaviour |
|---|---|---|---|---|---|
| Title / purpose | WT Live / Mods shared by players on live.warthunder.com, installed in one click. | WT Live / Les mods partagés par les joueurs sur live.warthunder.com, installés en un clic. | head | `mo.live`, `mo.purpose.live` | - |
| How it works | (text of `wl.hint`, rewritten) | idem | fold under the head | `wl.hint` | no account, same checks as a .zip, made by players, not by Gaijin |
| No game folder notice | You can browse WT Live, but installing into the game needs War Thunder's folder. [Set War Thunder's folder] | Vous pouvez parcourir WT Live, mais installer dans le jeu demande le dossier de War Thunder. [Indiquer le dossier de War Thunder] | `.mo-run` look (info tone: `--info-soft`), under the fold; the button is a secondary `btn-sm` with `data-open-settings="game"` (the shell's listener, like the no-game block) | `mo.noGameLive` (new), `action.setGameDir` (shared) | only when `!MO.game` |
| Kind | Skins, Sounds, Mod vehicles, Sights, Hangar scenes, Missions | Skins, Sons, Véhicules mods, Viseurs, Décors de hangar, Missions | toolbar, left: choice chips `.chipbtn` (single choice, `.active` + `aria-pressed`, 30 px toolbar size; foundation 4.6: more than 5 options) in the `.wl-types` row, `data-wltype` kept | `wl.type.*` (texts of `model` and `location` change) | same order as the tab row, Missions last (it lands in My library, not in Mods); persisted `wtftd.wlType`, default stays `model` (today's, decisions Mods Q2) |
| Sort by | Sort by: Newest / Most downloaded / Best rated | Trier par : Plus récents / Plus téléchargés / Mieux notés | toolbar, visible label + `select#wlSort` | `wl.sortBy`, `wl.sort.*` | persisted `wtftd.wlSort`; label now visible (today only an aria-label) |
| Search | placeholder: Search by tags: tiger, f_14... | Chercher par mots-clés : tiger, f_14... | toolbar, `input#wlSearch` (fills the rest) | `wl.search` | Enter or the Search button applies it (max 80 characters); its clear x resets; not remembered between sessions (a remembered search would hide posts next time without saying so) |
| Search button | Search | Rechercher | right of the field, `.btn btn-sm` | `wl.searchGo` (new) | same as Enter (today Enter was the only way) |
| Kind line | the Hangar scenes line or the Missions line | idem | muted 12 px line under the toolbar | `wl.hintHangar` (Hangar scenes), `wl.missionHint` (Missions, reused key) | only for those two kinds: they are the two whose result is not a plain row in this place |
| Card | picture (or file icon), title (2 lines, tooltip), author · date, likes · downloads · size | idem | `.wl-grid` | - | click, Enter or Space opens the post (`#dlgLive`) |
| Card Install | Install | Installer | card foot, `.btn btn-sm` (secondary, no icon) | `mo.install` | one click: download then install where it belongs; disabled while any install runs, and for skins, sounds, mod vehicles and hangar scenes when no game folder is set (the notice above says why) |
| Card progress | 12 MB / 40 MB, then Installing… | 12 Mo / 40 Mo, puis Installation… | same place, disabled | `mo.working` | as today |
| Card Installed | ✓ Installed | ✓ Installé | same place, a status (`.wl-done`, `--ok` text), not a button | `wl.installed` | reinstalling moves to the post dialog ("Install again"), so the card no longer has a button that says Installed and installs again |
| Feed end | Loading... / (error) [Try again] | Chargement... / (erreur) [Réessayer] | under the grid, `#wlFoot` | `wl.loading`, `action.retry` (shared key, foundation 5.4; `wl.more` "Show more" left unused) | next page fetched when `#wlEnd` nears (unchanged) |

Primary action: none in the head; Install on each card is secondary (a grid of 25 amber buttons is noise, foundation 4.13). The post dialog's Install is the one primary.

Empty states:

| case | sentence | button |
|---|---|---|
| no post of this kind | Nothing here. / Rien ici. (`wl.none`) | - |
| a search that matches nothing | No post matches “{q}”. / Aucune publication ne correspond à « {q} ». (`wl.noMatch`, new) | [Clear the search] / [Effacer la recherche] (`wl.clearSearch`, new; the same words as the Map step's `maps.clearSearch`) |
| WT Live unreachable, first page | WT Live can't be reached right now. (`wl.err.offline`, or the other `wl.err.*`) | [Try again] (`action.retry`, `data-wlmore`, the existing handler: `wlLoad(true)` on page 0 refetches it) |

What changes and why:
- Browsing works without a game folder (today the whole page, WT Live included, is replaced by "choose it in Settings"): reading the feed never needed the game; missions and sights install without it too.
- The kind switch follows the tab row's order and words, so "Mod vehicles" and "Hangar scenes" mean the same thing in the feed and in the tabs; with six options it is a row of choice chips, not a `.seg` (foundation 4.6, 4.7).
- A Search button and a visible "Sort by" label: nothing is hidden behind a key press or a tooltip.
- Installed is a state, not a button; Install again lives in the post, where the user sees what they reinstall.
- The play icon leaves Install (play means Open War Thunder only, foundation 4.4).

Stays exactly as is: the feed, its 25-post pages and the 3000 px look-ahead on `.content`, the appended pages without redraw, the per-post installed record (`wtftd.wlInstalled2`, checked against what is still there), one-click install through the same routes (`wtlive/fetch`, `mods/inspect`, `wtlive/mission`, `wtlive/sights`), the download progress poll, the hangar name read from the post text, the error words (`wl.err.*`, `share.gameErr.*`).

### 2.2 Skins

```
+------------------------------------------------------------------------------------------------------------+
| Skins                                                [Open the folder] [Install from a folder...] [Install from .zip...] |
| Paint schemes in the game's UserSkins folder, installed by WTFTD or added by hand.   Or drop .zip files on this page. |
| > How it works                                                                                              |
+------------------------------------------------------------------------------------------------------------+
| [thumb] (flag) desert_tiger  [Added by hand]                      [View in 3D] [Open the folder] [Delete]   |
|         Tiger H1 +2 . 14 files . 22 MB                                                                      |
+------------------------------------------------------------------------------------------------------------+
```

| control | EN | FR | where | key |
|---|---|---|---|---|
| Purpose | Paint schemes in the game's UserSkins folder, installed by WTFTD or added by hand. | Les peintures du dossier UserSkins du jeu, installées par WTFTD ou ajoutées à la main. | head | `mo.purpose.skins` (new) |
| Open the folder | Open the folder | Ouvrir le dossier | head, ghost, folder icon | `mo.openFolder` |
| Install from a folder… | Install from a folder… | Installer depuis un dossier… | head, secondary | `mo.fromFolder` (text changes) |
| Install from .zip… | Install from .zip… | Installer depuis un .zip… | head, **primary** | `mo.fromZip` (text changes) |
| How it works | Pick or drop .zip files, or a folder, that you trust: WTFTD works out which vehicle each skin is for, and asks when it can't tell. Any mod .zip works on this page: a sound mod or a vehicle package goes to its own tab. | Choisissez ou déposez des .zip, ou un dossier, de confiance : WTFTD trouve à quel véhicule chaque skin est destiné, et vous demande s'il ne sait pas. Tout .zip de mod marche sur cette page : un mod de son ou un paquet de véhicule va dans son propre onglet. | fold | `mo.noSkinHint` (reused, text changes) |
| Row | thumbnail (WTFTD's 3D picture, else the vehicle's, else a file icon), flag, folder name, chip Added by hand / Ajouté à la main, sub: vehicle link, +N (tooltip lists them), files, size | | list | `mo.byHand`, `mo.unknown`, `mo.files` |
| Vehicle link | the vehicle name; tooltip: Open in Test drive / Ouvrir dans Test drive | | row sub | `action.openInDrive` (shared, foundation 2.5) |
| View in 3D | View in 3D | Voir en 3D | row, cube icon + word | `mo.preview` |
| Open the folder | Open the folder | Ouvrir le dossier | row, folder icon + word (today icon only) | `mo.openFolder` |
| Delete | Delete / Click again to delete | Supprimer / Cliquez encore pour supprimer | row, only for WTFTD's | `action.delete`, `action.armDelete` |
| Empty | No skin in the game's UserSkins folder. + [Find some on WT Live] | Aucun skin dans le dossier UserSkins du jeu. + [En trouver sur WT Live] | | `mo.noSkin`, `mo.findLive` |

Primary: Install from .zip… (the folder install stays beside it: it is the only way to install an unpacked skin).

Changes and why: the count moves to the tab; the row folder button gets its word (foundation 4.4); the help no longer claims a .zip picked here stays a skin; the empty state offers WT Live instead of a hint pointing at "the button above".

Stays: the auto-detect install (`kind: 'auto'`), the folder install (always skins), the vehicle question dialog, the 3D preview with the skin's textures, the background pictures (`moPictures`), the "Added by hand" rule (only WTFTD's can be deleted), Delete without a game-running check (the server allows it, as today).

### 2.3 Sounds

```
+------------------------------------------------------------------------------------------------------------+
| Sounds                                                              [Open the folder] [Install from .zip...] |
| Sound mods in the game's sound/mod folder, and the switch that lets the game load them.  Or drop .zip ...   |
| > How it works                                                                                              |
| (o War Thunder is running: a sound mod installed now is heard after a restart. The switch and ...)          |
+------------------------------------------------------------------------------------------------------------+
| [x] Use sound mods                                                                                          |
|     Adds the line enable_mod:b=yes to the game's config.blk (a copy of the file is kept).                   |
|     Off: the game doesn't load these files, and config.blk is as it was.                                    |
|     ! Install a sound mod first: there is nothing to turn on.        <- the reason, warn colour, if locked |
+------------------------------------------------------------------------------------------------------------+
| [file] engines_pack  [Added by hand]                                                    [Delete]            |
|        3 files . 48 MB                                                                                      |
+------------------------------------------------------------------------------------------------------------+
```

| control | EN | FR | where | key |
|---|---|---|---|---|
| Purpose | Sound mods in the game's sound/mod folder, and the switch that lets the game load them. | Les mods de son du dossier sound/mod du jeu, et l'interrupteur qui permet au jeu de les charger. | head | `mo.purpose.sounds` (new) |
| Open the folder | Open the folder | Ouvrir le dossier | head, ghost | `mo.openFolder` |
| Install from .zip… | Install from .zip… | Installer depuis un .zip… | head, **primary** | `mo.fromZip` |
| How it works | (today's sound warning: third parties, the game may turn them off, some modes refuse them) | idem | fold | `mo.soundWarning` (unchanged) |
| Running notice | text of `mo.soundRunning` | idem (vous) | top | `mo.soundRunning` |
| Use sound mods | Use sound mods | Utiliser les mods de son | setting card (`.field` in a `--surface` card), switch `#moSound` | `mo.useSounds` |
| Its help line | Adds the line enable_mod:b=yes to the game's config.blk (a copy of the file is kept). | Ajoute la ligne enable_mod:b=yes au config.blk du jeu (une copie du fichier est gardée). | under the switch, 12 px muted | `mo.useSoundsHelp` (new) |
| State line | On: … / Off: … / On, by a line of your own … | idem (vous) | under the help line | `mo.onHint`, `mo.offHint`, `mo.onByHand` |
| Why it is locked | Waits until War Thunder is closed. / config.blk has no sound block: it wasn't changed. / Install a sound mod first: there is nothing to turn on. | Attend que War Thunder soit fermé. / config.blk n'a pas de bloc sound : il n'a pas été modifié. / Installez d'abord un mod de son : il n'y a rien à activer. | under the state line, `--warn` text with the warn icon | `mo.waitClosed` (new), `mo.err.noBlock`, `mo.soundNeedOne` (new) |
| Row | file icon, name, Added by hand, files, size | | list | - |
| Delete | Delete | Supprimer | row, WTFTD's only; disabled while the game runs (tooltip `mo.soundRemoveRunning`) | `action.delete` |
| Empty | No sound mod in the game's sound/mod folder. + [Find some on WT Live] | Aucun mod de son dans le dossier sound/mod du jeu. + [En trouver sur WT Live] | | `mo.noSound`, `mo.findLive` |

Primary: Install from .zip…

Changes and why: the switch is a setting row with its own help line saying it edits config.blk (today that fact is only in the warning paragraph), and the reason it is locked is written in warn colour (today a grey line, and the case "no sound mod installed" showed "Off: the game doesn't load these files" without saying why the switch was off-limits). The running notice is shown before the user clicks Delete (today the refusal came as a toast after the click, confusing point 12 and I592).

Stays: the switch logic (`locked` conditions, `mods/sound`, the backup of config.blk), the toasts "Sound mods on/off", "Installed" + "Restart War Thunder to hear it".

### 2.4 Mod vehicles

```
+------------------------------------------------------------------------------------------------------------+
| Mod vehicles                                                                          [Install from .zip...] |
| Custom vehicle packages: their vehicles join the vehicle list, their test missions My library.             |
|                                                                        Or drop .zip files on this page.     |
| > How it works                                                                                              |
| (o War Thunder is running: a vehicle installed now is there after you restart the game. To remove one ...) |
+------------------------------------------------------------------------------------------------------------+
| [pic ] F-14X, F-14Y +1  [fx_pack] [Invisible in game] [2 missing files]                                     |
|        Test missions: Test F-14X . 120 files . 310 MB    [Open in Test drive] [Repair] [Delete]             |
+------------------------------------------------------------------------------------------------------------+
```

| control | EN | FR | where | key |
|---|---|---|---|---|
| Purpose | Custom vehicle packages: their vehicles join the vehicle list, their test missions My library. | Les paquets de véhicules personnalisés : leurs véhicules rejoignent la liste des véhicules, leurs missions de test Ma bibliothèque. | head | `mo.purpose.vehicles` (new) |
| Install from .zip… | Install from .zip… | Installer depuis un .zip… | head, **primary** | `mo.fromZip` |
| How it works | text of `mo.vehicleWarning`, rewritten with `{vehicle}` and `{missions}` | | fold | `mo.vehicleWarning` |
| Running notice | text of `mo.vehicleRunning` | idem (vous) | top | `mo.vehicleRunning` |
| Row thumbnail | the first vehicle's picture (`listThumb`, WTFTD's capture), else the icon of its class (ground, air, heli, boat, ship) | | list | `CAT_ICON[S.byId.get(id)?.c]`, fallback `air` |
| Row title | short names (same names grouped "×4", two names then +N; tooltip all), package name chip, warn chips Invisible in game / Stops the game / {n} missing file(s) with their tooltips | | list | `mo.invisibleChip`, `mo.stopsChip`, `mo.missingChip` |
| Row sub | Test missions: … · files · size | | list | `mo.testMissions` |
| Open in Test drive | Open in Test drive | Ouvrir dans Test drive | row, secondary (new): opens the package's first vehicle on Test drive > Vehicle with its preview (`data-mbvehicle`, the existing `mbFollow`; an Open, not a step change, so no `goStep`, foundation 2.5) | `action.openInDrive` (shared) |
| Repair | Repair | Réparer | row, secondary, only when files are missing; disabled while the game runs (tooltip `mo.repairRunning`) | `mo.repair` |
| Edit replacements | Edit replacements ({n}) | Modifier les remplacements ({n}) | row, secondary, when replacements were picked before; tooltip `mo.fixEditHint` | `mo.fixEdit` (text changes from "Stand-ins ({n})") |
| Delete | Delete | Supprimer | row; disabled while the game runs (tooltip `mo.vehicleRemoveRunning`); first click also shows the weapons warning toast | `action.delete` |
| Empty | No vehicle package installed by WTFTD. + [Find some on WT Live] | Aucun paquet de véhicule installé par WTFTD. + [En trouver sur WT Live] | | `mo.noVehicle`, `mo.findLive` |

Primary: Install from .zip… Repair loses its amber (no primary in lists, foundation 4.13); the warn chip beside it already draws the eye.

Changes and why:
- The icon shows the vehicle (or its class), not always an aircraft (confusing point 7).
- "Stand-ins (n)" becomes "Edit replacements (n)", and the dialog says "replacement" everywhere: one word, verb first (confusing point 8).
- Open in Test drive replaces "Find it in Vehicles with the search" (the install toast keeps that sentence, rewritten with the new place names).
- Repair now checks the game first, like Delete: today a Repair while the game runs fails on the server with `mo.err.running`, whose text speaks of config.blk (a wrong reason).
- The vehicle-package Delete stays armed 10 s instead of 4 s, so the user can read the weapons warning toast and still confirm.

Stays: install with the missing-files dialog first, then `moFinish` (vehicles into `S.vehicles` with role Mod, weapons into the pylon catalogue and My weapons, test missions imported through `addImportedMissions`), all the install toasts and their durations, the weapons warning on the first Delete click, Repair through `mods/repairs` + `mods/repair`.

### 2.5 Sights

```
+------------------------------------------------------------------------------------------------------------+
| Sights                                                                          [Install from .zip or .blk...] |
| Tank sights for your missions: WTFTD's library and your game's UserSights folder.                          |
|                                                                     Or drop .zip or .blk files on this page. |
| > How it works                                                                                              |
+------------------------------------------------------------------------------------------------------------+
| WTFTD'S LIBRARY  3                                                                                          |
| Added from WT Live, a .zip or a .blk. Delete removes a sight from this library only.                        |
| [target] leopard_mil_dots                                                                       [Delete]    |
+------------------------------------------------------------------------------------------------------------+
| YOUR GAME'S USERSIGHTS FOLDER  9                                                      [Open the folder]     |
| Yours: WTFTD offers them in the sight picker and never deletes them.                                       |
| [target] my_sight_t72                                                                                       |
|          T-72B3                                                                                             |
+------------------------------------------------------------------------------------------------------------+
```

| control | EN | FR | where | key |
|---|---|---|---|---|
| Purpose | Tank sights for your missions: WTFTD's library and your game's UserSights folder. | Les viseurs de char pour vos missions : la bibliothèque de WTFTD et le dossier UserSights de votre jeu. | head | `mo.purpose.sights` (new) |
| Install from .zip or .blk… | Install from .zip or .blk… | Installer depuis un .zip ou un .blk… | head, **primary** | `mo.fromZipBlk` (text changes) |
| How it works | text of `mo.sightWarning`, rewritten: "Pick one in {where}: each mission then puts it in the game for that vehicle." with {where} = "Test drive > Prepare > Ammunition > Custom sight" | | fold | `mo.sightWarning` |
| Group 1 title | WTFTD's library + count | Bibliothèque de WTFTD + nombre | group head (11 px uppercase label, foundation `--fs-xs`) | `mo.sightLibrary` (exists) |
| Group 1 hint | Added from WT Live, a .zip or a .blk. Delete removes a sight from this library only. | Ajoutés depuis WT Live, un .zip ou un .blk. Supprimer retire un viseur de cette bibliothèque seulement. | under the title | `mo.sightLibHint` (new) |
| Group 1 empty | No sight in WTFTD's library yet. | Aucun viseur dans la bibliothèque de WTFTD pour l'instant. | | `mo.sightLibEmpty` (new) |
| Library row | target icon, name, [Delete] | | | `action.delete` |
| Group 2 title | Your game's UserSights folder + count | Le dossier UserSights de votre jeu + nombre | group head | `mo.sightGroupGame` (new) |
| Open the folder | Open the folder | Ouvrir le dossier | right of the group 2 title (moved from the page head) | `mo.openFolder` |
| Group 2 hint | Yours: WTFTD offers them in the sight picker and never deletes them. | Les vôtres : WTFTD les propose dans le choix du viseur et ne les supprime jamais. | under the title | `mo.sightGameHint` (new) |
| Group 2 no folder | No UserSights folder found: start War Thunder once with your account. | Aucun dossier UserSights trouvé : lancez War Thunder une fois avec votre compte. | instead of the hint, warn colour; Open the folder hidden | `sight.noDir` (exists, used by the Prepare picker too) |
| UserSights row | target icon, name, where: All tanks / vehicle name / folder; no action | | | `mo.sightAllTanks` |
| Empty (both groups empty) | No sight yet. + [Find some on WT Live] | Aucun viseur pour l'instant. + [En trouver sur WT Live] | | `mo.noSight`, `mo.findLive` |

Primary: Install from .zip or .blk…

Changes and why: the two kinds of sight are two groups, and "Open the folder" sits on the group whose folder it opens (today it opened the game's UserSights from the page head, while Delete only acted on WTFTD's library, confusing point 9). The "Added by hand" chip goes from these rows: the group title says whose they are. The help names the exact place where a sight is picked, through `where()`. The tab count (and so the place count) is group 1's number only; group 2 shows its own number in its head (1.1).

Stays: the .blk import (`sight-import`), the pack import (`mods/upload` + `wtlive/sights`), the toast "{n} sight(s) added to the sight library", the 500-row cap, Delete for library sights only, the vehicle panel's own "Add a sight file" in Prepare (same library; section 4).

### 2.6 Hangar scenes

```
+------------------------------------------------------------------------------------------------------------+
| Hangar scenes                                                                         [Install from .zip...] |
| Custom hangar scenery: WTFTD installs the files, one line in config.blk turns a scene on.                  |
|                                                                        Or drop .zip files on this page.     |
| > How it works                                                                                              |
| (o War Thunder is running: a hangar scene installed now is there after a restart. To remove one, ...)       |
+------------------------------------------------------------------------------------------------------------+
| HOW TO USE A HANGAR SCENE                                                                                   |
| 1  Close War Thunder.                                                                                       |
| 2  Open config.blk in the game folder and add the scene's line (Copy the line).                             |
| 3  Start the game: the hangar shows the scene. Take the line out before you delete the scene.               |
+------------------------------------------------------------------------------------------------------------+
| [map] winter_base                                                          [Copy the line] [Delete]         |
|       hangarBlk:t="levels/winter_base.blk" . 38 files . 120 MB                                              |
+------------------------------------------------------------------------------------------------------------+
```

| control | EN | FR | where | key |
|---|---|---|---|---|
| Purpose | Custom hangar scenery: WTFTD installs the files, one line in config.blk turns a scene on. | Les décors de hangar personnalisés : WTFTD installe les fichiers, une ligne dans config.blk active un décor. | head | `mo.purpose.hangars` (new) |
| Install from .zip… | Install from .zip… | Installer depuis un .zip… | head, **primary**; always kind `hangar` (forced, as today) | `mo.fromZip` |
| How it works | text of `mo.hangarWarning`, rewritten | | fold | `mo.hangarWarning` |
| Running notice | War Thunder is running: a hangar scene installed now is there after a restart. To remove one, close the game first. | War Thunder est lancé : un décor de hangar installé maintenant sera là après un redémarrage. Pour en retirer un, fermez d'abord le jeu. | top | `mo.hangarRunning` (new) |
| How to use a hangar scene | title + 3 numbered steps | Utiliser un décor de hangar + 3 étapes | card above the list, always open (shown only when at least one scene is installed) | `mo.hangarHow`, `mo.hangarStep1..3` (new) |
| Row | map icon, name, the line in code font, files, size | | list | - |
| Copy the line | Copy the line | Copier la ligne | row, secondary, no icon | `mo.copyLine` |
| Delete | Delete | Supprimer | row; disabled while the game runs (tooltip `mo.hangarRemoveRunning`) | `action.delete` |
| Empty | No hangar scene installed by WTFTD. + [Find some on WT Live] | Aucun décor de hangar installé par WTFTD. + [En trouver sur WT Live] | | `mo.noHangar` (text changes), `mo.findLive` |

Primary: Install from .zip…

Changes and why: what the user must do by hand is now three visible steps on the page (today the line is in a code-font row and a 30 s toast, confusing point 11); WTFTD still never edits config.blk (the owner's condition). "Hangars" becomes "Hangar scenes" so it can't be mistaken for My hangar.

Stays: the forced `hangar` kind, the install toast (30 s, Copy the line action), the clipboard fallback (the line shown 15 s to copy by hand).

---

## 3. Dialogs

### 3.1 WT Live post (`#dlgLive`)

```
+-------------------------------------------------------------- 980 px (.modal-wide) --+
| Post title                                                                       [x] |
| author . 12 Mar 2026 . 3,210 downloads . pack.zip . 40 MB                            |
| [img][img][img][img] ->  (click: See it large)                                       |
| author's text ...                                                                    |
+--------------------------------------------------------------------------------------+
| (Installing...)                                       [Open on WT Live]  [Install]     |
+--------------------------------------------------------------------------------------+
```

The foot follows foundation 3.3 for dialogs that only show something: X in the head, no Cancel, the actions right-aligned with the primary rightmost; the reason line of a disabled primary fills the left (foundation 4.4: a disabled primary shows its reason on screen).

| control | EN | FR | key | change |
|---|---|---|---|---|
| X | Close (tooltip) | Fermer | `action.close` | gets `type="button"` and `data-i18n-title` |
| Open on WT Live | Open on WT Live | Ouvrir sur WT Live | `wl.openWeb` | ghost, right group, just before the primary, external-link icon; system browser, live.warthunder.com/post only |
| Close button | - | - | `action.close` | removed: an info dialog has the X and no Cancel (foundation 3.3); Esc and X still close |
| Reason line | Installing this needs War Thunder's folder (Settings > War Thunder). / Installing… | Installer ceci demande le dossier de War Thunder (Paramètres > War Thunder). / Installation… | `wl.needGame` (new, `{where}` = `where('settings:game')`, the shell's form), `mo.working` | new muted `<span class="foot-left" id="wlWhy">` on the left, filled by `wlOpen` when the primary is disabled, empty otherwise |
| Install / Install again | Install / Install again | Installer / Réinstaller | `mo.install`, `wl.installAgain` | primary, play icon removed (`#wlGo` keeps its `<span>`, written by `wlOpen`) |

### 3.2 Picture zoom (`#dlgZoom`)

Kept as is: full window, the small picture at once then the large one, prev / next icon buttons (hidden for one picture), close icon, "n / N", Left and Right keys, Esc. The three icon-only buttons are allowed (foundation 4.4 case 1) and already have tooltips (`wl.prev`, `wl.next`, `action.close`).

### 3.3 Files the game no longer has (`#dlgFix`)

```
+-------------------------------------------------- 780 px --+
| Files the game no longer has                           [x] |
| This vehicle was made for an older version ... (hint)      |
| +--------------------------------------------------------+ |
| | dm_t65 [Stops the game]        | [dm_t64b . closest v] | |
| | gameData/units/.../dm_t65.blk  |                       | |
| +--------------------------------------------------------+ |
+------------------------------------------------------------+
|                                    [Cancel]  [Install]     |   install mode
|                                    [Cancel]  [Repair]      |   Repair / Edit replacements mode
+------------------------------------------------------------+
```

- Primary named after what it does: **Install** before an install (`mo.install`), **Repair** from a row (`mo.repair`); today both say "Use these" (`mo.fixGo`, left unused).
- Vocabulary: "replacement" everywhere (hint, spinner "Looking for replacements...", the row button). FR "remplacement".
- Kept: the per-file select ("Leave it as it is" except for files that stop the game, up to 40 options, "closest"), the spinner while ranking, the primary disabled until loaded, "Applying..." and staying open on a failed repair, Cancel / X / Esc = nothing installed or changed (`close` event resolves `MO.fixing` with null, so `MO.busy` can't stay stuck).
- A failed repair's error toast is now seen: the shell's `toast()` draws it inside the open dialog (foundation 4.14); today it sits under the backdrop.
- X and Cancel get `type="button"`; X gets `data-i18n-title="action.close"`.

### 3.4 Which vehicle is it for? (`#dlgSkin`)

```
+---------------------------------------------------- 560 px --+
| Which vehicle is it for?                                 [x] |
| The files don't say. The game itself goes by the name ...    |
| desert_tiger                       14 files . 22 MB          |
| [Tiger H1 (Germany, IV, Heavy tank)        ]                 |
|  ! Choose a vehicle from the list.      <- inline, if needed |
+--------------------------------------------------------------+
|                                     [Cancel]  [Install]      |
+--------------------------------------------------------------+
```

- A row whose name matches no vehicle gets the field error look (danger border, the message under it, foundation 3.5) and the focus; the toast goes (today the toast says only "Vehicle name", under the backdrop). A message raised by a dialog shows in that dialog (foundation 3.3).
- New key `mo.askNoMatch`: Choose a vehicle from the list. / Choisissez un véhicule dans la liste.
- Kept: one row per unclear folder, the datalist `#moVehicles` of every non-hidden vehicle as "Name (Nation, Rank, Category)", the prefilled guess, Cancel / X / Esc forgets the staged files (`mods/forget`) and resolves `MO.waiting`.

---

## 4. Entries other places show

| entry | place | what Mods provides | change |
|---|---|---|---|
| Skins block of a vehicle | Test drive > 1 Vehicle preview, and 2 Prepare (hero) | `moPanelHTML(v)` | each skin row: name, [View in 3D], [Open the folder] as `.btn btn-sm` with words (today two icon-only buttons, foundation 4.4); same `data-act="skin3d"` / `"skinOpen"`. Shown only when the vehicle has skins, as today: no empty line (decisions, Test drive Q2), so `moPanelHTML` still returns `''` without skins. Hidden in AI unit mode (as today). |
| Custom sight picker | Test drive > 2 Prepare > Ammunition > Custom sight | `S.sights`, fed by `MO.sights` | `importSight` (app.js) also sets `MO.sights` and calls `moRefresh()`, so a sight added from Prepare shows in Mods > Sights and in the counts at once (today only a Mods reload showed it, Coupling "S.sights shared"). |
| Imported missions of a package or a WT Live mission | My library > My missions, My maps, My setups | `addImportedMissions` (library.js), unchanged | WT Live's Missions kind line says where they land (`wl.missionHint`). |
| Package weapons | My library > My weapons ("From your vehicle packages"), Prepare > Loadout > Custom pylons | `reloadWeapons`, `moWeaponsChanged` | `myw.fromPackagesHint` is My library's key and text (`library.md`); Mods only gives its `{where}`, "Mods > Mod vehicles" (`moWhere('vehicles')`). |
| Missing package file | toast from a mission | - | `toast.missingPart` is Test drive steps 3-4's key and text (`try-map-launch.md`); it names "Mods > Mod vehicles". |
| Vehicle links | My battles, What changed, My hangar, Challenges, Test bench, Mods | `mbVehicle` / `mbFollow` (history.js) | all links get the tooltip "Open in Test drive" (`action.openInDrive`, foundation 2.5), so a link that leaves the page says so (confusing point 17). One line in `mbVehicle`, shared. |
| Uninstall part "Mods installed by WTFTD" | Settings > Uninstall WTFTD | counts from the server | kept as is; the shell owns the dialog and switches its French to "vous"; the text in 6.3 does that and also says "hangar scene(s)". |
| Open a Mods tab from elsewhere | any place | new `moShow(tab, wlType)` | the one way to land on a given tab (toast actions "Open {name}" with `action.openTab`, the empty-state buttons, and any later link). It goes through `showView('mods')`, so in AI unit mode it cancels the loadout and stays on Map like every programmatic page change (foundation 6.1 item 1, review 2). |

---

## 5. Confusing points of the inventory, one by one

| # | today (inventory, Mods area) | fix | where in this doc |
|---|---|---|---|
| 1 | Mods is the 6th sub-tab of Vehicles; "Modifications" (step.mods) is a second "mods" | Mods is its own place; the Prepare section is renamed Characteristics (foundation 5.2). The code namespaces `mods.*` / `mo.*` stay (keys are not user-facing). | 1.1 |
| 2 | Default inner tab is Skins although WT Live is first | new users land on WT Live; a stored tab still wins | 0, 7.2 |
| 3 | "Install .zip files" in Skins, Sounds and Vehicles auto-detects: a vehicle zip picked in Skins lands in Vehicles silently | same label "Install from .zip…" everywhere, the Skins help says any mod .zip works and goes to its tab, and the install toast offers "Open {name}" (`action.openTab`) when it landed in another tab | 2.2, 7.2 |
| 4 | "drop them here: each goes where it belongs", but a dropped hangar zip fails, a sight pack fails, a .blk sight imports a mission | a drop goes where the current tab's Install button would put it (hangar on Hangar scenes, .zip/.blk on Sights, auto elsewhere); the shell's drop overlay and the hint under the button say it per tab | 1.2, 7.2, 7.4 |
| 5 | Delete arms forever; a vehicle package's first click also pops a weapons toast | the shared `armed()` helper: 4 s (10 s for a vehicle package, while its toast shows), disarmed on tab or page change and when focus leaves the list; armed text "Click again to delete" | 1.2, 2.4, 7.2 |
| 6 | Icon-only buttons: skin row folder, panel skin cube and folder, zoom buttons | words on the skin row and panel buttons; zoom keeps icons (allowed case, tooltips exist) | 2.2, 3.2, 4 |
| 7 | Every vehicle package shows an aircraft icon | the vehicle's picture, else its class icon | 2.4 |
| 8 | "Stand-ins (n)" is obscure; Repair only when files are missing | "Edit replacements (n)" and the word "replacement" in the dialog; Repair stays only for missing files (nothing to repair otherwise), and the dialog's primary says Repair | 2.4, 3.3 |
| 9 | Sights > Open the folder opens UserSights while Delete acts on WTFTD's library | two groups; Open the folder on the UserSights group | 2.5 |
| 10 | Sights installed in Mods, picked in the panel, which has its own import | the help names the picker with `where()`; both imports feed one library and both lists now update together | 2.5, 4 |
| 11 | "Use sound mods" often disabled, reason in small grey text; config.blk only in the warning | setting row with a help line naming config.blk, the lock reason in warn colour, and the missing "install one first" reason | 2.3 |
| 12 | Hangars need a hand edit of config.blk; the line is only in a row and a 30 s toast | three visible steps on the tab | 2.6 |
| 13 | WT Live search only on Enter, not remembered while type and sort are | a Search button; not remembered on purpose (said in 2.1), the field keeps its value while the app runs; a no-match empty state with Clear the search | 2.1 |
| 14 | "Installed" is per browser and its button reinstalls; the dialog says "Install again" | Installed is a status on the card; Install again only in the post dialog. The per-browser record stays (it is checked against what is still installed, so it is right in practice; moving it to the server would be a server change for no visible gain) | 2.1 |
| 15 | Without a game folder the whole page, WT Live included, says "choose it in Settings" | WT Live browses without it; the other tabs show the shell's no-game block with [Set War Thunder's folder] | 1.2, 2.1 |
| 16 | The count leaves out sights; the sound count reads "sound mod(s) or file(s)" | one count per tab, the place count is their sum; Sights counts WTFTD's library only | 1.1 |
| 17 | A WT Live mission lands in My missions / My maps / My vehicles, nothing in Mods; a skin's vehicle link leaves Mods | the Missions kind line says where they land; links carry "Open in Test drive" | 2.1, 4 |
| 18 | Pictures of mod vehicles and skins are rendered silently in the background | kept silent on purpose: it only fills thumbnails, a message would be noise; until a picture exists the row shows the class icon (point 7) | 2.4 |
| 19 | Dead or unused: `MO.allowed`, `mo.gameRunning`, `wl.missionDone`, `wl.missionHint`, the server's `comments` sort | `wl.missionHint` is used again (2.1); the others are left (foundation 5.3: keys are not pruned; `MO.allowed` is part of the server reply; offering a 4th sort is a feature nobody asked for) | 6 |
| I592 (sweep) | Mod removal refused while the game runs, as a surprise toast on Sounds and Hangars | running notice on the three tabs, Delete and Repair disabled with the reason, the click check kept | 1.2 |

---

## 6. Words

### 6.1 New keys (all 11 locales, same placeholders, no long dash)

| key | EN | FR |
|---|---|---|
| `mo.purpose.live` | Mods shared by players on live.warthunder.com, installed in one click. | Les mods partagés par les joueurs sur live.warthunder.com, installés en un clic. |
| `mo.purpose.skins` | Paint schemes in the game's UserSkins folder, installed by WTFTD or added by hand. | Les peintures du dossier UserSkins du jeu, installées par WTFTD ou ajoutées à la main. |
| `mo.purpose.sounds` | Sound mods in the game's sound/mod folder, and the switch that lets the game load them. | Les mods de son du dossier sound/mod du jeu, et l'interrupteur qui permet au jeu de les charger. |
| `mo.purpose.vehicles` | Custom vehicle packages: their vehicles join the vehicle list, their test missions My library. | Les paquets de véhicules personnalisés : leurs véhicules rejoignent la liste des véhicules, leurs missions de test Ma bibliothèque. |
| `mo.purpose.sights` | Tank sights for your missions: WTFTD's library and your game's UserSights folder. | Les viseurs de char pour vos missions : la bibliothèque de WTFTD et le dossier UserSights de votre jeu. |
| `mo.purpose.hangars` | Custom hangar scenery: WTFTD installs the files, one line in config.blk turns a scene on. | Les décors de hangar personnalisés : WTFTD installe les fichiers, une ligne dans config.blk active un décor. |
| `mo.dropHint` | Or drop .zip files on this page. | Ou déposez des fichiers .zip sur cette page. |
| `mo.dropHintSight` | Or drop .zip or .blk files on this page. | Ou déposez des fichiers .zip ou .blk sur cette page. |
| `mo.findLive` | Find some on WT Live | En trouver sur WT Live |
| `mo.useSoundsHelp` | Adds the line enable_mod:b=yes to the game's config.blk (a copy of the file is kept). | Ajoute la ligne enable_mod:b=yes au config.blk du jeu (une copie du fichier est gardée). |
| `mo.soundNeedOne` | Install a sound mod first: there is nothing to turn on. | Installez d'abord un mod de son : il n'y a rien à activer. |
| `mo.waitClosed` | Waits until War Thunder is closed. | Attend que War Thunder soit fermé. |
| `mo.hangarRunning` | War Thunder is running: a hangar scene installed now is there after a restart. To remove one, close the game first. | War Thunder est lancé : un décor de hangar installé maintenant sera là après un redémarrage. Pour en retirer un, fermez d'abord le jeu. |
| `mo.repairRunning` | Close War Thunder to repair a vehicle package: the game may be using its files. | Fermez War Thunder pour réparer un paquet de véhicule : le jeu utilise peut-être ses fichiers. |
| `mo.hangarHow` | How to use a hangar scene | Utiliser un décor de hangar |
| `mo.hangarStep1` | Close War Thunder. | Fermez War Thunder. |
| `mo.hangarStep2` | Open config.blk in the game folder and add the scene's line (Copy the line). | Ouvrez config.blk dans le dossier du jeu et ajoutez la ligne du décor (Copier la ligne). |
| `mo.hangarStep3` | Start the game: the hangar shows the scene. Take the line out before you delete the scene. | Lancez le jeu : le hangar affiche le décor. Retirez la ligne avant de supprimer le décor. |
| `mo.sightGroupGame` | Your game's UserSights folder | Le dossier UserSights de votre jeu |
| `mo.sightLibHint` | Added from WT Live, a .zip or a .blk. Delete removes a sight from this library only. | Ajoutés depuis WT Live, un .zip ou un .blk. Supprimer retire un viseur de cette bibliothèque seulement. |
| `mo.sightGameHint` | Yours: WTFTD offers them in the sight picker and never deletes them. | Les vôtres : WTFTD les propose dans le choix du viseur et ne les supprime jamais. |
| `mo.sightLibEmpty` | No sight in WTFTD's library yet. | Aucun viseur dans la bibliothèque de WTFTD pour l'instant. |
| `mo.askNoMatch` | Choose a vehicle from the list. | Choisissez un véhicule dans la liste. |
| `mo.noGameLive` | You can browse WT Live, but installing into the game needs War Thunder's folder. | Vous pouvez parcourir WT Live, mais installer dans le jeu demande le dossier de War Thunder. |
| `wl.searchGo` | Search | Rechercher |
| `wl.noMatch` | No post matches “{q}”. | Aucune publication ne correspond à « {q} ». |
| `wl.clearSearch` | Clear the search | Effacer la recherche |
| `wl.needGame` | Installing this needs War Thunder's folder ({where}). | Installer ceci demande le dossier de War Thunder ({where}). |

Shared keys used here (foundation 5.4 and the shell; Mods never redefines them): `place.mods`, `action.close`, `action.cancel`, `action.delete`, `action.armDelete`, `action.openTab` (`{name}` = the Mods tab label, `t('mo.<tab>')`), `action.openInDrive`, `action.retry` (WT Live's Try again), `action.setGameDir`, `game.notFound`, `settings.howto`. The drop overlay's texts are the shell's keys: `share.dropMods` (new in the shell's words) and the two foundation 3.3 adds, named here `share.dropSights` "Drop to add these sights" / "Déposez pour ajouter ces viseurs" and `share.dropHangars` "Drop to install these hangar scenes" / "Déposez pour installer ces décors de hangar". Mods uses no `action.openSettings` (every Settings jump here is about the game folder, so it is `action.setGameDir`).

### 6.2 Changed texts, key kept

| key | EN | FR |
|---|---|---|
| `mo.vehicles` | Mod vehicles | Véhicules mods |
| `mo.hangars` | Hangar scenes | Décors de hangar |
| `wl.type.model` | Mod vehicles | Véhicules mods |
| `wl.type.location` | Hangar scenes | Décors de hangar |
| `mo.fromZip` | Install from .zip… | Installer depuis un .zip… |
| `mo.fromFolder` | Install from a folder… | Installer depuis un dossier… |
| `mo.fromZipBlk` | Install from .zip or .blk… | Installer depuis un .zip ou un .blk… |
| `mo.fixEdit` | Edit replacements ({n}) | Modifier les remplacements ({n}) |
| `mo.fixEditHint` | The files this package names that the game no longer has, and their replacements: change them any time. | Les fichiers que ce paquet cite et que le jeu n'a plus, et leurs remplacements : modifiables quand vous voulez. |
| `mo.fixLoading` | Looking for replacements... | Recherche des remplacements... |
| `mo.fixHint` | This vehicle was made for an older version of the game: it names files the game has renamed or removed since. Pick a replacement for each; the closest comes first. The damage model needs one: without it the game stops at its start. Weapons and presets may stay as they are: they only fail when used. | Ce véhicule a été fait pour une ancienne version du jeu : il cite des fichiers que le jeu a renommés ou retirés depuis. Choisissez un remplacement pour chacun ; le plus proche vient en premier. Le modèle de dégâts en a besoin : sans lui, le jeu s'arrête au démarrage. Les armes et presets peuvent rester tels quels : ils échouent seulement à l'usage. |
| `mo.repairedHint` | Its files now name the replacements you picked. The damage in battle may differ a little from what its author made. | Ses fichiers citent maintenant les remplacements que vous avez choisis. Les dégâts en bataille peuvent un peu différer de ce que son auteur avait prévu. |
| `mo.noHangar` | No hangar scene installed by WTFTD. | Aucun décor de hangar installé par WTFTD. |
| `mo.hangarInstalled` | Hangar scene installed: {name} | Décor de hangar installé : {name} |
| `mo.hangarRemoveRunning` | Close War Thunder to remove a hangar scene: the game may be using its files. | Fermez War Thunder pour retirer un décor de hangar : le jeu utilise peut-être ses fichiers. |
| `mo.hangarWarning` | A hangar scene from WT Live or a .zip: WTFTD puts its files in the game folder, never over one of the game's, and never changes config.blk. You add the scene's line there yourself, with the game closed, and take it out before deleting the scene. | Un décor de hangar de WT Live ou d'un .zip : WTFTD met ses fichiers dans le dossier du jeu, jamais par-dessus ceux du jeu, et ne modifie jamais config.blk. Vous y ajoutez vous-même la ligne du décor, jeu fermé, et la retirez avant de supprimer le décor. |
| `mo.noSkinHint` (now the Skins help) | Pick or drop .zip files, or a folder, that you trust: WTFTD works out which vehicle each skin is for, and asks when it can't tell. Any mod .zip works on this page: a sound mod or a vehicle package goes to its own tab. | Choisissez ou déposez des .zip, ou un dossier, de confiance : WTFTD trouve à quel véhicule chaque skin est destiné, et vous demande s'il ne sait pas. Tout .zip de mod marche sur cette page : un mod de son ou un paquet de véhicule va dans son propre onglet. |
| `mo.vehicleWarning` | A vehicle of its own: a War Thunder custom-vehicle package (.zip with content and UserMissions). WTFTD installs it into the game as its README says, adds its vehicles to {vehicle} and imports its test missions into {missions}. Only content/pkg_local, content/pkg_user and UserMissions are written; Delete takes all of it back. | Un véhicule à part entière : un paquet de véhicule personnalisé de War Thunder (.zip avec content et UserMissions). WTFTD l'installe dans le jeu comme le dit son README, ajoute ses véhicules à {vehicle} et importe ses missions de test dans {missions}. Seuls content/pkg_local, content/pkg_user et UserMissions sont écrits ; Supprimer retire tout. |
| `mo.vehicleInstalledHint` | Find it in {vehicle} with the search, and take it onto any map; its test missions are in {missions}. | Retrouvez-le dans {vehicle} avec la recherche, et emmenez-le sur n'importe quelle carte ; ses missions de test sont dans {missions}. |
| `mo.weaponsIn` | Its weapons are in {where}, for any aircraft's pylons: {names}. | Ses armes sont dans {where}, pour les pylônes de n'importe quel avion : {names}. |
| `mo.weaponsUsed` | My weapons or saved loadouts carry them ({n}): those pylons stay empty from then on. | Mes armes ou des armements enregistrés les portent ({n}) : ces pylônes resteront vides. |
| `mo.sightWarning` | WTFTD keeps its own sights in a library (from WT Live, a .zip or a .blk) and lists those of your game's UserSights folder. Pick one in {where}: each mission then puts it in the game for that vehicle. | WTFTD garde ses propres viseurs dans une bibliothèque (de WT Live, d'un .zip ou d'un .blk) et liste ceux du dossier UserSights de votre jeu. Choisissez-en un dans {where} : chaque mission le met alors dans le jeu pour ce véhicule. |
| `mo.err.running` | War Thunder is running: close it first. | War Thunder est lancé : fermez-le d'abord. |
| `mo.err.noGame` | War Thunder wasn't found on this PC: set its folder in {where}. | War Thunder est introuvable sur ce PC : indiquez son dossier dans {where}. |
| `wl.hint` | Mods shared by players on WT Live (live.warthunder.com), read here without an account. Install puts one where it belongs, with the same checks as a .zip you pick. Made by players, not by Gaijin. | Les mods partagés par les joueurs sur WT Live (live.warthunder.com), lus ici sans compte. Installer met chacun à sa place, avec les mêmes contrôles qu'un .zip que vous choisissez. Faits par des joueurs, pas par Gaijin. |
| `wl.hintHangar` | Hangar scenes: Install puts their files in the game, then {where} gives you the line to add to config.blk yourself. | Décors de hangar : Installer met leurs fichiers dans le jeu, puis {where} vous donne la ligne à ajouter vous-même dans config.blk. |
| `wl.missionHint` | A mission goes to {missions}, with its map in {maps} and its vehicle in {setups}. | Une mission va dans {missions}, avec sa carte dans {maps} et son véhicule dans {setups}. |
| `wl.sightsHint` | Pick one in {where}. | Choisissez-en un dans {where}. |

Placeholders filled by the caller: `{vehicle}` = `where('vehicles')` (Test drive > Vehicle), `{missions}` = `where('missions')`, `{maps}` = `where('mymaps')`, `{setups}` = `where('setups')`, `{where}` in `mo.weaponsIn` = `where('myweapons')`, in `mo.sightWarning` / `wl.sightsHint` = `moSightWhere()` (Test drive > Prepare > Ammunition > Custom sight), in `wl.hintHangar` = `moWhere('hangars')` (Mods > Hangar scenes), in `mo.err.noGame` and `wl.needGame` = `where('settings:game')` (the shell's form: Settings > War Thunder).

### 6.3 French "vous" and texts naming Mods elsewhere

FR texts only (EN unchanged), so Mods speaks "vous" like the rest (foundation 5.3):

| key | FR |
|---|---|
| `mo.vehicleRunning` | War Thunder est lancé : un véhicule installé maintenant sera là après un redémarrage du jeu. Pour en retirer un, fermez d'abord le jeu. |
| `mo.vehicleRestart` | Redémarrez War Thunder pour l'utiliser : le jeu lit les nouveaux véhicules et leurs textes à son démarrage. |
| `mo.vehicleRemoveRunning` | Fermez War Thunder pour retirer un véhicule : le jeu utilise peut-être ses fichiers. |
| `mo.soundRunning` | War Thunder est lancé : un mod de son installé maintenant s'entendra après un redémarrage. L'interrupteur et le retrait attendent que le jeu soit fermé : il peut réécrire config.blk en quittant et utilise les banques de sons. |
| `mo.soundRestart` | Redémarrez War Thunder pour l'entendre (avec « Utiliser les mods de son » activé). |
| `mo.soundRemoveRunning` | Fermez War Thunder pour retirer un mod de son : le jeu utilise peut-être ses banques de sons. |
| `mo.stops` | Fait pour une ancienne version du jeu : il demande {name}, que le jeu n'a plus, et le jeu s'arrête au démarrage (FATAL ERROR « BLK not found »). Supprimez-le, jeu fermé. |
| `mo.err.noSightDir` | Le dossier UserSights du jeu est introuvable : lancez War Thunder une fois avec votre compte. |
| `mo.hangarLine` | Pour l'utiliser, mettez cette ligne dans config.blk (dans le dossier du jeu), jeu fermé : {line} |
| `mo.copyByHand` | Sélectionnez-la et copiez-la à la main. |
| `mo.onByHand` | Activé par une ligne à vous dans config.blk : WTFTD n'y touche pas. |
| `mo.err.byHand` | Cette ligne de config.blk est la vôtre : WTFTD n'y touche pas. |
| `mo.err.noSkin` | Aucun skin dans ce que vous avez choisi. |

Texts other places own that name Mods: `toast.missingPart` (Test drive steps 3-4) and `myw.fromPackagesHint` (My library) keep their owners' texts; both name "Mods > Mod vehicles", which `moWhere('vehicles')` builds. The Uninstall hints below are the shell's keys; the shell switches their French to "vous", and this text does that and says "hangar scene(s)" too:

| key | EN | FR |
|---|---|---|
| `uninstall.modsHint` | {skins} skin(s), {sounds} sound mod(s), {vehicles} vehicle package(s), {hangars} hangar scene(s). What you installed yourself stays. | {skins} skin(s), {sounds} mod(s) de son, {vehicles} paquet(s) de véhicules, {hangars} décor(s) de hangar. Ce que vous avez installé vous-même reste. |
| `uninstall.modsConfigHint` | … {hangars} hangar scene(s), and config.blk goes back as it was. What you installed yourself stays. | … {hangars} décor(s) de hangar, et config.blk revient tel qu'il était. Ce que vous avez installé vous-même reste. |

Keys no longer shown by Mods but kept (foundation 5.3, no pruning; some are built dynamically): `mo.hint`, `mo.skinCount`, `mo.soundCount`, `mo.vehicleCount`, `mo.sightCount`, `mo.hangarCount`, `mo.noVehicleHint`, `mo.noSightHint`, `mo.noHangarHint`, `mo.fixGo`, `mo.gameRunning`, `wl.missionDone`. Still shown when they occur: every `mo.err.*`, `wl.err.*`, `share.gameErr.*`. Mods no longer reads `mb.noGame` (the shell's block replaces it). Not created: `mo.openTab`, `mo.panelNone` and a Mods `game.noFolder` (superseded by the shared keys).

---

## 7. Implementation (safe, mostly moves)

Ships as one step after foundation step 3 (router and bars), with the tests green. The server is not touched.

### 7.1 index.html

1. Delete `<button class="subtab" data-view="mods">…#modsCount…</button>` from the old sub-bar; the Mods place button holds `<span class="tab-count" id="modsCount">` (foundation 6.1).
2. Move the `#moTabs` element into `<div class="ptabs" data-place="mods">` of the sub-bar. New markup of each button (no class `subtab`):
   `<button data-tab="skins" role="tab"><span data-i18n="mo.skins"></span><span class="tab-count" data-mocount="skins"></span></button>` (WT Live has no count span).
3. `#view-mods`: remove the static `.page-head` (moRender writes it); keep `#moBody`, `#moZip`, `#moFolder`.
4. `#dlgLive` foot: remove the Close button; add `<span class="muted foot-left" id="wlWhy"></span>` first; then `#wlWeb` (ghost, no `foot-left`), then `#wlGo`, which loses its play `<svg>` and keeps its `<span>`.
5. `#dlgFix`, `#dlgSkin`, `#dlgLive`: X and Cancel get `type="button"`, X gets `data-i18n-title="action.close"`; `#moFixGo` `data-i18n` becomes `mo.install` (moAskFix sets it per mode anyway).
6. No inline handler, no inline script (test_safety).

### 7.2 mods.js (every change is small and keeps the existing function)

| what | change |
|---|---|
| `MO` | default tab `store.get('modsTab', 'live')`; new field `help: {}`; `MO.arm` goes (the shared `armed()` holds the armed key) |
| `moRefresh` | counts: `const n = { skins, sounds, vehicles, sights: (MO.sights?.sights || []).filter(s => !s.folder).length, hangars }` (sights: WTFTD's library only, a UserSights sight has `s.folder`); `#modsCount` = their sum (or ''), `$$('#moTabs [data-mocount]')` filled from `n` (forEach: no throw) |
| `moRender` | sets `.active` and `aria-selected` on `#moTabs button`; no longer hides `#moTabs`; `!MO.game` on every tab but `live`: `moHead(tab)` without actions, then the shell's `noGameHTML()` (replaces today's `mb.noGame` line); adds the `open` attribute to the help fold from `MO.help[MO.tab]` |
| new `moHead(tab, actions, drop)` | the page head of 1.2 (title, purpose, busy pill, actions, drop hint) |
| new `moRunHTML(kind)` | the running notice, or '' when `!MO.running` |
| `moRemoveButton` | `.btn-danger`, or when ``isArmed(`mod:${kind}\|${name}`)`` `.btn-danger-solid` + `action.armDelete`; `disabled` + title for vehicle, sound, hangar while `MO.running` |
| `moErr` | passes `where: where('settings:game')` with `name` (used by `mo.err.noGame`, ignored by the other codes); duration 10 s (errors, foundation 4.14) |
| toasts | durations follow foundation 4.14: 6 s plain (today 3, 5, 8 or 9 s), 10 s errors (today 7, 8 or 9 s); three keep today's longer time, because they carry more to read or a line to copy (section 9): the vehicle package install toast (8 to 14 s by its lines), the hangar line toast (30 s), the copy-by-hand fallback (15 s) |
| `moSkinsHTML`, `moSoundsHTML`, `moVehiclesHTML`, `moSightsHTML`, `moHangarsHTML` | head + fold + notice + list + empty state as in section 2; the action-row `.mo-actions` and its count text go; Sounds gets the setting card with the lock reason (`!MO.sounds.length` gives `mo.soundNeedOne`); Mod vehicles' thumbnail and Open in Test drive (`data-mbvehicle="<first id>"`, handled by the `mbFollow(e)` already at the end of the click handler); Sights splits `st.sights` by `!s.folder` into two groups; Hangar scenes gets the three steps |
| `moPanelHTML` | words on the two buttons; still `''` when the vehicle has no skin (no empty line) |
| `moGameClosed` | key map gains `repair: 'mo.repairRunning'` |
| `moAskFix` | `go.textContent = t(apply ? 'mo.repair' : 'mo.install')` when it opens; the `#moFixGo` handler restores `t('mo.repair')` instead of `t('mo.fixGo')` |
| `moFinish` | each install toast gets the action "Open {name}" (`t('action.openTab', { name: t('mo.' + tab) })`) → `moShow(tab)` when the kind's tab is not `MO.tab` (at most 2 actions: hangar already has Copy the line) |
| new `moShow(tab, wlType)` | `MO.tab = tab`, store it, optional `WL.type`; `showView('mods')` if Mods is hidden, else `disarm()` and `moRender()` (in AI unit mode `showView` cancels and stays on Map, foundation 6.1 item 1) |
| new `moWhere(tab)`, `moSightWhere()` | "Mods > {tab label}", "{where('prepare')} > {step.ammo} > {sight.label}" |
| new `moPicked(files, kind)` | the body of today's `#moZip` change handler (sight → `moSightFiles`, hangar → one `moSend` per file, else `moSendMany`), plus a busy guard at the top (today the hangar loop has none, which a drop could hit) |
| new `moDrop(files)` | synchronous: filters by tab (`.zip`, plus `.blk` on Sights), calls `moPicked(list, tab kind)` without awaiting, returns whether it took any (a drop with nothing for this tab falls through to the shell's import) |
| new `moDropKey()` | the overlay text key for the current tab: `share.dropSights` on Sights, `share.dropHangars` on Hangar scenes, `share.dropMods` on the others |
| `bindMods` | `#moTabs` click uses `e.target.closest('[data-tab]')` (labels are now spans) and calls `disarm()`; `#moZip` change calls `moPicked`; `#moBody` click: `data-wlgo` → `moShow('live', type)`, Repair calls `moGameClosed('repair')` first, `data-morm` uses the shared helper (below); a `toggle` listener (capture) on `#moBody` stores `MO.help[MO.tab]`; a `focusout` listener on `#moBody` calls `disarm()` when focus leaves it; `#moAskGo` marks the row `.err` instead of the toast. No `data-mosettings`: the no-game buttons carry `data-open-settings="game"`, bound once by the shell |
| `data-morm` click | ``const key = `mod:${d.kind}\|${d.morm}`; if (!armed(key, { ms: d.kind === 'vehicle' ? 10000 : 4000, render: moRender })) { if (d.kind === 'vehicle') moWeaponsGo(d.morm); return; }`` then the remove as today. The game-running check (`moGameClosed`) still runs before arming |

Kept untouched (toast durations aside): `moAction`, `moPictures`, `moPreview`, `moOpen`, `moVehiclesIn`, `moShortNames`, `moSightFiles`, `moHangarLine`, `moLoad`, `openModsView`, `moWorking`, `moSendMany`, `moSend`, `moAsk`, `moFew`, `moWeaponsChanged`, `moWeaponsGo`, `moFixFirst`, `moCopy`, the `close` handlers of `#dlgFix` and `#dlgSkin`, every route and payload.

### 7.3 wtlive.js

| what | change |
|---|---|
| `WL_TYPES` | order `['camouflage', 'sound', 'model', 'sight', 'location', 'mission']`; default stays `'model'` |
| new `WL_GAME` | `new Set(['skin', 'sound', 'vehicle', 'hangar'])` (post kinds that write into the game folder) |
| `wlButton` | doing: disabled progress button (as today, not primary); installed: `.wl-done` status; else `.btn btn-sm` Install, disabled when `MO.busy` or `!MO.game && WL_GAME.has(p.kind)` |
| `wlHTML` | `moHead('live')`, the fold (`wl.hint`), the no-game notice (its button `action.setGameDir` with `data-open-settings="game"`), the toolbar: the kinds as `.chipbtn` buttons (`.active` + `aria-pressed`, `data-wltype` kept) in `.wl-types` (no longer a `.seg`), the visible Sort label and the Search button (`data-wlsearch`), the kind line, the three empty states (`data-wlclear`, `data-wlmore`) |
| `wlOpen` | `#wlGo` disabled for the same reasons, `#wlWhy` says which (`wl.needGame` with `where('settings:game')`, or `mo.working`), empty when enabled |
| `bindLive` | `data-wlsearch` does what Enter does; `data-wlclear` empties `WL.q` and re-renders |

`wlEndHTML`: its retry button reads `t('action.retry')` instead of `t('wl.more')` (one word change). Kept untouched: `wlLoad`, `wlFoot`, `wlWatch` (root `.content`), `wlBig`, `wlZoom`, `wlButtons`, `WL_LISTS`, `wlIsInstalled`, `wlMark`, `wlInstall`, the zoom and `#wlWeb` bindings, `wtftd.wlType`, `wtftd.wlSort`, `wtftd.wlInstalled2`.

### 7.4 Other files (one or two lines each)

- share.js drop (the shell owns it, foundation 3.3 and shell 11.1): in its `drop` handler, Mods' branch stays first: `if (!$('#view-mods').classList.contains('hidden') && moDrop(files)) { e.preventDefault(); return; }` replaces today's zip-only branch (still synchronous before any await, so `preventDefault` works). Its overlay text on Mods is `t(moDropKey())`, elsewhere `share.dropImport`. Other pages unchanged (a .zip/.blk is a mission import).
- app.js `ping`: when `p.running` changes and Mods is shown on another tab than WT Live, `moLoad().catch(() => {})`, so the running notice and the disabled buttons follow the game without reopening the page (today `MO.running` is only read when the page opens or after an action). An armed Delete survives that re-render (the armed key is state, not a DOM flag).
- app.js `importSight`: `MO.sights = S.sights; moRefresh();` in place of `renderDrawer()` (moRefresh re-renders the drawer when its hero is there).
- history.js `mbVehicle`: `title="${esc(t('action.openInDrive'))}"` on the link button (foundation 2.5).
- app.css: remove `#moTabs { grid-template-columns: repeat(6 …) }`, `.mo-actions` rules, `.wl-types`' `.seg` look; add `#moTabs > button` to the sub-bar tab rule (same declarations as `.subtab`, active underline), `.wl-types` as a wrapping row of `.chipbtn`, `.mo-run`, `.mo-group` (group head: label + count + action), `.wl-done`, `.mo-ask-row.err` (danger border, message shown), `.mo-steps` (numbered steps, 24 px number circles like the step bar but static); `.mo-fix-row`'s one-column rule moves from 640 px to 760 px (1.4). Keep `.mo-list`, `.mo-fix-*`, `.wl-*`, `.mo-panel`, `.mo-skin`, `.mo-ask-row`.
- locales: section 6 in the 11 files.

### 7.5 Coupling of the inventory, each handled

| coupling | how it holds |
|---|---|
| `#modsCount` written unguarded | kept, once, on the place button; test 7.6 checks it |
| WT Live paging observes `.content` | Mods scrolls in `.content` like every page; the sub-bar is outside it |
| Mods' place in MENUS / showView | `PLACES.mods = ['mods']` (foundation 6.1); `menuPages('mods')` keeps `mods` since no `.subtab[data-view="mods"]` exists |
| `#view-mods` visibility read in moRefresh and share.js | id kept |
| two handler sets on `#moBody`, gated by `MO.tab === 'live'` | WT Live stays a Mods tab; the head is rendered inside `#moBody`, so the same delegation catches its buttons |
| delete arming across re-renders (ping, install, poll) | the shared state-based `armed()` (foundation 4.15): the row renderer reads `isArmed(key)`, so a redraw keeps the armed label and its timer |
| ids queried at boot by bindMods / bindLive | all kept (`#moTabs #moBody #moZip #moFolder #moAskGo #moFixGo #dlgFix #dlgSkin #wlImages #dlgZoom #wlWeb #wlGo`); test 7.6 |
| the vehicle panel embeds Mods | `#drawer .hero` exists in preview and Prepare (foundation 6.2); `skin3d`, `skinOpen` kept in the drawer switch |
| `S.sights` shared | both ways now: Mods → `S.sights` (moRefresh, as today), Prepare → `MO.sights` (7.4) |
| cross-file functions | `mbFollow` keeps `showView('vehicles')` (page kept); `#view-myweapons` kept |
| dialog close semantics | the dialogs stay dialogs; their `close` events still resolve `MO.fixing` and `MO.waiting`, so `MO.busy` can't stay stuck |
| CSS tied to structure | `#moTabs` leaves `.hg-tabs`/`.seg`: My hangar's tabs and the Mods tabs no longer restyle each other |
| dynamic i18n keys | `mo.err.*`, `wl.err.*`, `share.gameErr.*`, `wl.type.*`, `wl.sort.*`, `mo.purpose.*` kept in every locale |
| server contract | unchanged |
| no Mods test | test 7.6 |

Traps found while designing (written here so the coder doesn't hit them):
- The `#moTabs` buttons must not get the class `subtab`: boot binds every `.subtab` to `showView(b.dataset.view)`, which would get `undefined`, fall back to `vehicles` and leave Mods on every tab click.
- `data-i18n` must move from the tab button to a leaf span, or i18n.js wipes the count span at every language change; and the click handler must use `closest('[data-tab]')`, or a click on the label span is ignored.
- Rendering the head in `#moBody` means a re-render rebuilds it: the help fold keeps its state through `MO.help`; a half-typed WT Live search is lost on a first-page reload, as today (the ping refresh skips the WT Live tab for that reason).
- Arming re-renders `#moBody` (`render: moRender`), which removes the focused Delete button; Chromium (the app window is Edge) can fire `focusout` for a removed element. The `focusout` listener must ignore that case (`!e.target.isConnected`) and act only when `e.relatedTarget` is outside `#moBody`, or the first click would disarm at once. After the render, focus goes back to the armed button (`[data-morm="…"]`) so the second click and the keyboard still work. Worth doing once in the shared helper (the shell builds it) rather than here.

### 7.6 Tests

Unchanged and expected green: tests/test_mods.py and tests/test_wtlive.py (server only; the server is untouched), test_safety (no inline handler), test_alarms (locales keep the alarm labels), test_platform (title untouched).

Add to `tests/test_places.py` (foundation 6.6), class `ModsPlace`, static, no browser:
1. `#moTabs` sits inside `data-place="mods"`; its buttons have `data-tab` in this order: live, skins, sounds, vehicles, sights, hangars; none has the class `subtab`; each label is a `<span data-i18n="mo.…">`; each tab but live has one `data-mocount` span.
2. `id="modsCount"` appears once in index.html, inside the `data-place="mods"` place button.
3. Every id that `bindMods` / `bindLive` query at boot exists once in index.html (list in 7.5, plus `#moFix #moAsk #moVehicles #wlTitle #wlMeta #wlText #wlZoomImg #wlZoomN #wlWhy`), and `#wlGo` contains a `<span>`.
4. Every literal `t('mo.…')` / `t('wl.…')` in mods.js and wtlive.js, every `wl.type.<k>` for `WL_TYPES`, `wl.sort.<k>` for `WL_SORTS`, `wl.err.<k>` for `WL_ERRORS`, `mo.purpose.<tab>` for the six tabs, and every `mo.err.<code>` for the `ModsError("<code>")` codes in wtftd/mods.py exists in all 11 locales with the same `{placeholders}` and no long dash.
5. mods.js and wtlive.js call the shared pieces and keep no copy of them: they contain `armed(` and `noGameHTML(`, and none of `MO.arm`, `armTimer`, `data-mosettings`, `mo.openTab`, `mb.noGame`, `game.noFolder` (foundation test_places item 3 checks the shared keys themselves).

Manual checks (Edge app window, scratchpad copy of the app):
- Delete on a skin: first click shows "Click again to delete", it survives a game start or stop (ping re-render), goes back after 4 s, on a Mods tab change and when focus leaves the list; a vehicle package stays armed 10 s with its weapons toast.
- Drag a hangar .zip over Hangar scenes: the overlay says "Drop to install these hangar scenes" and the drop installs it as a hangar scene; a .blk on Sights adds a sight; a .zip on WT Live installs as today.
- Without a game folder: WT Live browses, its notice's [Set War Thunder's folder] opens Settings on the folder field; the five other tabs show the shared block.

---

## 8. What stays exactly as is (summary)

Install, inspect, finish and forget through the same routes; auto-detection of a .zip's kind; the folder install for skins; the forced hangar kind; the missing-files dialog before an old package and from a row; the vehicle question for unclear skins; the sound switch logic and its config.blk backup; the hangar line and its copy fallback; the weapons warning before a package goes; the test missions imported with a package; WT Live's feed, paging, one-click install, progress, installed record and post dialog; the zoom viewer; the background pictures; every `wtftd.*` key (`modsTab`, `wlType`, `wlSort`, `wlInstalled2`) and every user file (`user/mods_manifest.json`, `user/sights/*`, `user/sights_manifest.json`, `user/config.blk.bak`); macOS shows the whole place (nothing here is Windows-only).

---

## 9. Deviations from the foundation

| foundation | here | why |
|---|---|---|
| 4.10: 2 to 5 short options use a `.seg` | WT Live's sort stays a select (3 options), now with a visible label | "Most downloaded" is not short, and it is the same Sort control as Test drive's results bar |
| 3.1: the page head is static markup | the Mods head is rendered by `moRender` in `#moBody` | its actions change per tab and must be inside `#moBody` for its delegated handlers |
| 4.14: toasts last 6 s, 10 s for errors and Undo | three Mods toasts keep today's longer time: the vehicle package install toast (8 to 14 s by its number of lines), the hangar line toast (30 s), the copy-by-hand fallback (15 s) | they carry several lines to read or a config.blk line to copy by hand; at 6 s the user would lose the line (the row's "Copy the line" stays as the lasting way) |

The counts (foundation 1.3, 1.4) and the WT Live kind chips (4.6) are no longer deviations: the foundation now says the same.

---

## 10. Open questions

All answered by the lead (`decisions.md`, Mods); nothing is left open.

1. Place count with sights: answered (review 25): Sights and the place count use WTFTD's own library only; the place count is the sum of the tab counts (1.1, 7.2).
2. WT Live's default kind: answered: it keeps today's default, Mod vehicles (`model`), although the chips start on Skins (2.1).
3. "Open the game folder" on Hangar scenes: answered: no (it would need a server change; the steps say where config.blk is).
4. Opening WTFTD's own sight library folder: answered: no (nobody asked; Delete covers it).
5. "No mod installed for it." line in the preview: answered (= Test drive Q2): no empty line; the skins block shows only when the vehicle has skins, as today (4).
6. Deleting skins and sights while the game runs: answered: keep today's behaviour (allowed, no client check).
7. Shared keys for the no-game block, Settings jumps and "Open in Test drive": answered (= review 6 and 10): `noGameHTML()`, `game.notFound`, `action.setGameDir`, `action.openInDrive`, `action.openTab` from foundation 5.4 (1.2, 6.1).
8. The server's 4th sort (`comments`): answered: keep it unoffered.

---

## 11. Inventory coverage (Mods area, I495-I547, and sweep I592)

Every item keeps a home; the inventory pass (foundation 6.7 step 9) checks each one where this table says.

| items | what | home here |
|---|---|---|
| I495 | Mods page | 1.1, 1.2 (Mods place, page template per tab) |
| I496 | Mods count badge | 1.1 (`#modsCount` on the place = sum of the tab counts) |
| I497 | inner tab bar | 1.1 (`#moTabs` in the sub-bar, always shown) |
| I498 | no game folder state | 1.2 (shell's block), 2.1 (WT Live browsable) |
| I499 | drop .zip files on Mods | 0, 1.2, 7.2 `moDrop`, 7.4 (routed per tab, the shell's overlay) |
| I500 | busy / progress text | 1.2 (busy pill), 2.1 (card progress) |
| I501 | generic error toasts | 7.2 `moErr` (10 s, `mo.err.*` kept) |
| I502, I503, I504, I505 | Skins: Install .zip, from a folder, Open the folder, count | 2.2, 1.1 (count on the tab) |
| I506, I507, I508, I509 | skin row, vehicle link, View in 3D, row folder | 2.2 (folder button gets its word), 4 (link tooltip) |
| I510 | two-click Delete in all lists | 1.2, 2.2-2.6, 7.2 (shared `armed()`) |
| I511 | Skins empty state | 2.2 |
| I512 | Which vehicle is it for? (`#dlgSkin`) | 3.4 |
| I513, I514, I515, I516, I517 | Sounds: warning, Use sound mods switch, install / folder / count, row, install toast | 2.3, 1.1 |
| I518, I519, I520, I521, I522, I523 | Mod vehicles: warning and running note, install / count, package row, Repair / Edit replacements, weapons warning, after install | 2.4, 1.1, 3.3 |
| I524 | Files the game no longer has (`#dlgFix`) | 3.3 |
| I525 | Mod vehicles empty state | 2.4 |
| I526, I527, I528, I529 | Sights: warning, install .zip or .blk, Open the folder, rows / count / empty | 2.5, 1.1 |
| I530 | sights shared with the vehicle panel | 4, 7.4 (`importSight` feeds `MO.sights`) |
| I531, I532, I533, I534 | Hangar scenes: warning, install / count, row + Copy the line, install toast (30 s) | 2.6, 1.1, 9 |
| I535, I536, I537, I538 | WT Live: hint, kind, sort, search | 2.1 |
| I539, I540, I541, I542 | WT Live: card, Install button, installed tracking, paging | 2.1 |
| I543 | WT Live post dialog (`#dlgLive`) | 3.1 |
| I544 | picture zoom (`#dlgZoom`) | 3.2 |
| I545 | skins block in the vehicle panel | 4 |
| I546 | background pictures | 5 point 18, 8 |
| I547 | Uninstall part "Mods installed by WTFTD" | 4, 6.3 (the shell owns the dialog) |
| I592 | mod removal refused while the game runs | 1.2 (running notice), 2.3, 2.4, 2.6 (Delete and Repair disabled with the reason, click check kept) |
