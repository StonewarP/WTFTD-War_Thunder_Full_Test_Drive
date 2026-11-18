# Test drive, steps 1 Vehicle and 2 Prepare - place design

Status: design for the place "Test drive" (name confirmed by the owner, foundation 1.1 and 8), steps 1 and 2, plus the AI unit loadout mode that reuses the same panel. Written 2026-11-18 against `foundation.md`, the inventory (I001-I598), the D mockups (DVehicule, DPreparer) and today's code (`web/index.html`, `app.js`, `stats.js`, `loadout.js`, `compare.js`, `mods.js`, `changes.js`, `bench.js`, `app.css`).

Revised the same day after the harmony review (`review.md`) and the lead's calls (`decisions.md`). Order of authority: `decisions.md`, then the review's fixes, then the foundation, then this document. Answered open questions are in section 9.

Reading rule: "Keep" means the existing code, id or text stays. Keys are `web/locales/en.json` keys. Shared concepts use the foundation's shared keys (its 5.4) and shared helpers (`goStep`, `armed()`, `noGameHTML()`, `openSettings(sec)`, `openShareObj`, `toast()`); this document never redefines them. Every new or changed key of this place gets its EN and FR text in section 8, and the 9 other locales follow (same `{placeholders}`, no long dash).

The owner's four tests are applied to every decision: readable and intuitive; no lost feature and no bug; harmonious and logical; one constant style.

---

## 0. Decisions at a glance

| Topic | Decision | Why |
|---|---|---|
| Place name | "Test drive" (foundation 1.1), steps "1 Vehicle" and "2 Prepare" | foundation |
| Step 1 layout | filters sidebar (left) - results (centre) - preview panel (right), as the mockup | the mockup, and today's three zones stay where users know them |
| Filters | one non-folding block (categories, Game mode, Upgrades), then 6 folded groups whose head always shows the value | short sidebar, nothing hidden: the value is visible when folded |
| Active filters | removable chips in the results bar (also the saved search text) | today the only way to see what filters the list is to scroll the sidebar |
| Preview panel | the `#drawer` side panel with the hero only: labelled actions, BR, stats, today's lines (What changed, Skins, Breaking limits, Measured), one primary "Prepare this vehicle" | the setup moves to its own page; the panel answers "is it this one?" |
| Prepare | the same `#drawer` as a page: hero column left, folded sections right with rich summaries, one foot | today's panel is too narrow for the loadout grid, and full screen hid Create mission |
| Sections | Loadout, Ammunition, Characteristics, Cheats, Fuel and start (flyers), Advanced; no numbers | numbers are reserved for the 4 Test drive steps (foundation 4.12) |
| Hidden sections | Characteristics is always listed; when custom vehicles are off it says so and opens Settings | today the section vanishes with no word |
| One rule for guns | every gun replacement (aircraft too) lives in Characteristics; Ammunition is only what you load | today aircraft swap in Ammunition, ground in Modifications |
| AI unit loadout | stays the side panel over the Map step, Loadout and Ammunition only, Cancel / Apply | unchanged handshake with the editor (safest) |
| Going to a step | every jump to Prepare or Map goes through the foundation's `goStep(name, { vehicle, section })` (2.5); the feet's Back and Next carry `data-go` | the picked vehicle is open before the page shows: no flash of another vehicle |
| Code | one element `#drawer`, one renderer `renderDrawer()` with three modes, one delegation `bindDrawer()` | no rewrite, every outside caller keeps working |

Deviation from the foundation (one): the BR chip names the mode: "BR 11.0 to 13.3 (RB)" (the range is read in that mode; the mockup shows it). The Game mode itself is still not a filter and has no chip of its own (foundation 4.16).

Notes on the mockups (not deviations):
- The Prepare hero is the same component as the preview hero (full stats and lines, not the mockup's 4 stats); the foundation's "compact hero" (6.2) is its 320 px column. Nothing is lost, the vehicle looks the same in both steps, and the Measured block shows wherever the hero shows (decisions, In battle Q8).
- The preview keeps today's lines only: no Challenges line (none exists today, decisions Q1) and the Skins line only when the vehicle has skins, as today, so no empty "Mods installed for it: none" line (decisions Q2).

---

## 1. Step 1 - Vehicle

### 1.1 Wireframe (desktop, 1440 px)

```
+-----------------------------------------------------------------------------------------------------------------+
| WTFTD  [Test drive] My library  In battle  My game  Mods   [Search a vehicle      Ctrl K]  Open War Thunder  ... |
| (1) Vehicle        >  (2) Prepare            >  (3) Map           >  (4) Launch                                  |
|     Leopard 2A6         Stock, 3 cheat(s)          Choose one            Create the mission and play              |
+----------------------+--------------------------------------------------------------+---------------------------+
| Filters [Clear filters]| 6 vehicles  [Ground x] [Rank VII and VIII x]                 |                       [x] |
|                      |             [BR 11.0 to 13.3 (RB) x]  [Clear filters]          | [Fav][Own][Cmp][3D][Wiki]|
| [All          3 761] |                               [Tree|Grid]  Sort [Battle rating v]| +-----------------------+ |
| [Ground       1 367] | +----------+ +----------+ +----------+ +----------+          | |        (image)        | |
| [Aircraft     1 524] | |VII   11.0| |VII   11.0| |VII   11.0| |VIII  13.0|          | +-----------------------+ |
| [Helicopters    119] | |  (image) | |  (image) | |  (image) | |  (image) |          | (flag) Leopard 2A6        |
| [Boats          ...] | |*      [v]| |       [v]| |       [ ]| |          |          | Leopard 2A6, id (code)    |
| [Ships          751] | |(fl) M1   | |(fl) Leo  | |(fl) T-90A| |(fl) Leo  |          | [Rank VIII][MBT]          |
|                      | | MBT  Prem| | MBT      | | MBT      | | 2A6      |          | AB 13.0 |RB 13.0| SB 13.0 |
| Game mode [AB|RB|SB] | +----------+ +----------+ +----------+ +----------+          | Upgrades [Stock|All upgr.]|
| Upgrades [Stock|All] | +----------+ +----------+                                    | stat tiles (2 columns)    |
| Both apply everywhere| |   ...    | |   ...    |                                    | Economy  [AB|RB|SB]       |
| in WTFTD...          | +----------+ +----------+                                    | > Research path ...       |
| v Nations        All |                                                              | What changed in 2.51:     |
|   (10 flags) [Mods]  |                                                              |  3 values [See the changes]|
|   Click several...   |                                                              | Skins: name [View in 3D]  |
| v Rank  VII and VIII |                                                              |        [Open the folder]  |
|   [I][II]...[VIII]   |                                                              | Breaking limits ...       |
| v Battle rating      |                                                              | Measured ... [Measure on  |
|          11.0 to 13.3|                                                              |         the Test bench]   |
|   ==o=========o==    |                                                              |---------------------------|
| > Type     All types | [compare tray: (M1 x) (T-90A x)  [Clear] [Compare (2)]]      | [ Prepare this vehicle  ] |
| > Stats and armament |                                                              |  Or double-click a card.  |
|                 None |                                                              |                           |
| > Options       None |                                                              |                           |
+----------------------+--------------------------------------------------------------+---------------------------+
```

`v` = open group, `>` = folded group. `[v]` on a card = the owned check (lit when owned).

### 1.2 Filter sidebar (`#sidebar`)

Order top to bottom. Reason for the order: the most used and broadest choice first (category), then the two global modes (they change every number below), then the narrowing groups in the mockup's order.

**Head** (new, sticky at the top of the sidebar)

| Control | EN | FR | Key | Notes |
|---|---|---|---|---|
| Title | Filters | Filtres | `filters.title` (exists, unused today) | `--fs-lg` |
| Clear button | Clear filters | Effacer les filtres | `action.clearFilters` (shared key; this place no longer prints `filters.reset`) | `#btnReset` moved here from the foot, ghost `btn-sm`, `disabled` when no filter is active. Clears: category, nations, ranks, BR range, types, stats, carried weapons, the 4 options, search text. Keeps: Game mode, Upgrades, Sort, Tree/Grid (as today, now said in the modes hint). |

**Categories** (`#cats`, not folded) - kept as is: All / Ground / Aircraft / Helicopters / Boats / Ships, icon and count (`cat.*`). Counts ignore other filters, as today.

**Global modes** (new `.side-section.side-modes`, not folded)

| Control | EN | FR | Key | Notes |
|---|---|---|---|---|
| Row label | Game mode | Mode de jeu | `filters.gameMode` (foundation) | |
| Seg | AB / RB / SB | AB / RB / SB | `filters.mode.*` | `#brMode` moved out of the Battle rating title; tooltip `filters.gameModeHint` (shared key) |
| Row label | Upgrades | Améliorations | `upg.label` (exists) | |
| Seg | Stock / All upgrades | Série / Tout amélioré | `upg.stock` (FR "Série", foundation 5.2), `upg.full` | `upgSwitchHTML()` printed here; tooltip `upg.everywhere` (shared key) |
| Hint (12 px muted) | Both apply everywhere in WTFTD. Clear filters keeps them. | Les deux s'appliquent partout dans WTFTD. Effacer les filtres les garde. | `filters.modesHint` (new) | fixes "AB/RB/SB looks like a filter" |

The two tooltips are the foundation's shared keys `filters.gameModeHint` and `upg.everywhere` (texts in its 5.4), the same on every instance of the two controls (foundation 4.16).

**Folded groups** (`<details class="step side-group">`, foundation 4.12). The head shows title, summary (right, ellipsis) and chevron. Summary colour: `--muted` when at its default, `--accent-2` when set (one rule with the Prepare sections, from the mockup). Open by default: Nations, Rank, Battle rating (the mockup); folded: Type, Stats and armament, Options. Open state is memory only (not stored).

| Group | Title EN / FR (key) | Summary at default | Summary when set | Body |
|---|---|---|---|---|
| Nations | Nations / Nations (`filters.nations`) | All / Toutes (`filters.sum.nations`) | names joined by the browser's list format ("Germany and USSR"), or "{n} nations" over 3 | `#nations` flags as today + a "Mods" button when mod vehicles are installed + one hint line (below) |
| Rank | Rank / Rang (`filters.rank`) | All / Tous (`filters.sum.ranks`) | "VII and VIII" / "VII et VIII" (list format) | `#ranks` as today |
| Battle rating | Battle rating / Battle rating (`filters.br`) | All / Tous (`filters.sum.br`) | "11.0 to 13.3" / "11.0 à 13.3" (`filters.brRange`) | `#brRange`, `#brMinLabel`, `#brMaxLabel` as today |
| Type | Type / Type (`filters.type`) | All types / Tous les types (`filters.sum.types`) | role names, list format | `#roles` as today; with category All: "Choose a vehicle category first: each has its own types." (`filters.typeNeedCat`) instead of hiding the group |
| Stats and armament | Stats and armament / Stats et armement (`filters.stats`, text changes from "Stats & weapons") | None / Aucun (`filters.sum.stats`) | names of the set stats and carried weapons ("Speed, carries AIM-9L") | `#statFilters` (see below) |
| Options | Options / Options (`filters.options`) | None / Aucune (`filters.sum.options`) | the labels of the options on | the 4 switches (see below) |

Nations group details:
- Hint line under the flags (12 px muted): grid view "Click several nations to see them together." / "Cliquez plusieurs nations pour les voir ensemble." (`filters.nationsHint`); tree view "The tree shows one nation: a click changes it." / "L'arbre montre une nation : un clic la change." (`filters.treeNation`). Fixes the unexplained multi-select and the tree's replace-only click.
- "Mods" button (text, not a flag): shown only when a mod package vehicle exists (`v.mod`); it is nation `other`, so the existing matcher works. Label "Mods" / "Mods" (`filters.modNation`), tooltip "Vehicles from installed mod packages" / "Véhicules des paquets de mods installés" (`filters.modNationHint`). Fixes "mod vehicles vanish as soon as a nation is picked".

Stats and armament body (`renderStatFilters()`, same ids `#statFilters`, `#btnWeapons`, `#wpSelSide`):

| Control | EN | FR | Key | Change |
|---|---|---|---|---|
| Label | Carries | Emporte | `filters.weapon` (text changes from "Weapon or ammo carried") | foundation 5.2 |
| Button | Choose… | Choisir… | `wpick.button` (text changes from "Choose weapons…") | opens `#dlgWeapons` |
| Chosen chips | weapon icon + name + x | same | x tooltip `action.removeFilter` "Remove filter: {name}" | today the x tooltip says "Delete" |
| Hint (category All) | Pick a vehicle type to filter by all its stats. | Choisissez un type de véhicule pour filtrer sur toutes ses stats. | `filters.statsPickType` | kept |
| Stat rows | "Speed (km/h)" + min + max | same | `stat.*` + unit | unit moves from the tooltip into the label; values follow Upgrades, said by the modes hint |

Options body (switches, kept ids `#optFav #optOwned #optPrem #optHidden`):

| Switch | EN | FR | Key | Visible hint (12 px, under the switch) |
|---|---|---|---|---|
| `#optFav` | Favorites only | Favoris uniquement | `filters.favorites` | - |
| `#optOwned` | Owned only | Possédés uniquement | `filters.owned` | - |
| `#optPrem` | Premium and event only | Premium et événement uniquement | `filters.premium` (text change: no "&") | "Bought with Golden Eagles, or with no research cost: packs, events, squadron vehicles, gifts." / "Achetés en Aigles d'or, ou sans coût de recherche : packs, événements, véhicules d'escadron, cadeaux." (`filters.premiumHint`, new). Worded from the flags the filter keeps (`f.prem && !v.p && !v.g`, app.js:377): `wtftd/builder.py:1599-1606` sets `p` when the vehicle has a Golden Eagle cost, and `g` when it has neither a research cost nor a Golden Eagle cost and is not hidden (its comment: "gift / event / squadron etc."). If the builder changes these flags, the hint follows. |
| `#optHidden` | Show non-playable units | Afficher les unités non jouables | `filters.hidden` | `filters.hiddenHint` shown as a line instead of a tooltip only (it warns about crashes) |

Narrow windows (foundation 3.6, the shell's table): at 761-1219 px the sidebar is 210 px. At <= 760 px the sidebar is hidden; `#btnFilters` "Filters ({n})" / "Filtres ({n})" (`filters.open`, n = active chips) at the left of the results bar opens it as a sheet (`body.filters-open`); the sheet ends with a primary "Show {n} vehicles" / "Voir {n} véhicules" (`filters.show`, new) that closes it. Escape closes the sheet (foundation 2.6 order: after a dialog and before the preview).

### 1.3 Results bar (`.results-bar`, sticky, the page head of step 1)

Left to right: `#btnFilters` (narrow only) - `#stepValue` (narrow only) - `#resultsCount` - `#filterChips` - spacer - `#viewMode` - `#sortWrap`.

| Control | EN | FR | Key | Behaviour |
|---|---|---|---|---|
| Step value (<= 760 px only) | Vehicle: Leopard 2A6 | Véhicule : Leopard 2A6 | `drive.stepValue` "{step}: {value}" (new) with `drive.vehicle` and the step 1 value of the step bar (`drive.chooseOne` when none) | muted `<span id="stepValue">` before the count: at this width the step bar shows number + name only, and the current step's value moves into its page (foundation 3.6) |
| Count, grid | {n} vehicles | {n} véhicules | `results.count` | kept |
| Count, tree | {n} vehicles in this tree, {m} match the filters | {n} véhicules dans cet arbre, {m} correspondent aux filtres | `tree.count` (new) | fixes "tree count is the whole tree, filtered ones only dimmed" |
| Filter chip | see table below | | `.chip.fchip` | x = removes that filter (`aria-label` `action.removeFilter`) |
| Clear filters | Clear filters | Effacer les filtres | `action.clearFilters` | ghost `btn-sm` after the chips, shown when at least one chip |
| Tree / Grid | Tree / Grid | Arbre / Grille | `view.tree`, `view.grid` | kept; Tree tooltip "Research tree as in the game: one vehicle type and one nation." / "Arbre de recherche comme en jeu : un type de véhicule et une nation." (`view.treeHint`) |
| Sort | Sort / Tri | | `filters.sort` | kept; stat option group label "Performance, best first" / "Performances, la meilleure d'abord" (`sort.statsGroup`, new) and the ↓ ↑ marks dropped (the group label says it); hidden in tree view as today |

Chips (one per active group, in sidebar order; x clears the group):

| Filter | Chip text EN | FR | Key |
|---|---|---|---|
| Category | Ground | Terrestres | `cat.*` |
| Nations | Germany and USSR | Allemagne et URSS | nation names, list format |
| Rank | Rank VII and VIII | Rang VII et VIII | `chip.rank` "Rank {list}" / "Rang {list}" |
| BR range | BR 11.0 to 13.3 (RB) | BR 11.0 à 13.3 (RB) | `chip.br` "BR {min} to {max} ({mode})" / "BR {min} à {max} ({mode})" |
| Types | Medium tank and heavy tank | Char moyen et char lourd | role names |
| Each stat row | Speed 60 to 80 km/h / Speed from 60 km/h / Speed up to 80 km/h | Vitesse 60 à 80 km/h / dès 60 / jusqu'à 80 | `chip.range` "{stat} {min} to {max}", `chip.min` "{stat} from {min}", `chip.max` "{stat} up to {max}" / "{stat} {min} à {max}", "{stat} dès {min}", "{stat} jusqu'à {max}" |
| Each carried weapon | Carries AIM-9L | Emporte AIM-9L | `chip.carries` "Carries {name}" / "Emporte {name}" |
| Options | the option label | | `filters.favorites` etc. |
| Search text | Search: leopard | Recherche : leopard | `chip.search` "Search: {q}" / "Recherche : {q}" |

The search chip fixes "the search text is saved and keeps filtering after a restart, invisibly".

One chip renderer, `renderFilterChips(el)`, takes its target element (foundation 4.6): it fills `#filterChips` here and `#setupChips` on My library > My setups (the library's row, same component, same behaviour).

### 1.4 Grid, tree, cards

Kept as is: infinite scroll (96 cards, `#sentinel` in `.content`), picture cache, nation tint, rank, BR in the current mode, sorted-stat badge, favourite star, rarity badge, tree nation picker, tree header with type tabs, tree folders, "Premium & special" column.

Changes:
- Card premium border goes (foundation 4.5: it read as "selected"); the premium name colour stays.
- Card and tree owned check: one click still marks or unmarks (feature kept); it now shows a toast "{v} marked as owned" / "{v} marqué comme possédé" (`hg.markedOne`) or "{v} removed from owned" / "{v} retiré des possédés" (`hg.unmarkedOne`) with Undo (`action.undo`, 10 s like every Undo, foundation 4.15). Fixes the accidental mark: you see it and can undo it. The labelled Owned toggle of the preview does not toast (it is deliberate and visible).
- Click a card: opens the preview panel and marks the card `.selected` (kept, I597).
- Double-click a card (grid or tree vehicle card, not a folder, not the owned check): Prepare this vehicle, the same call as the preview's primary: `goStep('prepare', { vehicle: id })` (foundation 2.5; it opens the vehicle before the page shows). Said under the primary: "Or double-click a card." / "Ou double-cliquez sur une carte." (`drive.dblHint`).
- `tree.pickNation` text "Pick a nation" becomes "Choose a nation" / "Choisissez une nation" (verb rule).

### 1.5 Empty states of step 1

| Case | Sentence EN / FR | Buttons |
|---|---|---|
| No match | No vehicle matches these filters. / Aucun véhicule ne correspond à ces filtres. (`results.empty`) | [Clear filters] `#gridClear` (new, `action.clearFilters`) |
| Owned only, nothing marked | Nothing marked as owned yet. / Rien n'est encore marqué comme possédé. (`hg.emptyGrid`) | [Open My hangar] / [Ouvrir Mon hangar] `#gridHangar` (kept id; label `action.openTab` with `{name}` = `t('nav.hangar')`, set in JS since `data-i18n` takes no placeholder), [Clear filters] |
| Favorites only, none set | You have no favorite yet: open a vehicle and press Favorite. / Vous n'avez pas encore de favori : ouvrez un véhicule et appuyez sur Favori. (`results.noFav`, new) | [Clear filters] |
| Tree with no tree | This nation has no tree for this vehicle type. / Cette nation n'a pas d'arbre pour ce type de véhicule. (`tree.empty`) | [Grid] (sets the grid view) |
| No preview open | the panel is closed, the grid takes the width (as today) | - |

### 1.6 Preview panel (`#drawer`, side panel, step 1)

Order, top to bottom (mockup order, today's blocks kept):

| # | Block | Content | Change from today |
|---|---|---|---|
| 1 | Head row | chips: rank, class with icon, Non-playable or Premium tag; X Close (tooltip `action.close`, the shared key for every X; `drawer.close` left unused) | the 7 icon buttons leave this row; X stays (icon-only case 1) |
| 2 | Actions | 5 labelled tiles `.btn.btn-tile` (icon above the word, mockup): Favorite, Owned, Compare, 3D, Wiki | words added (see table) |
| 3 | Picture | `unitImgTag` | kept |
| 4 | Identity | flag + short name (h2, `--fs-hero`), full name and `<code>` id | kept |
| 5 | BR tiles | AB / RB / SB | labels from `filters.mode.*` (translated); the tile of the current Game mode gets the accent ring (mockup) |
| 6 | Stats | `statsBlockHTML(v)`: Upgrades switch (now with its visible label), stat tiles, Economy (its AB/RB/SB seg gets the visible label "Game mode" and the `filters.gameModeHint` tooltip), Research path with "Add to my research plan" | kept, labels added |
| 7 | Lines | What changed line, Skins, Breaking limits, Measured (today's lines, in today's order) | see below |
| 8 | Foot `.dr-foot` | [Prepare this vehicle] primary `btn-lg`, full width; under it `drive.dblHint` | replaces "Select vehicle" (play icon) |

Action tiles:

| Tile | EN | FR | Key | Tooltip (action) | State / condition |
|---|---|---|---|---|---|
| Favorite | Favorite | Favori | `vp.favorite` | `drawer.favorite` / `drawer.unfavorite` | `aria-pressed` |
| Owned | Owned | Possédé | `vp.owned` | `hg.mark` / `hg.unmark` | `aria-pressed` |
| Compare | Compare | Comparer | `vp.compare` | `compare.add` / `compare.remove` | `aria-pressed`; a `.tab-count` with the number of vehicles in the comparison when > 0 |
| 3D | 3D | 3D | `vp.model` | `model.view` | always enabled; without a game folder it opens the 3D dialog, which shows the shell's no-game block (`noGameHTML()`, foundation 3.5), like every other entry that needs the game |
| Wiki | Wiki | Wiki | `vp.wiki` | `drawer.wiki` "Open on the wiki" | an `<a>` (new tab); hidden for mod package vehicles (`v.mod`), which have no wiki page |

Lines (one pattern: a muted label line with one `btn-sm` action on the right, shown only when it has something to say or to offer):

| Line | Text EN / FR (key) | Action | Condition |
|---|---|---|---|
| What changed | "Changed in {v}: {n} value(s)" / "Modifié en {v} : {n} valeur(s)" (`ch.vehicleLine`, kept; `chPanelLine`) | [See the changes] / [Voir les changements] (`ch.vehicleSee`, new) -> `chShowVehicle` | as today (not in AI mode, latest patch touched it) |
| Skins | title "Skins" (`mo.skins`), one row per skin (`moPanelHTML`, its buttons are the Mods design's) | [View in 3D] (`mo.preview`) and [Open the folder] (`mo.openFolder`) as worded `btn-sm`, `data-act="skin3d"` / `"skinOpen"` kept | as today: only when the vehicle has skins, never an empty line |
| Breaking limits | `lim.title` and its rows | - | kept as is |
| Measured | "Measured" (`bn.measured`) and figures (`bnPanelHTML`) | [Measure on the Test bench] / [Mesurer au banc d'essai] (`bn.measureIt`, In battle's key; today `nav.bench`) -> `bnFrom(v)` | kept as is (aircraft and helicopters, Windows and Linux); the same block and button in the Prepare hero |

No Challenges line: today's hero has none (its lines are What changed, Skins, Breaking limits and Measured, app.js:1034-1037), and no boot-time `api('challenges')` call is added (decisions Q1).

Panel width: as today (`--drawer-w` defaults, drag 420 px to window - 320 px), stored as `--drawer-user` (foundation 3.6); the left edge shows a 4 px grip on hover with `cursor: ew-resize`, tooltip `drawer.resize` "Drag to resize". At 761-1219 px the panel lies over the content (no content margin, as today below 1280); at <= 760 px it is a full-width sheet with its X.

Primary of step 1: "Prepare this vehicle" / "Préparer ce véhicule" (`drive.next.prepare`, `data-act="select"`): `goStep('prepare', { vehicle: S.sel.id })` (foundation 2.5). It makes the previewed vehicle the mission's vehicle (`selectVehicle`, which may switch the picked map and toasts `pick.switched`, kept) and opens step 2 once the vehicle is open.

### 1.7 Compare tray (`#compareTray`)

The tray is My game's design (its 8.1: items with x, [Clear], [Compare (n)] primary); this place only shows it:
- Step 1 (and My setups): bottom-left of the content, as today; its bottom offset becomes 14 px (the floating pickbar is gone).
- Step 2 Prepare: shown too, bottom-left above the foot, inside the hero column (foundation 6.1 item 4: `body.no-sidebar .layout.drawer-page #compareTray { display: flex; left: 18px; bottom: calc(var(--foot-h) + 12px); max-width: 284px }`), since Compare sits in the Prepare hero.
- When a vehicle is added on a page where the tray is really hidden (`$('#compareTray').offsetParent === null`), a toast "{v} added to the comparison ({n}/{max})" / "{v} ajouté à la comparaison ({n}/{max})" (`compare.added`, new) with [Compare ({n})] when n >= 2. Prepare shows the tray, so it never toasts. Fixes "the tray disappears on every other page with no reminder".

### 1.8 Weapon picker dialog (`#dlgWeapons`, opened by Carries: Choose…)

```
+----------------------------------------------------------------- [x] +
| (icon) Vehicles that carry…                                           |
| Each click filters the vehicles at once: they must carry every       |
| weapon chosen.                                                        |
| [All][IR AAM][Radar AAM][AGM][ATGM][Rockets]...[Gun][Ammo]            |
| [Search a weapon or shell…                     ]                      |
| (tiles: icon, name, "N vehicles")   ... "{n} more - refine the search" |
| Chosen: [AIM-9L x] [DM53 x]                  42 vehicles match        |
|-----------------------------------------------------------------------|
| [Clear]                                                        [Done] |
+-----------------------------------------------------------------------+
```

| Control | EN | FR | Key | Change |
|---|---|---|---|---|
| Title | Vehicles that carry… | Véhicules qui emportent… | `wpick.title` (text change) | was "Choose weapons" |
| Head hint | Each click filters the vehicles at once: they must carry every weapon chosen. | Chaque clic filtre les véhicules aussitôt : ils doivent emporter toutes les armes choisies. | `wpick.hint` (text change) | says it applies live (fixes "users expect Cancel to undo") |
| Search | Search a weapon or shell… | Rechercher une arme ou un obus… | `wpick.search` | kept |
| Clear | Clear | Effacer | `wpick.clear` | moves to the foot left (`.foot-left`) |
| Done | Done | Terminé | `action.done` (shared key, replaces `editor.done` on `#wpDone`) | primary, foot right; no Cancel (live dialog, foundation 3.3) |
| More note | {n} more - refine the search | {n} de plus - affinez la recherche | `wpick.more` | FR long dash removed |

Everything else in the dialog is kept as is (categories, shell type tiles "Any APFSDS", 360 tiles cap, counts scoped to the category and non-playable option).

---

## 2. Step 2 - Prepare

### 2.1 Wireframe (desktop, 1440 px, one section open)

```
+-----------------------------------------------------------------------------------------------------------------+
| (v) Vehicle        >  (2) Prepare            >  (3) Map           >  (4) Launch                                  |
|     Leopard 2A6         Stock, 3 cheat(s)          Choose one            Create the mission and play              |
+---------------------------+-------------------------------------------------------------------------------------+
| [Change vehicle]          | Prepare the vehicle                                           [Show every section]  |
| [Fav][Own][Cmp][3D][Wiki] | Everything starts as in the game. Open a line to change it: its summary stays       |
| +-----------------------+ | when folded.                                                                        |
| |        (image)        | | +---------------------------------------------------------------------------------+ |
| +-----------------------+ | | Loadout           Stock                                                       v | |
| (flag) Leopard 2A6        | |---------------------------------------------------------------------------------| |
| Leopard 2A6, id           | | Ammunition        42 / 42 rounds: 30 DM53, 12 DM12A1                          ^ | |
| [Rank VIII][MBT]          | |   Main gun 120 mm L55                              [Fill] [Split evenly]        | |
| AB 13.0 |RB 13.0| SB 13.0 | |   (1) [DM53 (APFSDS, 641 mm pen.)      v]  [-] [ 30 ] [+]                       | |
| Upgrades [Stock|All]      | |   (2) [DM12A1 (HEAT-FS)                v]  [-] [ 12 ] [+]                       | |
| stat tiles                | |   (3) [(empty)                         v]                                       | |
| Economy [AB|RB|SB]        | |   ==========-----  42 / 42 rounds                                               | |
| > Research path ...       | |   Penetration by distance (chart + table)                                       | |
| What changed ... [See...] | |   Custom sight [The game's sight v] [Add a sight file]  > How to pick it in game| |
| Skins ...                 | |   ( ) Show ammo not normally available                                          | |
| Breaking limits ...       | |---------------------------------------------------------------------------------| |
| Measured ...              | | Characteristics   Stock                                                       v | |
|  [Measure on the Test     | | Cheats            3 active: Invulnerable, Unlimited ammo, No reload           v | |
|   bench]                  | | Advanced          All modifications unlocked: on                              v | |
| [compare tray, when any]  | +---------------------------------------------------------------------------------+ |
+---------------------------+-------------------------------------------------------------------------------------+
| [< Back] [View .blk file] [Share]      Kept until WTFTD closes...   [Save to my library] [ Choose the map > ]   |
+-----------------------------------------------------------------------------------------------------------------+
```

With "Show every section" on (today's full screen, three columns, every section open, each column scrolls alone):

```
+---------------------------+-------------------------------------------+-------------------------------------+
| hero (as above)           | Prepare the vehicle   [Fold the sections] |                                     |
|                           | Loadout (open: grid, custom pylons, ...)  | Ammunition (open)                   |
|                           |                                           | Characteristics (open)              |
|                           |                                           | Cheats (open)                       |
|                           |                                           | Fuel and start (open, flyers)       |
|                           |                                           | Advanced (open)                     |
+---------------------------+-------------------------------------------+-------------------------------------+
| foot (same)                                                                                                 |
+-------------------------------------------------------------------------------------------------------------+
```

Below 1100 px (the foundation's one content breakpoint, 3.6) both modes are one column (hero first, then the sections), as today's full-screen rule. At <= 760 px the page is the same single column and the step value moves under the title (2.2).

### 2.2 Page head (inside the drawer page, sections column)

| Control | EN | FR | Key |
|---|---|---|---|
| Title (`--fs-xl`) | Prepare the vehicle | Préparez le véhicule | `prepare.title` (foundation; a Test drive step page is titled by what to do, foundation 3.1) |
| Step value (<= 760 px only): a muted line right under the title, before the purpose, since the step bar shows number + name only at this width (foundation 3.6) | Stock, 3 cheat(s) | Série, 3 triche(s) | the step 2 value from `prepSummaries` |
| Purpose | Everything starts as in the game. Open a line to change it: its summary stays when folded. | Tout est réglé comme en jeu. Ouvrez une ligne pour la changer : son résumé reste visible une fois fermée. | `prepare.purpose` (foundation) |
| Toggle (ghost `btn-sm`, `aria-pressed`) | Show every section / Fold the sections | Afficher toutes les sections / Replier les sections | `drive.allSections` / `drive.foldSections` (foundation); `data-act="full"` kept, stored in `wtftd.drawerFull` (kept) |

Hero column: the preview hero (section 1.6, blocks 2 to 7, Measured block included) with one change: the X slot holds [Change vehicle] / [Changer de véhicule] (`prepare.change`, new, ghost `btn-sm`, `data-go="vehicles"`: step 1 with the preview on this vehicle). Reason: a page is not closed; the mockup's own wording. Like every "Change" (foundation 6.3), it changes the thing it names: another vehicle, chosen on step 1.

### 2.3 Sections, order and summaries

One section open at a time (`S.openStep`, kept), all folded when a vehicle opens (kept), a click on a head opens it and scrolls it into view (kept). The head is `stepHTML()` without the number. Summary rule: always the current value in words; `--accent-2` when not the default.

| Order | Section (key) | EN / FR | Shown when | Summary at default | Summary when changed |
|---|---|---|---|---|---|
| 1 | `loadout` (`step.loadout`) | Loadout / Armement | always | "Stock" / "Série" (`loadout.default`, text changes from "Default" / "Par défaut", foundation 5.2) | saved custom loadout name; "Custom ({n} pylons)" / "Personnalisé ({n} pylônes)" (`loadout.customShort`); the preset's label |
| 2 | `ammo` (`step.ammo`) | Ammunition / Munitions | always | ground: "{used} / {cap} rounds: {list}" / "{used} / {cap} obus : {list}" (`ammo.sum`, new; list = "30 DM53, 12 DM12A1" from the slots' shell names); others: "Default belts" / "Bandes par défaut" (`ammo.sumDefault`, new) | others: belt names joined; both: ", custom sight" / ", viseur perso" (`ammo.sumSight`) when a sight is set; "Over capacity" in `--warn` when over |
| 3 | `mods` (`step.mods`) | Characteristics / Caractéristiques (text changes from "Modifications") | always (body depends on custom vehicles) | "Stock" / "Série" (`mods.stockShort`, FR text changes from "D'origine") | "{n} changed" / "{n} modifiée(s)" (`mods.count`); custom vehicles off: "Off in Settings" / "Désactivées dans les paramètres" (`mods.offShort`, new, muted) |
| 4 | `cheats` (`step.cheats`) | Cheats / Triches | always | "None" / "Aucune" (`cheat.none`) | "{n} active: {names}" / "{n} active(s) : {names}" (`cheat.sum`, new; names = the cheat labels, "Crew: Ace", "Repair every 20 s") |
| 5 | `conditions` (`step.start`) | Fuel and start / Carburant et départ (text changes from "Start & fuel"; replaces `step.fuel` on this head) | aircraft and helicopters (`d.b === 'armada'`), as today | "Fuel: same as the scenario" (`cond.sumFuel` "Fuel: {v}" / "Carburant : {v}" with `cond.fuelKeep`) | "Fuel: 60 % · ~1 230 kg" (`fuelLabel`), plus ", start set on the map" / ", départ réglé sur la carte" (`cond.sumStart`, new) when the map edits hold your start |
| 6 | `advanced` (`step.advanced`) | Advanced / Avancé (name kept) | not in AI mode, as today | "All modifications unlocked: on" / "Toutes les modifications débloquées : oui" (`adv.allModsOn`, text changes from "All modifications") | "All modifications unlocked: off" / "Toutes les modifications débloquées : non" (`adv.allModsOff`, text changes from "Stock") |

The section keys (`data-step`, `S.openStep` values) do not change, so `reveal`, scroll keeping and loadout.js hooks keep working.

The Loadout summary and the preset list share one text today: `presetLabel()` prints `loadout.default` both for the summary with no preset and for the game's `default` preset row (app.js:895, 904). Both name the same stock preset, so both read "Stock" / "Série". The coder looks at the preset list of a few aircraft; only if "Stock" reads wrong on that row does `presetLabel` keep today's word there, through a new key `loadout.defaultPreset` "Default" / "Par défaut" (no existing key names that row alone).

`prepSummaries(v, d, c)` (new, app.js) builds the six section summaries and the step 2 value, and is the only source of a setup's summary (foundation 2.4): the section heads, the step bar's step 2 value (`renderPickbar()`), Launch's recap, the Challenges vehicle slot and the Test bench's "Setup: {summary}" line all call it. Step 2 value = the Loadout summary + ", " + the cheats ("3 cheat(s)" / "no cheats", the app's "(s)" plural convention: `prepare.sumCheats`, `prepare.sumNoCheats`) + ", {n} characteristic(s) changed" when any (`prepare.sumChars`); with nothing set it reads "Stock, no cheats" / "Série, aucune triche".

### 2.4 Section bodies

Everything not listed as a change is kept as is (markup, `data-*` hooks, behaviour).

**Loadout**
- Kept: single loadout hint (`loadout.none`), preset list with weapon chips and "Normally requires {mod}", pylon grid laid out like the game, fixed preset grid for older aircraft, custom loadout switch, Custom row and pylon cells, saved custom loadouts rows, preset-row copy in custom mode, drag and drop, pylon summary with guidance warnings (`need.*`), the pylon picker with My weapons (Mine chip), "From your vehicle packages", standard and non-standard lists, categories, filter, count 1-8.
- Custom vehicles off: `loadout.note` stays and gets a button [Open Settings] / [Ouvrir les paramètres] (`action.openSettings`, shared key) with `data-open-settings="cdk"`: the shell's one delegated listener calls `openSettings('cdk')` (foundation 3.5); this place binds nothing. Text change: "(Settings)" -> "(in {where})" / "(dans {where})", `{where}` = `where('settings:cdk')` ("Settings > Custom vehicles", the shell's 11.4), FR long dash replaced by ":".
- One visible hint above the grid when custom is on (merges `loadout.gridHint` and `loadout.dragHint`): "Click a preset row to copy it into Custom. Drag a weapon onto a Custom pylon to copy it there; hold Ctrl to swap two Custom pylons." / "Cliquez une ligne de preset pour la copier dans Personnalisé. Glissez une arme sur un pylône Personnalisé pour l'y copier ; maintenez Ctrl pour échanger deux pylônes Personnalisé." (`loadout.customHint`, new). Custom off: `loadout.gridHint` as today (FR long dash removed).
- Icons: Custom row `sliders` -> `edit` (pencil); saved loadout rows `star` -> `save` (star means Favorite, sliders means Compare).
- Saved loadout bar, words on every button: [Save this loadout] / [Enregistrer cet armement] (`loadout.saveThis`, new, replaces "Save"), [Rename] / [Renommer] with the edit icon (`action.rename`, also the Name prompt's button: the shell's `promptText`), [Save as new] / [Enregistrer comme nouveau] (`loadout.new`, text changes from "New"), [Delete] / [Supprimer] (`action.delete`, word added). Delete stays immediate with its Undo toast (WTFTD can put it back, foundation 4.15): "Deleted: {name}" / "Supprimé : {name}" (`action.deleted`, replaces `loadout.deleted`) with [Undo] / [Restaurer] (`action.undo`, replaces `variant.undo` there), 10 s. State chip "not saved" / "modified" kept.
- Pylon picker: its "Empty" button reads "Leave empty" / "Laisser vide" (`loadout.emptyPylon`, new; "Vide" read as an adjective). `loadout.more` FR long dash removed.

**Ammunition**
- Kept: main gun head, 4 colour-numbered slots with shell select, stepper and number field, Fill, Split evenly, capacity bar and over-capacity warning, penetration chart and table, belts per gun group with the belt note, flares / chaff split with slider, "Show ammo not normally available".
- Select texts: the long-dash-wrapped "Empty" -> "(empty)" / "(vide)" (`ammo.emptyOpt`, new), the long-dash "Default" -> "(default)" / "(par défaut)" (`ammo.defaultOpt`, new). `ammo.overCap` FR long dash removed.
- Aircraft gun "Replace with" moves to Characteristics (rule: what changes the vehicle is in Characteristics, what you load is here). In its place, under the belt select of a replaced gun: "Replaced by {gun} in Characteristics: it fires its own default belt." / "Remplacé par {gun} dans Caractéristiques : il tire sa propre bande par défaut." (`ammo.swapped`, new; `ammo.swapBelt` kept for the Characteristics side).
- Custom sight (ground): label `sight.label`, select (the game's sight / UserSights / WTFTD library), [Add a sight file] (`sight.import`) kept. The long `sight.hint` splits: a one-line hint "Sights from your UserSights folder, from {where} or a .blk file you add." / "Les viseurs de votre dossier UserSights, de {where} ou un fichier .blk que vous ajoutez." ({where} = "Mods > Sights", built from `place.mods` and `mo.sights` with the " > " of `where()`, foundation 2.2: Sights is a Mods tab, not a page) and a `<details class="help">` fold "How to pick it in the game" / "Comment le choisir en jeu" (`sight.howTitle`, new: it names a game procedure, so it is not the generic `settings.howto`) holding the game path (`sight.how`, the rest of today's text). Fixes "sights installed in Mods but picked here, unexplained".

**Characteristics** (custom vehicles on)
- Kept: the note (host vehicle or new aircraft in pkg_user), mobility / flight model fields with stock value and unit, sensors, Engine of, avionics switches, voices, per-gun groups (traverse, elevation, capacity, reload or interval, Replace with, shell to edit and its values).
- New in the per-gun groups: the aircraft guns' "Replace with" (`gunSwapHTML`, same `data-modswap` hook, same `cfg.mods.guns.<i>.swap` path) under each air or helicopter gun.
- Per-field reset: today an icon-only "Back to stock" (`mods.reset`, app.js:1567) -> a worded ghost `btn-sm` [Reset] / [Réinitialiser] (`action.reset`, shared key), beside the "Stock: {value}" line (foundation 4.11). This place no longer prints `mods.reset` (the map editor's uses of it are the Map step's).
- [Reset all characteristics] / [Réinitialiser toutes les caractéristiques] (`mods.resetAll`, text change) then a toast "Characteristics reset" / "Caractéristiques réinitialisées" (`mods.resetDone`, new) with [Undo] (`action.undo`, 10 s, foundation 4.15).
- Custom vehicles off: body "Custom vehicles are off: turn them on in {where} to change engine, mass, armour, reload and sensors." / "Les véhicules personnalisés sont désactivés : activez-les dans {where} pour changer moteur, masse, blindage, rechargement et capteurs." (`mods.offText`, new, `{where}` = `where('settings:cdk')`, as My weapons' `myw.cdkOff`) and [Open Settings] (`action.openSettings`, `data-open-settings="cdk"`): the shell's `openSettings('cdk')` opens Settings on its custom vehicles section (foundation 3.5).
- Text fixes: `mods.note`, `mods.noteAir` FR long dashes removed.

**Cheats**
- Kept: the 9 cheat cards (switch, title, hint, category filters, custom-vehicle notes), crew Default / Expert / Ace, auto repair and rearm slider.
- `cheat.repair` text "Auto repair and rearm" / "Réparation et réarmement auto" (no "&"). `cheat.superMobilityHint`: "a value set under Modifications wins" -> "under Characteristics" (FR "dans Caractéristiques"). `cheat.noReloadCdk` FR long dash removed.
- Last line, new: "Time of day, weather and enemy units are set with the map." / "L'heure, la météo et les unités ennemies se règlent avec la carte." (`cheat.mapNote`) and [Choose the map] (`drive.next.map`, `data-go="maps"`) -> step 3. Fixes "time and weather are map settings, not cheats, though they change the mission like cheats".

**Fuel and start** (aircraft, helicopters)
- Start: the shared sentence `cond.startMoved` (text in foundation 5.4, no path: the button beside it is the path) and [Set it on the map] / [Régler sur la carte] (`cond.startEdit`, new, `data-act="startEdit"`): `goStep('maps')`, then, when a map is picked, the Map panel's own door to the editor, exactly as its "Edit on the map" does (`setupForScenario(S.pick.scenario, S.pick.variant)` then `openEditor()`). With no map picked it stays on step 3, whose panel asks for a map. The Map step lists this button as the editor's second door; the editor (and any AI unit loadout opened from it) always lives over step 3 (decisions Q8).
- Fuel slider and its hint: kept (`cond.fuel`, `fuelLabel`, `cond.fuelHint`).

**Advanced**
- Kept: one switch "All modifications unlocked" (`adv.allMods`), on by default.
- New hint under it: "On: the mission gives the vehicle every modification, researched or not." / "Activé : la mission donne au véhicule toutes ses modifications, recherchées ou non." (`adv.allModsHint`). The section keeps one switch: the foundation keeps "Advanced" as the home of the game's modifications (5.2); the summary now says what it is, which was the confusing part.

### 2.5 Prepare foot (`.dr-foot`, sticky glass bar)

The Test drive foot (foundation 3.2): Back alone on the left with the step's other secondary actions; on the right [Save to my library] secondary just before the primary, the same slot as on Launch.

| Position | Control | EN | FR | Key | Action |
|---|---|---|---|---|---|
| left | Back (ghost, chevron) | Back | Retour | `drive.back` | `data-go="vehicles"`: step 1, preview on the picked vehicle |
| left | View .blk file (ghost, eye icon) | View .blk file | Voir le fichier .blk | `action.view` (shared key; this place no longer prints `action.preview`) | `preview()` -> `#dlgPreview` (AI followers refreshed first, kept) |
| left | Share (ghost, share icon) | Share | Partager | `share.button` | the shell's Share dialog `#dlgShare` (kind vehicle), opened through `openShareObj`; its text and its Copy / Save as file answers are the shell's (foundation 3.3) |
| middle | hint (12 px muted, ellipsis), in the slot of a reason line | Kept until WTFTD closes. Save to my library to keep it. | Gardé jusqu'à la fermeture de WTFTD. Enregistrez dans votre bibliothèque pour le garder. | `prepare.keepHint` (new) | - |
| right | Save to my library (secondary, save icon) | Save to my library | Enregistrer dans ma bibliothèque | `action.saveLibrary` (shared key; `vehicle.save` left unused); tooltip "Save to My setups" / "Enregistrer dans Mes configurations" (`action.saveTo`, shared key, with `{name}` = `t('nav.myVehicles')`) | `saveSetup()`: name prompt (the shell's `promptText`, title `vehicle.saveName`, button `action.save`), then toast "Saved to My setups: {item}" / "Enregistré dans Mes configurations : {item}" (`action.saved`, `{name}` = `t('nav.myVehicles')`, `{item}` = the setup's name; `vehicle.saved` left unused) with [Open My setups] / [Ouvrir Mes configurations] (`action.openTab`) -> `showView('setups')` |
| right | Choose the map (primary, `btn-lg`, chevron) | Choose the map | Choisir la carte | `drive.next.map` | `data-go="maps"`: `goStep('maps')` |

Primary of step 2: "Choose the map". It is never disabled (a vehicle is valid as stock), so the foot has no reason line. Every action of this page works on the picked vehicle (foundation 2.5 invariant, made true by `goStep` before the page shows), which fixes "Save, Share and Preview act on the open panel's vehicle while Create mission uses the picked one".

The foot is `--foot-h` high (foundation 4.3); the compare tray and the toasts sit above it.

### 2.6 Keyboard

The foundation's Escape order (its 2.6) applies; for this place it means:
- Escape while focus is in an input, select or textarea: nothing (fixes "Esc closes the panel while typing in the weapon filter").
- Escape in AI unit mode: Cancel (`aiEnd(false)` with the editor callback: the editor comes back).
- Escape on Prepare: when "Show every section" is on, turns it off; otherwise nothing (pages never close on Escape).
- Escape on step 1: closes the Filters sheet if open (narrow windows), else closes the preview.
- Ctrl/Cmd+K: `showView('vehicles')` then focus and select `#search` (kept); on My setups it only focuses `#search` (the same field filters that list); in AI unit mode it does nothing (foundation 2.6).

---

## 3. AI unit loadout mode (map editor > unit > Edit loadout)

```
           (Map step behind, editor dialog closed meanwhile)          +--------------------------------+
                                                                      | [Rank V][Fighter]          [x] |
                                                                      | [Fav][Own][Cmp][3D][Wiki]      |
                                                                      | (image) (flag) Bf 109 F-4      |
                                                                      | AB 3.3 | RB 3.7 | SB 3.7       |
                                                                      | stats, Breaking limits         |
                                                                      | (target) AI unit's loadout     |
                                                                      | Weapons and ammo of this unit  |
                                                                      | of the map editor...           |
                                                                      | Loadout     Stock            v |
                                                                      | Ammunition  Default belts    v |
                                                                      |--------------------------------|
                                                                      | [Cancel]   [ Apply to the unit]|
                                                                      +--------------------------------+
```

- Kept as is: opened by the editor's unit "Configure" (foundation renames the editor button to "Edit loadout" / "Modifier l'armement", `editor.configure`), side panel geometry, banner `ai.title` / `ai.hint`, only Loadout and Ammunition, no What changed / Skins / Measured lines, foot [Cancel] (`ai.cancel`) and [Apply to the unit] (`ai.apply`) primary, Apply returns `{ui, preset, ammo, pylons}`.
- X tooltip reads "Cancel" (`ai.cancel`) in this mode; X, Escape and Cancel go through `aiEnd(false)` with the callback, so the editor always comes back (fixes the stuck editor).
- `body.ai-on` (set by `openUnitLoadout`, cleared by `aiEnd`) makes the place tabs and the step bar inert and disables `#search`, so typing cannot leave the Map step; Ctrl K returns at once while `S.ai` (foundation 2.6).
- Programmatic page changes (a toast's "Open {name}", "See progress", "Open in Test drive", `goStep`): while `S.ai`, `showView(name)` with `name !== 'maps'` does Cancel (`aiEnd(false)`, the editor comes back over Map) and ignores the target; `maps` changes nothing (foundation 6.1 item 1). The editor never reopens over another page.
- "Show every section" never applies here (the full layout is tied to the Prepare page).

---

## 4. What changes from today, and why it is clearer

| Today | D | Why clearer |
|---|---|---|
| Card click opens a side panel that holds both the description and the whole setup | step 1 preview describes; step 2 Prepare sets up | one job per screen; the setup gets the width it needs |
| Primary "Select vehicle" with a play icon only fills a floating bar | "Prepare this vehicle" goes to the next step; double-click does the same | the button says and does the next step |
| Full screen hides the floating bar (Create mission unreachable) | "Show every section" is a layout of the Prepare page; the step bar and foot stay | nothing disappears |
| 7 icon-only hero buttons, sliders = 5 meanings | 5 labelled tiles, close X; sliders = Compare only | readable without tooltips |
| Steps numbered 1-6, numbers shift with conditions | sections without numbers; the 4 Test drive steps own the numbers | numbers mean one thing |
| Characteristics vanish when custom vehicles are off | always listed, says "Off in Settings", button to Settings | the feature is discoverable |
| Aircraft gun swap in Ammunition, ground in Modifications | all swaps in Characteristics | one rule |
| "Modifications" (CDK) vs "modifications" (game) vs Mods | Characteristics / Advanced > All modifications unlocked / Mods (place) | three words, three things |
| Summaries "1 / Stock / 2 active" | values in words, accent when changed, same summary in the step bar | the folded page tells the whole setup |
| Start position: a sentence pointing to "Maps → a map → Edit on the map → You" | [Set it on the map] opens the editor on the picked map | one click instead of a path to remember |
| AB/RB/SB in the BR title looks like a filter; Stock/All upgrades only in the panel | "Game mode" and "Upgrades" rows with "apply everywhere" | the two global switches are named and together |
| Active filters only visible by scrolling the sidebar; saved search text invisible | chips with x above the grid, folded groups show their value | what filters the list is always on screen |
| Type group hidden until a category is picked | always there, says what it needs | no appearing controls |
| One-click owned mark, silent | same click, toast with Undo | accidents are visible and reversible |
| Favorites only with none set: generic "no match" | own sentence and Clear filters | says why |
| Tree count = whole tree, filters only dim | "{n} in this tree, {m} match" | the number matches what is seen |
| Mod vehicles vanish when a nation is picked | a "Mods" nation button | they can be filtered too |
| long-dash-wrapped "Empty" and "Default" in selects | "(empty)", "(default)" | house rule, no long dashes |
| Three save icons for three lists | "Save to my library", "Save this loadout" (and Launch's own) | the word says where it goes |
| Resize edge invisible | 4 px grip on hover | discoverable |

## 5. What stays exactly as is

Categories and counts; nation, rank, BR, type, stat, weapon and option filtering logic (`matcher`, `vehicleFilter`, `statsMatch`, `weaponMatch`); saved filter shape `wtftd.filters` (no new key in `S.f`); filters also apply to My setups; Tree/Grid and Sort logic; card and tree markup (`.card[data-id]`, `data-own`, `.selected`, `.tcard.owned`); infinite scroll; sticky results bar geometry (`.view` padding); picture cache; every hero block's renderer (`statsBlockHTML`, `economyHTML`, `researchPathHTML`, `chPanelLine`, `moPanelHTML`, `limitsHTML`, `bnPanelHTML`); every Prepare section body and its `data-*` hooks; the loadout engine (`loadout.js`); the cfg model (`S.cfg`, `S.cfgs`, `defaultCfg`, `normalizeCfg`, `missionPayload`); saved loadouts (`user/loadouts.json`), setups (`user/setups.json`); `wtftd.favs`, `wtftd.compare`, `wtftd.upg`, `wtftd.drawerFull`, `wtftd.pick`; the View .blk dialog's content (`#dlgPreview`; its Copy moves to the foot, foundation 3.3) and the Share dialog (the shell's); the AI unit handshake; the open or folded state of the sidebar groups and sections kept in memory only (decisions Q9).

---

## 6. Confusing points fixed, one by one

Shell and browsing (inventory area 1):
- #1 search looks global, text kept invisibly: typing switches to step 1 (foundation 2.6) and the text shows as a "Search: ..." chip.
- #8 tree only with one type and one nation: Tree tooltip says so; nation hint in tree view; the seg already shows Grid when the grid is shown.
- #9 nations multi-select unexplained: hint line under the flags.
- #10 AB/RB/SB looks like a filter: "Game mode" row with "applies everywhere, Clear keeps it".
- #11 Type chips appear only after a category: group always shown with its need.
- #12 stat rows without units, values follow a switch elsewhere: units in labels, Upgrades switch in the sidebar.
- #13 sort arrows unexplained: group "Performance, best first", arrows dropped; the select names the stat on the cards.
- #14 favourites only set from the panel, generic empty: labelled Favorite tile, own empty sentence.
- #15 owned check easy to hit: Undo toast.
- #16 tree count vs grid: "{n} in this tree, {m} match".
- #17 mod vehicles vanish: "Mods" nation button.
- #18 non-playable warning in tooltip only, premium wording: visible hints, "&" removed.
- #19 filters also filter My setups: kept on purpose (foundation); the one chip renderer takes its target element, `#filterChips` here and `#setupChips` on My setups (the library's row).
- #20 narrow windows lose the filters: "Filters (n)" sheet.
- #25 invisible resize edge: grip.

Vehicle panel (area 2):
- #1 two subjects: Prepare edits the picked vehicle only (invariant, `goStep`); preview has no setup actions.
- #2 no Create mission, play icon: "Prepare this vehicle" with a chevron; Create mission is Launch's.
- #3 full screen hides the bar: no floating bar; step bar and foot always visible.
- #4 mission options behind a gear: Launch (foundation 6.3), not this place.
- #5 all steps closed, only summaries: summaries in words and in the step bar; "Show every section".
- #6 icon-only hero: labelled tiles.
- #7 three save icons: worded buttons.
- #8 Advanced holds one switch: the name stays, the summary ("All modifications unlocked: on/off") and the hint say what it is.
- #9 start moved to the map: [Set it on the map] (`goStep('maps')`, then the Map panel's door to the editor).
- #10 time and weather are not cheats: note and button in Cheats.
- #11 Characteristics vanish without custom vehicles: always listed, with Open Settings.
- #12 gun swap in two places: all in Characteristics.
- #13 Economy and Upgrades switches are global: labelled "Game mode" / "Upgrades" with "everywhere" tooltips.
- #14 What changed line looks like plain text: line with [See the changes].
- #15 drag and drop and preset-row copy hidden in a hint: one visible hint above the grid in custom mode.
- #16 unsaved setups lost on reload: "Kept until WTFTD closes" hint beside Save to my library.
- #17 resize handle invisible: grip.
- #18 Escape while typing, Escape in AI mode: foundation 2.6 rules.
- #19 untranslated AB/RB/SB, long dashes in selects: `filters.mode.*`, "(empty)", "(default)".
- #20 wiki link for mod vehicles: hidden when `v.mod`.

Other areas, items whose UI is in this place:
- Weapons #1 "Weapons" twice: the filter is "Carries" in "Stats and armament", the dialog "Vehicles that carry…".
- Weapons #2 picker applies live, no Cancel: head hint says it; Clear and Done only.
- Weapons #5 sliders icon: Compare tile with its word.
- Weapons #6 tray hidden elsewhere: the tray also shows on Prepare; count on the Compare tile; a toast with Compare only where the tray is really hidden.
- Weapons #8 Upgrades switch global: label and tooltip on every instance (shared `upgSwitchHTML`, shared key `upg.everywhere`).
- Weapons #18 3D always shown: the tile stays enabled; without a game folder the 3D dialog shows the shell's no-game block with "Set War Thunder's folder" (foundation 3.5).
- Weapons #21 entering Weapons closes the panel: the `closeDrawer()` in showView goes (foundation 6.1 item 6); the drawer is simply hidden on other pages.
- Library #1 "My vehicles" vs owned: "Save to my library" -> My setups (foundation naming).
- Mods #1 two "mods": Characteristics.
- Mods #6 skin cube and folder icons: worded buttons in the Skins line.
- Mods #10 sights picked in the panel: the sight hint names Mods > Sights through `where()`.
- Maps #19 Configure leaves the editor: unchanged flow, but every exit returns to the editor (aiEnd), programmatic page changes included (foundation 6.1 item 1).

---

## 7. Implementation, safely

Follows foundation 6.7: the dialog fixes (2), the router and step bar (3-4) land first; this place is step 5 (Prepare page and preview, with `goStep` and the AI unit guard), step 6 (step 1 filters), then words (7) and the destructive rule and icons (8). Each part ships alone with tests green. This place has no file deletion, so it never arms a button: its deletes (a saved loadout, Reset all characteristics) put things back with an Undo toast.

### 7.1 Kept ids, elements and functions (must survive)

`#drawer` as a direct child of `.layout`; `#drawer .hero`; `#vstatsWrap`; `#lpList`; `.step[data-step]` with keys `loadout ammo mods cheats conditions advanced`; the scroll zones `.dr-scroll .hero .step[data-step="loadout"] .dr-rest`; `data-act` values `fav own compare model3d full close save share preview select skin3d skinOpen goal changes ecoMode bench aiCancel aiApply sightImport fill split reset-mods editor`, plus the new `startEdit` (`genDone` goes to Launch); the feet's `data-go` buttons; sidebar ids `#sidebar #cats #nations #ranks #brMode #brMin #brMax #brFill #brMinLabel #brMaxLabel #roleSection #roles #statFilters #btnWeapons #wpSelSide #optFav #optOwned #optPrem #optHidden #btnReset`; results `#resultsCount #viewMode #sortWrap #sort #tree #grid #gridEmpty #gridHangar #sentinel`; `#compareTray`; `#dlgWeapons`, `#dlgPreview`, `#btnCopyPreview`, `#previewText`, `#dlgShare`, `#dlgPrompt`; functions `openVehicle`, `closeDrawer`, `renderDrawer`, `bindDrawer`, `stepHTML`, `toggleDrawerFull`, `openUnitLoadout`, `aiEnd`, `loadoutFromSetup`, `selectVehicle`, `saveSetup`, `preview`, `openShare`, `toggleFav`, `hgToggle`, `toggleCompare`, `setFilter`, `applyFilters`, `buildSidebar`, `renderStatFilters`, `setUpgrade`.

### 7.2 Changes by file

**index.html**
- Sidebar: wrap Nations, Rank, Battle rating, Type, Stats, Options sections in `<details class="step side-group" data-group="…"><summary class="step-head"><span class="step-title" data-i18n="…"></span><span class="step-sum" id="sum…"></span><svg class="step-chev">…</svg></summary><div class="step-body">(existing markup)</div></details>`; ids unchanged. Add the head (`filters.title` + `#btnReset` moved up), the modes block (`#brMode` moved, `<div id="upgSide"></div>`, hint). `#roleSection` stays in the DOM (no `hidden` toggle any more). Folding is native `<details>`: no JS, CSP-safe, DOM kept (coupling: `#wpSelSide` has no null guard).
- Results bar: add `<button class="btn btn-sm" id="btnFilters">` and `<span class="muted" id="stepValue">` (both shown at <= 760 px only), `<div class="fchips" id="filterChips"></div>` between count and the right group.
- `#gridEmpty`: add `<button class="btn btn-sm" id="gridClear"><span data-i18n="action.clearFilters"></span></button>`; `#gridHangar` loses its `data-i18n="nav.hangar"` (its label "Open My hangar" takes a placeholder, so `applyFilters()` writes it, and a language change would otherwise put "My hangar" back).
- `#wpDone`: `data-i18n="action.done"` (was `editor.done`).
- `<div class="view hidden" id="view-prepare"></div>` (foundation).

**app.js**
- `clearFilters()`: the body of today's `#btnReset` arrow, bound to `#btnReset`, `#gridClear`, the chips row button and the sheet.
- `renderFilterSummary()` (new, ~40 lines): fills `#sum…` spans (with `.set` when not default), `#btnReset.disabled`, `#btnFilters` count and `#stepValue`, then calls `renderFilterChips($('#filterChips'))` and, when My setups is shown, `renderFilterChips($('#setupChips'))` (one renderer, its target element passed in, foundation 4.6); called at the top of `applyFilters()` (before the tree early return, and before `syncStickyOffset()` so the sticky offset includes wrapped chips). List joins use `Intl.ListFormat(I18N.code)`.
- One delegated click on `.content` for `[data-fchip]` -> `setFilter(patch)` (patches: `cat`, `nations`, `ranks`, `br`, `roles`, `stat:<k>`, `w:<k>`, `fav`, `owned`, `prem`, `hidden`, `q`); it serves both chip rows.
- `buildSidebar()`: add the "Mods" nation button when `S.vehicles.some(v => v.mod)`; print `upgSwitchHTML()` into `#upgSide`. `renderRoles()`: no `hidden` toggle; with `cat === 'all'` print the `filters.typeNeedCat` line.
- `applyFilters()`: favourites empty sentence, tree count text, `#gridHangar` label `t('action.openTab', { name: t('nav.hangar') })`.
- `bindUI()`: grid and tree `dblclick` -> `goStep('prepare', { vehicle: id })` (foundation 2.5: it selects, awaits `openVehicle` through `toPicked`, then shows the page; no `prepareVehicle` helper of this place); the owned check click -> toggle + Undo toast (`action.undo`, 10 s); `#btnFilters`, sheet close; resize handler writes `--drawer-user` (foundation).
- `renderDrawer()`: mode from `S.ai` and `$('.layout').classList.contains('drawer-page')`:
  - preview: hero (labelled tiles, BR current mode, today's lines), foot "Prepare this vehicle" + dblHint; no sections.
  - page: hero with [Change vehicle] (`data-go="vehicles"`), `.prep-head` (title, step value line for <= 760 px, purpose, Show every section), sections from `prepSummaries()`, page foot with `data-go` on Back and Choose the map.
  - AI: as today without the expand button.
  - `const full = S.drawerFull && !S.ai && page` replaces `S.drawerFull` in `stepHTML` and in the `.full` class toggle, so a stored full flag never turns the side panel into a full window.
- `stepHTML(key, title, summary, body, set)`: number dropped, `.set` on the summary.
- `prepSummaries(v, d, c)` (new): the six summary strings and the step 2 value; the only summary source (2.3), called by `renderPickbar()` (maps.js), Launch's recap, the Challenges slot and the Test bench's setup line.
- `bindDrawer()` cases:
  - `select` -> `goStep('prepare', { vehicle: S.sel.id })` (replaces today's `selectVehicle` + pickbar fill);
  - `[data-go]` (Back, Change vehicle, Choose the map, Cheats' Choose the map) -> `goStep(el.dataset.go)`, the same call as the Map and Launch feet;
  - `startEdit` -> `await goStep('maps')`, then, if `S.pick.scenario`, `setupForScenario(S.pick.scenario, S.pick.variant).then(ok => ok && openEditor())`, the Map panel's own door;
  - `reset-mods` keeps a copy and toasts Undo (`mods.resetDone`, `action.undo`).
  - No case for the Settings buttons: `data-open-settings="cdk"` is the shell's delegated listener (foundation 3.5). The dead `data-field` / `data-num` / `data-seg` branches may stay (harmless) or go.
- `ammoBody()`: "(empty)" / "(default)" option texts; aircraft swap moved out, `ammo.swapped` line added. `modsBody()`: aircraft per-gun "Replace with" via the existing `gunSwapHTML`; per-field [Reset] worded (`action.reset`); the off state body when `!cdkOn()` (the section is now printed when CDK is off, and `modsBody` branches on `cdkOn()` before touching `modFields`).
- `advancedBody()`, `conditionsBody()`: hint and start button.
- `saveSetup()`: toast `action.saved` with the action `action.openTab` (`{name}` = `t('nav.myVehicles')`) -> `showView('setups')`.
- Keydown: the foundation's Escape order and Ctrl K rule (its 2.6; this place's cases in 2.6 above).
- `showView()`: drop its first line (leaving full screen: full now only exists on Prepare); after the class changes, `if (S.sel && (name === 'vehicles' || name === 'prepare')) renderDrawer({ keepScroll: false })` so the panel redraws in the right mode when moving between steps 1 and 2. The AI unit guard, the picked-vehicle fallback and the compare tray rule are the foundation's (6.1 items 1, 5, 4).
- `openSettings`: unchanged by this place; the shell's `openSettings(sec)` with its sections (`cdk` for custom vehicles) replaces any id map of its own.

**stats.js** (loaded alone by node tests: no new top-level DOM code)
- `renderStatFilters()`: unit in the label, "Carries" label, chip x tooltip `action.removeFilter`.
- `updateSortOptions()`: group label `sort.statsGroup`, no arrows.
- `upgSwitchHTML()`: visible label `upg.label` and the shared `upg.everywhere` tooltip (markup of the `.vstat` tiles untouched: test_best_duel asserts it). The Economy block's AB / RB / SB seg (`economyHTML`) gets the visible label `filters.gameMode` and the `filters.gameModeHint` tooltip.
- `setUpgrade()`: one line `if (typeof syncModes === 'function') syncModes();` (same guard pattern as `bvRefresh`; `syncModes` lives in app.js and repaints `#upgSide`), so node tests without app.js keep passing.
- `renderWeaponChosen()`: x tooltip.

**compare.js**: `compareButtonHTML()` prints the labelled tile with `aria-pressed` and the count; `toggleCompare()` toasts `compare.added` only when `#compareTray` is really hidden (`offsetParent === null`), so never on step 1, My setups or Prepare.

**challenges.js**: no change from this place (no Challenges line in the hero, no boot-time load).

**changes.js**: `chPanelLine()` prints the line with its [See the changes] button (`data-act="changes"` kept).

**mods.js**: `moPanelHTML()` worded buttons [View in 3D] and [Open the folder] (the Mods design's; `data-act` kept), and still `''` when the vehicle has no skin.

**bench.js**: `bnPanelHTML()` button label `bn.measureIt` (In battle's design; `data-act="bench"` kept).

**loadout.js**: icons (Custom row `edit`, saved rows `save`), loadout bar labels (`loadout.saveThis`, `action.rename`, `loadout.new`, `action.delete`), the delete toast `action.deleted` with `action.undo` (10 s), merged visible hint, "Leave empty".

**app.css**: `details.step` / `.side-group` heads (foundation 4.12), `.step-sum.set`, `.fchips` / `.chip.fchip`, `.btn-tile`, `.hero .br.cur`, `.layout.drawer-page .drawer` geometry (foundation 6.2) plus the 2-column non-full layout (`.dr-scroll` grid 320 px / 1fr, hero sticky with its own scroll), `.drawer-page .drawer-resize { display: none }`, `.drawer-page .dr-foot .btn-primary { flex: none }`, `.dr-foot { min-height: var(--foot-h) }` (foundation 4.3), visible grip, `body.filters-open` sheet, `#stepValue` and the Prepare step value line shown only at <= 760 px, the `.step-num` rules for the drawer removed. The compare tray rule on Prepare is the foundation's (6.1 item 4).

**maps.js**: `renderPickbar()` reads `prepSummaries()` for the step 2 value (shared with the step bar designer).

### 7.3 Tests

- Existing tests stay green as long as 7.1 holds: test_best_duel asserts `statsBlockHTML` tile strings (untouched) and calls `setUpgrade` without app.js (guarded); test_best_page expects focus to stay on `#bvBar` switches and nothing from `#drawer` (unchanged); test_safety needs no inline handler (all new controls are delegated `data-*` or bound by id).
- Add to the foundation's `tests/test_places.py`:
  1. every `data-act="X"` printed by app.js, compare.js, changes.js, mods.js, bench.js, stats.js has a `case 'X'` in `bindDrawer` (catches a dropped handler during the move);
  2. the sidebar ids of 7.1 exist once in index.html;
  3. the new keys of section 8 exist in all 11 locales with the same placeholders and no long dash (the shared keys are checked by the foundation's item 3);
  4. index.html has no `data-i18n` on a button that also holds an `<svg>` (i18n.js would wipe the icon).
- Manual check in the Edge app window, in a scratchpad copy of the app (the launch.json previews write into the real `user/`): step 1 filters and chips, double-click on a card not yet previewed (Prepare shows that vehicle at once, no flash of the previous one), preview at 3 widths (>= 1220, 761-1219, <= 760 with the Filters sheet, Escape closing it, and the step value in the results line), Prepare both layouts and at <= 760 (step value under the title), every section with CDK on and off (Open Settings lands on the custom vehicles section), a ground vehicle, an aircraft with pylons, Set it on the map with and without a picked map, the AI unit mode from the editor (Cancel, Apply, Escape; then with the loadout open, press a toast's "Open {name}" and Ctrl K: the loadout is cancelled and the editor comes back over Map, no other page shows), the compare tray on Prepare above the foot with no "added" toast, the 3D tile without a game folder (dialog with the no-game block), View .blk, Share, Save to my library (toast "Open My setups"), a saved loadout deleted then restored with Undo, macOS gate on Measured.

---

## 8. Keys, new and changed (EN / FR)

Shared keys of the foundation (its 5.4) used here, never redefined: `action.clearFilters` (`#btnReset`, `#gridClear`, the end of the chips row), `action.removeFilter`, `action.view`, `action.saveLibrary`, `action.saveTo` (its tooltip), `action.saved`, `action.openTab`, `action.save`, `action.rename`, `action.delete`, `action.deleted`, `action.undo`, `action.reset`, `action.done`, `action.close`, `action.openSettings`, `filters.gameMode`, `filters.gameModeHint`, `upg.everywhere`, `cond.startMoved`, and `share.text` through the shell's Share dialog. The AI unit mode keeps its own `ai.cancel` and `ai.apply`, as today.

Frame keys and texts set by the foundation, used here as it writes them: `drive.vehicle`, `drive.chooseOne`, `drive.next.prepare`, `drive.next.map`, `drive.dblHint`, `drive.back`, `drive.allSections`, `drive.foldSections`, `prepare.title`, `prepare.purpose`, `filters.open`, `vp.favorite`, `vp.owned`, `vp.compare`, `vp.model`, `vp.wiki`; changed texts `upg.stock` (FR "Série"), `loadout.default` ("Stock" / "Série"), `step.mods`, `step.start`, `filters.stats`, `wpick.button`, `wpick.title`, `editor.configure`.

Keys of other places printed here: `bn.measureIt` (In battle, the Measured button), `mo.preview` and `mo.openFolder` (Mods, the Skins line), `compare.*` of the tray (My game 8.1), `hg.goalAdded` (My game, the research plan toast).

New:

| Key | EN | FR |
|---|---|---|
| `filters.modesHint` | Both apply everywhere in WTFTD. Clear filters keeps them. | Les deux s'appliquent partout dans WTFTD. Effacer les filtres les garde. |
| `filters.nationsHint` | Click several nations to see them together. | Cliquez plusieurs nations pour les voir ensemble. |
| `filters.treeNation` | The tree shows one nation: a click changes it. | L'arbre montre une nation : un clic la change. |
| `filters.modNation` | Mods | Mods |
| `filters.modNationHint` | Vehicles from installed mod packages | Véhicules des paquets de mods installés |
| `filters.typeNeedCat` | Choose a vehicle category first: each has its own types. | Choisissez d'abord une catégorie de véhicules : chacune a ses types. |
| `filters.premiumHint` | Bought with Golden Eagles, or with no research cost: packs, events, squadron vehicles, gifts. | Achetés en Aigles d'or, ou sans coût de recherche : packs, événements, véhicules d'escadron, cadeaux. |
| `filters.sum.nations` | All | Toutes |
| `filters.sum.ranks` | All | Tous |
| `filters.sum.br` | All | Tous |
| `filters.sum.types` | All types | Tous les types |
| `filters.sum.stats` | None | Aucun |
| `filters.sum.options` | None | Aucune |
| `filters.brRange` | {min} to {max} | {min} à {max} |
| `filters.show` | Show {n} vehicles | Voir {n} véhicules |
| `drive.stepValue` | {step}: {value} | {step} : {value} |
| `chip.rank` | Rank {list} | Rang {list} |
| `chip.br` | BR {min} to {max} ({mode}) | BR {min} à {max} ({mode}) |
| `chip.range` | {stat} {min} to {max} | {stat} {min} à {max} |
| `chip.min` | {stat} from {min} | {stat} dès {min} |
| `chip.max` | {stat} up to {max} | {stat} jusqu'à {max} |
| `chip.carries` | Carries {name} | Emporte {name} |
| `chip.search` | Search: {q} | Recherche : {q} |
| `tree.count` | {n} vehicles in this tree, {m} match the filters | {n} véhicules dans cet arbre, {m} correspondent aux filtres |
| `view.treeHint` | Research tree as in the game: one vehicle type and one nation. | Arbre de recherche comme en jeu : un type de véhicule et une nation. |
| `sort.statsGroup` | Performance, best first | Performances, la meilleure d'abord |
| `results.noFav` | You have no favorite yet: open a vehicle and press Favorite. | Vous n'avez pas encore de favori : ouvrez un véhicule et appuyez sur Favori. |
| `hg.markedOne` | {v} marked as owned | {v} marqué comme possédé |
| `hg.unmarkedOne` | {v} removed from owned | {v} retiré des possédés |
| `ch.vehicleSee` | See the changes | Voir les changements |
| `compare.added` | {v} added to the comparison ({n}/{max}) | {v} ajouté à la comparaison ({n}/{max}) |
| `prepare.change` | Change vehicle | Changer de véhicule |
| `prepare.keepHint` | Kept until WTFTD closes. Save to my library to keep it. | Gardé jusqu'à la fermeture de WTFTD. Enregistrez dans votre bibliothèque pour le garder. |
| `prepare.sumCheats` | {n} cheat(s) | {n} triche(s) |
| `prepare.sumNoCheats` | no cheats | aucune triche |
| `prepare.sumChars` | {n} characteristic(s) changed | {n} caractéristique(s) modifiée(s) |
| `loadout.customHint` | Click a preset row to copy it into Custom. Drag a weapon onto a Custom pylon to copy it there; hold Ctrl to swap two Custom pylons. | Cliquez une ligne de preset pour la copier dans Personnalisé. Glissez une arme sur un pylône Personnalisé pour l'y copier ; maintenez Ctrl pour échanger deux pylônes Personnalisé. |
| `loadout.saveThis` | Save this loadout | Enregistrer cet armement |
| `loadout.emptyPylon` | Leave empty | Laisser vide |
| `loadout.defaultPreset` | Default | Par défaut |
| `ammo.emptyOpt` | (empty) | (vide) |
| `ammo.defaultOpt` | (default) | (par défaut) |
| `ammo.sum` | {used} / {cap} rounds: {list} | {used} / {cap} obus : {list} |
| `ammo.sumDefault` | Default belts | Bandes par défaut |
| `ammo.sumSight` | , custom sight | , viseur perso |
| `ammo.swapped` | Replaced by {gun} in Characteristics: it fires its own default belt. | Remplacé par {gun} dans Caractéristiques : il tire sa propre bande par défaut. |
| `sight.howTitle` | How to pick it in the game | Comment le choisir en jeu |
| `sight.how` | (the second part of today's `sight.hint`: pick "wtftd" once in the game's sight settings, with the game path) | (idem) |
| `mods.offShort` | Off in Settings | Désactivées dans les paramètres |
| `mods.offText` | Custom vehicles are off: turn them on in {where} to change engine, mass, armour, reload and sensors. | Les véhicules personnalisés sont désactivés : activez-les dans {where} pour changer moteur, masse, blindage, rechargement et capteurs. |
| `mods.resetDone` | Characteristics reset | Caractéristiques réinitialisées |
| `cheat.sum` | {n} active: {names} | {n} active(s) : {names} |
| `cheat.mapNote` | Time of day, weather and enemy units are set with the map. | L'heure, la météo et les unités ennemies se règlent avec la carte. |
| `cond.startEdit` | Set it on the map | Régler sur la carte |
| `cond.sumFuel` | Fuel: {v} | Carburant : {v} |
| `cond.sumStart` | , start set on the map | , départ réglé sur la carte |
| `adv.allModsHint` | On: the mission gives the vehicle every modification, researched or not. | Activé : la mission donne au véhicule toutes ses modifications, recherchées ou non. |

Notes on two of them:
- `drive.stepValue` is generic ("{step}: {value}") so another step can use the same format for its own <= 760 px line; here it is step 1's line.
- `loadout.defaultPreset` is created only if the coder finds that "Stock" reads wrong on the game's `default` preset row (2.3).

Changed texts (key kept):

| Key | EN | FR |
|---|---|---|
| `filters.weapon` | Carries | Emporte |
| `filters.premium` | Premium and event only | Premium et événement uniquement |
| `wpick.hint` | Each click filters the vehicles at once: they must carry every weapon chosen. | Chaque clic filtre les véhicules aussitôt : ils doivent emporter toutes les armes choisies. |
| `wpick.more` | (EN kept) | {n} de plus - affinez la recherche |
| `tree.pickNation` | Choose a nation | Choisissez une nation |
| `loadout.new` | Save as new | Enregistrer comme nouveau |
| `loadout.note` | "(Settings)" -> "(in {where})", `{where}` = `where('settings:cdk')` | "(Réglages)" -> "(dans {where})", long dash -> ":" |
| `loadout.gridHint`, `loadout.more` | (EN kept) | long dash -> " - " or ":" |
| `ammo.overCap` | (EN kept) | Capacité dépassée : le jeu peut la limiter. |
| `mods.stockShort` | Stock | Série |
| `mods.resetAll` | Reset all characteristics | Réinitialiser toutes les caractéristiques |
| `mods.note`, `mods.noteAir` | (EN kept) | long dash -> ":" |
| `cheat.repair` | Auto repair and rearm | Réparation et réarmement auto |
| `cheat.superMobilityHint` | "under Modifications" -> "under Characteristics" | "dans Modifications" -> "dans Caractéristiques" |
| `cheat.noReloadCdk` | (EN kept) | long dash -> ":" |
| `adv.allModsOn` | All modifications unlocked: on | Toutes les modifications débloquées : oui |
| `adv.allModsOff` | All modifications unlocked: off | Toutes les modifications débloquées : non |
| `sight.hint` | Sights from your UserSights folder, from {where} or a .blk file you add. | Les viseurs de votre dossier UserSights, de {where} ou un fichier .blk que vous ajoutez. |

Kept as they are: `loadout.saved` (the saved loadout toast names the loadout; it is not a My library save), `ammo.swapBelt` (now printed on the Characteristics side), `cheat.count` and `cheat.none`.

Keys no longer printed by this place (left in the locales, not pruned): `pick.select`, `pick.selected`, `drawer.fullOn`, `drawer.fullOff`, `step.fuel` (head; the fuel field label is `cond.fuel`), `loadout.dragHint` (merged), `loadout.deleted`, `vehicle.save`, `vehicle.saved`, `action.preview`, `ammo.empty` on the pylon picker, `variant.rename` and `variant.undo` in the loadout bar, `editor.done` on `#wpDone`, `drawer.close` (the preview's X uses `action.close`), `nav.bench` in the hero (it stays the tab label), `filters.reset` and `mods.reset` (the map editor moves to `action.clearFilters` and `action.reset` too: the Map step's 3.3 row 14).

---

## 9. Open questions

All answered by the lead (`decisions.md`, 2026-11-18); nothing of this place is still open.

1. Challenges line in the preview: no new line, no boot-time `api('challenges')`. Today's hero has no challenge line (`chPanelLine` is the What changed line), so the preview shows today's lines only (1.6).
2. Mods line: shown as today, only when the vehicle has skins; no empty line (1.6).
3. Premium hint: worded from `v.p` / `v.g` as `wtftd/builder.py:1599-1606` sets them (1.2).
4. French "stock" becomes "Série" everywhere (`upg.stock` included, Compare and Best vehicles too); EN stays "Stock" (foundation 5.2).
5. `loadout.default`: "Stock" / "Série" in the summary; the preset row keeps it unless it reads wrong there, then `loadout.defaultPreset` (2.3).
6. "Advanced" keeps its name; its folded summary reads "All modifications unlocked: on/off" (2.3).
7. "Save changes" over a setup: not added (a new feature); Save to my library is the only save of Prepare (2.5).
8. The editor always opens over step 3: "Set it on the map" = `goStep('maps')`, then the Map panel's door (2.4).
9. Folded state of the filter groups: memory only, as today (1.2, 5).
