# WTFTD direction D - My game

Place designer's file for **My game** (FR **Mon jeu**): My hangar, My battles, Best vehicles, Weapon catalogue (with weapon details and weapon comparison), What changed (with All game files), and the two shared tools My game owns: the vehicle comparison (tray + dialog) and the 3D viewer.

Written 2026-11-18 from `foundation.md` (followed; the one deviation is in section 10), the inventory (I001-I598, its Coupling and Confusing lists) and today's code: `web/index.html`, `hangar.js`, `history.js`, `best.js`, `weapons.js`, `changes.js`, `compare.js`, `model3d.js`, `stats.js`, `locales/en.json`, `fr.json`, and the tests that read them.

Revised the same day after the harmony review (`review.md`) and the lead's calls (`decisions.md`). Order of authority: `decisions.md`, then the review's fixes, then the foundation, then this file. The shared pieces are the foundation's and the shell's and are only called here: the shared keys (foundation 5.4), `goStep` (2.5), `noGameHTML()` and `openSettings(sec)` (3.5), `toast()` (4.14), `armed()` (4.15). Section 14 lists the answered questions.

Rule of this file: move, don't rewrite. Every page keeps its `#view-<name>`, every body keeps its id (`#hgBody`, `#mbBody`, `#bvBar`, `#bvBody`, `#arTable`, `#chBody`, `#cmpTable`, `#wcmpTable`), every function keeps its name. What changes is said per screen, with why.

---

## 0. At a glance

| Topic | Decision |
|---|---|
| Tabs, in order | My hangar · My battles · Best vehicles · Weapon catalogue · What changed (foundation 1.3) |
| Default tab | My hangar, then the tab last used in the session (`S.menuPage.game`) |
| Counts | `#hangarCount` (owned vehicles) on My hangar; `#changeCount` as `.tab-count.new` (accent) on What changed, plus the `.has-new` dot on the My game place |
| Page heads | one template everywhere: title = tab name, one-sentence purpose, long help folded in "How it works" |
| View switches | only My hangar has one (`#hgTabs`: Owned / Lineups / Research plan), now an inline `.seg`, not a full-width bar |
| One-click mission | "Test drive" buttons in My hangar and Best vehicles become **Create mission** (`action.generate`) and stay on the page; the created toast offers "Open War Thunder" and "Open in Test drive" (foundation 2.5) |
| Leaving the place | a button that leaves for a vehicle's preview reads **Open in Test drive** (`action.openInDrive`); every vehicle link carries it as its tooltip (foundation 2.5) |
| Global switches | Upgrades (Stock / All upgrades) shown with its label and the shared `upg.everywhere` tooltip on Best vehicles and in the comparison; the comparison gets the global **Game mode** it lacked, with `filters.gameModeHint` (foundation 4.16) |
| Page-own modes | Best vehicles' mode and each lineup's mode stay their own and never write the global one; they get their own words, "Mode for this ranking" and "Mode of this lineup"; What changed's All / AB / RB / SB filter reads "BR changes in" (foundation 4.16) |
| Rows that open | Best vehicles and Weapon catalogue: the name is a button with a chevron and `aria-expanded`; sort headers are buttons in both |
| Deletes | lineup, research goal, "Not mine": at once with **Undo** (10 s); datamine copy: two-click armed **Delete** through `armed()` (foundation 4.15) |
| Words | the shared keys of foundation 5.4; every button carries a word (Remove, Compare, Delete, Reset view); FR "vous" everywhere; ranges "6.7 - 7.7" |
| Shared tools | Comparison tray also shows on Test drive > Prepare (foundation 6.1 item 4); comparison dialog: Game mode, labelled Remove, a line for the Best vehicles pair; 3D viewer: Reset view, labelled sensor toggles, the shell's no-game block |

---

## 1. The place

### 1.1 Tab row (sub-bar group `data-place="game"`)

```
 Test drive   My library   In battle   [My game]•   Mods            <- top bar (dot when What changed has unseen rows)
 ---------------------------------------------------------------
 My hangar 128 | My battles | Best vehicles | Weapon catalogue | What changed 42   <- sub-bar
 ===========                                                        (accent count)
```

| page (`data-view`) | EN | FR | key | count |
|---|---|---|---|---|
| `hangar` | My hangar | Mon hangar | `nav.hangar` (kept) | `#hangarCount`: vehicles marked as owned |
| `history` | My battles | Mes batailles | `nav.history` (kept) | - |
| `best` | Best vehicles | Meilleurs véhicules | `nav.best` (kept) | - |
| `weapons` | Weapon catalogue | Catalogue d'armes | `nav.weapons` (text changes, foundation) | - |
| `changes` | What changed | Ce qui a changé | `nav.changes` (kept) | `#changeCount.new`, tooltip `ch.unseenHint` |

Why this order: my own record first (what I own, how I play), then the game's reference data (what is best, what the weapons are, what moved in the last patch).

Why these pages belong together: today My hangar, Best vehicles and What changed hide under "Vehicles", the Weapons catalogue under its own "Weapons" menu, My battles under "In flight" next to overlay tools (inventory, library-game and shell Confusing: "Pages sit in surprising places"). All five answer "what is in my game and in the game": nothing here builds a mission.

### 1.2 Ways into My game from elsewhere (all kept, they now land in this place)

| from | control | lands on |
|---|---|---|
| Test drive > Vehicle, empty grid with Owned only | `#gridHangar` "Open My hangar" (`action.openTab`, `{name}` = `nav.hangar`; the button is the Test drive designer's) | My hangar > Owned |
| Test drive > Vehicle preview | Owned toggle, research path "Add to my research plan" (toast action "Open Research plan", 3.4) | My hangar (marks) / My hangar > Research plan |
| Test drive > Vehicle preview | "Changed in {v}: {n} value(s)" line | What changed, searched on that vehicle |
| Test drive > Vehicle preview, Prepare hero | Compare toggle, 3D | Vehicle comparison tray / 3D viewer |
| top bar, Game data menu | "Keep the other data too" (`data-dm=build`) | What changed, source line shows progress |
| `#updateBanner` | "See what changed ({n})" | What changed (reload first when stale) |
| Mods > Skins | "View in 3D" | 3D viewer |
| My library > My weapons, empty list | "Open the Weapon catalogue" (foundation 3.4) | Weapon catalogue |

### 1.3 Ways out (same calls, except the map link)

| control | does | lands on |
|---|---|---|
| any vehicle link (`mbVehicle`, `data-mbvehicle`, tooltip `action.openInDrive`), Best vehicles "Open in Test drive", carrier button, comparison "Open" (tooltip `action.openInDrive`) | `showView('vehicles'); openVehicle(id)` (kept) | Test drive > Vehicle, preview open |
| any map link (`mbMap`, `data-mbmap`, through `mbFollow`) | `goStep('maps')`, then `openMapDialog(level)` (foundation 2.5; was `showView('maps')`) | Test drive > Map, that map shown in the map panel without choosing it |
| weapon link in What changed (`data-chweapon`) | `openWeapon(id)` | Weapon catalogue, that row open |
| Weapon catalogue "Make my version" | `openWeaponEditor` | weapon editor dialog (home: My library > My weapons) |
| "Create mission" (My hangar lineups, Best vehicles) | `hgTestDrive(id, btn)` | stays on the page; toast with "Open War Thunder" (primary) and "Open in Test drive" (3.6) |
| "Show them in Test drive" (My hangar > Owned) | `showView('vehicles')` + `setFilter({ owned: true, cat: 'all', nations: [], ranks: [] })` | Test drive > Vehicle, the "Owned only" filter chip visible and removable |

---

## 2. Patterns used on every My game page

So the five pages read as one app (owner: "harmonious", "consistent and constant").

1. **Page head** (foundation 3.1): `h2` = the tab's name, one muted sentence (at most 120 characters) saying what the page is for. Longer help goes in `<details class="help"><summary>How it works</summary>` (`settings.howto`, exists) under the head. Page actions sit right in the head (only What changed has some: the two Copy buttons; My battles has the player pill there).
2. **Toolbar** `.fl-bar`: filters first, in reading order; a group that is not obvious gets a small visible label (`.ar-lbl` style, 11 px uppercase) instead of a tooltip only; it ends with a ghost `btn-sm` **Clear filters** (`action.clearFilters`) shown only when a filter differs from its default, so every filtered page has the same way back.
3. **Tables** `.ar-table` in `.ar-scroll` (the house table, also used by six other pages: no rename). Sortable headers are `<th class="sortable"><button type="button" data-…sort>` with ▲/▼ after the label (Best vehicles' markup, now also the Weapon catalogue's). The "no value" cell glyph stays as it is today (a table glyph, not prose: foundation 5.3).
4. **A row that opens** (Best vehicles, Weapon catalogue): the name cell holds a `mb-link` button with a chevron icon first (`icon('chev')`, turned 90° when open) and `aria-expanded`; the detail is the existing `tr.ar-detail` right under it, one open at a time.
5. **Choice chips** `.chipbtn` (foundation 4.6): for a list of more than 5 options, one row that wraps, `.active` plus `aria-pressed`, 30 px in a page toolbar, a count after the label when it helps: My hangar categories, Weapon categories, Best vehicles play styles, What changed groups (single choice); ranks, nations, guidance (several).
6. **Tiles** `.vstats .vstat` for the few headline numbers (My battles totals, lineup rating, research plan): label, number, one muted sub-line.
7. **Help lines** `.hint` under the control they explain; never "above", "below", "at the top": names and `{where}` paths only.
8. **Row actions** `.btn btn-sm` with words, verb first, no primary in lists (foundation 4.13): Create mission, Open, Compare, Remove, Delete.
9. **Empty state** `.empty`: why it is empty, one button that fixes it. No game folder: the shell's `noGameHTML()` (foundation 3.5), nothing of this place's own; any other jump into Settings is a button `action.openSettings` with `data-open-settings="<section>"`, bound by the shell's one listener.
10. **Undo** for what WTFTD can put back (lineups, goals, "Not mine", whole-rank marks): toast with `action.undo` "Undo" / "Restaurer", 10 s; a delete's toast title is `action.deleted` "Deleted: {name}". **Armed Delete** for files WTFTD cannot restore (the datamine or game data copy): the shell's `armed(key, { render })` / `isArmed(key)`, label `action.armDelete` "Click again to delete" with `.btn-danger-solid` (foundation 4.15).
11. **Toasts** are the shell's `toast()` (foundation 4.14): 6 s plain, 10 s with an Undo; none of this place's toasts is raised while one of its dialogs is open.
12. **Narrow windows** (foundation 3.6): no width of this place's own. Toolbars `.fl-bar` wrap (as today), tables scroll sideways inside `.ar-scroll` (What changed's tables keep their clip and wrap their long values, as today), tiles `.vstats` reflow, list rows of the research plan put their actions under the text below 760 px (4.13). Dialogs keep their foundation widths.

---

## 3. My hangar (`#view-hangar`)

### 3.1 Head and view switch

```
+------------------------------------------------------------------------------------+
| My hangar                                                                           |
| What you own in the game, your lineups and your research plan. It stays on this PC. |
| [ Owned | Lineups | Research plan ]          <- #hgTabs, inline .seg, left-aligned  |
+------------------------------------------------------------------------------------+
```

| control | where | EN | FR | key |
|---|---|---|---|---|
| title | head | My hangar | Mon hangar | `nav.hangar` |
| purpose | head | What you own in the game, your lineups and your research plan. It stays on this PC. | Ce que vous possédez en jeu, vos compositions et votre plan de recherche. Tout reste sur ce PC. | `hg.hint` (text changes) |
| view switch | under the head | Owned / Lineups / Research plan | Possédés / Compositions / Plan de recherche | `hg.tab.owned`, `hg.tab.lineups`, `hg.tab.plan` (kept) |

The view switch keeps `#hgTabs`, `data-tab`, `wtftd.hangarTab`. CSS: `.hg-tabs` loses its 3-column full-width grid (`display: inline-flex; width: auto`), so it reads as a switch inside the page, not a second tab row (foundation 3.1). `#moTabs` also carries `.hg-tabs` today: it moves into the sub-bar (Mods designer), so it must drop that class or the rule must target `#hgTabs` (coupling noted).

Primary action of the page: mark what you own. No amber button on any of the three views (they are tables and lists).

### 3.2 Owned

```
| [All] [Ground] [Aircraft] [Helicopters] [Boats] [Ships]  ( ) Also premium, squadron and event vehicles |
|   128 marked as owned                                               [Show them in Test drive]       |
| The game doesn't tell WTFTD what you own: mark it here. A cell marks that rank of that nation, ...  |
| +-------------+--------+--------+-----+---------+                                                   |
| | Nation      |   I    |   II   | ... |  Total  |                                                   |
| | [flag] USA  | 5 / 12 | 3 / 10 | ... | 40 / 90 |   <- .hg-cell buttons, part / full styles kept    |
| | All nations |  ...   |        |     |         |                                                   |
| +-------------+--------+--------+-----+---------+                                                   |
| You played these: mark them as owned?                                      [Mark all 12]            |
| Found in My battles. A rented or trial vehicle shows up here too, so nothing is marked on its own.  |
| | Vehicle                 | Battles |                                   |                           |
| | [img] Leopard 2A6       |   14    | [Mark as owned] [Not mine]        |                           |
| [Show 8 more]                                                                                       |
| 3 vehicles set aside as not yours.  [Show them again]                                               |
```

| control | id / selector | EN | FR | key | note |
|---|---|---|---|---|---|
| category | `#hgCats [data-hgcat]` choice chips (single choice, foundation 4.6; was a 6-option `.seg`, over the 5 of 4.7) | All / Ground / Aircraft / Helicopters / Boats / Ships | Tous / Terrestres / Avions / Hélicoptères / Bateaux / Navires | `cat.*` | same id, attribute and `HG.cat`; buttons get `chipbtn` and `aria-pressed` |
| premium switch | `#hgEvery` | Also premium, squadron and event vehicles | Aussi les véhicules premium, d'escadron et d'événement | `hg.every` | kept |
| count | text | {n} marked as owned | {n} marqué(s) comme possédé(s) | `hg.count` | kept |
| go to the vehicles | `[data-hgsee]`, ghost `btn-sm`, right end | Show them in Test drive | Les afficher dans Test drive | `hg.see` (text changes, `{place}` = `t('place.drive')`, so the place name stays in one key: foundation 1.1) | disabled with nothing marked (kept) |
| help line | `.hint` | The game doesn't tell WTFTD what you own: mark it here. A cell marks that rank of that nation, a full cell removes it; Total and All nations do the whole line. | Le jeu ne dit pas à WTFTD ce que vous possédez : marquez-le ici. Une case marque ce rang de cette nation, une case pleine le retire ; Total et Toutes les nations font toute la ligne. | `hg.tableHint` (text changes) | the first sentence moved here from the old page hint |
| table cells | `.hg-cell[data-hgcell]` | "owned / total" | idem | - | kept; toast `hg.marked` / `hg.removed` with **Undo** (`action.undo`, was `hg.undo`) 10 s (was 4 s) |
| section title | `h3.list-head` | You played these: mark them as owned? | Vous avez joué ceux-ci : les marquer comme possédés ? | `hg.played` (FR text) | |
| section help | `.hint` | Found in My battles. A rented or trial vehicle shows up here too, so nothing is marked on its own. | Trouvés dans Mes batailles. Un véhicule loué ou en essai apparaît aussi ici : rien n'est marqué tout seul. | `hg.playedHint` | kept |
| mark all | `[data-hgplayed]` | Mark all {n} | Tout marquer ({n}) | `hg.markAll` | now secondary (was primary: no amber in lists) |
| row: mark | `[data-hgyes]` | Mark as owned | Marquer comme possédé | `hg.mark` | kept |
| row: not mine | `[data-hgno]` ghost | Not mine | Pas à moi | `hg.notMine` | now with toast `hg.notMineDone` + Undo (`action.undo`, 10 s) |
| more | `[data-hgmore]` | Show {n} more | Afficher {n} de plus | `ch.more` | kept |
| set-aside line | new `.hint` + `[data-hgunignore]` ghost `btn-sm` | {n} vehicle(s) set aside as not yours. / Show them again | {n} véhicule(s) mis de côté comme pas à vous. / Les afficher à nouveau | new `hg.ignored`, `hg.unignore` | shown only when `HG.ignored.size`; clears the set-aside list, and the played list shows them again at once (no toast: nothing is destroyed) |

What changes and why:
- "See them in Vehicles" named a menu that no longer exists; it now says where it goes. Its filter change is no longer hidden: the Vehicle step shows the "Owned only" chip with its x and Clear filters (foundation 4.6, filter chips).
- "Not mine" hid a vehicle for good with no way back (Confusing, library-game). Now: Undo right after, and the set-aside line lets the player bring them all back. Code: `HG.ignored.clear(); hgSave(); hgRender();`.
- The six categories were a `.seg` with one option more than the foundation allows; they are choice chips like every other list of more than 5 options in this place.
- One click on a cell marks a whole rank: the Undo lasts 10 s like every Undo of the app (was 4 s, too short to read the toast).
- "Mark all" was the only amber button of the page, in a list: secondary now.

Stays exactly as is: the nation x rank table, reserve vehicles counted as owned, the premium switch living in memory only, the played list built from `MB.rows` (battles only), the damaged-file toast (`hg.damaged`, stays until closed).

### 3.3 Lineups

```
| Lineup [Germany 1 · Germany · RB    v] [Delete]        New lineup: [Name (optional)] [Germany v] [Create] |
| Mode of this lineup [AB|RB|SB]   [Add a vehicle...            v]   ( ) Include vehicles you don't own     |
| +----------+ +-------------+ +---------------+ +---------------+ +---------------+                        |
| | Plays at | | Can meet    | | Repair cost   | | SL multiplier | | RP multiplier |                        |
| | 8.7      | | 7.7 - 9.7   | | 12 400        | | 120 - 180 %   | | 196 %         |                        |
| |          | |             | | Stock: 31 000 | |               | |               |                        |
| The lineup plays at its highest vehicle's rating, and meets lineups within 1.0 of it. Rule: official wiki. |
| | Vehicle                          | BR  | Repair | SL reward | RP reward |                              |    |
| | [flag][img] Leopard 2A6          | 8.7 | 9 800  | 120 %     | 196 %     | [Create mission] [Remove]    |    |
| | [flag][img] Pz.IV H [1.3 below]  | 7.3 | ...    |           |           | [Create mission] [Remove]    |    |
```

| control | id / selector | EN | FR | key | note |
|---|---|---|---|---|---|
| label + select | `#hgLine` | Lineup / "name · nation · mode" | Composition | `hg.lineup` | kept |
| delete | `[data-hgdel]` `btn-sm btn-danger` with word (was icon-only trash) | Delete | Supprimer | `action.delete` | at once + toast `action.deleted` "Deleted: {name}" with Undo (`action.undo`, 10 s, foundation 4.15) |
| group label | new `.ar-lbl` | New lineup | Nouvelle composition | new `hg.newLineup` | |
| name | `#hgNewName` placeholder | Name (optional) | Nom (facultatif) | `hg.newName` (text changes) | default name kept: "{nation} {n}" |
| nation | `#hgNewNation` | nation names | idem | - | default: the current lineup's nation, else the first nation (no longer the sidebar's filter) |
| create | `[data-hgnew]` | Create | Créer | `hg.create` | kept |
| mode | `#hgMode [data-hgmode]` with label | Mode of this lineup: AB / RB / SB | Mode de cette composition : AB / RB / SB | label new `hg.modeLabel`, buttons `filters.mode.*` | the lineup's own mode, saved in the lineup; never writes `S.f.brMode`, no "applies everywhere" tooltip (foundation 4.16) |
| add vehicle | `#hgPick` | Add a vehicle… / No owned vehicle left in this nation | Ajouter un véhicule… / Plus de véhicule possédé dans cette nation | `hg.addVehicle`, `hg.noneToAdd` | kept |
| all vehicles switch | `#hgPlanning` | Include vehicles you don't own | Inclure les véhicules que vous ne possédez pas | `hg.planning` (text changes) | "Planning: any vehicle of this nation" was jargon |
| tiles | `.vstats` | Plays at · Can meet · Repair cost (Stock: {v}) · SL multiplier · RP multiplier | Joue à · Peut rencontrer · Coût de la réparation (Série : {v}) · … | `hg.plays`, `hg.meets`, `stat.rep`, `hg.stockSum` (FR text changes: "Série", foundation 5.2), `stat.slm`, `stat.rpm` | ranges now "a - b" (was an en dash) |
| rule line | `.hint` | rule text + "Rule: official wiki, Matchmaking." | idem | `hg.rule.*`, `hg.source` | kept |
| row chips | `.chip` | {br} below the top · Can't be used · Not owned | {br} sous le plus haut · Inutilisable · Non possédé | `hg.far`, `hg.out`, `hg.notOwned` | kept |
| row: mission | `[data-hgtest]` `btn-sm` (was primary), `file` icon (was `play`), label in its `<span>` | Create mission | Créer la mission | `action.generate` (`hg.test` left unused, foundation 5.4) | stays on the page (3.6) |
| row: remove | `[data-hgrm]` `btn-sm btn-ghost` with word (was x icon) | Remove | Retirer | `action.remove` (shared); tooltip `hg.removeVehicle` "Remove from the lineup" (kept) | |

Empty states:
- No lineup: `hg.noLineup` "No lineup yet." + `hg.noLineupHint` "Name it in New lineup, choose its nation and press Create, then add vehicles you own." / "Nommez-la dans Nouvelle composition, choisissez sa nation et cliquez sur Créer, puis ajoutez des véhicules que vous possédez." (was "above"). No extra button: the New lineup fields are in the same bar.
- Lineup without vehicles: `hg.noVehicle` "No vehicle in this lineup yet: choose one in Add a vehicle." / "Aucun véhicule dans cette composition : choisissez-en un dans Ajouter un véhicule."

What changes and why:
- A new lineup took its mode from the sidebar's AB/RB/SB and its nation from the sidebar's nation filter, both invisible on this page (Confusing). Now: nation as said above, mode = the current lineup's mode, else RB; the "Mode of this lineup" seg right under it changes it. Code: `mode: line?.mode || 'rb'` and `line?.nation || NATIONS[0]` in `onHangarClick` / `hgLineupBar`.
- The lineup's mode was labelled like the global Game mode it is not: "Mode of this lineup" says whose mode it is (foundation 4.16).
- "Create" fields sat mixed with the lineup picker; a "New lineup" label groups them on the right.
- Delete was an unconfirmed trash icon: word + Undo.
- The row's x and "Test drive" become words, the amber column goes.

### 3.4 Research plan

```
| [search] Add a goal: vehicle name_______________________ [Add to the plan]                        |
|   Choose a vehicle from the list.        <- .field.err, only after a text that matches nothing    |
| +---------------+ +-----------+ +-------------+                                                   |
| | Vehicles left | | RP left   | | SL left     |                                                   |
| In order: what an earlier goal already researches is counted once. Modules and crew training ... |
| [img] [flag] Leopard 2A6  [Owned]                                        [^] [v] [Remove]         |
|       5 left · 820 000 RP · 2 300 000 SL                                                          |
|       > Research path · 6 vehicles      <- folded <details>, summary shows the count              |
```

| control | id / selector | EN | FR | key | note |
|---|---|---|---|---|---|
| goal field | `#hgGoal` + `#hgGoals` datalist | Add a goal: vehicle name | Ajouter un objectif : nom du véhicule | `hg.goalAdd` | picking a list entry still adds at once (kept) |
| add button | new `[data-hggoaladd]` `btn-sm` | Add to the plan | Ajouter au plan | new `hg.goalAddBtn` | Enter in the field does the same |
| error | new `.field.err` line | Choose a vehicle from the list. | Choisissez un véhicule dans la liste. | new `hg.goalPick` | |
| tiles | `.vstats` | Vehicles left · RP left · SL left | Véhicules restants · RP restants · SL restants | `hg.leftVehicles`, `hg.leftRp`, `hg.leftSl` | kept |
| help | `.hint` | In order: what an earlier goal already researches is counted once. … | idem | `hg.planHint` | kept |
| row title | link, flag, chip | name, Owned | nom, Possédé | `hg.done` | kept |
| row sub | `.list-sub` | {n} left · RP · SL / Nothing left to research. | {n} restant(s) · … / Plus rien à rechercher. | `hg.left`, `hg.nothingLeft` | kept |
| research path fold | `details.rpath` | Research path · {n} vehicles | Chemin de recherche · {n} véhicules | `path.title`, `path.count` | summary now always gives the count |
| move up / down | `[data-hgmove]` icon-only (foundation 4.4 case 4) | tooltips Move up / Move down | Monter / Descendre | `ov.up`, `ov.down` | ▲▼ text glyphs become chevron icons |
| remove | `[data-hggoalrm]` `btn-sm btn-ghost` with word (was trash icon) | Remove | Retirer | `action.remove` | toast `hg.goalRemoved` "{v} removed from the plan" + Undo (`action.undo`, 10 s) |

Empty: `hg.noGoal` "No goal yet." + `hg.noGoalHint` (FR to "vous": "Ajoutez le véhicule que vous voulez : le plan compte ce qu'il reste à rechercher, sans ce que vous possédez.").

What changes and why:
- Typing a name and leaving the field did nothing unless the exact entry "Name (Nation, Rank, type)" was picked (Confusing). Now `hgGoalFind(text)`: exact datalist entry, else the one vehicle whose short name equals the text (case-insensitive); none or several: the error line. Same function behind the field's change, Enter and the new button.
- A goal removed by mistake comes back with Undo; the remove carries a word.
- From the vehicle preview, "Add to my research plan" shows a toast whose action was "Research plan" and did not become the remembered tab (Confusing). Action label `action.openTab` with `{name}` = `t('hg.tab.plan')`: "Open Research plan" / "Ouvrir Plan de recherche"; its run also does `store.set('hangarTab', 'plan')`. The toast drops its `ms: 3000` for the 6 s of a plain toast (foundation 4.14), so the action can be read and pressed.

### 3.5 Shared hangar state (kept as is)

`HG.owned` Set, `HG.loading` promise, `hgSet` (with `bvRefresh`, asserted by test_best_page), `hgMarks` writing `#hangarCount` and every `[data-own]`, the debounced save that never writes a hangar it could not read. Owned marks still spread to cards, tree, preview, Best vehicles, What changed's "Only mine", Settings' custom vehicle hosts.

### 3.6 "Create mission" from a row (My hangar and Best vehicles)

Today `hgTestDrive(id)` jumps to Vehicles, opens the panel, selects, then clicks the hidden bar button. New, per foundation 2.5 (one-click stays on the page):

```js
async function hgTestDrive(id, btn) {
  selectVehicle(id);                                   // picks it; renders the drawer only if one is open
  if (!pickedScenario()) { S.pick.scenario = (scenariosFor(S.byId.get(id), false)[0] || S.scenarios[0])?.id || ''; savePick(); renderPickbar(); }
  await createFromPick(btn || $('[data-pk-go]'));      // pickedCfg needs no open panel; the clicked row button shows the busy state
}
```

`best.js` passes its button: `if (d.bvtest) return hgTestDrive(d.bvtest, b);` (the node stub records `['test', id]`, unchanged). Both row buttons hold their label in a `<span>`, which `generate` writes while busy. The created toast is the one-click toast of foundation 2.5: "Open War Thunder" (`action.launch`, primary) and "Open in Test drive" (`action.openInDrive`: `showView('vehicles'); openVehicle(id)`, Step 1 preview of that vehicle). The step bar shows the new vehicle and map. Needs foundation 6.3's `generate` fix (restore the button's own text).

`hgTestDrive` does not change page, so it is not a `goStep` caller: it picks, and `createFromPick` builds the setup through `pickedCfg` with no open panel. When the user later opens a step, `showView`'s picked-vehicle fallback opens that vehicle (foundation 2.5).

---

## 4. My battles (`#view-history`)

```
+-------------------------------------------------------------------------------------------+
| My battles                                                  ( [user] =CLAN= PlayerName )   |  <- status pill, not a button
| Your own results, read from the replays saved on this PC. Nothing leaves it, and other ... |
| > How it works                (why a battle can be missing)                                |
| [All game modes v] [All vehicles v] [All maps v]  From [date]  To [date]                    |
|   [All|Won|Lost|Left]  ( ) Include test drives and missions          [Clear filters]       |
| +----------+ +----------------+ +-----------------+ +----------------------+               |
| | Battles  | | Win rate       | | Kills per death | | Time played          |               |
| | 87       | | 54 %           | | 1.42            | | 31 h 05 min          |               |
| | 47 won.. | | Of the 80 with | | 120 kills, 84.. | | 21 min a battle      |               |
| By vehicle               (table + "a battle with several vehicles counts for each")        |
| Teamkilled by            (table or "Nobody so far." + its hint)                            |
| Battles                  (table: date, map link, mode, vehicles, result chip, numbers)     |
+-------------------------------------------------------------------------------------------+
```

| control | id / selector | EN | FR | key | note |
|---|---|---|---|---|---|
| title | head | My battles | Mes batailles | `mb.title` | |
| purpose | head | Your own results, read from the replays saved on this PC. Nothing leaves it, and other players don't appear. | Vos propres résultats, lus dans les replays enregistrés sur ce PC. Rien n'en sort, et les autres joueurs n'y figurent pas. | `mb.hint` | kept (108 characters) |
| player pill | `#btnAccount` (now a `span.pill`), `#accountName` | user icon, clan, name; tooltip: Your name in your latest replay | Votre nom dans votre dernier replay | new `mb.player` | moved from the top bar (foundation 4.17); hidden until replays exist (kept) |
| help fold | `details.help` | How it works | Comment ça marche | `settings.howto` (shared, every help fold); body `mb.limits` (moved out of `#mbBody`) | |
| mode | `#mbMode` | All game modes | Tous les modes de jeu | `mb.allModes` | kept |
| vehicle | `#mbVehicle` | All vehicles | Tous les véhicules | `mb.allVehicles` | kept |
| map | `#mbMap` | All maps | Toutes les cartes | `mb.allMaps` | kept |
| dates | `#mbFrom`, `#mbTo` | From / To | Du / Au | `mb.from`, `mb.to` | kept |
| result | `#mbResult` | All / Won / Lost / Left | Tous / Gagnée / Perdue / Quittée | `fl.all`, `mb.win`, `mb.loss`, `mb.left` | kept |
| offline switch | `#mbOffline` | Include test drives and missions | Inclure les test drives et missions | `mb.offline` (text changes) | off by default (kept) |
| clear | new `#mbClear` ghost `btn-sm` | Clear filters | Effacer les filtres | `action.clearFilters` | shown when any filter is set |
| tiles | `#mbBody .mb-totals` | Battles · Win rate · Kills per death · Time played | Batailles · Taux de victoire · Victimes par mort · Temps de jeu | `mb.battles`, `mb.winRate`, `mb.kd`, `mb.time` + subs | kept |
| sections | `h3.list-head` | By vehicle · Teamkilled by · Battles | Par véhicule · Teamkillé par · Batailles | `mb.byVehicle`, `mb.tkTitle`, `mb.battles` | kept, same order |
| links | `.mb-link[data-mbvehicle]` (tooltip `action.openInDrive`), `[data-mbmap]` | vehicle / map names | idem | - | Open the vehicle (Test drive > Vehicle, preview) / the map (`goStep('maps')`, then the map panel shows it without choosing it, 1.3) |

Empty states (kept, one changed):
- loading: `mb.loading` "Reading your replays…"
- no replay: `mb.noReplays` + `mb.autosave` (paths written with " > ": "In the game, turn on Options > Replays and Spectator Mode > Autosave Replays: each battle is then saved and listed here.")
- no game folder: the shell's `noGameHTML()` (foundation 3.5: "War Thunder wasn't found on this PC." + [Set War Thunder's folder]), no extra line; `mb.noGame` is left unused.
- filters hide everything: `mb.none` "No battle matches these filters." + [Clear filters].
- macOS: Teamkilled by can never fill (it needs My overlay). When `!S.status.alarms` its hint is `mb.tkMac` "Needs {where}, which runs on Windows and Linux." / "Demande {where}, qui fonctionne sous Windows et Linux." with `{where}` = `where('overlay')` (In battle > My overlay).

What changes and why:
- The page moves out of "In flight" (overlay tools) into My game; it works on every platform.
- The unlabelled player name in the top bar was the only other way in and looked like an account button (Confusing, shell + library-game). It is now a status pill on the page it belongs to; `history.js` drops the `#btnAccount` click listener and keeps every write to the ids.
- Filters reset on every reload (Confusing): they are kept in a new `wtftd.battles` key `{mode, vehicle, map, from, to, result, offline}`; a choice that no longer exists still falls back to "all" (`mbSelect`, kept).
- "Test drives and missions" read like a label, not a switch that adds rows: "Include …".
- The long limits note leaves the body for the "How it works" fold, the same summary as every help fold of the app.
- `mbFollow` (history.js, also used by My hangar, What changed, Challenges, the Test bench and Mods) goes to the map with `goStep('maps')` then `openMapDialog(level)`: the map dialog is gone (the Map step's panel shows the map) and no code writes `showView('maps')` (foundation 2.5, test_places item 2). Its vehicle branch stays `showView('vehicles'); openVehicle(id)`.

Primary action: none to press; the page is read. Considered and left out: a Battles / By vehicle / Teamkilled by view switch (less scrolling, but a second control and a rewrite of `mbRender` for no reported confusion).

---

## 5. Best vehicles (`#view-best`)

```
+--------------------------------------------------------------------------------------------------------+
| Best vehicles                                                                                           |
| Vehicles ranked for a play style by the duels they win against what they meet at their BR.              |
| > How it works                                                                                          |
| TYPE [Aircraft|Helicopters|Ground|Naval]  MODE FOR THIS RANKING [AB|RB|SB]  BATTLE RATING [Every BR v]  |
| UPGRADES [Stock|All upgrades]                                                                           |
| PLAY STYLE [Turn fighter] [Boom and zoom] [Energy fighter] [Hunter] ...                                 |
|   Aircraft that dive from above and climb back: speed, climb, guns, roll and dive limit. ...            |
|   Duel: Speed 2 · Climb 1.5 · Guns 1 ...   Mission 30 %: ...                                            |
| RANK [I][II][III]...  NATION [flags]  ( ) Owned only  ( ) Include vehicles no longer available           |
|   (x) Only vehicles made for this style                                                [Clear filters]  |
| (notes: AB approximation, SB brackets, armor)                                                           |
| | #  | Vehicle                       | Rank | BR   | Score      | Wins / even / losses | Strongest / weakest |
| | 1  | > [flag][img] F-16A  fighter  | VIII | 12.0 | [=====] 87 | 30 / 4 / 2          | [Turn] [Radar]      |
| |    |  [Open in Test drive] [Create mission]                                                           |
| |    |  ADVANTAGE · 30                                                                                  |
| |    |  [flag] MiG-29 11.7   [Turn time 18 s vs 20 s] [Radar]                         [Compare]         |
| [Show 100 more]                                                                                         |
| Duels compare the game's stats only: skill, team, map and spotting are not counted.                     |
+--------------------------------------------------------------------------------------------------------+
```

| control | id / selector | EN | FR | key | note |
|---|---|---|---|---|---|
| title | head | Best vehicles | Meilleurs véhicules | `nav.best` | |
| purpose | head | Vehicles ranked for a play style by the duels they win against what they meet at their BR. | Les véhicules classés pour un style de jeu selon les duels gagnés contre ce qu'ils rencontrent à leur BR. | `bv.hint` (text changes) | |
| help fold | static `details.help` | How it works | Comment ça marche | `settings.howto`; body new `bv.how` | explains Score, W / E / L, strongest / weakest, opening a row |
| type | `[data-bvtype]` + label | Type: Aircraft / Helicopters / Ground / Naval | Type : Avions / Hélicoptères / Terrestres / Naval | label `filters.type`; `cat.*`, `bv.naval` | kept |
| mode | `[data-bvmode]` + label | Mode for this ranking: AB / RB / SB | Mode de ce classement : AB / RB / SB | label new `bv.modeLabel`; buttons `filters.mode.*` | the page's own `BV.f.mode` (foundation 4.16), no "applies everywhere" tooltip; SB disabled for naval (kept) |
| BR | `#bvBr` + label | Battle rating / Every BR | Battle rating / Tous les BR | label `filters.br` (the sidebar's key); `bv.everyBr` | kept |
| upgrades | `upgSwitchHTML` | Upgrades: Stock / All upgrades | Améliorations : Série / Tout amélioré | `upg.label`, `upg.stock` (FR "Série", foundation 5.2), `upg.full`; tooltip `upg.everywhere` (shared text, foundation 5.4; + `upg.estimated` for aircraft) | global (`S.upg`), now said |
| play style | `[data-bvstyle]` `.chipbtn` + label | Play style | Style de jeu | new `bv.styleLabel`; `bv.style.*` | kept |
| style help, weights | `.hint`, `.bv-weights` | (per style) | | `bv.styleh.*`, `bv.duel`, `bv.mission`, `bv.k.*` | kept |
| rank chips | `[data-bvrank]` + label | Rank | Rang | `filters.rank` | kept |
| nation chips | `[data-bvnation]` + label | Nation | Nation | `filters.nations` | kept |
| switches | `[data-bvsw]` | Owned only · Include vehicles no longer available · Only vehicles made for this style | Possédés uniquement · Inclure les véhicules retirés · Seulement les véhicules faits pour ce style | `filters.owned`, `bv.removed`, `bv.only` | kept |
| clear | new `[data-bvclear]` ghost `btn-sm` | Clear filters | Effacer les filtres | `action.clearFilters` | resets ranks, nations, Owned only, removed (not type, mode, style, BR) |
| sort headers | `[data-bvsort]` buttons | # · Vehicle · Rank · BR · Score | | `mb.vehicle`, `filters.rank`, `arm.col.score` | kept |
| W / E / L | header | Wins / even / losses | Victoires / égalités / défaites | `bv.col.wel` | kept |
| traits | header | Strongest / weakest | Point fort / point faible | `bv.col.traits` | kept |
| open a row | `.bv-name button[data-bvrow]` | vehicle name, chevron, `aria-expanded` | | - | chevron added |
| details: open | `[data-bvopen]` `btn-sm` | Open in Test drive | Ouvrir dans Test drive | `action.openInDrive` (was `fl.open` "Open this vehicle") | it leaves the place for Step 1's preview; call kept |
| details: mission | `[data-bvtest]` `btn-sm` (was primary), `file` icon (was `play`), label in its `<span>` | Create mission | Créer la mission | `action.generate` (was `hg.test`) | stays on the page (3.6) |
| verdict groups | `h4.ar-lbl` | Advantage / Even / Disadvantage / N/A · {n} | | `bv.v.*` | kept |
| opponent compare | `[data-bvcmp]` `btn-sm btn-ghost` with sliders icon and word (was icon-only) | Compare | Comparer | `vp.compare` (foundation); tooltip `bv.compare` | opens the comparison of the pair only (kept) |
| more rows | `[data-bvmore]` | Show {n} more | Afficher {n} de plus | `ch.more` | kept |

Empty states:
- no candidate: `bv.noCand` (kept).
- Owned only and nothing marked: `hg.emptyGrid` "Nothing marked as owned yet." + [Open My hangar] (`action.openTab` with `{name}` = `t('nav.hangar')`, `showView('hangar')`; the same label as Test drive's `#gridHangar`).
- filters hide every row: `results.empty` + [Clear filters].

What changes and why:
- "Dense: W / E / L, strongest / weakest and the 0-100 score only explain themselves in tooltips" (Confusing): a "How it works" fold says it once, in words; tooltips stay.
- "A row opens by clicking the vehicle's name" with nothing showing it: chevron + `aria-expanded`.
- "The Stock / All upgrades switch here also changes the vehicle panel and the compare dialog": the switch has its label and says it applies everywhere.
- The bar's groups get visible labels (Type, Mode for this ranking, Battle rating, Upgrades, Play style, Rank, Nation): today only tooltips name them.
- The page's AB / RB / SB stays its own, as today, and is named so nobody takes it for the global Game mode: binding it to `S.f.brMode` would let this page change the global mode silently (picking Naval forces RB: `bvStyle()` rewrites the mode) and change the BRs on every card behind the user's back.
- The opponent's sliders icon and the amber "Test drive" become words; "Open this vehicle" says that it leaves the place ("Open in Test drive").

Stays exactly as is: `wtftd.bv` and every field of it, the ranking and its cache, the notes (`bv.abApprox`, `bv.sb`, `bv.armor`, `bv.navalArmor` stay in `#bvBody`: tests look for them there), keyboard focus kept after redraws, the temporary comparison that leaves the user's tray alone, `duel.js` (DOM-free, script order hangar < duel < best), every markup string test_best_page reads (`<td class="bv-name">`, `<tr data-bvrow=…><td class="num">`, `<h4 class="ar-lbl">`, `<div class="empty"><p>KEY`, `<p class="hint">bv.noFoes</p>`, `data-bvcmp`, `data-bvsort="pos"`, the `.bv-*` CSS rules).

Primary action: open a row; inside it, Create mission. No amber button.

---

## 6. Weapon catalogue (`#view-weapons`)

### 6.1 Page

```
+-------------------------------------------------------------------------------------------------------------+
| Weapon catalogue                                                                                             |
| Every missile, bomb, rocket and torpedo of the game: stats, best uses, comparison and carriers.              |
| [IR air-to-air 42] [Radar air-to-air 31] [Surface-to-air 58] [ATGM 77] [Air-to-surface 64] [Guided bombs]   |
| [Bombs] [Nuclear 6] [Rockets] [Torpedoes]                                         <- #arCats choice chips    |
| > How to choose: IR air-to-air                       Tips and the top 3 for each use      <- #arGuide fold   |
| [search Search a weapon...] [All nations v]  GUIDANCE [All][IR][Radar]...                   42 weapons      |
| Nothing in Bombs: showing Guided bombs.                     <- #arJump, only after a jump                    |
| BEST FOR [Dogfight] [Head-on] [Flare resistance] ...                                                         |
|   Score: 100 is the best of the whole category, whatever the filters.     <- only when a chip is on          |
| (Bombing a target: kind, mode, BR of the battle, respawns, HP; > How it works)  <- 4 categories only         |
| | Compare | Weapon                    | Guidance       | Score | Speed | ... | BR  | Vehicles | My version        |
| | [ ]     | > [icon] R-73 [flags]     | IR [All-aspect]| 92    | ...   |     | 9.7 | 14       | [Make my version] |
| |  (open) tiles · Dogfight #3/42 · Community view · [View in 3D]                                            |
| |         Carried by 74 vehicles: [flag MiG-29 11.7] ... [Show all 74]                                      |
| +-- sticky tray #arTray: [icon R-73 x] [icon AIM-9L x]   [Clear] [Compare (2)] --------------------------+  |
+-------------------------------------------------------------------------------------------------------------+
```

| control | id / selector | EN | FR | key | note |
|---|---|---|---|---|---|
| title | head | Weapon catalogue | Catalogue d'armes | `arm.title` (text, foundation) | |
| purpose | head | Every missile, bomb, rocket and torpedo of the game: stats, best uses, comparison and carriers. | Tous les missiles, bombes, roquettes et torpilles du jeu : stats, meilleurs usages, comparaison et porteurs. | `arm.hint` (text changes) | |
| categories | `#arCats [data-arcat]` | IR air-to-air, Radar air-to-air, Surface-to-air, ATGM, Air-to-surface, Guided bombs, Bombs, Nuclear, Rockets, Torpedoes + count | | `arm.cat.*` | counts now follow the search text |
| guide fold | `#arGuide [data-arguide]` | How to choose: {cat} / summary: Tips and the top 3 for each use | Comment choisir : {cat} / Conseils et le top 3 pour chaque usage | `arm.guideTitle`, new `arm.guideSum` | fold look of 4.12; `wtftd.wguide` kept |
| guide picks | `[data-aropen]` | 1 2 3 per use | | `arm.use.*` | now also clears the nation filter |
| search | `#arSearch` | Search a weapon… | Chercher une arme… | `arm.search` | kept (names, ids, carriers) |
| nation | `#arNat` | All nations | Toutes les nations | `arm.allNations` | kept |
| guidance | `#arGuid [data-arg]` + label | Guidance: All / IR / TV / … | Guidage : Tous / … | label `arm.col.type`; `cat.all`, `arm.g.*` | label added |
| count | `#arCount` | {n} weapons | {n} armes | `arm.count` | kept |
| jump note | new `#arJump` `.hint` | Nothing in {from}: showing {to}. | Rien dans {from} : affichage de {to}. | new `arm.jumped` | |
| best for | `#arUses [data-aruse]` | Best for: Dogfight, … | Idéal pour : … | `arm.bestFor`, `arm.use.*`, tooltips `arm.useh.*` | kept |
| score note | new `.hint` in `#arUses` | Score: 100 is the best of the whole category, whatever the filters. | Score : 100 est la meilleure de toute la catégorie, quels que soient les filtres. | new `arm.scoreHint` | only with a chip on |
| bombing panel | `#arBase` | Bombing a target, kinds, Arcade / Realistic-Simulator, BR of the battle, Respawns | Bombarder une cible, … | `arm.base.*` | kept; its long note in a `details.help` fold "How it works" (`settings.howto`, shared) |
| compare column | header `<th>` + `[data-arcmp]` checkbox | Compare | Comparer | `vp.compare` | header added (was blank) |
| name | new `button.mb-link[data-artoggle]` with chevron in `.ar-name` | weapon name | | - | opens the details, `aria-expanded` |
| sort headers | `<th class="sortable"><button data-arsort>` | column names | | `arm.col.*`, tooltips `arm.colh.*` | were clickable `th`, now buttons |
| last column | header + `[data-armod]` `btn-sm btn-ghost`, `edit` icon (was sliders) | My version / Make my version | Ma version / Créer ma version | new `arm.colMine`; `myw.modify` (text, foundation); tooltip `myw.modifyHint` (shared key, foundation 5.4) with `{where}` = `where('myweapons')` | |
| details: 3D | `[data-armodel]` | View in 3D | Voir en 3D | `model.view` | kept; always enabled, the dialog says when the game folder is missing (8.3) |
| details: carriers | `[data-arveh]` (tooltip `action.openInDrive`) | Carried by {n} vehicles | Emporté par {n} véhicules | `arm.carriedBy` | Open the vehicle (Test drive > Vehicle, preview) |
| details: show all | new `[data-arallcar]` `btn-sm btn-ghost` (was "+N" text) | Show {n} more | Afficher {n} de plus | `ch.more` | |
| tray | `#arTray` | chips + Clear + Compare ({n}) | … + Effacer + Comparer ({n}) | `compare.remove`, `compare.clear` (FR text), `compare.button` | kept; Compare is the tray's primary |

Empty states:
- data not built: `arm.noData` "Weapon data isn't built yet: update the game data in {where}." (`{where}` = `where('settings:source')`, "Settings > Game data") + [Open Settings] (`action.openSettings`, `data-open-settings="source"`: the shell's listener opens Settings on its Game data section, foundation 3.5).
- loading: `arm.loading`.
- no match: new `arm.none` "No weapon matches these filters." / "Aucune arme ne correspond à ces filtres." + [Clear filters] (resets search, nation, guidance, best for). Today it reuses `results.empty`, which says "No **vehicle** matches".

What changes and why (each one an inventory Confusing point of the weapons area):
- Two things were "Weapons": this page is now the **Weapon catalogue**, the sidebar filter is "Carries" (foundation 5.2).
- "Weapon details are hidden behind clicking a table row: nothing says the row opens": the name is a button with a chevron.
- "The compare checkbox column has no header": header "Compare".
- "Weapon search silently switches to another category; category chips keep the old search text": the jump is said in one line, and the chips' counts follow the search, so the chips show where the matches are.
- "The Score column … 100 = best of the whole category whatever the filters, not said": said under the chips when a chip is on.
- "Clicking a guide pick keeps the nation filter: the opened row can be invisible": the pick clears the nation too (`AR.nat = ''`, `#arNat` repainted by `renderWeapons`).
- "'Modify' … with sliders icon": "Make my version" with the `edit` icon; its tooltip `myw.modifyHint` (text in foundation 5.4) says where the version is used and where it goes (`{where}` = My library > My weapons). The column header "My version" explains why some rows have no button (tooltip: only weapons that go on a pylon).
- "'Carried by' shows 60 vehicles then '+N' that cannot be clicked": "Show {n} more" lists them all (`AR.allCarriers = id`).
- "Entering the Weapons page closes the open vehicle panel": foundation 6.1 removes the `closeDrawer()`.
- "The 'Bombing a target' panel … 40 values": kept (it is the game's own list); its long note is folded under "How it works".
- Sort headers become buttons, as in Best vehicles: keyboard users can sort.

Stays exactly as is: the AR state (category resets at app start, search, nation, guidance, use, sort), `wtftd.wcmp`, `wtftd.wbase`, `wtftd.wguide`, the lazy data load, `openWeapon(id)` (What changed's link), the CSS class names `.ar-*` (six other pages use them), the globals `km`, `kt`, `kg`, `arName`, `arFmt`, `arKey`, `AR` (What changed reads them).

Primary action: open a weapon. The tray's "Compare ({n})" is the only amber button, in its own region.

### 6.2 Weapon comparison (`#dlgWcmp`)

```
+--------------------------------------------------------------------------------+
| [sliders] Weapon comparison                                                [x] |
| |                 | [icon] R-73              | [icon] AIM-9L             |      |
| |                 | IR air-to-air  [flags]   | IR air-to-air  [flags]    |      |
| |                 | [Open] [Remove]          | [Open] [Remove]           |      |
| | Guidance        | IR, All-aspect           | IR, All-aspect            |      |
| | Max G (best)    | 32                       | 22                        |      |
| | Best for · Dogfight | 92                   | 71                        |      |
| | Vehicles        | 14                       | 31                        |      |
| | Community view  | ...                      | ...                       |      |
+--------------------------------------------------------------------------------+
```

| control | id / selector | EN | FR | key | note |
|---|---|---|---|---|---|
| title | head | Weapon comparison | Comparaison d'armes | `arm.compareTitle` (text changes) | matches "Vehicle comparison" |
| close | `[data-close]` X | Close | Fermer | `action.close` | kept (view dialog: no Cancel) |
| open | new `[data-arcmpopen]` `btn-sm btn-ghost` | Open | Ouvrir | `compare.open` | closes the dialog, `openWeapon(id)` |
| remove | `[data-arcmprm]` `btn-sm btn-ghost` with word (was x icon) | Remove | Retirer | `action.remove`; tooltip `compare.remove` | under 2 left, it closes (kept) |

Why: "The weapon comparison has no 'Open' button back to a weapon (the vehicle comparison does)" (Confusing). Both comparisons now have the same column head: picture/icon, name, kind, [Open] [Remove].

### 6.3 Weapon editor (`#dlgWeaponEdit`)

Entry from here ("Make my version"); the dialog itself is designed in My library > My weapons. Its Enter bug (submit through the header X) is fixed by foundation 3.3; its "fix the ones in red first" and "nothing changed" lines show in its foot (foundation 4.14).

---

## 7. What changed (`#view-changes`)

```
+--------------------------------------------------------------------------------------------------------+
| What changed                                                        [Copy for Discord] [Copy for Reddit] |
| Every number of the game that moved between two versions, compared on this PC at each data update.     |
| > How it works                                                                                          |
| VERSION [2.47.0.12 > 2.47.0.30 · 12/11/2026  v] [search Vehicle, weapon or map] [All nations v]         |
|   [All vehicle types v]  BR CHANGES IN [All|AB|RB|SB]  ( ) Only mine: favorites, setups, owned  [Clear filters] |
| Datamine's data: 2.48.0.3 (18/11/2026)  [Update] [Delete]                                               |
|   or: Compare your game with the community datamine's newest version ... [Compare with the datamine]   |
|       About 1 GB to download the first time.     <- size line, checked before it ships (7, 9.2)        |
| (i) notes: dev server ahead, went back, dev client, WTFTD read differently, All game files hint         |
| [New vehicles 3] [Removed vehicles 1] [Battle ratings 42 ^12 v30] [Performance 18] [Costs] [Ammunition] |
| [Loadouts and weapons] [Missiles, bombs, rockets, torpedoes] [Maps and scenarios] [All game files 1 204] |  <- sticky
| | Vehicle                 | AB              | RB              | SB              |                        |
| | [flag][img] Leopard 2A6 | 8.7 > 9.0 +0.3  | 8.7             | 8.7             |                        |
| [Show 200 more]                                                                                         |
+--------------------------------------------------------------------------------------------------------+
```

| control | id / selector | EN | FR | key | note |
|---|---|---|---|---|---|
| title | head | What changed | Ce qui a changé | `ch.title` | |
| purpose | head | Every number of the game that moved between two versions, compared on this PC at each data update. | Chaque chiffre du jeu qui a bougé entre deux versions, comparé sur ce PC à chaque mise à jour des données. | `ch.hint` (text changes) | the "official notes only list the key changes" part goes into the help fold |
| help fold | static `details.help` | How it works | Comment ça marche | `settings.howto`; body new `ch.how` | |
| copy buttons | `#chShare` (now `div.row.gap` in the head) `[data-share]` `btn-sm` | Copy for Discord / Copy for Reddit | Copier pour Discord / Copier pour Reddit | `ch.shareDiscord`, `ch.shareReddit`; tooltip `ch.shareHint` | were a `.seg` (looked like a toggle); hidden with `#chBar` |
| version | `#chPatch` + label | Version | Version | `ch.patch` "Game version" shown as label | options kept ("from → to · date", went back, dev client, no change compared) |
| search | `#chSearch` | Vehicle, weapon or map | Véhicule, arme ou carte | `ch.search` | kept |
| nation | `#chNation` | All nations | Toutes les nations | `arm.allNations` | kept |
| type | `#chCat` | All vehicle types | Tous les types de véhicules | `ch.allTypes` | kept |
| mode | `#chMode` + label | BR changes in: All / AB / RB / SB | Changements de BR en : Tous / AB / RB / SB | label new `ch.modeLabel`; tooltip `ch.brRows` (kept) | label was only a tooltip; a filter of values with "All", not the global Game mode (foundation 4.16) |
| mine | `#chMine` | Only mine: favorites, setups, owned | Seulement les miens : favoris, configurations, possédés | `ch.mine` (text changes) | |
| clear | new `#chClear` ghost `btn-sm` | Clear filters | Effacer les filtres | `action.clearFilters` | same reset as `chShowVehicle` without the search text |
| source line | `#chDev` (moved under `#chBar`) | hint + Compare with the datamine / Read my game too; built: "Datamine's data: {v} ({date})" + Update + Delete | … Comparer avec le datamine / Lire aussi mon jeu; … Mettre à jour + Supprimer | `ch.devHint`, `ch.devStart`, `ch.gameHint`, `ch.gameStart`, `ch.*Have`, `ch.devUpdate`; Delete `action.delete` (`ch.devRemove` left unused), armed `action.armDelete` | sizes said: new `ch.devSize`, `ch.gameSize` under the start button; Delete arms (two clicks): `armed('ch:dev', { render: chDev })`, drawn by `chDev` from `isArmed('ch:dev')` with `.btn-danger-solid` (foundation 4.15) |
| notes | `.ch-note` | (as today) | | `ch.devNote`, `ch.devBehind`, `ch.dmNewer`, `ch.back`, `ch.devClient`, `ch.schema`, `ch.filesHint` | kept |
| groups | `.ch-tabs [data-chtab]` choice chips, sticky | New vehicles … All game files, with counts, ▲ / ▼ on Battle ratings | | `ch.group.*` (test_patches) | kept; All game files stays last; `wtftd.changesTab` kept |
| rows | `.ch-rows` | per group tables | | `ch.*` | kept |
| more | `[data-chmore]` | Show {n} more | Afficher {n} de plus | `ch.more` | kept |
| links | vehicle (tooltip `action.openInDrive`), map, `[data-chweapon]` | names | | - | Open the vehicle (Test drive > Vehicle) / the map (through `mbFollow`, 1.3) / the weapon's row |

Folded and summaries: the help fold only. The source line is one line that always states its state (not built / building {n} % / built {v} ({date})), so it needs no fold.

Empty states (kept, one completed):
- no patch yet: `ch.empty` "Nothing to compare yet." + `ch.emptyHint` (the bar is hidden).
- loading: spinner + `ch.loading`.
- filters hide everything: `ch.none` "No change matches these filters." + [Clear filters].
- update changed nothing compared: `ch.nothing`.

What changes and why:
- "'Copy for Reddit / Copy for Discord' looks like a segmented toggle but runs an action": two buttons, in the head with the page's other actions (they copy what is shown, filters included).
- "The All / AB / RB / SB segment … its label is only a tooltip": visible label "BR changes in". It keeps "All": it is a filter of values, not the global Game mode (foundation 4.16).
- "'My favorites, saved and owned vehicles' mixes three sources": the label names the switch ("Only mine") and lists the three sources after it.
- "The #chDev line … can mean a large download (about 1 GB) or a 650 MB unpack, and only a long hint says so": the size sits next to the button, in its own line, and leaves `ch.devHint`. Before these strings ship, the builder checks both sizes against a real download and a real unpack; a size that cannot be checked is worded without a number (9.2). "Remove" of a built copy deletes data WTFTD rebuilds only by downloading again: "Delete", armed (foundation 4.15); the Settings copy of this button says the same (shell design, I558).
- "The badge counts unseen changed values and clears just by opening the page": kept on purpose (opening the page is seeing them); the count's tooltip `ch.unseenHint` "New values since you last opened What changed" says so, and the place dot shows it from other places.
- `ch.gameHint` said "the Data button at the top" (a position): "the Game data button".
- `chDev` redraws the line every 1.5 s while a copy is built; the armed state lives in `armed()`, so a redraw keeps it, and Delete only shows when nothing is building.

Stays exactly as is: `CH` state, `chLoad` at boot (feeds the preview's "Changed in" line), `chShowVehicle`, `openChangesView` (marks seen, hides the update banner's done message, loads weapons data through `openWeaponsView`), the sticky group chips and the scroll correction on `.content`, the share text builder (already strips long dashes), the dev build polling, `#chBar` hidden with no patches.

Primary action: choose the version to read. No amber button.

---

## 8. Shared tools

### 8.1 Vehicle comparison tray (`#compareTray`)

```
 +-- [img][flag] Leopard 2A6 x  [img][flag] T-80U x  [img][flag] M1A2 x   [Clear] [Compare (3)] --+
```

| control | selector | EN | FR | key |
|---|---|---|---|---|
| chip remove | `[data-ctrm]` (chip x, foundation 4.4 case 5) | Remove from comparison | Retirer de la comparaison | `compare.remove` |
| clear | `[data-ctact=clear]` ghost | Clear | Effacer | `compare.clear` (FR text changes from "Vider", vocabulary 5.1) |
| open | `[data-ctact=open]` primary, disabled under 2 | Compare ({n}) | Comparer ({n}) | `compare.button` |

Where it shows: wherever the Compare toggle shows, so a vehicle added is never "gone":
- Test drive > Vehicle and My library > My setups (pages with the sidebar), as today.
- Test drive > Prepare (new), above the Prepare foot, by the foundation's rule (6.1 item 4): `body.no-sidebar .layout.drawer-page #compareTray { display: flex; left: 18px; bottom: calc(var(--foot-h) + 12px); max-width: 284px }`. The id is in the selector because today's hiding rule `body.no-sidebar .sidebar, body.no-sidebar #compareTray { display: none }` holds one; `--foot-h` is the foundation's (4.3). No JS. (Confusing: "The vehicle compare tray disappears on every page except Vehicles and My vehicles".)
- The "{v} added to the comparison" toast (`compare.added`, Test drive steps 1-2 design 1.7) shows only where the tray is really hidden (`$('#compareTray').offsetParent === null`), so Prepare never shows it.
- `pick-on` raising goes with the pickbar (foundation 6.1). `.layout.drawer-open` width cap kept.

### 8.2 Vehicle comparison dialog (`#dlgCompare`)

```
+------------------------------------------------------------------------------------------+
| [sliders] Vehicle comparison                                                         [x] |
| UPGRADES [Stock|All upgrades]   GAME MODE [AB|RB|SB]                                     |
| Leopard 2A6 against T-80U, from Best vehicles: your comparison list stays as it was.     |  <- only for that pair
| | a bar marks the rows where the vehicles differ, the best value is highlighted          |
| |              | [picture]              | [picture]              | [picture]          |    |
| |              | [flag] Leopard 2A6     | [flag] T-80U           | [flag] M1A2        |    |
| |              | Tank · Rank VII        | Tank · Rank VII        | ...                |    |
| |              | [Open] [Remove]        | [Open] [Remove]        | [Open] [Remove]    |    |
| | BATTLE RATING                                                                     |    |
| | PERFORMANCE   (incl. measured flight-test rows)                                   |    |
| | ... Flight model, Firepower, Protection, Optics, Radar, Warning and countermeasures,   |
| |     Avionics, Crew, ECONOMY (Repair cost · RB, ...)                                    |
+------------------------------------------------------------------------------------------+
```

| control | selector | EN | FR | key | note |
|---|---|---|---|---|---|
| title | head | Vehicle comparison | Comparaison de véhicules | `compare.title` | sliders icon kept in dialog titles (foundation 4.4) |
| upgrades | `upgSwitchHTML` `[data-upgset]` | Upgrades: Stock / All upgrades | Améliorations : Série / Tout amélioré | `upg.*`, tooltip `upg.everywhere` (shared) | shown only when a vehicle has stock values (kept) |
| game mode | new `.seg [data-cmpmode]` + label | Game mode: AB / RB / SB | Mode de jeu : AB / RB / SB | `filters.gameMode`, `filters.mode.*`; tooltip `filters.gameModeHint` (shared, every instance of the global mode) | bound to the global `S.f.brMode` (foundation 4.16) |
| pair line | new `.hint`, only when `S.cmpTemp` | {a} against {b}, from Best vehicles: your comparison list stays as it was. | {a} contre {b}, depuis Meilleurs véhicules : votre liste de comparaison reste telle quelle. | new `compare.temp` | |
| legend | `.cmp-legend` | A bar marks the rows where the vehicles differ, the best value is highlighted. | idem | `compare.legend` | kept |
| open | `[data-ctopen]` `btn-sm btn-ghost` | Open | Ouvrir | `compare.open`; tooltip `action.openInDrive` | kept (test_best_duel reads it); the short word stays inside the dialog (foundation 2.5) |
| remove | `[data-ctrm]` `btn-sm btn-ghost` with word (was x icon) | Remove | Retirer | `action.remove`; tooltip `compare.remove` | kept behaviour: tray list, or only the temporary pair |
| sections, rows, highlight | `table.cmp` | `compare.sec.*`, `compare.*`, `stat.*` | | | kept, `CMP_SECTIONS` line kept (test_compare) |

Code: in `renderCompareTable`, the top line becomes `${upg}${modeSegHTML}${pairLine}`; in `bindCompare`'s `onClick`: `else if (b.dataset.cmpmode) { setFilter({ brMode: +b.dataset.cmpmode }); renderCompareTable(); }`. No top-level code added to `compare.js` (node tests load it alone).

Why:
- "Comparison economy rows follow the sidebar's AB/RB/SB switch, but the dialog has no mode control and the sidebar is not visible when it is open from Best vehicles" (Confusing, weapons + compare coupling). The dialog now holds the same global switch, labelled and said to apply everywhere (foundation 4.16).
- "The Stock / All upgrades switch in the comparison is a global setting": now said.
- A pair from Best vehicles looked like the user's list: one line says it is not.
- The column x is now a word, the same head as the weapon comparison.

### 8.3 3D viewer (`#dlgModel`)

```
+---------------------------------------------------------------------------------+
| [cube] Leopard 2A6                     12 345 triangles · Textures 8/8      [x] |
|                                                                                 |
|                              (canvas #mdCanvas)                                 |
|                                                                                 |
| COVERAGE [Radar AN/APG-63 - 80 km] [RWR] [MAW]  (swatches)  Ranges not to scale |  <- #mdBar, vehicles
| POSITION [Stowed|Deployed|In its container]   PARTS [Body][Engine][Fins][Caps]  |  <- #mdBar, weapons
| Drag to turn · wheel to zoom. Read from your own game files.     [Reset view]   |  <- foot
+---------------------------------------------------------------------------------+
```

| control | selector | EN | FR | key | note |
|---|---|---|---|---|---|
| title, info | `#mdTitle`, `#mdInfo` | name; Reading the model from your game... / {n} triangles · Textures {n}/{total} / This model can't be read from your game files. | | `model.loading`, `model.stats`, `model.textures`, `model.none` | kept |
| close | X `[data-close]` | Close | Fermer | `action.close` | kept |
| coverage | `#mdBar` sensor rows, now toggle buttons with `aria-pressed` + group label | Coverage | Couverture | new `model.coverage`; `model.antennaLimits`, `model.notToScale`, `compare.searchRadar`, … | toggle look of 4.4 |
| position | `#mdBar` seg + label | Position: Stowed / Deployed / In its container | Position : Replié / Déployé / Dans son conteneur | `model.position`, `model.stowed`, `model.deployed`, `model.container` | kept |
| parts | `#mdBar` toggles + label | Parts | Pièces | `model.parts`, `model.part.*` | kept |
| hint | foot left, muted | Drag to turn · wheel to zoom. Read from your own game files. | Glissez pour tourner · molette pour zoomer. Lu dans les fichiers de votre jeu. | `model.hint` | moved into the foot |
| reset | new `#mdReset` ghost `btn-sm`, foot right | Reset view | Réinitialiser la vue | new `model.reset` | angle, zoom and auto-spin back |

No game folder (`!S.status.gameDir`): `openModel` puts the shell's `noGameHTML()` (foundation 3.5: "War Thunder wasn't found on this PC." + [Set War Thunder's folder]) in place of the canvas and returns before fetching. Every entry stays enabled and opens the dialog, the Test drive preview's 3D tile included (`model.needGame` goes, foundation 3.5).

Why:
- "The 3D view button is always shown but works only when the game is installed locally; otherwise the dialog says the model can't be read": with no folder set, it says so and offers to set the folder.
- "Auto-spin stops at the first drag and never comes back; there is no reset view": Reset view (`Object.assign(MD, { yaw: 0.7, pitch: 0.3, dist: MD.mesh.radius * 2.2, spin: true })`).
- "The sensor toggles are the sensor names (not obviously buttons)": pressed look and a "Coverage" label.

Code: `#mdReset` is bound with `$('#mdReset').onclick = mdResetView` inside `openModel` (a property, CSP-safe, idempotent), not at script load: `model3d.js` is loaded alone by node tests and must not gain top-level DOM code. `#dlgModel #mdCanvas #mdTitle #mdInfo #mdBar` stay before the script (queried at load). Script order lzdecode < model3d < map3d and compare before model3d kept. Entries: Test drive preview "3D" and Prepare hero, Weapon catalogue details "View in 3D", Mods > Skins "View in 3D", the preview's skin block; Mods' background pictures (`mdCapture`) untouched.

---

## 9. Words

### 9.1 Changed texts (key kept)

| key | EN | FR |
|---|---|---|
| `nav.weapons`, `arm.title` | Weapon catalogue | Catalogue d'armes |
| `arm.hint` | Every missile, bomb, rocket and torpedo of the game: stats, best uses, comparison and carriers. | Tous les missiles, bombes, roquettes et torpilles du jeu : stats, meilleurs usages, comparaison et porteurs. |
| `arm.compareTitle` | Weapon comparison | Comparaison d'armes |
| `arm.noData` | Weapon data isn't built yet: update the game data in {where}. (`{where}` = `where('settings:source')`, the shell's 11.4: "Settings > Game data") | Les données d'armement ne sont pas encore générées : mettez à jour les données du jeu dans {where}. |
| `arm.nukeCustom` | No aircraft carries it in game: put it on any pylon in {where} > Loadout > Custom pylons. | Aucun avion ne l'emporte en jeu : montez-la sur n'importe quel pylône dans {where} > Armement > Pylônes personnalisés. |
| `arm.colh.need` | How many of these destroy the target chosen in Bombing a target, all landing in its zone | Combien de ces armes détruisent la cible choisie dans Bombarder une cible, toutes tombant dans sa zone |
| `myw.modify` | Make my version | Créer ma version |
| `hg.hint` | What you own in the game, your lineups and your research plan. It stays on this PC. | Ce que vous possédez en jeu, vos compositions et votre plan de recherche. Tout reste sur ce PC. |
| `hg.tableHint` | The game doesn't tell WTFTD what you own: mark it here. A cell marks that rank of that nation, a full cell removes it; Total and All nations do the whole line. | Le jeu ne dit pas à WTFTD ce que vous possédez : marquez-le ici. Une case marque ce rang de cette nation, une case pleine le retire ; Total et Toutes les nations font toute la ligne. |
| `hg.see` | Show them in {place} (`{place}` = `t('place.drive')`) | Les afficher dans {place} |
| `hg.played` | You played these: mark them as owned? | Vous avez joué ceux-ci : les marquer comme possédés ? |
| `hg.stockSum` | (EN kept) | Série : {v} |
| `hg.newName` | Name (optional) | Nom (facultatif) |
| `hg.planning` | Include vehicles you don't own | Inclure les véhicules que vous ne possédez pas |
| `hg.noLineupHint` | Name it in New lineup, choose its nation and press Create, then add vehicles you own. | Nommez-la dans Nouvelle composition, choisissez sa nation et cliquez sur Créer, puis ajoutez des véhicules que vous possédez. |
| `hg.noVehicle` | No vehicle in this lineup yet: choose one in Add a vehicle. | Aucun véhicule dans cette composition : choisissez-en un dans Ajouter un véhicule. |
| `hg.noGoalHint` | (EN kept) | Ajoutez le véhicule que vous voulez : le plan compte ce qu'il reste à rechercher, sans ce que vous possédez. |
| `hg.goalAdded` | (EN kept) | {v} ajouté à votre plan de recherche |
| `hg.hostNotOwned` | the shell's text (its 13.3, shown under a Settings host vehicle, with `{where}` = `where('hangar')`) | idem, "vous" |
| `mb.offline` | Include test drives and missions | Inclure les test drives et missions |
| `mb.autosave` | In the game, turn on Options > Replays and Spectator Mode > Autosave Replays: each battle is then saved and listed here. | Dans le jeu, activez Options > Replays et Mode Spectateur > Enregistrement automatique des replays : chaque bataille est alors enregistrée et listée ici. |
| `mb.tkHint` | "… so it takes {where} on and Autosave Replays …" (rest kept) | idem with {where} |
| `bv.hint` | Vehicles ranked for a play style by the duels they win against what they meet at their BR. | Les véhicules classés pour un style de jeu selon les duels gagnés contre ce qu'ils rencontrent à leur BR. |
| `ch.hint` | Every number of the game that moved between two versions, compared on this PC at each data update. | Chaque chiffre du jeu qui a bougé entre deux versions, comparé sur ce PC à chaque mise à jour des données. |
| `ch.mine` | Only mine: favorites, setups, owned | Seulement les miens : favoris, configurations, possédés |
| `ch.devHint` | Compare your game with the community datamine's newest version: the dev server's while one is open, else the live game's, sometimes a patch ahead or behind yours. WTFTD downloads it and builds it apart, in a few minutes. Your game data stays as it is. (the size leaves for `ch.devSize`) | Comparez votre jeu avec la version la plus récente du datamine communautaire : celle du serveur de dev quand il est ouvert, sinon celle du jeu live, parfois un patch en avance ou en retard sur le vôtre. WTFTD la télécharge et la construit à part, en quelques minutes. Vos données du jeu ne changent pas. |
| `ch.gameHint` | Keep your installed game's data too: switch to it with the Game data button, or compare it with the datamine's here. WTFTD reads your game's files apart, in a few minutes. | Gardez aussi les données de votre jeu installé : basculez dessus avec le bouton Données du jeu, ou comparez-les ici avec celles du datamine. WTFTD lit les fichiers de votre jeu à part, en quelques minutes. |
| `compare.clear` | (EN kept) | Effacer |

No longer read by this place's files (they stay in the locales, foundation 5.3; `fl.open` and `mb.noGame` are also read today by flight.js and mods.js, whose designs replace them the same way): `hg.test` and `fl.open` (replaced by `action.generate` and `action.openInDrive`), `hg.undo` (`action.undo`), `ch.devRemove` (`action.delete`), `mb.noGame` (`noGameHTML()`).

### 9.2 New keys

| key | EN | FR |
|---|---|---|
| `hg.newLineup` | New lineup | Nouvelle composition |
| `hg.ignored` | {n} vehicle(s) set aside as not yours. | {n} véhicule(s) mis de côté comme pas à vous. |
| `hg.unignore` | Show them again | Les afficher à nouveau |
| `hg.notMineDone` | {v} set aside: not yours | {v} mis de côté : pas à vous |
| `hg.goalAddBtn` | Add to the plan | Ajouter au plan |
| `hg.goalPick` | Choose a vehicle from the list. | Choisissez un véhicule dans la liste. |
| `hg.goalRemoved` | {v} removed from the plan | {v} retiré du plan |
| `hg.modeLabel` | Mode of this lineup | Mode de cette composition |
| `mb.player` | Your name in your latest replay | Votre nom dans votre dernier replay |
| `mb.tkMac` | Needs {where}, which runs on Windows and Linux. | Demande {where}, qui fonctionne sous Windows et Linux. |
| `bv.modeLabel` | Mode for this ranking | Mode de ce classement |
| `bv.styleLabel` | Play style | Style de jeu |
| `bv.how` | Score goes from 0 to 100: the duels a vehicle wins against everything it can meet within 1.0 BR, plus the mission part for some styles. Wins / even / losses counts those duels. Strongest / weakest names the stat that wins or loses it the most duels. Open a row to see each opponent and why. | Le score va de 0 à 100 : les duels qu'un véhicule gagne contre tout ce qu'il peut rencontrer à 1,0 BR près, plus la part mission pour certains styles. Victoires / égalités / défaites compte ces duels. Point fort / point faible nomme la stat qui lui fait gagner ou perdre le plus de duels. Ouvrez une ligne pour voir chaque adversaire et pourquoi. |
| `arm.guideSum` | Tips and the top 3 for each use | Conseils et le top 3 pour chaque usage |
| `arm.jumped` | Nothing in {from}: showing {to}. | Rien dans {from} : affichage de {to}. |
| `arm.scoreHint` | Score: 100 is the best of the whole category, whatever the filters. | Score : 100 est la meilleure de toute la catégorie, quels que soient les filtres. |
| `arm.colMine` | My version | Ma version |
| `arm.none` | No weapon matches these filters. | Aucune arme ne correspond à ces filtres. |
| `ch.how` | The official notes list only the key changes: this page lists every value WTFTD reads that moved, compared on this PC each time the game data is updated. Pick a version, then a group. | Les notes officielles ne listent que l'essentiel : cette page liste chaque valeur lue par WTFTD qui a bougé, comparée sur ce PC à chaque mise à jour des données du jeu. Choisissez une version, puis un groupe. |
| `ch.modeLabel` | BR changes in | Changements de BR en |
| `ch.devSize` | About 1 GB to download the first time. | Environ 1 Go à télécharger la première fois. |
| `ch.gameSize` | About 650 MB unpacked from your game. | Environ 650 Mo extraits de votre jeu. |
| `ch.unseenHint` | New values since you last opened What changed | Nouvelles valeurs depuis votre dernière visite de Ce qui a changé |
| `compare.temp` | {a} against {b}, from Best vehicles: your comparison list stays as it was. | {a} contre {b}, depuis Meilleurs véhicules : votre liste de comparaison reste telle quelle. |
| `model.reset` | Reset view | Réinitialiser la vue |
| `model.coverage` | Coverage | Couverture |

`ch.devSize` and `ch.gameSize`: the two numbers come from today's hints; the builder checks them against a real first download and a real unpack before the strings ship. A number that cannot be checked is left out: "A large download the first time." / "Un gros téléchargement la première fois." and "Unpacked from your game: it takes a lot of disk space." / "Extrait de votre jeu : cela prend beaucoup de place sur le disque."

Shared keys used (foundation 5.4, none redefined here): `action.close`, `action.delete`, `action.armDelete`, `action.deleted`, `action.undo`, `action.remove`, `action.clearFilters`, `action.generate`, `action.launch`, `action.openTab`, `action.openInDrive`, `action.openSettings`, `action.setGameDir`, `game.notFound` (the last two through `noGameHTML()`), `settings.howto` (every help fold summary), `filters.gameMode`, `filters.gameModeHint`, `upg.everywhere`, `myw.modifyHint`. Frame keys: `place.game`, `place.drive` (in `hg.see`), `vp.compare`. Existing keys reused: `filters.type`, `filters.br`, `filters.rank`, `filters.nations`, `filters.mode.*`, `upg.label`, `upg.stock`, `upg.full`, `arm.col.type` "Guidance", `path.count`, `hg.tab.plan` and `nav.hangar` (as `{name}` of `action.openTab`).

All new and changed keys go into the 11 locales with the same `{placeholders}` and no long dash (`compare.temp` is a `compare.*` key: test_compare checks every locale).

### 9.3 French "vous" pass for this place

A regex over `fr.json` finds about 48 strings of these key groups written with "tu / ton / ta / tes" or an imperative in "tu": `hg.hint`, `hg.goalAdded`, `hg.played`, `hg.tableHint`, `hg.noLineupHint`, `hg.noGoalHint`, `hg.hostNotOwned`, `ch.devOption`, `ch.dmOption`, `ch.dmNewer`, `ch.devNote`, `ch.devBehind`, `ch.devHint`, `ch.devClient`, `ch.devIsGame`, `ch.gameHave`, `ch.gameHint`, `ch.gameBuilding`, `bv.hint`, `bv.gate.refuse`, several `bv.styleh.*`, `arm.noData`, `arm.nukeCustom`, `arm.colh.ob`, `arm.fh.iw`, several `arm.guide.*` and `arm.note.*`. Each is rewritten to "vous" (e.g. `ch.devOption` "Serveur de dev {dev} ↔ votre jeu {live} · {date}"). The test_best_page language checks on `bv.styleh.*` (they must contain "8,7", the gate names, stat names) are kept by changing pronouns only.

### 9.4 Texts that named places or positions (inventory I594, this place's share)

`hg.see` (Vehicles), `hg.noLineupHint` (above), `hg.noVehicle`, `arm.noData` (→ path), `arm.nukeCustom` (Loadout →), `arm.colh.need` (above), `myw.modifyHint` (My weapons; shared key, text in foundation 5.4), `mb.tkHint` (My overlay), `mb.autosave` (→ path), `ch.gameHint` (at the top). All above, with `{where}` where a WTFTD place is named (`hg.see` takes `{place}`, the place's name only).

---

## 10. Deviation from the foundation (and why)

1. **New lineup sits in the Lineups toolbar**, not in the page head (foundation 3.1 names "New lineup" as a head action): it only makes sense on the Lineups view, and the head is shared by the three views.

Settled by the lead, no longer deviations: page-own modes with their own words (foundation 4.16), choice chips for lists of more than 5 options, My hangar's six categories included (4.6, 4.7), What changed's groups as choice chips under its toolbar (3.1, 4.6).

---

## 11. Inventory Confusing points of this place, one by one

| # | Inventory point (area) | Fix | Section |
|---|---|---|---|
| 1 | My hangar, Best vehicles, What changed under Vehicles; My battles under In flight; Weapons its own menu (library-game, shell, in-battle) | one place, My game, five tabs | 1 |
| 2 | Account button: unlabelled name, appears only with replays, only other way to My battles (shell, library-game) | status pill with tooltip in My battles' head; the tab is the way in | 4 |
| 3 | My battles filters reset on every reload | kept in `wtftd.battles` | 4 |
| 4 | Test drives and missions hidden behind a switch | "Include test drives and missions"; still off by default | 4 |
| 5 | One click on a cell marks a whole rank, Undo 4 s | help line kept visible, Undo 10 s | 3.2 |
| 6 | "Not mine" hides for good, nothing undoes it | Undo toast + "Show them again" line | 3.2 |
| 7 | Owned mark on cards is a small check with a tooltip | Test drive's (labelled Owned toggle in the preview, foundation 4.4); My hangar's tables unchanged | 1.2 |
| 8 | New lineup takes mode and nation from the hidden sidebar | defaults from the current lineup; mode seg labelled "Mode of this lineup" | 3.3 |
| 9 | Lineup delete is an unconfirmed trash icon | "Delete" with Undo | 3.3 |
| 10 | Research plan: typed text ignored unless the exact entry | `hgGoalFind` + Add button + error line | 3.4 |
| 11 | Research plan ▲▼ text glyphs | chevron icons with Move up / Move down tooltips | 3.4 |
| 12 | "Research plan" toast action doesn't become the remembered tab | "Open Research plan" (`action.openTab`), stores `hangarTab` | 3.4 |
| 13 | Best vehicles dense: W / E / L, strongest / weakest, score only in tooltips | "How it works" fold, labelled bar groups | 5 |
| 14 | Best vehicles: Stock / All upgrades also changes the panel and compare | label + `upg.everywhere` tooltip | 5, 8.2 |
| 15 | Best vehicles: a row opens by clicking the name | chevron + `aria-expanded` | 5 |
| 16 | What changed: Copy buttons look like a toggle | two buttons in the head | 7 |
| 17 | What changed: mode segment label only a tooltip | visible label "BR changes in" | 7 |
| 18 | What changed: "My favorites, saved and owned vehicles" mixes sources | "Only mine: favorites, setups, owned" | 7 |
| 19 | What changed: #chDev means 1 GB / 650 MB, said only in a long hint | size next to the button (checked, or worded without a number); Delete armed | 7 |
| 20 | What changed: badge clears just by opening | kept (seen = opened), tooltip says it; place dot | 7 |
| 21 | Two "Weapons" (catalogue vs filter) (weapons) | Weapon catalogue / Carries | 6.1 |
| 22 | Weapon details hidden behind a row click | name button with chevron | 6.1 |
| 23 | Compare checkbox column has no header | "Compare" header | 6.1 |
| 24 | Vehicle "Add to comparison" is an icon-only sliders, sliders means 5 things | foundation 4.4 (labelled Compare toggle; Make my version gets `edit`); here: opponent and column buttons with words | 5, 6.1, 8 |
| 25 | Vehicle tray disappears outside Vehicles and My vehicles | also on Test drive > Prepare, where the Compare toggle is | 8.1 |
| 26 | Comparison economy rows follow the hidden sidebar mode | the global Game mode seg in the dialog, `filters.gameModeHint` tooltip | 8.2 |
| 27 | Weapon search silently jumps category; chips keep the search | jump note; chip counts follow the search | 6.1 |
| 28 | Bombing a target panel only for 4 categories, 40 BR values | kept (game data), long note folded | 6.1 |
| 29 | Score 100 = best of the whole category, unsaid | score note | 6.1 |
| 30 | Guide pick keeps the nation filter, row can be invisible | pick clears the nation | 6.1 |
| 31 | Modify shown with CDK off, absent on ATGMs and SAMs, unexplained | "Make my version" + tooltip saying where it is used; "My version" header tooltip | 6.1 |
| 32 | Weapon comparison has no Open | Open per column | 6.2 |
| 33 | Entering Weapons closes the vehicle panel | `closeDrawer()` removed (foundation 6.1) | 6.1 |
| 34 | Carried by: 60 then a "+N" that can't be clicked | "Show {n} more" | 6.1 |
| 35 | 3D button always shown, works only with the game installed; no reset; spin never resumes | the shell's no-game block in the dialog, every entry enabled; Reset view | 8.3 |
| 36 | Sensor toggles and weapon controls appear only for some models, sensor toggles not obviously buttons | labelled groups, toggle look | 8.3 |
| 37 | "No vehicle matches these filters." shown on the weapons table (found while designing) | `arm.none` "No weapon matches these filters." | 6.1 |
| 38 | Teamkilled by can never fill on macOS (found while designing) | `mb.tkMac` hint | 4 |
| 39 | "Open this vehicle" no longer says that it leaves the place (found by the review, issue 26) | "Open in Test drive" on Best vehicles; `action.openInDrive` tooltip on every vehicle link | 1.3, 5 |

Points of these areas that belong to other places (Owned check on cards, weapon picker's apply-at-once, My weapons delete and editor, sidebar "Choose weapons…") are left to Test drive and My library.

---

## 12. Implementation

### 12.1 Moved or kept, by id

| what | today | D | read by |
|---|---|---|---|
| tabs `.subtab[data-view=hangar\|history\|best\|weapons\|changes]` | Vehicles, In flight and Weapons groups | the `data-place="game"` group, same attributes and count spans | menuPages, showView, test_best_page, test_places |
| `#hangarCount`, `#changeCount` | sub-tabs | same buttons (`#changeCount` gets class `new`) | hgMarks, chUnseen |
| `#btnAccount`, `#accountName` | top bar `button` | `#view-history .page-head` as `span.pill` | mbLoad (writes), bindHistory (its click listener removed) |
| `#hgTabs`, `#hgBody` | `#view-hangar` | same | bindHangar, hgRender |
| `#mbBar` + children, `#mbBody` | `#view-history` | same; `#mbClear` added in `#mbBar`; help fold added in the head | bindHistory, mbRender |
| `#bvBar`, `#bvBody` | `#view-best` | same; help fold added in the head | best.js, test_best_page, test_best_duel |
| `#arCats #arGuide #arSearch #arNat #arGuid #arCount #arUses #arBase #arTable #arTray` | `#view-weapons` | same; `#arJump` added after `.ar-bar` | weapons.js, changes.js |
| `#chDev`, `#chBar` + children, `#chBody` | `#view-changes` | `#chShare` moves into the page head (same id and `data-share` buttons); `#chDev` moves after `#chBar`; `#chClear` added in `#chBar` | changes.js |
| `#compareTray` | `.layout` child | same | compare.js |
| `#dlgCompare`, `#cmpTable`, `#dlgWcmp`, `#wcmpTable` | dialogs | same | compare.js, weapons.js, test_best_duel |
| `#dlgModel #mdCanvas #mdTitle #mdInfo #mdBar` | dialog | same, before the script; `.md-hint` and new `#mdReset` in a `.modal-foot` | model3d.js (at load) |
| storage | `wtftd.hangarTab`, `bv`, `upg`, `compare`, `wcmp`, `wbase`, `wguide`, `changesSeen`, `changesTab`, `filters.brMode`, `startView` | unchanged; one new key `wtftd.battles` | |
| user files | `user/hangar.json` | unchanged shape `{owned, ignored, goals, lineups}` | server |

### 12.2 Code changes per file (small, local)

- `index.html`: tab buttons moved into the game group (foundation step 3); `#btnAccount` moved and turned into a span; help folds in three heads (`details.help`, CSP-safe, no JS); `#chShare` buttons in the head, `#chDev` after `#chBar`, `#chClear`, `#mbClear`, `#arJump`; `#dlgModel` foot. Labels as `<span data-i18n>` leaves (i18n.js replaces textContent).
- `app.css`: `.hg-tabs` inline (scoped to `#hgTabs`); `.ar-table th.sortable button` (copy of the `.bv-table` rule); chevron rotation for `[aria-expanded="true"]`; labels in `.fl-bar` (`.ar-lbl` reuse). The compare tray rule on Prepare is the foundation's (6.1 item 4, step 5), not this place's.
- `hangar.js`: `#hgCats` as choice chips (`chipbtn`, `aria-pressed`, same `data-hgcat`); `hgTestDrive(id, btn)` (3.6); new lineup defaults; `hg.modeLabel` on the lineup's seg; Delete / Remove / goal Remove with words, toasts `action.deleted` / `hg.goalRemoved` with `action.undo` (keep `hgSet` untouched, it is asserted); `hgGoalFind` + Add button + error line; "Not mine" Undo and "Show them again"; `hgAddGoal` toast action `action.openTab` that stores the tab, without `ms: 3000`; row buttons `action.generate` with the `file` icon; `hgRange` and the "Can meet" tile use " - ".
- `history.js`: `mbFollow`'s map branch becomes `goStep('maps').then(() => openMapDialog(level))` (vehicle branch kept); `mbVehicle` links get `title` = `t('action.openInDrive')`; filters read from and written to `store('battles')`; `#mbClear`; `mb.limits` out of `mbRender` into the head's help fold; mac note on Teamkilled by; drop the `#btnAccount` click listener; `noGameHTML()` in place of `mb.noGame`.
- `best.js`: labels in `bvBarHTML` (`bv.modeLabel` on the mode seg); chevron in the `bv-name` button; `data-bvclear`; `[data-bvcmp]` as a worded `btn-sm`; details buttons secondary, `[data-bvopen]` labelled `action.openInDrive`, `[data-bvtest]` labelled `action.generate` with `file`; `hgTestDrive(d.bvtest, b)`; empty-state buttons (`action.openTab` for My hangar).
- `weapons.js`: sort `th` with a button; name toggle `data-artoggle`; Compare header; "My version" column with `myw.modifyHint` and `where('myweapons')`; chip counts with the search; `#arJump`; guide pick clears `AR.nat`; carriers "Show {n} more" (`AR.allCarriers`) and their `action.openInDrive` tooltip; `#arBase`'s long note in a `details.help` with `settings.howto`; `arm.noData` empty state's button `action.openSettings` with `data-open-settings="source"`; weapon comparison Open (`data-arcmpopen` handled by the existing `trayClick` on `#dlgWcmp`); `arm.none` empty state with Clear filters.
- `changes.js`: `ch.modeLabel` on `#chMode`; `chReset()` taken out of `chShowVehicle` and used by `#chClear`; `#chShare` hidden with `#chBar`; size line in `chDev()`; the built copy's Delete (`action.delete`) goes through `armed('ch:dev', { render: chDev })`: the click handler calls `api('dev-remove')` only when `armed()` returns true, and `chDev` draws `action.armDelete` with `.btn-danger-solid` while `isArmed('ch:dev')`.
- `compare.js`: column head buttons with words, Open's tooltip `action.openInDrive`; mode seg (label `filters.gameMode`, tooltip `filters.gameModeHint`) and pair line in `renderCompareTable`; one `cmpmode` branch in `bindCompare`. `CMP_SECTIONS`, `data-ctopen`, `data-ctrm`, cell markup unchanged. The `compare.added` toast in `toggleCompare` is the Test drive designer's change in the same file (8.1).
- `stats.js`: `upgSwitchHTML` gets its visible label and the shared `upg.everywhere` tooltip (shared with the preview and Prepare). No new top-level code.
- `model3d.js`: `mdResetView`, labelled `#mdBar` groups with `aria-pressed`, `noGameHTML()` in `openModel`, `#mdReset` bound inside `openModel`.
- `app.js`: nothing of its own for this place (showView's head, `goStep`, `closeDrawer` removal, the account move and the one-click created toast are foundation steps).

### 12.3 Tests

Change:
- `tests/test_best_page.py` Wiring: as foundation 6.6 (PLACES regex, `data-view="best"` inside the `data-place="game"` group). Every other assertion holds: best.js keeps `showView('vehicles')` and `openVehicle` for Open, `hgTestDrive` is still called with the vehicle id first, the pinned markup and CSS of section 5 are kept.
- `tests/test_best_duel.py`: no change for the "no value" glyph (it stays, foundation 5.3).
- `tests/test_compare.py`: no code change; the new `compare.temp` must be in all 11 locales or it fails (wanted).

Add (lazy rule: new branches get one small check):
- `tests/test_hangar.py`: `hgGoalFind` in node with the file's existing stubs plus `S.vehicles`, `I18N.unit`, `nationName`, `ROMAN`, `t`: exact datalist entry, unique short name in other case, ambiguous name returns null, unknown returns null.
- `tests/test_best_duel.py` (it already drives `#dlgCompare` clicks): a `cmpmode` click calls `setFilter({ brMode })` and redraws the table.
- `tests/test_places.py` (foundation): the five My game pages in the game group; `place.game`, `nav.*` and this file's new keys in all locales, no long dash; no `showView('maps')` left in `history.js` (item 2); none of the superseded hooks (`filters.modeEverywhere` and the others of item 3) used by this place's files.

Unchanged and expected green: test_hangar `lineupRating`, test_patches (`ch.group.*`), test_replays, test_models, test_mods (model3d loaded alone: no top-level code added), test_safety (no inline handlers: every new control is bound by id or delegated `data-*`).

### 12.4 Order of work (inside the foundation's 6.7)

1. Foundation step 3 (router and bars): the five tabs move into the game group, the account pill moves (with the `history.js` listener line). My game works as today in its new place.
2. My game pass A, no new words: chevrons and button sort headers, `#hgCats` chips, labels on existing keys, comparison mode seg, `hgTestDrive` staying on the page, guide pick nation reset, chip counts, carriers "show more", Best vehicles and weapons button classes, `noGameHTML()` in My battles and the 3D viewer (once the shell has it). Tests green.
3. With foundation step 5 (`goStep` lands there, with the tray on Prepare): `mbFollow`'s map branch through `goStep('maps')`.
4. Foundation step 7 (words): sections 9.1-9.4 in the 11 locales, help folds, new hint lines, page-own mode labels.
5. Foundation step 8 (destructive and icons): Undo for lineup, goal, Not mine, 10 s marks; armed Delete on the data copy through `armed()`; worded Remove / Delete; icons `file`, `edit`, chevrons.

Each step ships alone; a stop between steps leaves a working app.

---

## 13. What stays exactly as is (summary)

Data and storage of every page; the ranking engine and its tests; the owned marks' spread; the What changed computations, its group list with All game files last, the share text; the weapon catalogue's data, columns, scores and bombing maths; the comparison's sections, rows and highlighting, its temporary pair from Best vehicles, its measured rows; the 3D viewer's loading, textures, coverage maths, weapon variants and cleanup; every cross-page link and the functions behind them (`mbFollow`, `openWeapon`, `chShowVehicle`, `openCompare`, `openModel`; only `mbFollow`'s map branch now goes through `goStep`); the "no value" table glyph; the start page after a reload; Escape closing dialogs natively.

---

## 14. Open questions

Answered by the lead (`decisions.md`), applied in this file:

1. Page-own modes: they stay, with their own words "Mode for this ranking", "Mode of this lineup", "BR changes in"; only the global control is "Game mode" (foundation 4.16; 3.3, 5, 7, 8.2).
2. Choice chips: in foundation 4.6 for lists of more than 5 options; also applied to My hangar's six categories (2, 3.2).
3. Shared keys: foundation 5.4; this file uses them and defines none of its own for those concepts (9.2).
4. "No value" cell glyph: stays as today, no test change; ranges still become "6.7 - 7.7" (2, 12.3).
5. Comparison tray on Prepare: foundation 6.1 item 4 (id selector, `--foot-h`, no "added" toast there) (8.1).
6. The datamine copy: "Delete", two clicks through `armed()`, the same in Settings (7).
7. `wtftd.battles`: yes, an added key (foundation 6.4) (4).
8. `upgSwitchHTML`'s visible "Upgrades" label: yes, wherever it shows (5, 8.2, 12.2).
9. `ch.devSize` / `ch.gameSize`: checked against a real download and unpack before they ship, else worded without a number (7, 9.2).
10. One-click Create mission: its toast offers "Open War Thunder" and "Open in Test drive" (3.6).

Still open: nothing of this place.
