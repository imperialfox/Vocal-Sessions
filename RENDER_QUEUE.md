# Render queue

App work Ivan has queued, in the order he wants it built. Each item is one build, in a fresh chat, started from a handoff (see [HANDOFF.md](HANDOFF.md)). Last checked against `main` at **3.51** (3 Nov 2026). **Shipped:** Q01 · Search: Global Find in 3.22; Q08 · Interface: Native iOS Polish in 3.23; Q02 · Track: Waveform Sections in 3.24; Q09 · Track: Waveform Sections Follow-up in 3.25; Q10 · Interface: HIG Foundations Pass in 3.26; Q03 · Marks: Layered Annotations in 3.27; Q05 · Song Clock: Tap Re-Anchor in 3.28; Q11 · Data: Save Safety in 3.29; Q12 · Song Clock: Timing Integrity in 3.30; Q13 · Interface: Keyboard Guards in 3.31; Q04 · Marks: Practice Guide in 3.32; Q23 · Interface: Status Bar Glow in 3.33; Q14 · Playback: Smooth Frames in 3.34; Q18 · Tests: GitHub Match in 3.35; Q15 · Marks: Register-Ready Data in 3.36; Q16 · Audio: Voice Analysis Foundations in 3.37; Q17 · Hygiene: Dead Code Sweep in 3.38; Q19 · Session: One-Page Flow in 3.39; Q20 · Session: Application Redesign in 3.40; Q21 · Session: Saved Screen in 3.41; Q22 · Session: Clock Redesign in 3.42; Q25 · Coach: Frame-Accurate Chapters in 3.43; Q26 · Window: Picture in Picture in 3.44; Q27 · Interface: Landscape Tab Bar Fit in 3.45; Q28 · Hygiene: Toggl Removal in 3.46; Q29 · Session: Song Rating Removal in 3.47; Q24 · Coach: Video Redesign (tooling, no app version: the render kit is in `tools/coach-video/`); Q30 · Atlas: Lightbox Core (tooling, no app version: the Atlas is in `tools/atlas/`); Q32 · Exercises: Redesign in 3.48; Q33 · Interface: Glass Native Tuning in 3.49; Q36 · Interface: Screen IDs in 3.50; Q31 · Atlas: Map and Notes (tooling, no app version); Q40 · Interface: Value Set and Test in 3.51; Q35 · Atlas: Starting States (tooling, no app version).

- **Every item has two separate gates.** `Awaiting Render` means it is not approved. Ivan's **Render** approves only the named item's exact scope and moves it to `Approved — awaiting Build`; it does not start work or authorize a push. A separate **Build** instruction starts implementation for that approved item. Do not treat approval of one item as approval of the whole queue.
- **The code wins on what's built.** This is a summary, not a spec. Check each note against the code before relying on it.
- **Detailed design notes live in Ivan's private project notes, not in this repo.** Where an item names one, ask Ivan to paste or attach it. Anything not settled here is marked *Unresolved*.
- **Check ideas against the app's purpose.** Before planning an item or a Not scheduled idea, ask the first test in [README › What it's for](README.md#what-its-for): does it make practice easier?
- **Ivan can reorder the queue.** Versions follow build order: each build takes the next minor version when it's built.
- **[Release order](#release-order) is the order to build in.** Render places the item in it (at the end unless Ivan says where; tooling with no app version goes under *Any time*), with "needs Q##" in its reason for anything that must ship first. The Build that ships an item removes it from the list in the same push. Render also fills the item's **Size** in the table (Light, Light to medium, Medium, Medium to heavy or Heavy, the effort guessed in its handoff) and ends its Release order line with the approval stamp `(Ivan, 4 Nov 2026)`. The [Render queues](https://imperialfox.github.io/render-queue/) dashboard reads this list for Up next and Next build, and the Size column for each item's size ring.
- **When an item ships,** remove its section from this file in the same push and set its row in the table below to `Shipped <version>`. Its `CHANGELOG.md` headline (the `*…*` line under the version) ends with its queue ID, e.g. `*Waveform sections on the track player (Q02)*`. The `##` line itself stays `## 3.23 · 27 Oct 2026`, which the app's Changelog page reads.

## Naming

Every queued item has a queue ID and a standard name, used in the queue, in handoffs, in commit messages and in file names. Use these, not the older working names.

- **Items:** `Q[##] · [Subsystem]: [Feature Name]`, e.g. `Q02 · Track: Waveform Sections`.
- **Files** (handoffs, specs, wireframes, prototypes): `q##_[subsystem]_[feature]_[type].[ext]`, lower case with underscores, e.g. `q02_track_waveform_sections_handoff.md`.
- **Releases:** the shipped version's `CHANGELOG.md` headline ends with the queue ID in brackets, e.g. `*Waveform sections on the track player (Q02)*` under `## 3.23 · 27 Oct 2026` (the `##` line keeps its exact format for the app's Changelog page). That's the bridge from queue ID to version. Q01 shipped as 3.22, headline `*Search, from every tab (Q01)*`; Q08 as 3.23.
- **New items:** an idea gets its ID when Ivan says **Render** for it, taking the next unused number (the next is **Q81**). IDs are never reused or renumbered, even when the queue is reordered or an item ships.
- **Exception, 30 Oct 2026:** Ivan asked for the six stages of the 30 Oct read-only audit, plus its clean-up list, to get IDs straight away, before Render, most critical first. They are **Q11–Q17**. All seven got Render on 30 Oct 2026 and have shipped (3.29–3.31, 3.34, 3.36, 3.37 and 3.38).
- **Exception, 31 Oct 2026:** Ivan asked for the status bar fix to be queued with an ID before Render. It is **Q23**; Render and Build followed the same evening (shipped in 3.33).

Every ID with its **Status** (`Awaiting Render`, `Approved — awaiting Build`, `Building`, `Shipped <version>`, `Blocked`, `Retired`, or `Not scheduled` for an item with an ID that was moved back to the ideas list) and the working names older chats, notes and prototypes use. Render adds the row (or sets it to `Approved — awaiting Build`); the Build that ships it sets `Shipped <version>` in the same push.

| Queue ID | Standard name | Status | Size | Earlier working names |
|---|---|---|---|---|
| Q01 | Search: Global Find | Shipped 3.22 | | Render 10, Search, Global Search |
| Q02 | Track: Waveform Sections | Shipped 3.24 | | Track 2, Sections on the waveform |
| Q03 | Marks: Layered Annotations | Shipped 3.27 | | Marks 1, Layered marks |
| Q04 | Marks: Practice Guide | Shipped 3.32 | | Marks 2, Marks help, Marks guide |
| Q05 | Song Clock: Tap Re-Anchor | Shipped 3.28 | | Song Clock A2, Render 6, Line pass and retime |
| Q06 | Song Clock: Timeline View | Retired → Q05 | | Song Clock B, Render 7, Section starts and wheels |
| Q07 | Song Clock: Dynamic Sync | Not scheduled (Priority 2, ID kept) | | Song Clock C, Render 8, Paced Recall |
| Q08 | Interface: Native iOS Polish | Shipped 3.23 | | Native bars, iOS 27 polish |
| Q09 | Track: Waveform Sections Follow-up | Shipped 3.25 | | Giant 3-Pad dock, Q02 follow-up |
| Q10 | Interface: HIG Foundations Pass | Shipped 3.26 | | Vault ideas wireframes |
| Q11 | Data: Save Safety | Shipped 3.29 | | Audit stage 1, data safety |
| Q12 | Song Clock: Timing Integrity | Shipped 3.30 | | Audit stage 2, timing integrity |
| Q13 | Interface: Keyboard Guards | Shipped 3.31 | | Audit stage 3, input hygiene |
| Q14 | Playback: Smooth Frames | Shipped 3.34 | | Audit stage 4, per-frame work |
| Q15 | Marks: Register-Ready Data | Shipped 3.36 | | Audit stage 5, room for register data |
| Q16 | Audio: Voice Analysis Foundations | Shipped 3.37 | | Audit stage 6, Web Audio seam |
| Q17 | Hygiene: Dead Code Sweep | Shipped 3.38 | | Audit clean-up list |
| Q18 | Tests: GitHub Match | Shipped 3.35 | | Workflow review, 31 Oct 2026 |
| Q19 | Session: One-Page Flow | Shipped 3.39 | | One-page session prototype, 31 Oct 2026 |
| Q20 | Session: Application Redesign | Shipped 3.40 | | One-page session prototype, 31 Oct 2026 |
| Q21 | Session: Saved Screen | Shipped 3.41 | | "Session saved" splash, 2+5, 31 Oct 2026 |
| Q22 | Session: Clock Redesign | Shipped 3.42 | | Session clock ring prototype, 31 Oct 2026 |
| Q23 | Interface: Status Bar Glow | Shipped 3.33 | | Gradient clipped at the top, 31 Oct 2026 |
| Q24 | Coach: Video Redesign | Shipped (tooling, no app version) | | Coach video redesign, 31 Oct–1 Nov 2026 |
| Q25 | Coach: Frame-Accurate Chapters | Shipped 3.43 | | Coach timings, level picker, 1 Nov 2026 |
| Q26 | Window: Picture in Picture | Shipped 3.44 | | Floating window picture in picture and audit fixes, 1 Nov 2026 |
| Q27 | Interface: Landscape Tab Bar Fit | Shipped 3.45 | | "Exerc" cut off on its side, 1 Nov 2026 |
| Q28 | Hygiene: Toggl Removal | Shipped 3.46 | | Get rid of Copy for Toggl, 2 Nov 2026 |
| Q29 | Session: Song Rating Removal | Shipped 3.47 | | Remove "Rate the song", 2 Nov 2026 |
| Q30 | Atlas: Lightbox Core | Shipped (tooling, no app version) | | Visual App Atlas stage 1, Lightbox, 2 Nov 2026 |
| Q31 | Atlas: Map and Notes | Shipped (tooling, no app version) | | Visual App Atlas stage 2, map, notes, export, changes since last scan, 2 Nov 2026; re-scoped onto the Atlas kit, 2 Nov 2026, 19:50; widened with the Atlas kit 1.1 phone pass, 3 Nov 2026, 11:21 |
| Q32 | Exercises: Redesign | Shipped 3.48 | | Exercise patterns the app plays, Exercise page redesign (both 31 Oct), merged 2 Nov 2026 |
| Q33 | Interface: Glass Native Tuning | Shipped 3.49 | | Glass tuning Recon and glass inventory, 2 Nov 2026 |
| Q34 | Interface: Native Menus and Controls | Retired → Q41 | | Component inventory (round 2), worth doing plus smaller wins, 2 Nov 2026; on hold for the parts kit from 2 Nov, replaced by Q41 at its Render on 4 Nov 2026 |
| Q35 | Atlas: Starting States | Shipped (tooling, no app version) | | Atlas: more starting states (Not scheduled idea), from the screen-flow canvas update, 3 Nov 2026 |
| Q36 | Interface: Screen IDs | Shipped 3.50 | | Screen IDs blueprint (permanent IDs for every screen, part names, flows, saved-data list), 3 Nov 2026 |
| Q37 | Session: Song Ladder | Shipped 3.52 | | Song ladder, pitch test page, "Prototype · Song ladder and bridge-aware patterns" (v1–v3), 2 Nov 2026 |
| Q38 | Exercises: Bridge-Aware Patterns | Shipped 3.53 | | Bridge-aware patterns, Find your bridge, same prototype, 2 Nov 2026 |
| Q39 | Songs: Key and Scale Lanes | Shipped 3.54 | | Key detection, scale lanes, suggested patterns, same prototype (v2), 2 Nov 2026 |
| Q40 | Interface: Value Set and Test | Shipped 3.51 | | The value test (consistency audit of 3.49, 2 Nov 2026; called Q35 in early notes before Q35 went to Atlas: Starting States) |
| Q41 | Interface: Parts Kit Move | Shipped 3.55 | | The move of Vocal Sessions onto the parts kit (replaces Q34), Blueprint 4 Nov 2026 |
| Q42 | Songs: Sheet Music Reader and Score | Shipped 3.56 | Heavy | Sheet music reader, milestone M1a of the Sheet Music Reader Blueprint (draft 11), 4 Nov 2026; prototype "Sheet music reader · prototype" (v2) |
| Q43 | Audio: Recorded Piano and Soft Tone | Shipped 3.57 | Medium | Sound test, "Sound test · Vocal Sessions" prototype (v3): options 2 and 4, the pop on Piano-ish, 4 Nov 2026 |
| Q44 | Interface: Motion Smoothness | Shipped 3.58 | Light to medium | Motion and performance review of 3.55, fixes 1 to 5 (the nudge, the slow start, Today resting, the hidden corner animation, the exercise glow), 4 Nov 2026 |
| Q45 | Interface: Kit Top Bar and Search | Shipped 3.59 | Medium | The same review's 5b to 5e: the top blur over the bar's buttons, Today's title on kit part 3, the top bar and soft edge on kit parts 2 and 51, search at the bottom on kit part 6, 4 Nov 2026 |
| Q46 | Atlas: Screen States | Shipped (tooling, no app version) | Light to medium | Atlas capture speed-up, "Atlas screen states and fast pictures" Blueprint piece B, layers 1 and 2 of the capture Recon, 4 Nov 2026 |
| Q47 | Songs: Sheet Music Guide and Views | Shipped 3.60 | Medium to heavy | Sheet Music Reader Blueprint draft 11, milestone M1b, 5 Nov 2026 |
| Q48 | Interface: Name Every Button | Shipped 3.61 | Medium | Name every button (Not scheduled idea, 4 Nov 2026), "Button names plan" (overnight card, 5 Nov 2026), Blueprint draft 2 and its Recon, 5 Nov 2026 |
| Q49 | Interface: Draw Speed and One Cancel | Shipped 3.62 | Light to medium | Random taps and speed Recon of 3.61, 5 Nov 2026 |
| Q50 | Interface: One Door Rule | Shipped 3.63 | Light | UI consistency audit of 3.62, fix group A (findings 1 to 3), 5 Nov 2026 |
| Q51 | Songs: Kit Search Bar | Shipped 3.64 | Medium | The same audit, fix group B (finding 4) |
| Q52 | Interface: Kit Motion Match | Shipped 3.65 | Light to medium | The same audit, fix group C (findings 5 to 7; decisions D20 to D22) |
| Q53 | Interface: Kit Buttons | Shipped 3.67 | Medium | The same audit, fix group D (findings 8 and 9) |
| Q54 | Interface: Value Tidy and Guard | Shipped 3.68 | Light to medium | The same audit, fix group E (findings 10 to 12) |
| Q55 | Interface: Element Sheet Values | Shipped 3.69 | Medium | The same audit, fix group F (finding 14); "values come later" in the element sheet |
| Q56 | Settings: Reset All Alert | Shipped 3.71 | Light | The same audit, finding 13 (decision D23) |
| Q57 | Songs: Sheet Music Formats | Shipped 3.66 | Medium to heavy | UG's own PDF download rejected by 3.56 to 3.58 (finding, 4 Nov 2026), the vector PDF Recon and the Sheet Music Formats Blueprint (draft 1), 5 Nov 2026 |
| Q58 | Interface: Liquid Glass Tab Bar | Shipped 3.72 | Light | Tab bar bubble (Recon, 5 Nov 2026), the tuned prototype and its template, Liquid Glass tab bar Blueprint piece B |
| Q59 | Tests: Random Taps Seed 11 | Shipped 3.70 | Light | Random taps seed 11 "nothing tappable" Recon of 3.69, 9 Nov 2026; the seed 11 note once filed under Today widgets |
| Q60 | Interface: Reference Sheets | Shipped 3.74 | Medium | Reference sheets: elements, saved data and wording (Not scheduled idea, 4 Nov 2026; Ivan: high priority), the element sheet idea notes, and the Reference sheets Recon and Blueprint draft 2, 12 Nov 2026 |
| Q61 | Window: Track After Play-Along | Shipped 3.75 | Light | Bug: no floating window for a track started during play-along (Not scheduled, Priority 1, found while building Q26, 2 Nov 2026), rechecked on 3.72 and the Track After Play-Along Blueprint, 12 Nov 2026 |
| Q62 | Today: Practice Room | Shipped 3.73 | Medium | Today critique of 3.72 (5 Dec 2026), wireframe B · Practice room, "Vocal Sessions · Today B · prototype" (v1–v5, rebuilt on the parts kit in v5), 5–9 Dec 2026 |
| Q63 | Window: Redraw and Random-Tap Checks | Shipped 3.76 | Light to medium | Bug: the floating window missing after random taps (Not scheduled, Priority 1, found while building Q44, 4 Nov 2026), the floating window missing Recon of 3.72 and the Floating window: redraw and random-tap checks Blueprint (proposed as Q62), 12–14 Nov 2026 |
| Q64 | Songs: Song Hub Phase 1 | Shipped 3.77 | Medium to heavy | Song hub Recon (5 Nov 2026, with Ivan's comments), the charts "Song hub · how it all connects", and the Song hub phase 1 Blueprint draft 2, checked against 3.73 on 10 Dec 2026 |
| Q65 | Interface: Bug Sweep | Shipped 3.78 | Light | Gemini's 3.77 audit ("6x" packages, its own numbers Q65–Q73 not used), the vetting of 17 Dec 2026 and the Vetted fixes Blueprint, item 1 |
| Q66 | Audio: Recording and Playback Safety | Shipped 3.79 | Light to medium | The same audit and Vetted fixes Blueprint, item 2 |
| Q67 | Data: Restore Safety | Shipped 3.80 | Light | The same audit and Vetted fixes Blueprint, item 3 |
| Q68 | Songs: Score Reader Real-File Fixes | Shipped 3.81 | Medium | Gemini's "missing notes" review of the sheet music reader (MN-01 to MN-20), its vetting and the Score Reader Real-File Fixes Blueprint, 18 Dec 2026 |
| Q69 | Interface: Tab Bar Lag | Shipped 3.82 | Medium | App lag Recon of 3.77 (tab bar bubble, 11 Dec 2026) and the Vetted fixes Blueprint, item 4 (with Parts kit 1.5.0) |
| Q70 | Songs: Takes Page | Shipped 3.83 | Medium | Song Takes page Recon (11 Dec 2026, proposed there as Q65), "Takes page" prototype v1 and the Takes page Blueprint draft 1, 18 Dec 2026 |
| Q71 | Songs: Song Hub Phase 2a | Shipped 3.84 | Medium to heavy | Play together; song hub phase 2 Recon (11 Dec 2026), Gemini's phase 2 research and its vetting, and the Song hub phase 2a Blueprint draft 1, 18 Dec 2026 (M5 of the Sheet Music Reader Blueprint, first half) |
| Q72 | Tests: Faster Runs | Shipped 3.85 | Light to medium | The same audit and Vetted fixes Blueprint, item 5 |
| Q73 | Interface: New App Icon | Approved — awaiting Build | Light | The coral icon options and two Gemini-made icons (19 Dec 2026); Ivan picked the ribbon wave, made iOS-ready, and the New App Icon Blueprint, 19 Dec 2026 |
| Q74 | Interface: Friendly Look | Retired | Medium | Gemini's warm "Unedo-inspired" redesign Blueprint and its vetting, the friendly look Recon and the three-then-four-look look-book (21 Dec 2026), and the Friendly Look Blueprint, 21 Dec 2026 |
| Q75 | Songs: Song Hub Phase 2b | Approved — awaiting Build | Medium | Sheet as a timing input; song hub phase 2 Recon (11 Dec 2026), Gemini's phase 2 research and its vetting, and the Song hub phase 2b Blueprint draft 1, 21 Dec 2026 (M5 of the Sheet Music Reader Blueprint, second half) |
| Q76 | Interface: Theme Switch | Approved — awaiting Build | Medium | The Opus 5.6 redesign (21 Dec 2026), item 1 of 5 of its version 4.0 Blueprint; replaces Q74 |
| Q77 | Interface: New Look Core | Approved — awaiting Build | Heavy | The Opus 5.6 redesign (21 Dec 2026), item 2 of 5 of its version 4.0 Blueprint; replaces Q74 |
| Q78 | Songs: New Look | Approved — awaiting Build | Heavy | The Opus 5.6 redesign (21 Dec 2026), item 3 of 5 of its version 4.0 Blueprint; replaces Q74 |
| Q79 | Session: New Look | Approved — awaiting Build | Medium to heavy | The Opus 5.6 redesign (21 Dec 2026), item 4 of 5 of its version 4.0 Blueprint; replaces Q74 |
| Q80 | Interface: Version 4.0 | Approved — awaiting Build | Medium to heavy | The Opus 5.6 redesign (21 Dec 2026), item 5 of 5 of its version 4.0 Blueprint; replaces Q74 |

Work shipped before this standard (for example Track 1 and Song Clock A1) keeps its version numbers and has no queue ID.

Every item also follows [MAINTAINING.md](MAINTAINING.md): its [tests](MAINTAINING.md#tests), [rules that keep old data working](MAINTAINING.md#rules-that-keep-old-data-working), [changelog](MAINTAINING.md#the-changelog-page), [releasing](MAINTAINING.md#releasing) and [style](MAINTAINING.md#style). On top of that:

- **Check the previous build is live first.** Use the item's **Needs** line. If it records that its required version was verified on `main`, that satisfies this check; otherwise look for the version in `CHANGELOG.md` on `main`. If it isn't there, stop and tell Ivan.
- **Never push with failing tests.** If something can't be finished, commit nothing, leave the item here and report plainly.
- **Everything that moves uses the shared springs.** Every new sound starts through `NOW.start()`.
- **The repo is public.**
  - Never commit real music, recordings, the coach video, course media, lyrics or backups.
  - Never commit with Ivan's personal email. Claude commits as `Claude <noreply@anthropic.com>`.

---

## Release order

Build top to bottom; each still needs its own **Build**. One line per item: `N. Q## — reason`, with "needs Q##" for anything that must ship first. Names live in the table above. The paragraph under Order below is the history behind it.

1. Q75 — ready: needs nothing unshipped (Q68 and Q71 shipped); the print's section names on the waveform and in Notes, and Time from the sheet through the timing guard; recommended before the redesign's builds (Ivan, 22 Dec 2026)
2. Q73 — on hold until its launch ripple has a design (Ivan, 21 Dec 2026, 17:00; work so far is on the branch `q73-new-app-icon`); the new ribbon-wave app icon, the launch screen's logo and all 50 launch screens redrawn to match, `icon.png?v=4` (Ivan, 19 Dec 2026)
3. Q76 — needs Q75 (song hub phase 2b), so Classic includes it; the original app kept whole in `classic/` and a Theme choice in Settings, with Classic the default until 4.0 (Ivan, 22 Dec 2026)
4. Q77 — needs Q76; the redesign's colours, the nav bar with search inside it, the ribbon, Today, Progress and Search (Ivan, 22 Dec 2026)
5. Q78 — needs Q77; Songs, the song page, takes and the song player in the new look (Ivan, 22 Dec 2026)
6. Q79 — needs Q78; sessions, Song practice and Exercises in the new look (Ivan, 22 Dec 2026)
7. Q80 — needs Q79; Settings, the guide, the small menus and launch, then the new look becomes the default as 4.0 (Ivan, 22 Dec 2026)

### Any time

Nothing is waiting here right now.

## Order (3 Nov 2026)

**Q76 to Q80** (Render 22 Dec 2026, 21:34, "Render"): the Opus 5.6 redesign as version 4.0, in five builds, every *Default if unanswered* taken; Classic is the 3.x app kept whole (Ivan, 22 Dec 2026, 00:31). Each needs the one before it. Classic stays the default until Q80, which is 4.0. Q75 goes first, so Classic keeps song hub phase 2b. Q76 doesn't wait for Q73, which is on hold.

**Q75** (Render 22 Dec 2026, 21:34, "Render song hub 2b"): the print's section names and Time from the sheet, the second half of M5; needs nothing unshipped, and the redesign's plan recommends building it before its five builds, so it sits first in Release order.

**Q72** shipped in 3.85 (Build 21 Dec 2026, 16:37, "Vocal Sessions Q72 Build", in a fresh chat): `t.page()` loads the app once with the data seeded by an init script, the launch screen has no minimum wait with motion off, `run.py` starts the slowest files first (`test_zoom`, `test_native`) and keeps two jobs per processor (one per processor was measured slower: 1075 s against 772 s; Ivan asked on the Build), GitHub caches Chromium and pip, about 400 fixed waits in `test_batch12`, `test_coach` and `test_clock` became `settle()` or a condition, and the Atlas's F-02 check expects the Q62 flow; full run here 847 s → 772 s (MAINTAINING › Tests › Faster runs); its scope is in this file's history and the handoff. **Q74** (Render 21 Dec 2026, 16:36, "okay im happy with that, render"): the Friendly Look Blueprint, every *Default if unanswered* taken, on the system font (Ivan, 16:33: "the redesign but with the system fonts"). Vocal Sessions only: the app look skill doesn't change. It needs Q73 first and sits after it in Release order. Coral as the main colour goes ahead although the icon's red was turned down for that on 19 Dec 2026, because the friendly look was picked with it. **Q71** shipped in 3.84 (Build 21 Dec 2026, 11:27, "Vocal Sessions Q71 Build", in a fresh chat): a song with a track and sheet music is lined up once on Line up with the track (VS-116: the first sung note, then a late bar, by Now, dragging the strip and nudges, Hear it, up to 8 points, Done; Clear line-up with Undo), kept in `score.anchors` (checked one by one on loading), and mapped through every tempo mark (`MAP`, `js/lineup.js`); then Play in either view plays the guide over the track as one sound (`MELPLAY.together()`, the track under it through `TRACK.along` with an owner), the track leading the time (25 ms checks, nudges under 80 ms, a fresh plan at 80 ms or more), views switching without a pause, one speed with the 1.2× lock, the guide's level Off · Quiet · Full, octave moves only, J, one window (the guide's), locking pausing both, the lock screen's buttons on both, a bar lane on the waveform and loops shared across the views; a track of another length marks Check line-up (MAINTAINING › Playing together; `tests/test_hub.py` › `together`); its scope is in this file's history and the handoff. **Q70** shipped in 3.83 (Build 20 Dec 2026, 09:27, "q70 build"): a song's takes on their own page, VS-115 (`U.view = 'sgtakes'`, VS-054's sheet retired), pushed from the song page's Takes button and a section's takes pill on iPhone and zoomed on iPad and Mac, with Back and swipe back to the song page; All takes under kit section headers (no folding), the kit's swipe row (left: Star and Delete) and hold, Record again in a section's dock, a section take staying on the lyrics with a Listen toast (`DET.takeIn()` gone), Search, Today's Latest take and the floating window opening the page, and a playing take carrying on in the window after Back while a paused one stops (MAINTAINING › Recordings; `tests/test_takes_page.py`); its scope is in this file's history and the handoff. **Q69** shipped in 3.82 with Parts kit 1.5.0 (Build 19 Dec 2026, 21:10, "Build it now", in a fresh chat): the bar's picture made once per size and look (not the pick, not a tab's colour), the lens warmed up and its canvas sized while the page is idle after launch, a cancelled drag going back and a drag landing under the finger, a lost WebGL context ending the bubble and rebuilding when it returns, the bubble ending with its bar, Search, a resize or a hidden page, Escape closing one overlay, a fading dim letting taps through; the app's `.vs-notab` set in place (and the search circle's mark ignored by the kept-bar check), the click bridge by `pointerId`, the top bar's cross-fade after a tap, and Today's shapes settling after 20 s and carried across redraws. A tab tap's touch-down work went from 4 to 7 ms (about 20 ms on the first tap) to about 1 ms; the kit's page-wide watchers cost 0.03 ms a frame in playback, so they stay (MAINTAINING › Parts kit, Today's gradient); its scope is in this file's history and the handoff. **Q69** widened (19 Dec 2026, 20:32, Ivan's "Fold my recommended set"): seven of Gemini's Liquid Glass nav bar findings, vetted against 3.81, join it (four in Parts kit 1.5.0, three in the app); it stays first in Release order and its effort is now medium. **Q73** (Render 19 Dec 2026, 19:22, "Render"): the new app icon, the white ribbon wave on an orange-to-deep-red gradient that Ivan picked from two Gemini-made icons, made iOS-ready (full square, no see-through corners), with the launch screen's logo and launch screens to match. It needs nothing unshipped and sits last in Release order; it touches only images, `index.html` and `sw.js`. Making the icon's red the app's main colour was looked at and turned down the same evening (97 of 107 screens would change; "not worth changing"). **Q65 to Q72** (Render 18 Dec 2026, 15:02, "lets render the 3 blueprints thats ready, also the takes page, put them in order of priority"): four Blueprints in one instruction, every *Default if unanswered* taken, numbered by priority. Real bugs and data safety first (Q65 to Q67, from the vetting of Gemini's 3.77 audit), then the score reader fix (it loses 30 to 70% of the notes on real Download PDFs; Q68), the tab bar lag (Q69, with Parts kit 1.5.0), the Takes page (Q70, proposed in its Recon as Q65), Play together (Q71) and faster tests last (Q72). Each is its own build in a fresh chat; the Release order lines give what each needs. **Q68** shipped in 3.81 (Build 19 Dec 2026, 19:17, "Vocal Sessions Q68 Build", in a fresh chat): the score reader keeps the font from one text block to the next (saved with `q`/`Q`), joins notation and tab on a spread-out last page (under 20 staff spaces), reads tuplet numbers printed as text (level or slanted brackets; never an ending), keeps X noteheads as rests, counts stacked dots once, takes ties only from curves ending at the next note on the same step (keeping the accidental over a barline), works lengths out from rounded ticks, never reads a bar with notes as a multi-bar rest, has no 'range' or 'jump' mutes on `score-pdf`, counts the guitar-part guard as the picture reader does (Ivan's OK in the Build), and `READER` is 3 with Read again on VS-066 for older Download PDF scores; on Ivan's 5 real Download PDFs it finds 0.2 to 2.5% more notes than their Safari prints (from 30 to 70% fewer) and nearly every word (MAINTAINING › Sheet music); its scope is in this file's history and the handoff. **Q67** shipped in 3.80 (Build 19 Dec 2026, 18:22, "Vocal Sessions Q67 Build", in a fresh chat): a restore stops with nothing changed when its undo copy can't be saved (recordings or scores; an earlier copy kept, a half copy cleared), the recordings are swapped in one transaction for restore and Undo (`replaceTakes()`), and a backup is built from one Blob per recording, for the file and its check code, with the pieces let go of before the read-back (60 MB of takes: the page peaked at about half the memory) (MAINTAINING › Backups); its scope is in this file's history and the handoff. **Q66** shipped in 3.79 (Build 19 Dec 2026, 12:12, in a fresh chat): a take's player and the coach video let go of their blob address safely (`letGoMedia()`, the URL revoked a moment later; test_ladder's `ERR_FILE_NOT_FOUND` gone in 10 runs), `stopRec()` in order with a 1.5 s fallback (`recDone()`), a failed recorder or a microphone that goes stops and saves, a paused take stops drawing, the pattern player's engine rests 1.5 s after its last note, the loop timers in `js/track.js` and `js/coach.js` set again only when their moment moves, and a clock or guide paused from the window keeps its place in one sound at a time (MAINTAINING › Recordings, The floating window, The pattern player, The track player); its scope is in this file's history and the handoff. **Q65** shipped in 3.78 (Build 18 Dec 2026, 15:09, in a fresh chat): Search's field blur redraws only the bar, a take's Rename buttons keep the field's focus, the later of each clashing class renamed (`.lgdot`, `.patcard`, `.patrange`, `.pitchchart`), Escape closes one layer (`escKit`), `fmtLen` rounds first, Backup ready lets go of its file, and backups' unsafe record IDs renamed on reading (`safeIds()`) (MAINTAINING › Search, Keyboard, Backups, Style); its scope is in this file's history and the handoff. Two Blueprints proposed VS-115, so screen IDs follow build order: Q70 takes VS-115 and Q71 VS-116 (if the order changes, the one built first takes VS-115). **Q64** shipped in 3.77 (Render 10 Dec 2026, 20:36, every default; Build 11 Dec 2026, in a fresh chat, after Q63): the track player and the Sheet music page are one song player (VS-010, Waveform · Notes; VS-108 merged in, VS-099 into its one ⋯, VS-066), one Track row on the song page, one speed (`hubSpeed`, the speed pill and the kit's slider, the 1.2× lock with VS-113), the timing guard (`ckWrite()`, sources, the preview VS-114, Undo kept in `vocalTimingUndo`), J/K/L (VS-112) and Practise in key from a bar's top note (MAINTAINING › The song player, The timing guard, Keyboard); its scope is in this file's history and the handoff. **Q63** shipped in 3.76 (Render 10 Dec 2026, 15:15; Build 11 Dec 2026, in a fresh chat, after Q61): `NOW.start()` redraws the floating window once when the sound it stops is the one the window shows (`fwRedrawSoon()`), and the random taps print the window's state on a window failure, check the window against `fwPick()` (reported after 500 ms), use `KEYS.typing()` and skip a window mid-swap (MAINTAINING › The floating window, Known test issues › The window's printed state); the missing window's cause is still not proven; its scope is in this file's history and the handoff. **Q61** shipped in 3.75 (Render 12 Nov 2026, 04:54; Build 10 Dec 2026, in a fresh chat, after Q60): a track started while play-along runs gets its floating window. The track's pause handler no longer counts play-along's own late pause, or a pause that arrives with the audio playing again, as you pausing the track; `test_pip.py` › `show()` starts the track over a running play-along, and `along` checks a song row's play and the song's own track over play-along, and that a track you pause on its own screen leaves no window (MAINTAINING › The floating window); its scope is in this file's history and the handoff. **Q60** shipped in 3.74 (Render 12 Nov 2026, 04:46; Build 10 Dec 2026, in a fresh chat, after Q62): saved data moved to `reference/saved-data.md` (Status, Last checked, `vocalBeforeUpgrade` folded under Retired; MAINTAINING › Where data lives links to it), the wording sheet `reference/wording.md` built from `js/` by `tools/reference/wording.py` (all six kinds, slots, Couldn't read), the reference page `reference/index.html` built from the three sheets by `tools/reference/page.py`, the element sheet linking `tools/parts-kit/REPLACED.md`, and `test_screens.py` › `wording` and `page` (MAINTAINING › Screen IDs › The wording sheet, The saved-data sheet and the reference page); its scope is in this file's history and the handoff. **Q63** (Render 10 Dec 2026, 15:15): the floating window bug from Not scheduled, Priority 1 (missing after random taps), not reproduced on 3.72 in its Recon, so this item closes the two gaps found and makes the next sighting explain itself. It needs nothing unshipped and comes after Q61 in Release order, since both edit MAINTAINING › The floating window. **Q62** shipped in 3.73 (Render 9 Dec 2026, 10:48; Build 9 Dec 2026, in a fresh chat, built ahead of Q60 and Q61, which touch other code): from the Today critique of 3.72 and the Today B prototype (v5, on the parts kit), Today (VS-001) is a practice room: the week line, the Session and Songs cards, Resume with ••• (VS-110), the Latest take card and All takes (VS-109), the day sheet (VS-111) and the quiet backup line; Session saved's Done now fades, since the arch it moved onto is gone (MAINTAINING › Today); its scope is in this file's history and the handoff. **Q46** shipped on 12 Nov 2026 as tooling, no app version (Render 4 Nov 2026, 21:29, with Atlas kit 1.2.0; held until Q48 named the buttons; Build 12 Nov 2026, in a fresh chat, after Atlas kit 1.2.0 landed): Vocal Sessions' Atlas runs on Atlas kit 1.2.0, with a state for every Live screen in `tools/atlas/states.py` (92 by their real taps, by part name; 16 with a written reason in `NO_STATE`), `test_atlas.py coverage` with no browser, and the rescan rules: "rescan the Atlas" is the pictures-only scan, "full rescan" taps every button, and an app build that changes screens runs the pictures pass for its Screens line (`tools/atlas/README.md` › Screen states, Unnamed parts; MAINTAINING › Visual App Atlas); its scope is in this file's history and the handoff. **Q61** (Render 12 Nov 2026, 04:54): the first bug under Not scheduled, Priority 1 (a track started during play-along gets no floating window), rechecked on 3.72 and planned in the Track After Play-Along Blueprint. It needs nothing unshipped and comes after Q60 in Release order; the two touch different code. **Q60** (Render 12 Nov 2026, 04:46): the Reference sheets idea from Not scheduled (Priority 1, Ivan: high priority), planned in the Reference sheets Recon and Blueprint draft 2. The element sheet shipped already (3.61, Q48; values in 3.69, Q55), so Q60 adds the other two sheets and the visual page. It needs nothing unshipped and is next in Release order. **Q56** shipped in 3.71 (Render 5 Nov 2026, 08:04; Build in the same instruction, built 11 Nov 2026 in a fresh chat): Reset all data (VS-082) is the kit's alert with Back up first, Delete everything (red) and Cancel, stacked (D23), through `HOST`'s alert taking more than one `.cta` (Parts kit 1.3's `actions`); VS-082's kind is Alert, with `back-up-button` named beside `confirm-button` and `cancel-button`; the app pins Parts kit 1.3.0 (MAINTAINING › Settings, Parts kit); its scope is in this file's history and the handoff. **Q59** shipped in 3.70 (Render 10 Nov 2026, 01:16; Build 11 Nov 2026, in a fresh chat): from the random taps seed 11 Recon of 3.69, the random taps clear their old tap labels before tagging (`VIS` in `tests/test_fuzz.py`), and the song length picker closes when the screen changes width, as menus do (MAINTAINING › Song Clock › The length picker, Known test issues); Ivan placed it before Q56 so the random taps stop failing GitHub's runs; its scope is in this file's history and the handoff. **Q58** shipped in 3.72 (Render 5 Nov 2026, 23:14, with Parts kit 1.4.0 in the same instruction; Build 11 Nov 2026, in a fresh chat): piece B of the Liquid Glass tab bar Blueprint, the app on Parts kit 1.4.0 with the kit's Liquid Glass bubble on the tab bar (`tabBar.bubble`, every value the kit's, no D-number), the bar kept when only the picked tab changes and a tap while the bubble is up opening the tab under the finger (MAINTAINING › Parts kit); its scope is in this file's history and the handoff. **Q55** shipped in 3.69 (Render 5 Nov 2026, 08:04; Build in the same instruction, built in a fresh chat): the element sheet's new columns (Kit part by gallery number, Press, Corner, Motion, Reason), read from the app by `tools/reference/elements.py` (headless, the sample data, motion off, four passes) and mapped back to their names, an app's own part with its reason from `REASONS`, unreached parts listed, and `test_screens.py` › `reference` (MAINTAINING › Screen IDs › The element sheet); its scope is in this file's history and the handoff. **Q54** shipped in 3.68 (Render 5 Nov 2026, 08:04; Build in the same instruction, built in a fresh chat): every animation the audit marked "Name" took its named value or spring, the eight near-copy curves went to `gentle`, `ripple` or `--ease-knob`, the code's own timings are named in `MOTION.ZOOM` and `MOTION.LAUNCH` (`MOTION.ms` reads the named ones), corners within 2 pt of a name took it, the kit's shadows and `--on-accent` replaced hand-written ones, `pop`, `up` and `pmIn` are gone and the Changelog's now dot rests after three pulses; `test_values.py` now also checks shadows, hex colours and the code's times and keyword easings, every value left with a reason (MAINTAINING › Value set); its scope is in this file's history and the handoff. **Q53** shipped in 3.67 (Render 5 Nov 2026, 08:04; Build in the same instruction, built in a fresh chat): every button presses through the parts kit (parts 12, 14, 15; `KITPRESS` in `js/gestures.js` gives each its kind), the picking chips are the kit's (part 18), Your voice's and Find your bridge's steppers the kit's stepper (part 24), and `PRESS`, `.pressing` and `--lift` are retired (MAINTAINING › Glass › The press; `tools/parts-kit/REPLACED.md` › Buttons); its scope is in this file's history and the handoff. **Q57** shipped in 3.66 (Render 5 Nov 2026, 10:45; Build 5 Nov 2026, in a fresh chat): readers in a list (`FORMATS` in `js/melodyread.js`), the score reader for UG's own Download PDF (`score-pdf`) beside the picture reader (`ug-print`, unchanged), the words, tempo marks, title and artist from the print, the new guards, and the sheet view drawing these PDFs' lines (MAINTAINING › Sheet music › Readers); its scope is in this file's history and the handoff. **Q52** shipped in 3.65 (Build 5 Nov 2026, in a fresh chat): the page behind a sheet shrinks on the kit's sheet spring and comes back on its leave timing (D21), the push uses kit part 10's 33% and 10% (D22), and Reduce Motion fades are the kit's 100 ms with the session's flash kept as a 650 ms cue (D20) (MAINTAINING › Motion › Kit motion match); its scope is in this file's history and the handoff. **Q51** shipped in 3.64 (Build 5 Nov 2026, in a fresh chat): Songs' own search on iPhone opens the kit's search field in the dock (part 6) in the tab bar's place, filters the Songs list and closes with ✕; the old Songs bar, `.tabbar` rules and `--kb` are gone; its scope is in this file's history and the handoff. **Q50** shipped in 3.63 (Build 5 Nov 2026, in the same chat as the audit, Ivan's choice): the door rule (MAINTAINING › Motion › The door rule), the gear, Today's suggested rotation, Show all sessions and song practice, the song page's Song practice row and Exercises' Add coach video push, and Back returns to the tab you were on; its scope is in this file's history and the handoff. **Q50 to Q56** (Render 5 Nov 2026, 08:04, with Build in the same instruction): the UI consistency audit of 3.62 split into seven items, highest priority first (Ivan: "break it up into segments, high priority first then set it up as a Q## with the standard naming"). They build one after another in Release order, since each touches `css/app.css` or `js/zoom.js`. Q56 also needs Parts kit 1.3.0 (an alert with more than one action), Rendered in the same instruction. **Q49** shipped in 3.62 (Render 5 Nov 2026, 03:52, given ahead with Q48 and recorded once its Recon was written; Build in the same instruction): from the random-taps and speed Recon of 3.61, draws no longer force an early layout (the top bar's width by a ResizeObserver, the floating window placed on the next frame, no scroll back at the top), dates use one formatter each (`fmtDate`), VS-101 and VS-102 have one Cancel, and an open menu closes when the screen changes width (MAINTAINING › Native bars, The floating window, Menus, Style › Dates); its scope is in this file's history and the handoff. **Q48** shipped in 3.61 (Render 5 Nov 2026, 03:52; Build in the same instruction, overnight): every button and control has a part name, most by their action in the register's new `actions` list, with the nine naming rules, `test_screens.py` › `coverage`, the Atlas tapping by name (`NAME()`, `TAP()`) and `reference/elements.md` (MAINTAINING › Screen IDs › Naming rules); its scope is in this file's history and the handoff. Atlas kit 1.2.0, then Q46, can now be built. **Q47** shipped in 3.60 (Render 5 Nov 2026, 00:56; Build in the same instruction, overnight): milestone M1b of the Sheet Music Reader Blueprint, the Sheet music page (VS-108) with the dots and sheet views, the guide on the pattern player's sounds under NOW kind `melody`, the loop on the score and the speed on PAT's stops (MAINTAINING › The Sheet music page); its scope is in this file's history and the handoff. **Q46** (Render 4 Nov 2026, 21:29, with Atlas kit 1.2.0) is tooling with no app version, like Q30, Q31 and Q35, so it sits under *Any time*. Ivan held both until the app names its buttons first: the button-naming idea (Not scheduled, Priority 2) needs its own plan, Render and Build and ships first, then Atlas kit 1.2.0 (recorded in the kit's own handoff), then Q46. It touches only `tools/atlas/`, so it doesn't clash with Q43 to Q45. **Q44** and **Q45** (Render 4 Nov 2026, 18:36, with parts kit 1.2) come from the motion and performance review of 3.55. **Q45** shipped in 3.59 (Render 4 Nov 2026, 18:36; Build 4 Nov 2026, 21:35, built beside Q44 and landed after it): parts kit 1.2.0, the kit's top bar with its soft edge inside it behind the buttons (parts 2 and 51; the buttons at the app's own top area, D19), Today's date and title on the kit's large title (part 3, VS-001), and on the iPhone the search field at the bottom in the tab bar's place, riding above the keyboard (part 6, VS-017), with the zoom's own edge copy gone (MAINTAINING › Native bars, Search, Parts kit); its scope is in this file's history and the handoff. **Q44** shipped in 3.58 (Render 4 Nov 2026, 18:36; Build 4 Nov 2026, 21:35): `.wrap` is `display: flow-root` so the zoom's still copy lands where the real page is (no 6 pt drop on iPhone), VS-014's title row level with every page's, a quicker start in `zoom.js` (measurements read once before the redraw, no still for tabs and sheet buttons, the width kept, a push one frame sooner), Today's shapes resting, no corner animation behind sheets, and the exercise glow's three pulses (MAINTAINING › Motion, The hand-off rule and A quick start; `test_zoom.py` › `handoff`, `test_native.py` › `rests`); its scope is in this file's history and the handoff. **Q43** shipped in 3.57 (Render 4 Nov 2026, 18:28; Build 4 Nov 2026, 22:04): the recorded piano (`audio/piano/`, 17 MIT-licensed notes) replaces Piano-ish as the default sound, Soft tone is smoothed, and the player's new output (a fast limiter, a soft ceiling and a small room echo) gives chords room (MAINTAINING › The pattern player, Sound; `tests/test_sound.py`); its scope is in this file's history and the handoff. **Q42** shipped in 3.56 (Render 4 Nov 2026, 14:13; Build 4 Nov 2026, 19:22): the first of seven milestones in Ivan's Sheet Music Reader Blueprint (draft 11). His own Ultimate Guitar prints are read on the device, in a Worker with pdf.js 4.10.38 pinned in `js/vendor/`, into a score on each song (`MELODY`, `js/melody.js`; the reader `js/melodyread.js`), with every guard, the backups' `melodies` field and the Song page row (MAINTAINING › Sheet music); no page or playback yet (M1b, not yet Rendered); its scope is in this file's history and the handoff. **Q41** (Render 4 Nov 2026, 09:57) moves Vocal Sessions onto the parts kit and replaces **Q34**, which is now Retired. It needs parts kit 1.1 built first (a kit version, recorded in the kit's own handoff) and comes after Q38 and Q39. **Q39** shipped in 3.54 (Render 3 Nov 2026, 08:01; Build 4 Nov 2026, 10:10, built beside Q38 and landed after it): the song key on the song (`ext.key`), the key sheet (VS-098), scale lanes on pitch lines, Practise in <key> (VS-097) with the pattern player opened from outside an exercise (`PAT.guest`), and musictheoryjs and tonal pinned in `js/musictheory.js` and `js/tonal.js` (MAINTAINING › Key and scale lanes); its scope is in this file's history and the handoff. **Q38** shipped in 3.53 (Render 3 Nov 2026, 08:01; Build 4 Nov 2026, 10:06): your bridge with Find your bridge (VS-096), the bridge band, softer notes and cue on the exercise page, Stop one past last time, Last time and Listen while I sing (MAINTAINING › Bridge-aware patterns); its scope is in this file's history and the handoff. **Q37** shipped in 3.52 (Render 3 Nov 2026, 08:01; Build 4 Nov 2026, 00:38): the shared pitch listener (`PITCH`, `js/pitch.js`, with pitchy pinned in `js/pitchy.js`) and the song ladder on Application's card (MAINTAINING › The pitch listener, Song ladder); its scope is in this file's history and the handoff. Q38 and Q39 build on its pitch listener. **Q35** shipped on 3 Nov 2026 as tooling (Build 3 Nov 2026, 17:20): Vocal Sessions' Atlas now has starting states for the coach video, recording and takes, How did it go?, the peek card, Check timing's Overlaps, Past the new end and the rescued copy, a caption for every screen, the flows F-01 and F-02, and hand-written doors (`tools/atlas/README.md` › Starting states); its scope is in this file's history and the handoff. **Q40** shipped in 3.51 (Render 3 Nov 2026, 08:08; Build 3 Nov 2026, 17:19): the named value set at the top of `css/app.css`, `MOTION.EASE`, and `tests/test_values.py` with its shrinking known list (MAINTAINING › Value set); its scope is in this file's history and the handoff. **Q31** shipped on 3 Nov 2026 as tooling (Build 3 Nov 2026, 13:36): Vocal Sessions' Atlas now runs on Atlas kit 1.1.0 (`tools/atlas/kit/`), which its Build made first; its scope is in this file's history and the handoff. **Q37–Q39** (Render 3 Nov 2026, 08:01) are app builds, in that order after Q36, each with its own Build: Q37 brings the shared pitch listener that Q38 and Q39 use. **Q36** shipped in 3.50 (Render 3 Nov 2026, 08:00; Build 3 Nov 2026, 08:15): its register is `js/register.js`, since `js/screens.js` already held the main screens' code. **Q35**'s flows, captions and doors use its IDs. The same Render added Atlas kit 1.0's addition 14 (Stable IDs), still to be built with the kit. **Q35** (Render 3 Nov 2026, 00:39) comes after Q31, which reshapes the settings file it fills in; tooling with no app version, like Q30 and Q31. The same Render widened **Atlas kit 1.0** with additions 9–13 (in that kit's handoff), which Q31's kit copy brings and Q35 uses. **Q33** shipped in 3.49 (Render 2 Nov 2026, 17:41; Build 2 Nov 2026, 21:17). **Q34** (Render 2 Nov 2026, 18:12) is on hold for the parts kit (Ivan, 2 Nov 2026, 22:11); it uses Q33's materials and springs. **Q32** shipped in 3.48 (Render 2 Nov 2026, 15:56; Build 2 Nov 2026, 19:06). Q30 shipped as tooling (Build 2 Nov 2026, 17:57; `tools/atlas/`), and **Q31** builds on it (Render 2 Nov 2026, 15:55, in the same instruction as Q30; re-scoped by a fresh Render at 19:50 to put Vocal Sessions on the universal Atlas kit, built after Prototype kit 1.1 and Atlas kit 1.0; its own Build). Atlas kit 1.0 was built on 3 Nov 2026; Q31 was widened at 11:21 with the Atlas kit 1.1 phone pass, which its Build makes first. Both are tooling with no app version, like Q24, so they can be built outside the app queue's order. Q28 shipped in 3.46 and Q29 in 3.47 (Render 2 Nov 2026, 09:29; Build 09:33, in one instruction, built one after the other). **Q07** was moved back to [Not scheduled](#not-scheduled) on 4 Nov 2026 (16:23, Ivan), Priority 2, keeping its ID. Q27 shipped in 3.45 (Build 2 Nov 2026). Q25 shipped in 3.43 and Q26 in 3.44 (Build 2 Nov 2026); Q25–Q27 got Render on 1 Nov 2026 (19:59), in one instruction, each with its own Build. Q19 shipped in 3.39, Q20 in 3.40, Q21 in 3.41 and Q22 in 3.42. Q22 got Render on 31 Oct 2026 (20:59) and was built on the one-page session and the saved screen. Q19–Q21 got Render on 31 Oct 2026 (19:58), in one instruction, each with its own Build. They follow Q17 (shipped in 3.38; Q20 needs Q16's track-while-recording, shipped in 3.37). Q11–Q17 got Render on 30 Oct 2026 (06:42) and have all shipped. What has shipped is in the table's Status column. The audit items come from a read-only audit of 3.28.1 on 30 Oct 2026. Detailed findings, with file and line references and how each was checked, are in the audit (`vocal_sessions_audit_2026-10-30.md` in Ivan's project notes; ask him to attach it). Ivan can reorder. **Q41** shipped in 3.55 (Render 4 Nov 2026, 09:57; Build 4 Nov 2026, 13:14): Vocal Sessions on parts kit 1.1.0, the kit running the motion, its pop-ups, controls, tab bar and rows, and every decision one line in `js/parts.settings.js` (MAINTAINING › Parts kit; what it replaced: `tools/parts-kit/REPLACED.md`); it replaced **Q34**, now Retired; its scope is in this file's history and the handoff. **Q39** shipped in 3.54 (Render 3 Nov 2026, 08:01; Build 4 Nov 2026, 10:10, built beside Q38 and landed after it): the song key on the song (`ext.key`), the key sheet (VS-098), scale lanes on pitch lines, Practise in <key> (VS-097) with the pattern player opened from outside an exercise (`PAT.guest`), and musictheoryjs and tonal pinned in `js/musictheory.js` and `js/tonal.js` (MAINTAINING › Key and scale lanes); its scope is in this file's history and the handoff. **Q38** shipped in 3.53 (Render 3 Nov 2026, 08:01; Build 4 Nov 2026, 10:06): your bridge with Find your bridge (VS-096), the bridge band, softer notes and cue on the exercise page, Stop one past last time, Last time and Listen while I sing (MAINTAINING › Bridge-aware patterns); its scope is in this file's history and the handoff. **Q37** shipped in 3.52 (Render 3 Nov 2026, 08:01; Build 4 Nov 2026, 00:38): the shared pitch listener (`PITCH`, `js/pitch.js`, with pitchy pinned in `js/pitchy.js`) and the song ladder on Application's card (MAINTAINING › The pitch listener, Song ladder); its scope is in this file's history and the handoff. Q38 and Q39 build on its pitch listener. **Q35** shipped on 3 Nov 2026 as tooling (Build 3 Nov 2026, 17:20): Vocal Sessions' Atlas now has starting states for the coach video, recording and takes, How did it go?, the peek card, Check timing's Overlaps, Past the new end and the rescued copy, a caption for every screen, the flows F-01 and F-02, and hand-written doors (`tools/atlas/README.md` › Starting states); its scope is in this file's history and the handoff. **Q40** shipped in 3.51 (Render 3 Nov 2026, 08:08; Build 3 Nov 2026, 17:19): the named value set at the top of `css/app.css`, `MOTION.EASE`, and `tests/test_values.py` with its shrinking known list (MAINTAINING › Value set); its scope is in this file's history and the handoff. **Q31** shipped on 3 Nov 2026 as tooling (Build 3 Nov 2026, 13:36): Vocal Sessions' Atlas now runs on Atlas kit 1.1.0 (`tools/atlas/kit/`), which its Build made first; its scope is in this file's history and the handoff. **Q37–Q39** (Render 3 Nov 2026, 08:01) are app builds, in that order after Q36, each with its own Build: Q37 brings the shared pitch listener that Q38 and Q39 use. **Q36** shipped in 3.50 (Render 3 Nov 2026, 08:00; Build 3 Nov 2026, 08:15): its register is `js/register.js`, since `js/screens.js` already held the main screens' code. **Q35**'s flows, captions and doors use its IDs. The same Render added Atlas kit 1.0's addition 14 (Stable IDs), still to be built with the kit. **Q35** (Render 3 Nov 2026, 00:39) comes after Q31, which reshapes the settings file it fills in; tooling with no app version, like Q30 and Q31. The same Render widened **Atlas kit 1.0** with additions 9–13 (in that kit's handoff), which Q31's kit copy brings and Q35 uses. **Q33** shipped in 3.49 (Render 2 Nov 2026, 17:41; Build 2 Nov 2026, 21:17). **Q34** (Render 2 Nov 2026, 18:12) is on hold for the parts kit (Ivan, 2 Nov 2026, 22:11); it uses Q33's materials and springs. **Q32** shipped in 3.48 (Render 2 Nov 2026, 15:56; Build 2 Nov 2026, 19:06). Q30 shipped as tooling (Build 2 Nov 2026, 17:57; `tools/atlas/`), and **Q31** builds on it (Render 2 Nov 2026, 15:55, in the same instruction as Q30; re-scoped by a fresh Render at 19:50 to put Vocal Sessions on the universal Atlas kit, built after Prototype kit 1.1 and Atlas kit 1.0; its own Build). Atlas kit 1.0 was built on 3 Nov 2026; Q31 was widened at 11:21 with the Atlas kit 1.1 phone pass, which its Build makes first. Both are tooling with no app version, like Q24, so they can be built outside the app queue's order. Q28 shipped in 3.46 and Q29 in 3.47 (Render 2 Nov 2026, 09:29; Build 09:33, in one instruction, built one after the other). **Q07** was moved back to [Not scheduled](#not-scheduled) on 4 Nov 2026 (16:23, Ivan), Priority 2, keeping its ID. Q27 shipped in 3.45 (Build 2 Nov 2026). Q25 shipped in 3.43 and Q26 in 3.44 (Build 2 Nov 2026); Q25–Q27 got Render on 1 Nov 2026 (19:59), in one instruction, each with its own Build. Q19 shipped in 3.39, Q20 in 3.40, Q21 in 3.41 and Q22 in 3.42. Q22 got Render on 31 Oct 2026 (20:59) and was built on the one-page session and the saved screen. Q19–Q21 got Render on 31 Oct 2026 (19:58), in one instruction, each with its own Build. They follow Q17 (shipped in 3.38; Q20 needs Q16's track-while-recording, shipped in 3.37). Q11–Q17 got Render on 30 Oct 2026 (06:42) and have all shipped. What has shipped is in the table's Status column. The audit items come from a read-only audit of 3.28.1 on 30 Oct 2026. Detailed findings, with file and line references and how each was checked, are in the audit (`vocal_sessions_audit_2026-10-30.md` in Ivan's project notes; ask him to attach it). Ivan can reorder.

## Q65 · Interface: Bug Sweep

**Status:** Shipped in 3.78. **Render:** 18 Dec 2026, 15:02 ("lets render the 3 blueprints thats ready, also the takes page, put them in order of priority"), for item 1 of the Vetted fixes Blueprint (`vetted_fixes_blueprint.md` in Ivan's project notes, draft 1, 17 Dec 2026, checked against 3.77), every *Default if unanswered* taken. **Build:** 18 Dec 2026, 15:09 ("build q65"), in a fresh chat. The build handoff is in Ivan's project notes as `q65_interface_bug_sweep_handoff.md`.

- **Goal:** fix the small, visible bugs that the vetting of Gemini's 3.77 audit proved, each a change of one to ten lines.
- **Scope:**
  1. **Search result taps:** `js/search.js`'s `focusout` updates only the bar and doesn't rebuild `#flist`; a result pressed for 150 ms opens at 1280×800, 1024×1366 and 390×844 (`test_search.py`).
  2. **Take Rename taps:** the same pattern in `js/takes.js`; if it reproduces, the field's buttons don't blur it (`mousedown` → `preventDefault`).
  3. **Class clashes in `css/app.css`:** `.dot`, `.pcard`, `.prange`, `.pchart`; the Progress legend dot and the pattern player's three get their own names (*default taken*), with before and after screenshots, the element sheet and Screen IDs updated.
  4. **Escape closes one layer at a time:** `js/events.js` skips `closeSheet()` and the clock when `Parts.open > 0`; a test with a kit alert over a sheet.
  5. **`fmtLen(59.6)`** reads 1:00 (`js/songs.js`).
  6. **Backup ready's export file** is let go of when the sheet closes without saving (`pendingExport` in `closeSheet()`).
  7. **Record IDs from a backup** that aren't 1 to 64 letters, digits, `_` or `-` get a new safe ID on import, references remapped (*default taken: clean on import*); `test_backup.py` checks an ID with `"><img>` in it.
  8. One app version (the next free one), changelog headline ending "(Q65)", Screens line.
- **Out of scope:** Gemini's passive-listener, render and `SCR` changes.
- **Needs:** nothing unshipped (3.77 on `main`, checked 18 Dec 2026).
- **Done when:** the new checks pass; the full suite passes once before the push (MAINTAINING › Tests), and GitHub's run passes.
- **Checks:** `search`, `takes`, `backup` and the touched files while building; the full suite once before pushing. One receipt.

---

## Q66 · Audio: Recording and Playback Safety

**Status:** Shipped in 3.79. **Render:** 18 Dec 2026, 15:02 (the same instruction as Q65), for item 2 of the Vetted fixes Blueprint, every *Default if unanswered* taken (decision A: a take when the screen locks mid-recording stays as now). **Build:** 19 Dec 2026, 12:12 ("build q66"), in a fresh chat. The build handoff is in Ivan's project notes as `q66_audio_recording_and_playback_safety_handoff.md`.

- **Goal:** recordings and playback let go of what they hold, save even when the recorder fails, and stop costing battery when paused.
- **Scope:**
  1. **A take's address let go of safely** in `stopPlayback()` and the coach video's source swaps: handlers cleared, `pause()`, `removeAttribute('src')`, `load()`, then the blob URL revoked a moment later; the coach's 15 s fallback timer cleared. Check: `ladder` run 10 times alone without `ERR_FILE_NOT_FOUND`.
  2. **`stopRec()` in order:** the recording kept in a local, the microphone and mixers let go of only after `onstop` (1.5 s fallback); `mr.stop()` throwing still saves the take.
  3. **A failed recorder** (`onerror`, the microphone track ending) stops and saves what was recorded. *Decision A taken: going to the background mid-take stays as now.*
  4. **A paused take stops drawing:** `playTake()`'s frame loop stops on pause; zero frame callbacks a second after pausing from the window.
  5. **The pattern player's sound engine rests** about 1.5 s after its last note, and its keep-alive loop pauses on stop; the first note after resting is on time (iPhone check).
  6. **The loop timer isn't re-armed every frame** in `js/track.js` and `js/coach.js` (only when there's none, or the end moved by more than 8 ms; seeking, speed and loop changes still re-arm); `test_waveform`'s 0.75× jump-back check 5 times under load.
  7. **A clock or guide paused from the window keeps its place in one sound at a time** (`ckPause()`, `MELPLAY.stop()`); `test_pip` checks the clock's window doesn't come back.
  8. MAINTAINING (one sound at a time, recording); one app version, changelog headline ending "(Q66)".
- **Out of scope:** iOS `audioSession` switching; the rest of Gemini's playback list.
- **Needs:** nothing unshipped. Build after Q65, since both edit `js/session.js` and `js/takes.js`.
- **Done when:** the new checks pass; the full suite passes once before the push, and GitHub's run passes.
- **Checks:** `recording`, `ladder`, `coach`, `waveform`, `pip`, `patterns` and `sound` while building; the full suite once before pushing. One receipt.

---

## Q67 · Data: Restore Safety

**Status:** Shipped in 3.80. **Render:** 18 Dec 2026, 15:02 (the same instruction as Q65), for item 3 of the Vetted fixes Blueprint, every *Default if unanswered* taken. **Build:** 19 Dec 2026, 18:22 ("Vocal Sessions Q67 Build"), in a fresh chat. The build handoff is in Ivan's project notes as `q67_data_restore_safety_handoff.md`.

- **Goal:** a restore can't lose recordings, and making a backup uses less memory.
- **Scope:**
  1. **No restore without an Undo copy:** if saving Undo fails, the restore stops before touching recordings, with "Couldn't keep a copy to undo with. Nothing was changed." (*default taken: stop*).
  2. **Recordings replaced in one go:** clearing and writing takes in one storage transaction, for restore and Undo restore.
  3. **A lighter backup:** the file built from pieces, one per take; the bulky copy let go of before the read-back check; peak memory for 60 MB of takes reported before and after. The format stays v2; old backups still load.
  4. MAINTAINING › Backups; one app version, changelog headline ending "(Q67)".
- **Out of scope:** lazy take loading, a ZIP format, Reset all and pitch-cache tidy-ups.
- **Needs:** nothing unshipped. Build after Q65, since both edit `js/storage.js`.
- **Done when:** a backup, restore and Undo round trip keeps everything, takes included; the full suite passes once before the push, and GitHub's run passes.
- **Checks:** `backup` and `safety` while building; the full suite once before pushing. One receipt.

---

## Q68 · Songs: Score Reader Real-File Fixes

**Status:** Shipped in 3.81. **Render:** 18 Dec 2026, 15:02 (the same instruction as Q65), for the Score Reader Real-File Fixes Blueprint (`score_reader_real_file_fixes_blueprint.md` in Ivan's project notes, draft 1, 18 Dec 2026, checked against 3.77), every *Default if unanswered* taken; item 7 as Ivan chose on 18 Dec 2026. **Build:** 19 Dec 2026, 19:17 ("Vocal Sessions Q68 Build"), in a fresh chat; widened in the Build, with Ivan's OK (19 Dec 2026, 19:25, "do what's recommended"), by the guitar-part guard counting chords and stacks as the picture reader does, so All Of Me's Download PDF isn't refused. The build handoff is in Ivan's project notes as `q68_songs_score_reader_real_file_fixes_handoff.md`.

- **Goal:** UG's Download PDFs (`score-pdf`) read every note, as the Safari prints already do; today the reader drops 30 to 70% of the notes on real files, and nearly all the words.
- **Scope** (all in `js/melodyread.js` unless named):
  1. **The font is kept from one text block to the next** (`pageItems()`, `BT` resets only the position; text state saved with `q`/`Q` and forms; `TD`'s leading sign).
  2. **Notation and tab join on a spread-out last page** (`systemsOf()`: under 20 staff spaces, no staff between).
  3. **Tuplet numbers printed as text** read like SMuFL ones, bar numbers kept out. *Default taken: if they can't be told apart with confidence on all 5 real files, ship the rest and record tuplets as a follow-up.*
  4. **X noteheads** (`0xE0A7` to `0xE0A9`) keep their time and are saved as rests (*default taken*).
  5. **Stacked dots in a chord count once** (by column).
  6. **MN-01, MN-02, MN-05, MN-03, MN-04:** no "held" from a missing tab number on `score-pdf`; a curve is a tie only if it ends at the next note; a tie over a barline keeps the accidental; lengths from rounded ticks; a bar with notes is never a multi-bar rest.
  7. **The catcher:** 'range' and 'jump' mutes off for `score-pdf` songs, through a new option on `catchNotes()`; Safari prints keep the catcher; 'fret' and 'unsure' unchanged.
  8. **`READER` goes to 3:** songs from a Download PDF offer Read again, not automatic (*default taken*).
  9. Fixtures in `tools/make_score_fixtures.py` for every item; MAINTAINING (Sheet music), the reference sheets; one app version, changelog headline ending "(Q68)".
- **Out of scope:** the Safari print reader (`ug-print`), playback, repeats and tempo maps, the rest of Gemini's Package 2, an unmute control, showing words or spoken notes.
- **Real files:** Ivan's 5 Download PDFs and Safari prints are private; they never go in the repo, fixtures or a page. The build checks them locally with a script kept outside the repo.
- **Needs:** nothing unshipped (3.77 on `main`).
- **Done when:** on all 5 Download PDFs the note count is within about 3% of the Safari print, with most words read; "sum" flags go down, anything left listed in the Debrief; Safari prints read exactly as before; the full suite passes once before the push, and GitHub's run passes.
- **Checks:** `melody`, `melpage` and `hub` while building; the full suite once before pushing. One receipt.

---

## Q69 · Interface: Tab Bar Lag

**Status:** Shipped in 3.82, with Parts kit 1.5.0. **Render:** 18 Dec 2026, 15:02 (the same instruction as Q65), for item 4 of the Vetted fixes Blueprint, with **Parts kit 1.5.0** (its kit half, recorded in the kit's own handoff), every *Default if unanswered* taken (decision B: Today's shapes drift for about 20 s, then settle). **Render (widened):** 19 Dec 2026, 20:32, Ivan picked "Fold my recommended set" on "Fold the vetted tab bar fixes into Q69?", for the vetting of Gemini's Liquid Glass nav bar Recon of 3.81 (`gemini_tab_bar_vetting_2026-12-19.md` in Ivan's project notes): kit items 1a to 1d and app items 5 to 7 below; Gemini's K-5 and two click-bridge items (vertical drag, capture release) left out. **Build:** 19 Dec 2026, 21:10 ("Build it now"), in a fresh chat; the kit first, then the app. The build handoff is in Ivan's project notes as `q69_interface_tab_bar_lag_handoff.md`.

- **Goal:** tapping between tabs feels as quick as 3.71 did, with the bubble looking the same.
- **Scope:**
  1. **Parts kit 1.5.0 first** (the kit's repo): the tab bar's picture built once per size and theme, not per tap; the lens warmed up once the page is idle after launch; a fading dim stops catching taps; Escape closes one overlay and stops; the kit's two page-wide watchers measured during track playback and narrowed only if over 1 ms a frame (a decision at Build). *Widened 19 Dec 2026:*
     - a. **The picture key** leaves out the first tab's colour as well as the picked tab (Today's tab changes colour when picked), and `bubbleEnd()` stops reading the key again at the end of every tap. The touch-down trims (tabs' `innerHTML`, `willReadFrequently`, re-reading the bubble's CSS values) only if the Build measures over the 4 ms below.
     - b. **A cancelled drag** goes back to the tab it started on (`bubbleUp()` and `endBar()`), and a drag lands on the tab under the finger, not the bubble's last aim.
     - c. **A lost WebGL context:** live bubbles end at once; when the context comes back, the lens rebuilds (buffer, programs, pictures), so the bubble isn't stuck on its CSS look.
     - d. **The bubble ends** when its bar leaves the page, Search opens or the dock folds, the screen turns or resizes, or the page is hidden.
  2. **The app pins Parts kit 1.5.0** (checksums, `test_parts.py`); a tab tap drops no frames and its touch-down work stays under 4 ms.
  3. **Today's background shapes** drift for about 20 s after Today appears, then settle (*decision B taken*).
  4. MAINTAINING (Parts kit); one app version, changelog headline ending "(Q69)".
  5. *Widened 19 Dec 2026:* **leaving a page opened from Search** by a tab keeps the bar, so the bubble carries on: `.vs-notab` is toggled in place in `renderDock()`, not baked into the dock's markup, and the `.dockrow.vs-notab .pk-tab.on` colour rule is scoped to the real bar's tabs.
  6. *Widened 19 Dec 2026:* the tab bar's click bridge (`js/ui.js`) follows one finger by `pointerId`, so a second finger doesn't lose the tap.
  7. *Widened 19 Dec 2026:* **the top bar's icon cross-fade** plays on the tap that changes the icon: `renderBar()` compares classes without the kit's press and swap classes (`pk-press*`, `pk-pressed`, `pk-swap`) and keeps the old button's.
- **Out of scope:** the CSS bubble on quick taps; Gemini's lazy WebGL; the shader's inside-the-bubble shortcut and the CSS bubble's size writes (K-5); the click bridge's vertical drag and capture release changes.
- **Needs:** Parts kit 1.5.0 shipped (Rendered in the same instruction).
- **Done when:** the kit's tests show the bubble unchanged; the app's tab tap test passes; the kit's tests cover a cancelled drag, a lost and restored context (`WEBGL_lose_context`) and a picture not rebuilt going to and from Today; the app's tests cover a tab tap from a Search-opened page keeping the bar and the top bar's cross-fade after a tap; the full suite passes once before the push, and GitHub's run passes.
- **Checks:** `parts`, `native` and `today` while building; the full suite once before pushing. One receipt each for the kit and the app.

---

## Q70 · Songs: Takes Page

**Status:** Approved — awaiting Build. **Render:** 18 Dec 2026, 15:02 (the same instruction as Q65), for the Takes page Blueprint (`song_takes_page_blueprint.md` in Ivan's project notes, draft 1, 18 Dec 2026; prototype v1's layout, Ivan's "lets go with the og" at 14:59), every *Default if unanswered* taken. Proposed in its Recon as Q65. **Build:** awaiting. The build handoff is in Ivan's project notes as `q70_songs_takes_page_handoff.md`.

- **Goal:** a song's takes get their own pushed page, built from parts kit parts, instead of the VS-054 sheet.
- **Scope** (the Blueprint's 11 agreed points):
  1. **A new screen, VS-115 · Takes** (VS-054 Retired, became VS-115); `U.view` `'sgtakes'`.
  2. **Both song page doors push it** (zoom on iPad and Mac); Back and swipe back return to the song page where it was; kit parts 2, 51, 3 and 12.
  3. **Under the title** the song and count; from a section, the kit's segmented control (section · All takes).
  4. **All takes: section headers, no folding,** in song order, newest first, "Other takes" last; the folds go.
  5. **Row gestures from the kit:** swipe left shows Star and Delete (Delete confirms with VS-056); hold opens VS-055; the app's own swipe and hold code goes, and so does the long swipe that starred at once.
  6. **The take player unchanged.**
  7. **After a section take you stay on the lyrics,** with the kit toast "Take 4 saved · Verse 1" and Listen, which pushes the page on that take; the jump into the sheet goes.
  8. **Record again** in the section view's dock.
  9. **Search, Today's Latest take and the floating window** open the page with the take open.
  10. **Playback:** a playing take carries on in the floating window after Back; a paused one stops.
  11. VS-109, saved data and the take player's look unchanged. The register, Atlas states, reference sheets, MAINTAINING › Recordings; one app version, changelog headline ending "(Q70)", Screens line naming VS-009, VS-054 and VS-115.
- **Out of scope:** VS-109 All takes, Settings › Review old takes, song practice and the merge, Exercise takes, any new setting.
- **Needs:** Q65 and Q66 shipped (all three edit `js/takes.js` and `js/session.js`). Every kit part used is already in 1.4.0. If Q71 is ever built first, it takes VS-115 and this takes the next free ID.
- **Done when:** as the Blueprint's Done when; a new `tests/test_takes_page.py`; about ten test files that open `sgTakes` moved; the full suite passes once before the push, and GitHub's run passes.
- **Checks:** `takes_page` and the moved tests while building; the full suite once before pushing; the Atlas pictures-only pass for the changed IDs. One receipt.

---

## Q71 · Songs: Song Hub Phase 2a

**Status:** Shipped 3.84 (Build 21 Dec 2026, 11:27, "Vocal Sessions Q71 Build"). **Render:** 18 Dec 2026, 15:02 (the same instruction as Q65), for the Song hub phase 2a · Play together Blueprint (`song_hub_phase2a_blueprint.md` in Ivan's project notes, draft 1, 18 Dec 2026, checked against 3.77), every *Default if unanswered* taken (its decisions 1 to 9). **Build:** awaiting. The build handoff is in Ivan's project notes as `q71_songs_song_hub_phase_2a_handoff.md`.

- **Goal:** on a song with a track and sheet music, line the sheet up with the track once, then practise with one playhead: the track under the piano guide, Waveform and Notes at the same place, bar lines on the waveform, loops shared. Songs that aren't lined up stay exactly as in 3.77.
- **Scope** (the Blueprint's items 1 to 19):
  1. **Anchors** in `score.anchors`, checked on load; `MAP.toTrack` and `MAP.toTick` through all of the print's tempo marks and `ckWarp()`.
  2. **"Line up with the track",** new sheet **VS-116** (the Blueprint said VS-115, which Q70 takes): the first sung note, then a late bar, by tap, drag and ear-nudge with Hear it; up to 8 anchors; Clear line-up with Undo.
  3. **Track replaced** with a different length: anchors kept, marked Check line-up, playing together off until Done.
  4. **Playing together:** one transport and one sound in `NOW`; the track leads the time (25 ms checks, nudges under 80 ms, a fresh plan at 80 ms or more); `TRACK.along` gets an owner; switching views keeps playing on a lined-up song; one speed with the 1.2× lock for both; guide level Off · Quiet · Full (Full to start); octave moves only under the track; J while together.
  5. **Leaving, locking and the lock screen:** one window (the guide's) that pauses both; locking pauses both; lock screen and AirPods buttons act on both.
  6. **Seeing it:** a bar lane on the waveform (bar numbers; section names come in 2b), redrawn when anchors or tempo change; one playhead.
  7. **Loops across views:** each view shows the other's loop faintly, with Use on the track and Use on the sheet.
  8. The kit's press, named values, the register, Atlas states and reference sheets; MAINTAINING (The song player › Playing together, The anchors), README; one app version, changelog headline ending "(Q71)".
- **Out of scope:** phase 2b (section names and times from the sheet); recording over guide and track; stacked views; automatic line-up; a Bluetooth delay setting; prints with repeat signs (Line up is unavailable).
- **Needs:** Q68 shipped (dropped notes shift the bars the line-up is built on) and Q66 shipped (both edit `js/track.js`'s loop timer and `js/clock.js`'s pause). Built after Q70, so it takes VS-116.
- **Done when:** as the Blueprint's Done when (a fixture song within 50 ms of the track at 0.5×, 0.8×, 1× and 1.2× in the headless test; never one sound alone or two windows); the full suite passes once before the push, and GitHub's run passes.
- **Checks:** `hub`, `track`, `waveform`, `melpage`, `pip`, `clock` and the new `test_hub.py › together` while building; the full suite once before pushing. Likely two sittings. One receipt.

---

## Q72 · Tests: Faster Runs

**Status:** Shipped 3.85 (Build 21 Dec 2026, 16:37, "Vocal Sessions Q72 Build"). **Render:** 18 Dec 2026, 15:02 (the same instruction as Q65), for item 5 of the Vetted fixes Blueprint, every *Default if unanswered* taken. **Build:** awaiting. The build handoff is in Ivan's project notes as `q72_tests_faster_runs_handoff.md`.

- **Goal:** the test suite runs about 1.5 to 2× faster, locally and on GitHub.
- **Scope:**
  1. **`harness.py`: one page load,** the data seeded by an init script before the first `goto`.
  2. **With motion off, the launch screen's minimum wait is 0** (the only app change; with motion on it's unchanged).
  3. **`run.py`'s default jobs:** the number of processors, at least 2.
  4. **CI caches** Playwright's browser and pip.
  5. **Fixed waits** in `test_batch12`, `test_coach` and `test_clock` become waits for their condition.
  6. **Atlas F-02's expected steps** match the Q62 flow.
  7. One app version (for item 2), changelog headline ending "(Q72)".
- **Needs:** nothing unshipped. Last in Release order, so the other builds' new tests are sped up too; it can move earlier if Ivan wants.
- **Done when:** a full local run and GitHub's run are both green, with the before and after times reported.
- **Checks:** the full suite before and after. One receipt.

---

## Q73 · Interface: New App Icon

**Status:** Approved — awaiting Build. **Render:** 19 Dec 2026, 19:22 ("Render"), for the New App Icon Blueprint, every *Default if unanswered* taken. **Build:** awaiting. The build handoff is in Ivan's project notes as `q73_interface_new_app_icon_handoff.md`.

- **Goal:** the Home Screen icon and the launch screen show the new ribbon-wave icon Ivan picked on 19 Dec 2026.
- **Scope:**
  1. **`icon.png`** (180 × 180) replaced with the new art (`app-icon/gemini-ribbon/icon-180.png` in Ivan's project files; iOS-ready, a full square with no see-through corners).
  2. **`splash/logo.png`** (336 × 336, the rounded icon on the launch screen) redrawn from the new art, same rounded shape and size.
  3. **All 50 launch screens** in `splash/` (light and dark) redrawn so their logo matches; backgrounds unchanged (#F2F2F7, #000).
  4. **`icon.png?v=3` becomes `?v=4`** in `index.html` and in `sw.js`'s `EXTRA` list, so phones fetch the new icon.
  5. One app version, changelog headline ending "(Q73)".
- **Out of scope:** any other colour change (the icon's red as the app's main colour was turned down on 19 Dec 2026), the 1024 px master in the repo (kept in project files).
- **Needs:** nothing unshipped.
- **Done when:** the new icon shows in Settings' footer and on the launch screen; `test_data`, `test_settings` and the Atlas still pass; the full suite passes once before the push, and GitHub's run passes.
- **Checks:** on Ivan's iPhone, remove and re-add the app to the Home Screen, then check the icon, the launch screen in light and dark, and that the app opens normally. One receipt.

---

## Q74 · Interface: Friendly Look

**Status:** Retired (21 Dec 2026, 23:38: Ivan chose to replace it with the Opus 5.6 redesign, which gets its own Blueprint; nothing was built). **Render:** 21 Dec 2026, 16:36 ("okay im happy with that, render"), for the Friendly Look Blueprint, every *Default if unanswered* taken; fonts stay the system font (Ivan, 16:33). **Build:** awaiting. The build handoff is in Ivan's project notes as `q74_interface_friendly_look_handoff.md`.

- **Goal:** Vocal Sessions feels warmer and friendlier: a warm page, coral as the main colour, livelier Today cards, on the app's own system font. Vocal Sessions only.
- **Scope:**
  1. **Colour tokens, light and dark** (`css/app.css`): page, card, ink and separator values; accent coral #d63f2a (dark #ff7a5c with dark text on it); the `--sys-*` hues behind Today's cards (grape, coral, sea teal) and charts; warm glass tints and Today's wash. Values as in the look-book's "Friendly, system font".
  2. **Parts kit overrides in the app:** `--pk-menu`, `--pk-row-press`, `--pk-seg-knob`. No kit change.
  3. **Today:** the cards' diagonal gradient and soft glow in their own colour; Start session coral, not black.
  4. **Lists:** a soft warm shadow on cards; section headers in sentence case (semibold, body size) instead of small capitals.
  5. **Wording, 8 lines:** Not practised yet → Not sung yet; Start with → Sing next; the backup line adds "time for a fresh one?"; Latest take's empty line; the Songs footnote; Show all songs → All your songs; Show all sessions → Every session; a full week reads "Week done. Lovely!".
  6. **First frame:** the inline background and theme-color metas in `index.html` use the new page colours.
  7. **Launch screens:** the 50 in `splash/` repainted with the new background (light and dark), after Q73's redraw.
  8. **Tests:** `test_hig` › colours expects the new set (contrast checks kept); new shadows named for `test_values`; layout checks for the taller headers.
  9. One app version, changelog headline ending "(Q74)".
- **Out of scope:** fonts (the system font stays), Gemini's layout ideas (hero card, folios, tap-to-focus sections), the app icon (Q73), exercise focus colours and Settings tile colours, the parts kit itself, the dark glass slider pass (its own small step after the Build).
- **Needs:** Q73.
- **Done when:** the app matches the look-book's "Friendly, system font" screens in light and dark; every text passes 4.5:1 (test_hig); no sideways scrolling at 320 px; the full suite passes once before the push, and GitHub's run passes.
- **Checks:** on Ivan's iPhone: Today in light and dark (cards, Start session, week dots); a sheet and a menu (warm glass, readable); Songs and a song page; start and end a session (the floating window, How did it go); the launch screen. One receipt.

---

## Q75 · Songs: Song Hub Phase 2b

**Status:** Approved — awaiting Build. **Render:** 22 Dec 2026, 21:34 ("Render song hub 2b"), for the Song hub phase 2b · Sheet as a timing input Blueprint (`song_hub_phase2b_blueprint.md` in Ivan's project notes, draft 1, 21 Dec 2026, checked against 3.85), every *Default if unanswered* taken (its decisions 1 to 7). **Build:** awaiting. The build handoff is in Ivan's project notes as `q75_songs_song_hub_phase_2b_handoff.md`.

- **Goal:** on a song with a track, sheet music and lyrics, the sheet does the timing work done by hand today: the print's section names show on the waveform and in Notes, and one action times sections and lines from the sheet. Offered, never silent; your own timing wins unless you choose otherwise.
- **Scope** (the Blueprint's items 1 to 11):
  1. **Label words** (`js/songs.js`): unbracketed "Verse 1-1" reads as Verse; Break, Solo and Guitar solo as Interlude, Fade out as Outro, Pre-verse as Pre-chorus (decision 2, mapped to existing kinds); "Capo" is never a label.
  2. **Download PDFs** (`score-pdf`): `score.sections = [{bar, tick, name, kind}]` from the labels above the staff, snapped to their bar line; `READER` goes to 4 (Read again offered, as Q68).
  3. **Section names shown** on the waveform's bar lane (Song and Line levels) and above the bars in Notes (decision 7).
  4. **Time from the sheet** (decision 3, one action, no new screen): syllables joined into words; matched to the lyrics by locking unique lines first, then a weighted in-order word match (near spellings, two-piece words, little words counting little, section names only as a nudge); a line is timed only with at least 2 words or 45% matched (decision 5); each line starts at its first sung word, through the line-up; each section's first matched line makes it a section start. Without words: sections only, by name in running order.
  5. **Offered** in the song player's ⋯ › Sheet music and on Check timing, only on a lined-up song with lyrics; otherwise a door to Line up (VS-116) (decision 4).
  6. **Through the guard:** one `ckWrite(…, {source: 'sheet'})`, the preview (VS-114) with counts, Apply · Cancel, one Undo.
  7. **"Sheet music differs"** group on Check timing: your or a marker's lines more than 0.5 s from the sheet, with Keep mine (remembered in the line's `ext` until the sheet or line-up changes, decision 6) and Use sheet.
  8. The kit's press, named values and colour tokens, wording in `reference/wording.md`, the register, Atlas states and reference sheets; MAINTAINING (Sheet music › Section names, The timing guard › From the sheet; `score.sections` and the joined words written down for later users such as the ribbon), README; one app version, changelog headline ending "(Q75)".
- **Out of scope:** section names from Safari prints (decision 1, later as its own item); the print's words under the notes or filling lyrics (M2); prints with repeat signs; the Song page, Today and section cues; the ribbon song icons; recording, ladder, Lines, count-in, stacked views.
- **Needs:** nothing unshipped (Q68 in 3.81 and Q71 in 3.84 are on `main`).
- **Done when:** home-made fixture labels (including "Verse 1-1", Break, Fade Out, Capo, a label beside a tempo mark) land on the right bars; on Ivan's 5 real Download PDFs, checked locally and never committed, all 54 labels land on the right bars and Capo is ignored; matcher tests on home-made songs (missing chorus, repeated chorus, ad-libs, contractions) place no line in the wrong section and leave weak lines as estimates; your own lines never change; the preview's counts match what's written and one Undo restores it; every Q42, Q57 and Q68 fixture reads as before apart from `sections`; the full suite passes once before the push, and GitHub's run passes.
- **Checks:** `melody`, `melpage`, `hub`, `clock`, `lyrics` and new `test_fromsheet.py` while building; the full suite once before pushing. One receipt. On Ivan's iPhone: Read again shows section names; Time from the sheet on an untimed and a hand-timed song; Undo.

---

## Q76 · Interface: Theme Switch

**Status:** Approved — awaiting Build. **Render:** 22 Dec 2026, 21:34 ("Render"), for item 1 of the redesign's Blueprint (`opus_56_redesign_blueprint.md` in Ivan's project notes), every *Default if unanswered* taken. **Build:** awaiting. The build handoff is in the same notes as `q76_interface_theme_switch_handoff.md`.

- **Goal:** You can switch between Classic (the 3.x app, exactly) and the new look in Settings, with the same songs, takes and sessions in both.
- **Scope:**
  1. **`classic/`:** a copy of the 3.x app as it is on `main` when this is built, minus the launch pictures. Only its offline helper and the Theme rows in its Settings differ.
  2. **Theme** at the top of VS-025 · Appearance, on both sides: "New look (in progress)" and "Classic", with a tick.
  3. **Saved on this device only** in `vocalLook.theme`, never in a backup. Nothing saved means Classic for now; a look picked by hand is kept when the default changes in Q80.
  4. **Opening:** a small script at the top of `index.html` goes to the right look before anything is drawn. Switching reloads the app, and isn't offered while recording.
  5. **Offline:** each look has its own saved copy (its own cache name). Neither helper clears the other's, and the main one ignores `classic/`.
  6. **Data rules in MAINTAINING while Classic exists:** changes only add; no IndexedDB version goes up; new stores go in a new database. Classic only gets fixes for something that could lose data.
  7. **Tests:** Classic's checksum, data both ways (recordings included), both looks offline after a switch, a reload and an update, and the choice staying out of backups. A tag marks the last 3.x app.
  8. One app version (the next 3.x), changelog headline ending "(Q76)".
- **Out of scope:** Any change to how the new look's pages look (that starts in Q77).
- **Needs:** Q75 (song hub phase 2b), so Classic includes it.
- **Done when:** Both looks open the same data and both open offline. The app opens in the chosen look with nothing of the other drawn first. Finally, the full suite passes once before the push, and GitHub's run passes.
- **Checks:** on Ivan's iPhone: switch each way, then close and reopen from the Home Screen (right look, no flash, no browser bar); songs and recordings play in both; each opens in Airplane Mode. **Ivan's phone check comes before Q77 starts.** One receipt.

---

## Q77 · Interface: New Look Core

**Status:** Approved — awaiting Build. **Render:** 22 Dec 2026, 21:34 ("Render"), for item 2 of the redesign's Blueprint (`opus_56_redesign_blueprint.md` in Ivan's project notes), every *Default if unanswered* taken. **Build:** awaiting. The build handoff is in the same notes as `q77_interface_new_look_core_handoff.md`.

- **Goal:** The new look has its foundation, and Today, Progress and Search wear it.
- **Scope:**
  1. **Colours as tokens,** light and dark, from the prototype. Red only for delete, Today and the nav bar; navy main buttons; blue links; the system font stays.
  2. **Nav bar with Search as its fifth tab,** the parts kit unmodified. Kept: every tuned glass value (Q58), the bar kept rather than redrawn and the tap speed (Q69), the keyboard lift, the shortcuts, and the pattern player taking the bar's place. The search circle and the field that opened in the bar's place go; Search's field sits just above the bar; the Songs list filters in its own field. iPad's top bar has the same five tabs, and the Mac sidebar keeps its Search row. This replaces decision D02 with a new D-number.
  3. **Dark mode's picked tab:** a solid coral pill with dark text. The other tabs' words are measured over bright covers too, and shown to Ivan before any glass value changes.
  4. **The ribbon:** a pinned, checksummed copy of the ribbon reference 1.0 (`js/ribbon.js`). Screens only name a place and its data; a test fails if a screen draws a ribbon or sound wave itself.
  5. **Glass** sheets, menus and alerts through the kit's settings; alerts stay Cancel left, red action right (D08).
  6. **Pages:** VS-001 · Today, VS-006 · Progress, VS-007 · All sessions, VS-017 · Search, VS-038 · Calendar, VS-039 to VS-043, VS-109 · All takes, VS-110 · Session options, VS-111 · Day.
  7. One app version (the next 3.x), changelog headline ending "(Q77)".
- **Out of scope:** Changes to the parts kit, the glass values or the ribbon's look. Songs, session, exercise and Settings pages (Q78 to Q80).
- **Needs:** Q76.
- **Done when:** A nav bar tap responds as fast as in 3.85 on the same machine, and `test_parts` › tabtap passes with five tabs. The search checks in test_search, test_songs, test_parts, test_native, test_glass, test_hig and test_fuzz are moved, none dropped without a replacement. Every changed page matches the prototype at iPhone, iPad and Mac sizes, light and dark, and keeps every button the 3.x page had (checked by part name in `js/register.js`). Classic's checksum is unchanged; what's made in one look opens in the other with nothing lost. Text reaches 4.5:1 in light and dark (`test_hig`). Finally, the full suite passes once before the push, and GitHub's run passes.
- **Checks:** on Ivan's iPhone: tap and drag along the nav bar, Search included; scroll bright covers behind it in dark mode; Today and Progress in light and dark; search for a song. One receipt.

---

## Q78 · Songs: New Look

**Status:** Approved — awaiting Build. **Render:** 22 Dec 2026, 21:34 ("Render"), for item 3 of the redesign's Blueprint (`opus_56_redesign_blueprint.md` in Ivan's project notes), every *Default if unanswered* taken. **Build:** awaiting. The build handoff is in the same notes as `q78_songs_new_look_handoff.md`.

- **Goal:** Everything about a song wears the new look, with every control it has today.
- **Scope:**
  1. **Songs:** VS-008 (A to Z strip, iPad and Mac grids), VS-045, VS-046, VS-051, VS-064, VS-100 · Sheet music read (first line, and its range against your voice).
  2. **Song page:** VS-009 (numbered layers, section cues, takes per section, linked sections with Unlink, cues on Marks), VS-095 · Peek card, VS-050 · Song controls, VS-097 and VS-098 (key).
  3. **Takes:** VS-115, one take's own page (a new screen ID), VS-048 and VS-055.
  4. **Song player:** VS-010 with VS-066, VS-068, VS-112 and VS-116, VS-011 · Check timing, and the song's part of VS-093 · Floating window. The jog wheel, red playhead, Start here, End here and the Phrases view of Notes all stay.
  5. **Saved data added:** a song's ribbon shape (`song.ext`) and a take's true loudest level beside its peaks. Both can be worked out again.
  6. One app version (the next 3.x), changelog headline ending "(Q78)".
- **Out of scope:** Song hub phase 2b (Q75, shipped before the redesign starts), beyond restyling it. New timing, reader or recording features.
- **Needs:** Q77.
- **Done when:** A song's ribbon and a take's wave come from saved shapes, not worked out on every draw. Every changed page matches the prototype at iPhone, iPad and Mac sizes, light and dark, and keeps every button the 3.x page had (checked by part name in `js/register.js`). Classic's checksum is unchanged; what's made in one look opens in the other with nothing lost. Text reaches 4.5:1 in light and dark (`test_hig`). Finally, the full suite passes once before the push, and GitHub's run passes.
- **Checks:** on Ivan's iPhone: a long song list and the A to Z strip; a song page with linked sections; record and play a take; the player's jog wheel and Notes; the floating window. One receipt.

---

## Q79 · Session: New Look

**Status:** Approved — awaiting Build. **Render:** 22 Dec 2026, 21:34 ("Render"), for item 4 of the redesign's Blueprint (`opus_56_redesign_blueprint.md` in Ivan's project notes), every *Default if unanswered* taken. **Build:** awaiting. The build handoff is in the same notes as `q79_session_new_look_handoff.md`.

- **Goal:** A whole session, song practice and every exercise page wear the new look.
- **Scope:**
  1. **Sessions:** VS-002 to VS-005 (the one-page session; Session saved with its arc), VS-031 to VS-037.
  2. **Session clock:** VS-092 with the ring, and its small window.
  3. **Song practice:** VS-012 and VS-044, with Straight or Ladder on the song's card.
  4. **Exercises:** VS-013, VS-014 (History as bars and sessions), VS-016 · Patterns, VS-096 · Find your bridge, VS-015 · Coach video, VS-074 to VS-076.
  5. One app version (the next 3.x), changelog headline ending "(Q79)".
- **Out of scope:** The song practice merge, exercise takes and the breathing exercise (separate ideas).
- **Needs:** Q78.
- **Done when:** The F-01 session journey takes no more taps than in 3.85. Every changed page matches the prototype at iPhone, iPad and Mac sizes, light and dark, and keeps every button the 3.x page had (checked by part name in `js/register.js`). Classic's checksum is unchanged; what's made in one look opens in the other with nothing lost. Text reaches 4.5:1 in light and dark (`test_hig`). Finally, the full suite passes once before the push, and GitHub's run passes.
- **Checks:** on Ivan's iPhone: a full session from Today to Done; the clock and its small window; Song practice in Straight and Ladder; an exercise with the pattern player. One receipt.

---

## Q80 · Interface: Version 4.0

**Status:** Approved — awaiting Build. **Render:** 22 Dec 2026, 21:34 ("Render"), for item 5 of the redesign's Blueprint (`opus_56_redesign_blueprint.md` in Ivan's project notes), every *Default if unanswered* taken. **Build:** awaiting. The build handoff is in the same notes as `q80_interface_version_4_0_handoff.md`.

- **Goal:** The redesign is finished and becomes the app everyone opens, with Classic one tap away in Settings.
- **Scope:**
  1. **Settings and guide:** VS-018 to VS-026, VS-027 · Changelog (its chart and timeline kept), VS-028 to VS-030, and the storage, backup and reset pages (VS-057, VS-077 to VS-091).
  2. **The menus and alerts the prototype doesn't draw** (about 30): same words and buttons, in the new glass and colours. Ivan sees pictures of them all before this goes live.
  3. **Launch:** VS-094 · Launch screen with the ribbon, the first-frame colour, `theme-color`, and the launch pictures' backgrounds in `splash/`. Classic shows the new launch picture for a moment, as iOS draws it before any setting is read.
  4. **The new look becomes the default** and "(in progress)" goes. A look picked by hand is kept.
  5. **README, reference sheets and the Atlas** brought up to date for 4.0.
  6. One app version (4.0, as a redesign is a major version), changelog headline ending "(Q80)".
- **Out of scope:** Q73's icon: it keeps its own item and its hold, unless Ivan asks to join them. If it hasn't shipped, ask him before redrawing the launch pictures, so they're drawn once.
- **Needs:** Q79.
- **Done when:** Every live screen in the register is in the new look. Turning the default back to Classic is a one-line change, written down in MAINTAINING. Every changed page matches the prototype at iPhone, iPad and Mac sizes, light and dark, and keeps every button the 3.x page had (checked by part name in `js/register.js`). Classic's checksum is unchanged; what's made in one look opens in the other with nothing lost. Text reaches 4.5:1 in light and dark (`test_hig`). Finally, the full suite passes once before the push, and GitHub's run passes.
- **Checks:** on Ivan's iPhone: open from the Home Screen in light and dark; Theme both ways; Settings and a backup; the Changelog chart; a delete alert. One receipt.

---

## Not scheduled

Ideas kept so they aren't lost. None are queued; ask Ivan before planning any of them.

**How they're ranked.** Every idea is checked against the README's [What it's for](README.md#what-its-for), starting with its first test: *does it make practice easier, getting you singing faster with less fuss?*

- **Priority 1 · Core:** a bug that gets in the way of practice, or an idea that clearly serves the recordings, both halves of practice, connecting everything, or teaching.
- **Priority 2 · Helps:** makes practice smoother or easier to reach; practice works without it.
- **Priority 3 · Polish:** feel and finish only.
- **Parked · Doesn't fit:** clashes with what the app isn't (a grader, karaoke, a habit tracker). Kept with its reason so it isn't suggested again.

Each idea has its priority, the date it was added and a *Why* line. New ideas go into the right tier; within a tier, newest last. This section stays at the bottom of the file. Ivan can move anything.

### Priority 1 · Core

- **Exercise takes (2 Nov 2026; pinned from Q32 by Ivan).** Record yourself while a pattern plays on an exercise page: the take is kept on that exercise with its pattern, key and speed, and played back in the exercise's History, reusing the app's recorder and takes.
  *Why:* the recordings are the heart of the app, and this lets you hear your exercises improve, not only your songs.
- **Song note map (3 Nov 2026).** Map a song's notes, roughly, from its uploaded track, and show them as a faint melody line on Lines and the Track player (VS-010), opened from the Song page (VS-009). Ivan's choice of how it reads the song: if a vocals-only stem is attached to the song (for example exported from Resolve Studio's Music Remixer), run Q37's `PITCH` listener (pitchy) on it; otherwise separate the lead vocal on the phone (onnxruntime-web, MIT, WebGPU with a WebAssembly fallback; first choice the UVR MDX-Net karaoke model, 52.8 MB, MIT with credit to UVR) and run pitchy on that. pitchy alone on a full mix jumps between the singer and the instruments. Melodia in Essentia.js was dropped on 3 Nov 2026: it is AGPL v3 for non-commercial use only, which clashes with the app's MIT licence. If separating isn't possible or is too slow, the note map still runs on the full song, clearly labelled as rough, with a nudge that attaching vocals makes it cleaner (Ivan, 3 Nov 2026). The demucs-rs demo was slow and unreliable on his iPhone and MacBook; next step: he times the karaoke model on his iPhone with the test page "Vocal Sessions · Vocal isolation test". Research: project note `claude/vocal_isolation_recon_2026-11-03.md`. The note map is small and kept as its own file on the song, in backups, while the track and any separated vocal stay out of them. It could feed Q39 (the key from the song itself, not only from takes), the Q37 ladder's target notes and the note buttons. Q42's score store is built to hold it too (a sheet's score wins over one read from the track). Lines and dots only: a reference, never a score. Needs Q37.
  *Why:* it helps you learn your songs and teaches pitch by showing where the melody goes.

### Priority 2 · Helps

- **Today widgets (2 Nov 2026).** Patterns and Song practice as widget cards on Today, with an "Edit Today" step to choose which show. Reuses the shared pattern player from Q32 · Exercises: Redesign.
  *Why:* more doors to practice, and fewer taps to start singing.
- **Reusing Chorus 1's timing for Chorus 2.** *Why:* less setting up before you can practise a song.
- **"Shift all timings" when a re-imported track is a different length.** *Why:* saves redoing timings by hand.
- **Learning tap lateness.** *Why:* play-along lines up better with less fiddling.
- **A demo recording on each mark's guide page.** *Why:* it teaches by ear, not only in words.
- **A shared song-screen dock.** *Why:* the same controls in the same place on every song screen.
- **Note lengths and attacks in the pattern player (2 Nov 2026).** Notes that can be sustained or short and detached, and different note lengths (rhythms), shown with music notes on the pattern drawing. Builds on the shared pattern player from Q32 · Exercises: Redesign.
  *Why:* runs are trained detached first, then connected, and rhythm makes patterns closer to real songs.
- **Smart file drop (3 Nov 2026).** Drag a file onto the app, or bring it in from the phone, and the app works out what to do with it from the file type and the screen you're on. Ivan's example: Add song (VS-045) and New song (VS-051) should take a dropped file. First guesses, to settle at wireframe: on Add song or New song, a song file starts a new song with it as the track (named from the file) and a text file becomes the words; on the Song page (VS-009), a song file becomes the track, or the vocals-only stem for the Song note map if its name says vocals or acapella (asking when unsure); a backup file anywhere offers Import backup (never restores without asking); anywhere else, one short "Use this for…" sheet with the likeliest choice first, so it doesn't add choice fatigue. **Phone limits to check:** an iPhone Home Screen web app can't appear in the Share sheet (Safari hasn't shipped the Web Share Target API, so only Chrome on Android has it; WebKit bug 194593), so on the phone the doors are drag and drop (holding a file in Files and switching apps; test on iOS 26) and the app's own file pickers. Drag and drop works on a computer and iPad. **Next:** wireframe after the parts kit is done (the new kit of glass parts, not the prototype kit), so the wireframes and prototype can pull their parts from it (Ivan, 3 Nov 2026; which kit confirmed 20:50). New song's part of it follows decision D10 option A: a dropped file does what picking one does, so the sheet grows to full (`claude/parts_decisions_2026-11-02.md`).
  *Why:* another door in that saves taps, the several-doorways principle.
- **Inspector mode (4 Nov 2026).** A switch next to Q36's Show screen IDs (Settings › Appearance) that labels every element on screen with its name (`VS-001 › start-session-button`), on top of the screen ID label. Labels drawn on their own top layer so glass parts don't clip them, redrawn on scroll, screen change and sheet open; to settle at Blueprint: every label at once, or outlines with tap to reveal a name. Ivan chose to wait until after Q41 (shipped 3.55) and Q60 · Interface: Reference Sheets, so it can name every element, not only the main parts, and to build it into the parts kit so every app gets it. Effort guess: Light. Plan notes: `inspector_mode_idea_2026-11-04.md` in Ivan's project notes.
  *Why:* behind the scenes; pointing at any part by name makes changes that make practice easier quicker to ask for and check.
- **Q07 · Song Clock: Dynamic Sync (queued 16 Oct 2026; rescoped 31 Oct; moved here 4 Nov 2026, 16:23, Ivan).** Recall and recording follow the song's track. With the track playing, hidden words reveal just after their moment passes, at the current Recall level; starting play-along no longer switches Recall to Practise; recording a section keeps play-along going (with Q16's headphones default); a take recorded over the track saves its place in the song, plus speed and loop, and its lyrics move along on playback. Ivan's accepted defaults (31 Oct 2026): session takes over the track remember their place too, slowed or looping takes keep speed and loop, no punch-in during paced Recall. It keeps the ID Q07, so it needs a fresh **Render** (not a new number) to go back in the queue. Before then: check it against the Sheet Music Reader milestones, since Q42 onward lays the sheet over the track and may change how lyrics follow the song; and wireframe the timed Recall controls. Plan notes: `q07_song_clock_dynamic_sync_blueprint.md` in Ivan's project notes.
  *Why:* it helps you learn your songs' words in time and ties takes to the lyrics, but practice works without it (Ivan has called it old and low priority).
- **Parts kit: stable part names (5 Nov 2026).** The parts kit writes its own `data-name` from the wording (`Action: Delete`, `Menu row: Rename`, `Cancel`, `Close button`) and tells action sheet and menu buttons apart by position. Next kit version: lower-case standard names (`cancel-button`, `close-button`, `grabber`, `undo-button`), and a `name` on each action and menu row. Q48 names them in the app's register for now. A parts kit version, with its own Render and Build.
  *Why:* behind the scenes; every app on the kit gets steady names without listing them itself.
- **Atlas kit: doors by name (5 Nov 2026).** The Atlas kit's button finder records a door by its action even when the button has a name. Next kit version: prefer `data-name` when there is one, so found doors read `VS-009 › song-row`. An Atlas kit version, with its own Render and Build.
  *Why:* behind the scenes; the map and suggested states speak the same names as Ivan's notes.
- **Your own voice as the guide sound (4 Nov 2026; pinned by Ivan, added 5 Nov 2026).** A guide sound made from Ivan's own singing, beside Recorded piano and Soft tone, so pattern notes, Give me my note and the sheet music guide can play in his voice. Ways weighed (4 Nov 2026), cheapest and most real first:
  1. **Record a note set (the suggested start):** about 10 held "oo" notes, one every three semitones from G♯2 to A4, plus 2 or 3 falsetto notes up to D5, about 4 s each. Each is tuned to its exact pitch (vibrato kept), trimmed, evened out and looped in its steady middle, then played like the recorded piano (notes in between shifted from the nearest). About 1 MB. Later, a "Record your guide voice" screen could play each note in headphones, check it's within about 20 cents and keep the steadiest part.
  2. **Fewer recordings:** 4 or 5 notes shifted to fill the gaps, keeping the voice's shape. Starts to sound less like him beyond about 3 semitones.
  3. **His own "Ooh":** the resonances of his "oo" measured from one or two long notes and used by the sound test's Ooh voice. Any note, any length, a few hundred numbers; less real than recordings, a cheap extra after 1.
  4. **AI voice cloning** (RVC, so-vits-svc, an OpenUtau voice): sings whole melodies with words, but needs 10 to 30 minutes of clean singing and a graphics card to train, models of 50 to 200 MB that often warble on held notes. Too heavy for a guide note. Online cloning services are ruled out (his voice would go to another company).
  - **Privacy:** voice files are imported and kept on the phone only, like song tracks, never in this public repo, its tests or another service.
  - **Recording tips:** Voice Memos with lossless quality on, a quiet room, the phone 20 to 30 cm away, headphones so the reference note doesn't get into the recording. A short guide track (each target note in the headphones with a gap to sing into) would let it be recorded in one take.
  - **Research behind it** (project note `claude/sound_test_2026-11-04.md` › What singers practise with): people match recordings of their own voice best, voices beat piano for finding single notes, and same sex and octave helps.
  *Why:* a guide that sounds like you is easier to match than any instrument, so finding notes gets easier; practice works without it, since Recorded piano and Soft tone already do the job.
- **Bug: marks sheet left open after switching to Lyrics edit (12 Nov 2026).** Seen in the random taps, seed 11, on 3.72, once in four runs, during the floating window missing Recon (`fw_missing_recon_2026-11-12.md` in Ivan's project notes). Logged by Q63's Render; not planned.
  *Why:* a sheet left open over the editor gets in the way of editing words, but it's rare and practice works around it.

### Priority 3 · Polish

- **Motion leftovers (was 4d).** Optional; Ivan decides whether they're worth a build:
  - Holding a section in Annotate lifts it while the others ripple aside.
  - Perform's larger text scales up smoothly.
  - The recording bar rises, and Stop turns it into the takes sheet.
  - A session's progress dashes fill, and its step pill moves onto the shared springs.
  - All sessions' old list fades out before the new rows ripple in.
  *Why:* feel only; practice works the same without them.
- **Timeline drag and drop.** *Why:* nicer editing; the current way works.
- **A wide Timeline on iPad.** *Why:* iPad only.
- **Delivery marks for one repeat only.** *Why:* a rare case.
- **Mark selections across a line break.** *Why:* a rare case.
- **Spectrogram view (3 Nov 2026).** A spectrogram of a song's track or a take (time across, pitch up, brightness for loudness), like the one in the demucs-rs demo Ivan tried while researching vocal isolation for the Song note map. It could be animated later, for example scrolling live while a take records or plays. Ivan sees it as "just a cool thing to look at". It could also teach one day: a voice's harmonics show as stacked stripes, and a ringing tone shows as a bright band high up. Low priority.
  *Why:* feel only; practice works the same without it.

### Parked · Doesn't fit

None yet.

## Ivan's to-do

Things for Ivan to look at himself, at some point. Not queue items: nothing here is planned or approved. Tick one off by deleting its line.

- **Parts kit and the prototype kit (3 Nov 2026).** Decision 6 of the parts kit 1.0 Blueprint (`claude/parts_kit_1_0_blueprint.md` in the Singing project): should the prototype kit, and the shared rules file the kits keep identical (`SHARED.md`), change so prototypes load the parts kit? Until he decides, the default stands: parts kit 1.0 changes neither, and joins `SHARED.md` with the first prototype that uses it (Smart file drop's).
