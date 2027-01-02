# Decisions on the review and the open questions (lead, 2026-11-18)

Rule used for every call: the owner asked for no lost feature and no bug, and for a readable, harmonious, logical UI
with one constant style. So: keep today's behaviour unless the current behaviour is itself confusing or a bug; add no
new feature nobody asked for (each one is new code that can break); when two designs disagree, the simpler and more
consistent one wins.

## Review issues (review.md)

All 28 fixes are accepted as the reviewer wrote them, with these precisions:

- 1: accepted. toast() appends #toasts to the topmost open dialog[open], back to body when none. Also keep in-dialog
  messages where they exist; the weapon editor shows myw.fixFirst / myw.noChange as a field-error line in its foot.
- 2, 3, 4, 5, 6, 7, 9, 10: accepted exactly (goStep helper, one armed() helper with 4 s default and 10 s for mod
  vehicle packages, the shared keys table in the foundation, SH owns Share/Import/Name prompt/drop, noGameHTML with
  action.setGameDir "Set War Thunder's folder" / "Indiquer le dossier de War Thunder", openSettings(sec) is SH's).
- 8: page-own modes STAY (today's behaviour) with their own words: "Mode for this ranking" (Best vehicles), "Mode of
  this lineup" (lineups), "BR changes in" (What changed, keeps All). Only the global control is called "Game mode",
  one tooltip key filters.gameModeHint, one upg.everywhere text (TV's).
- 11-16, 18-24, 26-28: accepted as written.
- 17: "Test drive" (EN and FR) as the place name, confirmed by the owner on 2026-11-18. It is one key (place.drive).
- 25: the Sights tab count and the Mods place count use WTFTD's own sight library only, never the game's UserSights
  folder; the place count equals the sum of the tab counts.

## Open questions

Test drive, steps 1-2 (try-vehicle-prepare.md)
- Q1 Challenges line in the preview: no new line. Keep exactly the challenge line that exists today in the drawer hero
  (chPanelLine), shown where the hero shows. No boot-time api('challenges') call is added.
- Q2 Mods line: shown as today (only when the vehicle has skins). No empty line.
- Q3 Premium hint: the builder checks v.p / v.g against wtftd/builder.py and words the hint from what it finds.
- Q4 French "stock" becomes "Série" everywhere (upg.stock included, Compare and Best vehicles too). EN stays "Stock".
- Q5 loadout.default: EN "Stock" / FR "Série" in the summary; the preset row keeps its own existing key if it reads
  better there (builder checks the preset list).
- Q6 "Advanced" keeps its name; its folded summary names what it holds (All modifications unlocked: on/off).
- Q7 and TM Q3 "Save changes" over a setup or a saved mission: not added (new feature). Remove "Save changes" from
  the vocabulary except where it exists today (map variants keep "Update").
- Q8 yes: the editor always opens over step 3; "Set it on the map" uses goStep('maps') then the Map panel's door.
- Q9 folded state of filter groups: memory only, as today.

Test drive, steps 3-4 (try-map-launch.md)
- Q1 a tile click chooses the map (its best variant): YES. The step bar shows the choice, the panel shows the
  variants to change it. This is what users expect; today's two-step pick was listed as confusing.
- Q2 map settings stay one global set; the page says so.
- Q4 accepted ("Launch the mission" / "Lancez la mission").
- Q5 accepted.
- Q6, Q7, Q9 not checkable without the game: add them to docs/ingame-checklist.md as items to check; word the UI
  neutrally until checked.
- Q8 accepted (it fixes the missing clean-up).
- Q10 = review issue 1.
- Q11 no ("Save as a new map" is a new feature).

My library (library.md)
- Q1 Rename on My setups and Saved missions: not added.
- Q2 bulk delete stays on created missions only.
- Q3 no Share for My weapons.
- Q4 keep the check mark on My setups, with a visible label that says what it means ("Vehicle chosen" /
  "Véhicule choisi"); no new tracking of which setup was chosen.
- Q5 yes (goStep with section). Q6 yes (the chip renderer takes a target element). Q7 yes, with action.openTab.
- Q8 = review issues 6 and 9. Q9 = review issue 28.

In battle (in-battle.md)
- Q1 accepted: 5 My overlay sections. Q2, Q3 = review issues 10 and 18 (place id "ingame").
- Q4 default section stays "Display and keys".
- Q5 keep today's behaviour; add to docs/ingame-checklist.md.
- Q6 no recording dot (needs a server change, new feature).
- Q7 accepted through goStep. Q8 yes: the Measured block shows wherever the hero shows (preview and Prepare).
- Q9 accepted: Esc cancels the key capture, Backspace/Delete remove the key.
- Q10 no. Q11 French keeps the word fr.json uses today. Q12 fine.

My game (my-game.md)
- Q1 = review issue 8 (page-own modes stay, own words).
- Q2 yes: add choice chips (.chipbtn) to the foundation's components for lists longer than 5 options.
- Q3 = review issue 10.
- Q4 the "no value" glyph in tables stays as it is today (a table glyph, not prose); no test change.
- Q5 = review issue 4. Q6 yes ("Delete", two clicks). Q7 yes (wtftd.battles, additive). Q8 yes.
- Q9 the builder checks the sizes against real downloads or words them without a number.
- Q10 yes: the Create mission toast offers "Open in Test drive" (action.openInDrive).

Mods (mods.md)
- Q1 = review issue 25. Q2 WT Live keeps today's default kind. Q3, Q4 no. Q5 = TV Q2.
- Q6 keep today's behaviour. Q7 = review issues 6 and 10. Q8 keep.

Shell and settings (shell-settings.md)
- Q1 the owner chose (2026-11-18): Settings saved at each change with one Done button. (Before the answer: write
  the design with "saved at each change" and mark "[owner to confirm]" once; keep a short note on what the Save /
  Cancel variant would need instead (the Enter fix stays in both).
- Q2 yes, the small server.py change (validate gameDir only when sent, error codes network/notGame), with a test.
- Q3 = review issue 1; plus a manual check in the Edge app window.
- Q4 accepted (review issue 20). Q5 yes (reset returnValue before showModal). Q6 = review issue 6.
- Q7 yes. Q8 yes: Feedback, Support, Theme and Game data stay in the top bar (no loss). Q9 fine. Q10 yes, fix it.

## Implementation frame (for every doc)
- Work happens on the `experimental` branch, in its own folder `C:\Users\pierr\Downloads\WTFTD\experimental` (the
  repository and the owner's app are in `WTFTD\main` since 2026-11-18). The plan comes after the owner approves this
  design.
- Every inventory item (I001-I598) must be checkable after the change: the plan ends with a pass that walks the
  inventory and checks each item in the running app or in a test.

## Answers to the builder check (an independent builder read the design and listed 7 open points)

1. Approval, the calls of the entry document's section 7, and the Settings model: the owner's (asked with the two
   pending points).
2. Main moving on during the work: at each new main release, main is merged into experimental, and the merge re-runs
   a diff of `web/` against the inventory's commit (896c77e) so every new UI item gets its home before the merge is
   done. Experimental is not released: it ships only when the owner has tried it and says so (then one merge to main
   and a normal release; README, wiki, screenshots and `docs/demo.gif` are redone at that moment, not before, since
   they describe the app users have). CI: a draft pull request experimental -> main (tests.yml already runs on pull
   requests), opened when the owner agrees to push; `origin/experimental` is behind and moves by fast-forward.
3. Clicks: the rule becomes "nothing gets harder to reach, except by one click that opens a fold showing what is
   inside". The known cases, accepted for readability: Settings sections (folded, each with its summary), Mission
   options (in Launch, where the mission is made, folded with a summary), the Map settings card the first time
   (folded with a summary). The account pill keeps opening My battles in one click (no reason to lose it).
4. Mockups: the three approved D mockups are in `mockups/` (they show the intended look; images load only on the
   Design artifact); the build follows the documents' wireframes and the style guide, and the mockups for the step
   bar, the preview tiles, the Prepare layout and the Launch card.
5. Register in other languages: French is "vous" everywhere (decided). Every other locale uses its own majority
   register in every string this change adds or touches; untouched strings stay as they are. Translations are made by
   the builder as today.
6. README, wiki, screenshots and demo: at the merge to main (see 2), not during the experimental work.
7. Checks: the builder runs the manual checks and the inventory pass in a scratchpad copy of the app (code from the
   experimental folder, a copy of its `data/` and `user/`, its `.cache` reached read-mostly through a junction, so no
   download), on its own port. The owner checks what needs the game (`docs/ingame-checklist.md`) and looks at the app
   at two checkpoints: after Test drive is done, and at the end.
