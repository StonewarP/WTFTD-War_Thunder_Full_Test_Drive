# Test drive - steps 3 Map and 4 Launch (direction D)

Place designer's document. Scope: the Map step (map list, kinds, search, fit for the vehicle, variants and choosing, map settings, saved maps), the map editor dialog and how it is reached, the Launch step (recap, mission options, Save to my library, Create mission, Open War Thunder, where the mission is in game, what happens after).

Built on `foundation.md` (place name "Test drive", page names `maps` and `launch`, step bar with id `pickbar`, `renderPickbar()`/`renderLaunch()`, `goStep()` and `toPicked()` (2.5), the Test drive foot `.td-foot` (3.2), the no-game sentence and button (3.5), toasts drawn in the topmost dialog (4.14), the destructive rule (4.15), the shared keys and the vocabulary of section 5). Revised after the harmony review (`review.md`) and the lead's calls (`decisions.md`, which win over this document). Read against today's code at 896c77e: `web/maps.js` (all), `web/editor.js` (open, toolbar, keys, close, configure), `web/app.js` (showView, AI mode, missionPayload, generate, launchGame, promptText), `web/library.js` (My maps, saveCombo, applyCombo, My missions), `web/index.html` (`#view-maps`, `#dlgMap`, `#dlgMission`, `#dlgEditor`, `#pickbar`), `web/app.css` (maps, pickbar, editor), `web/locales/en.json` and `fr.json`, `wtftd/server.py` (`open-folder`). Mockup: `DLancer.dc.html` (French copy).

Deviations from the foundation or the mockup are marked **Deviation** with the reason.

---

## 1. Decisions at a glance

| Topic | Decision | Why |
|---|---|---|
| Map dialog `#dlgMap` | Gone. Its content becomes the **map panel**, a sticky column right of the map grid (`#mapSide`, holding the moved `#mapDlgName` and `#mapDlgBody`) | The mockup shows the map's settings beside the grid; one place for the choice, no dialog over a page |
| Tile click | **Chooses** the map (its best variant for the vehicle) and shows it in the panel; the panel's rows change the variant (decisions TM Q1) | Today a click only opens a dialog and the user must still press Choose (inventory maps Confusing 2) |
| Map kinds | One segmented choice with counts: **Test drive maps / Ground battles / Other maps / My maps** | The mockup; today's three stacked sections become one choice, and "My maps" is reachable where maps are chosen |
| Vehicle type | Switch **For {vehicle}** (auto-on as today) and, when it is off, a **Vehicle type** select (All types, Ground, Aircraft, Helicopter, Ship, Boat) | Keeps today's six kind filters (no lost feature) while following the mockup's single switch |
| Variants | Radio rows in the panel; saved maps sit under their game variant | Choosing is the row itself; actions act on the chosen one |
| Map settings | A fold in the panel, title **Map settings**, summary always visible; one global set for every map, as today, and the page says so (decisions TM Q2); Time of day becomes a select | Visible as soon as a map is chosen (Confusing 3); "Settings of {name}" lied about being per map (Confusing 4) |
| Saving a map | **Save to my library** always shown for a chosen game variant (disabled with the reason on screen when nothing changed); **Update**, **Rename**, **Delete** for a chosen saved map (Update keeps today's word, decisions TV Q7) | Confusing 6 and 7 |
| Map editor | Stays a full-window dialog, same ids, always over step 3; two doors: **Edit on the map** in the panel (with the **Create my map** tile) and Prepare's **Set it on the map** (`goStep('maps')`, then the same door) | Its internals work; only entries, words and three behaviours change |
| Launch page | New `#view-launch`: recap of the vehicle and the map (each row with "Change" and "Remove" in words, the setup summary with its own "Prepare" link), **Mission options** fold (the moved `#missionDlgBody`), the "In War Thunder" line, foot [Back] ... [Save to my library] [Create mission] | Replaces the floating bar, its unlabelled gear and disk (Confusing 1, 9, 10) |
| Mission options | Two groups: **This mission** (title, file name, description) and **Every mission** (type, difficulty) | Today the dialog mixes per-pair and global values without saying so |
| After Create | The Launch page shows "Mission created", the file, where it is in game, [Open War Thunder] [Open the missions folder]; if the setup changes afterwards it says so and Create becomes primary again | The mission in game must match what the page shows |
| Toast after Create | Only when Create runs from another page (My hangar, Best vehicles, My missions, Challenges): [Open War Thunder] primary and [Open in Test drive] (foundation 2.5) | On Launch the page itself shows the result |
| Going to a step | Every jump to `prepare`, `maps` or `launch` in this place goes through `goStep()` (foundation 2.5); the vehicle row's Change is an Open (Step 1 preview) | One helper, no flash of the previous vehicle |

---

## 2. Step 3 - Map (page `maps`, `#view-maps`)

### 2.1 Layout (desktop, 1220 px and wider)

```
+-- top bar: WTFTD | [Test drive] My library  In battle  My game  Mods | Search a vehicle (Ctrl K) | Game | Data | ... +
+-- step bar: (v) Vehicle   >  (v) Prepare          >  (3) Map                 >  (4) Launch                   +
|             Leopard 2A6      Stock, 3 cheats          Afghanistan, Ground       Create the mission and play  |
+------------------------------------------------------------------------------------------------------------- +
| Choose the map                                                                                               |
| The game's test drive maps, its battle maps, or a map of your own.                                           |
|                                                                                                              |
| [Test drive maps 41 | Ground battles 12 | Other maps 96 | My maps 2]  (o) For Leopard 2A6   [Search a map...] |
| The game's test drive and test flight missions, with their targets.                                          |
|                                                                                                              |
| +-----------+ +-----------+ +-----------+ +-----------+    +-- map panel (sticky) ----------------------+  |
| | thumbnail | |#thumbnail#| | thumbnail | | thumbnail |    | [ thumbnail 16:9 ]                          |  |
| | Tunisia   | |Afghanistan| | Sinai     | | Poland    |    | Afghanistan                        (G)(A)  |  |
| | (G) 1 var.| |(G)(A) 3 v.| | (G) 2 var.| | (G) 1 var.|    |                                             |  |
| +-----------+ |[v Ground] | +-----------+ +-----------+    | VARIANT                                     |  |
|               +-----------+                                | (*) Ground . Test drive                     |  |
| ...                                                        |     [Targets of USSR] [Ground start]        |  |
|                                                            | ( ) Aircraft . Test flight                  |  |
|                                                            |     [Air start] [! Not made for this veh.]  |  |
|                                                            |   ( ) * Night ambush  from Ground, 5 changes|  |
|                                                            | ------------------------------------------- |  |
|                                                            | > Map settings   Night . Rain . Enemies: ...|  |
|                                                            | ------------------------------------------- |  |
|                                                            | UNITS AND ROUTES           As in the scenario|  |
|                                                            | [Edit on the map]                           |  |
|                                                            | ------------------------------------------- |  |
|                                                            | [Save to my library]                        |  |
|                                                            | Nothing changed yet: edit the map or its    |  |
|                                                            | settings first.                             |  |
|                                                            +---------------------------------------------+  |
| -- foot (sticky) -------------------------------------------------------------------------------------------- |
| [< Back]                                                               Choose a map first. [Review and launch >] |
+--------------------------------------------------------------------------------------------------------------+
```

`(o)` is a switch, `(*)` / `( )` radio rows, `#...#` the chosen tile (accent border + ring, chip with check and kind as today), `(G)(A)` kind icons.

When the For switch is off (or no vehicle is picked), the bar shows the select in its place:

```
[Test drive maps 41 | Ground battles 12 | Other maps 96 | My maps 2]  ( ) For Leopard 2A6  Vehicle type [All types v]  [Search a map...]
```

With no picked vehicle the switch is not shown at all (today's 'For {vehicle}' button also needs a vehicle) and the select is always there.

### 2.2 Order and contents

1. **Page head** (foundation 3.1, the Test drive step exception): `h2` "Choose the map" / "Choisissez la carte" (`maps.title`) and one purpose sentence. No page actions (import and folder actions live in My library).
2. **Bar** `.mp-bar`, left to right:
   - Kind choice `.seg` `#mapSecs` (new element): Test drive maps, Ground battles, Other maps, My maps; each with its count (`.tab-count` look inside the button) for the current fit and search. Exactly one active. **Ground battles** and **Other maps** carry a `Beta` badge (`.tagx`) after the label.
   - `#mapKinds` (kept id, new content): the **For {vehicle}** switch (`.switch`, only with a picked vehicle) and, when it is off or there is no vehicle, **Vehicle type** select.
   - Search `#mapSearch` (kept), right-aligned, 260 px.
3. **Kind description**: one muted line under the bar, the active kind's sentence (`maps.officialHint`, `maps.battlesHint`, `maps.othersHint`, `maps.mineHint`). Today the Beta warning shows only as a section hint.
4. **Content**: `.mp-layout` grid: `#mapGrid` (left, tiles) and `#mapSide` (right, the map panel).
5. **Foot** `.dr-foot.td-foot` (foundation 3.2): [Back] ghost left (`goStep('prepare')`, which falls back to Vehicle when no vehicle is picked), the reason line, [Review and launch] primary `btn-lg` right (`goStep('launch')`).

### 2.3 Every control

| Control | EN | FR | Where | Behaviour |
|---|---|---|---|---|
| Kind: test drive | Test drive maps | Cartes de test drive | bar, 1st | maps with at least one non-free scenario (today's "Official" section) |
| Kind: battles | Ground battles `Beta` | Batailles terrestres `Bêta` | bar, 2nd | free scenarios with a battle layout |
| Kind: others | Other maps `Beta` | Autres cartes `Bêta` | bar, 3rd | bare free scenarios |
| Kind: mine | My maps | Mes cartes | bar, 4th | saved and imported maps (`S.variants`) as tiles |
| Fit switch | For {vehicle} | Pour {vehicle} | bar | on = `MP.kind = 'fit'`; on by itself when Map opens with a picked vehicle until the user changes it once (`MP.touched`, as today) |
| Vehicle type | Vehicle type: All types / Ground / Aircraft / Helicopter / Ship / Boat | Type de véhicule : Tous les types / Terrestre / Avion / Hélicoptère / Navire / Bateau | bar, when the switch is off | `MP.kind = '' or kind`; Helicopter keeps including drone scenarios (`ucav`) |
| Search | placeholder "Search a map..." | "Rechercher une carte..." | bar right | map name, level id, scenario title (as today) |
| Map tile | (map name on the picture), kind icons, "1 variant" / "{n} variants", chip "(check) Ground" when chosen | idem | grid | click = choose (2.5); tooltip "Choose {name}" |
| Saved map tile | name with star, "from {scenario}", "{n} changes", "imported" pill | idem | My maps kind | click = choose that saved map |
| Create my map tile | Create my map / "From {name}: targets, routes, enemy waves" or "Choose a game map to start from" | Créer ma carte / "À partir de {name} : cibles, routes, vagues d'ennemis" ou "Choisissez une carte du jeu comme départ" | last tile of the My maps kind, dashed | see 2.7 |
| Variant row | kind icon, kind, scenario title, chips (tags, Targets of {nation}, Ground/Air start, Domination side/layout or Bare map, Not made for this vehicle, Map not installed) | idem | map panel | click = choose; chosen = selected row (accent border + ring, radio filled); not installed = disabled, with today's words "Map not installed" (what the game does with it is checked in game first, 8.1) |
| Saved map row | star, name, "from {scenario}", "{n} changes", "Not saved" warn chip when changed since saved | idem | map panel, indented under its game variant | click = choose |
| Map settings fold | Map settings / summary | Réglages de la carte | map panel | 2.6 |
| Enemy units | As in the scenario / Don't shoot back / Shoot | Comme dans le scénario / Ne ripostent pas / Tirent | Map settings | `.seg` (3 options), unchanged values |
| Time of day | select: As scenario, Day, Morning, Noon, Evening, Dusk, Dawn, Night | Comme le scénario, Jour, Matin, Midi, Soir, Crépuscule, Aube, Nuit | Map settings | was 8 seg buttons; 8 options in a form field make it a select (foundation 4.10) |
| Weather | select: As scenario + 11 weathers | idem | Map settings | unchanged |
| Units summary | "As in the scenario" or "{n} changes" | "Comme dans le scénario" ou "{n} modification(s)" | Units and routes | `editCount(sid)` |
| Edit on the map | Edit on the map | Modifier sur la carte | Units and routes | opens the editor on the chosen variant (`data-medit` or `data-mvedit`) |
| Unsaved elsewhere warning | "Unsaved changes on {name}: editing this map replaces them." + [Back to {name}] | "Changements non enregistrés sur {name} : modifier cette carte les remplace." + [Revenir à {name}] | Units and routes, warn line | 2.8 |
| Save (game variant) | Save to my library (`action.saveLibrary`), tooltip "Save to My maps" (`action.saveTo`, shared key) | Enregistrer dans ma bibliothèque, tooltip "Enregistrer dans Mes cartes" | Save row | the shell's Name prompt "Name of this map" (`variant.saveTitle`), then toast "Saved to My maps: {item}" (`action.saved`, `{name}` = `t('nav.myMaps')`) with [Open My maps] (`action.openTab`); disabled with the line "Nothing changed yet: edit the map or its settings first." |
| Update (saved map) | Update (`variant.update`, unchanged) | Mettre à jour | Save row | overwrites the saved map, same toast `action.saved`; disabled with "No unsaved change." |
| Rename | Rename (edit icon, `action.rename`) | Renommer | Save row, saved map only | the shell's Name prompt with `action.rename` as its button |
| Delete | Delete (trash icon, `action.delete`) | Supprimer | Save row, saved map only, not for imported maps (their clean-up lives in My library, decisions TM Q8) | deletes at once, toast "Deleted: {name}" (`action.deleted`) with Undo (`action.undo`) for 10 s (foundation 4.15) |
| Saved state chip | "Saved in My maps" (ok) / "Not saved" (warn) | "Enregistrée dans Mes cartes" / "Non enregistrée" | Save row head | tells where the map is kept (`maps.savedIn`, `{name}` = the tab label) |
| Back | Back (`drive.back`) | Retour | foot left | `goStep('prepare')` (`data-go="prepare"`) |
| Next | Review and launch (`drive.next.launch`) | Vérifier et lancer | foot right, primary | `goStep('launch')` (`data-go="launch"`); disabled with "Choose a map first." beside it when no map is chosen |

### 2.4 Empty states

| Case | Sentence | Button |
|---|---|---|
| Search finds nothing in the kind | No map matches this search. | Clear the search |
| Fit is on and the kind has none for the vehicle | None of these maps is made for {vehicle}. | Show every vehicle type (turns the switch off) |
| My maps kind, nothing saved | No saved map yet. (`mymaps.empty`, My library's text) | the Create my map tile stands next to the sentence |
| Map panel, nothing chosen or shown | Choose a map: its variants and settings show here. | none (the grid is the fix) |
| Map panel shows a map that is not the mission's (opened from a link) | Not your mission's map yet: choose a variant to use it. | none (the rows are the fix) |
| No game folder (no thumbnails, levels unknown) | thumbnails fall back to the plain tile (class `none`, as today) | - |

Today the Maps empty state says "No vehicle matches these filters." (`results.empty`): a bug fixed by `maps.none`.

### 2.5 Choosing a map: one click

Decided (decisions TM Q1): a tile click chooses the map. The step bar shows the choice, the panel shows the variants to change it.

- Tile click `[data-mmap]` calls new `chooseMap(map)`: `MP.map = map`; the variant is `bestScenario(map)`: the already chosen variant when it is on this map, else the first installed one in the panel's order (fits the vehicle first, then game test drive scenarios before free ones, then battle layout, then side). Then `setupForScenario(s.id)` (unchanged function, same pick, same edits rules). With no installed variant, it only shows the panel (rows disabled, "Map not installed").
- Saved map tile `[data-mvtile]` calls `setupForScenario(sv.sid, sv.id)` and shows its base map in the panel.
- In the panel, a click on another row chooses it (existing `[data-mpick]` / `[data-mvar]` handlers, unchanged).
- Opening the step: `openMapsView()` sets `MP.map` to the chosen map (so the panel shows the mission's map) and, unless the user picked a kind this session (`MP.secTouched`), selects the kind that holds the chosen map (My maps when a saved map is chosen).
- `openMapDialog(map)` keeps its name and callers (history.js `mbFollow`, library.js My maps): it shows that map in the panel **without choosing it** (foundation 2.5: Open shows, Choose changes the mission) and scrolls the panel into view. Its first line is `if ($('#view-maps').classList.contains('hidden')) await goStep('maps');`, so it works whether or not its caller went to the step first (callers written as `await goStep('maps'); openMapDialog(map)` lose nothing); `MP.map` is set after the step's open hook, which would otherwise put back the chosen map.

Why it is clearer: the tile is the choice, the panel says what was chosen and how it is set, and nothing opens over the page.

### 2.6 Map settings fold

- Markup: `<details class="step" data-mfold="set">` rendered inside `#mapDlgBody` by `mapSettingsHTML()`; head = "Map settings" + summary (13 px muted, ellipsis) + chevron; body = the three fields.
- Summary (`mapSetSum()`, new, also used by the Launch recap): the non-default values joined with " · ": time, weather, "Enemies: {value}"; all default reads "As in the scenario". Examples: "As in the scenario"; "Night · Rain · Enemies: don't shoot back".
- Open state is kept in memory (`MP.setOpen`, folded the first time; foundation 4.12): the panel is re-rendered on every change, so a capture `toggle` listener on `#mapDlgBody` stores it (`toggle` does not bubble).
- One set for every map, as today (decisions TM Q2: `wtftd.mapset` is not made per map). The rule, one line under the title (`mapset.hint`): "Kept when you choose another map. A saved map brings its own; leaving it puts them back as in the scenario." This is exactly today's behaviour (`pickScenario`), now said.
- Shown only when a variant of the shown map is chosen; otherwise `mapset.pickFirst` (text fixed: it named "targets", which are no longer there).

**Deviation from the mockup** (accepted, decisions TM Q5): the mockup's settings card lists "Difficulty" and "Targets: Vehicles of BR 12.0 to 14.0". Difficulty is a mission option for every mission (Launch > Mission options); "Targets by BR" is the editor's Vehicles by BR, summarised here by "Units and routes: {n} changes". Showing them twice would make two places to change one value.

### 2.7 Create my map

The dashed tile at the end of the My maps kind (and the only tile when nothing is saved), from the mockup.

- A game variant is chosen: sub "From {name}: targets, routes, enemy waves"; click = `openEditor()` on it (same as Edit on the map). After Done, the panel's Save row shows "Not saved" and Save to my library.
- A saved map is chosen: sub "From {base scenario}"; click chooses the base game variant first (today's `pickScenario` clears that variant's edits and resets the settings, as when choosing it by hand), then opens the editor. A copy of a saved map ("Save as a new map") is not added (decisions TM Q11: a new feature).
- Nothing chosen: sub "Choose a game map to start from"; click switches the kind to Test drive maps and toasts "Choose the map to start from, then Edit on the map."

### 2.8 Unsaved edits on another map

Edits live in one object per setup (`S.cfg.edits`, one scenario at a time). Choosing map B keeps map A's unsaved edits, but opening the editor on B replaces them (`edEdits()` resets edits whose `sid` differs). Today this happens silently. In the Units and routes section of B, when `S.cfg.edits` has changes for another scenario that no saved map holds (`sameEdits` against `S.variants`), a warn line says so with [Back to {A}] (`data-mpick` of A). The data model is not changed.

### 2.9 Narrow windows (foundation 3.6)

- Below 1100 px (the foundation's content breakpoint): one column; the map panel goes above the grid (`order: -1`, not sticky) so the choice is seen first; a tile click scrolls it into view.
- 760 px and less: the step bar shows number + name only, so the Map step's value (`savedVariant()?.name` or `scenarioName`, with "Not made for this vehicle" in warn colour) shows as a muted line above the kind bar; the bar wraps (kind choice on its own row, scrolling sideways like the foundation's sub-bar); tiles `minmax(160px, 1fr)`; the foot keeps Back and Next, the reason line goes above them.

---

## 3. The map editor (dialog `#dlgEditor`)

### 3.1 How it is reached

The editor always opens over step 3 (decisions TV Q8, review issue 12). Two doors, both on the Map step or into it:

| From | Control | Opens on |
|---|---|---|
| Map panel > Units and routes | Edit on the map | the chosen variant (game or saved) |
| My maps kind | Create my map tile | 2.7 |
| Prepare > Fuel and start (`try-vehicle-prepare.md`) | Set it on the map | `goStep('maps')`, then the same path as Edit on the map: `setupForScenario(S.pick.scenario, S.pick.variant)` then `openEditor()`; with no map picked it lands on the Map step, where the panel asks to choose one |

Nothing else opens it (the drawer's dead `editor` action stays dead). Launch's map row goes to the Map step, it does not open the editor.

### 3.2 What stays exactly as is

Full-window dialog and every id (`#dlgEditor`, `#edTools`, `#edCanvas`, `#m3Canvas`, `#edInspector`, `#edList`, `#edMenu`, `#edHint`, `#edMapHint`, `#m3Status`, `#edChanges`, `#edCancel`, `#edDone`, `#edAddN`, `#ed3d`, `#edZones`, `#edScenery`, `#edPaste`, `#edFitMap`); the map drawing, gestures, keyboard (W/A/S/D by key position, Ctrl+C/V/D/A, Del), right-click menu, inspector for start, zones, units, templates, assets, several units; routes; waves; vehicle picker; AI shooting; Vehicles by BR; BR-following units; 3D view; units list; the edits format (`{sid, units, add, player, areas, ai, autoBR, waveLoop}`) and every server call. They work; the redesign only moves the door.

The editor's toasts (copied, paste, Vehicles by BR applied, units following, and the new Reset Undo and 3D message) are drawn inside the editor, above its backdrop, by the foundation's `toast()` rule (4.14). Today they are hidden under the dialog and their buttons are dead.

### 3.3 What changes (words and three behaviours)

```
+-- (map) Map editor: Afghanistan                         5 changes  [Cancel] [Done] --+
| [Select] | New units: [Ground][Aircraft][Ship][Asset]  x[1] per click  [Enemy|Ally]   |
|          | [Fit] [Whole map] [Zones]  2D (o) 3D  [Scenery] [Paste] [Reset the map]     |
| +-- map canvas --------------------------------------------+ +-- inspector --------+ |
| |                                                           | | ...                 | |
```

| # | Change | EN | FR | Why |
|---|---|---|---|---|
| 1 | Title names the map: new `<span id="edMapName">` after the title, filled in `openEditor()` with `mapName()` | Map editor: {map} | Éditeur de carte : {map} | the button says "Edit on the map"; "Scenario editor" was a third word for the same thing |
| 2 | Done: label `action.done` (shared, replaces `editor.done`), tooltip | Done / Keep the changes (Esc) | Terminé / Garder les changements (Échap) | Esc already acts as Done (I593): now said |
| 3 | Cancel tooltip | Put the map back as it was when the editor opened | Remettre la carte comme à l'ouverture de l'éditeur | Cancel is the only revert |
| 4 | Esc while typing in an inspector field leaves the field (`blur`, `preventDefault`) instead of closing the editor | - | - | foundation 2.6; today Esc in a field closes the editor |
| 5 | Toolbar label before the add buttons; visible "per click" after the count | New units / per click | Nouvelles unités / par clic | the count and Enemy/Ally only apply to new units (Confusing 14) |
| 6 | Reset becomes "Reset the map" and gives a 10 s Undo toast ("Every change of this map removed" + Undo, `action.undo`), drawn inside the editor (foundation 4.14) | Reset the map | Réinitialiser la carte | it wiped every edit without asking (Confusing 12, foundation 4.15) |
| 7 | Right-click "Configure · Loadout" and the inspector's Configure | Edit loadout (`editor.configure`, foundation) | Modifier l'armement | foundation 5.1 |
| 8 | Wave block end setting names its scope | After the last wave (whole map) | Après la dernière vague (toute la carte) | one value for the map, shown on each enemy (Confusing 17) |
| 9 | Vehicles by BR names its scope | Vehicles by BR (whole map) / Vehicles by BR (selection) | Véhicules par BR (toute la carte) / (sélection) | two places, one name (Confusing 18); a single unit uses the vehicle picker's BR range |
| 10 | Vehicle picker tab "My vehicles" | My setups | Mes configurations | foundation 5.2 |
| 11 | Vehicle picker shows the global Game mode control (AB / RB / SB), label `filters.gameMode`, tooltip `filters.gameModeHint` (the one tooltip of every instance), bound to `S.f.brMode` through `setFilter({brMode})`; the BR chip and Vehicles by BR say "(RB)" | Game mode | Mode de jeu | the picker's BR followed an invisible sidebar control (Confusing 20); it is one of the global control's instances (foundation 4.16) |
| 12 | 3D that cannot start says why: no WebGL2 -> toast "3D needs WebGL2 and War Thunder's folder." (inside the editor, 4.14); ground or objects load error -> the same text in `#m3Status` | - | - | the switch flipped back silently (Confusing 21) |
| 13 | AI unit loadout: the drawer opens as the side panel over the Map step (foundation 6.2, `body.ai-on`), banner and [Cancel] [Apply to the unit] as today; Esc = Cancel through `aiEnd`. Meanwhile the place tabs and the step bar are inert and `#search` is disabled; Ctrl K does nothing; any programmatic page change (a toast's "Open {name}", "Open in Test drive", `goStep`) means Cancel and stays on Map, so the editor comes back over step 3 (foundation 6.1 item 1) | - | - | the map dialog no longer needs hiding; every exit returns to the editor, never over another page |
| 14 | The editor's own resets of one thing (a zone, the start position, a unit's loadout: inspector buttons and right-click items, today "Back to stock" `mods.reset`, editor.js:1112, 1150, 1407, 1428, 1570) read "Reset" (`action.reset`, shared); the unit loadout's icon-only reset (editor.js:1570) gets this word as a ghost `btn-sm`. The vehicle picker's "Reset filters" (`filters.reset`, editor.js:1554) reads "Clear filters" (`action.clearFilters`, shared) | Reset / Clear filters | Réinitialiser / Effacer les filtres | foundation 5.1 and 5.4: one key per action; "Back to stock" said nothing about a zone or a start position |

Kept on purpose:
- Esc with nothing to cancel still closes the editor and keeps the edits (= Done). Making it Cancel would lose work on a reflex key; the tooltip now says it.
- Placing at a precise point stays in the right-click menu; the hint line already lists "right click: actions" (Confusing 15; the 3D right drag goes to the in-game checks, 8.1).
- Route drawing stays mode based; the hint line during route mode already says how to finish (Confusing 16).
- Template and run-time units keep their note (Confusing 23): the rule is the game's.
- Keyboard panning by key position stays, said in the hint line (Confusing 22).
- The label "Reset the map" names its object, like "Clear filters" (the verb is the foundation's Reset; foundation 5.1 names this label and its key `editor.reset`).

---

## 4. Step 4 - Launch (new page `launch`, `#view-launch`)

### 4.1 Layout

```
+-- step bar: (v) Vehicle  >  (v) Prepare  >  (v) Map  >  (4) Launch: Create the mission and play ---------+
| Launch the mission                                                                                       |
| Check your mission, then create it: War Thunder lists it in its user missions.                          |
|                                                                                                          |
| +-- Your mission -------------------------------------------------------------------------------------+ |
| | [pic]  VEHICLE   Leopard 2A6                                                    [Change] [Remove]     | |
| |                  Main battle tank . Stock, 3 cheats, 2 characteristics changed   Prepare              | |
| | [map]  MAP       Afghanistan                                                    [Change] [Remove]     | |
| |                  Ground . Night . Rain . Enemies: don't shoot back . 5 changes                        | |
| |                  [! Not made for this vehicle]  [Choose a map for this vehicle]                       | |
| +------------------------------------------------------------------------------------------------------+ |
|                                                                                                          |
| > Mission options        Test Drive: Leopard 2A6 - Afghanistan . Chosen in the game at launch            |
|                                                                                                          |
| In War Thunder: Single missions > User missions > Test Drive: Leopard 2A6 - Afghanistan                 |
|                                                                                                          |
| -- foot (sticky) ---------------------------------------------------------------------------------------- |
| [< Back]                                    Choose a map first.   [Save to my library]  [Create mission]  |
+----------------------------------------------------------------------------------------------------------+
```

After Create mission (the setup unchanged since):

```
| +-- (check) Mission created  (green: --ok border, --ok-soft fill) -------------------------------------+ |
| | Mission created: wtftd_germ_leopard_2a6.blk                                                           | |
| | In War Thunder: Single missions > User missions > Test Drive: Leopard 2A6 - Afghanistan              | |
| | Custom vehicle files written: 3.  Sight "x" installed for Leopard 2A6.                                | |
| | [> Open War Thunder]   [Open the missions folder]                                                     | |
| +------------------------------------------------------------------------------------------------------+ |
| foot: [< Back]                                                  [Save to my library]  [Create again]   |
```

When War Thunder is running, [Open War Thunder] is replaced by the status pill "War Thunder is running" (same as the top bar); the card says nothing more about the running game until that is checked in game (8.1). After a change to the vehicle, map, settings or options, the card turns warn: "You changed the mission since it was created: create it again to play these changes." and the foot's button is back to the primary [Create mission].

Mission options open:

```
v Mission options                                   Test Drive: Leopard 2A6 - Afghanistan . Arcade
  THIS MISSION   Kept for this vehicle and this map. Automatic until you type.
  Mission title (shown in game)   [ Test Drive: Leopard 2A6 - Afghanistan          ]  (placeholder = automatic)
  File name                       [ wtftd_germ_leopard_2a6                         ]  (placeholder)
  Description                     [                                                ]
  EVERY MISSION  Used for every mission you create, until you change them.
  Mission type                    [ Single mission (recommended)  v ]
  Difficulty                      [ Chosen in the game at launch  v ]
    (when one is chosen) Picked here, the game no longer asks at launch ... (dot) marks a changed setting.
    [preset selects ...] [preset switches ...] [Reset]
```

### 4.2 Order and contents

1. Page head: "Launch the mission" / "Lancez la mission" (`launch.title`, the foundation's Test drive step title, 3.1) + purpose (`launch.purpose`).
2. **Your mission** card `#launchRecap` (rendered by `renderLaunch()`): two rows reusing today's `.pk-slot` markup (`data-pk="vehicle|map"`, role button, Enter works). Each filled row ends with a worded "Change" (`action.change`) and a ghost `btn-sm` "Remove" / "Retirer" (`data-pk-clear`, `action.remove`; no icon-only X, foundation 4.4). "Change" changes the thing it names (foundation 6.3); a click on the row does the same as its Change.
   - Vehicle row: picture, VEHICLE label, name, class, then the setup summary from `prepSummaries(v, d, c)` (the only source of a setup's summary, foundation 2.4) followed by a link "Prepare" / "Préparer" (`drive.prepare`, `data-go="prepare"`: `goStep('prepare')`). Change: Step 1 with the preview on the picked vehicle (an Open, as today: `showView('vehicles'); openVehicle(S.pick.vehicle)`). Empty: "Choose a vehicle", click: Step 1 with `#search` focused.
   - Map row: thumbnail (lazy, `observeThumbs`), MAP label, saved map name or scenario name, then kind, "from {scenario}" for a saved map, `mapSetSum()`, "{n} changes". Change: `goStep('maps')`. Empty: "Choose a map", same click. When it does not fit the vehicle: warn chip "Not made for this vehicle" + [Choose a map for this vehicle] (`data-pk-fit`: the fit switch on, then `goStep('maps')`).
3. **Mission options** `<details class="step" id="launchOptions">`: summary = the title that will be used (typed or automatic) · difficulty ("Chosen in the game at launch" or Arcade / Realistic / Simulator). Body = `#missionDlgBody` moved from `#dlgMission`, rendered by `renderMissionDialog()` in the two groups above. "Difficulty" is the game's word for Arcade / Realistic / Simulator; Challenges calls its own setting "Challenge level" (foundation 5.2), so the two never read alike.
4. **In War Thunder** `#launchWhere`: before creation one muted line (`drive.where`); after creation the created card.
5. **Foot** `.dr-foot.td-foot` (foundation 3.2, same slots as Prepare): left [Back] (`data-go="maps"`); right group: the reason line, [Save to my library] secondary (`data-pk-save`, save icon, tooltip "Save to My missions"), [Create mission] primary (`data-pk-go`, `btn-primary btn-lg`, file icon, its `<span>` kept).

### 4.3 Every control

| Control | EN | FR | Behaviour |
|---|---|---|---|
| Vehicle row | VEHICLE / name / summary + Prepare / "Choose a vehicle" / Change / Remove | VÉHICULE / ... / ... + Préparer / "Choisir un véhicule" / Changer / Retirer | 4.2; keys `pick.vehicle`, `pick.chooseVehicle`, `drive.prepare`, `action.change`, `action.remove` |
| Map row | MAP / name / "Choose a map" / Change / Remove | CARTE / ... / "Choisir une carte" / Changer / Retirer | 4.2; keys `pick.map`, `pick.chooseMap`, `action.change`, `action.remove` |
| Fit fix | Choose a map for this vehicle | Choisir une carte pour ce véhicule | `MP.kind = 'fit'; MP.touched = true; goStep('maps')` |
| Mission options | Mission options | Options de la mission | fold, summary always shown (`mission.title`, foundation) |
| Title | Mission title (shown in game) | Titre de la mission (affiché en jeu) | unchanged field (`data-mo="title"`) |
| File name | File name | Nom du fichier | unchanged (`data-mo="fileName"`) |
| Description | Description | Description | unchanged (`data-mo="description"`, 1000 chars) |
| Mission type | Mission type: Single mission (recommended) / Test flight (original) | Type de mission : Mission simple (recommandé) / Vol d'essai (original) | unchanged (`data-mo="missionType"`) |
| Difficulty | Difficulty: Chosen in the game at launch / Arcade / Realistic / Simulator, preset settings, Reset | idem | unchanged (`data-mdiff-*`) |
| Save | Save to my library (`action.saveLibrary`), tooltip "Save to My missions" (`action.saveTo`) | Enregistrer dans ma bibliothèque | `saveCombo()`: the shell's Name prompt "Name of this mission", toast "Saved to My missions: {item}" (`action.saved`, `{name}` = `t('nav.missions')`) with [Open My missions] (`action.openTab`); disabled with the reason when the vehicle or map is missing |
| Create | Create mission (file icon) / Creating... / Create again | Créer la mission / Création... / Créer à nouveau | `createFromPick()` -> `generate()`; `action.generate` and `action.createAgain` (shared), `action.generating` (exists, unchanged); disabled with the reason on screen |
| Reason line | "Choose a vehicle first." / "Choose a map first." / "Choose a vehicle and a map first." / "War Thunder wasn't found on this PC." + [Set War Thunder's folder] | "Choisissez d'abord un véhicule." / "Choisissez d'abord une carte." / "Choisissez d'abord un véhicule et une carte." / "War Thunder est introuvable sur ce PC." + [Indiquer le dossier de War Thunder] | muted, just left of the right group (foundation 3.2, 4.4); keys `drive.needVehicle`, `maps.needMap`, `combo.needBoth`; without a game folder (`S.status.gameFound`) the no-game sentence and button of foundation 3.5 (`game.notFound`, `action.setGameDir` with `data-open-settings="game"`, handled by the shell's one listener: Settings opens on its War Thunder section). Nothing bound here |
| Open War Thunder | Open War Thunder (play icon, `action.launch`) | Ouvrir War Thunder | `launchGame()`, toast "Starting War Thunder..." |
| Open the missions folder | Open the missions folder (`action.openFolder`) | Ouvrir le dossier des missions | `openMissionsFolder()`: `api('open-folder')`; the server answers `ok: false` only when no game folder is set, then an error toast "War Thunder wasn't found on this PC." (`game.notFound`) with [Set War Thunder's folder] (`action.setGameDir`, `openSettings('game')`) (today nothing shows) |

### 4.4 What happens after Create mission (unchanged server side)

1. `createFromPick()` builds the picked vehicle's setup on the picked map (variant edits, map settings, mission options), BR-following units refresh, `POST api/generate` writes `UserMissions/<file>.blk` (+ custom vehicle files, AI files, imported parts, sight) and `user/missions/<file>.json` (the exact setup that My library > My missions > Choose brings back).
2. `S.lastGen` now holds `{vid, file, title, key: missionKey(), sig, cdk, sight}`; `sig` is `JSON.stringify` of the body sent.
3. On Launch: no toast; `renderPickbar()` paints step 4 done ("Mission created") and the created card. From any other page (My hangar, Best vehicles, My missions, Challenges): a toast, because the user stays on that page. Its title "Mission created: {file}", its sub `drive.where` plus today's custom files and sight lines, its actions [Open War Thunder] primary and [Open in Test drive] (`action.openInDrive`: Step 1 preview of that vehicle; foundation 2.5, decisions My game Q10). Today's second action, Open UserMissions, stays on Launch's created card and My missions' head (a toast holds two actions, foundation 4.14).
4. My library > My missions count and list refresh (`refreshMissions()`, as today).
5. Open War Thunder: toast "Starting War Thunder..."; the top bar turns to "War Thunder is running" within 5 s (ping).
6. Any later change (vehicle, setup, map, edits, settings, options) makes `missionPayload()` differ from `sig`: the card turns warn, step 4 shows its value again ("Create the mission and play"), and Create mission is primary. Creating again with the same file name replaces the file, as today; the card shows the file name so this is visible.

Why it is clearer: the page that creates the mission also says where it went and whether what you see is what you will play; the floating bar, its gear and its disk are gone.

### 4.5 Narrow windows (foundation 3.6)

- The step's value needs no new home at 760 px: it is already in the recap.
- Under 760 px the recap rows stack (thumb, text, then Change and Remove on their own line); the Mission options fields are one column; the foot keeps Back and Create, Save moves above them as a full-width secondary button, and the same media rule sets `--foot-h` to the taller foot (foundation 4.3) so the toasts still clear it.

---

## 5. Confusing points fixed, one by one

Maps area (inventory maps Confusing):

| # | Point | Fix |
|---|---|---|
| 1 | The vehicle + map join is a small floating bar that hides | Step bar (always visible values) and the Launch page; the bar goes |
| 2 | A tile only opens a dialog; Choose is a second step | Tile click chooses the best variant; rows in the panel change it |
| 3 | Time, weather, enemies at the bottom of a dialog, after choosing; hint names targets | Map settings fold in the panel, summary always shown; `mapset.pickFirst` rewritten |
| 4 | Settings look per map but are one global set; leaving a saved map resets them silently | Title "Map settings" (no map name); the rule said in one line; the summary shows the values after each choice (behaviour kept: one global set, decisions TM Q2) |
| 5 | Editor reachable only from the dialog; hint says "as in the vehicle panel" | Edit on the map in the panel's Units and routes section, plus Create my map and Prepare's Set it on the map (3.1); `maps.dialogHint` no longer used |
| 6 | Save... appears only with edits; Update only when modified | Save to my library / Update always shown, disabled with the reason on screen |
| 7 | Rename (sliders icon), Share, Delete, gear, disk icon-only | Rename, Delete, Save to my library, Mission options all carry words (edit icon for Rename); Share stays in My library |
| 8 | Delete has Undo in the dialog, none in My maps | Undo in the panel (kept) and in My library (foundation 4.15, library designer) |
| 9 | Mission dialog behind an unlabelled gear; global and per-pair values mixed | Launch > Mission options with "This mission" and "Every mission" groups, each with its rule |
| 10 | Disk saves a mission, Save... saves a map, side by side | Each step saves its own thing with the same verb; the tooltip and the toast name the list (My maps / My missions) |
| 11 | Picking a vehicle can switch the map, only a 6 s toast says so | Kept on purpose (it stops a tank being sent onto an air map, which hgTestDrive relies on); the step bar's Map value now shows the new map too |
| 12 | Editor Esc keeps changes; Reset wipes without asking | Done tooltip says Esc; Esc in a field only leaves it; Reset gives Undo, visible inside the editor |
| 13 | Unsaved map edits only in memory | "Not saved" chip and Save to my library always visible; the unsaved-elsewhere warning (2.8) |
| 14 | x n and Enemy/Ally only for new units | "New units" label and "per click" |
| 15 | Precise placing only in the right-click menu; 3D right drag vs menu | Kept; hint line lists right click; the 3D right drag goes to the in-game checks (8.1) |
| 16 | Route drawing needs Route first, ends with right click or Esc | Kept; the hint line during route mode says it |
| 17 | After the last wave shown per enemy, one setting | Label says "(whole map)" |
| 18 | Vehicles by BR in two places | Each title names its scope |
| 19 | Configure leaves the editor, closes the map dialog | No dialog to close any more; "Edit loadout"; side panel over the Map step, Apply / Cancel bring the editor back |
| 20 | Picker BR follows AB/RB/SB, chip and Vehicles by BR use RB | Game mode control in the picker; "(RB)" where RB is fixed |
| 21 | 3D fails silently | Says why |
| 22 | Key panning by position only in the hint | Kept (the hint is always visible) |
| 23 | Template units can't move, long note | Kept (game rule) |
| 24 | Missing backgrounds; Not installed variants greyed | Kept texts; "Map not installed" rows stay disabled with today's words, and a tile with no installed variant shows the panel without choosing; what the game does with such a map goes to the in-game checks (8.1) |
| 25 | Battles and Others are Beta only in a hint | `Beta` badge on the kind buttons and the kind's description line |

Other areas, points that concern this place:

| Source | Point | Fix |
|---|---|---|
| Vehicle panel 1 | Create uses the picked vehicle, the panel may show another | Foundation invariant (outside step 1, `S.cfg` is the picked vehicle), reached through `goStep`; `setupForScenario` awaits `toPicked()` too (6.2) |
| Vehicle panel 3 | Full-screen panel hides Create and Mission settings | Create and Mission options live on their own page |
| Vehicle panel 4 | Gear and disk icon-only, disabled without explanation | Words and on-screen reasons |
| Vehicle panel 7 | Three save icons for three lists | Same verb, different steps, tooltips and toasts name the list |
| Vehicle panel 9 | Start position moved to the map editor, said with "Maps > a map > ..." | Prepare > Fuel and start: `cond.startMoved` without a path beside [Set it on the map], which goes to the Map step and opens the editor (3.1) |
| Vehicle panel coupling | In AI mode Create could use the AI unit's setup | Bars inert and `#search` disabled in AI mode (`body.ai-on`), any programmatic page change cancels and stays on Map (3.3 row 13), Launch unreachable meanwhile; Launch always passes `pickedCfg` |
| Library 4 | Choose / Open / Load / Create verbs | Choose lands on the step it sets through `goStep` (foundation 2.5); Create mission stays Create |
| Library 5 | Save mission is an unlabelled disk | Launch foot "Save to my library" |
| Library 9 | Open UserMissions silent without a game folder | Error toast with the no-game sentence and [Set War Thunder's folder]; renamed "Open the missions folder" |
| Settings 3 | Two gears, the mission one unlabelled | Mission options fold, no gear |
| Settings 13 | Title, file name and description reset quietly | "This mission: kept for this vehicle and this map" said in the group |

---

## 6. Implementation (safe moves)

### 6.1 Markup (`web/index.html`)

| What | Change |
|---|---|
| `#view-maps` | keeps id, `.page-head` (texts change by keys), `.mp-bar`, `#mapKinds`, `#mapSearch`, `#mapGrid`. Adds `#mapSecs` (`.seg`) first in the bar and `<p class="muted mp-kindhint" id="mapKindHint">`. Wraps grid and panel in `<div class="mp-layout">`; adds `<aside class="mp-side" id="mapSide"><h3 id="mapDlgName"></h3><div id="mapDlgBody"></div></aside>` (both ids **moved** from `#dlgMap`). Adds the foot `<div class="dr-foot td-foot"><button class="btn btn-ghost" data-go="prepare">..</button><span class="muted td-why" id="mapWhy"></span><button class="btn btn-primary btn-lg" id="mapNext" data-go="launch">..</button></div>`. Removes `#mapCount` (its count moves to the kind buttons) |
| `#dlgMap` | removed |
| `#view-launch` | new, static, as 4.2: page head, `#launchRecap`, `<details class="step" id="launchOptions"><summary class="step-head">... <span id="missionSum"></span></summary><div class="step-body" id="missionDlgBody"></div></details>` (`#missionDlgBody` **moved** from `#dlgMission`, its inline `style` dropped for a class), `#launchWhere`, foot: `data-go="maps"` left; `#launchWhy`, `data-pk-save`, `data-pk-go` with its `<span>` right |
| `#dlgMission` | removed |
| `#pickbar` floating div | removed (foundation 6.3: the step bar group takes the id) |
| `#dlgEditor` | head gets `<span id="edMapName">`; `#edDone` label key `action.done` (was `editor.done`), `#edDone` / `#edCancel` get `data-i18n-title`; `#edTools` gets the "New units" label span and the "per click" span inside `.ed-qty`; Reset's `data-i18n` key text changes. No id changes |

Everything is bound by id or delegated `data-*` in JS: no inline handler, no inline script (test_safety). `data-go` is a new attribute, not `data-view` (foundation 6.1 keeps `data-view` for tabs only).

### 6.2 JavaScript

`goStep(name, { vehicle, section })` and `toPicked()` are the foundation's (2.5, app.js). If this place's work lands before the foundation's step 5, it adds those two functions as written there, since Launch's Back, Change and the feet call them. No `showView('prepare' | 'maps' | 'launch')` with a literal name is written here (test_places item 2).

`web/maps.js`

| Function | Change |
|---|---|
| `renderMaps()` | renders `#mapSecs` (four kinds with counts), `#mapKinds` (switch + select), `#mapKindHint`, then only the active kind's tiles (`MP.sec`), the My maps tiles (`data-mvtile`) and the Create my map tile (`data-mcreate`); empty states 2.4. `mapsShown()` unchanged (fit, kind, search) |
| new `bestScenario(map)` | 2.5; the panel's row order uses the same comparator (one function) |
| new `chooseMap(map)` | tile click: `MP.map = map`, `setupForScenario(best.id)` or just `renderMapDialog()` |
| new `createMyMap()` | 2.7 |
| new `mapSetSum()` | 2.6, also used by `renderLaunch()` |
| `openMapDialog(map)` | same name and callers; first line `await goStep('maps')` when `#view-maps` is hidden (2.5); then `MP.map = map`, renders the panel and scrolls `#mapSide` into view; no `showModal` |
| `renderMapDialog()` | rows become radio choices (`data-mpick`, `data-mvar` kept); the actions move to the Units and Save sections and keep their attributes (`data-medit`, `data-mvedit`, `data-msave`, `data-mvsave`, `data-mvren`, `data-mvdel`), so `onVariantClick()` and the `#mapDlgBody` click handler are unchanged; `data-mvsave` is labelled Update (`variant.update`); adds the unsaved-elsewhere line; imported saved maps show no Delete (their clean-up rule `forgetImported` lives in My library) |
| save, update, rename, delete of a saved map | toasts `action.saved` (`{name}` = `t('nav.myMaps')`, with [Open My maps] `action.openTab` -> `showView('mymaps')`) and `action.deleted` + `action.undo`; the shell's Name prompt, `action.rename` on Rename (`variant.saved`, `variant.deleted`, `variant.rename` left unused) |
| `mapSettingsHTML()` | `<details>` fold with `mapSetSum()`; time becomes `select[data-mset-env]` |
| `bindMaps()` | `change` handler: `data-mset-env` like weather; the dead `data-mset-heading` / `data-mset-br` branches removed (no element has them); capture `toggle` listener for `MP.setOpen`; `#mapSecs` click (`MP.sec`, `MP.secTouched`); `#mapKinds` change (switch, select, `MP.touched`); `#mapGrid` click (`data-mmap` -> `chooseMap`, `data-mvtile`, `data-mcreate`); `onPickbarClick` also bound on `#view-launch` and `#view-maps`, with its Enter key listener on `#view-launch` (foundation 6.3) |
| `$('#dlgMap').open` tests (lines 98, 500, 503) | become `!$('#view-maps').classList.contains('hidden')` |
| `$('#dlgMission').open` (line 203) | becomes `!$('#view-launch').classList.contains('hidden')` |
| `openMissionDialog()` | removed with the `data-pk-mission` branch of `onPickbarClick` (no element carries it); its lazy `difficulty.json` load moves to the `launch` open hook |
| `renderMissionDialog()` | same fields and `data-mo` / `data-mdiff` attributes, regrouped (4.1); called on entering Launch and on difficulty changes, never from `renderLaunch()` (it would rewrite a field while the user types) |
| `onMissionInput()` | ends with `renderLaunch()` (summary and title in the where line) |
| `renderPickbar()` | foundation: paints the step values, then calls `renderLaunch()` |
| new `renderLaunch()` | paints `#launchRecap` (today's `slot()` helper moves here, its X becomes the worded Remove and it gains Change; the vehicle row's sub calls `prepSummaries`), `#missionSum`, `#launchWhere`, the foot states and reasons; created / changed state from `genState(S.lastGen, missionKey(), sig)` where `sig = JSON.stringify(missionPayload())` only when `S.cfg` is the picked vehicle on the picked map, else `null` (pair-level answer) |
| new `genState(g, key, sig)` | one line: `!g \|\| g.key !== key ? '' : sig && g.sig !== sig ? 'changed' : 'created'` |
| `onPickbarClick()` | new first branches: `[data-go]` -> `goStep(el.dataset.go)` (the feet's Back and Next, the setup summary's Prepare link, which sits inside the vehicle row and must not also trigger it); `[data-pk-fit]` -> `MP.kind = 'fit'; MP.touched = true; goStep('maps')`. Slot `map` -> `goStep('maps')` (was `showView('maps')`); slot `vehicle` unchanged (`showView('vehicles')`, then `openVehicle(S.pick.vehicle)` or focus `#search`); clear, save, go branches unchanged |
| `setupForScenario()` | first line `await toPicked()` (the foundation's helper): `goStep` already made the picked vehicle current, but a step tab clicked directly only starts `openVehicle` in `showView`'s fallback, and a fast tile click must not use the step 1 preview vehicle (`openVehicle` already carries the edits over). The drawer stays hidden on Map (`.drawer-away`) |
| `createFromPick()`, `pickScenario()`, `selectVehicle()`, `pickedCfg()`, `missionKey()`, `missionOpts()`, `saveMission()`, `mapFromSetup()`, `applyPickedVariant()`, `persistVariants()`, `loadVariants()`, thumbnails | unchanged |

`web/app.js`

| Function | Change |
|---|---|
| `showView()` | hook `if (name === 'launch') { renderMissionDialog(); renderLaunch(); }` (foundation 6.1 item 7) plus the one-time `difficulty.json` load |
| `generate(btn, extra)` | keeps its label (`const label = span.textContent`, restored in `finally`; foundation 6.3); stores `key`, `sig`, `cdk`, `sight` in `S.lastGen`; toast only when `#view-launch` is hidden, with the sub `drive.where` and the actions of 4.4 item 3 (`action.launch` primary, `action.openInDrive` -> `showView('vehicles'); openVehicle(S.lastGen.vid)`); `renderPickbar()` as the last line of `finally`; the `renderDrawer()` call for the drawer banner goes |
| `renderDrawer()` | the `.gen-done` block and `case 'genDone'` removed (moved to Launch, foundation 6.2) |
| new `openMissionsFolder()` | `api('open-folder', {})`, error toast of 4.3 on `ok: false`; used by Launch's created card and `#btnOpenFolder` (app.js:660) |
| `missionPayload()`, `launchGame()`, `promptText()`, `preview()` | unchanged |

`web/editor.js` (changes inside functions only: test_models loads this file in node)

| Where | Change |
|---|---|
| `openEditor()` | fills `#edMapName` |
| `#edTools` click, `reset` | keeps `JSON.stringify(S.cfg.edits)` before, toast with Undo (`action.undo`) 10 s; the toast shows inside the editor through `toast()` (foundation 4.14), nothing editor-side |
| `#dlgEditor` keydown | first line: in an input, select or textarea, Escape blurs and `preventDefault`, other keys return as today |
| vehicle picker render | Game mode `.seg` (`data-edbr`, label `filters.gameMode`, tooltip `filters.gameModeHint`), handled in the inspector click delegation with `setFilter({brMode})` then `edRenderPanel()` |
| `m3Toggle()` (map3d.js) | toast `editor.map3dNo` when `getContext('webgl2')` fails; `#m3Status` text on load errors |
| `edConfigure()`, `edResume()`, `ED.hidden` | unchanged (nothing to hide now, harmless) |

`web/library.js`: My maps' Choose is My library's (`library.md`): `goStep('maps')` with the map chosen, then `openMapDialog(map)` (foundation 2.5); `saveCombo()` keeps its logic (Launch's button uses it), its toast becomes `action.saved` with [Open My missions] (4.3); `editor.noMine` gets `{where}`.

`web/hangar.js` / `best.js` / `challenges.js`: unchanged. `hgTestDrive()` keeps calling `createFromPick($('[data-pk-go]'))`; the button lives in the hidden `#view-launch` at all times.

### 6.3 CSS (`web/app.css`)

- Add: `.mp-layout` (grid `minmax(0,1fr) clamp(340px, 28vw, 440px)`, gap 20, `align-items: start`), `.mp-side` (`position: sticky; top: 0; max-height: calc(100vh - var(--top-h) - var(--foot-h) - 68px); overflow: auto`, surface card), `.mp-tile.create` (dashed `--line-2`, centred text), `.mv-row` with the choice-row recipe (selected = `--accent` border + ring, foundation 4.5), `.td-foot` sticky bottom inside `.content` (foundation 3.2, height `--foot-h`), `.ln-card` (surface card), the created card reusing today's `.gen-done` rules (moved selector, `--ok` / `--ok-soft`), `.pk-change`.
- Remove: `.pickbar` rules and `body.pick-on` offsets (foundation), `.mp-grid { padding-bottom: 90px }`, `.modal-map`.
- The 1100 px and 760 px rules of 2.9 and 4.5 (the foundation's breakpoints, no other width).

### 6.4 Data and storage

Unchanged: `localStorage` `wtftd.pick`, `wtftd.mapset` (one global set, decisions TM Q2), `wtftd.mission`; `user/variants.json` (`{id, name, sid, edits, map, imported}`), `user/combos.json`, `user/missions/<file>.json`; server routes `generate`, `preview`, `launch`, `open-folder`, `variants`, `combos`, `scenario-units`, `level-map`, `terrain` and the 3D ones. New state is memory only: `MP.sec`, `MP.secTouched`, `MP.setOpen`, `S.lastGen.key/sig/cdk/sight`.

### 6.5 Words (`web/locales/*.json`, 11 files)

Used from the foundation's shared keys (5.4), not redefined here: `action.cancel`, `action.done` (the editor's Done; `editor.done` left unused), `action.saveLibrary`, `action.saveTo` (its tooltip), `action.saved`, `action.rename`, `action.delete`, `action.deleted`, `action.undo`, `action.remove` (the recap rows; `pick.clear` left unused), `action.reset` and `action.clearFilters` (the editor's small resets and its vehicle picker, 3.3 row 14; `mods.reset` and `filters.reset` no longer printed here), `action.change`, `action.generate`, `action.createAgain`, `action.launch`, `action.openFolder`, `action.openTab`, `action.openInDrive`, `action.setGameDir`, `game.notFound`, `filters.gameMode`, `filters.gameModeHint`, `cond.startMoved` (Prepare's), and the frame keys `drive.*` (`drive.back`, `drive.next.launch`, `drive.prepare`, `drive.needVehicle`, `drive.where`), `launch.title`. Also owned by the foundation (its changed texts): `maps.title`, `mission.title`, `editor.configure`. `variant.update` keeps "Update" / "Mettre à jour". Owned by other places: `mymaps.empty`, `mymaps.hint`, `missions.hint`, `combo.empty` (My library), `toast.missingPart` (Mods), `toast.generatedHint` (left to In battle's Test bench toast; this place's toast and card use `drive.where`).

New keys:

| key | EN | FR |
|---|---|---|
| `maps.officialHint` | The game's test drive and test flight missions, with their targets. | Les missions de test drive et de vol d'essai du jeu, avec leurs cibles. |
| `maps.mineHint` | Maps you saved or imported. Share or delete them in {where}. | Les cartes que vous avez enregistrées ou importées. Partagez-les ou supprimez-les dans {where}. |
| `badge.beta` | Beta | Bêta |
| `maps.kindLabel` | Vehicle type | Type de véhicule |
| `maps.allTypes` | All types | Tous les types |
| `maps.none` | No map matches this search. | Aucune carte ne correspond à cette recherche. |
| `maps.noneFit` | None of these maps is made for {vehicle}. | Aucune de ces cartes n'est prévue pour {vehicle}. |
| `maps.showAllTypes` | Show every vehicle type | Afficher tous les types |
| `maps.clearSearch` | Clear the search | Effacer la recherche |
| `maps.chooseTile` | Choose {name} | Choisir {name} |
| `maps.create` | Create my map | Créer ma carte |
| `maps.createFrom` | From {name}: targets, routes, enemy waves | À partir de {name} : cibles, routes, vagues d'ennemis |
| `maps.createPick` | Choose a game map to start from | Choisissez une carte du jeu comme départ |
| `maps.createHow` | Choose the map to start from, then Edit on the map. | Choisissez la carte de départ, puis Modifier sur la carte. |
| `maps.panelEmpty` | Choose a map: its variants and settings show here. | Choisissez une carte : ses variantes et ses réglages s'affichent ici. |
| `maps.variantTitle` | Variant | Variante |
| `maps.viewOnly` | Not your mission's map yet: choose a variant to use it. | Ce n'est pas encore la carte de votre mission : choisissez une variante pour l'utiliser. |
| `maps.units` | Units and routes | Unités et routes |
| `maps.unitsScenario` | As in the scenario | Comme dans le scénario |
| `maps.editsElsewhere` | Unsaved changes on {name}: editing this map replaces them. | Changements non enregistrés sur {name} : modifier cette carte les remplace. |
| `maps.backTo` | Back to {name} | Revenir à {name} |
| `maps.nothingToSave` | Nothing changed yet: edit the map or its settings first. | Rien n'a encore changé : modifiez d'abord la carte ou ses réglages. |
| `maps.savedIn` | Saved in {name} | Enregistrée dans {name} |
| `maps.needMap` | Choose a map first. | Choisissez d'abord une carte. |
| `variant.noChange` | No unsaved change. | Aucun changement à enregistrer. |
| `mapset.sumEnemies` | Enemies: {v} | Ennemis : {v} |
| `launch.purpose` | Check your mission, then create it: War Thunder lists it in its user missions. | Vérifiez votre mission, puis créez-la : War Thunder la range dans ses missions utilisateur. |
| `launch.recap` | Your mission | Votre mission |
| `launch.fitMap` | Choose a map for this vehicle | Choisir une carte pour ce véhicule |
| `launch.changed` | You changed the mission since it was created: create it again to play these changes. | Vous avez changé la mission depuis sa création : créez-la à nouveau pour jouer ces changements. |
| `mission.this` | This mission | Cette mission |
| `mission.thisHint` | Kept for this vehicle and this map. Automatic until you type. | Gardés pour ce véhicule et cette carte. Automatiques tant que vous n'écrivez rien. |
| `mission.every` | Every mission | Toutes les missions |
| `mission.everyHint` | Used for every mission you create, until you change them. | Valent pour toutes les missions que vous créez, jusqu'à ce que vous les changiez. |
| `editor.doneHint` | Keep the changes (Esc) | Garder les changements (Échap) |
| `editor.cancelHint` | Put the map back as it was when the editor opened | Remettre la carte comme à l'ouverture de l'éditeur |
| `editor.resetDone` | Every change of this map removed | Tous les changements de cette carte retirés |
| `editor.newUnits` | New units | Nouvelles unités |
| `editor.perClick` | per click | par clic |
| `editor.auto.titleMap` | Vehicles by BR (whole map) | Véhicules par BR (toute la carte) |
| `editor.auto.titleSel` | Vehicles by BR (selection) | Véhicules par BR (sélection) |
| `editor.map3dNo` | 3D needs WebGL2 and War Thunder's folder. | La 3D demande WebGL2 et le dossier de War Thunder. |

`{name}` in `maps.savedIn` and `action.saveTo` is the tab label only ("My maps", "My missions"), like `action.saved`; `{where}` in help texts is `where(page)` (foundation 2.2).

Changed texts (key kept):

| key | EN | FR |
|---|---|---|
| `maps.hint` | The game's test drive maps, its battle maps, or a map of your own. | Les cartes de test drive du jeu, ses cartes de bataille, ou une carte à vous. |
| `maps.battles` | Ground battles | Batailles terrestres |
| `maps.battlesHint` | Beta: the game's Domination layouts, from one side's spawn. No AI, score or capture: add units with Edit on the map. | Bêta : les dispositions Domination du jeu, depuis l'apparition d'un camp. Pas d'IA, de score ni de capture : ajoutez des unités avec Modifier sur la carte. |
| `maps.others` | Other maps | Autres cartes |
| `maps.othersHint` | Beta: you alone, where the game's missions start this kind of vehicle. Add units with Edit on the map. | Bêta : vous seul, là où les missions du jeu font partir ce type de véhicule. Ajoutez des unités avec Modifier sur la carte. |
| `mapset.title` | Map settings (the `{name}` placeholder goes, in all 11) | Réglages de la carte |
| `mapset.hint` | Kept when you choose another map. A saved map brings its own; leaving it puts them back as in the scenario. | Gardés quand vous changez de carte. Une carte enregistrée apporte les siens ; la quitter les remet comme dans le scénario. |
| `mapset.pickFirst` | Choose a variant to set its enemies, time and weather. | Choisissez une variante pour régler ses ennemis, son heure et sa météo. |
| `variant.modified` | Not saved | Non enregistrée |
| `variant.saveTitle` | Name of this map | Nom de cette carte |
| `combo.needBoth` | Choose a vehicle and a map first. | Choisissez d'abord un véhicule et une carte. |
| `editor.title` | Map editor | Éditeur de carte |
| `editor.reset` | Reset the map | Réinitialiser la carte |
| `editor.waveEnd` | After the last wave (whole map) | Après la dernière vague (toute la carte) |
| `editor.myVehicles` | My setups | Mes configurations |
| `editor.noMine` | No saved setup of this kind: save one in {where} with Save to my library. It can then be used here, its loadout included. | Aucune configuration enregistrée de ce type : enregistrez-en une dans {where} avec Enregistrer dans ma bibliothèque. Elle pourra ensuite servir ici, armement compris. |
| `ai.hint` | Weapons and ammunition of this map unit, as for your own vehicle. Apply brings you back to the map editor. | Armes et munitions de cette unité de la carte, comme pour votre propre véhicule. Appliquer vous ramène à l'éditeur de carte. |

French "vous" pass for this place: `editor.tplNoteSwap`, `editor.auto.fireHint`, `editor.auto.followHint`, `editor.auto.following`, `editor.auto.followed` use "tu/ton/toi" today. Unused after the move, left in the files (foundation 5.3): `maps.dialogHint`, `maps.count`, `maps.all`, `mission.hint`, `combo.save`, `combo.saved`, `variant.save`, `variant.saved`, `variant.deleted`, `variant.rename`, `editor.done`, `pick.clear`. Kept because the server or tests read them: `editor.enemySpawn`, `editor.battleArea`, `editor.waveText`. Same text in the README and the wiki pages for Maps, the map editor and creating missions.

### 6.6 Tests

- No change expected: `test_models` (editor.js and map3d.js changes are inside functions; no top-level DOM), `test_experimental` (zone label keys kept), `test_safety` (no inline handlers or scripts), `test_best_page` beyond the foundation's update.
- Add to the foundation's `tests/test_places.py`:
  1. `index.html` has exactly one `data-pk-go`, inside `id="view-launch"`, and it holds a `<span`.
  2. `id="missionDlgBody"` is inside `#view-launch`; `id="mapDlgBody"` and `id="mapDlgName"` are inside `#view-maps`.
  3. No `id="dlgMap"` / `id="dlgMission"` in `index.html`, and no `'#dlgMap'` / `'#dlgMission'` in `web/*.js` (a stale `.open` test would throw on null).
  4. The keys of 6.5 exist in the 11 locales with the same placeholders and no long dash (add the `maps.`, `mapset.`, `mission.`, `variant.`, `launch.`, `editor.` prefixes to its key check).
- New node check (same harness style as `test_models`, stubs for `S`, `store`, `$`): `bestScenario()` prefers the chosen variant, then a fitting installed one, then test drive over free; `genState()` returns `''`, `'created'`, `'changed'`.
- Manual checks (Edge app window, scratchpad copy of the app): in the map editor, Reset the map, then Undo on the toast with the editor still open (foundation 4.14); with an AI unit's loadout open, a toast's "Open {name}" and Ctrl K cancel it and the editor comes back over Map; Launch's vehicle row Change opens the Step 1 preview, its Prepare link goes to step 2, the map row's Change to step 3; a tile click on Map changes the step bar's Map value.

### 6.7 Order of work (fits the foundation's 6.7)

- Foundation step 4 (Launch page and step bar): `#view-launch`, `#missionDlgBody` moved, `renderLaunch()`, `genState`, `generate` changes, `openMissionsFolder`, the `.gen-done` move, the `[data-go]` branch with `goStep`/`toPicked` (added here if step 5 has not added them yet), tests 1-3.
- Then the Map step: panel inline (`#mapDlgName`/`#mapDlgBody` moved, `#dlgMap` removed), kinds seg, switch and select, tile click chooses, Create my map, map settings fold, unsaved-elsewhere line, `setupForScenario` first line.
- Then the editor words and three behaviours (field Esc, Reset Undo once the foundation's `toast()` rule of step 2 is in, 3D message), Game mode in the picker.
- Words of 6.5 in 11 locales; README and wiki.

---

## 7. Coverage (inventory items claimed by this place)

| id | new home | how |
|---|---|---|
| I011 | Test drive > 3 Map | renamed: the Maps sub-page is the Map step (same `#view-maps`) |
| I087 | Test drive > step bar and 4 Launch | merged: values in the step bar, slots, save and create on Launch; the floating bar goes |
| I146 | Test drive > 4 Launch > In War Thunder card | moved: the drawer's "Mission created" banner becomes Launch's created state |
| I153 | Test drive > 3 Map > Map editor > Edit loadout (side panel over the Map step) | kept as is (shared with Prepare); entry renamed Edit loadout; Esc = Cancel; a programmatic page change cancels and stays on Map |
| I154 | Test drive > 3 Map > map panel > Save / Rename; 4 Launch > Save to my library | kept as is (the shell's Name prompt) |
| I155 | Test drive > step bar and 4 Launch | merged with the step bar and Launch |
| I156 | Test drive > 4 Launch > Your mission > Vehicle row | moved: Change opens the Step 1 preview of the picked vehicle (as today; search focused when empty), the setup summary's Prepare link goes to step 2, Remove in words |
| I157 | Test drive > 4 Launch > Your mission > Map row | moved: Change goes to Map, Remove in words, mismatch with a fix button |
| I158 | Test drive > 4 Launch > Mission options | renamed Mission options (fold with summary), body moved from the dialog |
| I159 | Test drive > 4 Launch > foot > Save to my library | renamed Save to my library, word and reason shown |
| I160 | Test drive > 4 Launch > foot > Create mission | moved (same `data-pk-go` button with its span; file icon) |
| I161 | Test drive > 4 Launch > In War Thunder card > Open War Thunder | renamed Open War Thunder; also in the toast from other pages |
| I163 | Test drive > 4 Launch (landing of My missions Choose) | kept as is; lands on Launch through `goStep` |
| I165 | Test drive > 4 Launch > Create mission | kept as is |
| I167 | Test drive > 3 Map | merged: the Maps menu goes; Maps = Map step, My maps = My library tab |
| I168 | Test drive > 3 Map > kind choice > My maps count | kept on the My library tab; same number also on the My maps kind button |
| I169 | Test drive > 3 Map > page head | renamed "Choose the map" with a one-sentence purpose |
| I170 | Test drive > 3 Map > bar > For {vehicle} switch and Vehicle type select | renamed: 'For {vehicle}' becomes a switch (same auto-on rule), the kind buttons a Vehicle type select |
| I171 | Test drive > 3 Map > bar > Search | kept as is |
| I172 | Test drive > 3 Map > bar > kind choice | merged with the counts on the kind buttons |
| I173 | Test drive > 3 Map > bar > kind choice | renamed: the three sections become Test drive maps / Ground battles / Other maps (+ My maps), Beta badge and description line |
| I174 | Test drive > 3 Map > grid > map tile | kept look; a click now chooses the map (best variant) and shows the panel |
| I175 | Test drive > 3 Map > grid and map panel; 4 Launch > Map row | kept as is |
| I176 | Test drive > 3 Map > map panel | moved: `#mapDlgName` and `#mapDlgBody` leave `#dlgMap` for the panel right of the grid |
| I177 | Test drive > 3 Map > map panel > Variant | kept chips; the row is a radio choice |
| I178 | Test drive > 3 Map > map panel > Variant | merged with the variant row (click chooses, chosen = selected row) |
| I179 | Test drive > 3 Map > map panel > Units and routes > Edit on the map; My maps kind > Create my map; Prepare > Set it on the map | moved: one button for the chosen variant, plus the Create my map tile and Prepare's door (3.1) |
| I180 | Test drive > 3 Map > map panel > Save > Save to my library | renamed Save to my library; always shown, disabled with the reason |
| I181 | Test drive > 3 Map > map panel > Variant (saved rows) and Save row | moved: rows choose; Update (word kept), Rename, Delete for the chosen saved map; "modified" renamed "Not saved" |
| I182 | Test drive > 3 Map > map panel > Save row > Delete | kept as is (Undo toast) |
| I183 | Test drive > 3 Map > map panel > Map settings | renamed Map settings; fold with summary; its rule said |
| I184 | Test drive > 3 Map > map panel > Map settings > Enemy units | kept as is |
| I185 | Test drive > 3 Map > map panel > Map settings > Time of day | renamed: seg buttons become a select (8 options) |
| I186 | Test drive > 3 Map > map panel > Map settings > Weather | kept as is |
| I187 | Test drive > 3 Map > Map settings (state only) | kept as is (`S.map.heading` for saved missions); the two dead change handlers go |
| I188 | Test drive > 3 Map > Map settings | kept as is (one global set), now said in the hint |
| I189 | Test drive > step bar and 4 Launch | merged with the step bar and Launch |
| I190 | Test drive > 4 Launch > Your mission > Vehicle row | moved (as I156) |
| I191 | Test drive > 4 Launch > Your mission > Map row | moved (as I157) |
| I192 | Test drive > 4 Launch > Mission options | renamed Mission options (as I158) |
| I193 | Test drive > 4 Launch > foot > Save to my library | renamed (as I159) |
| I194 | Test drive > 4 Launch > foot > Create mission | moved (as I160) |
| I195 | Test drive > 2 Prepare to 3 Map (automatic) | kept as is; also visible in the step bar's Map value |
| I196 | Test drive > 4 Launch > Mission options | moved inline from the dialog |
| I197 | Test drive > 4 Launch > Mission options > Every mission > Mission type | moved |
| I198 | Test drive > 4 Launch > Mission options > This mission > Title, File name, Description | moved |
| I199 | Test drive > 4 Launch > Mission options > Every mission > Difficulty | moved |
| I202 | Test drive > 3 Map > My maps kind > saved map tile | merged with the map tile (shared with My library > My maps rows) |
| I203 | Test drive > 3 Map > My maps kind > tile click | merged with the tile click; the library row's Choose lands on Map |
| I204 | Test drive > 3 Map (landing) | merged with Choose (foundation 2.5) |
| I207 | Test drive > 3 Map > map panel (landing from My battles) | kept as is: shows that map without choosing it |
| I208 | Test drive > 3 Map > Map editor | kept as is; title renamed "Map editor: {map}" |
| I209 | Test drive > 3 Map > Map editor > head | kept; Done (`action.done`) and Cancel get tooltips |
| I210 | Test drive > 3 Map > Map editor > toolbar > Select | kept as is |
| I211 | Test drive > 3 Map > Map editor > toolbar > New units | kept, grouped under "New units" |
| I212 | Test drive > 3 Map > Map editor > toolbar > New units | renamed: visible "per click" |
| I213 | Test drive > 3 Map > Map editor > toolbar > New units | kept, grouped under "New units" |
| I214 | Test drive > 3 Map > Map editor > toolbar > Fit / Whole map | kept as is |
| I215 | Test drive > 3 Map > Map editor > toolbar > Zones | kept as is |
| I216 | Test drive > 3 Map > Map editor > toolbar > 2D / 3D | kept as is |
| I217 | Test drive > 3 Map > Map editor > toolbar > Scenery | kept as is |
| I218 | Test drive > 3 Map > Map editor > toolbar > Paste | kept as is |
| I219 | Test drive > 3 Map > Map editor > toolbar > Reset the map | renamed Reset the map; Undo toast shown inside the editor |
| I220 | Test drive > 3 Map > Map editor > map | kept as is |
| I221 | Test drive > 3 Map > Map editor > map > tooltip | kept as is |
| I222 | Test drive > 3 Map > Map editor > map overlays | kept as is |
| I223 | Test drive > 3 Map > Map editor > map gestures | kept as is |
| I224 | Test drive > 3 Map > Map editor > keyboard | kept; Esc in a field leaves the field |
| I225 | Test drive > 3 Map > Map editor > right-click menu | kept; "Configure · Loadout" renamed Edit loadout |
| I226 | Test drive > 3 Map > Map editor > inspector (nothing selected) | kept; Vehicles by BR titled "(whole map)" |
| I227 | Test drive > 3 Map > Map editor > inspector > zone | kept as is |
| I228 | Test drive > 3 Map > Map editor > inspector > your start | kept as is; also reached from Prepare's Set it on the map |
| I229 | Test drive > 3 Map > Map editor > inspector > template unit | kept as is |
| I230 | Test drive > 3 Map > Map editor > inspector > asset | kept as is |
| I231 | Test drive > 3 Map > Map editor > inspector > unit | kept as is |
| I232 | Test drive > 3 Map > Map editor > inspector > Route | kept as is |
| I233 | Test drive > 3 Map > Map editor > inspector > Wave | renamed "After the last wave (whole map)" |
| I234 | Test drive > 3 Map > Map editor > inspector > vehicle picker | kept; tab renamed My setups; the global Game mode control added |
| I235 | Test drive > 3 Map > Map editor > inspector > Loadout | renamed Edit loadout; side panel over the Map step |
| I236 | Test drive > 3 Map > Map editor > inspector > AI shooting | kept as is |
| I237 | Test drive > 3 Map > Map editor > inspector > Vehicles by BR | renamed with its scope (whole map / selection) |
| I238 | Test drive > 3 Map > Map editor (automatic) | kept as is |
| I239 | Test drive > 3 Map > Map editor > inspector > several units | kept; Vehicles by BR titled "(selection)" |
| I240 | Test drive > 3 Map > Map editor > units list | kept as is |
| I241 | Test drive > 3 Map > Map editor > inspector > ground info | kept as is |
| I242 | Test drive > 3 Map > Map editor > 3D view | kept; says why when 3D can't start |
| I243 | Test drive > 3 Map > map panel > Units and routes / Save | kept; Not saved chip and unsaved-elsewhere warning |
| I244 | Test drive > 3 Map > map panel (automatic) | kept; re-renders the panel instead of the dialog |
| I324 | Test drive > 4 Launch > In War Thunder card > Open the missions folder | renamed Open the missions folder (shared with My library > My missions); error toast with the no-game sentence and button |
| I329 | Test drive > 4 Launch > foot > Save to my library | renamed (as I159) |
| I359 | Test drive > 3 Map > map panel (map links' landing) | kept as is (map links; vehicle links land on step 1) |
| I575 | Test drive > 4 Launch > Mission options | moved inline from `#dlgMission` |
| I579 | Test drive > 3 Map > map panel > Save / Rename; 4 Launch > Save to my library | kept as is (the shell's Name prompt) |
| I593 | Test drive > 3 Map > Map editor > Esc | kept (Esc = Done, said in Done's tooltip); Esc in a field only leaves the field |
| I594 | Test drive > 3 Map and 4 Launch texts | renamed: this place's texts rewritten with {where} (6.5) |

---

## 8. Open questions

Answered (`decisions.md`, 2026-11-18):

1. A tile click chooses the map (its best variant): yes (2.5).
2. Map settings stay one global set, and the page says so (2.6).
3. "Save changes" over a saved mission: not added (new feature); saved maps keep "Update" (2.3).
4. Launch's title "Launch the mission" / "Lancez la mission": accepted, now the foundation's step title rule (3.1).
5. Difficulty stays in Mission options, the map settings card summarises the editor's changes: accepted (2.6).
6. "Map not installed": goes to the in-game checks (8.1); the row keeps today's neutral words.
7. A mission created while War Thunder runs: goes to the in-game checks (8.1); the created card only shows the "War Thunder is running" pill.
8. Imported saved maps are deleted only in My library, with their clean-up: accepted (2.3).
9. The 3D right drag: goes to the in-game checks (8.1); the hint line is unchanged.
10. Toasts under the editor: review issue 1, fixed once in the foundation's `toast()` (4.14); this place adds no code for it.
11. "Save as a new map": not added (2.7).

### 8.1 To check in game (`docs/ingame-checklist.md`)

Add these items; the UI stays worded neutrally until each is checked:
- A variant marked "Map not installed": what War Thunder does when that mission is played (downloads the map, refuses, or goes back to its menu). Until then the row only says "Map not installed".
- A mission created while War Thunder is running: does its user missions list show it without a restart? Until then the created card says nothing about a restart.
- The map editor's 3D view: does a right drag also open the right-click menu? Until then the hint line stays as it is.

### 8.2 Settled in the foundation

- The tooltip of the three "Save to my library" buttons is the shared key `action.saveTo` "Save to {name}" / "Enregistrer dans {name}" (`{name}` = the tab label; foundation 3.2, 5.4).
- The editor's toolbar button keeps "Reset the map" (`editor.reset`, the verb with its object, like "Clear filters"); its smaller resets use `action.reset` (foundation 5.1; 3.3 row 14).

## 9. Risks

- `[data-pk-go]` must stay in the DOM with its `<span>` (inside the hidden `#view-launch`): `hgTestDrive` (My hangar, Best vehicles) passes it to `generate()`. Test 1 of 6.6 guards it.
- Removing `#dlgMap`, `#dlgMission` and `#mapCount` means every reader must change in the same commit (`maps.js:98, 203, 328, 500, 503`); test 3 of 6.6 guards the dialog ids.
- `setupForScenario` awaiting `toPicked()` changes `S.sel` on the Map step: the drawer must stay hidden there (`.drawer-away`), or it would slide over the grid.
- `openMapDialog` must set `MP.map` after its `goStep('maps')`, or the step's open hook puts the chosen map back (2.5).
- The setup summary's Prepare link sits inside the vehicle row: `onPickbarClick` must test `[data-go]` before `[data-pk]`, or one click does both.
- Edits are one map at a time per setup: the unsaved-elsewhere line warns but does not prevent losing them when the editor opens on another map.
- `renderLaunch()` must never rewrite `#missionDlgBody`, or typing in the title loses focus at each key.
- The "changed since created" state compares `JSON.stringify(missionPayload())`: anything that changes the payload without a user change (BR-following units after a data update) shows "create again"; acceptable, but it is not a deep comparison.
- The editor's Reset Undo depends on the foundation's `toast()` rule (4.14, its step 2): do not ship the new Reset before it.
- Help texts in 11 locales, the README and the wiki describe the Maps dialog, the bottom bar and its gear and disk; they must change with the move.
- Not done: nothing was run (read-only task); the toast-under-dialog finding, the 3D right-drag case and the in-game behaviours are read from the code only.
