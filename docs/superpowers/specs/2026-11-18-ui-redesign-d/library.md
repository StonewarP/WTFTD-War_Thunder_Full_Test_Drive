# WTFTD direction D - My library

Status: design of the place **My library** (FR **Ma bibliothèque**), written 2026-11-18 inside the frame of `foundation.md` (place names, page template, style guide, vocabulary, implementation principles). Revised the same day after the harmony review (`review.md`) and the lead's calls (`decisions.md`). Order of authority: `decisions.md`, then the review's fixes, then the foundation, then this document. Every id, key, class and function named here is a real one in `web/` unless it is marked **new**.

What this place is: everything the user saved, and the way back into Test drive. It holds My setups (today "My vehicles"), My maps, My missions (saved and created), My weapons with the weapon editor, and Challenges (create, score, results), plus bulk actions and delete confirmations. The Import, Share and Name prompt dialogs and the window drop are the shell's (foundation 3.3): this place opens them and keeps the routing behind them (section 7).

The owner's four conditions are the test used below: readable and intuitive; no lost feature and no bug; harmonious and logical; one consistent style.

---

## 0. Decisions at a glance

| Topic | Decision |
|---|---|
| Tabs (in order) | My setups, My maps, My missions, My weapons, Challenges (foundation 1.3); default My setups |
| Counts | on each tab: `#setupCount`, `#myMapCount`, `#missionCount` (moves from the old top tab), `#myWeaponCount`; Challenges none |
| One row anatomy | thumb, title with chips, one sub-line, worded actions on the right; no primary button in rows; same order of verbs in every list |
| Verbs on rows | **Choose** (to its Test drive step), **Create mission**, **Rename** (My maps only), **Share**, **Delete**; "Open" and "Load" disappear from the library |
| Where Choose lands | always through `goStep` (foundation 2.5): setup to Test drive > 2 Prepare; map to Test drive > 3 Map, shown in its map panel; saved or created mission to Test drive > 4 Launch |
| Delete | saved lists (setups, maps, saved missions, weapons): delete at once, "Deleted: {name}" with **Undo** 10 s; files in the game (created missions): **two clicks** with the shared `armed()` helper (4 s); bulk: two clicks with the count |
| Dialogs | Import, Share, Name prompt and the window drop are the shell's; Import sits in the head of every tab whose items can be shared (setups, maps, missions, challenges) |
| Imported game missions | an **Imported** chip on all three lists they feed (today only My maps shows it); Share on them explains itself on click |
| Picked marks | My setups: the check mark stays, now with its words "Vehicle chosen" on every setup of the picked vehicle; My maps: "Chosen" on the mission's map |
| My setups filters | the sidebar stays (foundation 6.1 item 4), and the page shows the active filters as chips with "{shown} of {n} shown" and Clear filters |
| Missing game or option | My missions without a game folder: the shell's no-game block (`noGameHTML`); My weapons with custom vehicles off: a note with [Open Settings] |
| Weapon editor | X and Cancel no longer submit; Enter = Save; bad values say why and block Save (a line in the foot); closing with changes gives Undo; Simple / Advanced as a `.seg` |
| Challenges | the vehicle slot reads "Vehicle: name [Change]" and "setup summary [Prepare]", like Launch's recap; "Challenge level, for every challenge"; why Create mission is off is written in the row |

---

## 1. The place

### 1.1 Tabs

Sub-bar group `<div class="ptabs" data-place="library">`, tabs in this order (foundation 1.3):

| # | page (`data-view`) | EN | FR | key | count id |
|---|---|---|---|---|---|
| 1 | `setups` | My setups | Mes configurations | `nav.myVehicles` (text changes) | `#setupCount` |
| 2 | `mymaps` | My maps | Mes cartes | `nav.myMaps` | `#myMapCount` |
| 3 | `missions` | My missions | Mes missions | `nav.missions` | `#missionCount` (moved here) |
| 4 | `myweapons` | My weapons | Mes armes | `nav.myWeapons` (FR text changes) | `#myWeaponCount` |
| 5 | `challenges` | Challenges | Défis | `nav.challenges` (unchanged, test_challenges) | - |

Why this order: it follows the Test drive path (vehicle, map, mission), then the two extras. Why this place at all: today the user's things sit in four menus (Vehicles, Maps, Weapons, My missions); a player who saved something looks for "mine", not for the data type.

Page titles (`h2`) use the same `nav.*` key as the tab (foundation 3.1), so a tab and its page can never read differently. The old `setups.title`, `mymaps.title`, `missions.title`, `myw.title` keys are left in the locales, unused (foundation 5.3: unused keys are left).

Inventory: I007, I012, I014, I015, I016, I247, I309, I310, I319, I321, I343.

### 1.2 One page template for the five tabs

```
+--------------------------------------------------------------------------------------+
| <h2> Tab name                                              [page actions, right]     |
| One sentence: what the page holds.                                                   |
| > How it works                       (folded <details class="help">, one paragraph)  |
| [only when something blocks the page: the no-game block, or the custom-vehicles note]|
| [chips row, My setups only, when filters are active or at <= 760 px]                 |
|                                                                                      |
| list(s) of rows, or the empty state                                                  |
+--------------------------------------------------------------------------------------+
```

- Purpose sentence: one line, at most 120 characters (foundation 3.1). The long help that today fills the hint (`missions.hint`, `myw.hint`, `mymaps.hint`) moves into **How it works** (summary key `settings.howto` "How it works" / "Comment ça marche", foundation 5.4).
- Help texts that name a place are written with `where()` (foundation 2.2). `data-i18n` cannot fill placeholders (i18n.js:46 sets textContent from `t(key)` only), so each help paragraph is filled by its page's open function (`renderSetups`, `renderMyMaps`, `refreshMissions`, `renderMyWeapons`, `cgRender`), which already run on every visit.
- Page actions: Import (secondary, new `import` icon), and per tab one more (Open the missions folder, Open the loadout). No primary in any library head: the main action of each page is in its rows.
- The sidebar is shown only on My setups (foundation 6.1 item 4); the four other tabs are full width.

### 1.3 One row anatomy for every list

```
[x] [ thumb 86x50 ]  Title  [chip] [chip]                     [Choose] [Create mission] [Rename] [Share] [Delete]
                     sub-line (13 px, muted, one line)
```

- `.list-item` as today (foundation 4.13). The row itself is not clickable.
- Actions are `.btn btn-sm` with a word and an optional icon on the left, always in this order, each only where it applies: **Choose** (no icon), **Create mission** (`file` icon), **Rename** (new `edit` icon; My maps only, the one kind that can be renamed today), **Share** (`share` icon), **Delete** (`.btn-danger`, `trash` icon). No primary in lists: today Choose is amber in two lists and Create mission in the third, so the "main" button moved around; now none does and the order says it.
- The bulk checkbox `.mm-pick` sits on the left only in the list that has bulk delete (created missions).
- Chips in the title (descriptive `.chip`, foundation 4.6): **Imported** (`.chip.info`) on anything an import made; **Not in the game data** (`.chip.warn`) when the vehicle or map is unknown, which is also why Choose is disabled (today the button is greyed with no word); **Vehicle chosen** (`.chip.ok`, `check` icon) on the My setups rows of the picked vehicle; **Chosen** (`.chip.ok`, `check` icon) on the My maps row that is the mission's map.
- Below 760 px the actions wrap under the text (`.list-actions { flex-wrap: wrap }`, foundation 4.13).

### 1.4 Delete, one rule (foundation 4.15)

| list | what Delete removes | behaviour |
|---|---|---|
| My setups, My maps, Saved missions, My weapons | an entry of a user/*.json list WTFTD saves whole | removed at once, toast "Deleted: {name}" (`action.deleted`) with **Undo** (`action.undo`) for 10 s; Undo puts it back at the same place |
| Created missions (In War Thunder) | files in the game folder (.blk, its usr_*.csv, an imported mission's folder, user/missions/<stem>.json) | **two clicks** through the shell's `armed()`: the first turns the button into "Click again to delete" (`action.armDelete`, `.btn-danger-solid`); it disarms after 4 s, when focus leaves the list, or on a page change |
| Created missions, bulk | the picked files | "Delete ({n})", then "Click again to delete {n}" (`action.armDelete` followed by the count), same disarm |

Why: today a saved setup, map, mission or weapon vanishes with one unlabelled trash click, while deleting a game file is also one click; only the bulk delete asks. One rule, two looks: "you can take it back" or "click twice".

Imported entries: deleting the last My maps or Saved missions entry of an imported game mission also removes its copy and its scenario from the Map step (`forgetImported`, I342). That server deletion cannot be undone, so it now runs when the Undo window ends instead of at once (8.3).

### 1.5 How each item goes back into Test drive

Every jump into a Test drive step goes through the foundation's `goStep(name, { vehicle, section })` (2.5), which opens the picked vehicle before the step shows. A handler that first loads a setup or a mission (`applyCombo`, `openVehicle(vid, cfg, { select: true })`, `setupForScenario`) awaits that, then calls `goStep`.

| from | button | what happens | lands on |
|---|---|---|---|
| My setups row | Choose | the setup becomes the picked vehicle's setup; the picked map stays if it suits the vehicle, map edits stay (`chooseVehicleSetup`, unchanged logic; I195) | Test drive > 2 Prepare (`goStep('prepare', { vehicle })`) |
| My maps row | Choose | the saved map becomes the mission's map with its edits and map settings (`setupForScenario(sv.sid, sv.id)`) | Test drive > 3 Map (`goStep('maps')`), the map shown in the map panel (`openMapDialog`) |
| Saved missions row | Choose | vehicle setup, map, variant, edits, map settings, mission options all restored (`applyCombo`) | Test drive > 4 Launch (`goStep('launch')`) |
| Saved missions row | Create mission | `applyCombo` then `createFromPick(btn)`; the shared Create mission toast (foundation 2.5) | stays on My missions |
| Created missions row | Choose (was "Load") | the exact setup saved with the file, map settings and mission options (`missionSetup` + `openVehicle(vid, cfg, { select: true })`, I163) | Test drive > 4 Launch (`goStep('launch')`) |
| My weapons head | Open the loadout | opens the picked vehicle's Loadout section | Test drive > 2 Prepare with Loadout open (`goStep('prepare', { section: 'loadout' })`); Test drive > 1 Vehicle when nothing is picked |
| Challenges row | Create mission | creates it with the picked vehicle's setup | stays on Challenges |
| Challenges vehicle slot | Change | Open verb, unchanged (foundation 2.5) | Test drive > 1 Vehicle with the preview on the picked vehicle |
| Challenges vehicle slot | Prepare (under the setup summary) | goes to the setup the mission will use | Test drive > 2 Prepare (`goStep('prepare')`) |

The other way, from Test drive into the library (owned by Test drive, listed so nothing is lost): Prepare foot "Save to my library" (to My setups, I147, I318), the Map panel's "Save to my library" (to My maps), Launch "Save to my library" (to My missions, I159, I193, I329), and the weapon editor's save (to My weapons, 5.3). Each of these toasts reads "Saved to {name}: {item}" (`action.saved`, `{name}` = the tab label) and carries one action "Open {name}" (`action.openTab`, e.g. "Open My setups") that goes to the tab, when the user is not already on it. Why: My library is a new place; the save toast is where people learn it exists.

In AI unit mode (map editor, foundation 6.1 item 1) a toast's "Open {name}" means Cancel and the user stays on the Map step; the library itself is not reachable there (place tabs inert).

---

## 2. My setups (`#view-setups`)

### 2.1 Layout

```
+ sidebar (filters, as Test drive > Vehicle) + content -----------------------------------------------------+
| [All] [Ground] [Aircraft] ...               | My setups                                          [Import]   |
| Game mode  [AB|RB|SB]                       | Vehicle setups you saved or imported: loadout, ammunition,    |
| v Nations                         Germany   |   characteristics and cheats.                                 |
| v Rank                                 VII  | > How it works                                                 |
| ...                                         |                                                                |
|                                             | 3 of 12 shown  [Germany x] [Rank VII x] [Clear filters]  (Same filters as Test drive > Vehicle) |
|                                             |                                                                |
|                                             | [pic] DE Leopard 2A6 . APFSDS  [v Vehicle chosen]          [Choose] [Share] [Delete] |
|                                             |       Leopard 2A6 . 12/11/2026                                 |
|                                             | [pic] DE Tiger H1 . Test  [Imported]                       [Choose] [Share] [Delete] |
|                                             |       Tiger H1 . 02/11/2026                                    |
+---------------------------------------------+----------------------------------------------------------------+
```

### 2.2 Controls

| control | EN | FR | where | does |
|---|---|---|---|---|
| Tab + count | My setups | Mes configurations | sub-bar, 1st | `showView('setups')`; count = all saved setups (filters don't change it) |
| Title | My setups | Mes configurations | head | `nav.myVehicles` |
| Purpose | Vehicle setups you saved or imported: loadout, ammunition, characteristics and cheats. | Les configurations de véhicule enregistrées ou importées : armement, munitions, caractéristiques et triches. | head | `share.setupsHint` (text changes) |
| How it works | (see 2.4) | | under the head | `setups.help` (new) |
| Import | Import | Importer | head right, `#btnImport`, `import` icon | opens the shell's Import dialog (7.1); tooltip `share.dropHint` "You can also drop a file anywhere on the window." / "Vous pouvez aussi déposer un fichier n'importe où sur la fenêtre." |
| Shown count | {shown} of {n} shown | {shown} sur {n} affichées | chips row, left | only when a filter hides something (`library.showing`, new) |
| Filter chips | the Vehicle step's chips (e.g. "Germany", "Rank VII") with x | same | chips row, `#setupChips` (new) | the same component and renderer as Test drive > Vehicle (foundation 4.6 `.chip.fchip`, the renderer takes `#setupChips` as its target); x removes that filter (`action.removeFilter` tooltip) |
| Clear filters | Clear filters | Effacer les filtres | chips row end, ghost `btn-sm` | `action.clearFilters`; same action as the sidebar's |
| Same-filters note | Same filters as Test drive > Vehicle | Mêmes filtres que Test drive > Véhicule | chips row, muted, after Clear | `library.sameFilters` with `{where}` = `where('vehicles')` |
| Filters (n) | Filters ({n}) | Filtres ({n}) | chips row, only <= 760 px (the row then always shows) | opens the sidebar as a sheet (foundation 3.6, `filters.open`); on this page the sheet ends with "Show {n} setups" / "Voir {n} configurations" (`setups.show`, new, n = setups shown) instead of the Vehicle step's "Show {n} vehicles" |
| Row title | flag + saved name (+ Vehicle chosen / Imported / Not in the game data chips) | | row | |
| Vehicle chosen | Vehicle chosen | Véhicule choisi | title chip, `check` icon | `library.vehicleChosen` (new); shown when `S.pick.vehicle === s.vehicle`, the same test that puts today's check mark on Choose: it marks the setups of the picked vehicle, and now says so |
| Row sub | vehicle name . date saved | | row | as today |
| Choose | Choose | Choisir | row | to Test drive > 2 Prepare (1.5); disabled when the vehicle is unknown, with the chip saying why |
| Share | Share | Partager | row | Share dialog, kind "Setup" (7.3) |
| Delete | Delete | Supprimer | row | delete + Undo 10 s |

Global search: typing in the top bar search on My setups keeps filtering this list, and Ctrl K there only focuses the search without leaving the page (foundation 2.6); the text shows as a chip "Search: {text}" like on the Vehicle step.

### 2.3 States

| state | shows | button |
|---|---|---|
| nothing saved | icon `save`, "No saved setup yet." / "Aucune configuration enregistrée." (`setups.empty`) | [Prepare a vehicle] / [Préparer un véhicule] (`library.toPrepare`, new) to Test drive > 1 Vehicle |
| filters hide everything | icon `search`, "No saved setup matches these filters ({n} saved)." / "Aucune configuration ne correspond à ces filtres ({n} enregistrées)." (`setups.noMatch`) | [Clear filters] |
| some hidden | the chips row with "{shown} of {n} shown" | Clear filters in the row |

The footnote "Hidden by the filters: {n} more" (`setups.hidden`) goes: the chips row says it at the top, where it is seen before the list.

### 2.4 Texts

- `setups.help` (new): EN "Save a setup from {prepare}: Save to my library. Choose takes it back to {prepare}, with the map you picked if it suits the vehicle. A friend's setup comes in with Import." FR "Enregistrez une configuration depuis {prepare} : Enregistrer dans ma bibliothèque. Choisir la ramène dans {prepare}, avec la carte choisie si elle convient au véhicule. Celle d'un ami arrive avec Importer." (`{prepare}` = `where('prepare')` = "Test drive > Prepare")

### 2.5 Changes from today and why

- Name "My vehicles" becomes **My setups**: what you own is My game > My hangar; a saved loadout + ammo + cheats is a setup. "Owned only" and "My vehicles" no longer sound alike.
- **Open** merges into **Choose**: today Choose put the setup in the bottom bar and stayed; Open did the same and opened the panel. With the bar gone, Choose takes you to the place where the setup is used (Prepare), so one button does what both did.
- The **check mark** stays and gets its words: today a check icon on Choose, with no label, marks every setup of the picked vehicle (it compares vehicle ids), so three rows can look "chosen" at once. The chip "Vehicle chosen" says exactly that: this setup's vehicle is the mission's vehicle. No new tracking of which setup was chosen.
- Filters stay but are visible as chips with a count and Clear filters; today they hide rows with only a footnote at the bottom.
- Share and Delete carry words; Delete gets Undo.

### 2.6 Kept exactly

The sidebar and its filters applied to this list (`vehicleFilter({ hidden: true })`, hidden vehicles always kept, unknown vehicles always shown), `S.setups` and `user/setups.json` (500 max), the list order (newest first), the row content, the compare tray on this page (I283, I284, shown with the sidebar). No Rename on setups (decisions Q1).

Inventory: I309-I318, I283, I284.

---

## 3. My maps (`#view-mymaps`)

### 3.1 Layout

```
My maps                                                                      [Import]
Maps you saved with your changes, and the ones you imported.
> How it works

[map thumb] * Kursk, targets  [v Chosen]                 [Choose] [Rename] [Share] [Delete]
            Kursk . Ground battles . 4 changes
[map thumb] * Desert ambush  [Imported]                  [Choose] [Rename] [Share] [Delete]
            Sinai . Others . 0 changes
```

### 3.2 Controls

| control | EN | FR | where | does |
|---|---|---|---|---|
| Tab + count | My maps | Mes cartes | sub-bar, 2nd | count of saved maps (I168) |
| Purpose | Maps you saved with your changes, and the ones you imported. | Les cartes enregistrées avec vos changements, et celles que vous avez importées. | head | `mymaps.hint` (text changes) |
| How it works | EN "In {map}, change a map with Edit on the map, then Save to my library. Choose takes it back to {map}. A War Thunder mission you import brings its map here too." FR "Dans {map}, changez une carte avec Modifier sur la carte, puis Enregistrer dans ma bibliothèque. Choisir la ramène dans {map}. Une mission de War Thunder importée apporte aussi sa carte ici." | | under head | `mymaps.help` (new), `{map}` = `where('maps')` = "Test drive > Map" |
| Import | Import | Importer | head, `#btnImportMaps`, `import` icon | the shell's Import dialog; tooltip `share.dropHint` |
| Row | thumb (lazy, `[data-level]`, I175), star, name, chips; sub "map . kind . {n} change(s)" | | | as today |
| Chosen chip | Chosen | Choisie | title, `check` icon | `library.chosenChip` (new), when `S.pick.variant === sv.id` (today's check mark on Choose, I178) |
| Choose | Choose | Choisir | row | to Test drive > 3 Map with this map chosen and shown in the map panel; disabled + "Not in the game data" chip when the scenario is unknown |
| Rename | Rename | Renommer | row, `edit` icon | the shell's name prompt with `action.rename` on its title and button, 80 characters; the same code as the Map panel's Rename (`data-mvren`) |
| Share | Share | Partager | row | Share dialog, kind Map; on an imported map it shows the reason (7.3) |
| Delete | Delete | Supprimer | row | Undo 10 s; unpicks it if it was the mission's map (Undo restores the entry, not the pick) |

Empty: icon `map`, "No saved map yet." / "Aucune carte enregistrée." (`mymaps.empty`), [Choose a map] / [Choisir une carte] (`library.toMap`, new) to Test drive > 3 Map.

### 3.3 Changes and why

- **Open merges into Choose**: today Choose picked the map and stayed, Open picked it and opened the map dialog in Maps. Choose now always lands on the Map step with the map shown in its panel, where Edit on the map is.
- **Rename** is also a worded row action in the list where people manage their maps (today only an icon-only sliders button hidden in the map dialog; the Map panel keeps its own).
- **Undo** on Delete: today the map dialog's delete has Undo and My maps' delete of the same thing has none.
- "Save…" in today's empty text becomes "Save to my library" (foundation 5.1).

### 3.4 Kept exactly

`S.variants`, `user/variants.json` (500 max), `persistVariants` (writes `#myMapCount`, re-renders when `#view-mymaps` is visible), `observeThumbs`, the imported entries and `forgetImported`'s rule, `shareMap`.

Inventory: I168, I175 (My maps rows), I178, I200-I206, I319, I320.

---

## 4. My missions (`#view-missions`)

### 4.1 Layout

```
My missions                                              [Import] [Open the missions folder]
Missions you saved (a vehicle and a map) and the mission files created in War Thunder.
> How it works
(only without a game folder, the shell's no-game block:)
      (icon)  War Thunder wasn't found on this PC.
              Without it, WTFTD can't create or list missions.
              [Set War Thunder's folder]

Saved missions
[pic] DE Leopard on Kursk                          [Choose] [Create mission] [Share] [Delete]
      Leopard 2A6 + Kursk, targets . 12/11/2026
[pic] US Desert ambush  [Imported]                 [Choose] [Create mission] [Share] [Delete]
      M1A2 + Desert ambush . 02/11/2026

In War Thunder (User missions)
[ ] Select all     [Delete (2)]   ->  [Click again to delete 2]
[x] [pic] DE Leopard 2A6                                   [Choose] [Share] [Delete]
          wtftd_leopard_2a6.blk . 12/11/2026 14:02
[ ] [file] Test flight  [Package name]                                      [Delete]
          Test_flight.blk . 10/11/2026 09:15
```

### 4.2 Controls

| control | EN | FR | where | does |
|---|---|---|---|---|
| Tab + count | My missions | Mes missions | sub-bar, 3rd | `#missionCount` = saved + created (moved from the old top tab, same writer `refreshMissions`; I003, I322) |
| Purpose | Missions you saved (a vehicle and a map) and the mission files created in War Thunder. | Les missions enregistrées (un véhicule et une carte) et les fichiers de mission créés dans War Thunder. | head | `missions.hint` (text changes) |
| How it works | EN "Save a mission from {launch}: Save to my library. Choose takes it back to {launch} as it was saved; Create mission writes it at once. Created missions are in War Thunder: Single missions > User missions." FR "Enregistrez une mission depuis {launch} : Enregistrer dans ma bibliothèque. Choisir la ramène dans {launch} telle qu'enregistrée ; Créer la mission l'écrit tout de suite. Les missions créées sont dans War Thunder : Missions solo > Missions utilisateur." | | under head | `missions.help` (new), `{launch}` = `where('launch')` |
| Import | Import | Importer | head, `#btnImportMissions`, `import` icon | the shell's Import dialog; tooltip `share.dropHint` |
| Open the missions folder | Open the missions folder | Ouvrir le dossier des missions | head, ghost, `#btnOpenFolder`, `folder` icon | `action.openFolder` (text changes, foundation); calls `openMissionsFolder()` (new in Test drive's step 4: `api('open-folder')`, error toast `game.notFound` on `ok: false`); disabled without a game folder, the block below says why |
| No-game block | War Thunder wasn't found on this PC. + Without it, WTFTD can't create or list missions. + [Set War Thunder's folder] | War Thunder est introuvable sur ce PC. + Sans lui, WTFTD ne peut ni créer ni lister de missions. + [Indiquer le dossier de War Thunder] | `#missionNote` (new), under the head | shown when `!S.status.gameDir`: `noGameHTML('missions.needGame')` (the shell's helper, foundation 3.5; `missions.needGame` new is its extra line); the place binds nothing |
| Section heading 1 | Saved missions | Missions enregistrées | `missions.saved` | unchanged |
| Saved row | flag + name (+ chips); sub "vehicle + map or saved map name . date" | | | as today |
| Choose | Choose | Choisir | saved row | to Test drive > 4 Launch (1.5) |
| Create mission | Create mission | Créer la mission | saved row, `file` icon | `action.generate`; one click, the shared Create mission toast (foundation 2.5); disabled without a game folder (the block says why) |
| Share | Share | Partager | saved row | kind Mission; imported: reason on click (7.3) |
| Delete | Delete | Supprimer | saved row | Undo 10 s |
| Section heading 2 | In War Thunder (User missions) | Dans War Thunder (Missions utilisateur) | `missions.created` (text changes) | |
| Select all | Select all | Tout sélectionner | bulk bar, only with 2+ files | `library.pickAll` (new; replaces "All", `cat.all`) |
| Delete picked | Delete ({n}) / armed: Click again to delete {n} | Supprimer ({n}) / Cliquez encore pour supprimer {n} | bulk bar | `library.deletePicked` (new), armed label `action.armDelete` + the count; disabled with nothing picked |
| Created row | checkbox, picture or file icon, flag, vehicle name or package mission title, package chip; sub "file . date and time" | | | as today |
| Choose | Choose | Choisir | created row, only when the vehicle is known | restores the exact setup (I163) and lands on Test drive > 4 Launch |
| Share | Share | Partager | created row, WTFTD missions with a known vehicle | as today; "no saved setup" error toast kept |
| Delete | Delete / armed: Click again to delete | Supprimer / Cliquez encore pour supprimer | created row | two clicks through `armed()` (1.4); `action.armDelete` |

### 4.3 States

| state | shows |
|---|---|
| both lists empty | one empty state: icon `file`, "No saved or created mission yet." / "Aucune mission enregistrée ou créée." (`combo.empty`, text changes), [Start a test drive] / [Commencer un test drive] (`library.toDrive`, new) to Test drive > 1 Vehicle |
| saved empty only | under its heading, a muted line: "None saved yet. Save one from {where}." / "Aucune enregistrée. Enregistrez-en une depuis {where}." (`library.savedNone`, new, `{where}` = `where('launch')` = "Test drive > Launch") |
| created empty only | muted line "No mission created yet." / "Aucune mission créée." (`missions.empty`, text changes) |
| no game folder | the no-game block under the head; the created list shows nothing; Create mission and Open the missions folder disabled, the saved list stays usable (Choose, Share, Delete) |

### 4.4 Changes and why

- **Load becomes Choose** and lands on Launch, like a saved mission's Choose: one verb for "take this back into Test drive". Today Choose, Open, Load and Create mission were four verbs for close actions.
- **Created missions' Delete asks twice**: it deletes files in the game folder that WTFTD cannot put back; today it is one unconfirmed trash click while the bulk delete asks.
- The armed state **disarms** after 4 s, when focus leaves the list or on a page change (the shared `armed()`, foundation 4.15); the bulk label says how many will go.
- **Open the missions folder** says when it cannot work (no game folder); today it silently does nothing (the server answers `ok: false`).
- Heading "Created in the game" becomes **In War Thunder (User missions)**: it says where to find them in the game.
- `#missionCount` sits on its own tab: today it is on the top tab "My missions", which also holds Challenges.
- No Rename on saved missions (decisions Q1).

### 4.5 Kept exactly

`S.combos` (`user/combos.json`, 500 max), `saveCombo` (called by Launch's Save to my library), `applyCombo`, `comboFromSetup`, `shareMission`, `refreshMissions` and all its callers (boot, generate, uninstall, settings save, bench, `persistCombos`), the list refresh on every visit (I336), `S.missionPick`, the package missions (Mods > Mod vehicles) with their chip and no setup, the server routes `missions`, `mission-setup/<stem>`, `delete-mission` (single and `{files}`).

Inventory: I003, I163, I321-I336.

---

## 5. My weapons (`#view-myweapons`) and the weapon editor (`#dlgWeaponEdit`)

### 5.1 Layout

```
My weapons                                                            [Open the loadout]
Your own versions of the game's missiles, bombs, rockets and torpedoes.
> How it works
(only when custom vehicles are off:)
 ! Custom vehicles are off: your weapons can't go on a pylon until you turn them on in
   Settings > Custom vehicles.                                         [Open Settings]

[icon] (nuclear sign) AIM-9L (custom)                                         [Edit] [Delete]
       Based on AIM-9L Sidewinder
       [Explosive 3.58 -> 500 kg] [+2 advanced]

From your mod vehicles
Brought by your mod vehicles (Mods > Mod vehicles). Any aircraft can carry them on custom pylons.
  PACKAGE NAME
  [icon] R-77M                                             [View in 3D] [Make my version]
         [AAM] [Radar] [190 kg]
```

### 5.2 Page controls

| control | EN | FR | where | does |
|---|---|---|---|---|
| Tab + count | My weapons | Mes armes | sub-bar, 4th | count of own weapons (package weapons not counted) |
| Purpose | Your own versions of the game's missiles, bombs, rockets and torpedoes. | Vos propres versions des missiles, bombes, roquettes et torpilles du jeu. | head | `myw.hint` (text changes) |
| How it works | EN "Make one in {catalogue}: Make my version on a missile, bomb, rocket or torpedo. Put it on a pylon in {loadout} > click a pylon > My weapons. Aircraft and helicopters, single missions, custom vehicles on." FR "Créez-en une dans {catalogue} : Créer ma version sur un missile, une bombe, une roquette ou une torpille. Mettez-la sur un pylône dans {loadout} > cliquez un pylône > Mes armes. Avions et hélicoptères, missions solo, véhicules personnalisés activés." | | under head | `myw.help` (new); `{catalogue}` = `where('weapons')` = "My game > Weapon catalogue", `{loadout}` = "Test drive > Prepare > Loadout > Custom loadout (pylon by pylon)" (`where('prepare')` + `step.loadout` + `loadout.custom`); this path is how a weapon reaches the pylon picker (I282) |
| Open the loadout | Open the loadout | Ouvrir l'armement | head, ghost | `myw.toLoadout` (new); `goStep('prepare', { section: 'loadout' })`: Test drive > 2 Prepare with the Loadout section open; with no picked vehicle, `showView('vehicles')` (Test drive > 1 Vehicle) |
| Custom-vehicles note | Custom vehicles are off: your weapons can't go on a pylon until you turn them on in {where}. | Les véhicules personnalisés sont désactivés : vos armes ne peuvent pas aller sur un pylône tant que vous ne les activez pas dans {where}. | `#mwNote` (new) | shown when `!cdkOn()`; `myw.cdkOff` (new), `{where}` = `where('settings:cdk')` (the shell's 11.4); button **Open Settings** / **Ouvrir les paramètres** (`action.openSettings`, `data-open-settings="cdk"`, bound by the shell's one listener) |
| Row | weapon icon, nuclear sign when it has a charge, name, "Based on {name}", change chips | | | as today |
| Edit | Edit | Modifier | row, `edit` icon | opens the editor on it (`data-mwedit`) |
| Delete | Delete | Supprimer | row | Undo 10 s; pylons that hold it keep the changes saved with the pylon (server, unchanged) and use the weapon again if Undo puts it back (same id) |
| Packages heading | From your mod vehicles | De vos véhicules mods | `myw.fromPackages` (text changes: matches the Mods tab "Mod vehicles") | |
| Packages hint | Brought by your mod vehicles ({where}). Any aircraft can carry them on custom pylons. | Apportées par vos véhicules mods ({where}). N'importe quel avion peut les porter sur des pylônes personnalisés. | `myw.fromPackagesHint` (text changes), `{where}` = "Mods > Mod vehicles" | |
| View in 3D | View in 3D | Voir en 3D | package row, `cube` icon | `openModel`, as today; without a game folder it still opens and the 3D dialog shows the no-game block (foundation 3.5) |
| Make my version | Make my version | Créer ma version | package row, `edit` icon | `myw.modify` (text changes, foundation); opens the editor on a copy |

Empty (no own weapon): icon `ammo`, "No weapon of your own yet." / "Aucune arme à vous pour l'instant." (`myw.empty`), [Open the Weapon catalogue] / [Ouvrir le catalogue d'armes] (`library.toCatalogue`, new) to My game > Weapon catalogue. The packages section still shows below.

### 5.3 The weapon editor

```
+-- (edit) Edit: AIM-9L Sidewinder -------------------------------------------- [x] --+
| Name  [AIM-9L (custom)                                   ]                          |
| [ Simple | Advanced (118 values) 2 ]                                                |
|                                                                                     |
| Quick settings  [All x2] [All x10] [Absurd] [Nuclear 20 kt] [As in the game]        |
| (i) 2 advanced values changed: they win over these.  [See them]                     |
|                                                                                     |
| Explosive         In the game: 3.58 kg      [ 500        ] kg   [x2][x5][x10] [Reset]|
| How much explosive the warhead holds.                                               |
| Max G             In the game: 30 G         [ abc        ] G                         |
| Not a valid value.                                     (danger, under the field)    |
| ...                                                                                 |
| Put it on a pylon in Test drive > Prepare > Loadout > Custom loadout (pylon by      |
| pylon). In the game it keeps the weapon's own name.                                 |
+-------------------------------------------------------------------------------------+
| (red) Some values aren't valid: fix the ones in red first.  [Cancel] [Save changes] |
+-------------------------------------------------------------------------------------+
```

Advanced view (same dialog, the `.seg` on "Advanced"):

```
| Every value of the weapon's file in the game, block by block. ...                   |
| [search a value (e.g. fuse, seeker, G)...]   (o) Changed only                       |
| MISSILE / ROCKET > GUIDANCE                                                         |
| workTime    How long the guidance works.   In the game: 20   [ 40   ]   [Reset]     |
| (no match:) No value matches.                                                       |
```

| control | EN | FR | where | does |
|---|---|---|---|---|
| Title (new weapon) | My version of {name} | Ma version de {name} | head | `myw.newTitle` (new) |
| Title (existing) | Edit: {name} | Modifier : {name} | head | `myw.editTitle` (text changes) |
| Head icon | `edit` | | head | was `sliders` (foundation 4.4) |
| X | Close | Fermer | head | `type="button" data-close`, tooltip `action.close` |
| Name | Name | Nom | top | `#weName`, 80 characters, default "{name} (custom)" / "{name} (perso)" |
| View switch | Simple / Advanced ({n} values) + changed count | Simple / Avancé ({n} valeurs) | under the name | `.seg` with the same `data-wetab` buttons and `#weAdvCount`; it was a tab look inside a dialog (foundation 3.1, 4.7) |
| Quick settings | Quick settings: All x2, All x10, Absurd, Nuclear 20 kt, As in the game | Réglages rapides : Tout x2, Tout x10, Absurde, Nucléaire 20 kt, Comme dans le jeu | Simple, top | ghost `btn-sm` buttons (were `.chipbtn`: choice chips are never actions, foundation 4.6), same `data-wepreset`, labels unchanged (`myw.p.*`) |
| Advanced-wins note | {n} advanced value(s) changed: they win over these. [See them] | {n} valeur(s) avancée(s) changée(s) : elles l'emportent sur celles-ci. [Les voir] | Simple, under Quick settings, only when n > 0 | `myw.advWins`, `myw.advSee` (new); See them switches to Advanced with Changed only on |
| Value row | label, hint, "In the game: {value}", input + unit, x2 x5 x10 (or 5 30 1600 kt), Reset | label, aide, "Dans le jeu : {value}", ... | Simple | `myw.original` text changes ("Game:" said nothing); **Reset** / **Réinitialiser** (`action.reset`) is a worded ghost `btn-sm` shown only when the value differs (foundation 4.11), replacing the always-there refresh icon |
| Bad value | Not a valid value. | Valeur non valide. | under the field, danger, 12 px | `myw.badValue` (new); `.field.err` look (foundation 3.5) |
| Advanced hint, search, Changed only | as today | as today | Advanced | `myw.advHint`, `#weAdvSearch`, `#weAdvChanged` |
| Advanced row | code name, description, "In the game: {value}", input, Reset (shown when changed) | | Advanced | the disabled refresh icon becomes the same worded Reset (`action.reset`) |
| No match | No value matches. | Aucune valeur ne correspond. | Advanced list | `myw.advNone` (new); today it says "No vehicle matches these filters." (`results.empty`, a vehicle-grid text) |
| Edit hint | Put it on a pylon in {where}. In the game it keeps the weapon's own name. | Mettez-la sur un pylône dans {where}. En jeu, elle garde le nom de l'arme d'origine. | Simple, bottom | `myw.editHint` (text changes, `{where}` = the loadout path) |
| Error line | Some values aren't valid: fix the ones in red first. / Nothing changed: set at least one value. | Certaines valeurs ne sont pas valides : corrigez d'abord celles en rouge. / Rien n'a changé : modifiez au moins une valeur. | foot, left (`.foot-left`), `.field.err` look, `#weErr` (new) | `myw.fixFirst` (new) or `myw.noChange` (unchanged text); empty and hidden otherwise, cleared on the next input (foundation 3.3, 4.14: a message raised by a dialog shows in it) |
| Cancel | Cancel | Annuler | foot | `type="button" data-close` |
| Save (new weapon) | Save to my library | Enregistrer dans ma bibliothèque | foot, primary, the only submit | `action.saveLibrary` (foundation), tooltip "Save to My weapons" (`action.saveTo`, shared key) |
| Save (existing) | Save changes | Enregistrer les changements | foot, primary | `action.saveChanges` (foundation 5.1: one of its two places) |

Behaviour:

- **Enter** in the name or a value field = Save (the primary is the only submit, foundation 3.3). Enter in `#weAdvSearch` does nothing (it would save while searching): one `keydown` guard.
- **Save** is refused while a field is invalid: `#weErr` shows "Some values aren't valid: fix the ones in red first." and the view switches to the tab that holds the first bad field. Today an invalid Advanced value is silently replaced by the last valid one. "Nothing changed" (`myw.noChange`) shows on the same line instead of a toast (today's toast sits under the dialog's backdrop, unseen).
- **Closing with unsaved changes** (X, Cancel or Escape): the dialog closes and a toast says "Changes not saved: {name}" / "Changements non enregistrés : {name}" (`myw.discarded`, new) with **Undo** for 10 s, which reopens the editor exactly as it was (`MW.edit` is kept until another editor opens). Why Undo and not "Are you sure?": it is the foundation's one rule (WTFTD can put it back), and it never blocks a user who meant to cancel.
- After a save, the toast "Saved to My weapons: {name}" / "Enregistré dans Mes armes : {name}" (`action.saved`, `{name}` = `t('nav.myWeapons')`), with [Open My weapons] / [Ouvrir Mes armes] (`action.openTab`) when not on that page (as today).
- The fetch of `/api/weapon-base/<key>` is kept; its error toast (`myw.noBase`, raised before the editor opens, so no dialog holds it) names Settings with `{where}` = `where('settings:source')` and carries the action **Open Settings** (`action.openSettings`, run `openSettings('source')`: the shell's 6.2 entry for this toast).
- Kept: the 8 Simple fields and their conditions, presets (mass and nuclear charge never multiplied), Max G also raising `gReq` and fins (I279), clamping on save, the Advanced tree, its search and Changed only, Advanced winning over Simple, the stored shape `{ id, w, name, ic, c, mod, base, created, at }`, My weapons loaded at startup (I272).

### 5.4 Changes and why

- **Open the loadout** in the head: today the only way to use a weapon is a path written in a hint ("vehicle panel > Loadout > Custom pylons > click a pylon > My weapons").
- **The custom-vehicles note**: My weapons only work with custom vehicles on; today nothing says so when they are off.
- **Delete with Undo**, worded.
- The **weapon editor bugs**: today the header X is the form's first submit button, so Enter in any field closes the dialog through it and drops the edits; X, Cancel and Escape all drop edits silently; "Nothing changed" is a toast hidden under the dialog.
- "Modify" becomes **Make my version** (catalogue and packages) and "Edit" (own weapon): in French both were "Modifier".
- The packages section is named after the Mods tab it comes from (**Mod vehicles**).
- No Share or Import for My weapons (no share kind exists; decisions Q3).

Inventory: I247, I267-I282.

---

## 6. Challenges (`#view-challenges`)

### 6.1 Layout

```
Challenges                                                                    [Import]
Scored missions: a goal, a timer, a real win or loss. Your best time comes back here.

+- Vehicle --------------------------------------------------+   Challenge level, for every challenge
| [pic] Leopard 2A6                                [Change]  |   [ Easy | Normal | Hard ]
|       Main battle tank . Stock, 3 cheats        [Prepare]  |
+------------------------------------------------------------+
(only with no picked vehicle:) Choose a vehicle to create a challenge.

GROUND VEHICLES
[icon] Range  [Best 1:23]                               Map [Kursk      v] [Create mission] [Share]
       Destroy 10 targets in 3:00, ...
AIRCRAFT
[icon] Dogfight  [For: Aircraft, Helicopters]           Map [Spain      v] [Create mission] [Share]
       Shoot down 5 fighters ...                          (Create mission disabled, the chip says why)

MY RESULTS
| Challenge | Level  | Vehicle     | Map   | Best time | Wins | Tries |                 |
| Range     | Hard   | Leopard 2A6 | Kursk | 1:23      | 2    | 5     | [Create again]  |
A result is saved while WTFTD is open during the mission. ...
```

### 6.2 Controls

| control | EN | FR | where | does |
|---|---|---|---|---|
| Tab | Challenges | Défis | sub-bar, 5th | `nav.challenges` |
| Purpose | Scored missions: a goal, a timer, a real win or loss. Your best time comes back here. | Des missions notées : un objectif, un chrono, une vraie victoire ou défaite. Votre meilleur temps revient ici. | head | `cg.hint` (text changes; "play it in Single missions, User missions" moves to the Create mission toast, which already says it) |
| Import | Import | Importer | head, `#btnImportChallenges` (new, listed in foundation 3.3) | the shell's Import dialog; a challenge code lands here (as today through any Import button); tooltip `share.dropHint` |
| Vehicle slot | label "Vehicle", picture, name, class | "Véhicule", ... | toolbar left, `#cgVehicle` (`.pk-slot`, the component of Launch's recap) | a frame holding two worded buttons, no longer one big `role="button"` (foundation 6.3: "Change" changes the thing it names) |
| Change | Change | Changer | slot, beside the name, ghost `btn-sm` | `action.change`; the Open verb, unchanged: Test drive > 1 Vehicle with the preview on the picked vehicle |
| Setup summary + Prepare | "Stock, 3 cheats" + Prepare | "Série, 3 triches" + Préparer | slot, under the name; the link is a ghost `btn-sm` | the summary is `prepSummaries(v, d, c)` (foundation 2.4, the only source: the step bar's Prepare value reads the same), so the user sees which setup the mission will use; **Prepare** (`drive.prepare`) = `goStep('prepare')` |
| Empty slot | Choose a vehicle | Choisir un véhicule | same, one ghost `btn-sm` | `pick.chooseVehicle`; Test drive > 1 Vehicle with the search focused (unchanged) |
| Challenge level | Challenge level, for every challenge: Easy / Normal / Hard | Niveau des défis, pour tous les défis : Facile / Normal / Difficile | toolbar right, `#cgDiff` `.seg` with a visible label | `cg.diffLabel` (new); remembered (`wtftd.cgDiff`). Not "Difficulty": that word is Launch's Arcade / Realistic / Simulator (foundation 5.2) |
| No-vehicle line | Choose a vehicle to create a challenge. | Choisissez un véhicule pour créer un défi. | under the toolbar | `cg.needVehicle` (new); the reason for the disabled buttons, on screen |
| Group heading | Ground vehicles, Aircraft, Helicopters, Ships | as `cat.*` | list | the picked vehicle's group first (unchanged) |
| Row | category icon, name, chip | | row | chip: "Best {time}" / "Done" / "No result yet" when the vehicle fits; "For: {kinds}" (`cg.needs`, `.chip.warn`) when it doesn't: today that text is only in the disabled button's tooltip |
| Rule | the rule text, full text in the tooltip | | row sub | unchanged |
| Map | Map [select] | Carte [liste] | row | visible label (`mb.map`), was a tooltip only; remembered per challenge (`wtftd.cgMaps`) |
| Create mission | Create mission | Créer la mission | row, secondary, `file` icon | `action.generate`, `cgCreate`; disabled when no vehicle or not fitting (reason on screen, above); the shared Create mission toast (foundation 2.5) |
| Share | Share | Partager | row | `cgShare`, kind Challenge |
| My results | My results | Mes résultats | heading | `cg.results` |
| Results columns | Challenge, Level, Vehicle, Map, Best time, Wins, Tries | Défi, Niveau, Véhicule, Carte, Meilleur temps, Victoires, Essais | table | `cg.level` text changes ("Difficulty" becomes "Level"); Vehicle and Map are links (`mbFollow`, I359): the vehicle opens Test drive > 1 Vehicle preview (tooltip `action.openInDrive` "Open in Test drive"), the map shows in Test drive > 3 Map's panel without choosing it (foundation 2.5) |
| Create again | Create again | Créer à nouveau | results row | `cg.again` (text changes from "Play again": it creates the mission, it doesn't start the game); same text as `action.createAgain`, the key stays because test_challenges requires it |
| How results work | (cg.how, unchanged) | | under the table | kept where it explains the table |

Empty results: "No result yet: finish a challenge with WTFTD open." (`cg.noResults`, unchanged). Load failure: the foundation 3.5 "Try again" block in `#cgBody`.

### 6.3 Changes and why

- The slot keeps its component and now behaves like Launch's recap (foundation 6.3): **Change** next to the name changes the vehicle (Step 1), **Prepare** next to the setup summary changes its setup (Step 2). Today the whole slot looks like a card and silently navigates away.
- **Why Create mission is off** is written (the "Choose a vehicle..." line, the "For: ..." chip), not only in a tooltip.
- **Challenge level** says it applies to every challenge and no longer shares the word "Difficulty" with Launch; the **Map** select says it is per challenge.
- **Import** in the head: challenges can be shared, so they can be imported from here.
- **Play again** becomes **Create again**, and keeps its label after use (foundation 6.3 `generate` restores the button's own text; today it ends up reading "Create mission").
- Row buttons are secondary (no column of amber buttons, foundation 4.13); Share has its word.

### 6.4 Kept exactly

`CG`, `cgLoad` (GET /api/challenges, reads replays first), the reload when the window gets focus while Challenges is visible (I351, `#view-challenges` check), `cgTexts` (mission texts in the app's language), `cgCreate` (S.cfg swap, `pickedCfg`), `cgShare`, `cgImport`, `cgChoose`, `wtftd.cgDiff`, `wtftd.cgMaps`, every `cg.*` key (test_challenges).

Inventory: I343-I351, I359 (Challenges' links).

---

## 7. Shared dialogs and gestures

The shell owns the Import, Share and Name prompt dialogs and the window drop (foundation 3.3; `shell-settings.md` 10.3-10.5, 11.1): their markup, texts, buttons, errors and in-button answers ("Copied", "Saved to Downloads") are designed there and nowhere else. This section says only what My library opens and keeps around them.

### 7.1 Import (`#dlgImport`, the shell's 10.5)

- Opened by `#btnImport` (My setups), `#btnImportMaps` (My maps), `#btnImportMissions` (My missions) and `#btnImportChallenges` (Challenges, new), each with the `import` icon and the tooltip `share.dropHint` ("You can also drop a file anywhere on the window."), so the drop gesture is said where people look for Import.
- The dialog's "where it lands" line (`share.importWhere`, built with `where()`) names the four tabs of this place.
- Routing by kind is unchanged (`importShared` in library.js, I339): after an import the app shows the My library tab where the item went, so the jump stays inside the place, next to the tab the user was on. The War Thunder mission import (I340: 1.4 MB limit, `/api/map-import`, mission + map + setup tagged `imported:<sid>`, replace on re-import) is unchanged.
- library.js's part of the shell's design: `importShared` passes `{ where: where(<the page it routed to>) }` to the `share.importedHint.*` toast sub (the shell's texts, all with `{where}`), and writes its errors to `#importErr` while the dialog is open (a toast when a file was dropped with no dialog).
- The game mission hints (`share.importedHint.game`, `.gameMapOnly`, `.gameNoPlayer`) keep their texts; their `{missions}`, `{maps}`, `{vehicles}` values come from `nav.*`, so they read My missions, My maps, My setups.

### 7.2 Drop a file on the window (the shell's 11.1)

Rules unchanged (I053, I341, I578): .wtftd / .json import a share, .zip / .blk import a game mission, on the Mods page a drop goes where the current tab's Install would put it. On every My library tab the shell's overlay reads "Drop to import into My library" (`share.dropImport`) while a file is dragged over the window. The library adds nothing to it.

### 7.3 Share (`#dlgShare`, the shell's 10.4)

- Opened by the Share button of My setups rows (kind Setup), My maps rows (Map), saved and created mission rows (Mission) and Challenges rows (Challenge); callers unchanged (`shareVehicle`, `shareMap`, `shareMission`, `cgShare`, `openShareObj`).
- Its text is the foundation's one `share.text` (3.3), with `{where}` = `t('place.library')`, filled by `openShareObj` into the dialog's text `<p>` (id `#shareHow`).
- Imported entries (from a game mission): Share stays enabled; a click shows the info toast "Imported from a game mission: send its .zip instead, a friend imports it the same way." (`share.importedNoShare`, unchanged text) instead of opening the dialog. Today the button is greyed with the reason only in its tooltip.
- Created missions: Share only on WTFTD missions with a known vehicle; the "no saved setup" error toast is kept.

### 7.4 Name prompt (`#dlgPrompt`, the shell's 10.3)

The library's only call is My maps' Rename: `promptText(t('action.rename'), sv.name, t('action.rename'))`, then `sv.name = name.slice(0, 80)`, `persistVariants()` and `renderPickbar()` as the Map panel's Rename does. The save prompts behind "Save to my library" (setup, mission, map) belong to Test drive and keep their titles there (`vehicle.saveName` "Name of this setup", "Name of this mission", `variant.saveTitle` "Name of this map").

Inventory: I053, I149, I150, I154, I337-I342, I576-I579.

---

## 8. Implementation

Principle: move markup and keep code; every `#view-<name>` keeps its id, every count keeps its id, every `data-*` delegation keeps its name unless listed below. Shared helpers come from the foundation (`goStep`, `toPicked`, `where`) and the shell (`toast`, `armed` / `isArmed` / `disarm`, `noGameHTML`, `openSettings` through `data-open-settings`, `promptText`, `openShareObj`, `openImport`); the library calls them and redefines none.

### 8.1 index.html

- Sub-bar: the five existing buttons `.subtab[data-view="setups|mymaps|missions|myweapons|challenges"]` move, unchanged, into `<div class="ptabs" data-place="library">` in that order (foundation 6.1). The `<span class="tab-count" id="missionCount">` moves from the old top tab into the `missions` subtab button.
- `#view-setups`: `h2 data-i18n="nav.myVehicles"`; `<details class="help">`; `#btnImport` gets the `import` icon and `data-i18n-title="share.dropHint"`; new `<div class="fchips" id="setupChips"></div>` before `#setupList` (the Vehicle step's chips row class).
- `#view-mymaps`: same pattern with `#btnImportMaps`, `#myMapList`.
- `#view-missions`: help; `#btnImportMissions`, `#btnOpenFolder` (label key `action.openFolder`, text changes); new `<div id="missionNote"></div>`; `#comboList`, `#missionList` and their `.list-head` kept.
- `#view-myweapons`: help; new `#btnMwLoadout` in the head; new `#mwNote`; `#myWeaponList` kept.
- `#view-challenges`: new `#btnImportChallenges` in the head; `.fl-bar` keeps `#cgVehicle` (it loses `role="button"` and `tabindex`: it now holds real buttons) and `#cgDiff`, the seg gets a `<label>` with `cg.diffLabel`; `#cgBody` kept.
- `#dlgWeaponEdit`: X and Cancel become `type="button" data-close` (no `value`, no `formnovalidate`), `#weSave` stays the only submit (`value="ok"`); head icon `edit`; new `<p class="field err foot-left" id="weErr" hidden></p>` in `.modal-foot`.
- `#dlgShare`, `#dlgImport`, `#dlgPrompt`: the shell's changes (its 10.3-10.5); nothing more from this place.
- No inline handler anywhere (tests/test_safety.py): every new control is bound by id or delegated `data-*` in `bindLibrary`, `bindMyWeapons`, `bindChallenges`; `data-open-settings` buttons by the shell's one listener.

### 8.2 app.js

- `showView` hooks for `setups`, `mymaps`, `missions`, `myweapons`, `challenges` stay word for word.
- `#btnOpenFolder` (app.js:660) calls `openMissionsFolder()` (built in Test drive's step 4, also used by the `generate` toast and Launch's created state) instead of its bare `api('open-folder')`.
- `persistSetups`, `refreshSetups`, `saveSetup` unchanged (Test drive gives `saveSetup`'s toast `action.saved` and its `action.openTab` action).
- `#missionList` click/change listeners (app.js:686-687) and `#setupList` click (app.js:688) stay.

### 8.3 library.js

- New pure helper, testable in node:
  ```js
  // the item out of its list; the returned function puts it back where it was (get: the live array, it can be replaced meanwhile)
  function takeOut(get, item) {
    const i = get().indexOf(item);
    if (i >= 0) get().splice(i, 1);
    return () => { const l = get(); if (!l.includes(item)) l.splice(Math.min(i, l.length), 0, item); };
  }
  ```
  Every library delete becomes: `const back = takeOut(() => S.setups, st); persistSetups(); toast({ title: t('action.deleted', { name: st.name }), ms: 10000, actions: [{ label: t('action.undo'), run: () => { back(); persistSetups(); } }] })`. The getter matters: `refreshSetups` and `addImportedMissions` replace `S.setups` / `S.variants` / `S.combos` with new arrays, and `MW.list` is replaced in myweapons.js today; the code switches from `filter` to `takeOut` at the delete sites only.
- `renderSetups`: rows per 1.3 (`data-vchoose`, `data-vshare`, `data-vdel`; `data-vopen` removed), chips `library.vehicleChosen` (when `S.pick.vehicle === s.vehicle`, today's `picked` test), `library.imported`, `library.unknown`; Choose is a plain `btn-sm` (no primary, no check icon: the chip carries the check); the chips row into `#setupChips` through the Vehicle step's chips renderer called with that element (foundation 4.6) plus `library.showing` and `library.sameFilters`; empty and filtered states with their buttons (`data-libgo`).
- `chooseVehicleSetup(st)`: the `open` parameter goes; it builds the setup as today, then `await goStep('prepare', { vehicle: v.id })` in place of `selectVehicle(v.id)`, `renderSetups()` and the "chosen" toast (the page changes).
- `renderMyMaps` / `onMyMapsClick`: chip `library.chosenChip` when `S.pick.variant === sv.id`; `data-mchoose` = `await setupForScenario(sv.sid, sv.id); await goStep('maps'); openMapDialog(S.scenarios.find(x => x.id === sv.sid)?.map);` (`setupForScenario` opens the picked vehicle first, the Map designer's robustness line; `openMapDialog` renders the Map panel, foundation 6.3); `data-mopen` removed; new `data-mren` (7.4); `data-mshare` on an imported entry = the info toast; `data-mdel` = takeOut + Undo, unpick as today, then the delayed clean-up below.
- `refreshMissions`: saved rows `data-cchoose` = `if (await applyCombo(cb)) await goStep('launch');` (the "chosen" toast goes); `data-ccreate` unchanged; `data-cshare` imported = the info toast; `data-cdel` = takeOut + Undo + delayed clean-up; `#missionNote` = `S.status.gameDir ? '' : noGameHTML('missions.needGame')` and the disabled states from `S.status.gameDir`; empty states per 4.3.
- Delayed clean-up of imported missions:
  ```js
  // shortcut: the copy goes when the Undo window ends; if WTFTD closes within those 10 s, the scenario stays in Test drive > Map until that mission is imported again and deleted
  setTimeout(() => forgetImported(sid), 10500);
  ```
  `forgetImported` already returns early when an entry of that import is back (Undo), so no cancel logic is needed. A boot-time sweep was rejected: with a failed `variants` or `combos` load (both fall back to `[]`) it would delete every imported map.
- `renderGameMissions` / `onMissionListClick`: the `data-open` button labelled Choose: `const cfg = await missionSetup(file); await openVehicle(vid, cfg?.vehicle === vid ? cfg : null, { select: true }); await goStep('launch');`. Deletes use the shell's arming helper (foundation 4.15), and `S.missionArm` goes:
  ```js
  // one created mission: the first click arms, the second deletes
  if (!armed('mission:' + file, { render: renderGameMissions })) return;
  // bulk: the same with the key 'bulk:missions'
  ```
  The renderer reads `isArmed('mission:' + f.file)` and `isArmed('bulk:missions')` for the "Click again to delete" label (`action.armDelete`, plus the count on the bulk button) and `.btn-danger-solid`; 4 s, `focusout` of `#missionList`, a page change and a re-render (the 5 s ping, an install) are handled by the helper. `cat.all` is replaced by `library.pickAll`, the bulk trigger reads `library.deletePicked`.
- `importShared`: unchanged routing; passes `{ where: where(page) }` to the `share.importedHint.*` sub and writes `#importErr` while the dialog is open (7.1).
- `bindLibrary`: binds `#btnImportMaps`, `#btnImportMissions` (as today) and the `[data-libgo]` empty-state buttons of the five views: `const n = b.dataset.libgo; n === 'maps' ? goStep('maps') : showView(n)` (`vehicles` and `weapons` are not steps that need the picked vehicle; `maps` is, foundation 2.5).
- Unchanged and still exported to other files: `vehicleOnly`, `newId` (hangar.js), `vehicleDetails` (this copy keeps winning), `addImportedMissions` (mods.js, wtlive.js), `refreshMissions` (app.js, bench.js), `saveCombo`, `applyCombo`, `shareVehicle`, `shareMap`, `shareMission`, `comboFromSetup`. `toPicked` moves to app.js (foundation 2.5), next to `goStep`.

### 8.4 myweapons.js

- `renderMyWeapons`: `edit` icon on Edit, worded Delete with takeOut + Undo (`() => MW.list`, toast `action.deleted`), `#mwNote` from `cdkOn()` (`myw.cdkOff` with `where('settings:cdk')` and a `data-open-settings="cdk"` button labelled `action.openSettings`), package rows' `myw.modify` (text "Make my version"), help filled.
- `#btnMwLoadout`: `S.pick.vehicle ? goStep('prepare', { section: 'loadout' }) : showView('vehicles')`.
- `openWeaponEditor`: title `myw.newTitle` or `myw.editTitle`; `$('#dlgWeaponEdit').returnValue = ''` (a closed dialog keeps its last `returnValue`); `MW.edit.bad = new Set()`; `#weErr` emptied and hidden; the primary's label from `cw` (`action.saveChanges`) or not (`action.saveLibrary`).
- `renderWeaponEditor`: the `.we-tabs` markup becomes `<div class="seg">` with the same `data-wetab` buttons and `#weAdvCount`; `myw.advWins` line in Simple; the per-row refresh icons (`data-wereset`, `data-weadvreset`) become worded `action.reset` ghost `btn-sm` buttons with the same data attributes, shown only when the value differs.
- Simple and Advanced inputs add or remove their key in `MW.edit.bad` where they toggle `.bad` today, write `myw.badValue` under the field, and clear `#weErr`.
- Submit handler: `if (MW.edit.bad.size) { show myw.fixFirst in #weErr; switch to its tab; return }`; `saveWeaponEditor` writes `myw.noChange` into `#weErr` instead of its toast (myweapons.js:255); then save and `dlg.close('ok')` (today `dlg.close()` with no value). Its save toast becomes `action.saved` with `{ name: t('nav.myWeapons'), item: name }` and the action `action.openTab` (myweapons.js:264-265).
- New `close` listener on the dialog: when `returnValue !== 'ok'` and the edit differs from what was opened (`JSON.stringify(weMod())` against `cw?.mod || {}`, or the name changed), the `myw.discarded` toast with Undo `() => { renderWeaponEditor(); dlg.showModal(); }`.
- `#weAdvSearch` keydown Enter: `preventDefault()`.
- `advListHTML`: `results.empty` becomes `myw.advNone`; `advBlock` returns `-` instead of a long dash for the root block.

### 8.5 challenges.js

- `cgRender`: the slot's markup inside `#cgVehicle`: picture, name, class, a ghost `btn-sm` `data-cg-change` (`action.change`) and, under the name, `prepSummaries(v, d, c)` for the picked vehicle (its cached details and `S.cfgs.get(v.id)`, the same call `renderPickbar()` makes for `#stPrepare`) with a ghost `btn-sm` `data-cg-prep` (`drive.prepare`); with no vehicle, one `data-cg-change` button labelled `pick.chooseVehicle`. Then the `cg.needVehicle` line; rows with the visible `cg.needs` chip, labelled map select, secondary Create mission (`file` icon, not `play`), worded Share.
- `cgResults`: the empty Best time cell keeps today's "no value" glyph (a table glyph, not prose, like every other table of the app: foundation 5.3, decisions My game Q4); `cg.level` and `cg.again` texts change (9.2); the vehicle link's tooltip `action.openInDrive`.
- `bindChallenges`: `#btnImportChallenges` -> `openImport`; the `#cgVehicle` click listener becomes delegated: `[data-cg-change]` runs today's body (`showView('vehicles'); if (S.pick.vehicle) openVehicle(S.pick.vehicle); else $('#search').focus();`), `[data-cg-prep]` runs `goStep('prepare')`; the `keydown` Enter listener goes (real buttons answer Enter).

### 8.6 share.js

The shell's (its 12.1). This place relies on `openShareObj(obj, name)` and `openImport()` keeping their signatures, `openShareObj` filling `#shareHow` with `share.text`, and the drop routing staying as it is.

### 8.7 app.css

- `.list-actions { flex-wrap: wrap }` and the <= 760 px wrap under the text.
- `#setupChips` uses the Vehicle step's `.fchips` row rules (no rule of its own).
- `.we-tabs` / `.we-tab` rules become unused (the seg uses `.seg`); remove them.
- `#cgVehicle`: the `.pk-slot` look stays; its hover and `cursor: pointer` (it is no longer a button) go.
- `body.pick-on #view-mymaps, #view-setups, #view-missions` paddings go with `pick-on` (foundation 6.1).
- `#myWeaponList .empty:has(+ .mw-group)` kept.

### 8.8 Order of work (inside the foundation's 6.7)

| foundation step | library part |
|---|---|
| 2 Dialog fixes | weapon editor X/Cancel `type="button"`, `close('ok')`, `returnValue` reset, Enter guard in the search, `#weErr` with `myw.fixFirst` / `myw.noChange` |
| 3 Router and bars | the five subtabs and `#missionCount` into the library group |
| 5 Prepare page | Choose call sites through `goStep`, `#btnMwLoadout`, the Challenges slot's Change and Prepare |
| 6 Step 1 filters | `#setupChips` through the chips renderer; the Filters sheet on My setups with `setups.show` |
| 7 Words | every key of section 9 in the 11 locales, help texts with `where()` |
| 8 Destructive rule and icons | `takeOut` + Undo, created missions on `armed()`, worded Share/Delete/Rename, `edit` and `import` icons, weapon editor bad-value and discard Undo |

Each step leaves the library working: until step 5 the old Choose code still runs (the pickbar exists until step 4, and `chooseVehicleSetup` / `applyCombo` do not depend on it being visible); until step 8 the created missions keep today's `S.missionArm`.

### 8.9 Tests

Unchanged and must stay green: `tests/test_challenges.py` Texts (every `cg.*`, `nav.challenges`, `share.kind.challenge`, `share.importedHint.challenge` in all 11 locales with the same placeholders: the changed `cg.*` texts above keep `{time}`, `{kinds}` and add none; `share.importedHint.challenge` is the shell's, written to the 11 locales in one commit), `tests/test_safety.py` (no inline handler; MyWeapons server tests untouched), `tests/test_best_page.py` (no library change touches it).

Add (small, static or node, no browser):

1. In the foundation's `tests/test_places.py`: the `library` group of index.html holds `data-view` setups, mymaps, missions, myweapons, challenges in this order, and `id="missionCount"` sits inside the `missions` subtab.
2. Node test of `takeOut` (library.js loads in node with `S = {}` stubbed: its only top-level statement is `S.combos = []`): removes the item; the undo puts it back at the same index; when the getter returns a new array, the undo goes into the new one; a second undo does not duplicate.
3. Locale test (extends foundation 6.6 item 3, which checks the shared keys and the superseded ones, `library.noGame` and `library.openTab` among them): every key of section 9.1 and 9.2 exists in the 11 locales, same `{placeholders}` as English, no long dash.
4. Static: `library.js` and `myweapons.js` hold no U+2014 in their string literals (the one found, the Advanced root block, is fixed by 8.4), `challenges.js` only in the empty Best time cell of `cgResults` (the table glyph, foundation 5.3), and no `S.missionArm` is left.
5. Static: `#dlgWeaponEdit` has exactly one submit button and it is `#weSave` (the Enter bug cannot come back).

---

## 9. Words (EN / FR)

### 9.1 New keys (this place only)

| key | EN | FR |
|---|---|---|
| `library.deletePicked` | Delete ({n}) | Supprimer ({n}) |
| `library.pickAll` | Select all | Tout sélectionner |
| `library.imported` | Imported | Importée |
| `library.unknown` | Not in the game data | Absent des données du jeu |
| `library.vehicleChosen` | Vehicle chosen | Véhicule choisi |
| `library.chosenChip` | Chosen | Choisie |
| `library.showing` | {shown} of {n} shown | {shown} sur {n} affichées |
| `library.sameFilters` | Same filters as {where} | Mêmes filtres que {where} |
| `library.toPrepare` | Prepare a vehicle | Préparer un véhicule |
| `library.toMap` | Choose a map | Choisir une carte |
| `library.toDrive` | Start a test drive | Commencer un test drive |
| `library.toCatalogue` | Open the Weapon catalogue | Ouvrir le catalogue d'armes |
| `library.savedNone` | None saved yet. Save one from {where}. | Aucune enregistrée. Enregistrez-en une depuis {where}. |
| `setups.show` | Show {n} setups | Voir {n} configurations |
| `setups.help` | Save a setup from {prepare}: Save to my library. Choose takes it back to {prepare}, with the map you picked if it suits the vehicle. A friend's setup comes in with Import. | Enregistrez une configuration depuis {prepare} : Enregistrer dans ma bibliothèque. Choisir la ramène dans {prepare}, avec la carte choisie si elle convient au véhicule. Celle d'un ami arrive avec Importer. |
| `mymaps.help` | In {map}, change a map with Edit on the map, then Save to my library. Choose takes it back to {map}. A War Thunder mission you import brings its map here too. | Dans {map}, changez une carte avec Modifier sur la carte, puis Enregistrer dans ma bibliothèque. Choisir la ramène dans {map}. Une mission de War Thunder importée apporte aussi sa carte ici. |
| `missions.help` | Save a mission from {launch}: Save to my library. Choose takes it back to {launch} as it was saved; Create mission writes it at once. Created missions are in War Thunder: Single missions > User missions. | Enregistrez une mission depuis {launch} : Enregistrer dans ma bibliothèque. Choisir la ramène dans {launch} telle qu'enregistrée ; Créer la mission l'écrit tout de suite. Les missions créées sont dans War Thunder : Missions solo > Missions utilisateur. |
| `missions.needGame` | Without it, WTFTD can't create or list missions. | Sans lui, WTFTD ne peut ni créer ni lister de missions. |
| `myw.help` | Make one in {catalogue}: Make my version on a missile, bomb, rocket or torpedo. Put it on a pylon in {loadout} > click a pylon > My weapons. Aircraft and helicopters, single missions, custom vehicles on. | Créez-en une dans {catalogue} : Créer ma version sur un missile, une bombe, une roquette ou une torpille. Mettez-la sur un pylône dans {loadout} > cliquez un pylône > Mes armes. Avions et hélicoptères, missions solo, véhicules personnalisés activés. |
| `myw.toLoadout` | Open the loadout | Ouvrir l'armement |
| `myw.cdkOff` | Custom vehicles are off: your weapons can't go on a pylon until you turn them on in {where}. | Les véhicules personnalisés sont désactivés : vos armes ne peuvent pas aller sur un pylône tant que vous ne les activez pas dans {where}. |
| `myw.newTitle` | My version of {name} | Ma version de {name} |
| `myw.discarded` | Changes not saved: {name} | Changements non enregistrés : {name} |
| `myw.fixFirst` | Some values aren't valid: fix the ones in red first. | Certaines valeurs ne sont pas valides : corrigez d'abord celles en rouge. |
| `myw.badValue` | Not a valid value. | Valeur non valide. |
| `myw.advWins` | {n} advanced value(s) changed: they win over these. | {n} valeur(s) avancée(s) changée(s) : elles l'emportent sur celles-ci. |
| `myw.advSee` | See them | Les voir |
| `myw.advNone` | No value matches. | Aucune valeur ne correspond. |
| `cg.diffLabel` | Challenge level, for every challenge | Niveau des défis, pour tous les défis |
| `cg.needVehicle` | Choose a vehicle to create a challenge. | Choisissez un véhicule pour créer un défi. |

Used from the foundation's shared keys (5.4), never redefined here: `place.library`, `action.close`, `action.cancel`, `action.saveLibrary`, `action.saveTo`, `action.saved`, `action.saveChanges`, `action.rename`, `action.delete`, `action.armDelete`, `action.deleted`, `action.undo`, `action.reset`, `action.change`, `action.clearFilters`, `action.removeFilter`, `action.generate`, `action.createAgain` (Challenges keeps `cg.again` with the same text), `action.openFolder`, `action.openTab`, `action.openInDrive`, `action.openSettings`, `action.setGameDir` and `game.notFound` (through `noGameHTML`), `settings.howto`, `share.text`, `myw.modifyHint` (the Weapon catalogue's tooltip, My game's caller passes `where('myweapons')`); and from the frame: `drive.prepare` (the slot's Prepare link), `filters.open`, `nav.*`. From the shell: `share.importText`, `share.importWhere`, `share.importedHint.*`, `share.dropHint`, `share.dropImport`, `share.kind.vehicle`, `share.unknownVehicle`, `share.unknownMap`, `prompt.empty`, `vehicle.saveName`. From the Map step: `variant.saveTitle`.

### 9.2 Changed texts (key kept)

| key | EN | FR |
|---|---|---|
| `nav.myVehicles` | My setups | Mes configurations (foundation) |
| `nav.myWeapons` | My weapons | Mes armes (foundation) |
| `share.setupsHint` | Vehicle setups you saved or imported: loadout, ammunition, characteristics and cheats. | Les configurations de véhicule enregistrées ou importées : armement, munitions, caractéristiques et triches. |
| `setups.empty` | No saved setup yet. | Aucune configuration enregistrée. |
| `setups.noMatch` | No saved setup matches these filters ({n} saved). | Aucune configuration ne correspond à ces filtres ({n} enregistrées). |
| `mymaps.hint` | Maps you saved with your changes, and the ones you imported. | Les cartes enregistrées avec vos changements, et celles que vous avez importées. |
| `mymaps.empty` | No saved map yet. | Aucune carte enregistrée. |
| `missions.hint` | Missions you saved (a vehicle and a map) and the mission files created in War Thunder. | Les missions enregistrées (un véhicule et une carte) et les fichiers de mission créés dans War Thunder. |
| `missions.created` | In War Thunder (User missions) | Dans War Thunder (Missions utilisateur) |
| `missions.empty` | No mission created yet. | Aucune mission créée. |
| `combo.empty` | No saved or created mission yet. | Aucune mission enregistrée ou créée. |
| `myw.hint` | Your own versions of the game's missiles, bombs, rockets and torpedoes. | Vos propres versions des missiles, bombes, roquettes et torpilles du jeu. |
| `myw.empty` | No weapon of your own yet. | Aucune arme à vous pour l'instant. |
| `myw.modify` | Make my version | Créer ma version (foundation) |
| `myw.editTitle` | Edit: {name} | Modifier : {name} |
| `myw.editHint` | Put it on a pylon in {where}. In the game it keeps the weapon's own name. | Mettez-la sur un pylône dans {where}. En jeu, elle garde le nom de l'arme d'origine. |
| `myw.fromPackages` | From your mod vehicles | De vos véhicules mods |
| `myw.fromPackagesHint` | Brought by your mod vehicles ({where}). Any aircraft can carry them on custom pylons. | Apportées par vos véhicules mods ({where}). N'importe quel avion peut les porter sur des pylônes personnalisés. |
| `myw.original` | In the game: {value} | Dans le jeu : {value} |
| `myw.noBase` | This weapon's values aren't in the game data: update it in {where}, then try again. | Les valeurs de cette arme ne sont pas dans les données du jeu : mettez-les à jour dans {where}, puis réessayez. |
| `cg.hint` | Scored missions: a goal, a timer, a real win or loss. Your best time comes back here. | Des missions notées : un objectif, un chrono, une vraie victoire ou défaite. Votre meilleur temps revient ici. |
| `cg.level` | Level | Niveau |
| `cg.again` | Create again | Créer à nouveau |

The page texts of this place (`share.setupsHint`, `mymaps.hint`, `missions.hint`, `combo.empty`, the `*.help` keys) are this document's: the Map step's design lists other versions of `mymaps.hint`, `missions.hint` and `combo.empty`, written before the pages had a purpose line and a How it works fold; the texts above are the ones to ship.

`share.text`, `share.importWhere`, the help texts and every `{where}` text are filled from JS (1.2, 7), never through a static `data-i18n`.

### 9.3 Left in the locales, unused after the change

`setups.title`, `mymaps.title`, `missions.title`, `myw.title` (titles use `nav.*`), `setups.hidden` (the chips row says it), `library.open`, `action.load`, `library.chosen` (Choose changes page, so its toast goes), `mymaps.imported` (`library.imported` covers the three lists), `myw.saved` (now `action.saved`), `myw.open` (now `action.openTab`), `nav.setups` (already unused). Not pruned (foundation 5.3). `myw.p.reset` stays in use: it is the "As in the game" quick setting.

### 9.4 Texts elsewhere that name these tabs (for the other places' rewrite)

`editor.myVehicles` (map editor vehicle picker tab: "My setups" / "Mes configurations"), `mo.weaponsIn` and `mo.weaponsUsed` ("My weapons" FR "Mes armes"), `mo.vehicleWarning` ("Vehicles and My vehicles"), `wl.missionDone`, `wl.missionHint` (My missions, My maps, My vehicles), `uninstall.userHint` (the shell's new text), `vehicle.save` / `vehicle.saved` (now `action.saveLibrary` / `action.saved`), `combo.save`, `toast.generatedHint` (its arrows become " > "). The French ones among them still use "tu" (`toast.missingPart`): switch to "vous" in the same pass.

---

## 10. Confusing points of the inventory, fixed one by one

| # | confusing point (inventory) | fix | section |
|---|---|---|---|
| 1 | "My vehicles" holds saved setups; what you own is My hangar; "Owned only" sounds the same | named **My setups** everywhere (tab, title, share kind "Setup", prompts, toasts) | 1.1, 2.5 |
| 2 | Challenges sits under "My missions"; the user's things are in four menus | one place, My library, five tabs | 1.1 |
| 3 | The count is on the top tab "My missions", which also holds Challenges; the sub-tab has none | `#missionCount` on the My missions tab | 4.2 |
| 4 | Four verbs (Choose, Open, Load, Create mission) and the primary button moves between lists | Choose always takes the item to its Test drive step; Open and Load are gone; no primary in rows, one fixed order | 1.3, 1.5 |
| 5 | "Save this mission" is an icon-only disk in the bottom bar and the empty text points to it | Launch's worded "Save to my library"; empty texts and help name it with `where()` | 4.3, 9 |
| 6 | Share and Delete are icon-only; a single delete has no confirmation, even of a game file | worded buttons; Undo for saved lists; two clicks for files | 1.3, 1.4 |
| 7 | Three Import buttons open one dialog and the item may land on another page; drop-to-import is only in the dialog text | every destination is a tab of the same place; the shell's dialog says where each kind lands; the Import tooltip and the shell's drop overlay say the drop; Import also on Challenges | 7.1, 7.2 |
| 8 | Imported game missions spread into three lists; their Share is greyed with the reason in a tooltip | "Imported" chip in all three lists; Share explains on click | 1.3, 7.3 |
| 9 | "Open UserMissions" does nothing visible without a game folder | renamed "Open the missions folder", disabled with the shell's no-game block, error toast if the server refuses | 4.2, 8.2 |
| 10 | My vehicles is filtered by the sidebar carried over from Vehicles; only a footnote says it | chips row with "{shown} of {n} shown", Clear filters, "Same filters as Test drive > Vehicle" | 2.2 |
| 11 | Challenges: the vehicle slot looks like a card and navigates away | the slot says "Change" (to Step 1) beside the vehicle and "Prepare" (to Step 2) beside the setup summary, like Launch's recap | 6.2 |
| 12 | Challenges: why Create mission is disabled shows only in a tooltip | "Choose a vehicle to create a challenge." line and the "For: ..." chip in the row | 6.2 |
| 13 | Challenges: difficulty applies to all rows, map per row, neither said | "Challenge level, for every challenge" (and not "Difficulty", Launch's word); visible "Map" label per row | 6.2 |
| 14 | Saved variant rename is an icon-only sliders button; Share and Delete in My maps icon-only | worded Rename, Share, Delete with the `edit`, `share`, `trash` icons | 3.2 |
| 15 | Deleting a saved map has Undo in the map dialog, none in My maps | Undo in My maps too | 3.3 |
| 16 | The bar's disk saves a whole mission, the map dialog's Save saves a map: two "save" meanings | one verb "Save to my library", the toast names the tab it went to ("Saved to {name}: {item}") with "Open {name}" | 1.5 |
| 17 | My weapons can only be used from another page; the path is only in the hint | "Open the loadout" in the head; the path in How it works | 5.2 |
| 18 | Modify / My weapons show even when custom vehicles are off | My weapons shows the "Custom vehicles are off" note with Open Settings (on its Custom vehicles section) | 5.2 |
| 19 | Deleting a My weapon is instant, icon-only, no undo | worded, Undo 10 s | 5.2 |
| 20 | Weapon editor: Cancel, X and Esc discard silently; Enter submits through the header X and loses edits | X/Cancel are not submit buttons, Enter saves; closing with changes gives Undo | 5.3 |
| 21 | Advanced editor: an invalid value only turns red and Save keeps the last valid one; "Advanced wins" is only in the hint | message under the field, Save refused with a line in the foot until fixed; the "advanced values win" line in Simple with See them | 5.3 |
| 22 | The sliders icon means Modify, the weapon editor and comparisons | `edit` icon for Edit, Make my version, Rename (foundation 4.4) | 5.2, 5.3 |
| 23 | Developer naming / wrong text: the Advanced list says "No vehicle matches these filters." | "No value matches." | 5.3 |
| 24 | Footer Save, loadout Save and bar Save: three save icons for three lists | worded saves, each toast names its tab (shared with Test drive) | 1.5 |
| 25 | Name prompt has no X; Import/Share dialogs use the share icon for Import | the shell's dialogs: prompt X, `import` icon, a Rename prompt's button says Rename | 7.1, 7.4 |
| 26 | Challenges "Play again" ends up reading "Create mission" after use | "Create again", and `generate` restores the button's own text (foundation 6.3) | 6.3 |
| 27 | (found here) long dashes shown in the UI: empty Best time cell, Advanced root block | the root block reads "-"; the empty Best time cell keeps the table "no value" glyph of every table (foundation 5.3) | 8.4, 8.5 |
| 28 | (found here) My vehicles' unlabelled check mark marks every setup of the picked vehicle | kept, with its words "Vehicle chosen": it marks the vehicle, and now says so; My maps' mark reads "Chosen" | 2.2, 2.5 |
| 29 | (found here) the weapon editor's "Nothing changed" toast sits under the dialog's backdrop | the line in the editor's foot | 5.3 |

---

## 11. Deviations from the foundation

None left. The five deviations of the first version are now the foundation's own rules or were dropped by the lead: Rename only where it exists today (My maps, decisions Q1; foundation 5.1), Import on Challenges (foundation 3.3), Choose on My maps showing the map in the Map panel (foundation 2.5, 6.3), the worded Reset (foundation 4.11), and "Open {name}" on every save toast (`action.openTab`, foundation 5.4).

---

## 12. Open questions and risks

### 12.1 Open questions, answered (`decisions.md`)

- Q1 Rename on My setups and Saved missions: not added; only My maps rows have Rename.
- Q2 Bulk delete: stays on created missions only.
- Q3 Share for My weapons: no.
- Q4 The check mark on My setups: kept, with its label "Vehicle chosen" / "Véhicule choisi"; no new tracking of which setup was chosen.
- Q5 "Open the loadout": `goStep('prepare', { section: 'loadout' })` (foundation 2.5).
- Q6 Filter chips on My setups: the chips renderer takes its target element (foundation 4.6).
- Q7 "Open {name}" on every save toast: yes, `action.openTab`.
- Q8 Arming helper and no-game block: the shell's `armed()` and `noGameHTML()` (foundation 4.15, 3.5).
- Q9 My maps Choose: `openMapDialog` renders the Map panel (foundation 6.3); final call in 8.3.

Still open: nothing.

### 12.2 Risks

- `#missionCount` moves into a subtab: every count writer is unguarded (`textContent` of null throws and stops a load chain), so the id must exist exactly once (test 8.9-1).
- Choose now changes the page: every handler goes through `goStep`, which opens the picked vehicle before the page shows; a handler that loads a setup or mission first (`applyCombo`, `openVehicle(..., { select: true })`, `setupForScenario`) awaits it before `goStep`, or the step shows the previous pick.
- Undo pushes into the live array through a getter; lists replaced meanwhile (`refreshSetups`, `addImportedMissions`) are handled, but a page reload during the 10 s loses the Undo (the delete is already saved, as intended).
- Delayed clean-up of an imported mission: closing WTFTD within 10 s of deleting its last entry leaves its scenario in the Map step until it is imported again and deleted.
- Enter in the weapon editor now saves instead of discarding: a user pressing Enter to "confirm a value" gets a save (validated); the search field is excluded. The dialog's `returnValue` must be reset on open and `close('ok')` used after a save, or the discard toast misfires.
- `myw.modifyHint` has a `{where}` placeholder: the Weapon catalogue's caller (weapons.js, My game) must pass `where('myweapons')`, or the tooltip shows "{where}".
- Texts with `{where}` cannot be set through static `data-i18n` (i18n.js has no placeholder support): they are filled by each page's render function.
- `share.importedHint.challenge` and the `cg.*` keys are checked by test_challenges with identical placeholders in all 11 locales: the shell writes the import hints in one commit, the `cg.*` changes here add no placeholder.
