# WTFTD direction D - design foundation

Status: the rules every place designer follows. Written 2026-11-18 from the approved D mockups (DVehicule, DPreparer, DLancer), the inventory (I001-I598, its Coupling and Confusing lists) and today's `web/` code (app.css tokens, app.js MENUS/showView/renderDrawer, maps.js renderPickbar, index.html).

Revised the same day after the harmony review (`review.md`, 28 issues) and the lead's calls (`decisions.md`). Order of authority: `decisions.md`, then the review's fixes, then this document, then the place documents. Section 7 logs the lead's calls in short; section 8 lists the two points that wait for the owner.

How to read it: each section states a decision, then the reason in one line. "Keep" means existing code or markup stays as it is. Ids, keys and classes are the real ones in `web/`.

The owner's four conditions, used as the test for every decision below:
readable and intuitive menus and settings; no lost feature and no bug; harmonious and logical; one consistent, constant style.

---

## 0. Decisions at a glance

| Topic | Decision |
|---|---|
| Place 1 name | **Test drive** (FR **Test drive**), not "Try"; confirmed by the owner (section 8) |
| Navigation | one level: 5 places in the top bar, one row under it (tabs, or the step bar for Test drive) |
| Going to a step | `goStep(name, { vehicle, section })` is the only way code goes to Prepare, Map or Launch (section 2.5) |
| Shared pieces | the shell (`shell-settings.md`) owns `toast()`, the Share, Import and Name prompt dialogs, the window drop, the no-game block `noGameHTML()`, `openSettings(sec)` and the `armed()` helper; places call them and never redesign them (3.3, 3.5, 4.14, 4.15) |
| Shared words | the shared keys of section 5.4: every place uses them, none redefines them |
| Page address | the page name (= `#view-<name>` id), unique across places; the place is derived from it |
| Old page names | all 17 survive as page names, so every `showView('<old>')` and a stored `wtftd.startView` keep working; unknown names fall back to `vehicles` |
| New pages | `prepare` (Test drive step 2, hosts the drawer as a page) and `launch` (step 4) |
| Drawer | stays the same `#drawer` element in `.layout`: side panel = Vehicle step preview, `.layout.drawer-page` = the Prepare page, side panel again for the AI unit loadout |
| Pickbar | gone; `#pickbar` id moves to the step bar group, `renderPickbar()` paints the step values and the Launch recap; `[data-pk-go]` (with its `<span>`) lives in `#view-launch` |
| Mods | its six inner tabs (`#moTabs`) become the Mods place's tab row |
| Inner view switches | My hangar and My overlay keep theirs as an inline `.seg` in the page; What changed's ten groups are choice chips (4.6); never a second tab row |
| Global search | stays a vehicle search; typing switches to Test drive > Vehicle (the mockup's "search everywhere" is a separate feature, not part of this move) |
| Counts | on the tab that opens the list; Mods: a count on each Mods tab and the place count = their sum (sights: WTFTD's own library only); a "new" dot on My game when What changed has unseen rows |
| French | "vous" everywhere (today 84 "vous" lines against 75 "tu" lines) |
| Destructive actions | Undo toast when WTFTD can put it back, two-click armed button when it can't (one rule and one `armed()` helper, section 4.15) |
| Buttons | every button carries a word; icon-only only in the 6 listed cases (section 4.4) |

---

## 1. Places and tabs

### 1.1 Why "Test drive" and not "Try"

Decision: the first place is **Test drive** in every language where the game says "Test drive" (EN, and FR where the app's French already says "Test drive": `hg.test`, `maps.official` "Cartes de test drive"). Confirmed by the owner on 2026-11-18.

The approved mockups (DVehicule, DPreparer, DLancer) read "Essayer"; the owner chose "Test drive" for the reasons below. The name lives in one key, `place.drive`; the only other label that writes it is `action.openInDrive` ("Open in Test drive"). Help paths get it from `where()` (2.2), so a rename touches those two keys.

- It is the app's own name (War Thunder Full Test Drive) and the game's button players already know: the place says exactly what happens there.
- The other four places are nouns ("My library", "In battle", "My game", "Mods"); "Try" was the only verb.
- In French "Essai/Essayer" would collide with "Banc d'essai" (Test bench, `nav.bench`) and with "essais" in the bench texts.
- The one-click button of My hangar and Best vehicles that today says "Test drive" (`hg.test`) becomes **Create mission** (`action.generate`, the shared key; `hg.test` is left unused): it is select + create mission, it does not go to the place, so "Test drive" means one thing.
- The Map step's kind "Test drive maps" (`maps.official`) keeps its name: those are the game's test drive maps, same meaning.

### 1.2 The five places (top bar, in this order)

| id (`data-place`) | EN | FR | i18n key (new) | default tab |
|---|---|---|---|---|
| `drive` | Test drive | Test drive | `place.drive` | Vehicle (step 1) |
| `library` | My library | Ma bibliothèque | `place.library` | My setups |
| `ingame` | In battle | En partie | `place.ingame` | My overlay (Chat and log on macOS) |
| `game` | My game | Mon jeu | `place.game` | My hangar |
| `mods` | Mods | Mods | `place.mods` | WT Live |

Ids are new words on purpose: none of them equals an old MENUS key (`vehicles`, `maps`, `weapons`, `missions`, `inflight`) or a page name, except `mods`, whose only page is `mods` (same pattern as today's `vehicles` menu holding the `vehicles` page). In battle is `ingame`, not `battle`, because `battle` is the Chat and log page: `S.menuPage.battle`, `PLACES.battle` and `showView('battle')` would name two different things.

Default tab rule (all places): the first visible tab; then the place reopens the tab last used in this session (`S.menuPage[place]`, memory only, as today). Mods keeps its persisted `wtftd.modsTab`; its default for a new user changes from `skins` to `live` so the first tab is the default tab like everywhere else.

### 1.3 Tabs of each place (sub-bar, in this order)

Each tab is a page `#view-<name>`. Labels are self-contained (they carry "My" when the item is the user's), so the same name is used on the tab, as the page title and in every help text that points to it.

**Test drive** (step bar, section 2.4)

| # | page | EN | FR | key |
|---|---|---|---|---|
| 1 | `vehicles` | Vehicle | Véhicule | `drive.vehicle` |
| 2 | `prepare` (new) | Prepare | Préparer | `drive.prepare` |
| 3 | `maps` | Map | Carte | `drive.map` |
| 4 | `launch` (new) | Launch | Lancer | `drive.launch` |

**My library** (what the user saved; order follows the Test drive path: vehicle, map, mission, then the extras)

| page | EN | FR | key | count id |
|---|---|---|---|---|
| `setups` | My setups | Mes configurations | `nav.myVehicles` (text changes) | `#setupCount` |
| `mymaps` | My maps | Mes cartes | `nav.myMaps` | `#myMapCount` |
| `missions` | My missions | Mes missions | `nav.missions` | `#missionCount` (moves here from the old top tab) |
| `myweapons` | My weapons | Mes armes | `nav.myWeapons` (FR text changes from "Mon armement") | `#myWeaponCount` |
| `challenges` | Challenges | Défis | `nav.challenges` (unchanged, test_challenges needs it) | - |

**In battle** (tools used while playing)

| page | EN | FR | key | platform |
|---|---|---|---|---|
| `overlay` | My overlay | Mon overlay | `nav.overlay` | Windows, Linux |
| `flight` | Flight data | Données de vol | `nav.flight` | Windows, Linux |
| `battle` | Chat and log | Chat et journal | `nav.battle` (text changes from "Battle") | all |
| `bench` | Test bench | Banc d'essai | `nav.bench` | Windows, Linux |

"Battle" as a tab of "In battle" said nothing; the page is the game chat and the battle log.

**My game** (my record first, then the game's reference data)

| page | EN | FR | key | count id |
|---|---|---|---|---|
| `hangar` | My hangar | Mon hangar | `nav.hangar` | `#hangarCount` |
| `history` | My battles | Mes batailles | `nav.history` | - |
| `best` | Best vehicles | Meilleurs véhicules | `nav.best` (test_best_page needs it) | - |
| `weapons` | Weapon catalogue | Catalogue d'armes | `nav.weapons` and `arm.title` (texts change) | - |
| `changes` | What changed | Ce qui a changé | `nav.changes` | `#changeCount` (unseen rows, accent) |

**Mods** (the six tabs of `#moTabs`, one page `mods`)

| `data-tab` | EN | FR | key |
|---|---|---|---|
| `live` | WT Live | WT Live | `mo.live` |
| `skins` | Skins | Skins | `mo.skins` |
| `sounds` | Sounds | Sons | `mo.sounds` |
| `vehicles` | Mod vehicles | Véhicules mods | `mo.vehicles` (text changes) |
| `sights` | Sights | Viseurs | `mo.sights` |
| `hangars` | Hangar scenes | Décors de hangar | `mo.hangars` (text changes) |

"Vehicles" and "Hangars" collided with the Vehicle step, "My hangar" and the game's vehicles. Every Mods tab but WT Live shows its count; the Mods count `#modsCount` sits on the Mods place in the top bar and is the sum of the tab counts (rule in 1.4).

### 1.4 Counts

- A count says how many items a list holds and sits on the tab that opens that list (`.tab-count`, hidden when empty, as today).
- One exception per need: Mods has one page, so besides its tab counts its total sits on the place; What changed counts unseen rows, so its count uses `.tab-count.new` (accent) and `changes.js chUnseen` also toggles `.has-new` on `.tab[data-place="game"]` (a 6 px accent dot), because the tab is not visible from other places.
- Mods counts: Skins, Sounds, Mod vehicles, Sights and Hangar scenes each show a count (WT Live has none), and `#modsCount` on the place equals their sum, so the two numbers always agree. The Sights count, and so the place count, counts WTFTD's own sight library only, never the game's UserSights folder (the user's own files, listed on the Sights tab but not managed by WTFTD); otherwise the place would read "Mods 312".
- No other totals on places (the mockup's "Ma bibliothèque 14" adds setups, maps, missions and weapons: a number with no meaning).

### 1.5 macOS

- Hidden on macOS, by the existing gates (`overlay.js:597`, `flight.js:256`, `bench.js:405` toggle `.hidden` on the first `[data-view=X]`, which must stay the tab button): My overlay, Flight data, Test bench, the Cockpit button (Flight data), the Measured block in Prepare.
- In battle then shows one tab, Chat and log, and a one-line note under its page head: "My overlay, Flight data and Test bench need Windows or Linux." (`battle.macNote`, FR "Mon overlay, Données de vol et Banc d'essai demandent Windows ou Linux."). Today the menu shrinks with no word.
- My battles is in My game and works on every platform.

---

## 2. Navigation model

### 2.1 Shape of the screen

```
top bar (60 px)      brand | 5 places | vehicle search | Game | Data | Feedback | Support | Theme | Settings
sub-bar (48 px)      the current place's tabs, or the Test drive step bar
#updateBanner        (unchanged, still a preceding sibling of main.layout)
main.layout          sidebar (Vehicle step and My setups only) | .content (scroll root) | #drawer | #compareTray
```

The sub-bar is always present, so `--top-h` becomes constant: `calc(var(--bar-h) + var(--sub-h))` set on `:root`, and `body.sub-on` is no longer toggled. Reason: one constant layout height (fixes the onboarding inset, `.bt-log` height and banner rules that depended on `sub-on`).

Only the current place's group shows in it: `.ptabs { display: none }` and `.ptabs.on { display: flex }`, the `.on` class set by `showView` (6.1 item 3). On first launch `showView` never runs and the tab bindings (`bindUI`) are not made, so the bar keeps its 48 px but shows nothing: `body.onboarding .subtabs > * { visibility: hidden }` (the shell's 1.5 sets `body.onboarding`). Without these two rules the welcome screen would show all five groups, 17 tabs and four empty steps, none of them bound.

### 2.2 How a page is addressed

- A page is addressed by its page name, which is the id of its view: `showView('setups')` shows `#view-setups`. Page names are unique across places, so the place is derived (`placeOf(name)`).
- The written form "place > tab" (for help texts, the wiki and this doc) is built from keys, never typed by hand: `where('setups')` returns "My library > My setups" from `place.library` + `nav.myVehicles`. Help texts take it as a placeholder (`{where}`), so a later move changes one table, not 11 locale files.
- Mods inner tabs are addressed as `showView('mods')` then the existing `#moTabs` click logic (`MO.tab`, `wtftd.modsTab`).

### 2.3 Every old page name and where it goes

| old name (MENUS) | old place | new place > tab | change for callers |
|---|---|---|---|
| `vehicles` | Vehicles | Test drive > 1 Vehicle | none |
| `best` | Vehicles | My game > Best vehicles | none |
| `setups` | Vehicles | My library > My setups | none |
| `hangar` | Vehicles | My game > My hangar | none |
| `changes` | Vehicles | My game > What changed | none |
| `mods` | Vehicles | Mods (place) | none |
| `maps` | Maps | Test drive > 3 Map | none |
| `mymaps` | Maps | My library > My maps | none |
| `weapons` | Weapons | My game > Weapon catalogue | the `closeDrawer()` in showView goes (section 6.3) |
| `myweapons` | Weapons | My library > My weapons | none |
| `missions` | My missions | My library > My missions | none |
| `challenges` | My missions | My library > Challenges | none |
| `overlay` | In flight | In battle > My overlay | none |
| `flight` | In flight | In battle > Flight data | none |
| `battle` | In flight | In battle > Chat and log | none |
| `history` | In flight | My game > My battles | none |
| `bench` | In flight | In battle > Test bench | none |
| - | - | Test drive > 2 Prepare (`prepare`) | new page |
| - | - | Test drive > 4 Launch (`launch`) | new page |

Legacy alias: none is needed, because no page is renamed. The only guard is for names that are not pages at all (an old or broken `wtftd.startView`, a typo): `showView` falls back to `vehicles` instead of throwing on `MENUS[undefined]` (today a stored unknown name crashes boot). `reloadOnPage()` keeps storing `$('.view:not(.hidden)').id` minus `view-`; it works because `#view-prepare` and `#view-launch` are real `.view` elements.

`startView = 'prepare'` after a reload: if a vehicle is picked (`S.pick.vehicle`, persisted by `savePick`), showView opens it on Prepare; if not, it falls back to `vehicles`.

### 2.4 The Test drive step bar

Markup: the Test drive group of the sub-bar. Its steps are tabs (`.subtab[data-view]`), so the generic tab click, the active state and the platform gate logic need nothing new. The group keeps the id `pickbar`, so `bindMaps` (`maps.js:461-462`, bound by id at boot) does not throw.

```html
<div class="ptabs steps" data-place="drive" id="pickbar">
  <button class="subtab step-tab" data-view="vehicles"><i class="st-n">1</i><span><small data-i18n="drive.vehicle"></small><b id="stVehicle"></b></span></button>
  <svg class="ic-sm st-sep"><use href="#i-chev"/></svg>
  <button class="subtab step-tab" data-view="prepare">…<b id="stPrepare"></b>…</button>
  …  maps (#stMap), launch (#stLaunch)
</div>
```

`renderPickbar()` keeps its name and its callers (maps.js, library.js, hangar.js, challenges.js, app.js) and now fills `#stVehicle`, `#stPrepare`, `#stMap`, `#stLaunch`, the `.done` / `aria-disabled` states, and the Launch recap (`#launchRecap`).

`prepSummaries(v, d, c)` is the only source of a setup's summary: the Prepare section heads, the step 2 value, Launch's recap, the Challenges vehicle slot and the Test bench's "Setup: {summary}" line all call it, so one setup never reads two ways.

What each step shows (always the chosen value, never only a number):

| step | value shown | empty value | done when |
|---|---|---|---|
| 1 Vehicle | picked vehicle's short name (`I18N.unit`) | "Choose one" / "À choisir" (`drive.chooseOne`) | a vehicle is picked |
| 2 Prepare | "<loadout short>, <cheats>" plus ", <n> characteristics changed" when any, from `prepSummaries(v, d, c)` (Test drive steps 1-2 design; built on `presetLabel`/`loadout.customShort`, `cheatsSummary()`, `countMods`); mockup: "Stock, 3 cheats" (FR starts with "Série", section 5.2) | "Stock, no cheats" | a vehicle is picked (it is valid as stock) |
| 3 Map | saved map name or scenario name (`savedVariant()?.name` or `scenarioName`), with "Not made for this vehicle" in warn colour when `!scenarioFits` | "Choose one" | a map is picked |
| 4 Launch | "Create the mission and play" / "Créer la mission et jouer" (`drive.launchSum`), then "Mission created" / "Mission créée" (`drive.created`) once `S.lastGen` matches this vehicle + map | - | the mission of this pair was created |

Step visuals: number circle 24 px (`.st-n`): current = accent ring and accent number; done = `--ok` fill with a check; not reachable = muted at 50 % opacity. The current step also gets the tab underline (2 px accent). Numbers are used only here (section 4.13 removes them from the Prepare sections).

Reachability:
- 1 Vehicle and 3 Map: always (a mission is a vehicle and a map, picked in any order, as today).
- 2 Prepare: only once a vehicle is picked; before that the step has `aria-disabled="true"` and the tooltip "Choose a vehicle first" / "Choisissez d'abord un véhicule" (`drive.needVehicle`); a click on it goes to step 1.
- 4 Launch: always; it shows what is missing with a button to the step that fixes it (the recap slots reuse `.pk-slot`, `data-pk="vehicle|map"`, handled by the existing `onPickbarClick`). Create mission stays disabled until both are picked, and the reason is written next to it, not only in a tooltip.

Back and Next: every step ends with the Test drive foot (section 3.2): Back on the left (ghost, "Back" / "Retour", `drive.back`), one primary Next on the right named after what it does:

| step | Next (primary) | EN / FR | key |
|---|---|---|---|
| 1 | in the preview panel foot (`data-act="select"`) | Prepare this vehicle / Préparer ce véhicule | `drive.next.prepare` |
| 2 | Prepare foot | Choose the map / Choisir la carte | `drive.next.map` |
| 3 | Map foot | Review and launch / Vérifier et lancer | `drive.next.launch` |
| 4 | Launch | Create mission / Créer la mission | `action.generate` |

Step 1 also takes a double click on a card as "Prepare this vehicle" (mockup), said under the button: "Or double-click a card." / "Ou double-cliquez sur une carte." (`drive.dblHint`).

### 2.5 Cross-page jumps into Test drive

Three verbs, three landings (vocabulary in section 5):

| verb | what it does | lands on | callers |
|---|---|---|---|
| **Open** (a vehicle) | shows it, does not change the mission | Step 1 with the preview panel on that vehicle | unchanged pairs `showView('vehicles'); openVehicle(id)`: best.js:220, compare.js:226, flight.js:327, history.js:122, weapons.js:329, hangar.js:187/254, challenges.js:105 (slot), mbFollow, skins row link |
| **Choose** (a setup, map or mission from My library, a challenge vehicle) | makes it the mission's vehicle and/or map | setup: Step 2 Prepare; map: Step 3 Map with it picked; saved or created mission: Step 4 Launch | library.js:72 (setup), :121 (saved map), :259 (created mission, today "Load"); combo Choose in library.js; all through `goStep` |
| **Create mission** (one click) | picks the vehicle, creates the mission on the picked map; toast with "Open War Thunder" (primary) and "Open in Test drive" (`action.openInDrive`, Step 1 preview of that vehicle) | stays on the page | hgTestDrive (My hangar, Best vehicles), library rows, Challenges |

The label of Open: a button or link that leaves its place for Step 1 reads **Open in Test drive** / **Ouvrir dans Test drive** (`action.openInDrive`): Best vehicles details, Flight data's sheet, Mods rows, the Create mission toast; every vehicle link (`mbVehicle`, history.js) carries it as its tooltip. Inside Test drive, "Open" alone is enough. The comparison dialog's "Open" column may keep the short word, with `action.openInDrive` as its tooltip.

**`goStep`: the only way code goes to a step with the picked vehicle.** One helper in app.js, next to `showView`:

```js
// the picked vehicle is open before a step shows it (no flash of the previous vehicle, no edit landing on it)
const toPicked = async () => { if (S.pick.vehicle && S.sel?.id !== S.pick.vehicle) await openVehicle(S.pick.vehicle); };
async function goStep(name, { vehicle, section } = {}) {
  if (S.ai) return showView(name);              // AI unit mode: showView cancels and stays on Map (6.1 item 1)
  if (vehicle) selectVehicle(vehicle);
  await toPicked();
  if (section) S.openStep = section;            // openVehicle resets it, so it is set after
  showView(name);
  if (section) renderDrawer({ reveal: section });
}
```

- Every programmatic jump to `prepare`, `maps` or `launch` uses it: the preview's "Prepare this vehicle" (`data-act="select"`: `goStep('prepare', { vehicle: S.sel.id })`) and the card double-click; My library's Choose (setup to `prepare`, map to `maps`, saved or created mission to `launch`), My weapons' "Open the loadout" (`goStep('prepare', { section: 'loadout' })`); In battle's "Prepare this aircraft" (Test bench); on Launch and Challenges, the map row's "Change" (`goStep('maps')`) and the setup summary's "Prepare" link (`goStep('prepare')`), while the vehicle row's "Change" is an Open (Step 1, 6.3); the Test drive feet's Back and Next (`[data-go]`); Prepare's "Set it on the map" (`goStep('maps')`, then the Map panel's own "Edit on the map" door); a map link from My battles (`goStep('maps')`, then `openMapDialog`, which shows the map in the panel without choosing it).
- `showView('prepare' | 'maps' | 'launch')` with a literal name is then never written in `web/*.js` (test_places item 2 checks it). Only the generic tab click passes those names, as a variable, to `showView`.
- `toPicked` is My library's helper, moved here so that every place uses the same one. The "Choose" handlers that first load a setup or mission (`applyCombo`, `openVehicle(vid, cfg, { select: true })`) do that, then call `goStep`.

Invariant that keeps the map editor and Launch correct: outside step 1, `S.sel`/`S.cfg` is the picked vehicle (or null when none is picked). `goStep` makes it true before the page shows. `showView` keeps a fallback for the step tabs clicked directly and for a reload on a step: when entering `prepare`, `maps` or `launch`, if `S.pick.vehicle && S.sel?.id !== S.pick.vehicle`, it calls `openVehicle(S.pick.vehicle)` (drawer hidden on maps/launch). Reason: the editor and `setupForScenario` work on `S.cfg`; today a vehicle merely open in the panel can take the place of the picked one (inventory, maps Coupling). The same rule fixes the known `createFromPick` edge in AI mode: Launch always passes `pickedCfg`.

### 2.6 Keyboard

- Ctrl/Cmd+K: focus and select `#search`; before that, `showView('vehicles')` unless the page is `setups` (My setups is filtered by the same field, so Ctrl K there keeps the user on the list). In AI unit mode it does nothing (the handler returns at once when `S.ai`). The hint reads "Ctrl K", or "⌘ K" on macOS.
- Typing in `#search` while on a page other than `vehicles` or `setups` switches to `vehicles` (one line in `app.js:649`). Reason: the search only filters vehicles; today it filters an invisible grid. In AI unit mode `#search` is `disabled` (set with `body.ai-on`), so typing cannot leave the Map step.
- Escape, in this order: close the Game data menu; if a dialog is open, the dialog handles it; if a key capture is running (My overlay's key fields), it cancels the capture (Backspace and Delete remove the key); if focus is in an input, select or textarea, do nothing (today Esc closes the panel while typing in the weapon filter); in AI unit mode, same as Cancel (`aiEnd(false)`, so the editor comes back); on Prepare with "Show every section" on, turn it off; on step 1 with the Filters sheet open (narrow windows), close the sheet; on step 1 with the preview open, close the preview. Pages never close on Escape.

---

## 3. Page template

### 3.1 Every page

```html
<div class="view hidden" id="view-<name>">
  <div class="page-head">
    <div><h2 data-i18n="…">Title</h2><p class="muted" data-i18n="…">One sentence: what this page is for.</p></div>
    <div class="row gap"><!-- page actions: secondary first, primary last --></div>
  </div>
  <!-- optional, one: a view switch (.seg) or a toolbar (.fl-bar) -->
  <!-- content -->
</div>
```

- Title = the tab's label (same key when possible). Purpose = one sentence, at most 120 characters, saying what the page is for, not how to use it. Longer help moves into `<details class="help"><summary>How it works</summary>…</details>` under the head (summary key `settings.howto`, section 5.4), or into the empty state. Today many hints are paragraphs (`mb.hint`, `maps.hint`, `myw.hint`).
- Exception to the title rule: a Test drive step page is titled by what to do there, since the step bar already shows its name. Prepare "Prepare the vehicle" / "Préparez le véhicule" (`prepare.title`), Map "Choose the map" / "Choisissez la carte" (`maps.title`), Launch "Launch the mission" / "Lancez la mission" (`launch.title`). French titles use the imperative, French buttons keep the infinitive (as today: "Préparer ce véhicule", "Choisir la carte").
- Page actions sit in the head, right side: Import, Open folder, New lineup. At most one primary per page; most pages have none in the head (their primary is in rows or the foot).
- At most one view switch, as an inline `.seg` left-aligned under the head (My hangar: Owned / Lineups / Research plan; My overlay: Display and keys / Lines and alarms / Text and blocks / HUD / Minimap; What changed's groups are choice chips, 4.6). `.hg-tabs` and `.ov-tabs` lose their full-width grid so they no longer look like a second tab row.
- The `.view` padding stays 18px 22px 40px: `.results-bar` and `.tree-head` use matching negative margins for their sticky position (inventory Coupling).
- Exception: Step 1 Vehicle has no page head; its sticky `.results-bar` (count, active filter chips, Tree/Grid, Sort) is its head, because the step bar already names the page.

### 3.2 The Test drive foot

One component for the four steps: the sticky glass bar `.dr-foot` that the drawer already has.

- Step 1: the preview panel's own `.dr-foot`: [Prepare this vehicle] primary, full width (today `.dr-foot .btn-primary { flex: 1 }`).
- Step 2: the drawer page's `.dr-foot`: left [Back] [View .blk file] [Share]; right [Save to my library] secondary, [Choose the map] primary.
- Step 3 and 4: `<div class="dr-foot td-foot">` as the last child of the view, `position: sticky; bottom: 0` inside `.content`; Step 3: [Back] ... reason line [Review and launch]; Step 4: [Back] ... reason line [Save to my library] [Create mission] (`btn-lg`, `data-pk-go`, with its `<span>`).
- Same slots on every step: Back alone on the left with the step's other secondary actions; on the right, [Save to my library] secondary just before the primary (the dialogs' order: secondary, then the primary rightmost); the reason line of a disabled primary sits just left of the right group. The Map step saves a map in its map panel, not in the foot (it saves the map shown in the panel, not the step); that button's tooltip names where it goes, "Save to My maps", like the other two ("Save to My setups", "Save to My missions"): one shared key, `action.saveTo` (5.4).
- The foot's height is `--foot-h` (4.3); the Prepare compare tray and the toasts sit above it.

### 3.3 Dialogs

One structure for every dialog (`.modal`; 19 today, 17 once `#dlgMap` and `#dlgMission` become the Map panel and the Launch page):

```html
<dialog class="modal" id="dlgX">
  <form method="dialog" class="modal-inner">            <!-- form only when it has fields -->
    <div class="modal-head"><h3><svg class="ic">…</svg><span data-i18n="…"></span></h3>
      <button type="button" class="icon-btn" data-close data-i18n-title="action.close">…x…</button></div>
    <div class="modal-body">…</div>
    <div class="modal-foot">
      <button type="button" class="btn btn-ghost foot-left">Copy</button>   <!-- optional actions that don't close, left -->
      <button type="button" class="btn btn-ghost" data-close data-i18n="action.cancel"></button>
      <button class="btn btn-primary" value="ok" data-i18n="…"></button>     <!-- the only submit button -->
    </div>
  </form>
</dialog>
```

- Every dialog has the X in its head (today Feedback and the name prompt have none).
- In a form dialog only the primary is a submit button; X and Cancel are `type="button" data-close`. Then Enter means the primary. This fixes the bug where Enter in Settings' game folder field or in the weapon editor submits through the header X and drops the edits (inventory, Settings and Weapons Confusing).
- Foot order everywhere: optional non-closing actions on the left (`.foot-left`, `margin-right: auto`), then Cancel (ghost), then the primary, rightmost. Destructive primary = `.btn-danger-solid`. This is already the order of Uninstall, Feedback and Prompt.
- Dialogs that only show something (View .blk file, View in 3D, Compare, WT Live post, Zoom) have the X and no Cancel; their actions (Copy, Install, Open) go in the foot, right-aligned. `#btnCopyPreview` moves from the head to the foot.
- Dialogs that apply as you click (weapon picker `dlgWeapons`, scenario editor, and Settings in the shell's design, see section 8) end with "Done" (`action.done`, primary) and say so in their head hint; no Cancel unless a real revert exists (the editor has one: Cancel restores `ED.before`).
- A message raised by a dialog shows in that dialog: a `.field.err` line under the field or in the foot (Import's `#importErr`, Settings field errors, the weapon editor's "fix the ones in red first" and "nothing changed" lines in its foot), or the button's own label for a moment (Share's "Copied" / "Saved to Downloads"). A toast raised while a dialog is open is drawn inside that dialog (4.14), so an Undo stays usable.
- Keep: `#dlgPrompt` with `value="ok"` (promptText reads `returnValue`; it sets `dlg.returnValue = ''` before `showModal()`, since a closed dialog keeps its last value), `#dlgImport`, `#dlgCompare`/`#cmpTable` (node tests), `#dlgWeaponEdit`/`#weForm`, `[data-close]` handled by `app.js:103`.
- Widths: 560 px default, `.modal-map` 760, `.modal-wide` 980, `.modal-editor` full window.

Shared dialogs have one owner: the shell (`shell-settings.md` 10.3-10.5, 11.1). Places open them and never redesign them:

| piece | what every place uses |
|---|---|
| Share `#dlgShare` | one `share.text` with `{where}` = `t('place.library')`, filled by `openShareObj` (EN "Send this code or the .wtftd file to a friend. In WTFTD, they press Import in {where} and paste it or open the file." / FR "Envoyez ce code ou le fichier .wtftd à un ami. Dans WTFTD, il appuie sur Importer dans {where} et le colle ou ouvre le fichier."); Copy code and Save as file answer in their own label ("Copied", "Saved to Downloads") |
| Import `#dlgImport` | one "where it lands" line `share.importWhere` built with `where()`, one `#importErr` line, one set of `share.importedHint.*`, all with `{where}`, written to the 11 locales in one commit (test_challenges compares their placeholders); opened by `#btnImport`, `#btnImportMaps`, `#btnImportMissions` and `#btnImportChallenges` |
| Name prompt `#dlgPrompt` | `promptText(title, value, okLabel)`; a rename passes `action.rename` "Rename" (`variant.rename` left unused) |
| Window drop | the shell's overlay with the text of what releasing does; on Mods a drop goes where the current tab's Install would put it (hangar zips on Hangar scenes, `.zip`/`.blk` on Sights), and the overlay says so per tab: `share.dropMods` on WT Live, Skins, Sounds and Mod vehicles, "Drop to add these sights" / "Déposez pour ajouter ces viseurs" on Sights, "Drop to install these hangar scenes" / "Déposez pour installer ces décors de hangar" on Hangar scenes; `share.dropImport` everywhere else |
| Settings, Uninstall, Feedback | the shell's; other places only call `openSettings(sec)` (3.5) |

### 3.4 Empty states

`.empty` (exists): icon 42 px at 50 % opacity, one sentence saying why it is empty, one secondary button that fixes it. Never point by position ("the button above", "the bottom bar", "at the top").

| page | sentence (EN) | button |
|---|---|---|
| My setups | No saved setup yet. | Prepare a vehicle (to Test drive > Vehicle) |
| My maps | No saved map yet. | Choose a map (to Test drive > Map) |
| My missions | No saved or created mission yet. | Start a test drive |
| My weapons | No weapon of your own yet. | Open the Weapon catalogue |
| Vehicle grid, no match | No vehicle matches these filters. | Clear filters (and for "Owned only" with none owned, the existing My hangar button) |
| Favorites only, none set | You have no favorite yet: open a vehicle and press Favorite. | Clear filters |

### 3.5 Errors

- An action that fails: `toastErr` (title = what failed, sub = why and what to do).
- A field with a bad value: `.field.err` (danger border on the control, the message under it in danger colour, 12 px). Never only a red border (today the weapon editor's advanced fields).
- A page that cannot load: the empty-state layout with "Try again" (`action.retry`, 5.4).
- No game folder: one block, the shell's `noGameHTML(extraKey?)`: the empty-state layout, the sentence "War Thunder wasn't found on this PC." / "War Thunder est introuvable sur ce PC." (`game.notFound`) and a secondary button **Set War Thunder's folder** / **Indiquer le dossier de War Thunder** (`action.setGameDir`, `data-open-settings="game"`: Settings opens on its War Thunder section with the folder field focused). A page that needs to say more passes one extra line (`extraKey`, e.g. My missions: missions can't be created or listed). Used by Mods, My missions, the 3D view, Flight data, My battles; the reason lines beside a disabled Create mission on Launch and on the Test bench write the same sentence and button as a line, not a block. Places call the helper and bind nothing.
- An entry that needs the game folder stays enabled and opens its page or dialog, which then shows the block (3D from the preview tile, the catalogue, Skins and My weapons alike): never a disabled control whose reason is only a tooltip (`model.needGame` goes).
- Any other jump into Settings (custom vehicles off, game data): a button **Open Settings** / **Ouvrir les paramètres** (`action.openSettings`) with `data-open-settings="cdk"` or `"source"`. One delegated listener (the shell's `bindSettings()`) calls `openSettings(sec)`; `sec` is one of the Settings sections `general`, `game`, `start`, `source`, `cdk`, `help`, `uninstall` (`data-sec` in index.html). `openSettings()` with no section opens it folded. Gone from the place designs: `game.noFolder`, `settings.open`, `library.noGame`, `data-mosettings`, `data-act="cdkSettings"` and any id map of their own.
- App-wide states only use `#updateBanner` (data update, app update, data errors).

### 3.6 Narrow windows

Today at <= 760 px the whole top menu and the filters vanish (`app.css:568-571`), leaving other places unreachable. New rule: navigation never disappears, it moves. The top bar column is the shell's (its 1.4, with the arithmetic behind the 1219 px line); the shell owns those rules.

| width | top bar | sub-bar | sidebar | drawer |
|---|---|---|---|---|
| >= 1960 | logo, WTFTD, tagline; every button with its word; the data source after the Game data version | full | 248 px | side panel, user width |
| 1500-1959 | tagline hidden; data source only in the tooltip | full | 248 | same |
| 1220-1499 | "WTFTD" word hidden (logo only); Feedback and Settings icon-only (tooltip and aria-label stay); `Ctrl K` hint hidden; the search shrinks first (min 180 px) | full | 248 | same |
| 761-1219 | Game data shows "v{version}" only; Support and Theme hide (both exist with words in Settings); the places row scrolls sideways if it still can't fit | step values ellipsis at 140 px | 210 px | side panel over the content (no content margin, as today below 1280) |
| <= 760 | two rows: row 1 logo, search, Game, Settings; row 2 the five places (scroll sideways). Feedback, Support, Theme and Game data hide (all four are in Settings: Help and feedback, General, Game data) | scrolls sideways; steps show number + name only, the current step's value moves into its page (below) | hidden; a "Filters (n)" button in `.results-bar` opens it as a sheet (`body.filters-open .sidebar { position: fixed; inset: var(--top-h) auto 0 0; width: min(320px, 90vw); z-index: 25 }`) with a "Show n vehicles" button | full width sheet with its X; Prepare is one column |

At <= 760 `--bar-h` becomes 104px (two rows) so `--top-h` stays right. Fix the drawer width conflict at the same time: the drag stores `--drawer-user` instead of `--drawer-w` on `<html>`, and `.drawer { width: var(--drawer-user, var(--drawer-w)) }` with `@media (max-width: 760px) { .drawer { width: 100vw } }` winning by selector, so the saved width no longer overrides the phone rule (inventory Coupling, drawer width).

Content breakpoint: 1100 px. Below it the two-column step pages become one column: Prepare puts the hero first, then the sections (both modes, as today's full-screen rule); Map puts the map panel above the tile grid (not sticky), so the choice is seen first. No place adds another width.

Where the current step's value goes at <= 760 px (the step bar shows number + name only):

| step | the value shows |
|---|---|
| 1 Vehicle | in the results count line of `.results-bar`, before the count |
| 2 Prepare | under the page title, as a muted line |
| 3 Map | above the Map step's kind bar, as a muted line |
| 4 Launch | already in the recap (`#launchRecap`), nothing to add |

---

## 4. Style guide

The look stays: dark `#0a0d11` / amber `#f3b33d`, light theme too. These are today's tokens, given roles. New tokens are few and derived with `color-mix`, so the light theme adapts by itself.

### 4.1 Colour roles

| role | token (dark / light) | used for | never for |
|---|---|---|---|
| Selected, active, current | `--accent` #f3b33d / #e39a20, `--accent-2` (text on dark), `--accent-soft` (fill) | current place/tab/step underline, selected card border, active filter, `.seg` active, primary button, pressed toggle, focus ring | premium, warnings |
| Done, owned, success, running | `--ok` #5fcf8a / #1d9450 | owned marks, completed step, success toast, "War Thunder is running" dot | selection |
| Danger, removed, error | `--danger` #ff6464 / #d23f3f | Delete buttons, armed confirm, errors, removed vehicles, "not found" | decoration |
| Needs attention | `--warn` #ffb547 / #b8730b | map doesn't fit the vehicle, over capacity, Beta, unsaved | errors |
| Information, link | `--info` #5ab8ff / #1d72c4 | links, event vehicles, update in progress | buttons |
| Premium | `--prem` #e9b949 / #a7760a | premium vehicle name text and its tag only | borders (the faint amber `.card.prem`/`.tcard.prem` border reads as "selected": drop it) |
| Squadron | new `--clan` #7fd1a8 / #1d8a5c | squadron vehicle names (today hard-coded `#7fd1a8`) | - |
| Text | `--text`, `--text-2` (secondary), `--muted` (hints, labels) | - | - |
| Surfaces | `--bg`, `--bg-2` (bars, sidebar), `--surface` (cards), `--surface-2` (hover, secondary button), `--surface-3` (chips, active seg) | - | - |
| Lines | `--line`, `--line-2` (controls), `--line-hover` | - | - |

New derived tokens (add to `:root` once; both themes follow):

```css
--accent-line: color-mix(in srgb, var(--accent) 55%, transparent);   /* "on" option border, focused field */
--ok-soft:     color-mix(in srgb, var(--ok) 14%, transparent);
--danger-soft: color-mix(in srgb, var(--danger) 13%, transparent);
--warn-soft:   color-mix(in srgb, var(--warn) 12%, transparent);
--info-soft:   color-mix(in srgb, var(--info) 12%, transparent);
--clan: #7fd1a8;   /* light: #1d8a5c */
```

They replace the hard-coded `rgba(255,100,100,.13)`, `rgba(90,184,255,.12)`, `rgba(255,181,71,.12)`, `rgba(95,207,138,.15)`, `rgba(243,179,61,.55)`, `#ff8b8b` (use `--danger`), `#e5484d` (heart hover, use `--danger`). Data colours stay outside the roles: `NATION_TINT`, `AMMO_COLORS`, `--bench-1..5`.

### 4.2 Type scale

Today 15 sizes are in use (10 to 22 px). Seven remain:

| token | size / weight | for | today's sizes it absorbs |
|---|---|---|---|
| `--fs-xs` | 11 px, 700, uppercase +.06em when a label | badges, counts, group titles (`.side-title`, `.opt-group-title`, `.stat small`) | 9.5, 10, 10.5, 11 |
| `--fs-sm` | 12 px | help lines, meta, chips, toasts' sub | 11.5, 12 |
| `--fs-md` | 13 px, 600 | tabs, seg, small buttons, list subs, step summaries | 12.5, 13, 13.5 |
| `--fs-base` | 14 px | body, buttons, fields, row titles (650) | 14 |
| `--fs-lg` | 16 px, 700 display | dialog titles, section titles, step titles | 15, 16, 17 |
| `--fs-xl` | 20 px, 750 display | page titles (`.page-head h2`, `.tree-title h2`) | 20 |
| `--fs-hero` | 22 px, 750 display | the vehicle name in the preview and Prepare only | 22 |

`--font`, `--font-display`, `--mono` stay. Numbers in tables and stats keep `font-variant-numeric: tabular-nums`.

### 4.3 Spacing, radii, shadows, heights

- Spacing scale: 4, 8, 12, 16, 20, 24, 32 px (`--sp-1` to `--sp-8`: 4, 8, 12, 16, 20, 24, 32). Gaps inside controls 6-8; between controls 8-10 (`.row.gap` 10); between blocks 16-24. New CSS uses the scale; old CSS converges when touched, not in one rewrite.
- Radii: `--r-xs` 6 px (chips, badges, small seg buttons), `--radius-sm` 8 px (buttons, fields, seg, nested cards), `--radius` 12 px (top-level cards, list rows, panels, toasts), `--r-lg` 16 px (dialogs), 999 px (pills, counts). Nested cards (`.opt` 10, `.cheat` 10, `.mod` 9, `.gun` 10, `.tcard` 9) move to 8.
- Shadows: `--shadow` (dialogs, toasts, menus, drawer); hover lift for clickable grid cards `0 12px 30px rgba(0,0,0,.35)` (`--shadow-hover`, light theme `0 10px 24px rgba(20,30,45,.12)`); primary glow stays on `.btn-primary` only.
- Control heights, one set for buttons and fields: 36 px default, 30 px small, 44 px large. Fields move from 34 to 36 (`select`, `input`, `.stepper`, `.slot select`) so a field and a button line up in every toolbar. Large is only for the Test drive Next buttons, Create mission and onboarding.
- Test drive foot height: `--foot-h: 72px` on `:root` (12 px top padding + a 44 px large button + 14 px bottom padding + the 1 px top border, rounded up), and `.dr-foot { min-height: var(--foot-h); box-sizing: border-box }` so the number stays true. What floats above a foot uses it: the compare tray on Prepare (6.1 item 4), the toasts (the shell's `--toast-bottom`). A page whose foot grows at <= 760 px (Launch, where Save moves above Back and Create) sets `--foot-h` to the new height in the same media rule.

### 4.4 Buttons

Classes (existing, kept): `.btn` + one kind + optional size (`.btn-sm`, `.btn-lg`, `.btn-block`).

| kind | class | look | use |
|---|---|---|---|
| Primary | `.btn-primary` | amber gradient, `--accent-ink` text, glow | the one action that moves forward in a region (page foot, dialog, preview, toast) - at most one visible per region |
| Secondary | `.btn` | `--surface-2` fill, `--line-2` border | every other action |
| Ghost | `.btn-ghost` | no fill, `--line-2` border | low emphasis: Cancel, Back, Clear, Open folder, toolbar actions |
| Danger | `.btn-danger` | ghost look with `--danger` text always (today only on hover) and `--danger` 35 % border | Delete and Uninstall triggers; "Stop recording" while Flight data records (with a pulsing `--danger` dot before the word) |
| Danger confirm | `.btn-danger-solid` | solid `--danger`, white text | only destruction: the armed second click, a destructive dialog's primary. Never a state (a recording, a running job) |
| Toggle | any `.btn` with `aria-pressed="true"` | `--accent-soft` fill, `--accent` border and text | Favorite, Owned, Compare, filter options shown as buttons |

Rules:
- Every button carries a word. The label is the verb (section 5), the icon (optional, left, 14-18 px) repeats it. A toggle keeps its noun label ("Favorite", "Owned", "Compare") and shows its state by the pressed look; its tooltip says the action ("Add to favorites" / "Remove from favorites").
- Icon-only is allowed only in these cases, each with `data-i18n-title` (tooltip and accessible name) and its reason:
  1. Close X in dialog heads, toasts, the preview panel (universal glyph, repeated everywhere).
  2. Theme sun/moon and Support heart in the top bar (universal glyphs, no room; both also exist with words in Settings).
  3. Top-bar Feedback and Settings below 1500 px (no room; word shown above).
  4. Dense per-row editor actions repeated on every row: delete, move up, move down (overlay lines, alarms, blocks, pylons, research plan). The ▲▼ text glyphs become icons with "Move up"/"Move down" tooltips.
  5. The remove x inside a filter chip (aria-label "Remove filter: {name}").
  6. Map editor toolbar tools, which already show their names in tooltips and a legend (left to the Map designer).
- Removed icon-only buttons (each gets its word): the 7 hero actions (star, check, sliders, cube, external link, expand, x) become Favorite, Owned, Compare, 3D, Wiki (expand goes, x stays in preview only); drawer foot save and share; pickbar gear and disk (gone with the pickbar); library row Share and Delete; My maps rename (today a sliders icon); Mods skin row folder; vehicle panel skin cube and folder; WT Live zoom prev/next keep icons only inside the zoom viewer (case 1 family). The six cases above are the whole list: a new icon-only button needs a case added here first. Launch's recap rows, for example, use a ghost `btn-sm` "Remove" / "Retirer" (`action.remove`), not an X: the row already says "Change" in words beside it.
- A disabled primary always shows its reason on screen (a muted line beside it), not only in a tooltip (today Create mission and Save mission).
- Icons have one meaning each:

| icon | means | stops meaning |
|---|---|---|
| `play` | Open War Thunder | Create mission, Select vehicle |
| `file` | Create mission (writes the mission file) | View .blk |
| `eye` | View (.blk file, details) | - |
| `save` | Save to my library / save as file | - |
| `sliders` | Compare | rename, Modify, Custom loadout, comparison dialog titles (keep), Configure |
| `gear` | Settings | Mission options |
| `share` | Share | Import |
| new `import` (tray with arrow in) | Import | - |
| new `edit` (pencil) | Edit, Rename, Make my version, Edit loadout | - |
| `check` | done / owned / applied state | Copy code |
| `trash` | Delete | - |
| `x` | Close, Remove (inside chips) | - |
| `chev` | Next, a fold's chevron (rotated for Back) | - |

### 4.5 Cards

One recipe, existing classes kept: `.card` (grid), `.tcard` (tree), `.mp-tile` (maps), `.npick`, `.list-item`, `.ov-card`, and nested `.opt`, `.cheat`, `.mod`, `.gun`.

- Rest: `--surface`, 1 px `--line`, radius 12 (top-level) or 8 (nested).
- Hover: border `--line-hover`; only clickable grid cards also lift 2 px with `--shadow-hover`.
- Selected (the one shown or picked): border `--accent` + 1 px `--accent` ring (`.card.selected`, `.tcard.selected`, `.mp-tile.active`; the mockup's 4 px soft ring is optional, keep 1 px).
- On (an enabled option: cheat on, characteristic changed, option row active): border `--accent-line`, fill `--accent-soft`. One recipe replaces the three gradients of `.cheat.on`, `.mod.changed`, `.opt.active`.
- Done/owned: 3 px `--ok` inset bar on the left (`.tcard.owned`) or the ok check badge (`.card-own.on`).
- Disabled: opacity .5.
- The vehicle card keeps its markup (`data-own`, `.card[data-id]`, `.selected`): hangar.js and toggleFav read it.

### 4.6 Chips, badges, pills, counts

| component | class | spec | use |
|---|---|---|---|
| Chip (descriptive) | `.chip` (+ `.warn`, `.info`, `.dim`, new `.ok`, `.danger`) | 22 px, radius 6, `--surface-3`, 12 px 600 | facts: rank, class, "Not comparable with stock" |
| Filter chip | new `.chip.fchip` | 26 px, text + 18 px x button | active filters above the grid (mockup), each removable, "Clear filters" ghost `btn-sm` at the end; one renderer that takes its target element, used by step 1's results bar and by My setups |
| Choice chip | `.chipbtn` (exists; `.active` = `--accent-soft` fill, `--accent` border) | 24 px, radius 12, 12 px 600; optional count after the label (`.n`, `--muted`); 30 px in a page toolbar (`.ar-cats` size) | picks in a list of more than 5 options that people scan and compare, in one row that wraps: single choice (Weapon catalogue categories, Best vehicles play styles, What changed groups) or several (ranks, nations, guidance in My game's toolbars). The pressed state is `.active` plus `aria-pressed`. Never for actions (the weapon editor's quick settings are ghost `btn-sm` buttons) |
| Badge | `.tagx` (+ `.prem`, `.ev`, `.hid`) | 11 px 700 uppercase, radius 4 | vehicle status words: Premium, Event, Squadron, Pack, Hidden, Removed, Beta |
| Pill (status) | `.pill` with `.dot` | 28 px, radius 14 | a state that is not clickable: "War Thunder is running", the player name in My battles |
| Count | `.tab-count` (+ new `.new`) | 18 px, radius 9 | number of items on a tab; `.new` accent for unseen |

A pill is never a button. Today's `.pill-play` and `.pill-data` become buttons (section 4.17).

### 4.7 Segmented control

`.seg` (exists): 2 to 5 options, exactly one active, labels of 1 or 2 words. For a mode or a view of the same content: Tree / Grid, AB / RB / SB, map kinds, My hangar views, My overlay sections, result filters. `.seg-xs` only in the sidebar. More than 5 options: choice chips (4.6). Never for actions: What changed's "Copy for Reddit / Copy for Discord" (`#chShare`) becomes two `.btn btn-sm` buttons.

### 4.8 Tabs

Only two kinds of tab exist, both navigation:
- Place (`.tab[data-place]` in the top bar): 14 px 600, full bar height, `--muted` text, current = `--text` + 3 px `--accent` underline (mockup). The pill group look of `.tabs` goes.
- Tab (`.subtab[data-view]` in the sub-bar, and the Mods `#moTabs` buttons): 13 px 600, 48 px row, current = `--text` + 2 px `--accent` underline; count after the label.
Nothing inside a page is styled as a tab (section 3.1).

### 4.9 Switch or checkbox

- Switch (`.switch` + `.sw`): turns an option on or off. Filter options, cheats, overlay options, "For this vehicle" in the Map step, Settings options. `.cheat .sw` is a second copy of the same component: it uses `.switch .sw` styles (merge, keep `.cheat` as the card around it).
- Checkbox (native, `accent-color: var(--accent)`, 16 px): picks items for something else to act on. Bulk select (`.mm-pick`), compare column, Uninstall parts (`.un-part`), data to keep, the weapon picker's items.
Never a switch inside a list of items to pick, never a checkbox for an option.

### 4.10 Select, choice rows, sliders, numbers

- 2 to 5 short options: `.seg`. More than 5 options picked on a page and compared at a glance (filters, groups with counts): choice chips `.chipbtn` (4.6). A field in a form, or a long dynamic list (vehicles, maps, files): native `select` (global style exists). Options that need a description line: choice rows `.opt` (radio look) or `.opt.check` (several).
- Empty option text is a word in parentheses, never long dashes: "(empty)" / "(vide)" replaces the long-dash-wrapped "Empty" and "Default" option texts in app.js:1138, 1699 and the ammo selects.
- Slider: `.slider-row` with an `<output>` showing value and unit, always visible; the dual BR range `.range` keeps its two labels.
- Number: `.stepper` (- / +) for counts (ammo, units); a number field with its unit after it (`.mod-in` pattern) for measured values; min and max enforced; out of range shows `.field.err`.

### 4.11 Setting row

One definition, `.field` (exists): label (12 px 700 `--text-2`) / control / help (12 px `--muted`, one line; more in a `<details>`). When the setting has a default and differs from it: the help line ends with "Default: {value}" and a ghost `btn-sm` "Reset" appears (`.field-default`). The Characteristics section already does this per value (`.mod` stock value + reset): it is the model. Two fields side by side: `.field-row`. Inside overlay cards `.ov-card .field` keeps its compact spacing.

### 4.12 Folded group

One look for every fold: head = title (16 px 700 display), summary (13 px `--muted`, right, ellipsis), chevron; body below.

- Rendered panels (drawer sections): `stepHTML()` (exists), without `.step-num` (numbers are reserved for the Test drive steps).
- Static markup (sidebar filter groups, Launch's Mission options, Settings sections): `<details class="step"><summary class="step-head">…</summary><div class="step-body">…</div></details>`; CSS covers both with `.step.open, details.step[open]`. No JS needed (CSP-safe).
- The summary always states the current value; the default reads as a word: Stock, None, All, Same as the scenario, Chosen in the game. Today's mockup lines: "Nations: all", "Rank: VII and VIII", "Type: all types", "Stats and armament: none", "Options: none".
- Folding hides with CSS, never removes DOM that code reads (`#statFilters`, `#wpSelSide`, `#roleSection` stay in the page).
- Which folds are open is kept in memory only, as today for the sidebar filter groups; no storage key is added for it ("Show every section" keeps its existing `wtftd.drawerFull`).

### 4.13 List rows

`.list-item` (exists): thumb 86x50, title (14 px 650) + sub (13 px muted, one line), actions on the right. Actions are `.btn btn-sm` with words, verb first, no primary in lists (a column of amber buttons is noise): [Choose] [Create mission] [Share] [Delete]. The row itself is not clickable; a bulk checkbox `.mm-pick` sits on the left when the list has bulk delete. Below 760 px the actions wrap under the text.

### 4.14 Toasts

`toast()` (exists, owned by the shell, its section 8): bottom centre, check (ok) or x (error) icon, title at most 60 characters, optional sub, at most two actions (`btn-sm`, the first may be primary), X always. Durations: 6 s plain (today's default), 10 s with an Undo, 10 s for errors; a toast for running work (the app download) stays until done, as today; three Mods toasts keep today's longer time because they carry several lines or a config.blk line to copy by hand (the Mods design's section 9). Texts never say where a button is by position. Above a visible Test drive foot, toasts rise by `--foot-h`.

Toasts and dialogs: an open modal `<dialog>` sits in the browser's top layer, so a toast in `body` is drawn under its backdrop with dead buttons (today the map editor's "copied" and "Vehicles by BR applied" toasts are already invisible). One rule, implemented once in `toast()`:

- `#toasts` is appended to the topmost open dialog before a toast shows: `document.activeElement?.closest('dialog[open]') || [...$$('dialog[open]')].pop() || document.body` (a modal makes the rest inert, so focus is in the topmost one). It goes back to `body` when no dialog is open.
- One capture `close` listener on `document` moves `#toasts` to the next host when a dialog closes, so a live toast (an Undo) is not hidden with its dialog.
- `.modal` itself never gets a `transform`, `filter` or `backdrop-filter` (it would become the containing block of the fixed `#toasts`); the 0.18 s `pop` animation's transform is harmless.
- In-dialog messages stay where they exist (3.3): Import's `#importErr`, Share's "Copied", Settings field errors, and the weapon editor shows `myw.fixFirst` and `myw.noChange` as a `.field.err` line in its foot. A toast is for what happens after or beside the dialog (the map editor's "Reset the map" Undo, copied, applied).
- Manual check: in the map editor, Reset the map, then press Undo on the toast with the editor still open; the edits come back.

### 4.15 Destructive actions: one rule

- WTFTD can put it back with a call it already makes (lists the page saves whole): delete at once, toast "Deleted: {name}" with **Undo** for 10 s. Applies to: My setups, My maps (today Undo only in the map dialog, not in My maps), My missions saved pairs, My weapons, lineups, research plan goals, overlay lines, alarms, text blocks, overlay profile and "Reset" (already Undo), saved chart views, editor "Reset" (wipes every edit).
- It deletes files WTFTD cannot restore (created missions in the game folder, mods, flight logs, bench runs, Settings' datamine copy and custom vehicle files, Uninstall): the button arms on the first click. Label becomes "Click again to delete" (`action.armDelete`, `.btn-danger-solid`), it disarms after 4 s, when focus leaves the list, or on a page or tab change (today Mods never disarms). Bulk deletes always arm, with the count: "Click again to delete 7".
- Every Undo lasts 10 s, the vehicle card's Owned mark included (its 4 s goes).
- Undo is one key, `action.undo` (EN "Undo", FR "Restaurer"); `ov.undo`, `variant.undo`, `hg.undo` are left unused from then on (their callers switch to `action.undo`); they are not deleted from the locales in this change. FR "Annuler" stays Cancel only; "Rétablir" is avoided because French interfaces use it for Redo.

One arming helper for the whole app, state-based so a re-render (a 5 s ping, a poll, an install that redraws the rows) neither drops nor freezes the armed label. The shell builds it in its Settings step (its 12.2 step 2), replacing its DOM-based `arm(btn, label)`; Mods (`MO.arm`, `MO.armTimer`), My missions (`S.missionArm`) and In battle drop their own timers and use it:

```js
// one armed key at a time, app-wide; `key` names the row ("mod:skins|name", "mission:file", "bulk:missions", "uninstall")
function armed(key, { ms = 4000, render } = {})  // true on the confirming second click (and clears the key); else arms key, calls render(), disarms after ms
function isArmed(key)                            // the row renderer reads it: "Click again to delete" + .btn-danger-solid
function disarm()                                // clears the key and calls the stored render; no-op when nothing is armed
```

- `disarm()` runs on `focusout` of the list that holds the armed button (when focus leaves the list, not when it moves inside it), in `showView`, on any in-page tab or view switch (Mods tabs, My hangar, My overlay, In battle pages), on a dialog's `close`, and on any tick change in Uninstall (the count changed).
- `ms` is 4000 everywhere except Mods' vehicle packages, which pass `ms: 10000`: their first click also shows the weapons warning toast, and the user must be able to read it and still confirm.
- `render` is the caller's own row or list renderer, so the armed look is drawn by the same code that draws the row.

### 4.16 Global modes

Two controls change values everywhere: AB / RB / SB (`S.f.brMode`) and Stock / All upgrades (`S.upg`). They keep their state and code.

- The global AB / RB / SB is the only control called **Game mode** / **Mode de jeu** (`filters.gameMode`), and every instance has the same tooltip key `filters.gameModeHint`. Instances: the sidebar (the seg moves under its own title above the BR range), the preview's Economy block, the Compare dialog (new: it has none today), the map editor's vehicle picker. It is not a filter: Clear filters leaves it, no chip shows it (as today, now said).
- Stock / All upgrades keeps its label "Upgrades" (`upg.label`) and has one tooltip text, `upg.everywhere` (section 5.4), wherever it shows.
- Page-own modes stay, as today, and never write `S.f.brMode`; they get their own words so nobody takes them for the global one: Best vehicles "Mode for this ranking" / "Mode de ce classement" (`BV.f.mode`), each My hangar lineup "Mode of this lineup" / "Mode de cette composition", What changed "BR changes in" / "Changements de BR en" (keeps its "All" option). The key `filters.modeEverywhere` is dropped.

### 4.17 Top bar

Left to right: brand (logo, WTFTD, tagline; not clickable) | five places | vehicle search (placeholder "Search a vehicle" / "Rechercher un véhicule", kbd hint) | Game | Data | Feedback | Support | Theme | Settings.

- Game is a button with a state dot and words, not a pill: closed = "Open War Thunder" (dot `--muted`, play icon, launches the game: `launchGame`); running = a status `.pill` "War Thunder is running" (dot `--ok`, not clickable); not found = "War Thunder not found" (`.btn-danger` look, opens Settings at the game folder). FR "Ouvrir War Thunder", "War Thunder est lancé", "War Thunder introuvable". Keep `#pillPlay` (its last child is the label `paintGame` writes) and `#status` (rewritten by `renderStatus`, `#pillNewVersion` inserted by appinfo.js).
- Data is a `.btn btn-sm` "Game data v{version}" with its caret (FR "Données du jeu v{version}", `status.data`), opening `#dataMenu` (unchanged). Keep `#pillData` and its `aria-expanded`.
- Settings: gear + "Settings" (FR "Paramètres": the FR key `settings.title` changes from "Réglages", so "Réglages" is left to map settings: "Réglages de la carte").
- Theme toggle: switches dark / light at once and its tooltip names the result ("Switch to the light theme" / "Switch to the dark theme", the shell's `theme.toLight` / `theme.toDark`). It writes the same setting Settings shows, so "Same as system" is visible as replaced, not silently lost.
- The account button (player name) leaves the top bar: `#btnAccount` and `#accountName` move into My battles' page head as a status pill (mbLoad keeps writing the same ids). The name was unlabelled and My battles is now a tab.
- During first launch, places and search show disabled (`aria-disabled`, 40 % opacity), so they don't look dead-but-clickable, and the sub-bar keeps its height with nothing in it (2.1).
- Game "not found" calls `openSettings('game')` (3.5).

---

## 5. Vocabulary

### 5.1 One verb per action

| action | EN | FR | where | replaces |
|---|---|---|---|---|
| make it the mission's vehicle/map and go to its step | Choose | Choisir | library rows, Challenges vehicle slot, map tiles | "Open" and "Load" in My library, "Select vehicle" |
| go to the next Test drive step | (the step's Next label, 2.4) | | step feet | "Select vehicle" with a play icon |
| show a page, folder, app or site without changing the mission | Open | Ouvrir | Open a vehicle (to Step 1 preview; from another place "Open in Test drive", `action.openInDrive`), Open War Thunder, Open the missions folder, Open on the wiki, Open on GitHub, Open {tab} in toasts (`action.openTab`) | "Launch War Thunder", "Open UserMissions", "Open this vehicle" |
| show read-only content in a dialog | View | Voir | View .blk file, View in 3D, View details | "Preview .blk" |
| write the mission file | Create mission | Créer la mission | Launch, My missions rows, Challenges, My hangar and Best vehicles one-click (`action.generate`); again on the same pair: "Create again" (`action.createAgain`) | `hg.test` "Test drive", "Play again" |
| make a new thing | Create | Créer | Create my map, New lineup | - |
| keep it in My library | Save to my library | Enregistrer dans ma bibliothèque | Prepare foot (to My setups), Launch (to My missions), the Map step's map panel (to My maps), the weapon editor for a new weapon (to My weapons); tooltip and toast name the tab (`action.saved` "Saved to {name}: {item}") | "Save to My vehicles", icon-only disks, "Save this mission (vehicle + map)", "Save…" |
| keep a named loadout of this vehicle | Save this loadout | Enregistrer cet armement | loadout bar | "Save" |
| write over the item an editor opened, where that overwrite exists today | Save changes | Enregistrer les changements | only two places: the weapon editor on an existing My weapon, Flight data's saved chart view. Both overwrite today under a plain "Save" (Flight data even silently): the new word says it. No overwrite over a setup or a saved mission (it would be a new feature) | "Save" on those two |
| get a newer version; write the shown map over its saved map | Update | Mettre à jour | app update, game data; a saved map variant in the map panel (`variant.update`, unchanged, as today) | - |
| change an existing item in an editor | Edit | Modifier | Edit on the map, Edit (my weapon), Edit loadout (AI unit) | "Configure", the sliders rename |
| give an item a new name | Rename | Renommer | saved maps, loadouts (`action.rename`, also the Name prompt's button) | the sliders icon |
| make a My weapon from a catalogue weapon | Make my version | Créer ma version | Weapon catalogue rows | "Modify" (FR collided with Edit "Modifier") |
| give a code or file to someone | Share | Partager | Prepare, library rows | - |
| bring a code or file in | Import | Importer | My setups, My maps, My missions heads (same dialog, it says where the item lands) | - |
| destroy saved data or a file | Delete | Supprimer | library rows, mods, logs, runs, Uninstall ("Delete {n} part(s)", "Click again to delete {n} part(s)", "Delete what WTFTD put on this PC") | "Remove" in Uninstall |
| take one item out of a set, nothing destroyed | Remove | Retirer | filter chip, comparison, owned, research plan goal, Launch's recap rows (`action.remove`) | the recap's X |
| empty a selection or a text | Clear | Effacer | Clear filters, Clear (weapon picker), Clear (chat page) | "Reset filters" |
| back to defaults | Reset | Réinitialiser | a setting, overlay profile, Characteristics value, a map editor zone, start or unit loadout (`action.reset`); the editor's toolbar button that wipes every edit names its object, "Reset the map" / "Réinitialiser la carte" (`editor.reset`), as "Clear filters" does | "Back to default", "Back to stock" (`mods.reset`, also in the map editor) |
| put a deleted thing back | Undo | Restaurer | delete toasts | `ov.undo`, `variant.undo`, `hg.undo` (left unused) |
| put a mod into the game | Install | Installer | Mods, WT Live; again = "Install again" / "Réinstaller" | "Install .zip files" becomes "Install from .zip…" |
| compare | Compare | Comparer | toggle on vehicles and weapons; tray "Compare (n)" | sliders icon alone |
| close a view | Close | Fermer | X tooltip, info dialogs | - |
| leave without keeping | Cancel | Annuler | form dialogs, AI unit mode | - |
| finish a live dialog | Done | Terminé | weapon picker, map editor, Settings (`action.done`) | `editor.done` |
| go to where the value shown is chosen | Change | Changer | Launch's and Challenges' slots (vehicle row to Step 1, map row to Step 3), the rows of My overlay's "What shows in game" card (`action.change`) | `ov.change` |
| keep an AI unit's loadout | Apply | Appliquer | AI unit mode | - |

### 5.2 Collisions fixed

| concept | today | EN | FR | where |
|---|---|---|---|---|
| the missiles, bombs, rockets and torpedoes reference page | "Weapons" (also the filter's "Choose weapons…") | Weapon catalogue | Catalogue d'armes | My game tab, `nav.weapons`, `arm.title` |
| the vehicle filter on carried guns, shells, pods, missiles | "Weapons" / "Choose weapons…" | Carries: Choose… (group "Stats and armament") | Emporte : Choisir… (groupe "Stats et armement") | sidebar, `wpick.button`, `wpick.title` "Vehicles that carry…" / "Véhicules qui emportent…", `filters.stats` |
| user's versions of catalogue weapons | My weapons / Mon armement | My weapons | Mes armes | My library tab |
| the vehicle's weapons setup | Loadout / Armement | Loadout | Armement | Prepare section |
| CDK edits of engine, mass, armour, reload | Modifications (code `mods`) | Characteristics | Caractéristiques | Prepare section, `step.mods` (text only, key kept) |
| the game's researched modules | Modifications | modifications ("All modifications unlocked") | modifications | Prepare > Advanced only |
| skins, sound mods, mod vehicles, sights, hangar scenes | Mods | Mods | Mods | the place |
| saved vehicle setups | My vehicles | My setups | Mes configurations | My library, `nav.myVehicles`, `setups.title`; the save button is `action.saveLibrary` and its toast `action.saved` with {name} = "My setups" |
| vehicles you own in game | Owned | Owned | Possédés | My hangar tab, "Owned only" filter, preview toggle |
| add-on vehicle packages | Vehicles (Mods tab) | Mod vehicles | Véhicules mods | Mods tab |
| hangar scenery mods | Hangars | Hangar scenes | Décors de hangar | Mods tab (vs My hangar) |
| the chat and battle log page | Battle | Chat and log | Chat et journal | In battle tab |
| app settings | gear (top) | Settings | Paramètres | top bar, dialog |
| mission title, file, type, description, difficulty | gear on the pickbar, "Mission" | Mission options | Options de la mission | Launch fold (`mission.title` text changes) |
| app data source | "Data v2.x" pill | Game data v{version} | Données du jeu v{version} | top bar button |
| game state | "Game found/running/closed" pill | Open War Thunder / War Thunder is running / War Thunder not found | Ouvrir War Thunder / War Thunder est lancé / War Thunder introuvable | top bar |
| the one-click mission on a vehicle | Test drive (`hg.test`) | Create mission | Créer la mission | My hangar, Best vehicles (`action.generate`) |
| a vehicle without upgrades | Stock / FR "Stock" | Stock | Série | everywhere: `upg.stock`, Prepare summaries (`loadout.default`), Compare, Best vehicles |
| leave a place for a vehicle's preview | "Open this vehicle", "Open" | Open in Test drive | Ouvrir dans Test drive | `action.openInDrive` (2.5) |
| the global AB / RB / SB vs a page's own mode | "Game mode" for both | Game mode (global only); Mode for this ranking; Mode of this lineup; BR changes in | Mode de jeu; Mode de ce classement; Mode de cette composition; Changements de BR en | 4.16 |
| the challenges' Easy / Normal / Hard vs the mission's Arcade / Realistic / Simulator | "Difficulty" for both | Challenge level, for every challenge (Challenges); Difficulty (Launch) | Niveau des défis, pour tous les défis; Difficulté | My library > Challenges, Launch's Mission options |
| step 1's primary | Select vehicle (play icon) | Prepare this vehicle | Préparer ce véhicule | preview foot |
| icons | sliders = 5 things, gear = 2, share = share and import | table 4.4 | | everywhere |

### 5.3 Writing rules

- No long dashes in any text (use "-"). Two exceptions, both not prose: the page `<title>` must keep starting with "WTFTD", a space, the em dash (U+2014), a space, "War Thunder" (tray.py and xwindow.py find the window by it; test_platform checks it; the cockpit popup's title must keep not matching); and the "no value" glyph in table cells stays as it is today (weapons.js, hangar.js, history.js, changes.js, challenges.js's results table), a table glyph, not a sentence.
- No "&" in labels ("Start & fuel" becomes "Fuel and start" / "Carburant et départ", `step.start`; "Stats & weapons" becomes "Stats and armament").
- Paths in help texts use " > " and come from `where()`: "Test drive > Prepare > Loadout > Custom pylons". Never "the button above", "the bottom bar", "at the top", "side panel", "its panel".
- French uses "vous" everywhere.
- French writes "paramètres" in lower case inside a sentence or a button ("Ouvrir les paramètres", "dans les paramètres"); only a path built by `where('settings:<sec>')` and the dialog's title keep the capital ("Paramètres > War Thunder").
- Never name other community tools.
- Every new or changed label in `web/locales/en.json` and the 10 other locales, same `{placeholders}`; `data-i18n` on a leaf `<span>`, never on a button that holds an icon (i18n.js replaces textContent).
- Keep every key a test or the server reads: `nav.challenges`, `nav.best`, `bv.*`, `cg.*`, `compare.*`, `ch.group.*`, `ov.v.*`, `overlay.*` (read by `alarms.py` for the in-game words), `editor.enemySpawn`, `editor.battleArea`, `share.kind.challenge`, `share.importedHint.challenge`. Unused keys are left, not pruned (some are built dynamically: `mo.err.*`, `wl.err.*`).
- Texts that name today's places must be rewritten in all 11 locales (inventory I594 and the Coupling lists: `missions.hint`, `combo.empty`, `setups.empty`, `share.setupsHint`, `share.importedHint.*`, `settings.dataHint`, `settings.keepBuilding`, `ch.gameHint`, `onboard.whereRemove`, `myw.hint`, `myw.editHint`, `myw.fromPackagesHint`, `arm.nukeCustom`, `cond.startMoved`, `maps.hint`, `maps.dialogHint`, `mymaps.hint`, `toast.missingPart`, `wl.hintHangar`, `mo.sightWarning`, `wl.sightsHint`, `drawer.fullOn`, `drawer.fullOff`, and the rest of that list), plus the README and the GitHub wiki pages.

### 5.4 Keys (EN / FR)

#### Shared keys

Every place uses these keys for these concepts and none redefines them (no second key for the same action, no second text for the same key). A place design that names another key or another text for one of these rows is superseded by this table. `tests/test_places.py` item 3 checks this table first.

| key | EN | FR | used for | instead of |
|---|---|---|---|---|
| `action.close` (exists) | Close | Fermer | every X tooltip (dialogs, toasts, preview) | - |
| `action.cancel` (exists) | Cancel | Annuler | form dialogs, AI unit mode | - |
| `action.done` | Done | Terminé | live dialogs: weapon picker, map editor, Settings | `editor.done` |
| `action.save` (exists) | Save | Enregistrer | the Name prompt's default button | - |
| `action.saveLibrary` | Save to my library | Enregistrer dans ma bibliothèque | Prepare, Launch, the map panel, the weapon editor for a new weapon | `vehicle.save` (left unused) |
| `action.saveTo` | Save to {name} | Enregistrer dans {name} | the tooltip of every Save to my library (3.2); `{name}` = the tab label only ("My setups", "My maps", "My missions", "My weapons") | each place's own tooltip key |
| `action.saved` | Saved to {name}: {item} | Enregistré dans {name} : {item} | every save toast; `{name}` = the tab label only ("My setups"), never a path | `vehicle.saved`, `myw.saved`, "Saved to My setups: {name}" |
| `action.rename` | Rename | Renommer | every Rename, and the Name prompt's button when it renames | `variant.rename` (left unused) |
| `action.delete` (exists) | Delete | Supprimer | every Delete button | - |
| `action.armDelete` | Click again to delete | Cliquez encore pour supprimer | the armed Delete (4.15); a bulk delete adds its count | each place's own armed label |
| `action.deleted` | Deleted: {name} | Supprimé : {name} | every delete toast (FR neutral, also for a map or a loadout) | `library.deleted`, `variant.deleted`, `loadout.deleted` |
| `action.saveChanges` | Save changes | Enregistrer les changements | only the two overwrites of 5.1 (weapon editor on an existing weapon, Flight data's saved view) | - |
| `action.undo` | Undo | Restaurer | every Undo (4.15) | `ov.undo`, `variant.undo`, `hg.undo` (left unused) |
| `action.remove` | Remove | Retirer | every Remove (5.1) | the X of Launch's recap |
| `action.retry` | Try again | Réessayer | every retry after a failed load or update (3.5's page that cannot load, WT Live's feed end, the update banner's error) | `wl.more` (left unused) |
| `action.reset` | Reset | Réinitialiser | every Reset (5.1) | `mods.reset` "Back to stock" |
| `action.change` | Change | Changer | every Change (5.1) | `ov.change` |
| `action.clearFilters` | Clear filters | Effacer les filtres | the sidebar's `#btnReset`, the end of the filter chips row, every page toolbar `.fl-bar` | `filters.reset` |
| `action.removeFilter` | Remove filter: {name} | Retirer le filtre : {name} | a filter chip's x | the x's "Delete" tooltip |
| `action.view` | View .blk file | Voir le fichier .blk | Prepare's foot, the .blk dialog | `action.preview` (left unused) |
| `action.generate` (exists) | Create mission | Créer la mission | every Create mission (Launch, My missions rows, Challenges, My hangar, Best vehicles) | `hg.test` (left unused) |
| `action.createAgain` | Create again | Créer à nouveau | the same pair once created (Launch's created state, My missions, Challenges) | `launch.createAgain`; Challenges keeps `cg.again` (test_challenges requires the key) with this same text |
| `action.launch` (exists, text changes) | Open War Thunder | Ouvrir War Thunder | top bar, toasts | the proposed `action.openGame` |
| `action.openFolder` (exists, text changes) | Open the missions folder | Ouvrir le dossier des missions | Launch's created state, My missions head, toasts | the proposed `action.openMissions` |
| `action.openTab` | Open {name} | Ouvrir {name} | a toast action or a button that opens a tab, `{name}` = the tab label: after a save, an import, a plan change; `#gridHangar` ("Open My hangar") | `library.openTab`, `mo.openTab`, `myw.open`; `hg.openPlan` and `hg.openHangar` become calls of it; the bare "My setups" toast action |
| `action.openInDrive` | Open in Test drive | Ouvrir dans Test drive | 2.5: leaving a place for Step 1's preview; tooltip of every vehicle link | `fl.open` "Open this vehicle" |
| `action.openSettings` | Open Settings | Ouvrir les paramètres | the `data-open-settings="cdk"` and `"source"` buttons (3.5) | `settings.open`, "Ouvrir les Paramètres" |
| `action.setGameDir` | Set War Thunder's folder | Indiquer le dossier de War Thunder | the no-game block's button, `data-open-settings="game"` (3.5) | - |
| `game.notFound` | War Thunder wasn't found on this PC. | War Thunder est introuvable sur ce PC. | the no-game block's sentence (3.5) | `game.noFolder`, `library.noGame` |
| `settings.howto` (exists) | How it works | Comment ça marche | every `<details class="help">` summary | `help.how`; `action.more` "More" stays only for the shell's in-row folds |
| `filters.gameMode` | Game mode | Mode de jeu | the global AB / RB / SB only (4.16) | - |
| `filters.gameModeHint` | Battle ratings, economy and the map editor's units use this mode across WTFTD; a page with its own mode says so. | Les battle ratings, l'économie et les unités de l'éditeur de carte suivent ce mode dans tout WTFTD ; une page qui a son propre mode le dit. | every instance of the global Game mode | `filters.modeEverywhere` |
| `upg.everywhere` | Stats stock or with every upgrade, everywhere in WTFTD: filters, sort, Compare, Best vehicles. | Stats de série ou avec toutes les améliorations, partout dans WTFTD : filtres, tri, Comparer, Meilleurs véhicules. | every Stock / All upgrades switch | My game's other text |
| `myw.modifyHint` (exists, text changes) | Make your own version of this weapon for custom pylons of aircraft and helicopters: it goes to {where}. | Créez votre version de cette arme pour les pylônes personnalisés des avions et hélicoptères : elle va dans {where}. | the Weapon catalogue's "Make my version" tooltip; its caller passes `where('myweapons')` | My library's text |
| `cond.startMoved` (exists, text changes) | Where and how you start (ground or air, altitude, speed, heading) is set on the map. | L'endroit et la façon de partir (au sol ou en vol, altitude, vitesse, direction) se règlent sur la carte. | Prepare > Fuel and start, beside "Set it on the map" (the button is the path) | the version with a `{where}` path |
| `share.text` (exists, text changes) | text in 3.3 | texte en 3.3 | the Share dialog | the three place versions |

#### Keys of the frame (new)

| key | EN | FR |
|---|---|---|
| `place.drive` | Test drive | Test drive |
| `place.library` | My library | Ma bibliothèque |
| `place.ingame` | In battle | En partie |
| `place.game` | My game | Mon jeu |
| `place.mods` | Mods | Mods |
| `drive.vehicle` / `.prepare` / `.map` / `.launch` | Vehicle / Prepare / Map / Launch | Véhicule / Préparer / Carte / Lancer |
| `drive.chooseOne` | Choose one | À choisir |
| `drive.needVehicle` | Choose a vehicle first | Choisissez d'abord un véhicule |
| `drive.launchSum` | Create the mission and play | Créer la mission et jouer |
| `drive.created` | Mission created | Mission créée |
| `drive.back` | Back | Retour |
| `drive.next.prepare` | Prepare this vehicle | Préparer ce véhicule |
| `drive.next.map` | Choose the map | Choisir la carte |
| `drive.next.launch` | Review and launch | Vérifier et lancer |
| `drive.dblHint` | Or double-click a card. | Ou double-cliquez sur une carte. |
| `drive.where` | In War Thunder: Single missions > User missions > {title} | Dans War Thunder : Missions solo > Missions utilisateur > {title} |
| `drive.allSections` / `drive.foldSections` | Show every section / Fold the sections | Afficher toutes les sections / Replier les sections |
| `prepare.title` / `prepare.purpose` | Prepare the vehicle / Everything starts as in the game. Open a line to change it: its summary stays when folded. | Préparez le véhicule / Tout est réglé comme en jeu. Ouvrez une ligne pour la changer : son résumé reste visible une fois fermée. |
| `launch.title` | Launch the mission | Lancez la mission |
| `filters.open` | Filters ({n}) | Filtres ({n}) |
| `status.running` / `status.notFound` | War Thunder is running / War Thunder not found | War Thunder est lancé / War Thunder introuvable |
| `battle.macNote` | My overlay, Flight data and Test bench need Windows or Linux. | Mon overlay, Données de vol et Banc d'essai demandent Windows ou Linux. |
| `vp.favorite` / `vp.owned` / `vp.compare` / `vp.model` / `vp.wiki` | Favorite / Owned / Compare / 3D / Wiki | Favori / Possédé / Comparer / 3D / Wiki |

Changed texts (key kept): `nav.myVehicles` "My setups"/"Mes configurations", `nav.myWeapons` FR "Mes armes", `nav.battle` "Chat and log"/"Chat et journal", `nav.weapons` and `arm.title` "Weapon catalogue"/"Catalogue d'armes", `step.mods` "Characteristics"/"Caractéristiques", `step.start` "Fuel and start"/"Carburant et départ", `mo.vehicles` "Mod vehicles"/"Véhicules mods", `mo.hangars` "Hangar scenes"/"Décors de hangar", `maps.title` "Choose the map"/"Choisissez la carte", `mission.title` "Mission options"/"Options de la mission", `settings.title` FR "Paramètres", `status.data` "Game data v{version}"/"Données du jeu v{version}", `upg.stock` FR "Série" (EN stays "Stock"), `myw.modify` "Make my version"/"Créer ma version", `editor.configure` "Edit loadout"/"Modifier l'armement", `filters.stats` "Stats and armament"/"Stats et armement", `wpick.button` "Choose…", `search.placeholder` "Search a vehicle"/"Rechercher un véhicule". The shared keys above that exist today change their texts as that table says. `variant.update` keeps "Update" / "Mettre à jour".

---

## 6. Implementation principles

### 6.1 What replaces MENUS, showView and the body classes

```js
// the top bar's five places and the tabs of each, in order; a tab is a page .view#view-<name>
const PLACES = { drive: ['vehicles', 'prepare', 'maps', 'launch'], library: ['setups', 'mymaps', 'missions', 'myweapons', 'challenges'],
                 ingame: ['overlay', 'flight', 'battle', 'bench'], game: ['hangar', 'history', 'best', 'weapons', 'changes'], mods: ['mods'] };
const placeOf = name => Object.keys(PLACES).find(p => PLACES[p].includes(name));
const menuPages = place => PLACES[place].filter(v => !$(`.subtab[data-view="${v}"]`)?.classList.contains('hidden'));  // Windows/Linux only pages
```

showView keeps its name, its signature and every open hook line as it is (including the exact line `if (name === 'best') openBestView();` and `  bindBest();` in boot, which test_best_page reads). Its new head:

1. AI unit mode guard: `if (S.ai) { if (name !== 'maps') aiEnd(false); return; }`. AI unit mode lives on the Map step under the editor, and the place tabs and the step bar are inert there (`body.ai-on`), so only programmatic calls get here: Ctrl K (which returns early anyway, 2.6), a toast action ("Open {name}", "See progress", "Open in Test drive"), `goStep`. Any target other than `maps` means Cancel (`aiEnd(false)`, the editor comes back over Map) and the target is ignored; `maps` changes nothing. Without this, the editor would reopen over another page while its own rule is that it lives over step 3. `#search` is `disabled` while `body.ai-on` (set and cleared with it).
2. `if (!placeOf(name)) name = 'vehicles';` then `if (name === 'prepare' && !S.pick.vehicle) name = 'vehicles';`.
3. Place and tab state: `.tab[data-place]` active, the place's `.ptabs[data-place]` group gets `.on` and the others lose it (CSS: `.ptabs { display: none } .ptabs.on { display: flex }`, so no group shows before the first `showView`, 2.1), `.subtab[data-view]` active, `S.menuPage[place] = name`, `disarm()` (4.15), the `.view` toggle (unchanged).
4. Body and layout classes: `no-sidebar` unchanged (sidebar on `vehicles` and `setups`; My setups shows the filters it applies, with the same chips row); `pick-on` removed with its CSS (`app.css:1187-1190, 1237`: pickbar, compare tray bottom 90px, the 96 px bottom paddings, `.mp-grid` padding 90px); `view-weapons` and `view-maps` removed (no CSS uses them); `sub-on` no longer toggled; new `.layout.drawer-page` when `name === 'prepare'`; new `.layout.drawer-away` when the page is not `vehicles` or `prepare` (`body:not(.ai-on) .drawer-away .drawer { display: none } body:not(.ai-on) .drawer-away .content { margin-right: 0 }`: AI unit mode starts on the Map step without a showView call, so `openUnitLoadout` sets `body.ai-on` and `aiEnd` clears it, and the CSS lets the drawer show). The compare tray shows on Prepare (Compare sits in the Prepare hero, and the mockup shows the tray): `body.no-sidebar .layout.drawer-page #compareTray { display: flex; left: 18px; bottom: calc(var(--foot-h) + 12px); max-width: 284px }`. The id in the selector is needed: today's `body.no-sidebar .sidebar, body.no-sidebar #compareTray { display: none }` holds an id and beats any class-only rule. `.hidden` (`display: none !important`) still hides an empty tray; its `z-index` 20 is above the drawer's 10; 284 px keeps it inside the 320 px hero column (18 px each side). compare.js's "{v} added to the comparison" toast shows only where the tray is really hidden (`$('#compareTray').offsetParent === null`), so Prepare never toasts it.
5. The picked-vehicle invariant of section 2.5 for `prepare`, `maps`, `launch` (the fallback for tab clicks and reloads; code goes through `goStep`).
6. `if (name === 'weapons') openWeaponsView();` without the `closeDrawer()` (the drawer is hidden there anyway; closing it lost the user's context, a Confusing item).
7. New hooks: `if (name === 'launch') renderLaunch();` and nothing for `prepare` beyond item 5 (renderDrawer does it).

Markup: the five `.tab` buttons get `data-place` and `place.*` keys. The sub-bar `<nav class="subtabs">` holds five groups `<div class="ptabs" data-place="…">`; the existing `.subtab` buttons move into their group unchanged (same `data-view`, same count spans and ids), so the platform gates still hit the tab button first in the DOM. `#moTabs` (the element itself, with its id and its buttons) moves into the Mods group, so its click binding (`mods.js:373`) and `#moTabs.hidden` without a game folder keep working. Nothing else in the page may carry `data-view`.

### 6.2 The drawer becomes the Prepare step (and stays the preview)

The drawer keeps its element, place (direct child of `.layout`), id, delegation (`bindDrawer` on `#drawer` with the loadout.js hooks), and its S.sel / S.cfg semantics. Only its geometry and what renderDrawer prints depend on the page:

| page | geometry | renderDrawer prints | foot |
|---|---|---|---|
| `vehicles` (preview) | side panel as today (slide-in, resize handle, `--drawer-w`, content margin) | hero only: chips, image, name, BR AB/RB/SB, stats (`statsBlockHTML`), What changed line (`chPanelLine`), mods line (`moPanelHTML`), limits, Measured (`bnPanelHTML`), labelled actions Favorite / Owned / Compare / 3D / Wiki, X | [Prepare this vehicle] primary (`data-act="select"`) + the double-click hint |
| `prepare` (page) | `.layout.drawer-page .drawer { left: 0; width: auto; transform: none; box-shadow: none; border-left: 0 }`, `.drawer-resize` hidden; reuses the full-screen geometry already in `.drawer.full` | two columns: compact hero (320 px: name, BR, stats, "Change vehicle" link to step 1, Compare, 3D) and the sections folded with summaries: Loadout, Ammunition, Characteristics (CDK on), Cheats, Fuel and start (flyers), Advanced; "Show every section" toggles today's `S.drawerFull` 3-column all-open layout (`data-act="full"` kept) | [Back] [View .blk file] [Share] ... [Save to my library] [Choose the map] |
| AI unit mode (`S.ai`, over Step 3) | side panel as today | as today (sections, AI banner) | [Cancel] [Apply] as today; place tabs and step bar inert and `#search` disabled (`body.ai-on`); any programmatic page change means Cancel (6.1 item 1) |

- Mode detection in renderDrawer: `$('.layout').classList.contains('drawer-page')` and `S.ai`; no new state.
- `#view-prepare` exists as an empty `.view` (`<div class="view hidden" id="view-prepare"></div>`) so `reloadOnPage`, the `.view` toggle and visibility checks work; the drawer covers it.
- The `.gen-done` "mission created" block leaves the drawer and becomes Launch's created state.
- Keep reachable from other files: `#drawer`, `#drawer .hero` (changes.js:292, mods.js:23 test it), `#vstatsWrap`, `#lpList`, `.step[data-step]`, the four scroll zones in renderDrawer, `data-act` values (`fav`, `own`, `compare`, `model3d`, `full`, `close`, `save`, `share`, `preview`, `select`, `skin3d`, `skinOpen`, `bench`, `aiCancel`, `aiApply`, `genDone` can go).
- The resize handle becomes visible: a 4 px grip line on hover with `cursor: ew-resize`, tooltip "Drag to resize" (exists).
- `.card.selected` keeps marking the previewed card (I597); on Prepare the step bar names the vehicle instead.

### 6.3 What happens to the pickbar

- The floating `.pickbar` and its CSS (`app.css:1185-1191, 1232-1235`) go. The step bar takes the id `pickbar` (6.1). `renderPickbar()` paints the step values and `#launchRecap`; `observeThumbs` keeps feeding map thumbnails there.
- `#view-launch` (new, static markup in index.html) holds: page head; `#launchRecap` (vehicle and map `.pk-slot`s with `data-pk`, each with a worded "Change" and a ghost `btn-sm` "Remove" / "Retirer" `data-pk-clear`, `action.remove`, no icon-only X; the map row also shows the Map settings summary, so its "Change" to step 3 covers them); the Mission options fold whose body is the existing `#missionDlgBody` moved in from `#dlgMission` (its three listeners are bound by id, `maps.js:463-465`); [Save to my library] `data-pk-save`; [Create mission] `data-pk-go` with its `<span>`; the created state: the `drive.where` line, [Open War Thunder], [Open the missions folder].
- One line in bindMaps: `$('#view-launch').addEventListener('click', onPickbarClick);` so `data-pk-go`, `data-pk-save`, `data-pk-clear` and `data-pk` work there.
- `maps.js:203` tests `$('#dlgMission').open`: change it to `!$('#view-launch').classList.contains('hidden')` (or keep an empty `#dlgMission` element); `openMissionDialog()` goes with the pickbar's gear (`data-pk-mission`, its only caller), and its lazy `difficulty.json` load moves to the `launch` open hook (the Map and Launch design, its 6.2).
- `hgTestDrive` (hangar.js:185-196) keeps calling `createFromPick($('[data-pk-go]'))`: the button exists in the DOM at all times (hidden views still hold it).
- `generate(btn)` restores the button's own original text in its `finally`, instead of always writing "Create mission" (today the Challenges "Play again" button ends up reading "Create mission").
- "Change" on a `.pk-slot` changes the thing it names, on Launch and on Challenges alike: the vehicle row goes to Step 1 (preview on the picked vehicle), the map row to Step 3. The setup summary under the vehicle's name (from `prepSummaries`) carries its own link "Prepare" / "Préparer" to Step 2 (`goStep('prepare')`).
- The map dialog is gone: the Map designer moved `#mapDlgName` and `#mapDlgBody` into the Map step's map panel (`#mapSide`), `#dlgMap` is removed, `openMapDialog(map)` keeps its name and callers and renders the panel (showing that map without choosing it), and `maps.js:98, 500, 503` test `!$('#view-maps').classList.contains('hidden')` instead of `$('#dlgMap').open`.
- `.pk-slot`, `.pk-thumb`, `.pk-txt` CSS stays: Challenges' `#cgVehicle` and the Launch recap use it.

### 6.4 Ids and markers that must survive

| what | ids / selectors | read by |
|---|---|---|
| Views | every `#view-<name>` of 2.3, plus `#view-prepare`, `#view-launch` | ~22 visibility checks, reloadOnPage, polling (flight, battle, bench, overlay) |
| Counts | `#setupCount`, `#myMapCount`, `#missionCount`, `#myWeaponCount`, `#hangarCount`, `#changeCount`, `#modsCount` | library.js, maps.js, myweapons.js, hangar.js, changes.js, mods.js (unguarded: a missing id aborts load chains; `#modsCount` missing breaks every mod install) |
| Tabs | `.subtab[data-view]` first in the DOM for each page; `#moTabs`, `#hgTabs`, `#ovTabs` | platform gates, menuPages, bindings |
| Search | `#search` | Ctrl K, maps.js:196, challenges.js:105 |
| Drawer | `#drawer`, `.layout` as its direct parent, `#drawer .hero`, `#vstatsWrap`, `#lpList` | 6.2 |
| Pick | `#pickbar` (now the step bar group), `[data-pk-go]` with a `<span>`, `.pk-slot` classes | bindMaps, hgTestDrive, generate, Challenges |
| Sidebar | `#cats #nations #ranks #brMode #brMin #brMax #brFill #brMinLabel #brMaxLabel #optFav #optOwned #optPrem #optHidden #roles #roleSection #statFilters #btnWeapons #wpSelSide #btnReset #sort #viewMode` | buildSidebar, stats.js (renderWeaponChosen has no null guard) |
| Scroll | `.content` as the scroll root, `#sentinel` | infinite grid, WT Live paging, What changed tabs, sticky bars |
| Trays | `#compareTray`, `#arTray` (`.compare-tray`) | compare.js, weapons.js |
| Top bar | `#status`, `#pillPlay`, `#pillData`, `#dataMenu`, `#pillNewVersion` slot, `#btnSettings`, `#btnFeedback`, `#btnSupport`, `#btnTheme`, `#updateBanner` (sibling before `main.layout`) | renderStatus, paintGame, appinfo.js, onboarding |
| My battles | `#btnAccount`, `#accountName` (moved, same ids) | mbLoad |
| Battle | `#btSave` | btPoll keeps saving the log behind other pages |
| Overlay | `data-ovkey="sheetKey"`, `id="ovVals"` present; `id="ovAlarms"`, `id="ovStyle"`, `id="ovValues"`, `data-ov="glow` absent | test_alarms |
| Dialogs | `#dlgPrompt` (value ok), `#dlgImport`, `#dlgCompare`, `#cmpTable`, `#dlgShare`, `#dlgWeaponEdit`, `#weForm`, `#mapDlgBody`/`#mapDlgName` (now in `#view-maps`), `#missionDlgBody` (now in `#view-launch`), `#dlgModel #mdCanvas #mdTitle #mdInfo #mdBar` (queried at script load) | 3.3 |
| Page | `<title>` prefix, `<html translate="no">`, `<meta name="google" content="notranslate">` | tray.py, xwindow.py, no-translate |
| Storage | `wtftd.*` keys unchanged: `filters`, `startView`, `drawerW` (read once and migrated to `--drawer-user`), `drawerFull`, `modsTab`, `hangarTab`, `overlayTab`, `flightSel`, `benchSel`, `mission`, `pick`, ... ; a new key only adds (My game's `wtftd.battles`), never renames; `user/*.json` untouched | boot, each page |

### 6.5 Safety rules while coding

- No inline `on*=` and no inline `<script>` anywhere in `web/` (CSP `script-src 'self'`, tests/test_safety.py:193-203): every new control is bound in JS by id or delegated `data-*`.
- New files load before `DOMContentLoaded` and are called from boot; keep the script order test_best_page checks (hangar.js < duel.js < best.js) and lzdecode.js < model3d.js < map3d.js, compare.js before model3d.js.
- Bind every handler once and in a path that works before data exists (onboarding returns before bindUI).
- Don't add top-level DOM code to files node tests load alone: stats.js, compare.js, duel.js, best.js, hangar.js, model3d.js, map3d.js, editor.js, lzdecode.js.
- The in-game overlay reads `web/locales/*.json` `overlay.*`: don't move or rename the locale files.
- Keep the `vehicleDetails` duplicate as it is (library.js's catching copy wins); delete only app.js's if anyone touches it.
- Test in a scratchpad copy of the app: the launch.json previews write into this checkout's real `user/`.

### 6.6 Tests

Update:
- `tests/test_best_page.py` Wiring.test_page_is_wired: replace the two order assertions (`data-view` "best" right after "vehicles"; `MENUS = { vehicles: [` regex) with: `re.search(r"PLACES = \{ drive: \[[^\]]*\], library: \[[^\]]*\],\s*ingame: \[[^\]]*\], game: \[([^\]]*)\]", app)` lists `best`, and `data-view="best"` exists inside the `data-place="game"` group of index.html. Keep the `bindBest`, `openBestView`, script order and hgSet/bvRefresh assertions as they are. The node test expecting `['view','vehicles']` from best.js:220 stays green (best.js keeps `showView('vehicles')`).
- No change expected in test_alarms (overlay markup stays in index.html), test_safety, test_compare, test_challenges, test_replays, test_patches, test_best_duel, test_hangar, test_models, test_mods, test_platform, as long as 6.4 holds.

Add `tests/test_places.py` (small, static, no browser), because the inventory found that most of this wiring has no test:
1. Every page of `PLACES` has `id="view-<page>"` in index.html and exactly one `.subtab` with that `data-view` (except `mods`, whose tabs are `#moTabs`), inside the group of its place.
2. Every `showView('<literal>')` in `web/*.js` names a page of `PLACES`, and none names `prepare`, `maps` or `launch` (code goes to those through `goStep`, 2.5).
3. The shared keys of 5.4 first: each exists in all 11 locales with the same `{placeholders}` and no long dash, and no superseded key or hook is used in `web/` (`game.noFolder`, `settings.open`, `library.noGame`, `help.how`, `filters.modeEverywhere`, `library.openTab`, `mo.openTab`, `data-mosettings`, `data-act="cdkSettings"`, `wl.more`, `filters.reset`, `mods.reset`, `ov.undo`, `variant.undo`, `hg.undo`, `model.needGame`). Then every key used by the top bar, sub-bar, step bar and the new pages (`place.*`, `drive.*`, `nav.*`, `prepare.*`, `launch.*`, `action.*`), same checks.
4. Every count id of 6.4 appears once in index.html.
5. The `<title>` starts with the window prefix used by `wtftd/tray.py` (read `TITLE` from there).
6. No sub-bar group shows by CSS default: app.css has `.ptabs { display: none }` and `.ptabs.on { display: flex }`, no `.ptabs` in index.html carries `on`, and `body.onboarding .subtabs > *` is hidden.
7. The place ids are `drive`, `library`, `ingame`, `game`, `mods`, in this order, in `PLACES` and in the top bar's `data-place`.

Manual checks (in the Edge app window, in a scratchpad copy of the app):
- Toasts in dialogs (4.14): in the map editor, Reset the map, then Undo with the editor open; the weapon editor's "fix the ones in red first" line shows in its foot.
- AI unit mode (6.1 item 1): with an AI unit's loadout open, press a toast's "Open {name}" and Ctrl K: the loadout is cancelled, the editor comes back over Map, no other page shows.
- Prepare: the compare tray shows above the foot when a vehicle is in the comparison; adding one there gives no toast.
- First launch: the sub-bar is empty, places and search are disabled.

What can only be checked in the game goes to `docs/ingame-checklist.md` as items to check, and the UI words it neutrally until checked.

### 6.7 Order of work

Each step ships alone with the tests green, so a stop halfway leaves a working app.

1. **Tokens and components** (CSS only, no markup): new tokens and `--foot-h`, type scale, merged switch, `.btn-danger` text colour, 36 px fields, card "on" recipe, chip variants (choice chips included), `details.step` support. Risk: visual only.
2. **Dialog fixes**: X and Cancel `type="button" data-close` in every form dialog (Enter bug), X added to Feedback and Prompt, foot order, `#btnCopyPreview` to the foot, `promptText`'s `returnValue` reset, `toast()` drawn in the topmost open dialog (4.14), in-dialog messages.
3. **Router and bars**: `PLACES`, new showView head, five places, sub-bar groups (move the existing `.subtab` buttons and `#moTabs`; `.ptabs.on`, `body.onboarding` rules), constant `--top-h`, unknown-name guard, account pill to My battles, top-bar Game/Data buttons, narrow-window rules, test_best_page update, test_places. The pickbar still works here (keep `pick-on` for `vehicles`, `maps`, `mymaps`, `setups`, `missions` until step 4).
4. **Launch page and step bar**: `#view-launch`, `#missionDlgBody` moved in, step bar with id `pickbar`, `renderPickbar` repaint, `onPickbarClick` on the Launch view, `generate` label fix, `pick-on` and the floating bar removed.
5. **Prepare page and preview**: `.layout.drawer-page` / `.drawer-away`, renderDrawer modes, labelled hero actions, `--drawer-user`, Escape and Ctrl K rules, `body.ai-on` with the AI unit guard in showView and `#search` disabled, `goStep` and `toPicked` with every caller of 2.5, the picked-vehicle invariant as fallback, the compare tray on Prepare.
6. **Step 1 filters**: folded sidebar groups with summaries, Game mode title, filter chips row, Filters sheet at <= 760, double click to prepare.
7. **Words**: every key of section 5 in the 11 locales, help texts rewritten with `where()`, French "vous", `(empty)` instead of long dashes, README and wiki pages.
8. **Destructive rule and icon pass**: Undo where 4.15 says (10 s everywhere), every arming moved onto `armed()` (built by the shell in its Settings step, 4.15), icon-only buttons given words per 4.4, new `edit` and `import` icons.
9. **Inventory pass**: walk the inventory (I001-I598) and check each item in the running app or in a test, so no feature is lost.

The work happens on the `experimental` branch in its own folder, `WTFTD\experimental` (the owner's app and the repository are in `WTFTD\main`), after the owner approves this design.

Place designers work inside this frame: Test drive (steps 1-4 contents, the Map step's tiles and settings), My library, In battle, My game, Mods. Anything they need that this document does not settle goes back here first, so the five places stay one app.

---

## 7. Decisions log

The lead's calls (`decisions.md`, 2026-11-18), in short, with where this document applies them. Rule behind every call: keep today's behaviour unless it is itself confusing or a bug; add no feature nobody asked for; when two designs disagree, the simpler and more consistent one wins.

Review issues (`review.md`): all 28 fixes accepted as the reviewer wrote them, with these precisions.

| issue | call | here |
|---|---|---|
| 1 | `toast()` goes into the topmost open dialog, back to `body` when none; in-dialog messages kept; the weapon editor shows `myw.fixFirst` / `myw.noChange` as a field-error line in its foot | 3.3, 4.14 |
| 2 | AI unit mode: a programmatic page change means Cancel and stays on Map; `#search` disabled; Ctrl K returns early | 2.6, 6.1 |
| 3 | sub-bar groups hidden until `showView` marks one; empty sub-bar on first launch | 2.1, 6.1, 6.6 |
| 4 | compare tray shown on Prepare (id selector); `--foot-h` defined; no "added" toast where the tray shows | 4.3, 6.1 |
| 5 | the shell owns Share, Import, Name prompt and the window drop | 3.3 |
| 6 | one no-game block (`noGameHTML`, `game.notFound`, `action.setGameDir`); `openSettings(sec)` is the shell's | 3.5 |
| 7 | `goStep(name, { vehicle, section })` with `toPicked()` | 2.5 |
| 8 | page-own modes stay with their own words; "Game mode" is the global control only; one `filters.gameModeHint`, one `upg.everywhere` | 4.16, 5.4 |
| 9 | one state-based `armed()` helper, 4 s, 10 s for mod vehicle packages; every Undo 10 s | 4.15 |
| 10 | the shared keys table | 5.4 |
| 13, 14, 15 | "Change" changes what it names, "Prepare" link to step 2; `prepSummaries` the only summary; same foot slots | 6.3, 2.4, 3.2 |
| 16, 18, 19, 20, 21 | step title exception; place id `ingame`; Filters sheet in the Escape order and Ctrl K on My setups; the shell's narrow table, 1100 px, step values at 760 px; recap "Remove" in words | 3.1, 1.2, 2.6, 3.6, 4.4 |
| 22, 23, 24 | Uninstall says Delete; Stop recording is `.btn-danger`; entries needing the game folder stay enabled | 5.1, 4.4, 3.5 |
| 26, 27, 28 | "Open in Test drive"; Challenge level vs Difficulty; the `ov.alarms` rename removed (the tab is gone) | 2.5, 5.2, 5.4 |
| 11, 12 | Measured box label; the map editor's second door and `cond.startMoved` (text in 5.4) | place documents |
| 17 | place name: Test drive, confirmed by the owner | 1.1, section 8 |
| 25 | the Sights count and the place count use WTFTD's own sight library only; the place count is the sum of the tab counts | 1.3, 1.4 |

Open questions of the place documents:

- Test drive, steps 1-2: Q1 no new challenge line: the hero keeps today's lines only, where the hero shows (today's hero has no challenge line; `chPanelLine` is its What changed line), no boot-time `api('challenges')`; Q2 the Mods line only when the vehicle has skins, as today; Q3 the premium hint worded from what the builder finds for `v.p` / `v.g` in `wtftd/builder.py`; Q4 French "stock" becomes "Série" everywhere, EN stays "Stock" (5.2); Q5 `loadout.default` "Stock" / "Série" in the summary, the preset row may keep its own key; Q6 "Advanced" keeps its name, its folded summary says "All modifications unlocked: on/off"; Q7 no "Save changes" over a setup or a saved mission (5.1); Q8 the editor always opens over step 3, "Set it on the map" = `goStep('maps')` then the Map panel's door (2.5); Q9 fold state in memory only (4.12).
- Test drive, steps 3-4: Q1 a tile click chooses the map (its best variant), the panel shows the variants to change it; Q2 map settings stay one global set and the page says so; Q4 "Launch the mission" / "Lancez la mission" (3.1); Q5, Q8 accepted; Q6, Q7, Q9 go to `docs/ingame-checklist.md`, UI worded neutrally until checked (6.6); Q10 = issue 1; Q11 no "Save as a new map".
- My library: Q1 no Rename on My setups and Saved missions; Q2 bulk delete stays on created missions only; Q3 no Share for My weapons; Q4 the check mark on My setups stays, with a visible label "Vehicle chosen" / "Véhicule choisi", no new tracking; Q5 `goStep` with `section`; Q6 the filter chip renderer takes its target element (4.6); Q7 `action.openTab`; Q8 = issues 6 and 9; Q9 = issue 28.
- In battle: Q1 five My overlay sections (3.1); Q2, Q3 = issues 10 and 18; Q4 default section "Display and keys"; Q5 today's behaviour, added to `docs/ingame-checklist.md`; Q6 no recording dot (server change, new feature); Q7 through `goStep`; Q8 the Measured block shows wherever the hero shows (preview and Prepare); Q9 Esc cancels the key capture, Backspace and Delete remove the key (2.6); Q10 no; Q11 French keeps the word fr.json uses today; Q12 fine.
- My game: Q1 = issue 8; Q2 choice chips `.chipbtn` for lists of more than 5 options (4.6); Q3 = issue 10; Q4 the table "no value" glyph stays, no test change (5.3); Q5 = issue 4; Q6 "Delete", two clicks; Q7 `wtftd.battles`, additive (6.4); Q8 yes; Q9 sizes checked against real downloads or worded without a number; Q10 the Create mission toast offers "Open in Test drive" (2.5).
- Mods: Q1 = issue 25; Q2 WT Live keeps today's default kind; Q3, Q4 no; Q5 = Test drive Q2; Q6 today's behaviour; Q7 = issues 6 and 10; Q8 keep.
- Shell and settings: Q1 saved at each change with one Done, chosen by the owner (section 8); Q2 the small `server.py` change (validate `gameDir` only when sent, error codes `network` / `notGame`) with a test; Q3 = issue 1, plus a manual check in the Edge app window (6.6); Q4 = issue 20; Q5 `returnValue` reset before `showModal` (3.3); Q6 = issue 6; Q7 yes; Q8 Feedback, Support, Theme and Game data stay in the top bar; Q9 fine; Q10 fix it.

Implementation frame: the work happens on the `experimental` branch in its own git worktree; the plan comes after the owner approves this design and ends with the inventory pass (6.7 step 9).

---

### 7.x Settled after the final verification

- "Save changes" exists only on the two overwrites that exist today (5.1): there it tells the user that the click writes over what they opened, which today happens under a plain "Save" (silently in Flight data). It is not a new feature, only the right word.
- Deviations kept as the place designs wrote them: the BR chip names its mode ("BR 11.0 to 13.3, RB"); WT Live's 3-option sort stays a select (a sort order reads better in a select than in a segmented control); the Mods page head is rendered inside `#moBody`; My overlay's section switch sits under the preview.
- Counts on Mods tabs: a tab's count is the number of rows it lists that WTFTD can manage. Skins: every skin of the game's UserSkins folder (WTFTD lists and deletes them all, as today). Sights: WTFTD's own sight library only (the game's UserSights folder is listed but not managed). The place count is the sum of the tab counts.
- Sizes: one form everywhere, "about 1 GB" / "environ 1 Go" (never "≈"), and the builder checks each number against a real download; a number that can't be checked is left out of the sentence.
- `ov.undo`, `variant.undo`, `hg.undo`: left unused (4.15), not described as aliases.
- `tests/test_places.py` item 3 also guards `wl.more`, `filters.reset`, `mods.reset`, the three old Undo keys and `model.needGame` (6.6).

## 8. Answered by the owner (2026-11-18)

1. **Name of the first place**: **Test drive**, in EN and in FR (reasons in 1.1).
2. **Settings saving**: **saved at each change, with one Done button** (`shell-settings.md` 6.1), with the small `server.py` change it needs.
3. The design is approved as written, with the lead's calls of section 7.
