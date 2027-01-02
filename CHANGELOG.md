# Changelog

What changed in each version of WTFTD. Downloads: [Releases](https://github.com/StonewarP/WTFTD-War_Thunder_Full_Test_Drive/releases)
(only the latest version is kept there; from 0.19.0 on, each version's code stays available through its git tag).
Versions follow `major.minor.patch`; "beta" until 1.0.

## Unreleased

- **Fixed: creating a mission took many seconds and gigabytes of memory on some air and naval maps** (Dover Strait,
  Equatorial Island, Denmark...), since 0.36.0. WTFTD read the map's navigation mesh for every mission; it now reads it
  only for the Free (AI) tanks that drive to capture zones.

## 0.36.8 - 2027-01-02

- **Best vehicles: fixes found by checking every calculation on War Thunder 2.63.** The game data is rebuilt once for them.
  - **Radars are compared on the same target size.** The game gives each radar's range for a target of its own: the F-35A's
    200 km for 1 m², the Su-35S's 350 km for 3 m². BVR at 15.3: J-35 92, F-15EX 86, Su-35S 78.
  - **Wing loading comes from the flight model**, not from the stat cards, which copy it from one aircraft to another
    (F-15EX, F-16A, Mirage 2000). The speed lost turning follows, and the F-14, Tornado, MiG-23, Su-17 and 30 others have
    it at last.
  - **From BR 8.7, guns are compared on their darts**: a T-80BVM was judged on its missile's 850 mm, not its dart's 580.
  - **A stealth aircraft counts the missiles of its bays** in BVR and Missiles and radar: the F-35A had its clean radar
    signature and the 8 missiles under its wings.
  - **The rules work both ways**: a vehicle outgunned, or that can't get above the other, loses its duel and the other wins
    it; one that can leave a turn fight no longer loses it.
  - Submarines are no longer ranked as destroyers, and have a type of their own in the filters. The AH Mk 1's Starstreaks
    count against helicopters. A shoulder stabilizer, steady up to 10 km/h, no longer counts as a real one.
  - The speed lost turning read "42 mm" in a duel's reasons.
- **Weapons page**: the anti-radiation missiles LD-8, LD-10 and AGM-122 are no longer listed and ranked with the air-to-air
  ones. Cluster bombs (CBU-87, RBK-500, JSOW-A...) show the charge of all their bomblets, not of one. The 57E6M of the
  Pantsir-SM has a speed, and a few missiles (LOSAT, 9M317MA) their real top speed.

## 0.36.7 - 2027-01-02

- **A new interface to try, in beta**: **Settings > Interface > Try the new interface (beta)**. WTFTD also offers it once
  at start. The classic interface stays the default, and **Back to the classic interface** (Settings > General) returns to
  it at any time. Your setups, maps, missions and settings are the same in both.
  - Everything is in one menu on the left, in four places: **Test drive**, **My library**, **In battle** and **My game**.
  - Making a mission follows four steps: **Vehicle**, **Prepare**, **Map**, **Mission**. Each one shows what you chose, and
    the last one says where the mission is in War Thunder.
  - Settings are in sections and saved as you change them, and the scenario editor's panel is in tabs.
- Not flown yet: no mission made from the new interface has been played in the game. On 24 vehicle and map pairs (tanks,
  aircraft, helicopters, boats, ships), both interfaces asked for exactly the same mission.

## 0.36.6 - 2027-01-02

Three Linux fixes, found and made by bruno-kunert.

- **Fixed: the Linux app couldn't start other programs on recent systems** (seen on Ubuntu 26.04): no window or browser
  opened, and the folder and **Start War Thunder** buttons did nothing. They were given the app's own older libraries.
- **Fixed: the game's saves weren't found on Linux**, with Steam (also Flatpak or Snap) or Gaijin's launcher: custom
  sights said "No UserSights folder found", and My overlay did without the aircraft the game saved.
- **With several accounts on the same PC, custom sights go to the last one logged in**, on Windows and macOS too: it was the
  account folder changed last.
- **Fixed: on a Linux Wayland session, My overlay stayed over other apps** (Dolphin, Konsole, the desktop) after leaving
  the game, when the game runs through XWayland. Its keys and **Beep only when the game is in front** follow too.

## 0.36.5 - 2027-01-01

- **Skins in missions: a skin whose `.blk` isn't saved in UTF-8 now works** ([#44](https://github.com/StonewarP/WTFTD-War_Thunder_Full_Test_Drive/issues/44)).
  One accent saved by an older text editor was enough: WTFTD left the skin out without a word, and the custom vehicle
  kept its default look.
- **A skin that can't be applied is now said** when the mission is created, with what its folder needs: the vehicle's
  `.blk` as a text file, right in the skin's folder.

## 0.36.4 - 2026-12-28

- **Fixed: 136 aircraft crashed the game at the start of a mission** ([#43](https://github.com/StonewarP/WTFTD-War_Thunder_Full_Test_Drive/issues/43)),
  FATAL ERROR "BLK not found: gamedata/flightModels/fm/wtftd_...": the P.108s, Il-10, P-51B, P-40E, Yak-15, Me 163,
  Lancasters... Their game file doesn't name its flight model, the game goes by the aircraft's name, and WTFTD's custom
  copy has another one. The copy now names it. Missions made with an older version need **Create mission** again.
  Checked in game on the P.108A, the Il-10 (yours and an armed AI's) and the Yak-15.
- **Fixed: three F-16s crashed the game too** (F-16A Block 10 of Norway, F-16A Block 15 OCU and F-16AM Block 15 MLU of
  Belgium), "can't open include file": their flight model is named without its `.blk` in the game files.
  Checked in game on the Norwegian one.
- **Fixed: My overlay stayed hidden, or said "aircraft unknown", on many custom aircraft** (the Tornado F.3, the Yak-15...)
  once WTFTD had been started again or another mission made since. It now knows the aircraft by the custom copy's name,
  and still knows if its airframe was made unbreakable. Checked in game on the Tornado F.3.
- The 136 aircraft of #43 get their flight settings (mass, fuel, thrust...) in the **Advanced** step, and **Unbreakable
  airframe**, **Super mobility** and another aircraft's engine now work on them. The game data is rebuilt once for this.

## 0.36.3 - 2026-12-25

- **Helicopters: their keys and the gunner view are back** ([#41](https://github.com/StonewarP/WTFTD-War_Thunder_Full_Test_Drive/issues/41)).
  The game knows a helicopter by its name, and the custom helicopter WTFTD writes has a new one (`wtftd_z_10`): it got an
  aircraft's HUD and keys, without the gunner view. Its file now says it is a helicopter (`expClass`, as the game's own
  modding guide has it), and so do armed AI helicopters. Helicopter missions made with an older version need
  **Create mission** again: the helicopter's file is written then. Checked in game on the Z-10, with and without the fix.

## 0.36.2 - 2026-12-19

- **Skins in missions: armed AI aircraft too** ([discussion #36](https://github.com/StonewarP/WTFTD-War_Thunder_Full_Test_Drive/discussions/36)).
  An AI aircraft you give weapons of its own is a copy of its own (`wtftd_<id>_ai1`...): its skin now gets the same
  small `.blk` in the skin's folder as your own vehicle's, so it shows.
- **Skins: the first time, a pass through the hangar.** The game reads the skins when it starts and when it comes back
  to the hangar after a mission, so a skin WTFTD has just set up for your vehicle may not show on the first run. The
  **Skin** menu's hint now says so: come back to the hangar and start the mission again. Checked in game on your own
  F-15A (a custom aircraft) and an armed AI F-15A.

## 0.36.1 - 2026-12-19

- **Tanks: the thermal sight is back** ([discussion #37](https://github.com/StonewarP/WTFTD-War_Thunder_Full_Test_Drive/discussions/37)).
  In a user mission the game fits none of your tank's modifications: the custom copy is loaded as its host vehicle (the
  M2A4), whatever the mission asks. A tank whose thermal sight is a modification (the T-90A's) only had its night
  vision. With **All modifications unlocked** on (the default), WTFTD now writes the thermal sight into the copy as the
  tank's own equipment. Checked in game on the T-90A.
- Still missing, no way found: a laser rangefinder that is a modification (you get the crew's slower ranging), the
  other modifications' gains (engine, traverse...), and the shell icons at the bottom of the HUD, which the game reads
  from the host vehicle.

## 0.36.0 - 2026-12-19

- **Ground battle maps: AI tanks drive round buildings** ([#30](https://github.com/StonewarP/WTFTD-War_Thunder_Full_Test_Drive/issues/30)).
  Free (AI) tanks now follow routes drawn on the map's own navigation mesh, read from the level files: round buildings
  and walls, slowing down before sharp corners. Wheeled vehicles no longer circle, and each tank takes a spot of its own
  in a zone before it goes on. A new map setting, **AI routes**, can hand the routes to the game's pathfinder instead
  (not checked in game yet). Checked in game on Abandoned Factory with a Puma, a Centauro, a BMP-1 and a Pz.IV.
- **Fill with AI** ([#32](https://github.com/StonewarP/WTFTD-War_Thunder_Full_Test_Drive/issues/32)). In the scenario
  editor of a battle map, one click puts allies and enemies on each side's multiplayer spawn points, spread over all of
  a side's spawns, at a BR that follows yours, and back after the time you set. You can set the spacing between tanks,
  the room round the spawns, and keep them where the game's AI drives. Checked in game: 7 v 8 on Abandoned Factory,
  30 m apart.
- **Air RB and air duel maps (beta)** ([#35](https://github.com/StonewarP/WTFTD-War_Thunder_Full_Test_Drive/issues/35)).
  The game's Air RB and duel layouts, 122 on 59 maps, in a section of their own in Maps. The editor shows the other
  side's spawn and, in Air RB, the bases and airfields. **Fill with AI** puts fighters and bombers on each side:
  fighters go for the other side, bombers and attack aircraft for its bases, whose buildings can now be destroyed.
  Checked in game: a 4 v 4 duel, and bombers on the bases.
- **Units** ([#38](https://github.com/StonewarP/WTFTD-War_Thunder_Full_Test_Drive/issues/38)). Settings → **Units**:
  metric, imperial (mph, ft, mi, lb, short tons) or aviation (kn, ft, nm, ft/min). Stats and their filters, the Weapons
  page, comparisons, flight data, the test bench, the cockpit window, the editor's fields and the challenge rules follow
  it. Armor and penetration stay in mm, a ship's displacement in metric tons.
- **Loadouts: a weapon's details on hover** ([#38](https://github.com/StonewarP/WTFTD-War_Thunder_Full_Test_Drive/issues/38)):
  the pylon editor's tooltips show the Weapons page's values.
- **Your skins in missions** ([#39](https://github.com/StonewarP/WTFTD-War_Thunder_Full_Test_Drive/issues/39)). A skin of
  your UserSkins folder on your vehicle (the **Advanced** step) and on AI units (the editor's unit panel). The game finds
  a skin by the vehicle's name, so for your own vehicle, a custom copy, WTFTD adds a small `.blk` named after the host
  vehicle to the skin's folder; **Remove custom vehicle files** takes it away. Checked in game on the T-90A, yours and
  an AI's.
- **War Thunder 2.63**: active radar missiles (AIM-120, R-77 and 82 more) were read as semi-active since 2.63 renamed
  their flag, and they are fire and forget again in the stats and rankings. Lofting is read again (renamed too, 167
  missiles). Imaging infrared seekers (AIM-9X Block 2, ASRAAM, IRIS-T, PL-10, Python 5, R-74M2, MICA IR...) now rank
  above older counter-countermeasures. New: radar cross-section and infrared signatures (**Signatures** block), the
  radar cross-section a pylon's weapon adds, and the MITL guidance tag.
- **Best vehicles: stealth counts in BVR**: who sees the other first (radar range against the other's radar
  cross-section) is a new term of the duel. The F-35A, in no top before, is now 6th in BVR.
- **My weapons: share and import** your own weapons, one or all, as a code or a `.wtftd` file.
- Fixes: units in the test bench, flight report and comparison; the penetration chart's axis; "Active radar" said twice;
  the Weapons page's raw column names; the page name in the weapon import message; long dashes in the translations.
- **Python 3.14 or later is now needed** to run from source: `start.bat` and `start.command` refuse an older Python
  (2.63's files are read with its zstd).

## 0.35.3 - 2026-12-07

- **Aircraft and helicopters: tracers on your own guns are back** ([#23](https://github.com/StonewarP/WTFTD-War_Thunder_Full_Test_Drive/issues/23)).
  With **All modifications unlocked** on (the default), the mission asked the game to fit every modification of the
  aircraft, and belts are modifications too: the game fitted them all and the last one won, often the stealth belt,
  which has no tracers, whatever belt you picked. Gun pods kept theirs. The mission now lists the aircraft's
  modifications one by one, without the belts and countermeasures you didn't pick, so your belt (the default one
  included) keeps its tracers. Checked in game on the F/A-18E: tracers with the default and Air targets belts, and the
  weapons that need modifications (AIM-120D) still there.

## 0.35.2 - 2026-11-26

- **Scenario editor: tanks that come back** ([#31](https://github.com/StonewarP/WTFTD-War_Thunder_Full_Test_Drive/issues/31)).
  A tank added in the editor, enemy or ally, has a new setting, **When destroyed**: *Stays destroyed* or *Comes back at
  its start*, after a delay you choose (20 s by default). It then reappears where it started, still solid and shooting
  as set in the editor, and drives its route again (to the zones on a ground battle map, or the one drawn in the
  editor). It works on several tanks selected at once.
- **Targets come back** now brings an enemy tank added in the editor back at its start 20 seconds after it is destroyed,
  instead of bringing it back to life where it was and repairing it every 20 seconds. The scenario's own targets come
  back in place, as before.
- **Ground battle maps: AI tanks fight each other.** With tanks on **Free (AI)** on both sides, each side is now told to
  attack the other's tanks (and you, for the enemies), as the game's own missions order their AI tanks: before, they
  left each other alone.
- **Scenario editor: added tanks keep solid all battle long.** The settings that make them collide with you and see walls
  were sent once and got lost during the battle: you drove through them again, and they through unbreakable walls. They
  are now sent again every few seconds, and the tanks crush fences and breakable walls they bump into. At their top
  speed they can still slip through a wall on a tight turn and come back on their own.
- **Ticket loss: None now keeps the battle going.** It turned off the ticket bar, but the battle still ended about 2
  minutes after one side held more zones. Both sides' tickets are now topped up every 5 seconds instead.

## 0.35.1 - 2026-11-26

- **Scenario editor: a multiplayer mission's player slots are hidden** ([#24](https://github.com/StonewarP/WTFTD-War_Thunder_Full_Test_Drive/issues/24)).
  An imported multiplayer or PvE mission keeps a place for each player, who brings their own vehicle: the game marks
  them `dummy_plane` (a mission can have dozens). The editor showed them as allied aircraft to edit, among the real
  units. They are now hidden, with a **Placeholders** button (and their number) next to **Scenery** to show them, and
  they can't be edited: nothing appears there in a solo mission. The game's other dummy objects go the same way.

## 0.35.0 - 2026-11-26

- **Scenario editor: tanks on "Free (AI)" now move** ([#29](https://github.com/StonewarP/WTFTD-War_Thunder_Full_Test_Drive/issues/29)).
  A tank added on Free (AI) had no route and no order, and in a user mission the game leaves such a unit where it is:
  it shot, but never drove. On a ground battle map it now drives to the nearest capture zone (A, B or C), as the AI of
  custom battles heads for the zones: at its own top speed (or the **Speed** set in its panel), finding its way round
  buildings, slowing down for its last 60 m so it stops inside. Once its side holds that zone it drives on to the
  nearest zone its side doesn't hold, and stays once they hold all three. On a map without zones it still stays where
  it is, as the editor now says: give it a route.
- **Scenario editor: added tanks are solid.** You no longer drive through tanks added in the editor, and a stuck one no
  longer drives through walls.
- **Ground battle maps: A, B and C can be captured** ([#28](https://github.com/StonewarP/WTFTD-War_Thunder_Full_Test_Drive/issues/28)).
  In a tank, the three zones are now real capture zones, set as the game's tank Domination sets them: their letters on
  screen, their circle on the ground and their outline on the map, neutral at the start, taken by you and by the AI,
  with a ticket bar for each side. A new map setting, **Ticket loss**: as the game (about a quarter of the tickets a
  minute while the other side holds more zones), slow, very slow, or none (no tickets at all, the zones are still
  taken). When one side holds all three zones the battle ends about 30 seconds later, as the game decides.

## 0.34.2 - 2026-11-18

- **What changed: long texts no longer break the table.** In **All game files**, a long value (a translation, a list
  of a tank's hundreds of parts) took its whole width on one line and left the new value one letter per line, a row
  thousands of pixels tall. The values before and after now share the room and wrap.
- **What changed: columns lined up.** Name, value before and value after start at the same place on every line, down
  the whole table, and a light dashed line between a vehicle's changes keeps your line as you read across. The table
  now takes the window's whole width instead of stopping at 1100 pixels.

## 0.34.1 - 2026-11-18

- **Security: a web page could make WTFTD open a network path.** While WTFTD ran, a page in your browser could ask its
  local server for a file named like `\\host\share\x`; on Windows, looking that path up reached the other machine, which
  could then collect your Windows login's NTLM hash. No file could be read, written or deleted. Such a request now gets
  "not found" at once. Found by GitHub's code scanning.

## 0.34.0 - 2026-11-18

- **Best vehicles.** A new page next to Vehicles ranks the vehicles of a type for a play style at a BR, in 20 styles:
  Turn fighting, Boom and zoom, Energy fighting, Bomber hunting, Close air support, Bombing, Missiles and radar, BVR;
  Anti-tank missiles, Rockets and guns, Anti-helicopter; Brawler, Sniper, Flanker, Ambush, Anti-aircraft; Gun brawler,
  Torpedo attack, Destroyer, Long range. Each vehicle duels, on the game's stats and flight models, everything it can meet
  within 1.0 of its BR; open one to see whom it beats or loses to, and why. Arcade, Realistic or Simulator, stock or
  fully upgraded, by rank and nation. Armor only counts roughly (plate thickness, below BR 8.7), as the page says.
  The fighter styles take every aircraft type (the F-15EX is a strike aircraft for the game), and turn and energy
  fighting count the speed a wing loses turning, from the flight model's wing (span, area, Oswald efficiency).
- **Radar, radar warner and missile warner coverage in 3D.** A vehicle's 3D view now shows what its sensors cover, from
  the game's sensor files: a radar's antenna travel (pale blue) and the zone of one of its search modes (green, picked by
  its size, *120° × 6°*), a radar warning receiver's sectors (violet: the SPO-15's ten slices and its top and bottom), a
  missile warner's sensors (orange). Each one can be shown or hidden. Only the angles are the game's:
  the ranges aren't to scale, and a radar starts at the aircraft's nose (a ground vehicle's middle), not its real place.
- **What changed: every change of the game files.** A new **All game files** tab lists every value that moved in the
  files WTFTD reads (vehicles, flight models, weapons, maps, missions, economy, translations), under the files' own
  names: a new or removed file is one line, a language table gives its texts by id. 2.61.0.24's automatic flap limits on
  the Su-27 family, for example, only show there. The old and new files are compared when the data is updated, from
  the next game update on; a major update gives some 80,000 values in about 3,000 files. A fix in the game's code or
  on Gaijin's servers changes no file, so it can't show.
- **Missions without a player vehicle can be imported** ([issue #24](https://github.com/StonewarP/WTFTD-War_Thunder_Full_Test_Drive/issues/24)):
  a mission where each player brings their own vehicle (PvE missions) used to be refused ("no player vehicle WTFTD can
  use"). Its map now goes to My maps with a start of WTFTD's: in the first zone named for a spawn, else beside the first
  unit of the player's side. Pick your vehicle, then Create mission; the scenario editor moves the start.
- **An aircraft's gun replaced by another** ([issue #23](https://github.com/StonewarP/WTFTD-War_Thunder_Full_Test_Drive/issues/23)):
  with custom vehicles on, each gun of an aircraft or a helicopter has **Replace with** in Ammunition: its own by
  default, or any aircraft gun of the game (an MG 151/20 by an NS-23). Both guns of a pair change, and the new one
  fires its own default belt. Only guns listed on the aircraft itself, with more than one belt (as Ammunition shows them).
- **How AI units shoot** ([issue #21](https://github.com/StonewarP/WTFTD-War_Thunder_Full_Test_Drive/issues/21)):
  the scenario editor sets an AI's accuracy, fire rate, how often it changes target, the time it takes to find its aim
  and whether it fires only at what it sees, the values the game's own missions use. For one unit, or for the whole map
  with nothing selected (allies too); a unit's own setting wins.

## 0.33.6 - 2026-11-17

- **Maps without an Oodle runtime** ([issue #20](https://github.com/StonewarP/WTFTD-War_Thunder_Full_Test_Drive/issues/20)):
  WTFTD now reads the game's packed maps and heightmaps itself, so the Maps tab's pictures and the scenario editor's map
  background and relief show on every PC, Linux and macOS included. Until now it needed an Oodle runtime
  (`oo2core_9_win64.dll`) found in another game or set in Settings. War Thunder's own copy is an ARM build that won't
  load on most PCs, and the search picked it first.
- The **Oodle runtime** field is gone from Settings.
- Each map is decoded once, then kept: the biggest takes up to about 10 s the first time.

## 0.33.5 - 2026-11-17

Fixes found while the wiki was gone through page by page.

- **Cockpit window: the HUD button works.** It showed a black window; the HUD is drawn again. Its header gives the
  aircraft's name (not `f_15a`) and its numbers follow the app's language, not the browser's.
- **Names instead of the game's ids**: belts the game doesn't name (`M60 air targets`, not `M60_air_targets`), a loadout's
  *Normally requires ...* (the modification's own name: *Bomb mortar*, not `ship_bomb_mortar`), and a research tree folder
  the game doesn't name (Germany's first tanks: their vehicles' names, not their ids).
- **Penetration chart**: 9 colours, enough for the most shells a gun has (8 on the T-72A, 9 on the Fletchers), and the
  *mm / m* label no longer sits on the top line.
- **The compare tray stays above the vehicle + map bar**: with 3 vehicles its Clear and Compare buttons were hidden under it.
- **Weapon editor: numbers with the app's decimal mark.** The fields followed Windows (`358,34` next to *Game: 3.583 kg*);
  a comma or a point both work when typing. The Advanced tab shows the file's values as the file has them, like *Game:*.
- **Scenario editor**: a template unit the mission can carry lists its vehicles at once (it stayed empty until you typed in
  *Search a vehicle...*), and the player's start hint says what a drag does: the start stays on the ground or in the air,
  as picked.
- **My overlay**: the zoom under the preview puts each block's title above its own lines.
- **Test bench**: a reading the game doesn't send shows nothing, not *false*.
- **Texts**: comparing a 6th weapon says *Up to 5 weapons*, a lineup's × says *Remove from the lineup*, the Mods dialog
  *Which vehicle is it for?* has its frame, and the scenario editor's, WT Live's and that dialog's search fields look like
  the others. English texts lose their long dashes.
- The game data is rebuilt once at the first start (a few minutes), for the names above.
- In every language.

## 0.33.4 - 2026-11-16

- **My overlay: a text block can line its lines up as a table.** Blocks tab, **Align as a table**: each line's name,
  values and the text after them (` / `, a unit) sit in columns, names and values each lined up on the left or the
  right as you choose. Titles, the chat, the battle log and lines without a name or a value stay out of it. Off by
  default, on Windows and Linux.
- **A line can end on the right edge of its block**: **Alignment** in the line's options, for a `{vehicle}` line next to
  a table, or any line.
- **My overlay: US units, line by line.** `{alt:ft}`, `{ias:kt}` or `{ias:mph}`, `{vy:fpm}`, `{fuel:lb}`, `{thrust:lbf}`,
  `{oil:f}`, `{range:nm}`, with decimals too (`{alt:ft:1}`). Alarms, Flight data and logs stay metric.
- **Every engine**: on a twin or more, `{rpm}`, `{throttle}`, `{oil}`, `{manifold}` and the other engine values show each
  engine (`2700 / 2650`), and an alarm on one goes off with the first engine past it.
- **More values**: glide range, full roll time, specific energy, excess power, drag, mass without fuel, RPM % of
  critical, BSFC and TSFC, oil, water and head temperature rates, radar altitude, control surfaces, manifold pressure,
  mixture, radiator, oil radiator, propeller pitch and efficiency, supercharger stage, wing sweep, nozzle angle. Names
  checked on the game's port 8111.
- **Values picked from a list**: the value buttons under the lines are gone. Typing `{` in a line, or its **{ } Value**
  button, opens a list of every value under that line, narrowed as you type, in your language or by `{name}`, with its
  US units; ↑ ↓ and Enter add it where the cursor was.
- **Swing wings: the airframe limit follows the wings.** The game sends their sweep: on an F-14A the limit goes from
  1,066 km/h wings forward to 1,555 swept back, and the airframe alarm with it.
- The game data is rebuilt once at the first start (a few minutes), for the engines' critical RPM.
- In every language.

## 0.33.3 - 2026-11-16

- **What changed lists every game update now, even one that moved nothing it compares.** The game went from 2.61.0.17 to
  2.61.0.20 and the page showed nothing at all, as if WTFTD had missed it: that update only changed what the page doesn't
  compare (a tank's smoke screen and gun depression, three missile warners' settings, names). It's now in **Game version**
  marked *no change compared*, the page says what wasn't compared, the update banner says it too, and Copy for Reddit /
  Discord gives that line. In every language.

## 0.33.2 - 2026-11-16

- **Fixed: after Update now, the new version opened on an empty page (404)** and Windows showed "Failed to remove
  temporary directory". The new exe took over the old one's unpacked files (PyInstaller's variables passed on, same
  path), and the old one deleted them on closing. The new version now unpacks its own. A new version started by 0.33.0
  or 0.33.1, which still pass them on, starts itself again on its own. Your settings, missions and game data were never
  touched: with 0.33.1 installed by Update now, closing WTFTD and opening it again was enough.
- **Fixed: the WTFTD Steam starts with the game could break the same way when the game closed.**

## 0.33.1 - 2026-11-16

- **Fixed: What changed showed a list's change as "before → after"** (`Pylon weapons: Spike NLOS → -`), when its row holds
  what went and what came: the Spike NLOS was removed from those helicopters' pylons, nothing replaced it. A list (pylon
  weapons, guns, ammunition, sensors, avionics, a weapon's abilities) now says **removed ...** and **added ...**, on the page
  and in the text Copy for Reddit / Discord gives, in every language.

## 0.33.0 - 2026-11-16

- **New version in one click** (Windows, macOS, Linux): the *New version* button's **Update now** downloads the
  release's file for your system from this repository's GitHub releases only, checks it against the SHA-256 the release
  lists, puts it in place of the app (same name, same folder: shortcuts, the taskbar pin and Steam's launch line keep
  working) and restarts; the old copy goes once it has closed. Your settings and missions stay. A copy macOS runs from
  Downloads, a folder WTFTD can't write in or the source code keep the release page. The first update to it is still
  a download by hand: the versions before don't have it.
- **Fixed: a vehicle package could create a file anywhere in the game folder.** A vehicle's `fmFile` with `..` passed
  the name check (`../../../../../win64/version.dll` made a text file there, which WTFTD couldn't remove after). Its
  flight model is now a `.blk` under the vehicle's folder, or nothing.
- **Fixed: two settings saved at once could reset them all.** Both wrote the same temporary file: a short one over a long
  one left `settings.json` unreadable, and the next save kept only its own keys. One writer at a time now, a change of
  settings reads and saves in one go, and a save Windows refuses for a moment (a reader, an antivirus) is tried again.
- **Fixed: closing WTFTD during a game data update left the database half new.** Scenarios were gone ("Unknown
  scenario") and that patch never reached *What changed*. The database is now built beside the one in use and takes its
  place only once complete.
- **Fixed: Settings → Uninstall → the app removed nothing under a Windows user name with accents** (`C:\Users\Jérôme`,
  Cyrillic or Chinese names): the script read the paths in the console's code page. It gets them by name now.
- **Fixed: Remove custom vehicle files deleted another tool's file for good.** A `userVehicles` file WTFTD wrote over was
  kept aside but never put back; it now comes back in its place.
- **Fixed: a shared mission code could replace a mission of the same file name** in UserMissions without asking: the
  sharer's file name is no longer kept on import.
- **Fixed: missions named in other alphabets all became `mission.blk`**, each replacing the last ("Тигр", "虎式"): a name
  that isn't plain ASCII gets a short code of its own.
- **What changed, shared in one click**: **Copy for Reddit** and **Copy for Discord** put what's on show (its filters
  too) on the clipboard as Markdown lists, ready to paste: battle ratings mode by mode, every value before → after, new and
  removed vehicles on one line, a vehicle's nation when two share a name. Discord's gets the first lines that fit its
  2000 characters and says how many are left out.
- **Every text in every language**: the 179 texts the 9 other languages showed in English (the weapon editor's help, the
  flight report, the base calculator, the penetration chart) are translated, and the cockpit window follows the app's
  language.
- **Releases link their VirusTotal reports** once the repository has a `VT_API_KEY` secret: the last job of the build has
  VirusTotal scan the three apps and adds the links to the release notes.
- **Fixed: a sound file cut short stopped the alarms' beeps** until WTFTD was restarted (and a held break tone never
  ended), with a volume under 100 %. Its last half sample is dropped, and it plays.
- **Fixed: one vehicle file of a shape not seen before stopped the whole game data update.** That vehicle is left out
  (the update's log names it), the others are built.
- **Fixed: a mission title with line breaks (from a share code) went into the mission as it was**: it's one line now,
  like the other texts.
- **Fixed: custom sights weren't found when Windows' Documents folder was moved** (OneDrive's `Dokumente`, another
  drive): WTFTD asks Windows where it is.
- **Fixed: the stand-ins dialog could open with its button greyed out** after a Repair closed while it ranked: an
  install could only be cancelled until the page was reloaded.
- **Fixed: opening Battle while it was asking the game started a second loop**: lines came twice and the asks piled up
  (Flight data and Test bench had the same flaw).
- **Fixed: removing a mod could delete files another mod put in its place by hand since.** WTFTD notes each file's size
  and time at install and leaves one that changed.
- **Faster**: Flight data with a recording open no longer asks for the whole live trace each second; the Test bench reads
  only the new lines of a recording (95 ms each second for a 3-hour one before); a game data update reads the maps' table
  once, and never runs twice at the same time (a double click started two).
- **WT Live's downloads follow no redirect from its file server either**, as from its download link.

## 0.32.2 - 2026-11-16

- **Fixed: WT Live kept saying *Installed* after the mod was deleted.** A card now says it while what its install put
  in place (the package, skins, sound mod, hangar, missions or sights) is still there; deleted from Mods, My maps or
  the sights, it's offered again.
- **Fixed: "N sights added" counted the whole sight library**, not the sights the pack added.
- **A package's stand-ins can be changed any time**, not only while a file is missing: Mods → Vehicles keeps a
  **Stand-ins (n)** button on a package given some, and the dialog shows what was picked (or left as it is). WTFTD
  keeps the package's files as they came and makes them again with the new picks, so a wrong choice is never final.
- **The stand-ins dialog opens at once**, with a spinner while it ranks the game's files, and its button turns busy
  while the change is applied. The Mods list no longer ranks them on every refresh: with the FA-22+ installed it took
  about 2 s each time (the game's thousands of presets were listed per missing file), now a few milliseconds.
- **Fixed: a mod's own preset could get a far-fetched stand-in** for one shared word (`old_jet_mothership` →
  `alpha_jet_a_m116`): a file that doesn't stop the game now gets one picked only when it shares at least half the
  words of its name, else it's left as it is (still changeable).

## 0.32.1 - 2026-11-16

- **A vehicle package made for an older game gets stand-ins for the files the game no longer has** (the T-65 from WT
  Live names `gameData/FlightModels/dm/metaparts/jet_fighter_metaparts.blk`, gone by 2.61: War Thunder stopped at its
  start, FATAL ERROR "BLK not found"). WTFTD looks at every game file a package's vehicles name (damage model,
  weapons, presets...) and, at install, asks what stands in for each one the game hasn't got, the closest offered
  first (same folder, most words of the name, same number of engines: `1x_engine_jet_fighter_metaparts` for the
  T-65). The damage model's must get one, the game stops without it; the others may stay as they are (they fail
  only when used). A package installed before is marked *Stops the game* or *missing files* in Mods → Vehicles,
  with **Repair** for the same choice, with the game closed.
- **Mods → Sights**: the tank sights in one list, WTFTD's library (from WT Live, a pack's `.zip` or a `.blk`, added
  here too) and those of the game's UserSights folder, which are yours (listed, never deleted). **Delete** takes one
  out of the library; **Open the folder** opens UserSights. The vehicle panel's sight choice follows.

## 0.32.0 - 2026-11-16

- **WT Live in WTFTD (Mods → WT Live).** The mods players share on [WT Live](https://live.warthunder.com/), without
  leaving WTFTD and without an account: vehicles, skins, sounds, missions, sights and hangars as cards (picture,
  author, date, likes, downloads, size), newest, most downloaded or best rated, searched by tags, more as you go. A
  click opens a post (its pictures, what its author wrote, as plain text): a click on a picture shows it full size (the
  arrows or the arrow keys for the others), and **Open on WT Live** shows the post in your browser. **Install** downloads its file from WT
  Live's own servers and puts it where it belongs, with the same checks as a `.zip` you pick: a vehicle package, a
  skin or a sound mod as in the other Mods tabs, missions into My missions and My maps (as Import does), sights into
  the sight library, a hangar into the game. The card then says *Installed*.
- **Hangars (Mods → Hangars).** A custom hangar (from WT Live, or a `.zip`) installs its files into the game (its
  terrain under `content/pkg_local`, its hangar file at the top), never over one of the game's. WTFTD doesn't touch
  `config.blk` for it: the install and the Hangars tab give the `hangarBlk` line to add yourself, with **Copy the
  line**. **Delete** takes the files back, with the game closed.
- **Fixed: closing a message threw an error** in the page's console (harmless).

## 0.31.0 - 2026-11-15

- **The weapons of the vehicle packages you installed go on any aircraft's pylons** (the J-50's PL-15 and PL-10, the
  F-22 free flight's missiles and guns, the CL-1201's bomb): **My weapons** lists them under their package, with their
  category, guidance and mass, **View in 3D** and **Modify** (your own version of one, as of a game weapon), and the
  pylon picker offers them in a group of their own. The install message names them. Their containers and bays, and
  the tanks' and ships' weapons, stay out. Removing a package says which of My weapons and saved loadouts carry its
  weapons: WTFTD leaves those pylons empty from then on.
- **Fixed: a package's tank had one round and no reload in its own test mission** (the T-14 in its test drive): with
  no shells picked, WTFTD emptied the mission's ammo slots, and a mod's vehicle has no load of the game's to fall back
  on. A mission played with its own vehicle and nothing picked now keeps the shells it gives (checked in game: the
  T-14's 20 3BM42, 5 ATGM and 10 HE-VT), and a package's tank keeps its load on any map: the shells its package's
  missions give it, read at install (else its gun full of its own shell, as many as its file says it carries).
- **Fixed: an imported mission that imports a file of UserMissions loaded and went back to the menu** once that file
  was gone (the T-14's test drive imports `UserMissions/template/testflight_template.blk`, which deleting the
  package's missions takes out of the game). WTFTD now keeps a copy of what such a mission imports, when it imports it
  (from a package or a .zip), and writes it beside the mission it makes (`UserMissions/<mission>.imports/`, which goes
  with that mission). A mission imported before, whose file is gone, is refused with a message saying which file it
  needs instead of sending the game back to its menu: install its package again, or import it again. A .zip whose
  templates have no player of their own imports its mission instead of being refused whole.
- **A package's vehicle that the game won't draw is told** (the Ratte): its 3D model is in the format of an older
  modding kit, which the game replaces with an empty one ("old dynModel format detected (replacing with stub)" in its
  log), so the vehicle is invisible in battle although it drives. The install message says so, and Mods → Vehicles
  marks the package *Invisible in game*. Only the mod's author can fix it, by exporting the model again with the current
  kit. A package installed before keeps no mark until it is installed again.
- **Delete several created missions at once**: in My missions → Created in the game, tick them (or *All*), then
  **Delete (n)** and a second click to confirm.
- **My missions → Created in the game also lists the vehicle packages' missions**, as the game shows them among the
  user missions: their title (from their `locName`, as in game: "[T-14] Test Drive"), their package, **Load** for
  their vehicle, and the bin, which takes that one mission out of the game (the vehicle stays; the folder's texts go
  with its last mission). Imported missions get the same titles in My missions.
- **Fixed: deleting a created mission left its texts** (`usr_<mission>.csv`) in the game's UserMissions folder; those
  left before are cleaned up.
- **Fixed: the overlay showed in the hangar with the F-15EX.** The game shows it at 3 km/h with fuel in its tanks: out
  of a battle, an aircraft whose engines are stopped and that is slower than 30 km/h now counts as on show too.
- **Skins for several vehicles** (checked on five shared skins: F-4 MECHA2077, F-15 Ellen, F-14 New Jersey, T-90A,
  Go 229): a skin with a `.blk` named after each of several vehicles is for all of them, as the game reads it, without
  asking. It shows in each one's panel, and in Mods as its first vehicle and how many more (all of them under the
  pointer). A skin whose flat textures pack a thousand times isn't refused any more: the archive as a whole is what's
  checked against a zip bomb. Plain 8192-pixel textures (256 MB) are read at 4096 in the 3D view.
- **Mods → Vehicles lists a package in a few words**: two of its vehicles and how many more (the CL-1201: "CL-1201,
  [CIWS] ×4 +3"), all of them under the pointer; the install message names only that package's.
- **Several mods at once.** **Install .zip files** (in any of the Mods tabs) takes several archives at once, and
  archives dropped on the Mods view install too: vehicle packages, skins and sound mods mixed, each told from its files
  and put where it belongs, one after the other (a skin WTFTD can't place asks, then the next one goes on; one that
  fails says why and the others still install).
- **A package never replaces what's in the game: it goes in as a copy.** A vehicle named like one of the game's (the
  FA-22+'s Su-33) goes into a folder of the package's name (`fa_22_2/su_33`), with its flight model reachable from
  there, and the package's missions fly that copy; 3D models and textures named like ones in the game (the F-22 free
  flight's `su_33`, `f_14d`, `empty_glass`) are renamed in the package's own files, same length, and what names them
  follows. The game's own vehicles, models and textures stay as they are; the install says what was copied. Such
  packages used to be refused.
- **More vehicle packages install, read as the game reads them** (checked on the CL-1201, the Ratte, the T-14 and
  the F-22 free flight): a vehicle file that includes one of the game's and changes it (`include`, `@override`,
  `@delete`), numbers written in quotes, comments inside comments, a byte order mark; a package without its `content/`
  folder (`pkg_local` at the top, as its README says to copy it); a vehicle in a folder of its own
  (`units/tankModels/p1000_ratte/...`), which WTFTD's missions name as the package's do; `.png` pictures (a HUD's). A
  file that names no model isn't taken for a vehicle, two vehicles of the same name are told apart by their id, and
  only real missions count as a package's test missions.
- **3D view of more mods**: models in an older layout whose parts list their meshes (the Ratte's), tracks packed with zstd, and a
  camouflage whose name doesn't say camo (the T-14's).
- **Pictures for mods.** A package's vehicle (the J-50 and the like) and each skin now get a picture of their own in
  the lists, as the game's vehicles do: WTFTD draws it once with its 3D view, in the background (as it starts and after
  an install), and keeps it in its cache. A skin whose files change is drawn again; one none of whose textures can be
  drawn keeps its vehicle's picture.
- **3D view of a mod's vehicle.** The 3D view reads the packs made with the game's modding kit (`GRP3` models,
  version 3 texture packs, packed with zstd) and the materials such a model carries: the J-50 shows with its textures.
- **Sound mods install with the game running too**: heard from its next start. Removing one and the *Use sound
  mods* switch still wait for the game closed (it may use the banks, and writes `config.blk` back as it exits).
- **Top menu**: My missions now comes before Weapons (Vehicles, Maps, My missions, Weapons, In flight); the bar
  with your vehicle and map shows in My missions too.
- **Vehicles of their own (mods).** The **Skins and sounds** tab becomes **Mods**, with a **Vehicles** tab: a custom-vehicle package (a `.zip` with
  `content/` and `UserMissions/`, as players share them) is installed into the game as its README says, even with the game running (it's there after a
  restart; removing waits for the game closed), only under `content/pkg_local`, `content/pkg_user` and `UserMissions`, and **Delete** takes it all back. Its vehicles
  join WTFTD's, labelled *Mod*: their breaking limits come from their own flight model (alarms, My overlay), and they
  go onto any map, their missions naming them as they are. Its test missions are imported like game missions.
- **Fixed: an imported mission's texts didn't show in game.** The game reads them from `usr_<the mission's file
  name>.csv`: they now follow the name WTFTD gives the mission. Create the mission again to get them.
- **Import a game mission.** **Import** (My maps, My missions) now also takes a War Thunder user mission, as players
  share them: its `.zip` (or its `.blk`), picked or dropped on the window. Each mission in it is read and checked (WTFTD
  runs nothing of it) and gives three entries: the mission as its creator made it in **My missions**, its map (targets,
  zones, rules, texts) in **My maps**, marked *imported*, and the vehicle its creator gave the player, with its preset
  and ammo, in **My vehicles**. The map then plays with any other vehicle (only the player's changes), and the vehicle
  on any other map; a vehicle you don't own drives through custom vehicles. The mission's `.csv` texts go into the
  game with it. Imported again, a mission replaces its entries; another mission under the same file name is kept apart.
  With the mission's ammo unlimited, its vehicle gets the game's load (not the few shells the mission sets). A mission
  on a map the game doesn't have (a terrain of its own) is refused. Its map and mission can't be shared (a friend's
  WTFTD hasn't got it: send the `.zip`), and once none of its entries is left, its copy goes.

## 0.30.2 - 2026-11-15

- **My overlay: the weapons a line carries.** A line showing the G limit, the G load (its gauge too), the mass or
  thrust/weight has **Weapons, kg**: their mass counts in the aircraft's for that line and its alarms (Try too). The
  game doesn't send it, so loaded the G limit read high and the wings broke before the alarm. One line per loadout, or
  an overlay per aircraft, each keeps its own; curves and logs stay without weapons.
- **My overlay: the lines stand apart.** Each line is a card of its own, more spaced and framed, with a bar on its left;
  the one being edited is lit, so its settings and alarms are easy to tell from the next line's.

## 0.30.1 - 2026-11-13

- **Fixed: custom vehicles didn't load on Linux.** Their files now go to `content/pkg_*/gamedata` in lower case, like
  the game's own: the Linux client tells cases apart and missed `gameData`. The same on every system (checked on Windows
  with an F-14D on custom pylons); an old copy written as `gameData` is replaced. Found and fixed by Adams-Galaxy.

## 0.30.0 - 2026-11-12

- **The overlay in a battle: from your spawn to your death.** It shows from the spawn and stays, stopped on an airfield or
  the game paused, until you're shot down or crash, leave or switch your aircraft (modes with respawns), or the battle
  ends. Your marker on the game's map tells it, read once a second; until it has shown in the battle (and if a mode
  hides it), a flight starts when its numbers move.
- **Fixed: the overlay showed before a spawn.** While you choose a vehicle, the game first flies a stand-in aircraft
  (`dummy_plane`), then shows the one you chose, its numbers frozen until the spawn: WTFTD took them for your flight.
- **Fixed: the overlay hid when stopped, and stayed or came back blinking after a death.** A stop at 0 km/h ended the
  flight, and a wreck reading 0 km/h now and then started one over. It now hides once you're shot down or crash, until
  the next spawn; to keep it on the wreck as before: My overlay → Behaviour → **Keep the overlay once shot down or
  crashed**.
- **Vehicle comparison: everything the game files give.** The table now reads in sections (Battle rating, Performance,
  Flight model, Firepower, Protection, Optics and night vision, Radar, Warning and countermeasures, Avionics, Crew,
  Economy), a bar marks the rows where the vehicles differ, the best value is highlighted only where values differ, and
  the vehicle columns share the width equally. New rows: search and tracking radars (detection range, scan zone,
  look-down, track while scan, surface search, modes such as IFF, BVR lock, SARH, datalink, frequency bands), IRST and
  ESM, radar warning receiver (range, bands, lock and launch warnings), missile and laser warning, countermeasure charges
  and automatic countermeasures, sight zoom and night vision of each seat (thermal or infrared, generation), rangefinder,
  automatic target tracker, stabilizer, gun depression / elevation, autoloader, main gun ammunition, guns with their
  count and rounds, active protection, smoke grenades and engine smoke screens, crew seats, gears, the airframe's limits
  (speed, Mach, gear, angle of attack, empty mass, fuel, engines), maximum weapon load and ships' fire directors. They
  are summed up as the game's own X-ray card does, and follow **Stock / All upgrades** (a module's thermal sight or
  rangefinder is left out of a stock vehicle). New stat on vehicle cards: vertical aiming speed (tanks); ships show
  their engine power. Ships' radars are named. The game database is rebuilt once to add them.

## 0.29.0 - 2026-11-11

- **Linux**: WTFTD runs on Linux (x86-64). Download `WTFTD-<version>-linux.tar.gz`, unpack it and run `./WTFTD`, or run
  it from source with `python3 -m wtftd`. It finds the game installed by Steam (also the Flatpak or Snap Steam) or by
  Gaijin's launcher in `~/WarThunder`, keeps its files in `~/.local/share/WTFTD`, opens in its own window with Chrome,
  Chromium, Edge or Brave (in the default browser otherwise, Firefox included) and starts War Thunder through Steam or
  its launcher. Flight data and the Test bench work there too: they read the game's own page (port 8111) as on Windows,
  and the game's button at the top says whether War Thunder is running (its `aces` process). Settings' *Launch War
  Thunder when WTFTD opens* and Steam's launch line work there too: from Steam, WTFTD runs as a user service
  (`systemd-run`), apart from the game, so that Steam counts only the game's time. My overlay, the alarms, the fighter
  HUD, the minimap and the cockpit window work there too: see-through X11 windows drawn with cairo (X11, or XWayland on
  a Wayland session, with a compositor), sounds through PulseAudio or PipeWire (else ALSA's `aplay`), keys from X and
  joystick buttons from `/dev/input/js*`. On a Wayland session My overlay warns that a full-screen game may stay above
  it. The app window reopens where it was closed, can start minimized and close with the game, and a second WTFTD
  started brings it forward (through X11: the browser opens on XWayland for it). The notification area stays Windows
  only: its icon needs a D-Bus service the standard library can't offer.
- **Downloads named by their system**: `WTFTD-<version>-windows.exe`, `WTFTD-<version>-macos.zip` and
  `WTFTD-<version>-linux.tar.gz`.

## 0.28.2 - 2026-11-11

- **Fixed: the overlay could stay under the game.** Started before War Thunder (with it from Steam), its windows were
  shown but the game, going full screen under DirectX 12, ended up above them: nothing on the screen. They now go back
  on top every second.

## 0.28.1 - 2026-11-08

- **A gauge's length and step**: with *Gauge* or *Value and gauge*, a line sets its gauge's **Blocks** (1 to 40) and
  **Step** (% each block is worth): 20 blocks of 5 % for a finer one, 12 of 10 % to see past 100 %. Changing the blocks
  keeps it full at 100 % until a step is set. Written by hand: `{turn_pct:bar20/5}`.

## 0.28.0 - 2026-11-08

- **Turn time against the aircraft's reference**: the game's card gives each aircraft's best turn, without and with WEP
  (980 of 1,234 flight models). New values for lines, alarms and curves: **reference turn time** (the WEP one while a
  throttle is past 100 %) and **turn, % of reference** (the reference over this turn's time). The game data is rebuilt
  once.
- **Gauges in a line, by buttons**: a line showing a value with a limit or a reference (speed, Mach, gear, flaps, G,
  angle of attack, turn, fuel) has **Show: Value, %, Gauge, Value and %, Value and gauge** under its text, which writes
  the line for you; a gauge is ten blocks, full from 100 %. Written by hand: `{name:bar}`. It replaces *Limit shown as*.
- **Tidier line and alarm settings**: each alarm folds into one line that says what it does (*red 85 % · beep 93 % ·
  continuous 100 %*) with *Test*, *Try*, *Edit* and its bin; *Edit* opens it in three groups, **When it goes off**,
  **Sound** and **Look**, short labels and every field the same width, each switch before what it turns on.

## 0.27.0 - 2026-11-08

- **Overlay: every alarm lives on its line.** Under each line of *My overlay → Lines*, its alarms (up to six), added from
  **Add an alarm**: one of the aircraft's limits (airframe, gear, flaps, and now **G load** and **angle of attack**) in %
  of it, or a condition on any value. Each has its **Red from** and **Beeps from** thresholds, its beeps closing in up to
  one continuous sound at the break (100 % of a limit, or **Continuous at** a value; spaced by the **Gap at the
  threshold**, 700 ms by default), its sound, its own **colour** (the last alarm on wins: orange first, then red), the
  parts of the line that **flash** (name, value, unit) and their **Flash cycle** (empty: with its beeps, so the flashes
  close in with them; in the alarm's colour from each beep for half the beat at least, steady once the sound is
  continuous). A flashing part is never hidden: out of its turn it takes the line's colour, so its value stays readable
  instead of jumping when it comes back. Its **Repeat every**, **Only after** (it must last that long) and
  its **glow around the screen** (in its colour, its depth, flashing or not). The *Alert colour with* menu, the Alarms
  tab's settings, the overlay's own glow, repeat and flash cycle are gone: that tab is now **Sounds** (volume, output);
  an alarm without a repeat of its own beeps every 300 ms. Saved overlays move over once: each line gets the alarm it
  followed, as it was set, every alarm the glow if it was on, and G load and angle of attack get lines shown **During
  its alarm** (a new *Shows* choice).
- **Limit shown as, per line**: a line following one of the aircraft's limits shows it as its value against the limit
  (*640 / 700 km/h*), in % of it (*91 %*) or both, chosen in its own row next to *Shows*. The choice above the lines,
  for all of them at once, is gone.
- **Try each alarm**: **Try**, next to *Test*, gives the alarm a slider of the value it follows (its limit's %, or its
  value), from quiet to past its break. Moving it shows the overlay on your screen as it would be at that value (the
  line's speed, Mach, G, AoA or fuel follow it, red, flashing, its glow) and beeps as in flight, closing in, after its
  delay; only that alarm reacts. In flight too: the value moves in your flight, on your aircraft's limits, and an alarm
  of the flight that comes on wins over the trial. An alarm's own sound file is paced by its length, so a long one no
  longer starts over and over. **Stop** ends it, and so does leaving the page.
- **G load and angle of attack limits** from the flight models: the G that breaks the wings at the mass flown (without
  weapons: the game doesn't tell their mass, so loaded the limit reads high), the critical angle of attack between flaps
  up and full flaps. New values for lines and curves: G limit, negative G limit, G load and AoA in % of their limit,
  critical AoA. The game data is rebuilt once.
- **A real continuous sound at the break, and its point yours**: past the break the beeps used to follow each other with
  small gaps; now one sound is held without any (a tone of whole waves, looped by Windows; a sound file of yours looped),
  until the value drops back. An alarm on one of the aircraft's limits sets where that is: **Continuous at (% of
  limit)**, 100 % at first.
- **Beeps on their exact pace**: they could only come with a reading of the game (every 100 ms), so each gap was rounded
  up to the next one and the beeps closed in by jumps (0.30 s instead of 0.22 at 99 % of a limit). A bell of its own
  now plays them on time, in flight and when trying an alarm, whose first beep no longer waits up to a second.
- **Gear and flaps torn off**: past their breaking speed, their alarm goes quiet until the next spawn.
- **WEP left** (aircraft with water or methanol injection): time of WEP left, counted from the spawn while a throttle is
  past 100 %.
- **The aircraft's sheet in the overlay**, while a key is held: its speed limits, gear, flaps, G and AoA limits at this
  mass, WEP time, take-off rockets, mass.
- **A text block can show the game chat or the battle log** (its last lines), and any block can have a **title**.
- **Keys**: a mouse button (middle, side buttons) or a joystick button works too; a **key for the next overlay** goes
  through your overlays until the next spawn.
- **Fixed: the overlay showed in the hangar** with some aircraft (Swiss F/A-18C, F-2A ADTW): they carry fuel there,
  which made the hangar look like a flight. Standing still without a map loaded is now always the hangar.

## 0.26.0 - 2026-11-08

- **A mission's own difficulty, each setting changeable.** The *Mission* window picks Arcade, Realistic or Simulator, or
  leaves the choice to the game at launch as before. Once one is picked, the settings of the game's *Custom* difficulty
  window show, filled with the game's preset for the kind of vehicle (aircraft, tank or ship), and each can be changed on
  its own: Realistic with the lead marker, for example. ● marks a setting changed from the preset, *Reset* brings the
  preset back. The game then no longer asks at launch, and the mission keeps these settings. The game's web interface
  setting isn't offered: WTFTD needs it. The game data is rebuilt once to read the presets.
- **Several custom loadouts per aircraft.** Above the pylon grid, **Save** keeps the Custom row under a name, **+ New**
  adds another one (a copy of the Custom row), **Rename** and the bin act on the one being edited. Saved loadouts are rows
  of the grid under the Custom row: click one to load it into the Custom row (unsaved changes there come back with *Undo*),
  or drag its pylons onto the Custom row. *modified* shows until the changes are saved. They are kept in
  `user/loadouts.json`, apart from My vehicles; a mission uses the Custom row as before.
- **Custom pylons: drag and drop.** Drag a pylon from any row onto a pylon of the Custom row to copy it there; hold Ctrl
  to swap two pylons of the Custom row. A weapon that isn't an option of the pylon it lands on goes there as a
  non-standard weapon; an option holding several weapons (a tank with bombs) only goes where the same weapons are offered.
- **Custom pylons: the weapon list opens right under the Custom row**, above the official presets, instead of below all
  of them; it stays in view when the pylons scroll sideways.
- **Full-screen vehicle panel** (the button next to *Close*): the panel covers the window with every step open at once,
  the vehicle on the left, the loadout in the middle (all the pylons without scrolling sideways) and the other steps on
  the right. A part taller than the window scrolls on its own. Esc, the same button or another tab brings back the side
  panel; the choice is kept for the next vehicle.
- **My vehicles says how many the filters hide.** The list follows the sidebar's filters while its tab counts every saved
  vehicle; a line under the list now gives the number hidden, so 2 on the tab and 1 in the list no longer looks like a bug.
- **Fixed: Enter in a name box cancelled it** (Save to My vehicles, map variants…): it now saves, like the Save button.
- **Fixed: after a rebuild for a new WTFTD, the page kept the old data** until it was reloaded by hand (names of new
  things showed as raw keys): the game's version was the same, so the page thought it was up to date. It now reloads, or
  offers *Reload* while a vehicle panel is open.

## 0.25.4 - 2026-11-05

- **WTFTD opens with War Thunder from Steam** (Windows): Settings gives the line to paste in Steam's launch options for
  War Thunder (*Copy*). Steam then starts WTFTD with the game's own command line: WTFTD starts the game, opens (or brings
  forward the one running), and waits for the game to close, so that Steam still counts your play time. WTFTD doesn't
  touch Steam's files: emptying the field in Steam stops it.
- **War Thunder can start with WTFTD** (Settings, App window, off by default; Windows): when WTFTD opens and the game isn't
  running yet. Started from Steam, the game is already on its way: it isn't launched twice.

- **What changed compares your game with the dev server**: *Compare with the dev server* downloads the community datamine
  (about 1 GB the first time) and builds its newest version apart, in its own process and its own folder, in a few
  minutes; it then shows as one more entry, *Dev server … ↔ your game …*, with the same tabs. Your game data and your
  patch history stay as they are. The datamine follows the dev server while one is open (2.60 against the game's 2.59 on
  2026-11-05); *Update* and *Remove* are next to it. With the datamine as the game data's source there is nothing to
  compare: it's offered when WTFTD reads your installed game.
- **The datamine as the source, ahead of your game, is said**: a banner tells that its vehicles and BRs are the dev
  server's, with a way to read the installed game instead.
- **Your game's data and the datamine's, both kept, switched at the top**: the Data button says where the data comes from
  (*your game*, *datamine*, or *dev server (datamine)*) and opens a menu with both, their version and date; one click
  switches at once, nothing rebuilt (the two folders swap places). The one missing is built apart on request, whichever
  source the app reads. In Settings, *Game data* is two boxes to tick, one or both: saving builds the one ticked apart and
  removes the one unticked (the one in use once the app has switched to the other); which one is in use is picked at the top.
- **The game's pill at the top says whether War Thunder runs** (green *Game running*, red *Game closed*, checked every 5 s)
  and, closed, launches it with a click: it replaces the *Launch War Thunder* button. The Data button shows its menu's
  arrow, and both stay on narrow screens, smaller, instead of going away.
- **The datamine isn't always the dev server's**: it follows the newest version there is. *Dev server* is only said when
  it's a whole version ahead of your game (2.60 against 2.59); a patch ahead is a patch you haven't installed, behind is no
  dev server open.
- **What changed**: a new vehicle shows its flag, type and BR even when only the dev server has it.
- **A dev server client as your game is recognized** (Gaijin's markers: a `matchingdevmode` file in its folder, or
  `curCircuit "dev"` in its `config.blk`, read only and that key alone): the Data button says *your game · dev server*, a
  patch built from it says *dev client*, and What changed doesn't offer to download what your game already is.

## 0.25.3 - 2026-11-05

- **BR filters go up to the highest BR in the game data** (15.0 now): they stopped at 14.3, written in the code. A
  filter set to the whole range stays whole when the top goes up.
- **What changed reads better on a big patch**: one row per vehicle, weapon or shell instead of one per value. Battle ratings
  show AB, RB and SB side by side, before, after and by how much (a mode that didn't move shows its BR, greyed), with how
  many vehicles went up and down; other changes are listed together under their vehicle. Groups count vehicles, not values,
  and are tabs instead of folding lists; the tabs and the table's headers stay in view while you scroll.
- **What changed compares every value of the missiles, bombs, rockets and torpedoes**, not only the Weapons tab's columns:
  drag, seeker field of view, fuse delay and arming distance, thrust and burn time of each stage, the IRCCM type, and every
  other number or switch of the weapon's file (how it looks and sounds left out). The best known have a name, the others
  show where they are in the file. WTFTD keeps them in `data/weapon_values.json` (3 MB) from this version on: the data is
  rebuilt once, and the next game patch is the first one they show for.
- **Starting WTFTD while it runs brings it to the front** instead of a second copy (a second server, a second overlay, and
  a page on another port that lost its settings). Started while it's closing, the new one waits for its port. On macOS,
  its page opens in the browser.
- **With automatic updates off, WTFTD says when the game was patched**: a banner offers *Update now*, so the BRs and
  everything else follow the game. It only looks at the installed game's files; with the datamine as the source, nothing
  is checked on the network without automatic updates.

## 0.25.2 — 2026-11-05

- **Minimap**: each kind of mark has its own size, from 50 to 400 % of the usual one: your aircraft, your allies, the
  airfields, and the zones and bases (My overlay → Minimap → *Size of the marks*).

## 0.25.1 — 2026-11-04

- **Minimap**: allied aircraft and allied AI units (vehicles and ships, the AI in an air battle) each have their own switch,
  both off by default. The game doesn't say who's an AI: they're told apart by what they are.
- **Minimap**: easier to read on the map. Each mark has a dark edge, aircraft and vehicles are bigger, and the map is
  darkened, 30 % by default (*Map darker*, from 0 to 80 %).
- **Minimap**: airfields show big enough to see: a runway is drawn at least a tenth of the minimap long, and thick, along its way.
- **Minimap**: the map's picture came sometimes never when WTFTD was started during a battle. It's read from memory now, no
  file another WTFTD still closing could hold, and asked again every 2 seconds until the game gives it.
- **My overlay's text reads on a light sky**: Windows draws it now (GDI+), with smooth letters and, when no outline is set, a
  soft dark halo round them; backgrounds are truly see-through instead of dotted. Tk drew it against a colour made
  transparent, which left ragged edges.

## 0.25.0 — 2026-11-04

- **Minimap** (My overlay → Minimap, Windows): the game's own map in the overlay, bigger than the game's and zoomable around
  you (×2, ×4, ×8), square or round, north up or your nose up. Your aircraft glides smoothly between the game's readings, with
  its trail if you want it; what never moves shows too (airfields, capture zones, bases), with the distance and heading to
  your nearest airfield. Your allies if you turn them on, told apart by their colour: the game doesn't say a unit's team.
  **Never an enemy**: the game's map data also lists the ones it has spotted, and they're dropped as soon as it's read. Off by
  default; its place, size and opacity are its own. Windows draws it (GDI+): the map turns with you and shows as the game
  sends it, JPEG or PNG.
- **My overlay**: the text blocks and the minimap are placed and resized on the picture of your screen, by dragging them and
  by the grip in their corner.
- **The app window reopens where you closed it** (Windows), at its size, maximized or not, on the same screen, at once rather
  than somewhere it then leaves. Edge lost it: it keeps an app window's place under its address, and the dots of 127.0.0.1
  broke that. WTFTD keeps it now, in `user/window.json`; a place on a screen that's gone is left for the default one.

## 0.24.0 — 2026-11-04

- **Fighter HUD** (My overlay → HUD, Windows): a fighter's head-up display over the game, from your own aircraft's numbers:
  heading, a pitch ladder that turns with the bank, the flight path marker, speed and altitude, vertical speed, G, Mach, angle of
  attack, throttle and fuel. Three styles picked by the aircraft's nation, **American / NATO** (knots and feet), **Russian** and
  **Chinese** (km/h and metres); the other nations get the NATO style, and any aircraft can have another one. Its words follow the
  style (English, Russian, Chinese) or the language you pick. **Off by default**: turn the overlay on, then HUD → *Show it*, on jets
  and helicopters or always. Units, colour, size, place and each part are yours. One place for the cockpit view, one for the
  outside view, and a key to switch them: the game doesn't say which view you're in. A speed alarm lights the speed. It reads the
  game about 40 times a second and draws between readings, so the scales scroll smoothly. Where the game sends no pitch or bank
  (the J-16 and other aircraft without an artificial horizon), they're worked out from the climb, the angle of attack, the roll
  rate and the turn: within a degree most of the time on a recorded F-15A flight. It isn't lined up with the game's horizon: the
  overlay can't know where the camera looks.
- **Cockpit window**: a HUD button fills it with the same HUD, for a second screen.

## 0.23.1 — 2026-11-01

- **Fuel time, consumption and range in the overlay** follow the throttle in seconds instead of half a minute: about 4 s when
  the afterburner lights, 9 to 18 s when it's cut. They also hold steadier in cruise.
- **Hide the overlay while the aircraft is unknown** (My overlay, Behaviour): nothing shows until the aircraft is recognised.
  Off by default. Set it on the overlay for all aircraft, the one an unknown aircraft uses; your own lines' alerts still sound.

## 0.23.0 — 2026-11-01

- **Challenges** (My missions menu): scored missions for the picked vehicle, each with a goal in the game's objectives, a timer
  and a real win or failure. Tanks: firing range at known distances, moving targets, waves. Aircraft: a course of gates against
  the clock, bombing, waves of fighters, missile evasion. Helicopters and ships: their own range. Pick a map and a difficulty,
  create the mission as usual, no cheats. Your best time by challenge, vehicle and difficulty comes back in the tab while WTFTD
  is open, from the game's local data on your own mission, exact when the game saved a replay. A result creates the mission again
  in one click, a challenge goes in a share code, and finished ones show in My battles with the test missions. Nothing of it
  has been played yet: the in-game checklist has the list. The game's race triggers are left out: only its multiplayer missions
  use them, so the gates are its single missions' waypoints.
- **My battles** (In flight menu): your own battle history, read from the replays the game saves on your PC. Date, map, game
  mode, vehicle, result, time played, kills, deaths, assists, score and damage, newest first; totals (battles, win rate, kills
  per death, time played) and a summary by vehicle for what the filters show. Filter by game mode, vehicle, map, dates and
  result. A vehicle opens its panel, a map opens that map. Test drives and missions stay hidden behind a switch. Only your own
  line is read out of a replay: nobody else's name or numbers are kept or shown. Replays are read once, then the page opens
  at once. Needs **Autosave Replays** in the game's options; the game keeps the last 100, so older battles leave the list.
- **Your stats in the overlay** (My overlay, values *My stats*): kills per death, win rate, battles, kills and deaths from My
  battles, and kills, deaths and kills per death of the battle under way, counted from the battle log lines that name you. They
  go in any line. Only your own: nobody else's numbers. Data schema 31 (the battle log's verbs in every language): the data is
  rebuilt once.
- **Crash detection**: your name now comes from your replays, so a break-up in the air stops the alarms the first time too, not
  only after a first crash has shown which name is yours. It also stands in the top bar, like an account name, after your
  squadron's tag if you have one: a click opens My battles.
- **Teamkills** (My battles): the teammates who shot you down, how many times, when and where. The game's log doesn't mark a
  teamkill: it says who shot you down, then your replay says which team they were on. So it counts from now on, not on past
  battles, and takes My overlay on and Autosave Replays. This is the only other players' name WTFTD keeps: enemies are dropped,
  and it stays on your PC.
- **What changed** (Vehicles menu): a real comparison between two game versions. Each time the game data is rebuilt for a new
  version, WTFTD compares the old database with the new one and keeps the result, because old versions can't be rebuilt: the
  official notes list the key changes, this shows everything that moved in the numbers. One patch at a time, newest first, with
  counts on top, then new and removed vehicles, battle ratings, performance, costs, ammunition, loadouts and weapons, the items of
  the Weapons tab, maps and scenarios. Each row gives the old and the new value, in colour only where better is really known.
  Filter by name, nation, vehicle type, game mode for battle ratings, and your favorites and saved vehicles. A vehicle opens its
  panel, a weapon its row in the Weapons tab, a map its map. The update banner links to it with the number of changes, the sub-tab
  counts what you haven't seen, and a vehicle's panel says so when it changed in the latest patch. It starts with the next game
  update: nothing can be compared before. The last 30 patches stay in `user/patches.json`, so a rebuild or removing the cache
  leaves them; *Your settings and library* in Uninstall removes them. Going back to an older version after changing the data
  source is marked as such, not shown as a patch.
- **Economy**: what a vehicle costs and earns, in the screens you already use. The vehicle panel has an Economy block: research and
  purchase cost, repair cost stock and with all upgrades, Silver Lions and Research Points rewards, free repairs, for the AB / RB /
  SB mode you choose there or in the filters. The numbers sort and filter like the other stats, stand in the comparison with the
  best one marked, and What changed lists them. The research path shows each vehicle's Research Points reward. They are worked out as
  the game's own card does, rounding included, and match the official wiki on the 26 vehicles checked. A premium vehicle's reward
  includes its premium bonus: the wiki's 2 x 172 % is 344 % here. No estimate of battles to research a vehicle, and no repair bill in My
  battles: a replay doesn't say what was earned or paid. Data schema 33: the data is rebuilt once.
- **My hangar** (Vehicles menu): what you own, your lineups and what to research next. The game doesn't tell the app what you own, so
  you mark it: one click on a card, in the tree or in the vehicle panel, or a whole rank or nation at once in a table of what you own,
  with Undo. Vehicles found in My battles are offered, never marked for you. An *Owned only* filter joins the others, and the tree shows
  what's yours at a glance. **Lineups**, named, per nation and game mode, from what you own or from any vehicle if you're planning: the
  rating they play at, what they can meet, by the official wiki's Matchmaking page (the highest vehicle, the Air Arcade average, the
  aircraft chosen in Air Realistic, the naval limit, and Simulator's own lists), a warning on a vehicle 1.0 or more below the top, as the
  game warns in a squad, and the total repair cost and rewards. A vehicle opens its panel, and Test drive creates its mission. **Research
  plan**: goals in order, with the research path minus what you own, and the RP and SL left. No estimate of battles: a replay doesn't
  say what was earned. Custom vehicles in Settings list what you own first and warn about a host that isn't, and What changed's *my
  vehicles* filter includes the hangar. It's kept in `user/hangar.json`, and goes with *Your settings and library* in Uninstall. A file
  nothing can read is kept aside as `user/hangar.bad.json`, and the app says so.
- **Skins and sounds** (Vehicles menu): your skins by vehicle, in a page and in each vehicle's panel, installed from a `.zip` or a folder you
  pick, removed, and shown on the vehicle in the 3D view from their `.tga` or `.dds`. WTFTD works out the vehicle from the skin's files
  and asks when it can't tell. Sound mods install from a `.zip`, with a clear on/off switch, off by default. Turning it on adds one
  line to the game's `config.blk`, `enable_mod:b=yes`, and no other byte; a copy of the file stays in `user/`, turning it off puts the file
  back, and it's refused while the game runs, which may write the file as it exits. This is the one setting of the game WTFTD changes,
  only on request, and the README and `SECURITY.md` say so. WTFTD doesn't browse or download mods. Archives are untrusted: paths that leave
  their folder, links, executables and scripts, oversized or over-compressed files refuse the whole archive, and nothing is written
  outside `UserSkins` and `sound/mod`. What you installed by hand is shown and never touched. Uninstall has a part for this.
- **Vehicle name in the overlay** (My overlay, value *Vehicle name*): a line can show what you're in, aircraft, helicopter, tank
  or ship, by the name the app gives it, in your language. A custom vehicle shows its real vehicle's name. What the app can't
  recognise shows the id the game gives. It's your choice: the default lines don't have it.
- **No more sound for an unknown aircraft**: the overlay still says so, in words, and only real alarms make a sound.
- **Glow colour** (My overlay, Glow): the glow around the screen can have its own colour, for all aircraft or per aircraft or
  type. Until you pick one it stays the alert colour, so nothing changes.
- **Test bench** (In flight menu, Windows): hard numbers instead of the stat card, measured in the game. Pick an aircraft or helicopter,
  from the page or a button in its panel, a loadout and the fuel, then a test: top speed, climb, sustained turn, acceleration, hard turn,
  stall speed. WTFTD writes a user mission for it (air start at the right height and speed, clear weather, an open map, nobody else), with the
  test in its description. You fly: no key or input of any kind goes to the game, the app only reads its local data. While you fly the page
  says what to do and what holds (throttle, gear, flaps, bank, height, speed); when you leave, it finds the valid stretches of the recording by
  itself and says why it refused the rest. Results are saved by aircraft, loadout and game version in `user/bench.json`, as curves in the look of
  Flight data: top speed by altitude, climb by altitude, turn time by speed, several runs laid over each other, with the stat card next
  to them. *Compare* gets measured rows, the vehicle panel a quiet Measured block, and a run opens in Flight data with its report and Tacview
  file. Each result states its fuel, loadout, altitude and modifications; a custom vehicle or a run with cheats is marked as not comparable
  and stays out of Compare. Helicopters get top speed, climb and acceleration. Not flown in the game yet: see the checklist.
- **Translations**: the research path, research cost and purchase cost are now translated in every language.
- **Motor burn** (Weapons): read from the motor format the game now uses for more and more missiles, such as the R-60 from 2.60 on,
  which had lost the value. Data schema 32: the data is rebuilt once.

## 0.22.1 — 2026-11-01

- **Security**: a shared map or mission could run a script in the app when opened in the scenario editor. Its values are now
  checked, and the page only runs the app's own scripts. **Update, and don't import a share from someone you don't trust in an
  older version.**
- **Security**: the game folder and the Oodle runtime can no longer be on a network path. A mapped drive letter still works.
- A shared map's side, count, route speed and BR are read as what they should be, and pylon counts too.

## 0.22.0 — 2026-11-01

- **Ground missiles**: SPAA missiles were missing in missions. SAM launchers and ATGMs now start on a named missile set, as
  in the game's own missions, not on the default set the game hides (Crotale NG, Strela-10, Chaparral...). A missile beside
  the gun gets a slot of its own, full (Gepard 1A2, BMP-2...). Rebuilds the data once.
- **SAM batteries** (FSAF SAMP/T, NASAMS, Buk-M3, IRIS-T SLM, Sky Sabre...): the radar vehicle holds its launchers' missiles,
  as in the game: 16 Aster-30 on the SAMP/T (checked in game). In game, deploy a launcher with the *Deploy launcher* key to
  fire. Unlimited ammo doesn't reach the launchers: the battery has its 16 missiles (see Known limits).
- **Pantsir-SM**: its missiles are read at last (they sit on pylons).
- **Glow around the screen** (My overlay, off until you turn it on): during an alarm, a soft glow in the alert colour
  around the screen, on top of the beeps. Choose its size and make it flash, at the speed you like. Clicks go through it,
  and it never takes the focus from the game.
- **Alerts on any value** (My overlay → a line's Options): a line can have its own alert (`fuel % < 15`, `G > 9`, `AoA > 20`...)
  that turns it to the alert colour, beeps and lights the glow, and can show only under a condition of its own, or hide when
  a value is `N/A`. Lines can flash with their alarm.
- **Text blocks**: up to four blocks of lines at different places of the screen, each at its own size.
- **Text**: italic, line spacing, an outline in the colour you choose.
- **Sounds**: a volume, your own `.wav` sounds for each alarm and alert, a key to mute the alarms, beeps only when the game
  is in front, no beeps with the engines stopped.
- A key to hold to hide the overlay, and how often the game is read and the curves and logs are written.
- **Your own alarm sound**: each alarm and alert has *Choose a file…*: mp3, wav, ogg and what else your browser reads,
  kept as a short .wav (15 s at most). And a **sound output** of your choice (Alarms → Sounds).
- **Colours by part**: names, values and units in their own colours, for the whole overlay or a line.
- **Several conditions** (AND / OR) on a line's showing and its alert.
- **Text blocks** (a tab of their own): columns, a frame, a background.
- **Overlays for jets and propeller aircraft**, after the aircraft's own and its type's.
- **Gear and flaps %** can show even when they are retracted. The alarms still only follow them out.
- My overlay is laid out as tabs of cards under the preview: Lines, Blocks, Look, Alarms, Behaviour.
- **Every weapon on your pylons** (Loadout → non-standard weapons): the missiles and rockets of ground vehicles and ships
  (S-300, Pantsir, Aster, Smerch...), rewritten as an aircraft's in a file of their own, and every gun of the game. Aircraft
  without pylons get one, at their gun's muzzle. Data schema 27. A missile with two models is folded on the pylon and
  unfolded in flight. One whose model holds its launch tube (Aster-30, IRIS-T SLM, CAMM...) hangs without tube and covers
  (Aster-30 checked in game, the others not). Not checked in game yet for the rest.
- **Build your aircraft** (vehicle panel → Modifications): swap its radar and warning receivers for any others of the game,
  add those it lacks, give it another aircraft's engine (jets from jets, propellers from propellers), and switch its avionics:
  laser designator, point of interest, helmet sight, CCIP and CCRP. Not checked in game yet.
- **Tanks and ships**: replace a gun with any other ground or ship weapon (Modifications). Not checked in game yet.
- **Voices** (Modifications): the crew's language through the mission's country, the cockpit's warning voice (Betty, Rita,
  Xiao906) and the six special crew voices. WTFTD doesn't touch the game's sound options. Not checked in game yet.
- **My weapons**: the missiles of ground vehicles and ships can be modified too, on a pylon.
- **Scenario editor**: every non-playable unit can be added, such as the S-300 launcher and its radars, and 198 units the
  game leaves unnamed: carriers, trains, transports. A new *Objects* tab places AA guns, trucks, buildings, radars and infantry.
  Not checked in game yet.
- **3D view** (prototype): the cube button of a vehicle, and *View in 3D* on a weapon, show its model with its textures and
  paint, read from your own game files: nothing is stored, nothing can be exported. Needs your game on this PC, and Python
  3.14 for the materials (the app has it). The app lists the game's models and textures in the background when it starts, so
  the first view has nothing to wait for; the model shows at once, and its textures join it. The paint is an approximation,
  the game's shaders being private. Data schema 29.
- **The real map in 3D** (prototype): the scenario editor still opens on the flat map, and its 2D / 3D switch turns it into the
  level from your own game files: its relief over the whole level, air maps included, its ground in its land classes' colours,
  water and placed objects (buildings, bridges, walls, trees with their leaves), with your units as their real models. Add,
  select and move them as on the flat map; right drag turns the view, the wheel zooms. Close up the ground stays soft, the
  game's detail layers and grass not being drawn, and some levels' colour maps look mottled without them. The zones stand as
  volumes, their height read from the mission, their outline laid on the ground.
- **Scenario editor**: a battle area is drawn at its real size on the flat map: it showed twice too wide. A zone is now clicked
  anywhere in its real shape. Z Q S D on a French keyboard, W A S D on an English one, move the map, in 2D and in 3D.
- **Turning what you place**: a selected vehicle or asset has an arrow to drag, in 2D and in 3D, and a heading slider; several
  selected turn together. The scenario's own vehicles keep the heading you give them.
- **Assets on the map**: *Add asset* places the game's own set pieces, the 500-odd object groups its missions use: crates,
  barricades, trenches, tents, camps, airfields. They stand on the 3D map, and rebuild the data once. Not checked in game yet.
- **Positions of a weapon** in the 3D view: stowed, deployed or in its container when the game has them, and its parts
  (booster, fins, caps) can be left out one by one.
- **Routes in the scenario editor**: pick *Route* as a unit's movement and draw its way on the map, with a speed and what it
  does at the end. Select several units and they share it: a convoy that keeps the gaps of its start. Not checked in game yet.
- **Waves of enemies**: give enemies a wave number. The first wave is there at the start, each next one comes when the one
  before is destroyed, and the last can lead back to the first. *Targets come back* leaves them alone, since a wave only ends
  when it is destroyed. Not checked in game yet.
- **Tanks and ships in flight tools**: curves, logs and an overlay of their own (*All ground vehicles*, *All ships*). Not checked
  in game yet.
- **Weapons**: the search also finds a weapon by what carries it (`S-300` finds the 5V55R), and goes to its category.
- **Flight data**: save the values you picked as a named view, and the curves as a picture.
- **Battle**: save the chat and the battle log to a text file (`user/logs`), off by default.
- **App window** (Settings, Windows): start minimized, minimize to the notification area, close WTFTD when the game closes.
  Data schema 25.
- The overlay no longer shows up now and then in the menus: in the hangar the game reports 0 or 1 km/h for the aircraft
  on show, which looked like a flight.

## 0.21.0 — 2026-10-31

- **Feedback button** (top bar): write a few words, and GitHub opens with the bug or idea form filled in (WTFTD and game
  versions, vehicle, setup code). You read it and send it with your own account: WTFTD posts nothing by itself.
- **Penetration by distance** (vehicle panel → Ammunition): a curve for every shell of the gun, with the values at 10,
  100, 500, 1000 and 2000 m: armor-piercing of all kinds, HE, HEAT, HESH and guided missiles. From the shell's own table
  when its file has one, else computed from its speed, mass and drag with the game's formulas (marked ≈): within 1 mm
  of the official wiki on the shells compared.
- **APCR, APDS and steel darts** now have a penetration, computed like the game does: in the ammunition list, the
  curves, *Best AP penetration*, the sort and the comparison. Armor-piercing values are now the game's at 10 m, not at
  the muzzle. Aircraft and machine gun belts show what their best round pierces, fragments included.
- **Pitch** now reads positive nose up in the overlay, the curves and the logs: the game sends it the other way round.
  Logs recorded before keep the old sign.
- **Research and purchase cost** (vehicle panel, sort, filter and comparison): the game's own RP and SL cost of each
  vehicle, and a *Research path* that adds them up along the line, from the first vehicle to the one you picked.
  Modules, crew training and the rank requirements are not counted.
- **Bombing a target** (Weapons → bombs, guided bombs, air-to-surface, rockets): pick a base that doesn't come back, a
  base that respawns or an airfield, arcade or not, and the battle's BR: the target's HP from the game's mission
  templates, and two new columns: what one weapon takes off it, from its TNT equivalent and the game's explosion table,
  and how many it takes. That table isn't proportional, so several small bombs beat one big one, as in game. Napalm and
  incendiary bombs hurt a zone through their own multiplier and get no count. Data schema 24.
- **Flight report** (In flight → Flight data, with a recorded log picked): top speed, Mach, altitude, best climb rate,
  highest G, best turn rate, best **sustained turn** (level, speed steady, over 1.5 G, 3 s or more), time to climb to
  1 000 … 11 000 m and fuel used, each with the speed and altitude it happened at. Fly a test, record it, read it.
- **Export for Tacview** (Flight data, a recorded log picked): your flight as a Tacview `.txt.acmi` file, your own
  aircraft only. Logs now also keep your place on the map (the game's own map marker: position and heading); logs
  recorded before have none and say so. The roll isn't exported (the game's sign isn't checked); the pitch comes from
  the climb angle plus the angle of attack.
- **Cockpit window** (Flight data → Cockpit window): your aircraft's speed, altitude, climb rate and G as dials, plus
  Mach, angle of attack, heading, throttle, fuel, gear and flaps, updated four times a second. For a second screen.
  It shows what the game reports about your own aircraft, nothing else.
- **A shorter top menu**: Vehicles, Maps, Weapons, My missions and In flight. Your own vehicles, maps and weapons are
  now sub-tabs of those menus, and My overlay, Flight data and Battle sit under In flight.
- **My overlay** (In flight, Windows, off until you turn it on there): while you fly, WTFTD beeps near your aircraft's
  breaking speeds and shows what you choose in a small click-through window over the game, hidden in the hangar and
  when the game isn't in front. By default: your speed against each limit, `IAS 1284 / 1540 km/h`, Mach, and gear and
  flaps when they are out.
  - Everything is yours: write the lines (`ALT {alt} m  {margin} km/h left`, 30 values one click away, and any field
    the game sends), when each one shows, its size and colour, which alarm turns it to the alert colour.
  - Limits as speeds, as percentages, or both, in one click.
  - Drag the text on a to-scale picture of your screen, with an outline of the game's HUD or your own screenshot (pick
    it or paste it with Ctrl+V), or show it on your real screen with sample values. Font, size, colours, opacity, a
    show / hide key.
  - Each alarm (airframe, gear, flaps): on or off, threshold (93 %, 90 %, 90 % by default), pitch, length, with a Test
    button, and how often they repeat.
  - Speeds come from the game's `/state`. The aircraft comes from the mission WTFTD generated, then from the game's
    `/indicators`, and as a fallback when that one is blank (seen on 2.59 until a game restart) from its fuel capacity,
    engines and the model the game saved (read only): in doubt the overlay says `AIRCRAFT UNKNOWN` and stays silent,
    it never guesses. Variable-sweep wings: the limit shown is the swept-back one (the game doesn't send the wing
    position). Unbreakable airframe: the overlay says so, no alarm.
- **Flight data** (In flight, Windows): what the game reports in flight, as live curves, one strip per value on a shared
  time axis, with the value under the mouse. **Record** a flight to a CSV file that opens in Excel (`user/logs`, also
  from a key in flight), replay it here, delete it.
- New values for the overlay, the curves and the logs: turn time, rate and radius, horizontal speed, acceleration,
  specific excess power, total thrust, thrust/weight, fuel use, fuel time and range left, pitch, bank. The mass leaves
  the weapons out (the game doesn't tell it), so thrust/weight reads a little high when loaded. Pitch, bank and heading
  come from `/indicators`: `N/A` while it's blank. A `REC` line shows while recording.
- **Battle** (In flight): the game's chat and battle log, live, in their own tab: filter, text size. WTFTD only reads
  them.
- **Overlays per aircraft or type** (My overlay): an aircraft's own overlay comes first, then its type's (fighters,
  attackers, bombers, helicopters), then the one for all aircraft, with their own lines, look and alarms. The right
  one loads by itself when the aircraft is recognised.
- **Crash detection**: when the aircraft hits the ground the alarms stop at once, and the overlay can hide too (My
  overlay → Hide the overlay after a crash). It watches what the game's numbers do at an impact: every engine's RPM and
  throttle at 0 from one reading to the next, on the ground or in water. Landings, belly landings and 11 G pulls don't
  trigger it. An aircraft breaking up in the air keeps its engines running: there the battle log tells, once your first
  impact of the session has shown which name is yours, so another player's crash never silences your alarms.
- **Breaking limits** in the vehicle panel of aircraft and helicopters (speed, Mach, gear, flaps, variable sweep), and a
  sheet of the aircraft you're flying in Flight data.
- Tornado and some F-16 AM (21 aircraft) lost their mass, fuel and thrust stats, and "Unbreakable airframe" did
  nothing on them: their flight model's path is spelled differently in the game files.
- **Read the installed game instead of downloading the datamine**: on the welcome screen and in Settings → Game data,
  choose where the game data comes from. *Read my installed game* needs no download, no Git and no network: WTFTD
  unpacks the game's own files on your PC (≈650 MB, about 3 minutes), stays at your game's exact version, and rebuilds
  by itself after a game patch. The community datamine stays available (it works without the game), and stays the
  source of existing installs unless you change it. Built from the same game version, both give the same database.
- Switching source rebuilds the database and keeps your setups, missions and settings. The datamine copy stays until
  you remove it (Settings → Game data). If the game is updating or a file is damaged, the update stops with a message
  and the data you have keeps working.
- The apps are now built with Python 3.14. From source, reading the game needs Python 3.14 or newer; on an older one
  the datamine works as before and the option is shown disabled.

## 0.20.0 — 2026-10-13

- **In-mission keys** (Cheats → In-mission keys): switch options while you play with the game's *Quick radio
  messages* (give them keys in the game's controls): #1 invulnerable, #2 no reload, #3 passive targets, #4 repair,
  #5 targets back, #6 back to the start, #9 shows the keys. The hints in game are in the app's language.
- **Targets come back** (Cheats): destroyed targets of the scenario and the ones added in the map editor are
  repaired and brought back every 20 s.
- **Ground battle maps** (Maps): the game's Domination layouts (79 layouts on 55 maps), from either side's spawn,
  for ground vehicles, helicopters and aircraft (air start over the spawn); the capture zones A / B / C, the other
  side's spawn and the battle area are drawn in the editor. A solo sandbox: no AI, score or capture.
- **Custom sights** (ground vehicles, Ammunition step): pick a sight of your UserSights folder or add a `.blk`
  sight file; WTFTD copies it as `wtftd` for the vehicle the game loads (the custom vehicle's host, and the
  vehicle itself): pick `wtftd` once in the game's sight settings. Settings → Remove custom vehicle files removes
  those copies too. WTFTD never changes the game's settings files.
- **Armor-piercing penetration**: shells show their penetration in the Ammunition step (AP / APCBC / APHE /
  APFSDS), and a new stat *Best AP penetration* (sortable, filterable, in the comparison): the game's own table
  when the shell has one, else the formulas the game uses (DeMarre for full-calibre shells, Lanz-Odermatt for
  long rods), about ±5 %. APCR / APDS without a table are not shown.
- **Drones**: the game's FPV / recon drones are listed (non-playable units) with a *Drone* type.
- **Downloads named after the version**: `WTFTD-0.20.0.exe` (Windows) and `WTFTD-0.20.0.zip` (macOS), each with
  its `.sha256`. Built from a branch other than `main`, the branch is added to the name.
- Air starts on the bare and battle maps use a speed that suits the aircraft: drones 100 km/h, helicopters 150,
  propeller planes 450, early jets (rank V and below) 700, later jets 1000.

## 0.19.0 — 2026-10-09

- **My weapons** (new tab, right of Weapons): make your own versions of the game's missiles, bombs, rockets and
  torpedoes from the Weapons tab (**Modify** on a row) and hang them on your pylons (vehicle panel → Loadout →
  Custom pylons → a pylon → My weapons), on your aircraft or on AI aircraft. **Simple**: explosive, a nuclear
  charge (kilotons, like the game's nuclear bombs: it works on missiles too), motor thrust, burn time, top speed,
  max G, range, weight, with quick settings (×2, ×10, Absurd, Nuclear 20 kt). **Advanced**: every value of the
  weapon's file (guidance, seeker, autopilot, fuse, damage…), searchable, block by block, each explained on hover.
  A weapon edited later flies as it is now on every pylon that holds it. In game it keeps its own name.
  Checked in game (F-14B): 100 G turns, thrust ×5, 500 kg / 10 t explosive, nuclear AIM-9M and Mk 84.
- The Weapons tab: every air-launched missile, bomb, rocket and torpedo can be modified (747 of 866; the
  others are fired from the ground), also when its name differs from its file's (PL-5EII…).
- Header: stays on one line with the new tab on smaller screens and in every language (the subtitle, the
  status pills and the Launch button's text make room).
- Fix: non-standard pylon weapons fired two at a time (every pylon with that trigger at once); they now fire one
  pylon at a time, as the game's own presets (`separate`).

## 0.18.0 — 2026-10-09

- **First launch asks first**: nothing is downloaded before you click *Accept and download*. The welcome screen
  says where WTFTD keeps its files (its own folder, with the path; in the game folder only your missions and the
  custom vehicle files), what it downloads and from where (the community War Thunder datamine on GitHub, portable
  Git if missing, pictures from War Thunder's encyclopedia and wiki, the check for a newer WTFTD), and that
  Settings → Uninstall removes it all. Game-data updates after patches still run on their own.
- Fix: on a first launch the app window could show "127.0.0.1 refused to connect": Edge handed its window to
  another of its processes, and WTFTD took that for the window closing and quit. It now serves as long as its
  page is open (the page pings it, and says goodbye when it closes).
- Faster pictures: the Maps tab and the map window show a small copy of each map (the 4096 px ones weighed
  10 MB each, 64 MB once shown), two at a time, so a first visit (each map is decoded once, 1–8 s) no longer
  holds up the other pictures, such as the Weapons tab's icons (5 s → at once). Those icons are also fetched in
  the background as soon as the game data is there, and again after an update.
- Uninstall: a spinner shows while the files are removed (it can take a minute), so WTFTD doesn't look frozen.
- Uninstall: WTFTD closes its window and quits, then removes the app (and its folder) once, a few seconds
  later, in the background: no console window, no retries left running (they removed an exe rebuilt meanwhile).

## 0.17.0 — 2026-10-09

- **Uninstall** (Settings): remove what WTFTD put on this PC, everything or part by part: the custom vehicle
  files it added to the game, the missions it created, the cache (datamine copy, pictures, maps), the game
  database, your settings and library, and the app itself (WTFTD.exe / WTFTD.app, once it has closed). War
  Thunder itself is never touched. Each part shows its size; a second click confirms. On macOS, WTFTD.app opened
  straight from Downloads runs from a temporary copy: it asks you to move it to the Trash yourself.

## 0.16.0 — 2026-10-09

- Map editor: a click on the map itself clears the selection (a drag still moves the map).
- `start.bat` (running from source) no longer keeps a console window open: it starts WTFTD with `pythonw` and
  closes; with options (`--browser`, `--port`…) it keeps the console as before. Messages go to `.cache/wtftd.log`.
- The vehicle + map bar keeps its size when a vehicle or a map is picked.
- **Map editor**: fills the window (4K too), its side panel no longer scrolls sideways. The vehicle picker shows
  every vehicle of the kind, by BR, with the Vehicles menu's filters: nations, rank, battle rating
  (its AB / RB / SB mode), type.
- Fix: an AI unit's Configure from the Maps window left that window over the vehicle panel; it now steps aside and
  comes back when the editor closes.
- New cheat **Super mobility** (custom vehicles): ground vehicles get engine power ×4, top speed ×2, brakes ×3;
  aircraft roll, pitch and turn much faster (less inertia, bigger and quicker controls, more lift), half the drag,
  engine power / thrust ×3 and 40 % less weight. A value set under Modifications wins.
- Fix: the **Thrust** modification of jets did nothing (the game takes their maximum thrust from the flight
  model's thrust table, which it now scales).
- **Invulnerable**: AI aircraft now attack you too (it used the game's spawn protection, which they respect).
- New cheat **Unbreakable airframe** (aircraft, helicopters, custom vehicles): no wings torn off by overspeed or g
  (Mach limit included), gear, flaps and canopy don't break.
- **Mission description** (mission options): shown under the mission in the game's list (it showed
  "missions//objective").
- **Map editor**: the vehicles the scenario brings into its zones show as markers (triangle: aircraft,
  square: ground, diamond: ships, dashed white outline) at every zoom; zone outlines are off by default
  (Zones button), drawn at their real size (too small to see: left out), and hiding them keeps those markers.
  Clicking a unit in the list brings it into view and highlights it alone (a unit the scenario places in game:
  the zones it may appear in). **Vehicles by BR**: every enemy, ally or selected unit gets a vehicle of its own
  kind (fighter, bomber, tank, SPAA…) from the research trees at the BR closest to your vehicle's or to a BR
  you choose, from the nations you tick (one, several or all, in turn). With your vehicle's BR, those units **follow your vehicle**: take
  another one and they get vehicles near its BR (when the editor opens and when the mission is created); a
  vehicle picked by hand for a unit stops it following.
- **Template units can change vehicle**: the units a scenario takes from a game template it imports directly (the
  targets of the test flights) get the vehicle picker, a loadout and Vehicles by BR. The mission then declares
  that template's units itself; the templates' scripts stay imported as the game wrote them (the data keeps the
  templates: it is rebuilt once). Units of nested templates (the bases' AA) keep their vehicle.
- **Vehicles by BR → Fire: Attacks**: the units it sets also fire at you (test flight and test drive targets are
  passive). Template units set to Attacks in the editor now stay so: the templates' scripts made them passive
  again when they respawned them, WTFTD sets them back every 3 s.
- **Vehicles by BR** only picks vehicles that fire on their own (not a SAM battery's radar or launcher: AI ones
  don't fire); with Fire: Attacks, enemy aircraft also hunt you. Template units hunting you are told again every
  10 s (their scripts bring them in later, on a route of their own).
- **Hunts me**: the order is given again every 10 s for every unit (at mission start you may not be there yet: on
  test flights the game's scripts spawn you a moment later and the order was lost).
- **Test flights**: the targets and airfield follow your vehicle's rank (high from rank V), as when the game starts
  them from the hangar (a user mission kept the low ones: a dirt strip).
- The map settings' **Training targets** (scenario / my BR / a BR) are gone: Vehicles by BR in the map editor
  replaces them (nations, allies and added units too, follows your vehicle).
- **Map editor**: **right click** on the map: the useful actions right there (on a unit: loadout, side,
  movement, copy, duplicate, remove; on the map: paste here, add a ground unit / aircraft / ship here, start
  here, centre). **Paste** drops the copied units centred on the pointer; the Paste button
  lets them follow the pointer until a click places them. **Cancel** next to Done puts the map back as it was
  when the editor opened.
- **Map editor**: zones say what the scenario puts there (your start, the vehicles it brings in, with
  pictures) and are coloured by side; the map is shaded, labels sit on dark pills, a tip names whatever is
  under the pointer, scenery can be hidden. **Several units at once**: Ctrl / Shift + click or Shift + drag
  to select, then change side, vehicle, count, fire, movement, altitude or speed for all; drag them together;
  Ctrl+C / Ctrl+V / Ctrl+D copy, paste and duplicate; each click can place up to 20 units side by side.
  **Vehicle picker with pictures**, and **My vehicles**: a saved vehicle becomes an AI unit, its loadout
  included. **AI loadouts**: Configure opens the unit in the vehicle panel (loadout, ammo) as for your own
  vehicle; aircraft with custom pylons get a custom aircraft of their own.
- **Ground starts without a jump**: on test flights you are parked on a runway of your own at the start set
  in the editor; on tank test drives the scenario's respawn point follows your start. Templates that never
  move you no longer get the extra respawn.
- **Map editor**: the scenario's **zones** show on the map (those its scripts use, to spawn, respawn or send
  units, highlighted) and can be moved: what the game puts there moves with them. **Your start**: on the
  ground or in the air, altitude, speed and compass heading (an arrow on the map, its tip can be dragged); it
  holds even when the scenario's templates respawn you in a zone of theirs, after a crash too. On test flights, an air start moves and turns
  the scenario's own start zone: you spawn there straight away, no jump. These left
  the vehicle panel (its last step keeps the fuel) and the map window. Template units can be made to
  **attack** too (not only "never shoots").
- The map editor no longer shows units that never appear: units the scenario keeps delayed (an AV-8B on
  Afghanistan) are "placed in game", template ships are dropped on maps without water.
- Fix: the map editor drew the units of the game templates a scenario imports at the template's own
  coordinates, which mean nothing on that map (Afghanistan: off the map, far from where they appear). WTFTD
  now follows the scenario's scripts across the whole import chain: units moved to a known zone show there,
  units the game places while the mission runs (asleep at start, zone picked by a variable, often at random)
  are listed as "placed in game" and not drawn.
- The flares / chaff counts follow the slider live.
- **All the game's maps**: the Maps tab shows the test-drive maps, then the game's 131 other maps.
  On those, a bare start (you alone, no targets) for each kind of vehicle the map suits, placed where the
  game's own missions (battles, training…) put that kind of vehicle; aircraft start in the air. Add targets
  with Edit on the map. Ground, air and naval starts checked in game.
- **Your library**, three tabs, everything shareable (code or .wtftd file, imported into the right tab):
  **My maps** (saved map variants), **My vehicles** (saved vehicle setups: Choose puts one in the bottom bar
  without opening it) and **My missions** (vehicle + map pairs saved with the bar's save button, ready to
  Choose or Create, and the mission files created in the game). Old share codes import as missions.
  Tabs follow the bar: Vehicles · My vehicles · Maps · My maps · My missions · Weapons. The vehicle filters
  show in Vehicles and My vehicles only (and filter both); the vehicle + map bar shows in the four first tabs.
- **Vehicle + map**: a new **Maps** tab shows every map (the game's own tactical map as picture). Click one:
  a window lists its variants (scenarios), to choose one or edit it on the map (move, add, remove units) as
  in the vehicle panel, even before picking a vehicle. A bar at the bottom holds the vehicle and the map of
  the mission, picked in any order, and creates it. Edited variants can be **saved** under a name (Save…), then
  chosen again with any vehicle, edited, updated, renamed or deleted (`user/variants.json`).
- The map's settings moved from the vehicle panel to the map window: enemy units (as in the scenario / don't
  shoot back / shoot), time of day, weather and start heading. They go
  with any vehicle and are kept in saved variants. The vehicle panel no longer has a Map & scenario step;
  **Save setup** keeps the vehicle's own setup (loadout, ammo, modifications, cheats, start) for any map.
- The vehicle panel's main button is **Select vehicle** (puts it in the bottom bar); **Create mission** is in the
  bar only. Opening panels just browses: each vehicle keeps its own setup, and the mission uses the selected
  vehicle's. Loading a saved setup or a mission selects its vehicle.
- Mission type, title and file name moved to a **Mission** window (gear of the bottom bar): they belong to
  the vehicle + map. Title and file name stay automatic until changed, and a custom one only applies to the
  vehicle and map it was written for. The picked map and its edits follow from one vehicle to
  the next when it suits it; a vehicle opened again keeps its setup.
- **Ammunition icons**: shells, aircraft / helicopter / ship belts and flares / chaff show the game's own
  icons (from its icon table, so they follow game updates). The game data rebuilds itself once at first launch.
- **Flares / chaff split**: for countermeasure launchers that take both, choose how many of each (the sum is
  the launcher's capacity). Checked in game on the F-14B, MiG-29SMT and Su-25.
- Fix: aircraft ammo slots are written the way the game spawns aircraft (each tagged with its weapon),
  with countermeasure counts per launcher: flares / chaff were ignored on some aircraft (F-14B, Su-25).
  Reloading a mission with mixed flares / chaff no longer shows empty counts.
- Fix: with "Invulnerable" on, some aircraft (MiG-29SMT) could not take off: the repair applied every second
  restarted their engines. Aircraft and helicopters now stay invulnerable without it. Re-create older
  aircraft missions to get the fix.
- **Targets shoot** (map settings): the scenario's enemies that hold their fire (test-drive targets) fire at
  will, to test invulnerability and countermeasures. Units set in the map editor keep their setting.
- Loadout: aircraft with fixed presets only (most low-BR aircraft) show them as a grid laid out like the
  game's hangar (13 columns, heaviest weapons in the middle), with the weapons' icons. Preset names read
  like the game's ("SC50 ×4"). (Weapon masses added to the game data.)
- **Custom loadout for fixed-preset aircraft** (custom vehicles): the grid switches to one column per
  attachment point found in the aircraft's presets; mix the official weapons or put any weapon of the game on
  a point. Written as a preset of plain weapons, like the game's own. Beta, see `docs/ingame-checklist.md`.
- First launch: the language picker no longer overlaps the logo; the progress bar shows a translated step
  instead of the English log (the log appears only on error).
- Opening a vehicle: every setup step starts closed.
- Fix: the app could start half-broken (comparison and weapons page not wired up) when the local server
  answered faster than the browser loaded its last scripts.
- The app window no longer offers to translate the page (Edge ignored the old setting).
- Fix: My missions shows the right vehicle (picture, name, Load) for missions saved under a custom file name.

## 0.15.0 — 2026-10-08

- **macOS**: WTFTD runs on macOS too. It finds War Thunder (Steam or standalone, inside
  `WarThunderLauncher.app`), launches it, and opens the UI in a Chrome / Edge / Brave app window. It quits
  when the window closes. Data lives in `~/Library/Application Support/WTFTD`. Git comes from Homebrew or
  Apple's Command Line Tools. Oodle runtimes are `liboo2core*.dylib`.
- Releases also ship `WTFTD-macOS.zip` (WTFTD.app, Apple silicon), built by GitHub Actions with its SHA-256;
  `build_app.sh` / `start.command` build / run it locally.
- Tests run on Linux, Windows and macOS.
- Fix: release notes lost their line breaks when GitHub Actions added the exe's SHA-256, so the whole text
  showed as one big heading. The macOS zip's SHA-256 is now always added too.

## 0.14.4 — 2026-10-08

- The exe is built by GitHub Actions from the released code and published with its SHA-256, so anyone can
  check that a download matches the source.
- Automated tests (BLK format, weapon stats, custom-vehicle file safety, local server) run on every change.
- Fix: BLK files with a comment after a value on the same line (`a:i=1 // note`) couldn't be read.
- FAQ in the README; CONTRIBUTING, SECURITY and this changelog.

## 0.14.3 — 2026-10-08

- Security: the local server refuses data reads that don't come from WTFTD's own page (a malicious website
  could in theory read settings, saved setups and the game folder path through DNS rebinding).
- Ko-fi "Sponsor" button on the repository page.

## 0.14.2 — 2026-10-08

- Weapons page: **nuclear bombs** category — yield from the game files (5 kt to 1.6 Mt), burst height,
  "raw power" and "yield per kg" rankings. The ground battles' killstreak nukes (Mark 6, Mark 7…) are
  listed with an "Instant win" badge (the game gives them no yield).

## 0.14.1 — 2026-10-08

- IRCCM: both mechanisms are detected — flare rejection (AIM-9M) and narrow tracking gate (R-73, Magic 2,
  R-27T…), which was missed — graded and explained in the badge.
- Speeds: ~130 rockets and ATGMs had none, and recent missiles (AIM-54…) showed the game's speed cap:
  speed now comes from the motor (thrust, burn time, mass), capped by the game's limits.
- Radar missiles' "Close range" ranks by max G, lock angle and the new *Acceleration off the rail*.
- Penetration: only HEAT or kinetic; high-explosive warheads no longer show their fragments' penetration.
- Mavericks, RB 75, GROM and other heavy guided missiles moved from *Anti-tank* to *Air-to-surface*.
- Scores: 100 = the best weapon of the category, in the table and in the comparison.

## 0.14.0 — 2026-10-08

- **Weapons page**: ~860 missiles, bombs, rockets and torpedoes from the game files, by category, with
  stats, "best for" rankings, a guide per category, community notes, comparison and carriers.
- **Stock / All upgrades** switch on vehicle stats and in the vehicle comparison.
- Filter by **vehicle type** (light / heavy tank, fighter, bomber…); **sort by rarity** with badges.
- Language picked from Windows on first launch, and selectable on the welcome screen.
- Ko-fi support button (top bar and Settings).
- Fix: heavy tanks, wheeled vehicles and some ships (≈250) were hidden as non-playable.

## 0.13.0 — 2026-10-08

- **Compare up to 5 vehicles** side by side: BR, every stat (best highlighted), guns, shells, pylon weapons.
- **New version alert**: the app checks the releases and shows a *New version* button.
- *Report a bug* / *Suggest an idea* from Settings, with GitHub issue forms.

## 0.12.0 — 2026-10-08

- **Share a setup**: a short code to paste or a `.wtftd` file; a friend imports it and gets the same mission.

## 0.11.0 — 2026-10-08

- **Weapon picker** with the game's icons: find vehicles carrying given missiles, bombs, guns or shell types.
- Layout for smaller screens; aircraft stats name power-to-weight (propeller) vs thrust-to-weight (jet).

## 0.10.0 — 2026-10-08

- **Vehicle stats** on each card (speed, power-to-weight, armor, traverse, penetration, reload, turn time,
  climb…), sort by any stat, min / max filters, search by weapon.
- MIT license.

## 0.9.0 — 2026-10-08 — first public beta

- Test drive any vehicle (ground, aircraft, helicopters, boats, ships) in the official Test Drive / Test
  Flight scenarios and hangar maps, as a user mission.
- Vehicle browser (grid and research trees, wiki images), loadouts (pylon editor, non-standard weapons,
  nuclear bombs), ammunition, modifications, cheats, conditions, training targets.
- Custom vehicles through the CDK `userVehicles` mechanism, to drive vehicles you don't own.
- Scenario editor on the level's real tactical map with ground heights.
- 11 languages; Windows exe; game data built on first launch from the community datamine (progress bar),
  updated automatically after game patches.
