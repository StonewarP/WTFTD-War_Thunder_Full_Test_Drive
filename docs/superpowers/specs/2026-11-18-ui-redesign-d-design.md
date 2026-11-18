# UI redesign "D" - design

Date: 2026-11-18. Branch: `experimental` (not main). Status: written, reviewed for harmony (28 issues, all settled),
approved by the owner on 2026-11-18 with their two answers (section 8). Written in English like the rest of the repo; the UI
ships in the 11 locales. The detailed design lives in [2026-11-18-ui-redesign-d/](2026-11-18-ui-redesign-d/); this
file is the entry point.

## 1. Intent

Players find WTFTD messy and don't understand where things are. The app does a lot (598 features, controls and
settings counted in the [inventory](2026-11-18-ui-redesign-d/inventory.md)), but its organisation grew page by page:

- three levels of tabs (menu, sub-tab, then tabs inside the page: In flight > My overlay > HUD);
- pages grouped by data type, not by what the player wants to do (Mods under Vehicles, Challenges under My missions,
  My battles under In flight);
- the player's own things spread over four menus (My vehicles, My maps, My weapons, My missions);
- the main action (vehicle + map, Create mission) in a small floating bar at the bottom, and nothing saying that the
  mission is then in the game under Single missions > User missions;
- icon-only buttons whose meaning is in a tooltip (two different gears, a "play" icon that launches nothing).

Of four mockups (A guided path, B vehicle sheet, C game menu, D), the owner chose **D**: today's look, one navigation
level named by intent, a 4-step path for the main job, nothing hidden without a summary.

The owner's conditions, in their words:
"chaque menu et settings doit être lisible et instinctif" (every menu and setting readable and intuitive),
"surtout pas de perte de fonctionnalité ou bug" (above all no lost feature and no bug),
"tout doit être harmonieux et logique" (harmonious and logical),
"le style doit être consistant et constant" (one consistent, constant style).

## 2. Goals, non-goals, anti-goals

Goals
- Five places in the top bar, one row of tabs under each, the same page template everywhere.
- The main job as a visible path: Test drive > 1 Vehicle, 2 Prepare, 3 Map, 4 Launch, each step showing what is chosen,
  the last one saying where the mission is in the game.
- Every inventory item (I001-I598) keeps a home. Nothing gets harder to reach, except by one click that opens a fold
  showing what is inside (the cases: Settings sections, Mission options in Launch, the Map settings card the first
  time; decisions.md, builder answers 3).
- One style guide (colour roles, type scale, spacing, one definition per component), one vocabulary (one verb per
  action, the same word for the same thing everywhere), one rule for destructive actions.
- Fix the confusing points the inventory found (175) and the latent bugs it found on the way (Enter closes Settings
  without saving, toasts hidden under open dialogs, a created mission deleted without confirmation, ...).

Non-goals
- New features. Each one found in the mockups or proposed by a designer was left out unless it fixes a confusion (the
  calls are in [decisions.md](2026-11-18-ui-redesign-d/decisions.md) and the foundation's decisions log). Examples left
  out: a "search everywhere" box, renaming setups, bulk delete on every list, sharing My weapons, per-map settings.
- A new look. Colours, fonts and the dark/light themes stay; they get rules, not a repaint.
- Server changes, apart from one small Settings fix (shell-settings.md 12.5) and nothing else.

Anti-goals (a failure even if it works)
- A feature, setting, shortcut or piece of information that existed and can no longer be found.
- A saved setup, mission, map, weapon, overlay profile, filter or preference of a user that no longer loads
  (`user/*.json` and the `wtftd.*` browser keys stay compatible; old page names keep working).
- Two words for one action, one word for two things, a component drawn two ways, an icon whose meaning changes by page.
- A page that only works on a wide screen, in dark theme, or on Windows when it worked elsewhere before.

## 3. Constraints

- Vanilla HTML/JS/CSS, no build step; the page CSP forbids inline handlers and scripts (`tests/test_safety.py`).
- Every string is an i18n key in `web/locales/en.json` with the 10 other locales updated in the same change; texts
  never use long dashes; other community tools are never named.
- The in-game overlay reads `web/locales`; the app window is found by the page `<title>`: both untouched.
- My overlay, Flight data and Test bench stay Windows and Linux only.
- Prefer moving existing DOM and code over rewriting it: every `#view-<name>` keeps working, ids that other files
  write keep one home (foundation 6.4).
- Work happens in `C:\Users\pierr\Downloads\WTFTD\experimental` (branch `experimental`); the owner's app and the
  repository are in `WTFTD\main`. Main is merged in at each of its releases, with a diff of `web/` against the
  inventory; experimental ships only when the owner says so (decisions.md, builder answers 2).
- The approved mockups are in [mockups/](2026-11-18-ui-redesign-d/mockups/) and on the private Design artifact.

## 4. The shape

| Place (EN / FR) | Tabs, in order | Default |
|---|---|---|
| **Test drive** / Test drive | step bar: Vehicle, Prepare, Map, Launch | Vehicle |
| **My library** / Ma bibliothèque | My setups, My maps, My missions, My weapons, Challenges | My setups |
| **In battle** / En partie | My overlay, Flight data, Chat and log, Test bench | My overlay (Chat and log on macOS) |
| **My game** / Mon jeu | My hangar, My battles, Best vehicles, Weapon catalogue, What changed | My hangar |
| **Mods** / Mods | WT Live, Skins, Sounds, Mod vehicles, Sights, Hangar scenes | WT Live |

The top bar also keeps: the vehicle search (Ctrl K; typing goes to the Vehicle step), the game and data status, the
update button, Feedback, Support, Theme, Settings and the account pill, each with a word or a visible reason
(shell-settings.md). Settings is regrouped in sections, each setting as label, value, one-line help.

Test drive in short:
1. **Vehicle**: today's filter sidebar, every filter kept; folded groups show their value, active filters are chips
   above the grid; a preview panel (the drawer's hero) with labelled buttons Favourite, Owned, Compare, 3D, Wiki;
   "Prepare this vehicle" (or double-click a card).
2. **Prepare**: today's vehicle panel as a page (same `#drawer`, `.layout.drawer-page`), every section with a one-line
   summary when folded: Loadout, Ammunition, Characteristics, Cheats, Fuel and start, Advanced; Save to my library,
   Share, View .blk file; "Choose the map".
3. **Map**: the map list (test drive, ground battles, others, my maps), a click chooses the map; the map panel with its
   variants and settings; the scenario editor opens from here.
4. **Launch**: the recap (vehicle, setup, map), mission options, Create mission, then where the mission is in the game
   and "Open War Thunder".

## 5. How the documents fit

Order of authority when two say different things: [decisions.md](2026-11-18-ui-redesign-d/decisions.md), then the
[review](2026-11-18-ui-redesign-d/review.md)'s fixes, then the [foundation](2026-11-18-ui-redesign-d/foundation.md),
then the place documents.

| Document | What it decides |
|---|---|
| [foundation.md](2026-11-18-ui-redesign-d/foundation.md) | places and tabs, navigation (`PLACES`, `showView`, `goStep`, old page names), page and dialog templates, narrow windows, the style guide, the vocabulary and the shared keys table, implementation principles, tests, order of work, decisions log |
| [try-vehicle-prepare.md](2026-11-18-ui-redesign-d/try-vehicle-prepare.md) | Test drive steps 1 and 2, the preview, the compare tray, the AI unit loadout mode |
| [try-map-launch.md](2026-11-18-ui-redesign-d/try-map-launch.md) | Test drive steps 3 and 4, map settings, saved variants, the scenario editor's doors, mission options |
| [library.md](2026-11-18-ui-redesign-d/library.md) | My library: setups, maps, missions, weapons and the weapon editor, challenges |
| [in-battle.md](2026-11-18-ui-redesign-d/in-battle.md) | In battle: My overlay in 5 sections, Flight data, Chat and log, Test bench, cockpit window |
| [my-game.md](2026-11-18-ui-redesign-d/my-game.md) | My game: hangar, battles, best vehicles, weapon catalogue, what changed, the compare dialog and 3D viewer |
| [mods.md](2026-11-18-ui-redesign-d/mods.md) | Mods: the six tabs, install, repair, delete, the game-running guards |
| [shell-settings.md](2026-11-18-ui-redesign-d/shell-settings.md) | top bar, keyboard, toasts, first launch, Settings, the shared dialogs (Share, Import, Name prompt, drop), uninstall |
| [orphans.md](2026-11-18-ui-redesign-d/orphans.md) | the one inventory item no place claimed at first (I005) |
| [review.md](2026-11-18-ui-redesign-d/review.md) | the harmony and consistency review: 28 issues and their fixes |
| [decisions.md](2026-11-18-ui-redesign-d/decisions.md) | the lead's call on every review issue and every designer question |
| [inventory.md](2026-11-18-ui-redesign-d/inventory.md) | today's UI: 598 items with their code, conditions and saved state; coupling risks; confusing points |

## 6. Safety

- Coverage: every item I001-I598 is claimed by a place document (its "how": kept, moved, renamed, merged). The last
  step of the work walks the inventory and checks each item in the running app or in a test.
- Tests: the existing tests that read `web/` are listed with what changes (foundation 6.6); a new static
  `tests/test_places.py` checks the places, the step bar, the shared keys in all 11 locales, that superseded keys and
  literal `showView('prepare'|'maps'|'launch')` calls are gone, and that every tab count id has one home.
- Manual checks in the Edge app window, on a scratchpad copy of the app (the launch.json previews write into the real
  `user/`), listed per place, run by the builder with the inventory pass; game-only behaviours go to
  `docs/ingame-checklist.md` for the owner, who also looks at the app after Test drive is done and at the end.
- README, wiki, screenshots and `docs/demo.gif` are redone at the merge to main, not during the experimental work.
- Order of work (foundation 6.7): small steps that each leave the app working, router and bars first, the drawer as
  Prepare, then each place, then the words in 11 locales, then the inventory pass.

## 7. Calls made without the owner

Every call is in [decisions.md](2026-11-18-ui-redesign-d/decisions.md) with its reason. The ones the owner may want to
check first:
- A map tile click chooses the map (today it only opens a dialog where a variant must be chosen).
- Page-own modes stay (Best vehicles, each lineup, What changed keep their own AB/RB/SB, renamed so they don't read as
  the global "Game mode").
- Destructive actions: Undo for 10 s when WTFTD can put it back, a two-click button (4 s) when it can't, everywhere.
- French "stock" becomes "Série" everywhere; French says "vous" everywhere.
- My overlay goes from 7 inner tabs to 5 sections (Lines and alarms, Text and blocks, HUD, Minimap, Display and keys).
- Mods tabs "Vehicles" and "Hangars" become "Mod vehicles" and "Hangar scenes"; "Battle" becomes "Chat and log";
  the Weapons page becomes "Weapon catalogue"; "My vehicles" becomes "My setups".
- Mission options (title, file, type, description, difficulty) move from the bottom bar's gear to the Launch step.
- Settings keeps Feedback, Support, Theme and Game data in the top bar (the mockup left them out).

## 8. The owner's answers (2026-11-18)

1. The first place is named **Test drive** (EN and FR).
2. Settings are **saved at each change, with one Done button** (with the small server.py change it needs).
3. The design is approved as written, with the calls of section 7.

## 9. Left to the builder

The implementation plan (next, after approval), the exact CSS of each component within the style guide's values, the
order of commits inside each step of foundation 6.7, the in-game checks, and the few facts marked "the builder checks"
(the premium filter hint, download sizes).
