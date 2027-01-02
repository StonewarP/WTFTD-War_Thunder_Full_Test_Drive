# In battle - place design (direction D)

Place designer's file for **In battle** (FR **En partie**): My overlay, Flight data, Chat and log, Test bench, the cockpit window, and the Windows/Linux gating. Written 2026-11-18 inside the frame of `foundation.md` (place names, page template, style guide, vocabulary, implementation principles). Every deviation is listed in section 12 with its reason.

Revised the same day after the harmony review (`review.md`, issues 7, 9, 10, 11, 14, 18, 23, 26, 28 name this place) and the lead's calls (`decisions.md`). Order of authority: `decisions.md`, then the review's fixes, then the foundation, then this document. Shared pieces are the foundation's and the shell's and are only called here: `goStep`, `armed()` / `isArmed()` / `disarm()`, `noGameHTML()`, `toast()`, the shared keys of foundation 5.4.

Ids, keys, functions and line numbers are the real ones in `web/` today. "Keep" means the markup or code stays as it is.

The owner's four conditions are the test used for every decision: readable and intuitive menus and settings; no lost feature and no bug; harmonious and logical; one consistent, constant style.

---

## 0. Decisions at a glance

| Topic | Decision |
|---|---|
| Tabs | My overlay, Flight data, Chat and log, Test bench (foundation 1.3); place id `ingame`; default My overlay, Chat and log on macOS |
| My overlay sections | 5 instead of 7, as one `.seg`: **Display and keys**, **Lines and alarms**, **Text and blocks**, **HUD**, **Minimap** (foundation 3.1 and 4.7) |
| The four on/off switches | one chain, readable top to bottom: the master switch (every overlay) > "Draw the overlay over the game" (this overlay) > Text / HUD / Minimap, shown together in "What shows in game" with a Change button per row |
| Global or per overlay | the two global controls (master switch, sound output) carry an "Every overlay" chip; the overlay bar says "Every setting of this page belongs to the overlay chosen here, keys included, except the two marked Every overlay" |
| Alarms | live with their lines in "Lines and alarms"; the old "Sounds" tab becomes the "Alarm sound" fold at the top of that section |
| Keys | all seven in "Display and keys > Keys in game", named by what they do; the HUD shows its key read-only with "Set the key" |
| Reset, Delete | [Reset] and [Delete] (shared `action.reset`, `action.delete`) sit next to the overlay select they act on; every overlay delete (line, alarm, block, overlay) and a saved chart view has a 10 s Undo (`action.deleted` toast); flight logs and bench runs arm through the foundation's `armed()` (two clicks) |
| Flight data | Record is the page's primary, in the head with "Open the cockpit window" and "Open the logs folder"; while recording it is "Stop recording" in `.btn-danger` with a pulsing dot; "Save this view" no longer overwrites silently; the sheet's vehicle button reads "Open in Test drive" |
| Chat and log | "Clear the page" says what it clears; "Keep a text copy of every battle" says it runs behind other pages |
| Test bench | "Test to fly" and "Show the results of" (choice chips) are named apart; the setup used is shown with `prepSummaries` and "Prepare this aircraft" (`goStep`); "Create mission" (`action.generate`) like everywhere, with Launch's no-game reason line |
| Narrow windows | no width of its own: the two-column layouts become one column at the foundation's 1100 px content breakpoint |
| Cockpit window | reachable from Flight data's head and from My overlay > HUD; its mode is a labelled two-option switch Instruments / HUD |
| macOS | one tab (Chat and log) and a one-line note naming the three missing pages |

---

## 1. The place

### 1.1 Tab row

```
 WTFTD  | Test drive | My library | [In battle] | My game | Mods |   Search a vehicle (Ctrl K)   Open War Thunder  Game data v2.x  ...
 ---------------------------------------------------------------------------------------------------------------------------
  My overlay   Flight data   Chat and log   Test bench
  ==========
```

| order | page (`#view-<name>`) | EN | FR | key | platform | count |
|---|---|---|---|---|---|---|
| 1 | `overlay` | My overlay | Mon overlay | `nav.overlay` (unchanged) | Windows, Linux | - |
| 2 | `flight` | Flight data | Données de vol | `nav.flight` (unchanged) | Windows, Linux | - |
| 3 | `battle` | Chat and log | Chat et journal | `nav.battle` (text changes from "Battle"/"Bataille") | all | - |
| 4 | `bench` | Test bench | Banc d'essai | `nav.bench` (unchanged) | Windows, Linux | - |

- Order: what you set before a battle and see during it (My overlay), what you read after a flight (Flight data), what you read during any battle, tanks and ships too (Chat and log), the guided test (Test bench). Same as today minus My battles, which goes to My game > My battles (foundation 2.3).
- Default tab: the first visible tab, then the last one used in this session (`S.menuPage.ingame`, memory only, as today).
- No count on these tabs: nothing here is a list the user saved.
- Place id `ingame` (`data-place="ingame"`, `place.ingame` "In battle" / "En partie", `PLACES.ingame`; foundation 1.2, review issue 18): `battle` stays the Chat and log page name only, so `S.menuPage.ingame`, `PLACES.ingame` and `showView('battle')` never name the same thing. The HUD view switch of My overlay, which also used `data-place`, is renamed (11.2).

### 1.2 macOS

```
  Chat and log
  ============
  Chat and log                                                              (o) Game not running
  The game's chat and battle log, live. WTFTD only reads them, nothing is sent anywhere.
  My overlay, Flight data and Test bench need Windows or Linux.
```

The note is `#btMacNote` (`battle.macNote`, foundation 5.4), a muted line under the Chat and log page head, shown when `!S.status.alarms && !S.status.flight`. Today the menu shrinks with no word.

### 1.3 Narrow windows

The top bar, the sub-bar and their rules are the shell's (foundation 3.6); this place adds no width of its own.

| width | what changes here |
|---|---|
| <= 1100 px (foundation content breakpoint) | every two-column layout becomes one column: My overlay's preview and readable text (`.ov-top`, the readable text goes under the preview; no rule today), Chat and log's two panes (`.bt-grid`, today at 1000 px, with `.bt-log` 320 px high), the Test bench's two cards (`.bn-grid`, today at 860 px) |
| <= 760 px | the page heads' buttons wrap under the title; the toolbars (`.fl-bar`) and the overlay bar already wrap; My overlay's section `.seg` scrolls sideways if its five labels don't fit |

The `.ov-line` rule at 1250 px stays as it is: it compacts the fields inside one line's row, it is not a page layout.

---

## 2. My overlay

### 2.1 What is wrong today, in one paragraph

The page has seven equal tabs, and the two things a new user looks for are hidden: the alarms are not in the "Sounds" tab but inside each line of "Lines", and four switches decide what shows in game in four places with nothing saying which one wins. Keys, timing, volume and the Display switches silently belong to the overlay being edited, while the master switch and the sound output are global. Keys are split between Behaviour and HUD. The new layout keeps every control and every id, and only moves them inside `#view-overlay` so the page reads in the order a user thinks: is it on, which overlay, what shows, what the lines say and when they beep, how it looks, the HUD, the minimap.

### 2.2 Page layout

```
 My overlay                                                                          
 Text, HUD, minimap and alarms over the game, from your own vehicle's data. Changes apply at once.
 > How it works

 +-- On/off strip (.ov-bar) ----------------------------------------------------------------------+
 | [on ] Overlay and alarms in game   [Every overlay]                                               |
 |       On: the overlay chosen for your vehicle shows and beeps while you play.                   |
 +-------------------------------------------------------------------------------------------------+
 (Linux only, when needed) Wayland session: the overlay goes through XWayland ...   (#ovNote)

 +-- Overlay bar (.ov-profiles) -------------------------------------------------------------------+
 | Overlay for [All aircraft      v]  [Reset] [Delete]                                             |
 | Create an overlay for [A type or an aircraft....] [Create]                                      |
 | Flying Bf 109 F-4: using "All fighters"                                                         |
 | An aircraft uses its own overlay, else its type's, else All aircraft; ground vehicles and       |
 | ships use only theirs. A new overlay starts as a copy of this one. Every setting of this page   |
 | belongs to the overlay chosen here, keys included, except the two marked Every overlay.         |
 +-------------------------------------------------------------------------------------------------+

 +-- Preview -------------------------------------------------------------+ +-- Readable text ---+
 |  your screen to scale: HUD outline or your screenshot, text blocks,     | | IAS   440 km/h    |
 |  fighter HUD sample, minimap sample; drag to move, corner grip to size  | | ALT   4385 m      |
 +-------------------------------------------------------------------------+ +-------------------+
 Your screen, to scale: drag the text to place it. Sample values here; in flight you get the real ones.
 [Use a screenshot of the game] [Remove the screenshot]  Take a screenshot in flight and pick it here, or paste it with Ctrl+V ...
 [   ] Show it on my screen now     Sample values, without the game. It turns off when you leave My overlay.

 [ Display and keys | Lines and alarms | Text and blocks | HUD | Minimap ]      (.seg #ovTabs, left-aligned, not full width)

 ... the section ...
```

Primary action: none as a button (every change saves itself, `ovSave`). The page's first control is the master switch, which is what decides whether anything happens in game.

The section switch sits under the preview, not right under the page head: the on/off strip, the overlay bar and the preview belong to all five sections (deviation 1, section 12).

Page head and top controls:

| control | where | id / hook | EN | FR | change |
|---|---|---|---|---|---|
| Title | head | `ov.title` | My overlay | Mon overlay | unchanged |
| Purpose | head | `ov.hint` | Text, HUD, minimap and alarms over the game, from your own vehicle's data. Changes apply at once. | Texte, HUD, minimap et alarmes par-dessus le jeu, à partir des données de votre véhicule. Tout s'applique aussitôt. | text shortened to one line |
| How it works (fold) | under head | `<details class="help">`, summary `settings.howto` (shared) + body `ov.how` | How it works / The overlay is a click-through window over the game, and the alarms beep near your aircraft's limits. WTFTD only reads the game's local data on this computer and adds nothing to the game. Each overlay (All aircraft, a type, an aircraft) keeps its own lines, look, HUD, minimap, volume and keys. | Comment ça marche / L'overlay est une fenêtre sur le jeu que les clics traversent, et les alarmes bipent près des limites de votre avion. WTFTD lit seulement les données locales du jeu sur cet ordinateur et n'ajoute rien au jeu. Chaque overlay (Tous les avions, un type, un avion) garde ses lignes, son apparence, son HUD, sa minimap, son volume et ses touches. | new; holds what the old hint said |
| Master switch | On/off strip | `#ovEnabled` | Overlay and alarms in game | Overlay et alarmes en jeu | `ov.enable` text changes (was "Turn on the overlay and alarms": a switch label names the thing, the switch shows its state) |
| Global chip | beside it | `.chip.dim`, `ov.global` | Every overlay | Tous les overlays | new |
| State line | under it | `#ovEnabledHint`, `ov.enabledOn` / `ov.enabledOff` | On: the overlay chosen for your vehicle shows and beeps while you play. / Off: nothing shows and nothing beeps in game. | Activé : l'overlay choisi pour votre véhicule s'affiche et bipe pendant que vous jouez. / Désactivé : rien ne s'affiche et rien ne bipe en jeu. | new |
| Linux note | under the strip | `#ovNote` | (unchanged texts `ov.note.*`) | | kept |
| Overlay for | overlay bar | `#ovProfile` | Overlay for | Overlay pour | kept |
| Reset | overlay bar | `#ovReset` (moved from the page head), label `action.reset`, tooltip `ov.reset` | Reset / tooltip: Reset this overlay | Réinitialiser / Réinitialiser cet overlay | shared verb (foundation 5.1: Reset of an overlay profile); `ov.reset` text changes (was "Back to default") and becomes the tooltip; moved because it resets only the overlay chosen in the select next to it; Undo toast as today (2.9) |
| Delete | overlay bar | `#ovProfileDelete`, label `action.delete`, tooltip `ov.profileDelete` | Delete / tooltip: Delete this overlay | Supprimer / Supprimer cet overlay | icon-only trash becomes `.btn.btn-danger.btn-sm` with icon and word; tooltip key and text unchanged; hidden on All aircraft as today; Undo toast (2.9) |
| Create an overlay for | overlay bar | label `ov.profileNewLabel`, input `#ovNewProfile` (datalist `#ovNewList`), button `#ovProfileAdd` | Create an overlay for / placeholder: A type or an aircraft / button: Create | Créer un overlay pour / Un type ou un avion / Créer | new label; `ov.profileNew` and `ov.profileAdd` texts change ("Add" was not the verb for making a new thing) |
| Name not in the list | under the field | `.field.err` message, `ov.noSuch` | Pick an aircraft or a type from the list | Choisissez un avion ou un type dans la liste | was a toast; now under the field |
| Flying now | overlay bar | `#ovActive`, `ov.active` | Flying {aircraft}: using "{profile}" | (unchanged) | kept |
| Which overlay is used | overlay bar | `.ov-profile-hint`, `ov.profileHint` | An aircraft uses its own overlay, else its type's, else All aircraft; ground vehicles and ships use only theirs. A new overlay starts as a copy of this one. Every setting of this page belongs to the overlay chosen here, keys included, except the two marked Every overlay. | Un avion utilise son propre overlay, sinon celui de son type, sinon Tous les avions ; véhicules au sol et navires n'utilisent que le leur. Un nouvel overlay part d'une copie de celui-ci. Chaque réglage de cette page appartient à l'overlay choisi ici, touches comprises, sauf les deux marqués Tous les overlays. | text changes (no position word: foundation 3.4): adds the ground/ship rule (checked in `alarms.py:1806-1812`: a tank uses only `type:tank`, else nothing) and the per-overlay rule |
| Preview, zoom, grips, drag | preview | `#ovScreen`, `#ovZoom`, `#ovMapHit`, `.ov-grip` | | | kept |
| Screenshot | under preview | `#ovBgFile`, `#ovBgRemove`, `ov.bgPick`, `ov.bgRemove`, `ov.bgHint` | | | kept |
| Show it on my screen now | under preview | `#ovOnScreen` (moved from the On/off strip) + `ov.onScreenHint` | Show it on my screen now / Sample values, without the game. It turns off when you leave My overlay. | L'afficher sur mon écran maintenant / Valeurs d'exemple, sans le jeu. Il s'éteint quand vous quittez Mon overlay. | `ov.onScreen` text changes (the "(sample values)" goes to the help); moved next to what it previews |
| Section switch | under preview | `#ovTabs` `.seg`, buttons `data-tab` | Display and keys / Lines and alarms / Text and blocks / HUD / Minimap | Affichage et touches / Lignes et alarmes / Texte et blocs / HUD / Minimap | 5 options (section 12) |

### 2.3 Section: Display and keys (`data-tab="display"`, new panel)

```
 +-- What shows in game ------------------------------------------- this overlay: All aircraft ---+
 | (shown only when the master switch is off)                                                       |
 | ! Overlay and alarms in game is off: nothing here shows in game.            [Turn it on]         |
 |                                                                                                  |
 | [on ] Draw the overlay over the game                                                             |
 |       Off: no text, HUD or minimap; the alarms still beep.                                       |
 |     Text            Lines: 6 · Blocks: 2                                         [Change]        |
 |     Fighter HUD     On jets and helicopters                                      [Change]        |
 |     Minimap         Never                                                        [Change]        |
 |     Alarms          4                                                            [Change]        |
 |                                                                                                  |
 | [   ] Keep the overlay once shot down or crashed (the beeps always stop)                         |
 | [   ] Hide the overlay while the aircraft is unknown                                             |
 +--------------------------------------------------------------------------------------------------+
 +-- Keys in game ----------------------------------------------------------------------------------+
 | These keys work while this overlay is in use, with the game in front.                            |
 | Show or hide the overlay                  [ Ctrl+F12                    ]                         |
 | Hold to hide the overlay                  [ Click, then press a key     ]                         |
 | Hold to see the aircraft's sheet          [ ...                         ]                         |
 | Next overlay, until the next spawn        [ ...                         ]                         |
 | HUD: cockpit or outside view              [ ...                         ]                         |
 | Mute or unmute the alarms                 [ ...                         ]                         |
 | Start or stop recording (Flight data)     [ ...                         ]                         |
 | Click a field, then press a key (Ctrl, Shift and Alt work), mouse button 3, 4 or 5, or a         |
 | joystick button. Backspace or Delete removes the key, Esc leaves it.                             |
 +--------------------------------------------------------------------------------------------------+
 > Reading the game                                       every 100 ms · curves every 1000 ms   v
```

What shows in game: one card that reads as a chain. The rows Text, Fighter HUD, Minimap and Alarms are **read-only summaries** of controls that stay in their own sections (one control per setting, no duplicate to fall out of sync). Each "Change" button (`data-ovgo="lines|hud|map"`, shared `action.change` "Change" / "Changer", foundation 5.1) switches the section and focuses that control (`#ovHudMode`, `#ovMapMode`, the first `.ov-tpl`). When "Draw the overlay over the game" is off, the four rows dim (opacity .5) and their value ends with "(not drawn)" / "(non dessiné)" (`ov.notDrawn`). On a `type:tank` or `type:ship` overlay, Fighter HUD and Minimap read "Aircraft only: not shown on ground vehicles and ships" / "Avions seulement : pas sur les véhicules au sol ni les navires" (`ov.airOnly`, the server never draws them there: `alarms.py:1811`).

| control | id / hook | EN | FR | change |
|---|---|---|---|---|
| Card title | `ov.showCard` | What shows in game | Ce qui s'affiche en jeu | new |
| Whose | card head right, `ov.thisOverlay` | this overlay: {name} | cet overlay : {name} | new |
| Master off warning | `#ovGameState` (rendered) `ov.offWarn` + button `data-ovgo="enable"` `ov.turnOn` | Overlay and alarms in game is off: nothing here shows in game. / Turn it on | Overlay et alarmes en jeu est désactivé : rien de tout ceci ne s'affiche en jeu. / L'activer | new; the button checks `#ovEnabled` and fires its change |
| Draw the overlay | `data-ov="show"` (moved from Behaviour > Display) | Draw the overlay over the game | Dessiner l'overlay sur le jeu | `ov.show` text changes (was "Show the window in flight (off: beeps only)") |
| its help | `ov.showHint` | Off: no text, HUD or minimap; the alarms still beep. | Désactivé : ni texte, ni HUD, ni minimap ; les alarmes bipent toujours. | new; worded without the alarm glow: the code keeps the glow with it off (`alarms.py:2084` ignores `show`), today's behaviour is kept and the glow is an item of `docs/ingame-checklist.md` (13, Q5) |
| Text row | `#ovShows` (rendered), `ov.row.text` + `ov.sum.text` | Text / Lines: {lines} · Blocks: {blocks} | Texte / Lignes : {lines} · Blocs : {blocks} | new |
| Fighter HUD row | `ov.hudCard` + `ov.hudMode.*` | Fighter HUD / Never, On jets and helicopters, Always | HUD de chasseur / Jamais, Sur les jets et les hélicoptères, Toujours | new row, existing words |
| Minimap row | `ov.mapCard` + `ov.mapMode.*` | Minimap / Never, In flight | Minimap / Jamais, En vol | new row, existing words |
| Alarms row | `ov.lineAlarms` + count | Alarms / {n} | Alarmes / {n} | new row |
| Keep after a crash | `data-ov="showWreck"` | (unchanged) | | moved from Behaviour > Display |
| Hide when unknown | `data-ov="hideUnknown"` | (unchanged) | | moved from Behaviour > Display |
| Keys card | `ov.keys` | Keys in game | Touches en jeu | text changes (was "Keys") |
| its help | `ov.keysHint` | These keys work while this overlay is in use, with the game in front. | Ces touches marchent quand cet overlay est utilisé, avec le jeu au premier plan. | new: says they are per overlay |
| Show / hide | `#ovHotkey` `data-ovkey="hotkey"` | Show or hide the overlay | Afficher ou masquer l'overlay | `ov.hotkey` text changes |
| Hold to hide | `#ovHoldKey` | Hold to hide the overlay | Maintenir pour masquer l'overlay | `ov.holdKey` text changes |
| Sheet | `#ovSheetKey` `data-ovkey="sheetKey"` | Hold to see the aircraft's sheet | Maintenir pour voir la fiche de l'avion | `ov.sheetKey` text changes (key kept: test_alarms) |
| Next overlay | `#ovProfileKey` | Next overlay, until the next spawn | Overlay suivant, jusqu'à la prochaine apparition | `ov.profileKey` text changes |
| HUD view | `#ovHudKey` `data-ovkey="hudKey"` (moved from HUD > Where) | HUD: cockpit or outside view | HUD : vue cockpit ou extérieure | `ov.hudKey` text changes |
| Mute | `#ovMuteKey` | Mute or unmute the alarms | Couper ou rétablir les alarmes | `ov.muteKey` text changes (it toggles) |
| Record | `#ovLogKey` | Start or stop recording (Flight data) | Démarrer ou arrêter l'enregistrement (Données de vol) | `ov.logKey` text changes: says it is the same recording as Flight data's Record |
| Field placeholder | `ov.hotkeyPh` | Click, then press a key | Cliquez, puis appuyez sur une touche | text shortened; the full rule is in the help |
| Keys help | `ov.hotkeyHint` (one line under the card, was under the first field only) | Click a field, then press a key (Ctrl, Shift and Alt work), mouse button 3, 4 or 5, or a joystick button. Backspace or Delete removes the key, Esc leaves it as it is. | Cliquez un champ, puis appuyez sur une touche (Ctrl, Shift et Alt marchent), le bouton 3, 4 ou 5 de la souris, ou un bouton de joystick. Retour arrière ou Suppr retire la touche, Échap la laisse telle quelle. | text changes; behaviour change (decided, 13, Q9): Esc cancels the capture and keeps the key, Backspace or Delete removes it, the "a key capture is running" step of the foundation's Escape order (2.6) |
| Focused key field | CSS `#view-overlay [data-ovkey]:focus` | | | accent border + `--accent-soft` fill, so "waiting for a key" is visible |
| Reading the game (fold) | `<details class="step">` with `ov.timing` + summary `ov.sum.timing` | Reading the game / every {poll} ms · curves every {log} ms | Lecture du jeu / toutes les {poll} ms · courbes toutes les {log} ms | `ov.timing` text changes (was "Timing"); folded by default (technical) |
| Read every | `#ovPollMs` + `ov.pollHint` | Read the game every, ms / Faster gives a smoother overlay and quicker alarms, and more work for the computer. 50 to 1000. | Lire le jeu toutes les, ms / Plus rapide : overlay plus fluide et alarmes plus vives, plus de travail pour l'ordinateur. De 50 à 1000. | help new |
| Curves every | `#ovLogMs` + `ov.logHint` | Curves and logs every, ms / Also sets Flight data's curves and the CSV recordings. 100 to 10000. | Courbes et journaux toutes les, ms / Règle aussi les courbes de Données de vol et les enregistrements CSV. De 100 à 10000. | help new: says it drives Flight data |

### 2.4 Section: Lines and alarms (`data-tab="lines"`)

```
 > Alarm sound                        Windows default · 80 % · game in front only                  v
     Sound output [Windows default      v]  [Every overlay]
     Volume, %    [80 ]
     [on ] Beep only when the game is in front
     [   ] No beeps with the engines stopped
 Each line is text with values between braces, and its alarms sit under it.
 > How to write a line

 +-- line ----------------------------------------------------------------------------------------+
 | ^ v  [IAS {ias} / {vne} km/h                   ] [{ } Insert a value]  When [Always   v]           |
 |      Block [1 v]  Size, px [  ]  Colour [#] [Reset]                                    (trash)     |
 |      Show its value as  (o) Value ( ) % ( ) Gauge ( ) Value and % ( ) Value and gauge             |
 |      Weapons carried, kg [0   ]  The game doesn't send the weapons' mass: ...                      |
 |      Alarms                                                                                         |
 |       (*) Airframe  red 93 % · beep 93 % · continuous 100 %   [Listen] [Simulate] [Edit] (trash)    |
 |      Add an alarm [(choose one) v]                                                                  |
 |      > Line options                                    hides N/A · right-aligned                   |
 +---------------------------------------------------------------------------------------------------+
 [Add a line]
 [   ] Show gear and flaps % even when retracted
```

| control | id / hook | EN | FR | change |
|---|---|---|---|---|
| Alarm sound (fold) | `<details class="step" id="ovAudio">` (never `id="ovAlarms"`: test_alarms forbids it), title `ov.sounds`, summary rendered | Alarm sound | Son des alarmes | `ov.sounds` text changes (was "Sounds"); this is the old Sounds tab |
| its summary | `ov.sum.focus`, `ov.sum.engine` | {device} · {volume} % · game in front only · not with engines stopped | {device} · {volume} % · jeu au premier plan seulement · pas moteurs arrêtés | new |
| Sound output | `#ovDevice` + "Every overlay" chip | Sound output (unchanged), options Windows default / System default | | moved into the fold; chip added (it is global: `api('settings', {audioDevice})`) |
| Volume | `data-ov="volume"` | Volume, % | Volume, % | moved |
| Game in front | `data-ov="soundFocus"` | (unchanged) | | moved |
| Engines stopped | `data-ov="soundEngine"` | (unchanged) | | moved |
| Sound file input | `#ovSoundFile` (hidden) | | | moved with the fold; it only has to stay inside `#view-overlay` |
| Intro line | `ov.linesIntro` | Each line is text with values between braces, and its alarms sit under it. | Chaque ligne est du texte avec des valeurs entre accolades, et ses alarmes sont dessous. | new |
| How to write a line (fold) | `<details class="help">`, summary `ov.linesHelp` + body `ov.linesHint` | How to write a line | Comment écrire une ligne | fold new; `ov.linesHint` text kept, now inside it; its own summary, not `settings.howto` (deviation 2, section 12) |
| Move up / down | `data-ovmove` | tooltips Move up / Move down | Monter / Descendre | the ▲▼ text glyphs become `i-chev` icons (foundation 4.4 case 4) |
| Line text | `.ov-tpl` `data-ol="text"` | | | kept (typing `{` still opens the picker) |
| Insert a value | `data-ovvals` | { } Insert a value | { } Insérer une valeur | `ov.pickValue` text changes (was "Value") |
| Value picker | `#ovVals` in the Lines panel | | | kept in place (positioned on its parent panel) |
| When | `data-ol="when"` | When: Always, Gear down, Flaps out, Airbrake out, During an alarm, During its alarm, While recording | Quand : Toujours, ... (option texts unchanged) | `ov.when` text changes (was "Shows", which collided with the block's "Shows") |
| Block | `data-ol="block"` | Block | Bloc | kept |
| Size | `data-ol="size"` | Size, px | Taille, px | `ov.lineSize` text changes: unit said |
| Colour + reset | `data-ol="color"`, `data-ovnocolor` | Colour / Reset | Couleur / Réinitialiser | the x icon becomes a ghost `btn-sm` "Reset" (`action.reset`), tooltip `ov.noColor` kept |
| Delete line | `data-ovdel` | tooltip `action.delete` Delete | Supprimer | icon kept (case 4); Undo toast added: `action.deleted` "Deleted: {name}" / "Supprimé : {name}", {name} = the line's text cut at 40 characters, or "Line {n}" / "Ligne {n}" (`ov.lineN`) when it is blank |
| Show its value as | `data-olshown` radios | Show its value as: Value, %, Gauge, Value and %, Value and gauge | Afficher sa valeur en : ... | `ov.showAs` text changes (was "Show"): says why it appears only on lines with a limit |
| Gauge fields | `data-olbar` | Blocks / Step, % | Blocs / Pas, % | `ov.barStep` text changes (unit notation) |
| Weapons carried | `data-ol="payload"` + visible help | Weapons carried, kg / (help, `ov.payloadHint` unchanged text, now a visible line instead of a tooltip) | Armement emporté, kg | `ov.payload` text changes |
| Alarms title | `ov.lineAlarms` | Alarms | Alarmes | kept |
| Alarm head | `.ov-rule-head` | dot, name, summary | | kept |
| Listen | `data-ovruletest` | Listen | Écouter | `ov.test` text changes (was "Test": "Test" and "Try" side by side said nothing) |
| Simulate / Stop | `data-ortrybtn` | Simulate / Stop | Simuler / Arrêter | `ov.try` text changes (key kept: test_alarms) |
| Edit / Close | `data-ortoggle` | Edit / Close | Modifier / Fermer | kept |
| Delete alarm | `data-ordel` | tooltip `action.delete` Delete | Supprimer | icon kept (case 4); the tooltip was `ov.removeAlarm` "Remove" (it destroys the alarm: foundation verb Delete), now left unused (test_alarms keeps it in the locales); Undo toast `action.deleted`, {name} = the alarm's name as its head shows it (Airframe, Gear, the value's name) |
| When it goes off | `ov.sec.trigger` group | Red from, % / Beeps from, % / After, ms / Beeps closing in / Continuous at, % / Gap, ms; on a value: Alert if, Red from, Continuous at | Rouge dès, % / Bip dès, % / Après, ms / Bips qui se rapprochent / Continu à, % / Écart, ms | unit notation "Label, unit" everywhere: `ov.redFrom`, `ov.beepFrom`, `ov.after`, `ov.fullAtPct`, `ov.gap` texts change |
| Sound | `ov.sec.sound` group | Sound [Beep v] [Choose a file…] Pitch, Hz / Length, ms / Repeat, ms | Hauteur, Hz / Durée, ms / Répéter, ms | `ov.pitch`, `ov.length`, `ov.repeat` texts change |
| Look | `ov.sec.look` group | Colour [#] [Reset] / Flashes: Name, Value, Unit / Cycle, ms / Glow / Glow size, % / Glow flashes | Couleur / Clignote / Cycle, ms / Halo / Halo, % / Halo clignotant | `data-orclear` becomes a "Reset" word button (`action.reset`); `ov.flashMs`, `ov.glowSize` texts change |
| Add an alarm | `data-oradd` select | Add an alarm: (choose one), Airframe, Gear, Flaps, G load, Angle of attack, On a value | Ajouter une alarme : (choisir), ... | first option `…` becomes `ov.addAlarmPick` "(choose one)" / "(choisir)" |
| Line options (fold) | `details.ov-more` | Line options + summary | Options de la ligne | `ov.more` text changes; summary new: "None" or "hides N/A", "own colours", "right-aligned", "only if {cond}" (`ov.sum.none`, `ov.sum.hideNA`, `ov.sum.colours`, `ov.sum.right`, `ov.sum.if`; FR "Aucune", "masque N/A", "couleurs propres", "alignée à droite", "seulement si {cond}") |
| options inside | `hideNA`, value/unit colours (+ Reset), alignment, Show only if (Add a condition, AND/OR) | | | kept |
| Add a line | `#ovAddLine` | Add a line | Ajouter une ligne | kept |
| Gear and flaps % | `data-ov="pctAlways"` (moved from Behaviour > Display) | Show gear and flaps % even when retracted | Afficher le % du train et des volets même rentrés | `ov.pctAlways` text changes; moved because it changes what lines show |

### 2.5 Section: Text and blocks (`data-tab="blocks"`)

```
 +-- Text of every block --------------------+  +-- Block 1 (main) ---------------------------+
 | Font [Consolas    ]                        |  | Left, px [75  ]  Top, px [79  ]             |
 | Text size, px [22 ]  Line spacing, px [4 ] |  | Title [            ]                        |
 | [   ] Bold   [   ] Italic                  |  | Shows [Its lines v]  Lines shown [ ]        |
 | Colours                                    |  | Size, % [100]  Columns [1]                  |
 | Text [#]  Alert [#]                        |  | [   ] Align as a table  Names [v] Values [v]|
 | Values [#] [Reset]  Units [#] [Reset]      |  | Frame, px [0]  Frame colour [#]             |
 | Outline, px [1]  Outline colour [#]        |  | [   ] Background  Colour [#]  Opacity [v]   |
 | Opacity, % [100]                           |  | [Add a line to this block]                  |
 | Also applies to the fighter HUD; the       |  +---------------------------------------------+
 | minimap has its own.                       |  +-- Block 2 ------------------ [Delete] -------+
 +--------------------------------------------+  | ...                                          |
 Put text in other places of the screen: drag a block on the preview, or choose a line's block in Lines and alarms.
 [Add a block]
```

| control | id / hook | EN | FR | change |
|---|---|---|---|---|
| Text card | `ov.textCard` | Text of every block | Texte de tous les blocs | text changes (was "Text"); the old Look tab's two cards in one, first in this section |
| Font, size, spacing, bold, italic | `#ovFont` (+`#ovFonts`), `#ovSize`, `#ovSpacing`, `data-ov="bold|italic"` | Font / Text size, px / Line spacing, px / Bold / Italic | Police / Taille du texte, px / Interligne, px / Gras / Italique | `ov.textSize` text changes (was "Text size (px)") |
| Colours | `ov.colors` sub-title; `#ovColor`, `#ovAlert`, `#ovValueColor` + `data-ovclear`, `#ovUnitColor` + `data-ovclear`, `#ovOutline`, `#ovOutlineColor` | Text / Alert / Values / Units / Reset / Outline, px / Outline colour | Texte / Alerte / Valeurs / Unités / Réinitialiser / Contour, px / Couleur du contour | x icons become "Reset" word buttons (`action.reset`) |
| Opacity | `#ovOpacity` + `ov.opacityHint` | Opacity, % / Also applies to the fighter HUD; the minimap has its own. | Opacité, % / S'applique aussi au HUD de chasseur ; la minimap a la sienne. | `ov.opacity` text changes; help new |
| Section hint | `ov.blocksHint` | Put text in other places of the screen: drag a block on the preview, or choose a line's block in Lines and alarms. | Mettez du texte ailleurs sur l'écran : déplacez un bloc sur l'aperçu, ou choisissez le bloc d'une ligne dans Lignes et alarmes. | text changes (named "the Lines tab") |
| Block title | rendered `ov.blockN`, block 1 `ov.blockMain` | Block {n} / Block 1 (main) | Bloc {n} / Bloc 1 (principal) | `ov.blockMain` new |
| Left / Top | `data-ob="x|y"` | Left, px / Top, px | Gauche, px / Haut, px | the hard-coded "X" / "Y" become `ov.mapX` / `ov.mapY` (same words as the minimap) |
| Title, Shows, Lines shown, Size, Columns, table, Names, Values, Frame, Background | `data-ob=...` | (unchanged texts) | | kept |
| Add a line here | `data-obline` | Add a line to this block | Ajouter une ligne à ce bloc | new key `ov.addLineHere` (it switches to Lines and alarms, as today) |
| Delete block | `data-obdel` | Delete | Supprimer | `action.delete`; icon-only trash becomes `.btn-sm.btn-danger` with its word (a card-level action, not a dense row); Undo toast `action.deleted` with {name} = "Block {n}" (`ov.blockN`) and the sub "Its lines went to block 1." / "Ses lignes sont allées au bloc 1." (`ov.blockMoved`) |
| Add a block | `#ovAddBlock` | Add a block | Ajouter un bloc | kept, hidden at 3 extra blocks |

### 2.6 Section: HUD (`data-tab="hud"`)

```
 +-- Fighter HUD ---------------------+ +-- Where ---------------------------------------+ +-- What it shows ---+
 | A fighter's head-up display ...    | | In game, a key switches the HUD between these  | | [on] Heading       |
 | Show it   [On jets and helic. v]   | | two places: WTFTD can't see which view you're  | | [on] Pitch ladder  |
 | Style     [By nation         v]    | | in.  Key in game: Ctrl+H        [Set the key]  | | [on] Flight path   |
 | Units     [The style's       v]    | | Place shown here [Cockpit view | Outside view] | | [on] Speed         |
 | HUD language [The style's    v]    | | Right of centre, px [0] Below centre, px [0]   | | [on] Altitude      |
 | Colour [#]                         | | Size, % [60]                                   | | [on] Throttle, fuel|
 +------------------------------------+ +------------------------------------------------+ +--------------------+
 The cockpit window can show this HUD too: it uses the style and colour of the overlay in use, even when Show it is Never.  [Open the cockpit window]
```

| control | id / hook | EN | FR | change |
|---|---|---|---|---|
| Fighter HUD card | `ov.hudCard`, `ov.hudHint` | (unchanged) | ... dessiné avec les valeurs de votre propre avion ... | FR "ton" becomes "votre" (foundation: "vous" everywhere) |
| Show it, Style, Units, HUD language, Colour | `#ovHudMode`, `#ovHudStyle`, `#ovHudUnits`, `#ovHudLang`, `#ovHudColor` | (unchanged) | | kept |
| Where card | `ov.hudPlaces` | Where | Où | kept |
| Key line | `ov.hudKeyHint` + rendered `ov.hudKeyNow` / `ov.hudKeyNone` + button `data-ovgo="hudKey"` `ov.hudKeySet` | In game, a key switches the HUD between these two places: WTFTD can't see which view you're in. / Key in game: {key} / No key yet / Set the key | En jeu, une touche fait passer le HUD d'une place à l'autre : WTFTD ne peut pas voir dans quelle vue vous êtes. / Touche en jeu : {key} / Pas encore de touche / Régler la touche | `ov.hudKeyHint` text changes (FR "tu" too); the key field itself moved to Keys in game |
| Place shown here | label `ov.hudEditing` + `#ovHudPlace` buttons (attribute `data-place` renamed `data-hud`, 11.2) | Place shown here: Cockpit view / Outside view | Place affichée ici : Vue cockpit / Vue extérieure | label new: says it picks what you edit and preview, it is not a setting |
| Position | `#ovHudCockpitX/Y`, `#ovHudOutsideX/Y` | Right of centre, px / Below centre, px | À droite du centre, px / Sous le centre, px | `ov.hudX`, `ov.hudY` texts change (they are offsets from the screen centre: `hud.py:368`) |
| Size | `...Scale` | Size, % | Taille, % | kept |
| What it shows | `data-ov="hud*"` | (unchanged) | | kept |
| Cockpit line | `ov.cockpitHint` + button `data-ovgo="cockpit"` (`fl.cockpit`) | The cockpit window can show this HUD too: it uses the style and colour of the overlay in use, even when Show it is Never. / Open the cockpit window | La fenêtre cockpit peut aussi montrer ce HUD : elle prend le style et la couleur de l'overlay utilisé, même quand L'afficher est sur Jamais. / Ouvrir la fenêtre cockpit | new: second entry to the cockpit window, and says the rule that surprised users |

### 2.7 Section: Minimap (`data-tab="map"`)

Layout and controls kept as they are (Minimap card: hint, Show it, Zoom, Opacity, %, Map darker, %, Shape, Up, Your trail, Allied aircraft, Allied AI units + hint, Size of the marks; Where card: Left, px, Top, px, Size, px). Only FR texts change to "vous": `ov.mapHint` ("votre avion", "votre aérodrome"), `ov.mapTrail` "Votre trace", `ov.mapUp.heading` "Votre nez".

### 2.8 Empty states and errors

| case | what shows |
|---|---|
| Overlay with no line | in `#ovLines`: `.empty` "No line yet: this overlay shows no text." / "Pas encore de ligne : cet overlay n'affiche aucun texte." (`ov.noLines`) + [Add a line] (same handler as `#ovAddLine`) |
| Master switch off | the warning row of "What shows in game" with [Turn it on]; the On/off strip line says Off |
| Game not flying | `#ovActive` empty (as today) |
| Linux without X, Wayland, no compositor | `#ovNote` (as today) |
| Profile name not in the list | `.field.err` under the field (`ov.noSuch`) |
| Sound file unreadable | toast `ov.soundBad` (as today) |
| Save failed | `toastErr` (as today, `ovFlush`) |
| macOS | page hidden, note on Chat and log |

### 2.9 Deletes and Undo (foundation 4.15)

Every overlay delete is a part of the saved overlay, which WTFTD can write back whole (`api('overlay', {cfg, profile})`, the call Reset's Undo already makes), so it deletes at once with a 10 s Undo (no arming). One helper, used by line delete, alarm delete, block delete, overlay delete and Reset:

```js
// the overlay as it was, put back by the toast's Undo
function ovUndoable(title, sub) {
  const before = JSON.parse(JSON.stringify(OV.cfg)), profile = OV.profile;
  return () => toast({ title, sub, ms: 10000, actions: [{ label: t('action.undo'), run: async () => { OV.profile = profile; ovRender(await api('overlay', { cfg: before, profile })); } }] });
}
```

Called before the change (`const done = ovUndoable(t('action.deleted', { name }))`), then `done()` after the save. Titles: `action.deleted` "Deleted: {name}" for the four deletes ({name} as in 2.4 and 2.5; the overlay's name for an overlay, which replaces `ov.profileDeleted`), `ov.resetDone` "Overlay reset: {name}" for Reset. The button is `action.undo` "Undo" / "Restaurer" (replaces `ov.undo`). Limit, written in the code as a `shortcut:` comment: Undo puts back the whole overlay, so an edit made in the 10 s between the delete and Undo is undone too (today's Reset and overlay delete already behave so).

---

## 3. Flight data

```
 Flight data                                     [Open the cockpit window] [Open the logs folder] [ Record ]
 Curves of what the game reports while you fly, and recordings to CSV files that open in Excel.
 > How it works

 Curves of [Live                     v]  [1 min | 5 min | 30 min | All]            [Save as a picture]   Waiting for a flight
     (a saved log:)  [Export for Tacview] [Delete]

 +-- Flying now: Bf 109 F-4   [Open in Test drive] -------------------------------------------------+
 | Breaking limits: max speed, max Mach, gear, engines, fuel capacity, empty mass, flaps, sweep       |
 +----------------------------------------------------------------------------------------------------+
 (a saved log:) Flight report: flight time, top IAS, top Mach, ...

 +-- chart ------------------------------------------------------------------------------------------+
 | IAS      ~~~~~~~~~~~~~~~~~~~~~~~~~~                                                    440 km/h     |
 | ALT      ________/~~~~~~~~~~~~~~~~                                                     4385 m       |
 +---------------------------------------------------------------------------------------------------+
 Values on the chart
 View [(no view)  v] [Delete]          [Name of a new view    ] [Save this view]
 Views are kept in this app's browser data.
 Speed  [IAS] [TAS] [Mach] ...   Flight [Altitude] [G] ...   Engine and fuel [Fuel] ...
```

Primary action: **Record** (it is what the page is for beyond watching), `.btn-primary`. While recording it reads "Stop recording" in `.btn-danger` (red text and border) with a pulsing `--danger` dot before the word (foundation 4.4, review issue 23: `.btn-danger-solid` is kept for destruction only), and the state text says "Recording: {file}".

| control | id / hook | EN | FR | change |
|---|---|---|---|---|
| Title | `fl.title` | Flight data | Données de vol | kept |
| Purpose | `fl.hint` | Curves of what the game reports while you fly, and recordings to CSV files that open in Excel. | Les courbes de ce que le jeu indique en vol, et des enregistrements en fichiers CSV qui s'ouvrent dans Excel. | text shortened |
| How it works | `<details class="help">`, summary `settings.howto` (shared) + body `fl.how` | Live curves build up while this page is open. A recording keeps going from flight to flight until you stop it, and the Record key of My overlay starts and stops it too. Pick the values under the chart. | Les courbes en direct se construisent tant que cette page est ouverte. Un enregistrement continue d'un vol à l'autre jusqu'à ce que vous l'arrêtiez, et la touche d'enregistrement de Mon overlay le démarre et l'arrête aussi. Choisissez les valeurs sous le graphique. | new: the three facts the old hint and the empty state hid |
| Open the cockpit window | `#flCockpit` (moved from the toolbar to the head) | Open the cockpit window | Ouvrir la fenêtre cockpit | `fl.cockpit` text changes (was "Cockpit window"); gate kept (`S.status.alarms`) |
| Open the logs folder | `#flFolder` | Open the logs folder | Ouvrir le dossier des logs | kept |
| Record / Stop | `#flRecord`, `#flRecordLabel` | Record / Stop recording | Enregistrer / Arrêter l'enregistrement | `.btn-primary` when idle; `.btn-danger` with a pulsing dot when recording (today a plain button turning `.btn-danger`, no dot) |
| Curves of | label `fl.source` + `#flSource` | Curves of: Live, {log} · {n} KB | Courbes de : Direct, ... | visible label new (today `aria-label="Log"`, English only) |
| Span | `#flSpan` | 1 min / 5 min / 30 min / All | 1 min / 5 min / 30 min / Tout | the hard-coded "1 min" texts go through `fl.minutes` "{n} min" |
| Export for Tacview | `#flAcmi` | (unchanged) | | kept (log only) |
| Delete (the saved log) | `#flDelete` | Delete / Click again to delete | Supprimer / Cliquez encore pour supprimer | shared `action.delete` / `action.armDelete`; icon-only becomes `.btn-sm.btn-danger` with its word (it sits after the log's select and Export for Tacview, shown only for a saved log); arms on the first click through `armed('fllog:' + name)` (foundation 4.15: a file WTFTD can't put back) |
| Save as a picture | `#flShot` | (unchanged) | | kept |
| State | `#flState` | Recording: {file} / In flight / Waiting for a flight | | kept |
| Flying now, Open in Test drive | `#flSheet`, `data-flopen` | Open in Test drive | Ouvrir dans Test drive | label `action.openInDrive` (was `fl.open` "Open this vehicle": the click leaves In battle for Test drive > Vehicle's preview, foundation 2.5, review issue 26) |
| Flight report | `#flReport` | (unchanged) | | kept |
| Chart, empty | `#flCanvas`, `#flEmpty`, `fl.empty` | Nothing to show yet: fly, and the curves start while this page is open. | Rien à afficher pour l'instant : volez, et les courbes démarrent tant que cette page est ouverte. | text changes ("this tab") |
| Values title | `fl.values` | Values on the chart | Valeurs du graphique | new heading over views and chips |
| View | `#flView` | View: (no view), names | Vue : (aucune vue), ... | the long-dash empty option becomes `fl.viewNone` |
| Delete (the saved view) | `#flViewDelete` | Delete | Supprimer | shared `action.delete`; icon-only becomes a `.btn-sm.btn-danger` word button beside the view's select; deletes at once with the Undo toast `action.deleted` "Deleted: {name}" (the view's name), 10 s |
| Name field | `#flViewName` | Name of a new view | Nom d'une nouvelle vue | `fl.viewNew` text changes |
| Save | `#flViewSave` | Save this view / Save changes | Enregistrer cette vue / Enregistrer les changements | label follows the case: name typed = "Save this view" (new); name empty and a view chosen = "Save changes" (`action.saveChanges`, overwrites it, now said); both empty = disabled. Fixes the silent overwrite |
| Views note | `fl.viewsHint` | Views are kept in this app's browser data. | Les vues sont gardées dans les données de navigateur de l'appli. | new |
| Value chips | `#flValues` | (unchanged) | | several-choice chips: `.chip.ov-chip.on` becomes `.chipbtn.active` (foundation 4.6), `aria-pressed` kept; the group titles stay |

Empty states: no data yet (`fl.empty`, no button: only flying fixes it); no saved log (the select holds Live only); no view (`(no view)`). No no-game block: Flight data never needs War Thunder's folder (its values come from the game's local port, its logs live in WTFTD's `user/logs`).

---

## 4. Chat and log

```
 Chat and log                                                                         (o) Game connected
 The game's chat and battle log, live. WTFTD only reads them, nothing is sent anywhere.
 (macOS only) My overlay, Flight data and Test bench need Windows or Linux.

 [Filter by player or text   ]  Text size [----o----] 14 px   [on ] Keep a text copy of every battle   [Open the logs folder]      [Clear the page]
                                                              Saved in the logs folder, also while other pages are shown.
 +-- Chat -------------------------------------+ +-- Battle log -----------------------------------+
 | 12:03  [All]  Pilot1  gl hf                 | | 12:05  Pilot2 (Bf 109) shot down Pilot3 ...     |
 +---------------------------------------------+ +-------------------------------------------------+
```

Primary action: none (a page to read). The main control is the filter.

| control | id / hook | EN | FR | change |
|---|---|---|---|---|
| Title | `bt.title` | Chat and log | Chat et journal | text changes (was "Battle"), same as the tab |
| Purpose | `bt.hint` | (unchanged) | | kept |
| Connection | `#btState` as `.pill` with `.dot` (ok / muted) in the head, right | Game connected / Game not running | Jeu connecté / Jeu non lancé | moved from the toolbar to the head as a status pill (foundation 4.6: a state, not a button) |
| macOS note | `#btMacNote`, `battle.macNote` | My overlay, Flight data and Test bench need Windows or Linux. | Mon overlay, Données de vol et Banc d'essai demandent Windows ou Linux. | new (foundation 1.5) |
| Filter | `#btFilter` | Filter by player or text | Filtrer par joueur ou texte | `bt.filter` placeholder text changes |
| Text size | `#btSize` + `<output>` | Text size, {n} px | Taille du texte, {n} px | value shown (foundation 4.10) |
| Keep a copy | `#btSave` + `bt.saveHint` | Keep a text copy of every battle / Saved in the logs folder, also while other pages are shown. | Garder une copie texte de chaque bataille / Enregistrée dans le dossier des logs, même quand d'autres pages sont affichées. | `bt.save` text changes (was "Save to a text file"); help new |
| Open the logs folder | `#btFolder` (`fl.folder`) | Open the logs folder | Ouvrir le dossier des logs | kept; the help now says it is the same folder |
| Clear the page | `#btClear` (moved from the head to the toolbar, right) | Clear the page / tooltip: Empties both panes here; the saved text files stay. | Effacer la page / Vide les deux volets ici ; les fichiers texte enregistrés restent. | `bt.clear` text changes, `bt.clearHint` new; the trash icon goes (trash means Delete, foundation 4.4) |
| Panes | `#btChat`, `#btLog` | Chat / Battle log, "Nothing yet" | | kept |

---

## 5. Test bench

```
 Test bench
 Real numbers instead of the stat card: you fly a guided test, WTFTD keeps the valid stretches.
 > How it works

 +-- Test to fly ---------------------------+ +-- The aircraft ---------------------------------------+
 | (o) Top speed                            | | [search: Aircraft or helicopter                     ] |
 |     Level flight at full power, until ...| | Setup: Stock, no cheats      [Prepare this aircraft]  |
 | ( ) Climb                                | | Loadout [Default v]   Upgrades [Stock | Full]          |
 | ( ) Sustained turn                       | |   Custom pylons are set in Prepare: the mission uses   |
 | ( ) Acceleration                         | |   them. (when the select is disabled)                  |
 | ( ) Hard turn                            | | Fuel [-----o---] 50 % · ~420 kg                        |
 | ( ) Stall speed                          | | Altitude, m [1000]  Speed, km/h [ ]                    |
 +------------------------------------------+ | [Not comparable with stock] This aircraft's setup ...  |
                                              |                         [ (file) Create mission ]      |
                                              | Choose an aircraft first. (when disabled; the no-game  |
                                              | block instead when War Thunder isn't found)            |
                                              +--------------------------------------------------------+
 +-- In flight ------------------------------------------------------------------- [End the test] --+
 | Mission ready. In War Thunder: Single missions > User missions > Test bench: Bf 109 F-4, ...     |
 +---------------------------------------------------------------------------------------------------+
 Results
 Show the results of (Top speed) (Climb) (Sustained turn) (Acceleration) (Hard turn) (Stall speed)
 Aircraft [All aircraft v]
 legend ...  chart (or: This test has no chart: its results are in the table.)
 table: [x] Show on the chart | Vehicle | Measured | Stat card | Conditions | Date | [View in Flight data] [Delete]
```

Primary action: **Create mission**.

| control | id / hook | EN | FR | change |
|---|---|---|---|---|
| Title | `bn.title` | Test bench | Banc d'essai | kept |
| Purpose | `bn.hint` | Real numbers instead of the stat card: you fly a guided test, WTFTD keeps the valid stretches. | Des chiffres réels plutôt que la fiche : vous pilotez un test guidé, WTFTD garde les passages valides. | text shortened |
| How it works | `<details class="help">`, summary `settings.howto` (shared) + body `bn.how` | WTFTD reads the results from the game and sends nothing to it: you do the flying. Create the mission, fly it, and leave it when you are done: the valid stretches are kept, the others are listed with the reason. | WTFTD lit les résultats dans le jeu et ne lui envoie rien : c'est vous qui pilotez. Créez la mission, pilotez-la, et quittez-la quand vous avez fini : les passages valides sont gardés, les autres sont listés avec la raison. | new |
| Test to fly | `#bnTests` card title `bn.step.test` | Test to fly | Test à piloter | text changes (was "The test"): named apart from the results' choice |
| The aircraft | `bn.step.aircraft`, `#bnVehicle`, `#bnVehicles` | (unchanged) | | kept |
| Setup line | in `#bnSetup` (rendered), `bn.setup` + button `data-bnprep` `bn.prepare` | Setup: {summary} / Prepare this aircraft | Configuration : {summary} / Préparer cet appareil | new; {summary} = `prepSummaries(v, d, c)` (foundation 2.4, the only setup summary: it reads exactly as the step bar and Launch), with `c` the setup the mission uses (`S.cfgs.get(v.id) || defaultCfg(v, d)`, as `bnCreate` does); the button is `goStep('prepare', { vehicle: BN.vehicle })` (foundation 2.5: it makes it the Test drive vehicle, and `selectVehicle` may switch the map with its toast, as today; decided, 13, Q7) |
| Loadout | `#bnPreset` + `bn.pylonsHint` | Loadout / Custom pylons are set in Prepare: the mission uses them. | Armement / Des pylônes personnalisés sont réglés dans Préparer : la mission les utilise. | reason shown when disabled (today disabled with no word) |
| Upgrades, Fuel, test fields | `#bnUpg`, `#bnFuel`, `data-bnf` | (unchanged) | | kept |
| Not comparable | chip + `bn.alteredHint` | (unchanged) | | kept |
| Create mission | `#bnCreate` | Create mission | Créer la mission | shared `action.generate` (was `bn.create` "Create the mission", left unused: one key and one wording everywhere, foundation 5.1, 5.4); icon `play` becomes `file` (play means Open War Thunder) |
| Disabled reason | `#bnCreateWhy`, `bn.needAircraft` | Choose an aircraft first. | Choisissez d'abord un appareil. | new (foundation 4.4: a disabled primary shows its reason) |
| No game folder | `#bnCreateWhy` holds Launch's no-game reason line when `!S.status.gameFound` (a line beside the button, not the empty-state block: `game.notFound` + the `action.setGameDir` button with `data-open-settings="game"`, foundation 3.5); Create mission disabled | War Thunder wasn't found on this PC. / [Set War Thunder's folder] | War Thunder est introuvable sur ce PC. / [Indiquer le dossier de War Thunder] | same reason line as Launch (foundation 3.5): the bench writes a mission into the game's folder too; today the click ends on the server's English-only error "War Thunder folder not found. Set it in Settings." |
| Created toast | `toast.generated` + actions `action.launch`, `action.openFolder` | Mission created: {file} / Open War Thunder / Open the missions folder | | texts come from the foundation's renames; code unchanged |
| In flight card | `bn.step.fly`, `#bnLiveBody`, `#bnStop` | In flight / End the test | En vol / Terminer le test | kept |
| Mission ready | `bn.waiting` | Mission ready. In War Thunder: Single missions > User missions > {title} | Mission prête. Dans War Thunder : Missions solo > Missions utilisateur > {title} | text aligned on Launch's `drive.where` |
| Idle | `bn.idle` | Create the mission, then fly it: WTFTD records by itself and finds the valid stretches when you leave. The mission's description in the game says what to do. | Créez la mission, puis pilotez-la : WTFTD enregistre tout seul et trouve les passages valides quand vous quittez. La description de la mission dans le jeu dit quoi faire. | text changes ("above") |
| Results | `bn.results` | Results | Résultats | kept |
| Show the results of | label `bn.resultsOf` + `#bnView`, a row of 6 choice chips (`.ar-cats`, `.chipbtn`, single choice) | Show the results of: Top speed, Climb, ... (the `bn.t.*` names) | Afficher les résultats de : ... | the 6-button `.seg` becomes choice chips (foundation 4.6, 4.10: more than 5 options, one click to compare them as today); picking a test to fly still switches it (kept) |
| Aircraft filter | label `mb.vehicle` + `#bnOnly` | Aircraft: All aircraft | Appareil : Tous les appareils | visible label (today only a tooltip) |
| Chart, legend | `#bnChart`, `#bnCanvas`, `#bnLegend`, `#bnNoCurve` | | | kept |
| No chart | `#bnNoChart`, `bn.noChart` | This test has no chart: its results are in the table. | Ce test n'a pas de graphique : ses résultats sont dans le tableau. | new, for Acceleration, Hard turn, Stall speed |
| Table | `#bnTable` | | | kept |
| View in Flight data | `data-bnlog` | View in Flight data | Voir dans Données de vol | new key `bn.openLog` (was the bare page name `nav.flight`) |
| Delete run | `data-bndel` | Delete / Click again to delete | Supprimer / Cliquez encore pour supprimer | shared `action.delete` / `action.armDelete`; icon-only trash becomes `.btn-sm.btn-danger` with its word; arms on the first click through `armed('bnrun:' + id, { render: bnRenderResults })` (a run WTFTD can't put back; today it deletes at once) |
| Damaged file | toast `bn.damaged` | (unchanged) | | kept |

Entries from other places: the Measured box (`bnPanelHTML`) shows wherever the vehicle hero shows, Test drive > Vehicle's preview and the Prepare page's hero (decided, 13, Q8; review issue 11). Its button, labelled "Measure on the Test bench" / "Mesurer au banc d'essai" in both (`bn.measureIt`, today `nav.bench`), calls `bnFrom(v)`: the aircraft is filled in. `bnFrom` no longer calls `closeDrawer()` (the drawer is hidden on this page by `.drawer-away`, foundation 6.1), so coming back to Test drive finds the preview or the Prepare page as it was (same reason as the foundation's Weapon catalogue change).

---

## 6. Cockpit window

```
 +-- WTFTD - Cockpit (popup 960 x 560, always dark) ---------------------------------------------+
 | Bf 109 F-4                                                         [Instruments | HUD]        |
 |  ( IAS )  ( ALT )  ( VS )  ( G )                                                               |
 |  Mach 0.62 | AoA 4.1° | Heading 182° | Throttle 100 % | Fuel 64 | Range 420 km | ...           |
 +-----------------------------------------------------------------------------------------------+
```

| control | id / hook | EN | FR | change |
|---|---|---|---|---|
| Window title | `<title>` | WTFTD - Cockpit | | the long dash becomes "-"; it still doesn't start with the main window's prefix, so tray.py and xwindow.py keep ignoring it |
| Mode | `#mode` becomes a two-button switch `#modeInst` / `#modeHud` in a `.seg` (cockpit.html's own CSS) | Instruments / HUD | Instruments / HUD | new keys `ck.instruments`, `ck.hud`; today one button "HUD" (literal text, not translated) |
| Mode tooltip | `ck.mode` | The HUD uses the style and colour of My overlay's overlay in use. | Le HUD prend le style et la couleur de l'overlay utilisé dans Mon overlay. | text changes |
| Not flying | `#off`, `ck.off` | (unchanged) | | kept |
| App gone | `ck.gone` | (unchanged) | | kept |
| Missing value | `num()`, strip cells | - | | the long dash placeholder becomes "-" (`cockpit.js:9, 27, 54`) |

Entries: Flight data head (`#flCockpit`) and My overlay > HUD (`data-ovgo="cockpit"`). Both call one function `openCockpit()` (flight.js, the existing `window.open('cockpit.html', 'wtftd-cockpit', 'popup,width=960,height=560')`). Same window name, so a second click focuses the open window.

---

## 7. Windows/Linux gating

| what | gate (kept) | code | on macOS |
|---|---|---|---|
| My overlay tab | `S.status.alarms` | overlay.js:597 | hidden |
| Flight data tab | `S.status.flight` | flight.js:256 | hidden |
| Test bench tab | `S.status.flight` | bench.js:405 | hidden |
| Open the cockpit window (Flight data) | `S.status.alarms` | flight.js:257 | hidden with its page |
| Open the cockpit window (My overlay > HUD) | inside `#view-overlay` | - | hidden with its page |
| Measured box + "Measure on the Test bench" (Test drive preview and Prepare hero) | `S.status.flight` | bench.js:103 `bnPanelHTML` | absent |
| Joystick key capture | `S.status.alarms` (focus loop) | overlay.js:847 | - |
| Sound output default label | `S.status.platform === 'win32'` | overlay.js:434 | - |
| Linux overlay note | `S.status.overlayNote` | overlay.js:598 | - |
| Chat and log macOS note | `!S.status.alarms && !S.status.flight` | battle.js `bindBattle` (one new line) | shown |
| In battle default tab | first visible (`menuPages('ingame')`) | app.js | Chat and log |
| Settings > App window | `S.status.flight` | app.js (Settings, not this place) | hidden, unchanged |

The three gates select `$('[data-view="X"]')`, the first match in the DOM. Change each to `$('.subtab[data-view="X"]')` (three one-word edits): the gate then can't hit another element if one ever carries the same `data-view`, which was the inventory's coupling risk. Nothing in this place's new markup carries `data-view`: in-page links use `data-ovgo` and `data-bnprep`.

---

## 8. The inventory's confusing points, fixed one by one

| # | confusing point (inventory, In flight area) | fix | where |
|---|---|---|---|
| 1 | The alarms are not in "Sounds" but inside each line | Tab "Lines and alarms"; the Sounds tab is now its "Alarm sound" fold; intro line says alarms sit under each line | 2.4 |
| 2 | Four on/off switches, nothing says which wins | One chain: master (every overlay) > Draw the overlay (this overlay) > Text / HUD / Minimap / Alarms summary with Change (`action.change`); rows dim and say "(not drawn)" when a level above is off; master-off warning with Turn it on | 2.2, 2.3 |
| 3 | Keys, timing, volume and Display belong to the overlay edited; only device and master are global | Overlay bar: "Every setting of this page belongs to the overlay chosen here, keys included, except the two marked Every overlay"; "Every overlay" chip on the two global controls; Keys card: "These keys work while this overlay is in use" | 2.2, 2.3, 2.4 |
| 4 | Keys split between Behaviour and HUD | All seven in Keys in game; HUD > Where shows the key read-only with Set the key | 2.3, 2.6 |
| 5 | HUD "Cockpit view / Outside view" looks like a setting | Labelled "Place shown here"; the key line above says the game view is switched by a key | 2.6 |
| 6 | "Show it on my screen now" turns itself off when leaving | Moved next to the preview, help: "It turns off when you leave My overlay" (behaviour kept: a sample left on screen would be worse) | 2.2 |
| 7 | Look > Opacity also dims the HUD; the minimap has its own | Help under Opacity says both | 2.5 |
| 8 | Coordinates and sizes in mixed words and units (X/Y untranslated, Across/Down, Left/Top px; Size px or %) | Blocks and minimap: "Left, px" / "Top, px"; HUD: "Right of centre, px" / "Below centre, px"; every size and number says its unit as "Label, unit" | 2.4, 2.5, 2.6 |
| 9 | Icon-only or symbol-only controls (▲▼, trash, x, { } Value, cockpit HUD) | Words on: Reset and Delete (overlay), Delete (block), Delete (saved log), Delete (saved view), Delete (run), Reset (colours), Insert a value, Instruments / HUD, all with the shared keys; icons kept only for dense row actions (move, line and alarm delete), with tooltips (foundation 4.4 case 4) | 2-6 |
| 10 | Deletes inconsistent (some Undo, some nothing) | Overlay: 10 s Undo on line, alarm, block, overlay, Reset (`action.deleted`, `action.undo`); saved view: Undo; flight log and bench run: two-click arming with the foundation's `armed()` | 2.9, 3, 5 |
| 11 | Adding a profile needs the exact datalist text; ground and ship types in an "aircraft" list | Match ignores case and accents (`norm`, app.js:107); label "Create an overlay for: a type or an aircraft"; error under the field; profile hint says ground vehicles and ships use only theirs | 2.2 |
| 12 | Key fields: click then press is hidden; Esc deletes instead of cancelling; joystick only while focused | Visible help line for the whole card; Esc cancels, Backspace/Delete removes; focused field visibly waits | 2.3 |
| 13 | The value picker opens on "{", said only in a long hint | Button "{ } Insert a value"; intro line; the syntax moves to the "How to write a line" fold | 2.4 |
| 14 | "Weapons, kg" and the Show radios appear and vanish without a word | "Show its value as" (says it is about this line's value); "Weapons carried, kg" with its reason visible | 2.4 |
| 15 | "In flight" holds Battle and My battles; Test bench is a mission maker with its own toast; macOS shrinks silently | Place "In battle" (tanks and ships too, id `ingame`), My battles to My game, "Chat and log"; bench button, toast and live card use Launch's words and its no-game reason line; macOS note | 1, 5 |
| 16 | Flight data curves only while the page is open; recording runs across flights and from a key | "How it works" says all three; the Record key's label names Flight data | 3, 2.3 |
| 17 | "Save this view" with an empty name overwrites silently; views and settings only in the browser | Button reads "Save changes" when it overwrites, disabled when there is nothing to save; note "Views are kept in this app's browser data" | 3 |
| 18 | Cockpit window only from a small toolbar button; its HUD follows the overlay even when Never | Button in Flight data's head and in My overlay > HUD; the HUD line and the cockpit tooltip say the rule | 3, 2.6, 6 |
| 19 | Chat "Clear" only clears the page; saving polls in the background; folder label borrowed | "Clear the page" with its tooltip; "Keep a text copy of every battle" + "Saved in the logs folder, also while other pages are shown" | 4 |
| 20 | Bench: test picker and Results selector look like one thing; only 3 tests have a chart | "Test to fly" (choice rows) vs "Show the results of" (choice chips); "This test has no chart" line | 5 |
| 21 | Bench silently uses the vehicle panel's setup; Loadout disabled without a reason | Setup line with `prepSummaries` (reads as the step bar) and "Prepare this aircraft" (`goStep`); reason line under Loadout | 5 |
| 22 | Timing fields are technical and also drive Flight data | Folded "Reading the game" with a summary and two help lines | 2.3 |

---

## 9. Labels

All new and changed texts go into `web/locales/en.json` and the 10 other locales with the same `{placeholders}` and no long dash. EN and FR are given in the tables above; this is the key list.

Shared keys this place uses, from foundation 5.4, never redefined here: `settings.howto` (every "How it works" fold), `action.change`, `action.reset`, `action.delete`, `action.armDelete`, `action.deleted`, `action.undo`, `action.saveChanges`, `action.generate`, `action.launch`, `action.openFolder`, `action.openInDrive`, and through the shell's `noGameHTML()` `game.notFound` and `action.setGameDir`; from the frame keys: `place.ingame`, `battle.macNote`.

New keys of this place: `ov.global`, `ov.enabledOn`, `ov.enabledOff`, `ov.how`, `ov.onScreenHint`, `ov.tab.display`, `ov.profileNewLabel`, `ov.showCard`, `ov.thisOverlay`, `ov.showHint`, `ov.offWarn`, `ov.turnOn`, `ov.row.text`, `ov.sum.text`, `ov.notDrawn`, `ov.airOnly`, `ov.keysHint`, `ov.sum.timing`, `ov.pollHint`, `ov.logHint`, `ov.sum.focus`, `ov.sum.engine`, `ov.linesIntro`, `ov.linesHelp`, `ov.addAlarmPick`, `ov.lineN`, `ov.blockMoved`, `ov.sum.none`, `ov.sum.hideNA`, `ov.sum.colours`, `ov.sum.right`, `ov.sum.if`, `ov.opacityHint`, `ov.blockMain`, `ov.addLineHere`, `ov.noLines`, `ov.hudEditing`, `ov.hudKeyNow`, `ov.hudKeyNone`, `ov.hudKeySet`, `ov.cockpitHint`; `fl.how`, `fl.source`, `fl.minutes`, `fl.values`, `fl.viewNone`, `fl.viewsHint`; `bt.saveHint`, `bt.clearHint`; `bn.how`, `bn.setup`, `bn.prepare`, `bn.pylonsHint`, `bn.needAircraft`, `bn.resultsOf`, `bn.noChart`, `bn.openLog`, `bn.measureIt`; `ck.instruments`, `ck.hud`.

| new key | EN | FR |
|---|---|---|
| `ov.global` | Every overlay | Tous les overlays |
| `ov.tab.display` | Display and keys | Affichage et touches |
| `ov.profileNewLabel` | Create an overlay for | Créer un overlay pour |
| `ov.showCard` | What shows in game | Ce qui s'affiche en jeu |
| `ov.thisOverlay` | this overlay: {name} | cet overlay : {name} |
| `ov.turnOn` | Turn it on | L'activer |
| `ov.row.text` | Text | Texte |
| `ov.sum.text` | Lines: {lines} · Blocks: {blocks} | Lignes : {lines} · Blocs : {blocks} |
| `ov.notDrawn` | (not drawn) | (non dessiné) |
| `ov.airOnly` | Aircraft only: not shown on ground vehicles and ships | Avions seulement : pas sur les véhicules au sol ni les navires |
| `ov.sum.timing` | every {poll} ms · curves every {log} ms | toutes les {poll} ms · courbes toutes les {log} ms |
| `ov.sum.focus` | game in front only | jeu au premier plan seulement |
| `ov.sum.engine` | not with engines stopped | pas moteurs arrêtés |
| `ov.linesHelp` | How to write a line | Comment écrire une ligne |
| `ov.addAlarmPick` | (choose one) | (choisir) |
| `ov.lineN` | Line {n} | Ligne {n} |
| `ov.blockMoved` | Its lines went to block 1. | Ses lignes sont allées au bloc 1. |
| `ov.sum.none` / `.hideNA` / `.colours` / `.right` / `.if` | None / hides N/A / own colours / right-aligned / only if {cond} | Aucune / masque N/A / couleurs propres / alignée à droite / seulement si {cond} |
| `ov.blockMain` | Block 1 (main) | Bloc 1 (principal) |
| `ov.addLineHere` | Add a line to this block | Ajouter une ligne à ce bloc |
| `ov.noLines` | No line yet: this overlay shows no text. | Pas encore de ligne : cet overlay n'affiche aucun texte. |
| `ov.hudEditing` | Place shown here | Place affichée ici |
| `ov.hudKeyNow` / `ov.hudKeyNone` / `ov.hudKeySet` | Key in game: {key} / No key yet / Set the key | Touche en jeu : {key} / Pas encore de touche / Régler la touche |
| `fl.source` | Curves of | Courbes de |
| `fl.minutes` | {n} min | {n} min |
| `fl.values` | Values on the chart | Valeurs du graphique |
| `fl.viewNone` | (no view) | (aucune vue) |
| `fl.viewsHint` | Views are kept in this app's browser data. | Les vues sont gardées dans les données de navigateur de l'appli. |
| `bn.setup` | Setup: {summary} | Configuration : {summary} |
| `bn.prepare` | Prepare this aircraft | Préparer cet appareil |
| `bn.needAircraft` | Choose an aircraft first. | Choisissez d'abord un appareil. |
| `bn.resultsOf` | Show the results of | Afficher les résultats de |
| `bn.openLog` | View in Flight data | Voir dans Données de vol |
| `bn.measureIt` | Measure on the Test bench | Mesurer au banc d'essai |
| `ck.instruments` / `ck.hud` | Instruments / HUD | Instruments / HUD |

(The longer new texts, `ov.enabledOn/Off`, `ov.how`, `ov.onScreenHint`, `ov.showHint`, `ov.offWarn`, `ov.keysHint`, `ov.pollHint`, `ov.logHint`, `ov.linesIntro`, `ov.opacityHint`, `ov.cockpitHint`, `fl.how`, `bt.saveHint`, `bt.clearHint`, `bn.how`, `bn.pylonsHint`, `bn.noChart`, are in the section tables with their FR.)

Changed texts, key kept: `nav.battle`, `bt.title`, `ov.hint`, `ov.enable`, `ov.onScreen`, `ov.reset` (now the tooltip "Reset this overlay" / "Réinitialiser cet overlay"), `ov.resetDone` ("Overlay reset: {name}" / "Overlay réinitialisé : {name}", adds `{name}` in the 11 locales at once), `ov.profileNew`, `ov.profileAdd`, `ov.profileHint`, `ov.lines` ("Lines and alarms" / "Lignes et alarmes"), `ov.blocks` ("Text and blocks" / "Texte et blocs"), `ov.sounds`, `ov.show`, `ov.keys`, `ov.hotkey`, `ov.holdKey`, `ov.sheetKey`, `ov.profileKey`, `ov.hudKey`, `ov.muteKey`, `ov.logKey`, `ov.hotkeyPh`, `ov.hotkeyHint`, `ov.timing`, `ov.pctAlways`, `ov.pickValue`, `ov.when`, `ov.lineSize`, `ov.showAs`, `ov.barStep`, `ov.payload`, `ov.test`, `ov.try`, `ov.redFrom`, `ov.beepFrom`, `ov.after`, `ov.fullAtPct`, `ov.gap`, `ov.pitch`, `ov.length`, `ov.repeat`, `ov.flashMs`, `ov.glowSize`, `ov.more`, `ov.textCard`, `ov.textSize`, `ov.opacity`, `ov.blocksHint`, `ov.hudKeyHint`, `ov.hudX`, `ov.hudY`, FR only `ov.hudHint`, `ov.mapHint`, `ov.mapTrail`, `ov.mapUp.heading`; `fl.hint`, `fl.empty`, `fl.cockpit`, `fl.viewNew`; `bt.filter`, `bt.save`, `bt.clear`; `bn.hint`, `bn.step.test`, `bn.idle`, `bn.waiting`; `ck.mode`. FR keeps "Minimap" (`ov.mapCard`, as fr.json says today).

Left unused, not pruned (foundation 5.3): `ov.behaviour`, `ov.alarms`, `ov.look`, `ov.display`, `ov.undo` (replaced by `action.undo`), `ov.profileDeleted` (replaced by `action.deleted`), `bn.create` (replaced by `action.generate`); `fl.open` once Best vehicles, its other reader, moves to `action.openInDrive` too (My game design).

Kept because tests or the server read them: every key test_alarms lists (`ov.glow`, `ov.glowSize`, `ov.glowFlash`, `ov.redFrom` ... `ov.pickHint`; among them `ov.removeAlarm`, no longer shown since the alarm's delete uses `action.delete`), `ov.v.*` and `ov.g.*` (test_replays, flight.js, cockpit.js, bench.js), `overlay.*` (read by `alarms.py` for the in-game words, I596), `nav.bench` (the drawer used it; the preview button moves to `bn.measureIt`, so `nav.bench` stays the tab only).

---

## 10. What stays exactly as is

- The four views and their ids: `#view-overlay`, `#view-flight`, `#view-battle`, `#view-bench`; their page names (no rename, so every `showView('flight' | 'bench' | ...)` and a stored `wtftd.startView` keep working).
- The showView hooks: `openOverlayView` / `leaveOverlayView` (called for every other page), `openFlightView`, `openBattleView`, `openBenchView`.
- Polling rules: each page polls only while its own `.view` is not `.hidden`; `btPoll` keeps running behind other pages while `#btSave` is checked (it is what writes the battle text files); `bindOverlay`, `bindFlight`, `bindBattle`, `bindBench` run at boot after `S.status` and `S.vehicles` (the bench's Measured data and battle saving depend on it).
- Every overlay control id and data hook (`data-ov`, `data-ovkey`, `data-ol`, `data-or`, `data-oc`, `data-ob`, `data-oradd`, `data-ortry`, ...), the generic bindings scoped to `#view-overlay`, autosave (`ovSave` / `ovFlush`, 150 ms), the value picker `#ovVals` inside the Lines panel, the drag and grip code, the screenshot paste on My overlay only.
- The overlay cfg format, global vs per-overlay settings (`settings.json` `alarms`, `audioDevice`, `battleLog`; everything else per overlay), the server API routes, the in-game hotkeys (`alarms.py:2060-2073`), the overlay words `overlay.*`.
- localStorage keys: `overlayTab` (value mapped, 11.2), `overlayHudPlace`, `overlayBg`, `flightSel`, `flightSpan`, `flightViews`, `battleSize`, `benchSel`; the raw `wtftd.cockpitHud`.
- Flight data: chart, report, sheet, Tacview export, picture, logs folder, live and log sources. Chat and log: panes, filter, saving. Test bench: tests, form, live card, chart, table, Measured figures in the preview and in Compare (`bnPanelHTML`, `bnCompareRows`), the `bench` plan in the `generate` body.
- The cockpit page path `cockpit.html`, its own `$` and `t`, `i18n.js` + `hud.js` loading, its routes `/api/flight/999999999`, `/api/hud/WxH`, `/api/status`; always dark.
- Script order (overlay.js before flight.js; hud.js in `<head>`), cross-file functions (`limitsHTML`, `bnPanelHTML`, `bnFrom`, `bnCompareRows`, `flTime`, `flNum`, `flOpenLog`, `OV_VALUES`, `hudDraw`, `mbVehicle`, `mbDate`, `mbFollow`, `hgGoalName`).
- Shared CSS classes `.ov-profiles` (Flight views, My hangar), `.fl-bar` (Chat and log, Test bench, My battles), `.ov-card` / `.ov-h` (Test bench, Chat and log): restyled only through the foundation's tokens, never renamed.

---

## 11. Implementation

All moves are inside `index.html` (markup stays in the file test_alarms reads), plus small JS edits. No new file, no server change.

### 11.1 Router and tab row (foundation step 3)

- The four `.subtab` buttons `data-view="overlay|flight|battle|bench"` move unchanged into `<div class="ptabs" data-place="ingame">`; the top bar tab is `.tab[data-place="ingame"]` with `place.ingame`; `PLACES.ingame = ['overlay', 'flight', 'battle', 'bench']` (foundation 6.1); `history` leaves for `PLACES.game`.
- Gates scoped: `overlay.js:597`, `flight.js:256`, `bench.js:405` use `$('.subtab[data-view="X"]')`.
- `battle.js bindBattle`: `$('#btMacNote').classList.toggle('hidden', !!(S.status?.alarms || S.status?.flight));` and the markup line under the Chat and log head.
- `.bt-log { height: calc(100vh - var(--top-h) - 230px) }` (230 px is today's chrome under a 100 px top, measure once in the app); its `@media (max-width: 1000px)` rule (app.css:1475) moves into the 1100 px block below.
- Narrow windows (1.3): one `@media (max-width: 1100px)` block puts `.ov-top`, `.bt-grid` and `.bn-grid` on one column with `.bt-log { height: 320px }`; the 1000 px and 860 px rules go.

### 11.2 My overlay (`index.html:241-428`, `overlay.js`, `app.css`)

Markup moves inside `#view-overlay` only:
1. `#ovReset` from the head into `.ov-profiles`, its word `<span data-i18n="action.reset">` and `data-i18n-title="ov.reset"`; `#ovProfileDelete` becomes `.btn.btn-sm.btn-danger` with its trash icon, `<span data-i18n="action.delete">` and `data-i18n-title="ov.profileDelete"` (foundation 5.3: `data-i18n` on a leaf span); the create label added before `#ovNewProfile`; `#ovOnScreen` from `.ov-bar` to under `.ov-shot`; `#ovEnabledHint` added under `#ovEnabled`; the "How it works" fold under the head.
2. `#ovTabs`: five buttons `data-tab="display|lines|blocks|hud|map"`; panels re-cut: new `data-panel="display"` (What shows in game, the Display switches `show`, `showWreck`, `hideUnknown`, the Keys card with all seven `data-ovkey` fields including `#ovHudKey`, the Timing fields in `<details class="step">`); `data-panel="lines"` gets the `#ovAudio` fold (the old alarms panel's card, `#ovDevice`, `#ovSoundFile`) at its top, the help fold, and `pctAlways` after `#ovAddLine`; `data-panel="blocks"` gets the Look panel's two cards merged as the first card; `data-panel="look"`, `"alarms"`, `"behaviour"` go.
3. `#ovHudPlace` buttons: `data-place` renamed `data-hud` (index.html:339; overlay.js:77, 860, 862), so no element of the page carries the top bar's `data-place` (the review found it safe and kept it).

overlay.js edits:
- `ovTab(tab)`: `tab = { look: 'blocks', alarms: 'lines', behaviour: 'display' }[tab] || tab;` and fall back to `'display'` when no panel matches; default `store.get('overlayTab', 'display')`; it calls `disarm()` like every in-page view switch (foundation 4.15).
- `ovRenderShows()` (new, about 15 lines): fills `#ovGameState`, `#ovShows`, the `#ovAudio` summary, the timing summary, the HUD key line, from `OV.cfg`, `OV.enabled`, `OV.profile`, `OV.device`. Called at the end of `ovRender` and `ovShow`, and in the `#ovEnabled` change handler (`OV.enabled` kept from `st.enabled`).
- One click branch in the existing `view` click handler for `data-ovgo`: `enable` (check `#ovEnabled`, dispatch `change`), `hudKey` (`ovTab('display')`, focus `#ovHudKey`), `cockpit` (`openCockpit()`), else `ovTab(value)` and focus the target control.
- Profile create: `const key = OV.keys.get(field.value.trim()) ?? [...OV.keys].find(([n]) => norm(n) === norm(field.value))?.[1];` and the error goes to `.field.err` instead of the toast.
- Key capture keydown: `if (e.key === 'Escape') return field.blur();` (the key stays) and `none = e.key === 'Backspace' || e.key === 'Delete'`: the "a key capture is running" step of the foundation's Escape order (2.6).
- `ovUndoable(title, sub)` (2.9) used in the line delete, alarm delete (`data-ordel`), block delete (`data-obdel`), profile delete and Reset (the last two already have Undo: they switch to the helper, `action.deleted` / `ov.resetDone` and `action.undo`).
- `ovRenderLines` / `ovRuleHTML` / `ovRenderBlocks` / `ovMoreHTML`: labels and the "Reset" word buttons (`action.reset`) as in 2.4 and 2.5 (data attributes unchanged: `data-ovnocolor`, `data-orclear`, `data-olclear`, `data-ovclear`), the alarm's delete tooltip `action.delete` (overlay.js:184), the block's delete with its word, the ▲▼ glyphs replaced by `icon('chev')`, the `.ov-more` summary, `ov.noLines` empty state, the block X/Y labels.

app.css: `.ov-tabs` loses `grid-template-columns: repeat(7, ...)` and `width: 100%` (it becomes an inline `.seg`); the dead `.ov-panel #ovAlarms` selector goes; `#view-overlay [data-ovkey]:focus` waiting style; `.ov-shows` rows (label, value, button) on the foundation's spacing.

### 11.3 Flight data (`index.html:430-456`, `flight.js`)

- Markup: the "How it works" fold under the head; `#flCockpit` to the head before `#flFolder`; `#flRecord` last (primary), with a `.rec-dot` span before `#flRecordLabel`; label `fl.source` before `#flSource`; span buttons' texts from `fl.minutes`; `#flDelete` and `#flViewDelete` become `.btn.btn-sm.btn-danger` with the trash icon and `<span data-i18n="action.delete">` (their `data-i18n-title="action.delete"` goes, the word says it); `fl.values` title before the views row; `fl.viewsHint` line.
- `flState()`: `rec.classList.toggle('btn-primary', !FL.recording);` next to the existing `rec.classList.toggle('btn-danger', !!FL.recording);` (flight.js:146, kept); CSS shows `.rec-dot` only inside `#flRecord.btn-danger`, pulsing with `--danger`.
- `#flSheet` (flight.js:36): the `data-flopen` button's text is `t('action.openInDrive')`.
- `flRenderViews`: empty option `t('fl.viewNone')`; a `flViewLabel()` of three lines sets `#flViewSave` text and `disabled` from `#flViewName` and `#flView` (called on their `input` / `change`).
- `#flViewDelete`: deletes at once; the deleted view kept in a closure for the Undo toast `action.deleted` (10 s, `store.set` back into localStorage).
- `#flDelete`: `if (!armed('fllog:' + FL.log, { render: flDeleteLabel })) return;` before the existing call (flight.js:311); `flDeleteLabel()` (two lines) writes `action.armDelete` or `action.delete` and toggles `.btn-danger-solid` from `isArmed('fllog:' + FL.log)`; a `focusout` on its `.fl-bar` and the source select's `change` call `disarm()`.
- `#flValues` (flight.js:252, 269): the buttons become `.chipbtn`, the toggle uses `.active` instead of `.on`, `aria-pressed` kept; `.ov-chip.on` stays only if `#ovVals` still uses it.
- `openCockpit()` = the existing `window.open(...)` line, used by `#flCockpit` and My overlay.

### 11.4 Chat and log (`index.html:458-472`, `battle.js`)

Markup moves only (`#btState` to the head as a pill, `#btClear` to the toolbar without its trash icon, `<output>` for `#btSize`, help line under `#btSave`, `#btMacNote`). `bindBattle` writes the size into the output (one line) and the mac note (11.1). Nothing else changes: `#btSave` stays in the DOM at all times.

### 11.5 Test bench (`index.html:474-497`, `bench.js`)

- The "How it works" fold under the head.
- `#bnView` keeps its six buttons and its click listener (bench.js:407-413): the container's `class="seg"` becomes `class="ar-cats"`, each button gets `class="chipbtn"`, and `bnRenderResults` (bench.js:367) toggles `.active` and sets `aria-pressed`. The test picker keeps setting `BN.view` (bench.js:420).
- `bnRenderForm`: setup line `t('bn.setup', { summary: prepSummaries(v, d, c) })` with today's `c` (bench.js:137), the `data-bnprep` button, `bn.pylonsHint` when `c.pylons`; `#bnCreateWhy` holds Launch's no-game reason line (sentence `game.notFound` and the `action.setGameDir` button, `data-open-settings="game"`, bound by the shell) when `!S.status.gameFound`, else `bn.needAircraft` when `!v`, else nothing; `#bnCreate.disabled = !v || !d || !S.status.gameFound`.
- `data-bnprep` in the `#bnSetup` click handler: `goStep('prepare', { vehicle: BN.vehicle })`.
- `#bnNoChart` toggled in `bnRenderResults` when `!BN_AXES[BN.view]`.
- Table: `bn.openLog` text; the delete is a `.btn-sm.btn-danger` word button drawn from `isArmed('bnrun:' + r.id)` (`action.armDelete` and `.btn-danger-solid` when armed); its click runs `if (!armed('bnrun:' + del, { render: bnRenderResults })) return;` before the existing `bench-delete` call; a `focusout` on `#bnTable` calls `disarm()`. The poll redraws the rows through the same renderer, so the armed label survives it.
- `bnFrom`: `closeDrawer()` removed.
- `#bnCreate`: `<span data-i18n="action.generate">`, icon `file`; `bn.waiting` and `bn.idle` texts only.
- The long dash placeholders in bench.js (59, 62, 70 en dash, 117 in Compare) become "-".

### 11.6 Cockpit (`cockpit.html`, `cockpit.js`)

`<title>WTFTD - Cockpit</title>`; the header button becomes two buttons in a small `.seg` (styles in cockpit.html's `<style>`, same tokens it already has); `setHud(on)` toggles `.on` on both and is called again after `I18N.apply()` so the words are translated; `num()` and the strip use "-".

### 11.7 Order of work (inside the foundation's 9 steps, 6.7)

| foundation step | this place |
|---|---|
| 1 Tokens and components | `.ov-tabs` grid removed, key field focus style, the 1100 px rules of 1.3, `.rec-dot` |
| 3 Router and bars | 11.1 (tab group `ingame`, scoped gates, mac note, `.bt-log` height) |
| own step (after 3, before 5) | 11.2 to 11.6 markup and JS moves, except the lines below |
| 5 Prepare page and preview | `data-bnprep` through `goStep` (it exists from this step); the Measured box in the Prepare hero comes with the hero (`bnPanelHTML`, Test drive design) |
| 7 Words | all of section 9 in 11 locales, FR "vous" |
| 8 Destructive rule and icon pass | 2.9 Undo helper, `armed()` on flight logs and bench runs, word buttons; the bench's no-game reason line (Launch's words, once the shell's no-game keys exist) |
| 9 Inventory pass | the items of 13.1, checked in the running app on Windows (and the macOS note) |

Each ships with the tests green.

### 11.8 Tests

- **test_alarms.py**: no change expected. Checked against the plan: `data-ovkey="sheetKey"` and `id="ovVals"` stay in index.html; no `id="ovAlarms"` (the fold is `#ovAudio`), no `id="ovStyle"`, no `id="ovValues"`, no `data-ov="glow`; overlay.js keeps `data-oradd`, `data-ordel`, `data-orclear`, `data-orblink`, `data-ortoggle`, `ovRuleSummary`, `data-olbar="size"`, `ovPickTyped(el)`, `OV.units = st.units`, `sw('glow', 'ov.glow', r.glow)`, `first.color || c.alert`, the `OV_VALUES` block before `function ovShow` with `vehicle` before `speed: [`; flight.js keeps `group !== 'vehicle'`; every listed key keeps existing in 11 locales (`ov.removeAlarm` included, though no longer shown).
- **test_replays.py, test_hud.py, test_platform.py**: no change.
- **test_safety.py**: every new control is bound in JS (`data-ovgo`, `data-bnprep`, ids), no inline handler.
- **tests/test_places.py** (foundation 6.6), add for this place: (a) every `#ovTabs` `data-tab` has exactly one `.ov-panel[data-panel]` in `#view-overlay` and the reverse; (b) overlay.js maps the old stored tabs `look`, `alarms`, `behaviour`; (c) the three gates use `.subtab[data-view=`; (d) no element in index.html other than `.tab` and `.ptabs` carries `data-place`; (e) cockpit.html's `<title>` does not start with tray.py's `TITLE`. The foundation's item 2 already catches a `showView('prepare')` left in bench.js.
- Locale checks (foundation's test_places item 3) cover the new `ov.*`, `fl.*`, `bt.*`, `bn.*`, `ck.*` keys, and that `help.how` is not used.
- `docs/ingame-checklist.md` gets one item (13, Q5): with "Draw the overlay over the game" off, does the alarm glow still show in game?

Test in a scratchpad copy of the app (the launch.json previews write into the checkout's real `user/`).

---

## 12. Deviations from the foundation

1. **My overlay's section switch sits under the preview, not right under the page head** (foundation 3.1 template). The on/off strip, the overlay bar and the preview belong to all five sections; a switch above them would read as if it changed them too.
2. **"How to write a line" keeps its own summary** (`ov.linesHelp`) instead of `settings.howto`: the page already has its "How it works" fold, and two folds with the same words on one page would not say which is which. Same `details.help` look.

Settled since the first version, no longer deviations: the five My overlay sections (foundation 3.1 and 4.7 now list them, decision Q1); `ov.alarms` (foundation 5.4 no longer renames it, review issue 28); `help.how` and `action.reset` (shared keys `settings.howto` and `action.reset`, review issue 10); the `data-hud` rename (kept, 11.2, review "What holds well").

---

## 13. Open questions

All answered by the lead (`decisions.md`, In battle):

1. Five My overlay sections: accepted (Q1); the two shared keys: settled by the foundation's shared keys table (Q2 = review issue 10); place id `ingame` (Q3 = review issue 18).
2. Default section "Display and keys": kept (Q4).
3. Alarm glow with "Draw the overlay over the game" off: today's behaviour kept, the help text worded without the glow, an item of `docs/ingame-checklist.md` (Q5).
4. Recording dot on the Flight data tab: no, it needs a server change (Q6).
5. "Prepare this aircraft" on the Test bench: accepted, through `goStep` (Q7).
6. Measured box in Prepare too: yes, it shows wherever the hero shows, preview and Prepare (Q8).
7. Chart views and the overlay screenshot moved to `user/*.json`: no, they stay in the browser data (Q10).
8. Esc in a key field cancels the capture, Backspace and Delete remove the key: accepted (Q9).
9. French keeps the word fr.json uses today, "Minimap" (Q11).
10. Coverage claims of 13.1: fine (Q12).

Nothing else is open in this place.

### 13.1 Coverage

| inventory items | home here |
|---|---|
| I403-I407 (menu and tabs) | 1.1, 1.2, 7 |
| I408-I456 (My overlay) | 2.2-2.9, 10 (I455 autosave, I456 open/leave hooks) |
| I457-I472 (Flight data) | 3, 10 (I472 polling) |
| I473-I474 (cockpit window) | 6 |
| I475-I482 (Chat and log) | 4, 10 (I482 polling) |
| I483-I491 (Test bench) | 5, 10 (I491 polling) |
| I109, I492, I493 (limits and Measured box in the hero), I494 (Measured rows in Compare) | 5 (entries), 7, 10; their screens are drawn by Test drive's hero and the Compare dialog |
| I596 (`overlay.*` words read by the server) | 9, 10 |
