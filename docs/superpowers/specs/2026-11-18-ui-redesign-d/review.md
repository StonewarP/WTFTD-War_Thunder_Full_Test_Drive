# Direction D - harmony and consistency review

Reviewer: harmony and consistency. Read: `foundation.md`, `try-vehicle-prepare.md`, `try-map-launch.md`, `library.md`, `in-battle.md`, `my-game.md`, `mods.md`, `shell-settings.md`, `orphans.md`, the inventory's Coupling lists, the D mockups (DVehicule, DPreparer, DLancer) and the code they touch (`web/app.css`, `app.js`, `maps.js`, `hangar.js`, `bench.js`, `locales/en.json`, `fr.json`) at 896c77e. Nothing was run.

Test used for every issue, the owner's four conditions: readable and intuitive; no lost feature and no bug; harmonious and logical; one consistent, constant style.

Short names used below: F = foundation, TV = Test drive steps 1-2, TM = Test drive steps 3-4, LIB = My library, BAT = In battle, GAME = My game, MODS = Mods, SH = shell and settings.

Verdict in one line: the frame is sound and the places mostly follow it, but the shared pieces (dialogs, the no-game block, delete/undo, keys, the picked-vehicle rule) were each designed again by two to five places with different answers, and four points would ship real bugs. Settle issues 1-10 in the foundation before coding starts.

---

## Blockers (would ship a bug)

### 1. Toasts raised while a modal dialog is open are invisible, and two designs depend on them

- Files: TM 3.3 row 6, 8 (open question 10), 9; LIB 5.3 (Behaviour, `myw.fixFirst`, `myw.noChange`); SH 0, 8; F 4.14.
- Problem: `#toasts` is a child of `body` (index.html:855, app.css:541, z-index 100). An open `<dialog>` is in the top layer, so every toast sits under its backdrop and its buttons are dead. SH knows it ("never while a dialog that caused it is open") but two places still rely on a toast inside an open dialog:
  - TM: the map editor's new "Reset the map" gives its only revert as a 10 s Undo toast while `#dlgEditor` is open. The user sees nothing and the map's edits are gone (data loss). The editor's existing toasts (copied, paste, Vehicles by BR applied) are already hidden today.
  - LIB: the weapon editor refuses Save with the toast "Some values aren't valid: fix the ones in red first." while the editor stays open, so Save looks dead. `myw.noChange` has the same problem.
- Fix: one rule in F 4.14, implemented once in SH's `toast()`: append `#toasts` to the topmost open `dialog[open]` (back to `body` when none), so a toast raised from a dialog shows above it. Keep SH's in-dialog messages where they exist (Import error line, Share "Copied", Settings field errors). LIB: show `myw.fixFirst` as a `.field.err`-style line in the editor foot as well. Add a manual check: Reset the map, then Undo, with the editor open.

### 2. AI unit mode leaks through programmatic navigation: the editor reopens over the wrong page

- Files: F 2.6, 6.1 item 1; TV 3; TM 3.3 row 13; SH 7; LIB 1.5 ("Open {tab}" toast actions); MODS 4 (`moShow`).
- Problem: F makes only the place tabs and the step bar inert in AI mode (`body.ai-on`) and lets every programmatic `showView()` run `aiEnd(false)`, the Cancel path that resumes the editor dialog. Ctrl K, typing in `#search` (which now switches to `vehicles`), and any toast action that calls `showView` ("Open My setups", "Open {tab}", "See progress", "Open the research plan") are programmatic. Result: the user lands on Test drive > Vehicle (or My library) and the editor modal reopens on top of it, while F's own rule says the editor lives over step 3. The picked-vehicle invariant then runs with `S.cfg` swapped back mid-flow.
- Fix: in F 6.1, while `S.ai`: `showView(name)` with `name !== 'maps'` does Cancel and stays on Map (it ignores the target); `#search` gets `disabled` under `body.ai-on`; the Ctrl K handler returns early when `S.ai`. Say it in TV 3 and SH 7, and add it to TV 7.3's manual checks.

### 3. First launch: the always-present sub-bar shows every tab and step, none of them bound

- Files: F 2.1, 6.1 (sub-bar always present, `sub-on` no longer toggled); SH 1.5, 12.3; code app.css:521 (`.onboard { inset: var(--top-h) 0 0 0 }`), app.css:1482-1484, app.js:652.
- Problem: today the sub-bar is hidden until `showView` sets `body.sub-on`, and the welcome overlay starts at `--top-h`. With a constant `--top-h` the sub-bar stays visible above the welcome screen. `showView` never runs there, so no `.ptabs` group is marked current, and nothing in F says groups are hidden by default: the five groups (17+ tabs and the 4 steps with empty values) show at once. Their click binding lives in `bindUI` (app.js:652), which onboarding never reaches: dead controls that look alive, exactly SH's "first launch: dead-but-alive top bar" point. SH 1.5 only disables the places and the search.
- Fix: F 6.1: `.ptabs { display: none }` and `.ptabs.on { display: flex }` set by `showView`; SH 1.5: `body.onboarding .subtabs > * { visibility: hidden }` (keep the 48 px bar so `--top-h` and the overlay inset stay right). Add to `tests/test_places.py`: no `.ptabs` is visible by CSS default.

### 4. The comparison tray on Prepare: two designs disagree, and the CSS that would show it does not win

- Files: GAME 8.1, 14 q5; TV 1.7, 7.2 (`compare.js`); F 6.1 item 4; code app.css:1248, 1042.
- Problem: GAME shows the tray on Prepare with `.layout.drawer-page .compare-tray { display: flex; ... }` and says it "outranks `body.no-sidebar .compare-tray` by specificity, so no JS". The real rule is `body.no-sidebar .sidebar, body.no-sidebar #compareTray { display: none }`: an id selector, which beats three classes. The tray stays hidden. TV, meanwhile, designs Prepare without the tray and toasts "{v} added to the comparison" when the tray is not displayed. Coders would ship GAME's dead rule and TV's toast, and the two docs keep saying different things.
- Fix: decide once in F 6.1 (recommended: show it, since Compare sits in the Prepare hero and the mockup shows it). Rule: `body.no-sidebar .layout.drawer-page #compareTray { display: flex; left: 18px; bottom: calc(var(--foot-h) + 12px) }` (id in the selector). Also give the tray a `z-index` above the drawer (today 20 vs 10: fine) and a `max-width` that keeps it inside the hero column (it sits bottom left, over the 320 px hero). TV keeps its toast for pages where the tray is really hidden (`offsetParent === null`), which then means Prepare never toasts. Write `--foot-h` into F 4.3 (GAME uses it, nobody defines it).

---

## Major (breaks "one style" or "harmonious", or risks a bug)

### 5. The shared dialogs and the window drop are designed twice, with different texts, keys and behaviours

- Files: LIB 7.1-7.4, 9; SH 10.3-10.5, 11.1, 13.4; MODS 0, 1.2, 7.4; TV 8 (`share.text`).
- Problem:
  - Share: `share.text` gets three different new texts (TV: "... It goes to their My library."; LIB: "... press Import in {where} and paste it. Or send them the .wtftd file."; SH: "Send this code or the .wtftd file to a friend. In WTFTD, they press Import in My library ..." with no placeholder). Copy: LIB keeps the "Copied" toast (hidden behind the dialog, issue 1), SH turns the button into "Copied".
  - Import: LIB adds `share.lands` + `#importLands` and per-kind toast subs ("Choose takes it to {where}."); SH adds `share.importWhere`, `#importErr` and other subs ("Find it in {where}: Choose prepares it."). Both rewrite `share.importedHint.challenge` differently: LIB without a placeholder, SH with `{where}`. `tests/test_challenges.py` compares placeholders across the 11 locales, so two half-done passes fail it. LIB opens Import from Challenges too (`#btnImportChallenges`); SH lists only three Import buttons.
  - Name prompt: LIB labels Rename with a new `action.rename`, SH with the existing `variant.rename`.
  - Drop: LIB 7.2 says a drop overlay "was considered and left out" and the rules are kept exactly; SH 11.1 adds the overlay and also says the rules are unchanged; MODS changes the Mods rules (drop goes where the current tab's Install would put it: hangar zips on Hangar scenes, `.zip`/`.blk` on Sights). SH's overlay text "Drop to install these mods" is wrong on Sights and for a `.blk`.
- Fix: SH owns Share, Import, Name prompt and the drop (F 3.3 "Shell > Dialogs"); LIB and MODS reference it and drop their own variants. Keep: SH's in-button "Copied" / "Saved to Downloads"; one `share.text` with `{where}` = `t('place.library')` filled by `openShareObj` (LIB's mechanism, SH's wording); one "where it lands" line (`share.importWhere`, built with `where()`), one `#importErr`; one set of `share.importedHint.*` (SH's, all with `{where}`, written to the 11 locales in one commit); `action.rename` as the Rename label (new, generic) and `variant.rename` left unused; Import also on Challenges (add `#btnImportChallenges` to SH 10.5). Drop: SH's overlay, MODS's per-tab routing, and the overlay text per Mods tab (`share.dropMods` for skins, sounds, mod vehicles; new "Drop to add these sights" on Sights; "Drop to install these hangar scenes" on Hangar scenes). LIB 7.2 updated.

### 6. The "War Thunder's folder isn't set" block and "Open Settings" exist in five versions

- Files: F 3.5; SH 6.2, 11.2, 13.4, 14 item 3; TM 4.3, 6.5 (`game.noFolder`, `action.openSettings`, `openSettings()` without a part); MODS 1.2, 6.1 (`game.noFolder` with another French text, `data-mosettings`); LIB 4.2 (`library.noGame`, "[Ouvrir les Paramètres]"); GAME 4, 8.3; TV 2.4, 7.2 (`settings.open`, `data-act="cdkSettings"`, an `openSettings(part)` that maps only `source` and `cdk`).
- Problem: one shared block, five wordings ("War Thunder's folder isn't set." / "War Thunder wasn't found on this PC." / "... n'est pas défini." / "... n'est pas indiqué."), three button labels ("Open Settings", "Ouvrir les Paramètres", "Set War Thunder's folder"), two keys for "Open Settings" (`settings.open`, `action.openSettings`), three bindings (`data-open-settings`, `data-mosettings`, `data-act="cdkSettings"`), and two `openSettings` designs (TV's id map vs SH's `data-sec` sections). TM's Launch reason line calls `openSettings()` with no part, so it opens Settings folded instead of on the folder.
- Fix: SH's `noGameHTML(extraKey?)` everywhere (Mods, My missions, 3D, Flight data, My battles, Launch reason line), sentence `game.notFound`, button `action.setGameDir` with `data-open-settings="game"`; a page that needs to say more passes one extra line (LIB's "missions can't be created or listed"). For the other Settings jumps (custom vehicles off, game data): one key `action.openSettings` "Open Settings" / "Ouvrir les paramètres" with `data-open-settings="cdk|source"`, handled by SH's one delegated listener. `openSettings(sec)` is SH's version (sections `general game start source cdk help uninstall`); TV 7.2's id map, `game.noFolder`, `settings.open`, `library.noGame`, `data-mosettings` and `data-act="cdkSettings"` go. SH test 12.4 item 4 then guards every literal.

### 7. "Go to Prepare with the picked vehicle" is implemented five ways: a race and divergent behaviour

- Files: F 2.5 (invariant inside `showView`, which is synchronous and calls the async `openVehicle`); LIB 8.3 (`toPicked()` awaited before `showView`); TM 6.2 (`setupForScenario` first line awaits `openVehicle`); TV 7.2 (`prepareVehicle(id)`: `await openVehicle` then `selectVehicle` then `showView('prepare')`); BAT 11.5 (`selectVehicle(BN.vehicle); showView('prepare')`, no await); LIB 8.4 (`#btnMwLoadout`); GAME 3.6 (`hgTestDrive` selects without opening).
- Problem: when the vehicle's details are not cached, `showView('prepare')` renders the drawer page with the previous `S.sel` while `openVehicle` is still fetching, then redraws: the Prepare page flashes the step 1 preview vehicle, and an edit made in that moment lands on the wrong setup. Five call styles also mean five chances to forget `S.openStep`, the `reveal` option or the map switch toast.
- Fix: one helper in app.js, named in F 2.5: `async function goStep(name, { vehicle, section } = {})` = `if (vehicle) selectVehicle(vehicle); await toPicked(); if (section) S.openStep = section; showView(name); if (section) renderDrawer({ reveal: section })`. Every entry uses it: preview "Prepare this vehicle", card double-click, LIB Choose (setup, map, mission), "Open the loadout", BAT "Prepare this aircraft", TM's Launch vehicle row and Map Back, TV's "Set it on the map". `showView`'s own invariant stays as the fallback for direct tab clicks.

### 8. "Game mode" names three different behaviours, and its two "applies everywhere" tooltips are written twice

- Files: F 4.16; GAME 0, 3.3, 5, 7, 8.2, 9.2, 10.1, 14 q1; TV 1.2, 8; TM 3.3 row 11.
- Problem: the label "Game mode" is used for (a) the global AB/RB/SB (`S.f.brMode`: sidebar, Compare dialog, editor vehicle picker), (b) page-own modes (Best vehicles' `BV.f.mode`, each lineup's mode: GAME deviation 10.1, against F 4.16), (c) a value filter with an "All" option (What changed). A player who sets RB in Best vehicles and sees AB in the grid has no way to tell. The global tooltip has two keys with two texts (TV `filters.gameModeHint`, GAME `filters.modeEverywhere`), and `upg.everywhere` gets two different texts (TV: "Stats stock or with every upgrade, everywhere in WTFTD: filters, sort, Compare, Best vehicles."; GAME: "Applies everywhere: vehicle stats, sorting, comparison and Best vehicles.").
- Fix: owner decides GAME 10.1. If page-own modes stay, they get their own words: "Mode for this ranking" / "Mode de ce classement" (Best vehicles), "Mode of this lineup" / "Mode de cette composition", What changed "BR changes in" / "Changements de BR en" (keeps All). Only the global control is called "Game mode", always with the same tooltip key (`filters.gameModeHint`; `filters.modeEverywhere` dropped). One `upg.everywhere` text (TV's, it names filters and sort too).

### 9. Delete, Undo and arming: one rule in F, four implementations and three timings

- Files: F 4.14, 4.15; TV 1.4 (card owned check: Undo 4 s); GAME 2 item 10, 3.2 (hangar cells: Undo raised from 4 s to 10 s "like every Undo of the app"); LIB 8.3 (`S.missionArm`, re-render, disarm on focus leaving the list); MODS 1.2, 7.2 (`MO.arm`, `MO.armTimer`, 4 s or 10 s, disarm on tab change); SH 12.1 (`arm(btn, label)`: DOM-based, disarm on blur); BAT 3, 11.3 ("the foundation's shared arming (step 8 helper)", which F does not define).
- Problem: the same gesture behaves differently per page (disarm on focus out, on tab change, on tick change, or never), and SH's `arm(btn)` keeps its state on the button element: Mods, created missions and the Test bench table re-render their rows (on poll, on the 5 s ping, after an install), which replaces the armed button and silently disarms or, worse, leaves a stale armed label. TV keeps a 4 s Undo for the card owned mark while F and GAME say 10 s.
- Fix: F 4.15 defines one state-based helper (SH builds it in its step 2, everyone uses it): `armed(key, { ms = 4000 })` where `key` is the row's id; it stores the armed key, re-renders through the caller, disarms after `ms`, on `focusout` of the list, on page or tab change. MODS passes `ms: 10000` for vehicle packages. Card owned Undo: 10 s. LIB, MODS and BAT drop their own timers.

### 10. One action, two keys; one key, two texts: a shared key table is missing

- Files: F 5.4 and every place's words section.
- Problem (each line is a drift across 11 locales waiting to happen):

  | concept | conflicting keys or texts | where |
  |---|---|---|
  | Clear filters | `filters.reset` vs `action.clearFilters` | TV deviation 2 vs F, LIB, GAME |
  | View .blk file | `action.preview` vs `action.view` (F defines both) | F 5.4, TV deviation 2 |
  | How it works (help fold) | `settings.howto` (exists) vs `help.how` (new) vs `action.more` | LIB, GAME, MODS vs BAT 9 vs SH 13.3 |
  | Done | `editor.done` vs `action.done` | TV 1.8 vs SH 13.3 |
  | Change | `action.change` (new in LIB and in TM) vs `ov.change` | LIB 9.1, TM 6.5, BAT 9 |
  | Reset | `action.reset` (BAT, not in F) vs `mods.reset` | BAT 12 item 3, TV 2.4 |
  | Remove | `action.remove` (new in GAME, not in F) | GAME 9.2 |
  | Open a tab from a toast | `library.openTab` "Open {name}", `mo.openTab` "Open {tab}", `myw.open`, `hg.openPlan`, `hg.openHangar`; TV's save toast action is just "My setups" (`nav.myVehicles`, no verb); TV keeps `#gridHangar` "My hangar" while GAME 1.2 calls it "Open My hangar" | LIB 1.5, MODS 6.1, TV 2.5, GAME 9.2 |
  | Saved toast | "Saved to My setups: {name}" vs `myw.saved` "Saved to {where}: {name}" with the full path "My library > My weapons" | TV 2.5, TM 6.5, LIB 9.2 |
  | Deleted toast | `library.deleted` vs `variant.deleted` vs `loadout.deleted`; FR "Supprimée" also used for a loadout (masculine) | LIB 9.1, TM 6.5, TV 2.4 |
  | Create again | `launch.createAgain` "Créer à nouveau" vs `cg.again` "Recréer" | TM 6.5, LIB 9.2 |
  | `share.text` | three texts | issue 5 |
  | `upg.everywhere` | two texts | issue 8 |
  | `myw.modifyHint` | LIB "Make your own version of this weapon, kept in {where}" vs GAME "... for custom pylons of aircraft and helicopters: it goes to {where}." | LIB 9.2, GAME 9.1 |
  | `cond.startMoved` | TV: no path, plus a button; TM: with `{where} > Edit on the map > You` | TV 8, TM 6.5 (see issue 12) |
  | `game.noFolder` | FR "défini" vs "indiqué" | issue 6 |
  | "Paramètres" | "Ouvrir les Paramètres" vs "Ouvrir les paramètres" | LIB 4.2 vs TM, MODS |

- Fix: add to F 5.4 a "shared keys" table that every place uses and none redefines: `action.clearFilters`, `action.view` (`action.preview` left unused), `settings.howto` for every "How it works" summary (`help.how` dropped; `action.more` "More" kept only for SH's in-row folds), `action.done` (also for the weapon picker and the editor), `action.change`, `action.reset`, `action.remove`, `action.rename`, `action.openSettings`, `action.openTab` "Open {name}" / "Ouvrir {name}" (replaces `library.openTab`, `mo.openTab`, `myw.open`; `hg.openPlan` and `hg.openHangar` become calls of it; TV's save toast and `#gridHangar` use it), `action.saved` "Saved to {name}: {item}" with `{name}` = the tab label only (no path), `action.deleted` "Deleted: {name}" / FR "Supprimé : {name}" kept neutral, `action.createAgain` "Create again" / "Créer à nouveau" (`cg.again` points to the same text). One text each for `upg.everywhere` (TV's), `myw.modifyHint` (GAME's), `cond.startMoved` (issue 12). F's test_places item 3 then checks this table first.

---

## Minor (readability, logic, or a contradiction a coder would have to arbitrate)

### 11. The Measured box's button has two labels

- Files: TV 1.6 (Lines table: "[Test bench] (`nav.bench`), kept as is"); BAT 5 ("Measure on the Test bench", `bn.measureIt`), BAT 13 q10.
- Problem: one control (I109, I493), two labels; TV's is a page name, not a verb.
- Fix: BAT's "Measure on the Test bench" / "Mesurer au banc d'essai" in both the preview and the Prepare hero; TV 1.6 updated.

### 12. The map editor's doors: TM says one, TV adds a second; `cond.startMoved` rewritten twice

- Files: TM 3.1 ("Nothing else opens it ... the editor has one door"); TV 2.4 Fuel and start ([Set it on the map] goes to step 3 and opens the editor), TV 8; TM 6.5.
- Problem: contradiction on where the editor can open from, and two texts for the sentence next to that button.
- Fix: keep TV's button (one click instead of a path) but route it through `goStep('maps')` (issue 7), then `setupForScenario` and `openEditor()` exactly as the Map panel's "Edit on the map" does; TM 3.1 lists it as the second door. `cond.startMoved`: TV's text (no path: the button is the path).

### 13. "Change" on the same `.pk-slot` component lands on different steps

- Files: TM 4.2, 4.3 (Launch vehicle row: click and "Change" go to Prepare); LIB 6.2, 6.3 (Challenges slot: "Change" goes to step 1, "same component and behaviour as Launch's recap"); TV 2.2 (Prepare's "Change vehicle" goes to step 1).
- Problem: "Change" next to a vehicle's name means "another vehicle" in Challenges and Prepare but "its setup" on Launch. LIB's claim of identical behaviour is false.
- Fix: on every slot, "Change" changes the thing named: vehicle row to step 1 (preview on the picked vehicle), map row to step 3. The setup summary under the vehicle name gets its own link "Prepare" / "Préparer" to step 2 (Launch and Challenges alike).

### 14. The setup summary is built by two different functions

- Files: TV 2.3 (`prepSummaries()` feeds the section heads and the step bar); TM 4.2 and LIB 6.2 (reuse the step bar's value); BAT 5, 11.5 (Test bench "Setup: {summary}" from `presetLabel`, `cheatsSummary(c)`, `countMods`).
- Problem: the same setup can read "Stock, 3 cheats" in the step bar and differently on the Test bench.
- Fix: BAT calls `prepSummaries(v, d, c)` (TV's) for its setup line; F 2.4 names it as the only source.

### 15. The Test drive feet put "Save to my library" in different slots

- Files: F 3.2; TV 2.5; TM 2.3, 4.1, 4.2.
- Problem: Prepare: right group, before the primary. Launch: left group, beside Back. Map: inside the map panel, not the foot. The same button moves around between neighbouring steps.
- Fix: F 3.2: Prepare and Launch put it in the same slot, right group, secondary, just before the primary (the dialogs' order: secondary then primary rightmost). The Map panel's Save stays where it is (it saves the map shown in the panel, not the step), and its tooltip names the destination like the other two ("Save to My maps").

### 16. The Test drive step pages break F's title rule, and Launch's title has no French

- Files: F 3.1 ("Title = the tab's label"), 5.4 (`launch.title` "Launch"); TV 2.2 ("Prepare the vehicle"); TM 4.2 deviation, 6.5 (`maps.title` "Choose the map" / "Choisissez la carte"; no `launch.title` change listed).
- Problem: every other place titles a page with its tab label; Test drive uses verb phrases, which is good here, but F does not say so and Launch's new title has no key change or FR.
- Fix: F 3.1 records the exception (a Test drive step page is titled by what to do); `launch.title` "Launch the mission" / "Lancez la mission"; French titles keep the imperative ("Préparez le véhicule", "Choisissez la carte", "Lancez la mission"), buttons the infinitive (as today).

### 17. The first place's name differs from the approved mockups

- Files: F 1.1; DVehicule, DPreparer, DLancer (all read "Essayer"); the computed task ("Try (FR Essayer)").
- Problem: F renames the approved working name in both languages; every place follows F. The reasons are good (verb among nouns, "essai" collides with "Banc d'essai"), but the owner approved "Essayer".
- Fix: ask the owner to confirm "Test drive" / "Test drive" before the words pass (F 6.7 step 7). Nothing else changes: `place.drive` is one key.

### 18. The In battle place id equals a page name

- Files: F 1.2 ("none of them equals ... a page name except `mods`"); BAT 1.1.
- Problem: `data-place="battle"` and page `battle` (Chat and log). Harmless today, a trap later (`S.menuPage.battle`, `PLACES.battle` vs `showView('battle')`).
- Fix: place id `ingame` (F 1.2, 6.1, BAT 11.1, `tests/test_places.py`). Zero cost now.

### 19. Keyboard: two small gaps

- Files: SH 7; F 2.6; TV 2.6; LIB 2.2.
- Problem: TV's Escape on step 1 first closes the Filters sheet (narrow windows); SH's and F's Escape order do not list it. Ctrl K always calls `showView('vehicles')`, so on My setups it throws the user out of the list that typing in the same field keeps filtering.
- Fix: F 2.6 and SH 7: add "close the Filters sheet" before "close the preview"; Ctrl K on `setups` only focuses `#search`.

### 20. Narrow windows: three tables, one extra breakpoint, and a step value with no home

- Files: F 3.6; SH 1.4, 14 item 2; TV 2.1 (1100 px); TM 2.9, 4.5 (1100 px).
- Problem: F's table (Support and Theme hide at 760 px) is superseded by SH's (from 1219 px; Game data hides at 760 px); Prepare and Map add a 1100 px step not in F's set; F says at 760 px "the current step's value moves into its page", but no step design says where.
- Fix: F 3.6 takes SH's table and lists 1100 px as a content breakpoint; each step page states its 760 px value line (Prepare: under the title; Map: above the bar; Launch: already in the recap; Vehicle: the results count line).

### 21. An icon-only button outside F's allowed list

- Files: F 4.4 (6 cases); TM 4.2, 4.3 (the recap rows' X `data-pk-clear`, tooltip "Remove").
- Problem: not a dialog X, not a chip x, not a dense repeated row action.
- Fix: a ghost `btn-sm` "Remove" / "Retirer" (`action.remove`), or F adds the case with its reason. The word is the clearer choice: the row already shows "Change" in words beside it.

### 22. Uninstall says "Remove" for deleting files

- Files: F 5.1 (Delete destroys; Remove takes out of a set); SH 6.9, 10.1, 13.4 (`uninstall.go` "Remove {n} part(s)", `uninstall.confirm` "Click again to remove {n} part(s)", summary "Remove what WTFTD put on this PC").
- Problem: the only place where Remove destroys data; French already says "Supprimer".
- Fix: EN "Delete {n} part(s)", "Click again to delete {n} part(s)", summary "Delete what WTFTD put on this PC" (or "Uninstall {n} part(s)"). French unchanged.

### 23. "Stop recording" borrows the armed-delete look

- Files: F 4.4 (`.btn-danger-solid` = the armed second click, a destructive primary); BAT 3, 11.3.
- Problem: a solid red button now means "click again to destroy" everywhere except Flight data, where it means "recording is on".
- Fix: while recording, `.btn-danger` (red text and border) with a pulsing `--danger` dot and "Stop recording"; keep `.btn-danger-solid` for destruction only.

### 24. 3D without a game folder behaves two ways

- Files: TV 1.6 (preview tile disabled with tooltip `model.needGame`); GAME 8.3 (every other entry opens the dialog with the no-game block).
- Problem: the same missing condition, two answers; the disabled tile gives its reason in a tooltip only.
- Fix: the tile stays enabled and opens the dialog with SH's no-game block (issue 6), like the catalogue, Skins and My weapons entries. `model.needGame` goes.

### 25. The Mods place count becomes a total

- Files: F 1.4 ("no totals on places"; Mods count keeps today's meaning); MODS 1.1, 9, 10 q1.
- Problem: with a count on each Mods tab, the place count is now a sum that includes every sight of the game's UserSights folder ("Mods 312"), which F calls "a number with no meaning" for My library.
- Fix: owner's call. Recommended: the Sights tab count and the place count use WTFTD's own sight library only, never the game's UserSights folder (the user's own files, listed but not managed). The place count stays small and still equals the sum of the tab counts; F 1.4 records the rule.

### 26. "Open a vehicle" has three labels

- Files: GAME 1.3, 5 (`fl.open` "Open this vehicle", comparison "Open"); BAT 3 ("Open this vehicle"); MODS 2.4, 4 ("Open in Test drive", also the tooltip on every vehicle link).
- Problem: since My game and In battle are now other places, "Open this vehicle" no longer says that the click leaves the page; MODS already fixed it for its row and for links.
- Fix: buttons that leave the place read "Open in Test drive" / "Ouvrir dans Test drive" (`action.openInDrive`): Best vehicles details, Flight data's sheet, Mods rows. The comparison dialog's column "Open" may keep the short word (inside a dialog, tooltip `action.openInDrive`).

### 27. Two "Difficulty" settings, both "for every ..."

- Files: TM 4.1 (Mission options > Every mission > Difficulty: chosen in game / Arcade / Realistic / Simulator); LIB 6.2 (`cg.diffLabel` "Difficulty, for every challenge": Easy / Normal / Hard; `cg.level` is also "Difficulty").
- Problem: a player who sets Difficulty in Launch can believe it drives the challenges, and the other way round.
- Fix: Challenges: "Challenge level, for every challenge" / "Niveau des défis, pour tous les défis"; Launch keeps "Difficulty" (the game's word for Arcade/Realistic/Simulator).

### 28. Stale cross-references left in the designs

- Files and fix, one line each:
  - GAME 1.3, 4: map links land on "Test drive > Map, its map dialog": the dialog is gone (TM 2.5); say "the map panel, shown without choosing it".
  - GAME 1.2: `#gridHangar` "Open My hangar" vs TV 1.5 "[My hangar] (kept)": one label (issue 10).
  - LIB 7.2: "a drop overlay was considered and left out": replaced by SH 11.1 (issue 5).
  - LIB 8.3: `data-mchoose` "if the Map designer moves the dialog inline, the last call follows them": TM did; write the final call (`openMapDialog` renders the panel).
  - TV 7.2: `openSettings(part)` id map: replaced by SH's sections (issue 6).
  - BAT 5: "Prepare this aircraft" uses `selectVehicle` + `showView`: replace with `goStep` (issue 7).
  - F 5.2 / 5.4: `ov.alarms` renamed "Audio": moot, the tab is gone (BAT deviation 2); remove it from F so nobody renames it.

---

## What holds well (checked, no change needed)

- Every old page name survives and maps to one place (F 2.3, orphans file); `wtftd.startView` and every `showView('<old>')` keep working, with the unknown-name guard.
- Ids that other files write unguarded (`#modsCount`, `#missionCount`, `#myMapCount`, `#hangarCount`, `#changeCount`, `#myWeaponCount`) each have exactly one home, and the tests proposed check it.
- `[data-pk-go]` with its `<span>` stays in the DOM inside `#view-launch` for `hgTestDrive` and `generate`; `generate` restores its own label.
- BAT's `data-place` to `data-hud` rename on `#ovHudPlace` removes the one selector clash with the new place markup; MODS keeps `#moTabs` buttons off `.subtab` so the generic tab binding can't swallow them.
- macOS: the three Windows/Linux pages, the cockpit button and the Measured box stay gated by their existing readers (now scoped to `.subtab[data-view]`), and In battle says why it shows one tab.
- The page `<title>`, the locale files and the `overlay.*` keys are untouched by every design; no design adds inline handlers.
