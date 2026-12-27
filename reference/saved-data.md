# Saved data · Vocal Sessions

Every key, store and setting the app saves, in one list: what it holds in plain words, the version it arrived in, whether a backup carries it, and its status. Everything stays on the device; there is no server. **Hand-kept:** update it in the same push as any change to a key, a store or a setting (MAINTAINING › [Rules that keep old data working](../MAINTAINING.md#rules-that-keep-old-data-working)). A renamed or retired key keeps its row, folded under Retired, pointing to what replaced it. The tests check every storage key in the code is here (`tests/test_screens.py` › `saved_data`). How the app checks and keeps this data: [MAINTAINING › Where data lives](../MAINTAINING.md#where-data-lives).

**Last checked:** 27 Dec 2026, against Q96.

## Storage

**Since** is the version it arrived in; **Backed up** says whether a backup carries it.

| Where | Key | Holds | Since | Backed up | Status |
|---|---|---|---|---|---|
| localStorage | `vocalTracker` | All saved data (`D`): sessions, song practice, months, exercises, songs, words, last backup, and settings that travel with backups (`D.prefs`, fields below) | First version | Yes: it is the backup | In use |
| localStorage | `vocalDraft` | The session in progress (`X`), so it survives closing the app. Song practice only has a `start` (and a draft) once its first take starts recording. Since Q22 it also has `seen` (ms): when the app was last on screen, for "Were you away?". Since Q37 Application's card (`sing`) may have `skip`: the song ladder's skipped rungs | Before 3.0 | Yes, when a session is running | In use |
| localStorage | `vocalClock` | The session clock on this device (Q22): `{swap: true}` when the big number shows the step's time first | 3.42 | No | In use |
| localStorage | `vocalBackupLog` | Backup history for this device (the last 24) | 3.6 | No | In use |
| localStorage | `vocalSongPrefs` | This device's song and Song Clock choices (fields below) | 3.8 | No | In use |
| localStorage | `vocalWindow` | The floating window on this device: `{corner: 'br', size: 's'}` (its corner, and since Q26 the coach video's size, `s`, `m` or `l`) | 3.12 | No | In use |
| localStorage | `vocalLook` | This device's look (Settings › Appearance): `{grad: false}` when Today's gradient is switched off in Classic (3.23; the new look's Moving wave until 4.14, and not read there since Q95), `{ids: true}` when Show screen IDs is on (3.50, Q36), `{lanes: false}` when Scale lanes is switched off on Lines (3.54, Q39), `{theme: 'new'}` or `{theme: 'classic'}` once a look is picked in Theme (3.87, Q76; nothing saved opens the default, Classic until 4.0); absent means everything is on its default, `{range: 'M'}` for the view last picked on Progress (4.7, Q90; `D`, `W`, `M`, `6M`, `Y` or `All`, anything else opens W) | 3.23 | No | In use |
| localStorage | `vocalMotion` | Motion speed on this device (`MOTION.setSpeed`): `'4'` with Slow motion on, `'0'` for motion off (the tests); absent is normal speed (see Motion) | 3.11 | No | In use |
| localStorage | `vocalReduce` | Settings › Accessibility › Reduce motion: `'on'` or `'off'`; absent follows the device | 3.21 | No | In use |
| localStorage | `vocalTransp` | Settings › Accessibility › Reduce transparency: `'on'`; absent follows the browser (Q33) | 3.49 | No | In use |
| localStorage | `vocalTimingUndo` | The timing guard's Undo (Q64): each song's last 10 timings before a change, `{<song id>: [{T, anch, marks, …}]}`, so ⋯ › Undo timing change still works after a relaunch | 3.77 | No | In use |
| localStorage (in `vocalTracker`) | each song's `ext.ribbon` | Q77: the shape its ribbon draws, `{key, notes: [[tick, length, midi]…]}` from its sheet music or `{key, peaks, secs}` from its first take; `key` says which. Older versions and Classic keep it untouched | 3.88 | Yes; made again if it's missing | In use |
| localStorage (in `vocalTracker`) | each song's `timing.slots[o].lines[li][2].src` | Q64: who set a line's time, `'hand'`, `'marker'`, `'sheet'` (Time from the sheet, since 3.86) or `'est'`, in the line's own third item (Q15's `ext`, which older versions keep as it is). A line without one counts as `hand` when the song isn't estimated or the line is fixed, else `est` | 3.77 | Yes, with the song | In use |
| localStorage (in `vocalTracker`) | each song's `timing.slots[o].lines[li][2].keep` | Q75: Keep mine on Check timing's Sheet music differs: a short mark of the score and line-up it was answered for. The line is asked about again when either changes | 3.86 | Yes, with the song | In use |
| localStorage | `vocalCoach` | The coach video's place, speed and Loop on this device, `{t, speed, loop}` | 3.16 | No | In use |
| IndexedDB `vocalTakes` (version 2) | store `takes` | Recordings, with their audio as Blobs | Before 3.0 | Yes, unless Exclude recordings is on | In use |
| IndexedDB `vocalTakes` | store `undo` | The copy kept for 30 days after a restore. `restored` lists the backup's session and song practice IDs; since 4.2 (Q84) `restoredSongs`, `restoredCustom` and `restoredTakes` list its songs, own exercises and recordings, so Undo can tell what's been added since (a copy without them goes by dates) | Before 3.0 | No | In use |
| IndexedDB `vocalTakeExtras` (version 1) | stores `peaks`, `mono` | Each take's waveform peaks (and since 3.88 `top`, its loudest moment from 0 to 1, so a silent take draws flat), and the both-ears copy of a take with one silent side (see Recordings) | 3.20 | No: made again from the take | In use |
| IndexedDB `vocalCoach` (version 1) | store `video`, key `v` | The coach video: `{name, size, type, dur, added, blob}`. Reset all data leaves it | 3.16 | No | In use |
| IndexedDB `vocalSafety` (version 1, Q11) | store `copies`, keyed by name | The safety copies (`SAFE`): `vocalBeforeUpgrade` is `{from, to, at, data}`, the data as it was before the last data upgrade, kept for 30 days; `rescued:<ms>` is `{at, why, text, bytes, appVersion}`, saved data that couldn't be read (`why: 'unreadable'`) or that had a song that couldn't be checked (`'song'`), exactly as it was stored, kept until deleted in Settings › Backup. Restores and Reset all data leave it. Counted in Storage with Sessions and songs | 3.29 | No | In use |
| IndexedDB `vocalTracks` (version 1) | stores `audio` and `peaks`, key: the song's id | Song tracks (3.19): `audio` is `{name, size, type, dur, added, blob}` (the file as imported), `peaks` is `{p: Uint8Array, rate: 50, dur}`. Restores and Reset all data leave it; deleting a song or Remove track deletes its entries | 3.19 | No | In use |
| IndexedDB `vocalMelodies` (version 1, Q42) | store `melodies`, key: the song's id | Sheet music scores: `{v, reader, rev, at, src, tempo, time, key, octave, shift, bars, notes, rests, anchors, loop, ug, repeats}`, and since 3.66 (Q57) `fmt` (the reader that made it), `tempos` (every tempo mark with its bar), `parts` (more than one part) and `boxes` (each line's place on a score PDF), and words on notes as `syl` (see Sheet music). Since 3.84 (Q71) `anchors` holds the line-up with the track: `[{tick, t, dur, size}]` (see Playing together); checked one by one on loading. Since 3.86 (Q75) `sections`: the print's section names, `[{bar, tick, name, kind}]`. Reset all data and restores leave the ones they don't replace; deleting a song deletes its score | 3.56 | Yes, as the backup's `melodies` field with its own `melodiesCode` | In use |
| IndexedDB `vocalMelodies` | store `prints`, key: the song's id | The print as imported: `{name, size, type, pages, ug, at, blob}`, and since 3.66 (Q57) `sha` (the file's SHA-256). Deleting the song or Settings › Storage › Remove prints, keep scores deletes it | 3.56 | No, like tracks | In use |
| IndexedDB `vocalMelodies` | store `undo`, key `last` | The device's scores a restore replaced, `{at, list}`, for Undo last restore; cleared with the takes' undo copy | 3.56 | No | In use |
| IndexedDB `vocalSafety` | keys `melody:<song id>:<ms>`, `melodyBeforeUpgrade:<song id>` | Q42: a score replaced by a second print, and a score before a shape upgrade, each `{at, …, data}`, kept 30 days (tidied when scores load). A score that can't be read is rescued as `rescued:<ms>` with `why: 'melody'` | 3.56 | No | In use |

## `D.prefs` fields

In `vocalTracker`, so in backups.

| Field | Holds | Since | Status |
|---|---|---|---|
| `peek` | Recall's peek length in seconds: 1, 2, 3 or 5 | 3.10.1 | In use |
| `pat` | The pattern player's choices (Q32), checked by `PAT.clean()`: `sound`, `drone`, `cue`, `ending`, `vowel`, `notes`, `stopTop`, `ramp`, `voice` (voice type and range; since 3.53 its optional `bridge`, `{lo, hi}`), `fav` (favourite patterns), `ex` (each exercise's pattern `p` and key `off`; since 3.53 its optional `last`, `{m, at}`: Last time) and `spd` (each exercise's speed). Since 3.53 (Q38) also `stopLast` (Stop one past last time), `bcue` (the bridge cue) and `listen` (Listen while I sing) | 3.48 | In use |

## `vocalSongPrefs` fields

This device, not backed up; read by `sgp()` in songs.js, which keeps each field below as it was stored for the file that checks it.

| Field | Holds | Since | Status |
|---|---|---|---|
| `sort` | The Songs list's sort order: `recent`, `added`, `az` or (3.89, Q78, the new look only) `artist`. Classic shows a value it doesn't know as Recently practised | 3.8 | In use |
| `recent` | The Songs list's recent searches (up to 5) | 3.8 | In use |
| `marksPlaying`, `blurAhead`, `snapping`, `stayAwake`, `pins` | Song Clock: Marks while playing, Blur ahead, Snapping, Stay awake and the pinned icons (clock.js). `pins` shows on iPad, Mac and an iPhone on its side; the Song page on an iPhone held upright has no pinned icons since 4.15 (Q96) | 3.18 | In use |
| `trkLevel` | The song player's Waveform zoom level (0–3) | 3.19 | In use |
| `trkSpeed` | The track player's speed (1, 0.75 or 0.5). Read once into `hubSpeed` in 3.77 (Q64), then left exactly as stored for an older version | 3.19 | In use |
| `findRecent` | Search's recent searches | 3.22 | In use |
| `trkJogPos`, `trkSongLyrics`, `trkLvV` | The track player's jog wheel side, Song lyrics, and the levels' layout version (Q02) | 3.24 | In use |
| `mkLayer` | The marks layer shown | 3.27 | In use |
| `singOver` | Application's Sing over the track; `false` when switched off | 3.40 | In use |
| `melView`, `melBars` | Notes in the song player (Q47, Q64): `'dots'` or `'sheet'`; bars a line in the dots view (1–8, unset is 2 on an iPhone and 4 wider) (melodyplay.js) | 3.60 | In use |
| `melSpeed` | The Sheet music page's guide speed, an index into the pattern player's `SPEEDS`. Read once into `hubSpeed` in 3.77 (Q64), then left as stored | 3.60 | In use |
| `hubView` | The song player's view per song (Q64): `{<song id>: 'wave' or 'notes'}`, at most 200 songs. Unset: Notes when the song has sheet music and no track on this device, else Waveform | 3.77 | In use |
| `guideLevel` | The piano guide's level (Q71): `'off'`, `'quiet'` or `'full'` (unset: full), under the track and alone | 3.84 | In use |
| `luOffered` | Songs already offered Line up with the track on Notes (Q71): `{<song id>: 1}`, at most 200 songs | 3.84 | In use |
| `hubSpeed` | The song player's one speed for both views (Q64), a stop in `PAT.SPEEDS` (0.5–2). First set from `trkSpeed` if it isn't 1×, else `melSpeed`'s stop; 0.75 becomes 0.8 | 3.77 | In use |
| `hubFast` | Allow faster than 1.2× (Q64): `true` lets the track play above 1.2× | 3.77 | In use |

## Retired

<details><summary>Retired (1)</summary>

| Where | Key | Holds | Since | Backed up | Status |
|---|---|---|---|---|---|
| localStorage | `vocalBeforeUpgrade` | The copy from before the last data upgrade. Since 3.29 it's moved into IndexedDB `vocalSafety` once at launch and cleared from here | 3.7 | No | Retired · 3.29 (Q11) |

</details>
