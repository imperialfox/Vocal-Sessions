# Wording sheet · Vocal Sessions

Every piece of text the app shows, read from the code: toasts, alerts and action sheets, empty states, button labels, screen reader labels and the fixed word lists. Written by `tools/reference/wording.py` from `js/` (no browser); **built, don't edit**: change the words in the code, then run the script. A value inside the text shows as a slot named after it (`Deleted {name}`); a choice in the code (`a ? 'On' : 'Off'`) gives a row for each. Screen is the VS ID where the code says (a sheet's branch, or a screen's own drawing function); blank when it's shown from more than one place. Not read: the parts kit's own words (`js/parts-kit.js`) and the libraries. See [MAINTAINING › Screen IDs › The wording sheet](../MAINTAINING.md#the-wording-sheet).

**869 rows: 197 toasts, 88 alerts and action sheets, 10 empty states, 291 button labels, 254 screen reader labels, 29 fixed word lists. 15 couldn't be read.**

## Toasts

Short messages at the bottom of the screen (toast(), toastBtn(); a button is shown in brackets).

| Words | Part | Files | Screen | Status |
|---|---|---|---|---|
| The track may be heard in your take | Toast | `application.js` |  | In use |
| Stop recording first | Toast | `application.js`, `clock.js`, `events.js`, `onepage.js`, `search.js`, `songs.js`, `takes.js`, `track.js` |  | In use |
| Couldn’t create the backup. Try again. | Toast | `backup.js` |  | In use |
| Backup not saved | Toast | `backup.js` |  | In use |
| Backup downloaded | Toast | `backup.js` |  | In use |
| Backup saved | Toast | `backup.js` |  | In use |
| Couldn’t read that file | Toast | `backup.js` |  | In use |
| Couldn’t keep a copy to undo with. Nothing was changed. | Toast | `backup.js` |  | In use |
| Couldn’t restore that backup | Toast | `backup.js` |  | In use |
| Nothing to undo | Toast | `backup.js` |  | In use |
| Restore undone | Toast | `backup.js` |  | In use |
| Couldn’t undo the restore | Toast | `backup.js` |  | In use |
| Something went wrong opening your data. It’s been left as it was, and changes won’t be saved this time. | Toast | `boot.js` |  | In use |
| Something went wrong starting the app. | Toast | `boot.js` |  | In use |
| Finish tapping first | Toast | `clock.js`, `track.js` |  | In use |
| That timing didn’t fit, so nothing changed | Toast | `clock.js` |  | In use |
| Undone | Toast | `clock.js`, `songs.js` |  | In use |
| There’s a marker here already | Toast | `clock.js`, `track.js` |  | In use |
| You can pin up to 3. Unpin one first. | Toast | `clock.js` |  | In use |
| Marks while playing: {CK_MPNAME} | Toast | `clock.js` |  | In use |
| Marks while playing: {CK_MPNAME} ({mkLayerName}) | Toast | `clock.js` |  | In use |
| Blur ahead off | Toast | `clock.js` |  | In use |
| Blur ahead on | Toast | `clock.js` |  | In use |
| Snapping off | Toast | `clock.js` |  | In use |
| Snapping on | Toast | `clock.js` |  | In use |
| The screen can sleep | Toast | `clock.js` |  | In use |
| The screen stays awake while timing | Toast | `clock.js` |  | In use |
| Track muted | Toast | `clock.js` |  | In use |
| Track on | Toast | `clock.js` |  | In use |
| Add a track to play along | Toast | `clock.js` |  | In use |
| Couldn’t play the coach video | Toast | `coach.js` |  | In use |
| That isn’t a video file | Toast | `coach.js` |  | In use |
| Couldn’t read that video | Toast | `coach.js` |  | In use |
| Couldn’t save the video. Storage may be full. | Toast | `coach.js` |  | In use |
| Coach video added | Toast | `coach.js` |  | In use |
| Coach video replaced | Toast | `coach.js` |  | In use |
| Coach video removed | Toast | `coach.js` |  | In use |
| Finish or discard your session first | Toast | `events.js`, `songs.js` |  | In use |
| Save or discard your song practice first | Toast | `events.js` |  | In use |
| Pick a song, then record a take | Toast | `events.js` |  | In use |
| Your practice starts with your first take | Toast | `events.js` |  | In use |
| Pick a song first | Toast | `events.js` |  | In use |
| Enter the minutes you practised | Toast | `events.js` |  | In use |
| Saved for next time | Toast | `events.js` |  | In use |
| Enter minutes between 1 and 600 | Toast | `events.js` |  | In use |
| Foundation and Rotation can’t add up to more than the total | Toast | `events.js` |  | In use |
| Changes saved | Toast | `events.js`, `songs.js` |  | In use |
| Exercise added | Toast | `events.js` |  | In use |
| Song added | Toast | `events.js` |  | In use |
| Exercise deleted | Toast | `events.js` |  | In use |
| Song deleted | Toast | `events.js`, `songs.js` |  | In use |
| Take deleted | Toast | `events.js`, `takes.js` |  | In use |
| Session deleted | Toast | `events.js` |  | In use |
| Song practice deleted | Toast | `events.js` |  | In use |
| Recordings deleted | Toast | `events.js` |  | In use |
| This month reset | Toast | `events.js` |  | In use |
| All data deleted | Toast | `events.js` |  | In use |
| Storage protection is on | Toast | `events.js` |  | In use |
| iOS didn’t turn on storage protection. You can ask again later. | Toast | `events.js` |  | In use |
| Rescued copy downloaded | Toast | `events.js` |  | In use |
| Rescued copy saved | Toast | `events.js` |  | In use |
| Rescued copy deleted | Toast | `events.js` |  | In use |
| Couldn’t delete the copy | Toast | `events.js` |  | In use |
| Read-me downloaded | Toast | `events.js` |  | In use |
| Read-me saved | Toast | `events.js` |  | In use |
| Finish the take first | Toast | `fromsheet.js`, `melody.js`, `melodyplay.js` |  | In use |
| Every line has your own time already | Toast | `fromsheet.js` |  | In use |
| The print’s section names don’t match this song’s sections | Toast | `fromsheet.js` |  | In use |
| The sheet’s words don’t match these lyrics closely enough | Toast | `fromsheet.js` |  | In use |
| These lines already have the sheet’s times | Toast | `fromsheet.js` |  | In use |
| That would pass “{ckShort}”. Move that line first | Toast | `fromsheet.js` |  | In use |
| Updating to {newer}… | Toast | `gestures.js` |  | In use |
| Choose the song’s key first | Toast | `key.js` |  | In use |
| No pattern in the library reaches {nameIn} in this key | Toast | `key.js` |  | In use |
| Song key · {label} | Toast | `key.js` |  | In use |
| Play the track first, then tap Now when you hear it | Toast | `lineup.js` |  | In use |
| That bar already has a point | Toast | `lineup.js` |  | In use |
| No bar left to add a point to | Toast | `lineup.js` |  | In use |
| Those points are in the wrong order. Move one and try again. | Toast | `lineup.js` |  | In use |
| A point that crossed another was left out | Toast | `lineup.js` |  | In use |
| Lined up with one point. Add a late bar for a better fit. | Toast | `lineup.js` |  | In use |
| Lined up. Play now starts both together. | Toast | `lineup.js` |  | In use |
| Line-up cleared [Undo] | Toast | `lineup.js` |  | In use |
| This song has a track too. Line them up to play together [Line up] | Toast | `lineup.js` |  | In use |
| Sheet music changed in another window. Showing the latest. | Toast | `melody.js` |  | In use |
| Couldn’t save that. Storage may be full. | Toast | `melody.js` |  | In use |
| Couldn’t save the print. Storage is full. | Toast | `melody.js` |  | In use |
| Still reading the last print | Toast | `melody.js` |  | In use |
| Stopped reading | Toast | `melody.js` |  | In use |
| Sheet ready [Open] | Toast | `melody.js` |  | In use |
| Couldn’t save the sheet music. Storage may be full. | Toast | `melody.js` |  | In use |
| Sheet music saved | Toast | `melody.js` |  | In use |
| The print isn’t on this {deviceName}. | Toast | `melody.js` |  | In use |
| Prints removed. Scores kept. | Toast | `melody.js` |  | In use |
| Couldn’t remove the prints | Toast | `melody.js` |  | In use |
| Sheet music deleted | Toast | `melody.js` |  | In use |
| Sound isn’t available on this device | Toast | `melodyplay.js` |  | In use |
| Loop cleared | Toast | `melodyplay.js`, `track.js` |  | In use |
| No notes after here | Toast | `melodyplay.js` |  | In use |
| The track loops these bars too | Toast | `melodyplay.js` |  | In use |
| The app probably misread this note, so it stays silent | Toast | `melodyplay.js` |  | In use |
| {name} tops bar {barNum} [Practise in key] | Toast | `melodyplay.js` |  | In use |
| Set a level for each exercise you picked | Toast | `onepage.js` |  | In use |
| This browser can’t play sounds | Toast | `patterns.js` |  | In use |
| Done · {n} round | Toast | `patterns.js` |  | In use |
| Done · {n} rounds | Toast | `patterns.js` |  | In use |
| Speed {spLabel} · from the next round | Toast | `patterns.js` |  | In use |
| Speed {spLabel} | Toast | `patterns.js` |  | In use |
| Added to Favourites | Toast | `patterns.js` |  | In use |
| Removed from Favourites | Toast | `patterns.js` |  | In use |
| Higher · starts on {nameOf} · {warnText} · next round | Toast | `patterns.js` |  | In use |
| ⚠ Higher · starts on {nameOf} · next round | Toast | `patterns.js` |  | In use |
| ⚠ Higher · starts on {nameOf} · {warnText} | Toast | `patterns.js` |  | In use |
| ⚠ Higher · starts on {nameOf} · {warnText} · next round | Toast | `patterns.js` |  | In use |
| ⚠ Lower · starts on {nameOf} · {warnText} · next round | Toast | `patterns.js` |  | In use |
| Moving up again | Toast | `patterns.js` |  | In use |
| Staying on {nameOf} | Toast | `patterns.js` |  | In use |
| Held note underneath off | Toast | `patterns.js` |  | In use |
| Held note underneath on | Toast | `patterns.js` |  | In use |
| Speeds up one step each round, up to 2× | Toast | `patterns.js` |  | In use |
| Steady speed | Toast | `patterns.js` |  | In use |
| Bridge set · {zoneName} | Toast | `patterns.js` |  | In use |
| Screen stays on | Toast | `sclock.js` |  | In use |
| Session picked up | Toast | `sclock.js` |  | In use |
| Saving is off, so this isn’t saved yet. Close the app, open it again, then finish. | Toast | `session.js` |  | In use |
| Storage may be full, so this isn’t saved yet. Free some space, then finish again. | Toast | `session.js` |  | In use |
| Couldn’t save the note | Toast | `session.js` | VS-048 | In use |
| Recording isn’t supported in this browser | Toast | `session.js` |  | In use |
| That take was empty. Try again. | Toast | `session.js` |  | In use |
| Your take was saved when you left the app | Toast | `session.js` |  | In use |
| {short} saved [Listen] | Toast | `session.js` |  | In use |
| {short} saved · {occLabel} [Listen] | Toast | `session.js` |  | In use |
| Couldn’t save the take. Storage may be full. [Retry] | Toast | `session.js` |  | In use |
| Couldn’t save {n} takes. Storage may be full. [Retry] | Toast | `session.js` |  | In use |
| Still couldn’t save the take. Storage may be full. [Retry] | Toast | `session.js` |  | In use |
| Still couldn’t save {n} takes. Storage may be full. [Retry] | Toast | `session.js` |  | In use |
| Take saved | Toast | `session.js` |  | In use |
| {done} takes saved | Toast | `session.js` |  | In use |
| Couldn’t play this take | Toast | `session.js`, `window.js` |  | In use |
| Switching needs a connection the first time. Try again when you’re online. | Toast | `settings.js` |  | In use |
| Couldn’t save your choice | Toast | `settings.js` |  | In use |
| Also updated in {n} linked section | Toast | `songs.js` |  | In use |
| Also updated in {n} linked sections | Toast | `songs.js` |  | In use |
| Mark moved | Toast | `songs.js` |  | In use |
| {c} mark to check | Toast | `songs.js` |  | In use |
| {c} marks to check | Toast | `songs.js` |  | In use |
| Relinked to track | Toast | `songs.js` |  | In use |
| Couldn’t save the track. Storage may be full. | Toast | `songs.js` |  | In use |
| Song saved | Toast | `songs.js` |  | In use |
| Lyrics added | Toast | `songs.js` |  | In use |
| Pinned | Toast | `songs.js` |  | In use |
| Unpinned | Toast | `songs.js` |  | In use |
| {ids} songs deleted | Toast | `songs.js` |  | In use |
| You can pin up to {MAXPIN} songs | Toast | `songs.js` |  | In use |
| Saved | Toast | `songs.js` |  | In use |
| Start from {occLabel} | Toast | `songs.js` |  | In use |
| {f} mark to check | Toast | `songs.js` |  | In use |
| {f} marks to check | Toast | `songs.js` |  | In use |
| Tap a word to move it to | Toast | `songs.js` |  | In use |
| Unlinked | Toast | `songs.js` |  | In use |
| Recording stopped and saved | Toast | `songs.js`, `ui.js` |  | In use |
| Section moved | Toast | `songs.js` |  | In use |
| Section moved · times estimated | Toast | `songs.js` |  | In use |
| Your saved data couldn’t be opened. It’s been left as it was, and changes won’t be saved this time. | Toast | `storage.js` |  | In use |
| Couldn’t save. Storage may be full. | Toast | `storage.js` |  | In use |
| A song couldn’t be read. A copy of your data as it was is in Settings › Backup. | Toast | `storage.js` |  | In use |
| Your saved data couldn’t be read. A copy is safe in Settings › Backup. | Toast | `storage.js` |  | In use |
| Your saved data couldn’t be read, so it’s been left as it was. Changes won’t be saved this time. | Toast | `storage.js` |  | In use |
| Couldn’t save your practice so far. Storage may be full. | Toast | `storage.js` |  | In use |
| Starred | Toast | `takes.js` |  | In use |
| Unstarred | Toast | `takes.js` |  | In use |
| Comment deleted | Toast | `takes.js` |  | In use |
| Couldn’t play the track | Toast | `track.js` |  | In use |
| Set a start and end to loop a phrase | Toast | `track.js` |  | In use |
| Track plays at 1.2× at most [Allow faster] | Toast | `track.js` |  | In use |
| The track can play faster than 1.2× | Toast | `track.js` |  | In use |
| The track plays at 1.2× at most | Toast | `track.js` |  | In use |
| Tap a line on the lane first | Toast | `track.js` |  | In use |
| That’s before the line above starts | Toast | `track.js` |  | In use |
| That’s after the next line starts | Toast | `track.js` |  | In use |
| Move the playhead past the line’s start | Toast | `track.js` |  | In use |
| Add a track to play | Toast | `track.js` |  | In use |
| Move the playhead past marker {mks} first | Toast | `track.js` |  | In use |
| Too short to loop: under half a second to the next marker | Toast | `track.js` |  | In use |
| Add a marker first | Toast | `track.js` |  | In use |
| That’s the last marker | Toast | `track.js` |  | In use |
| Tap a marker to loop it | Toast | `track.js` |  | In use |
| That section isn’t in the song | Toast | `track.js` |  | In use |
| Still reading the last track | Toast | `track.js` |  | In use |
| Check line-up: the new track is a different length | Toast | `track.js` |  | In use |
| Track removed | Toast | `track.js` |  | In use |
| The sheet loops bars {bars} | Toast | `track.js` |  | In use |
| The sheet loops bars {bars}–{bars} | Toast | `track.js` |  | In use |
| Marker deleted | Toast | `track.js` |  | In use |
| Markers cleared | Toast | `track.js` |  | In use |
| Backing sound off | Toast | `track.js` |  | In use |
| Backing sound on | Toast | `track.js` |  | In use |

## Alerts and action sheets

confirmSheet() (the kit's alert) and choiceSheet() (the kit's action sheet): the title, the message, each button.

| Words | Part | Files | Screen | Status |
|---|---|---|---|---|
| Already on another song | Action sheet | `melody.js` | VS-101 | In use |
| Add it here too | Option | `melody.js` | VS-101 | In use |
| Cancel | Option | `melody.js` | VS-101, VS-102 | In use |
| Open {name} | Option | `melody.js` | VS-101 | In use |
| A different song? | Action sheet | `melody.js` | VS-102 | In use |
| Add it to {name} | Option | `melody.js` | VS-102 | In use |
| Make a new song | Option | `melody.js` | VS-102 | In use |
| Replace the sheet music? | Title | `melody.js` | VS-103 | In use |
| The app keeps a copy of the old score for 30 days. Its octave and settings carry over to the new one. | Message | `melody.js` | VS-103 | In use |
| Replace | Button | `melody.js` | VS-103 | In use |
| This PDF is big | Title | `melody.js` | VS-104 | In use |
| This PDF is long | Title | `melody.js` | VS-104 | In use |
| It has over 40 pages. A UG print of one song is usually under 10. Read it anyway? | Message | `melody.js` | VS-104 | In use |
| It has {n} pages. A UG print of one song is usually under 10. Read it anyway? | Message | `melody.js` | VS-104 | In use |
| It is over 30 MB. UG prints are usually under 5 MB. Read it anyway? | Message | `melody.js` | VS-104 | In use |
| It is {mb} MB. UG prints are usually under 5 MB. Read it anyway? | Message | `melody.js` | VS-104 | In use |
| Read it anyway | Button | `melody.js` | VS-104 | In use |
| Cancel | Cancel | `melody.js` | VS-104 | In use |
| Remove the prints? | Title | `melody.js` | VS-105 | In use |
| This removes the PDFs from {thisDev}. Every song keeps its score, so nothing else changes. | Message | `melody.js` | VS-105 | In use |
| Remove prints | Button | `melody.js` | VS-105 | In use |
| Delete this sheet music? | Title | `melody.js` | VS-107 | In use |
| Its song isn’t on {thisDev} any more. This deletes the score and its print. | Message | `melody.js` | VS-107 | In use |
| Delete | Button | `melody.js` | VS-107 | In use |
| Unlink from track? | Title | `songs.js` | VS-059 | In use |
| The song’s length will stop following its track. You can relink it later. | Message | `songs.js` | VS-059 | In use |
| Unlink | Button | `songs.js` | VS-059 | In use |
| Delete | Option | `takes.js` | VS-055 | In use |
| How it went | Option | `takes.js` | VS-055 | In use |
| Rename | Option | `takes.js` | VS-055 | In use |
| Star | Option | `takes.js` | VS-055 | In use |
| Unstar | Option | `takes.js` | VS-055 | In use |
| Delete this take? | Title | `takes.js` | VS-056 | In use |
| {nameOf} ({mmss}) and its comment will be deleted from this {deviceName}. Copies you saved to Files stay. This can’t be undone. | Message | `takes.js` | VS-056 | In use |
| {nameOf} ({mmss}) and its {n} comments will be deleted from this {deviceName}. Copies you saved to Files stay. This can’t be undone. | Message | `takes.js` | VS-056 | In use |
| {nameOf} ({mmss}) will be deleted from this {deviceName}. Copies you saved to Files stay. This can’t be undone. | Message | `takes.js` | VS-056 | In use |
| Delete take | Button | `takes.js`, `ui.js` | VS-049, VS-056 | In use |
| Comment at {fmt} | Action sheet | `takes.js` | VS-055 | In use |
| Edit | Option | `takes.js` | VS-055 | In use |
| Remove the track? | Title | `track.js` | VS-067 | In use |
| The audio is removed from this {deviceName}. The loop and timings stay with the song, so adding the same file again lines everything up. | Message | `track.js` | VS-067 | In use |
| Remove track | Button | `track.js` | VS-067 | In use |
| Marker {n} | Action sheet | `track.js` | VS-068 | In use |
| Clear all markers… | Option | `track.js` | VS-068 | In use |
| Make this a section start… · {chev} | Option | `track.js` | VS-068 | In use |
| Clear all markers? | Title | `track.js` | VS-071 | In use |
| All markers on this song are removed. The loop stays. | Message | `track.js` | VS-071 | In use |
| All {markers} markers on this song are removed. The loop stays. | Message | `track.js` | VS-071 | In use |
| Clear all markers | Button | `track.js` | VS-071 | In use |
| Delete exercise? | Title | `ui.js` | VS-076 | In use |
| {name} will be removed from your rotation. Past sessions keep it. | Message | `ui.js` | VS-076 | In use |
| Delete exercise | Button | `ui.js` | VS-076 | In use |
| Delete song? | Title | `ui.js` | VS-046 | In use |
| {name} and its saved takes will be deleted from {thisDev}. This can’t be undone. | Message | `ui.js` | VS-046 | In use |
| Delete song | Button | `ui.js` | VS-046 | In use |
| Delete take? | Title | `ui.js` | VS-049 | In use |
| This recording will be deleted from {thisDev}. Copies you saved to Files stay. This can’t be undone. | Message | `ui.js` | VS-049 | In use |
| This {mmss} recording will be deleted from {thisDev}. Copies you saved to Files stay. This can’t be undone. | Message | `ui.js` | VS-049 | In use |
| Delete session? | Title | `ui.js` | VS-041 | In use |
| This deletes the session and takes its minutes off that month. The last-done dates for its exercises change too. | Message | `ui.js` | VS-041 | In use |
| Delete session | Button | `ui.js` | VS-041 | In use |
| Delete song practice? | Title | `ui.js` | VS-043 | In use |
| This song practice will be removed from your history. Its recordings stay. | Message | `ui.js` | VS-043 | In use |
| {dayLabel} ({hm}) will be removed from your history. Its recordings stay. | Message | `ui.js` | VS-043 | In use |
| Delete song practice | Button | `ui.js` | VS-043 | In use |
| Delete all recordings? | Title | `ui.js` | VS-078 | In use |
| Every saved take on {thisDev} will be deleted. This can’t be undone. | Message | `ui.js` | VS-078 | In use |
| Delete all recordings | Button | `ui.js` | VS-078 | In use |
| Remove the coach video? | Title | `ui.js` | VS-079 | In use |
| It’s removed from this {deviceName}. Your file in Files stays, so you can add it again any time. | Message | `ui.js` | VS-079 | In use |
| Remove video | Button | `ui.js` | VS-079 | In use |
| Delete the rescued copy? | Title | `ui.js` | VS-080 | In use |
| The copy of your data that couldn’t be read is deleted from this {deviceName}. Save it to Files first if you might want it. This can’t be undone. | Message | `ui.js` | VS-080 | In use |
| Delete copy | Button | `ui.js` | VS-080 | In use |
| Reset this month? | Title | `ui.js` | VS-081 | In use |
| This month’s minutes go back to zero. Sessions and recordings stay. | Message | `ui.js` | VS-081 | In use |
| Reset minutes | Button | `ui.js` | VS-081 | In use |
| Discard song practice? | Title | `ui.js` | VS-037 | In use |
| This practice won’t be saved. Recordings stay. | Message | `ui.js` | VS-037 | In use |
| Discard | Button | `ui.js` | VS-037 | In use |
| Keep going | Cancel | `ui.js` | VS-037 | In use |
| Discard session? | Title | `ui.js` | VS-037 | In use |
| Levels and notes from this session won’t be saved. Recordings stay. | Message | `ui.js` | VS-037 | In use |
| Keep session | Cancel | `ui.js` | VS-037 | In use |
| Session | Action sheet | `ui.js` | VS-110 | In use |
| Song practice | Action sheet | `ui.js` | VS-110 | In use |
| Discard session | Option | `ui.js` | VS-110 | In use |
| Discard song practice | Option | `ui.js` | VS-110 | In use |

## Empty states

What a list says when it has nothing in it (class="empty").

| Words | Part | Files | Screen | Status |
|---|---|---|---|---|
| Add a song in Songs to sing it here. | Empty | `application.js` |  | In use |
| Add the coach video from Files to watch it here. It stays on this {deviceName} and isn’t put online. | Empty | `coach.js` |  | In use |
| Nothing here yet. | Empty | `screens.js` | VS-007 | In use |
| This exercise was removed. | Empty | `screens.js` | VS-014 | In use |
| No sessions with this exercise yet. | Empty | `screens.js` | VS-014 | In use |
| No sessions with this exercise yet. Practice from before {UPDATE_DAY} wasn’t saved session by session, so it can’t be shown here. | Empty | `screens.js` | VS-014 | In use |
| This take was deleted. | Empty | `takes.js` |  | In use |
| This song was deleted. | Empty | `takes.js` |  | In use |
| No practice this day. | Empty | `ui.js` | VS-111 | In use |
| Nothing yet today. | Empty | `ui.js` | VS-111 | In use |

## Button labels

The words on a button (<button>…</button>), icons left out.

| Words | Part | Files | Screen | Status |
|---|---|---|---|---|
| Add song | Button | `application.js`, `screens.js`, `ui.js` | VS-045 | In use |
| {line} · Edit | Button | `application.js` |  | In use |
| – · {line} · Edit | Button | `application.js` |  | In use |
| Again | Button | `application.js` |  | In use |
| Done | Button | `application.js`, `backup.js`, `clock.js`, `lineup.js`, `patterns.js`, `saved.js`, `sclock.js`, `screens.js`, `songpage.js`, `songs.js`, `takes.js`, `ui.js` | VS-011, VS-033, VS-038, VS-048, VS-077, VS-085 | In use |
| ♪ Sing over the track | Button | `application.js` |  | In use |
| Change section | Button | `application.js` |  | In use |
| Keep {secName} | Button | `application.js` |  | In use |
| Practised, not recorded | Button | `application.js` |  | In use |
| Sing | Button | `application.js` |  | In use |
| Stop | Button | `application.js` |  | In use |
| Other songs · · {find} | Button | `application.js` |  | In use |
| Songs · · {find} | Button | `application.js` |  | In use |
| This take | Button | `application.js` |  | In use |
| Ladder | Button | `application.js` |  | In use |
| Straight | Button | `application.js` |  | In use |
| {list} · {n} of 4 sung | Button | `application.js` |  | In use |
| Sing · {short} | Button | `application.js` |  | In use |
| Skip this rung | Button | `application.js` |  | In use |
| Start the ladder again | Button | `application.js` |  | In use |
| Scale lanes | Button | `application.js` |  | In use |
| Hear both | Button | `application.js` |  | In use |
| Repeat | Button | `application.js` |  | In use |
| Back up {thisDev} first | Button | `backup.js` |  | In use |
| Cancel | Button | `backup.js`, `clock.js`, `melody.js`, `melodyplay.js`, `search.js`, `songs.js`, `track.js`, `ui.js` | VS-034, VS-045, VS-060, VS-062, VS-065, VS-073, VS-074, VS-075, VS-082, VS-084, VS-100, VS-101, VS-102, VS-113 | In use |
| Replace and restore | Button | `backup.js` |  | In use |
| Restore anyway | Button | `backup.js` |  | In use |
| Restore from this backup | Button | `backup.js` |  | In use |
| Save a read-me file | Button | `backup.js`, `settings.js` |  | In use |
| Back up first | Button | `backup.js`, `ui.js` | VS-082 | In use |
| Undo restore | Button | `backup.js` |  | In use |
| Try again | Button | `boot.js`, `changelog.js`, `patterns.js` | VS-027 | In use |
| Show in timeline | Button | `changelog.js` |  | In use |
| Show all {it} changes | Button | `changelog.js` |  | In use |
| Show less | Button | `changelog.js` |  | In use |
| Every change | Button | `changelog.js` | VS-027 | In use |
| Highlights | Button | `changelog.js` | VS-027 | In use |
| Apply | Button | `clock.js` |  | In use |
| Section starts · {nAnch} of {order} set · {chev} | Button | `clock.js` | VS-011 | In use |
| Song length · Add · {chev} | Button | `clock.js` | VS-011 | In use |
| Song length · {ckFmt} · {chev} | Button | `clock.js` | VS-011 | In use |
| Add a track to time this song | Button | `clock.js` | VS-011 | In use |
| Time it on the track | Button | `clock.js` | VS-011 | In use |
| Add track | Button | `clock.js`, `track.js` | VS-011 | In use |
| Time each line | Button | `clock.js` | VS-011 | In use |
| {words} · {dur} s | Button | `clock.js` | VS-011 | In use |
| Add length | Button | `clock.js` |  | In use |
| Lyrics | Button | `clock.js`, `track.js` |  | In use |
| Marks | Button | `clock.js` |  | In use |
| Marks · {checkCount} | Button | `clock.js` |  | In use |
| {ic} · A · + · {l} | Button | `clock.js` |  | In use |
| {ic} · A · {l} | Button | `clock.js` |  | In use |
| {ic} · A · ✓ · {l} | Button | `clock.js` |  | In use |
| {BOOK} · Marks guide · {chev} | Button | `clock.js`, `guide.js` |  | In use |
| Edit | Button | `clock.js`, `songs.js`, `takes.js` | VS-055 | In use |
| Set | Button | `clock.js` |  | In use |
| Annotate{pen} | Button | `clock.js` |  | In use |
| Play from here | Button | `clock.js` |  | In use |
| Retime line{retime} | Button | `clock.js` |  | In use |
| {thumb} · Add coach video · {chev} | Button | `coach.js` |  | In use |
| {thumb} · Coach video · {chev} | Button | `coach.js` |  | In use |
| {thumb} · Play with coach · {chev} | Button | `coach.js` |  | In use |
| Add coach video… · {chev} | Button | `coach.js` |  | In use |
| {LOOP} · Loop | Button | `coach.js`, `track.js` |  | In use |
| L{l} | Button | `coach.js` |  | In use |
| Remove video | Button | `coach.js` |  | In use |
| Replace video… · {chev} | Button | `coach.js` |  | In use |
| Coach | Button | `coach.js` |  | In use |
| Time from the sheet · Line up · {chev} | Button | `fromsheet.js` |  | In use |
| Time from the sheet | Button | `fromsheet.js` |  | In use |
| Keep mine | Button | `fromsheet.js` |  | In use |
| Use sheet | Button | `fromsheet.js` |  | In use |
| Close | Button | `guide.js` |  | In use |
| Learn more | Button | `guide.js` |  | In use |
| Skip | Button | `helpers.js` |  | In use |
| + Your own | Button | `helpers.js`, `screens.js` |  | In use |
| Delete | Button | `helpers.js`, `songs.js`, `takes.js`, `ui.js` | VS-055, VS-065 | In use |
| Change | Button | `key.js`, `melodyplay.js` |  | In use |
| Other… | Button | `key.js` |  | In use |
| Use | Button | `key.js` |  | In use |
| Choose… | Button | `key.js` |  | In use |
| Use {label} | Button | `key.js` |  | In use |
| Major | Button | `key.js` |  | In use |
| Minor | Button | `key.js` |  | In use |
| Key · {chev} | Button | `key.js` |  | In use |
| Check line-up · {chev} | Button | `lineup.js` |  | In use |
| Line up with the track · {chev} | Button | `lineup.js` |  | In use |
| Clear line-up | Button | `lineup.js` |  | In use |
| Add another | Button | `lineup.js` |  | In use |
| Hear it | Button | `lineup.js` |  | In use |
| Next: a late bar | Button | `lineup.js` |  | In use |
| Now | Button | `lineup.js` |  | In use |
| Pause | Button | `lineup.js` |  | In use |
| Play the track | Button | `lineup.js` |  | In use |
| Remove this point | Button | `lineup.js` |  | In use |
| Bar {barNum} | Button | `lineup.js` |  | In use |
| Not set · {chev} | Button | `melody.js` |  | In use |
| Read again | Button | `melody.js` |  | In use |
| Replace with a new print… | Button | `melody.js` |  | In use |
| Show all {list} | Button | `melody.js` |  | In use |
| Save sheet music | Button | `melody.js` | VS-100 | In use |
| Add it here too | Button | `melody.js` | VS-101 | In use |
| Open {name} | Button | `melody.js` | VS-101 | In use |
| Add it to {name} | Button | `melody.js` | VS-102 | In use |
| Make a new song | Button | `melody.js` | VS-102 | In use |
| Remove prints, keep scores | Button | `melody.js` |  | In use |
| {title} · Delete | Button | `melody.js` |  | In use |
| Add sheet music | Button | `melodyplay.js` |  | In use |
| Use on the track | Button | `melodyplay.js` |  | In use |
| Just Foundation today? Finish here | Button | `onepage.js` |  | In use |
| Use this bridge | Button | `patterns.js` |  | In use |
| Set it by feel | Button | `patterns.js` |  | In use |
| Start | Button | `patterns.js` |  | In use |
| {n} · Chosen · {tiny} · {name} · {steps} · {line} | Button | `patterns.js` |  | In use |
| {n} · Chosen · {tiny} · {name} · {steps} · {line} · Default | Button | `patterns.js` |  | In use |
| {n} · {tiny} · {name} · {steps} · {line} · Default | Button | `patterns.js` |  | In use |
| Back to default | Button | `patterns.js` |  | In use |
| Riffs | Button | `patterns.js` |  | In use |
| Your bridge · Not set · {chev} | Button | `patterns.js` |  | In use |
| Your bridge · {zoneName} · {chev} | Button | `patterns.js` |  | In use |
| Save time | Button | `sclock.js` |  | In use |
| Resume | Button | `sclock.js` |  | In use |
| Keep it, I was singing | Button | `sclock.js` |  | In use |
| Remove that time | Button | `sclock.js` |  | In use |
| Back up | Button | `screens.js` |  | In use |
| All takes | Button | `screens.js` |  | In use |
| All {TAKES} takes | Button | `screens.js` |  | In use |
| Add a song · Its words, its track and every take you sing live together. | Button | `screens.js` |  | In use |
| Resume session | Button | `screens.js` | VS-001 | In use |
| Start session | Button | `screens.js` | VS-001 | In use |
| Today | Button | `screens.js` | VS-001 | In use |
| {exGlyph} · Try {charAt} | Button | `screens.js` | VS-001 | In use |
| {mins} min this week | Button | `screens.js` | VS-001 | In use |
| {mins} min · goal met | Button | `screens.js` | VS-001 | In use |
| {mins} of {WEEK_TARGET} min · goal met | Button | `screens.js` | VS-001 | In use |
| All sessions | Button | `screens.js` | VS-006 | In use |
| Show all | Button | `screens.js` | VS-006 | In use |
| Sessions | Button | `screens.js` | VS-007 | In use |
| Song practice | Button | `screens.js` | VS-007 | In use |
| {sessBars} · {dayLabel} · Filled in at the end · {hm} · {chev} | Button | `screens.js` |  | In use |
| Add exercise | Button | `screens.js`, `ui.js` | VS-013, VS-074 | In use |
| History | Button | `screens.js` | VS-014 | In use |
| Summary | Button | `screens.js` | VS-014 | In use |
| Add a description | Button | `screens.js` | VS-014 | In use |
| Edit description | Button | `screens.js` | VS-014 | In use |
| {dayLabel} · Level {lv} · {chev} | Button | `screens.js` | VS-014 | In use |
| More | Button | `screens.js` |  | In use |
| {songCover} · {songTitle} · Change | Button | `screens.js` |  | In use |
| {songCover} · {songTitle} · Keep | Button | `screens.js` |  | In use |
| {nm} · new | Button | `screens.js` |  | In use |
| Record a take | Button | `screens.js` |  | In use |
| Stop · {mmss} of {mmss} | Button | `screens.js` |  | In use |
| ↻ Again | Button | `screens.js` |  | In use |
| {tile} · Suggested · {name} | Button | `screens.js` |  | In use |
| More exercises · · {find} | Button | `screens.js` |  | In use |
| {FLOW_STEPS} · Edit | Button | `screens.js` |  | In use |
| – · {FLOW_STEPS} · Edit | Button | `screens.js` |  | In use |
| Discard song practice | Button | `screens.js`, `ui.js` | VS-012, VS-110 | In use |
| Latest take | Button | `search.js` |  | In use |
| Open | Button | `search.js` |  | In use |
| Player | Button | `search.js` |  | In use |
| Clear | Button | `search.js`, `songs.js` |  | In use |
| Show all {rows} | Button | `search.js` |  | In use |
| Record through the speaker | Button | `session.js` |  | In use |
| Record with headphones | Button | `session.js` |  | In use |
| Reset all data | Button | `settings.js` |  | In use |
| Reset this month’s minutes | Button | `settings.js` |  | In use |
| Vocal Sessions · {APP_VERSION} · {RELEASE_DATE} | Button | `settings.js` |  | In use |
| {ico} · Changelog · {APP_VERSION} · {chev} | Button | `settings.js` |  | In use |
| {ico} · Marks guide · {chev} | Button | `settings.js` |  | In use |
| Backup history · {loadLog} · {chev} | Button | `settings.js` |  | In use |
| Check a backup · {chev} | Button | `settings.js` |  | In use |
| Export backup | Button | `settings.js` |  | In use |
| Import backup · {chev} | Button | `settings.js` |  | In use |
| Undo last restore · {chev} | Button | `settings.js` |  | In use |
| Where backups go · {chev} | Button | `settings.js` |  | In use |
| Delete the rescued copy | Button | `settings.js` |  | In use |
| Save the rescued copy | Button | `settings.js` |  | In use |
| Storage protection · {persistVal} · {chev} | Button | `settings.js` |  | In use |
| Let the river know my name | Button | `settings.js` |  | In use |
| {n} s | Button | `settings.js` |  | In use |
| Show screen IDs | Button | `settings.js` |  | In use |
| Reduce transparency | Button | `settings.js` |  | In use |
| Slow motion | Button | `settings.js` |  | In use |
| Timing | Button | `songpage.js` |  | In use |
| {mic} · Record | Button | `songpage.js` |  | In use |
| {mic} · Record {sec} | Button | `songpage.js` |  | In use |
| Marks guide · {chev} | Button | `songpage.js` |  | In use |
| Marks while playing · {CK_MPNAME}{updown} | Button | `songpage.js` |  | In use |
| New song | Button | `songs.js` | VS-008 | In use |
| {pin}Pin | Button | `songs.js` |  | In use |
| {pin}Unpin | Button | `songs.js` |  | In use |
| {trash}Delete | Button | `songs.js` |  | In use |
| All your songs | Button | `songs.js` |  | In use |
| + Cue | Button | `songs.js` |  | In use |
| Edit cue | Button | `songs.js` |  | In use |
| Unlink | Button | `songs.js` | VS-062 | In use |
| Move | Button | `songs.js` |  | In use |
| Remove | Button | `songs.js` |  | In use |
| {mic}Record | Button | `songs.js`, `takes.js` |  | In use |
| {pen}Marks | Button | `songs.js` |  | In use |
| Deselect all | Button | `songs.js` |  | In use |
| Select all | Button | `songs.js` |  | In use |
| Add lyrics | Button | `songs.js` |  | In use |
| {songTile} · Song practice · {chev} | Button | `songs.js` |  | In use |
| Relink | Button | `songs.js` | VS-060 | In use |
| Save cue | Button | `songs.js` | VS-061 | In use |
| Unpin | Button | `songs.js` | VS-063 | In use |
| Save | Button | `songs.js`, `takes.js`, `track.js`, `ui.js` | VS-064, VS-070, VS-075 | In use |
| Delete {list} songs | Button | `songs.js` | VS-065 | In use |
| Next | Button | `songs.js` |  | In use |
| Choose audio · MP3, M4A or WAV from Files | Button | `songs.js` |  | In use |
| {sheet}Choose sheet music · A PDF from Ultimate Guitar. It fills in the title, artist, notes and key | Button | `songs.js` |  | In use |
| Choose a different file | Button | `songs.js` |  | In use |
| Choose a different print | Button | `songs.js` |  | In use |
| Add the track too | Button | `songs.js` |  | In use |
| Add sheet music too | Button | `songs.js` |  | In use |
| Save song | Button | `songs.js` |  | In use |
| {link}Link | Button | `songs.js` |  | In use |
| {link}Linked | Button | `songs.js` |  | In use |
| Back | Button | `songs.js` |  | In use |
| Marks guide | Button | `songs.js` |  | In use |
| Keep | Button | `songs.js` |  | In use |
| Add | Button | `songs.js`, `ui.js` | VS-034 | In use |
| Start anywhere{shuffle} | Button | `songs.js` |  | In use |
| Delete{trash} | Button | `songs.js` |  | In use |
| Pin{pin} | Button | `songs.js` |  | In use |
| Rename{pen} | Button | `songs.js` |  | In use |
| Unpin{unpin} | Button | `songs.js` |  | In use |
| {trash}Delete ({n}) | Button | `songs.js` |  | In use |
| {unpin}Unpin | Button | `songs.js` |  | In use |
| {STAR}Star | Button | `takes.js` |  | In use |
| {STAR}Unstar | Button | `takes.js` |  | In use |
| +1 s | Button | `takes.js` |  | In use |
| How it went | Button | `takes.js` | VS-055 | In use |
| Post | Button | `takes.js` |  | In use |
| Share | Button | `takes.js` |  | In use |
| Use current time | Button | `takes.js` |  | In use |
| {STAR}Starred | Button | `takes.js` |  | In use |
| −1 s | Button | `takes.js` |  | In use |
| Rename | Button | `takes.js` | VS-055 | In use |
| Star | Button | `takes.js` | VS-055 | In use |
| Unstar | Button | `takes.js` | VS-055 | In use |
| All takes · {all} | Button | `takes.js` |  | In use |
| {mic}Record again | Button | `takes.js` |  | In use |
| {mic}Takes · {n} | Button | `takes.js` |  | In use |
| Recordings · {TAKES} take · {size} MB · {chev} | Button | `takes.js` |  | In use |
| Recordings · {TAKES} takes · {size} MB · {chev} | Button | `takes.js` |  | In use |
| Review old takes · {chev} | Button | `takes.js` |  | In use |
| End here | Button | `track.js` |  | In use |
| Start here | Button | `track.js` |  | In use |
| End {n} here | Button | `track.js` |  | In use |
| Marker at · {fmt1} | Button | `track.js` |  | In use |
| Practise in {label} | Button | `track.js` |  | In use |
| Set end | Button | `track.js` |  | In use |
| Set start | Button | `track.js` |  | In use |
| Use on the sheet | Button | `track.js` |  | In use |
| {MKI}Marker | Button | `track.js` |  | In use |
| {sound} · Backing sound | Button | `track.js` |  | In use |
| {TILE} · Track · {chev} | Button | `track.js` |  | In use |
| Practise in key · {chev} | Button | `track.js` |  | In use |
| Undo timing change | Button | `track.js` |  | In use |
| Keyboard shortcuts · {chev} | Button | `track.js` |  | In use |
| Allow faster than 1.2× | Button | `track.js` |  | In use |
| Clear all markers… | Button | `track.js` | VS-068 | In use |
| Remove track | Button | `track.js` |  | In use |
| Replace track… · {chev} | Button | `track.js` |  | In use |
| Allow | Button | `track.js` | VS-113 | In use |
| Make this a section start… · {chev} | Button | `track.js` | VS-068 | In use |
| Keep them | Button | `track.js` | VS-072 | In use |
| Trim to the new track | Button | `track.js` | VS-072 | In use |
| Import it | Button | `track.js` | VS-073 | In use |
| Record a take first | Button | `ui.js` |  | In use |
| Save song practice | Button | `ui.js` |  | In use |
| Continue | Button | `ui.js` | VS-032 | In use |
| I practised the whole time | Button | `ui.js` | VS-032 | In use |
| Clear notes | Button | `ui.js` | VS-033 | In use |
| Delete take | Button | `ui.js` | VS-048 | In use |
| Save or share | Button | `ui.js` | VS-048 | In use |
| Delete all recordings | Button | `ui.js` | VS-077 | In use |
| Delete everything | Button | `ui.js` | VS-082 | In use |
| Exclude recordings | Button | `ui.js` | VS-084 | In use |
| First time? Set up the folder · {chev} | Button | `ui.js` | VS-084 | In use |
| Save backup | Button | `ui.js` | VS-084 | In use |
| Ask again | Button | `ui.js` | VS-085 | In use |
| Back up now | Button | `ui.js` | VS-085 | In use |
| Discard session | Button | `ui.js` | VS-110 | In use |
| Delete session | Button | `ui.js` |  | In use |
| Filled in at the end | Button | `ui.js` |  | In use |
| Timed | Button | `ui.js` |  | In use |
| Save changes | Button | `ui.js` |  | In use |

## Screen reader labels

What VoiceOver reads for a part (aria-label).

| Words | Part | Files | Screen | Status |
|---|---|---|---|---|
| {line}. Tap to change | Label | `application.js` |  | In use |
| Section | Label | `application.js` |  | In use |
| Recording | Label | `application.js`, `ui.js` |  | In use |
| Compare | Label | `application.js` |  | In use |
| How to sing it | Label | `application.js` |  | In use |
| Pause {nm} | Label | `application.js`, `screens.js`, `takes.js` |  | In use |
| Play {nm} | Label | `application.js`, `key.js`, `screens.js`, `takes.js` |  | In use |
| Lines shown | Label | `application.js` |  | In use |
| Improvements added over time, by area | Label | `changelog.js` |  | In use |
| breathe | Label | `clock.js` |  | In use |
| breath | Label | `clock.js`, `marks.js` |  | In use |
| Start set | Label | `clock.js`, `track.js` | VS-011, VS-069 | In use |
| To-do marker | Label | `clock.js` | VS-011 | In use |
| {words}, estimated. Retime on the track | Label | `clock.js` | VS-011 | In use |
| {words}. Retime on the track | Label | `clock.js` | VS-011 | In use |
| Artist | Label | `clock.js` |  | In use |
| Edit | Label | `clock.js`, `songs.js` |  | In use |
| Song length | Label | `clock.js` |  | In use |
| Song controls | Label | `clock.js`, `songpage.js` |  | In use |
| Relink to the track | Label | `clock.js`, `songs.js` |  | In use |
| Song length {ckFmt} | Label | `clock.js` |  | In use |
| Song length {ckFmt}, linked to the track | Label | `clock.js` |  | In use |
| Song title | Label | `clock.js` |  | In use |
| Pin {l} | Label | `clock.js` |  | In use |
| Unpin {l} | Label | `clock.js` |  | In use |
| Minutes | Label | `clock.js`, `ui.js` |  | In use |
| Seconds | Label | `clock.js` |  | In use |
| Pause play-along | Label | `clock.js` |  | In use |
| Play along | Label | `clock.js` |  | In use |
| Add a marker here | Label | `clock.js` |  | In use |
| Move all lyrics 0.2 seconds earlier | Label | `clock.js` |  | In use |
| Move all lyrics 0.2 seconds later | Label | `clock.js` |  | In use |
| Mute the track | Label | `clock.js` |  | In use |
| Pause | Label | `clock.js`, `coach.js`, `melodyplay.js`, `sclock.js`, `takes.js`, `track.js`, `window.js` |  | In use |
| Play | Label | `clock.js`, `coach.js`, `key.js`, `melodyplay.js`, `patterns.js`, `track.js`, `window.js` |  | In use |
| Retime this line | Label | `clock.js` |  | In use |
| Unmute the track | Label | `clock.js` |  | In use |
| Back | Label | `clock.js`, `songs.js`, `track.js`, `ui.js` |  | In use |
| Coach video | Label | `coach.js` |  | In use |
| Back 10 seconds | Label | `coach.js` |  | In use |
| Forward 10 seconds | Label | `coach.js` |  | In use |
| Full screen | Label | `coach.js` |  | In use |
| Level | Label | `coach.js`, `screens.js` |  | In use |
| Loop this exercise | Label | `coach.js` |  | In use |
| Loop this level | Label | `coach.js` |  | In use |
| Position in the video | Label | `coach.js` |  | In use |
| Position in this exercise | Label | `coach.js` |  | In use |
| Speed {speedTxt}. Tap to change | Label | `coach.js` |  | In use |
| Close the coach video | Label | `coach.js` |  | In use |
| Coach video controls | Label | `coach.js` |  | In use |
| Open the player | Label | `coach.js` |  | In use |
| Level {l} | Label | `coach.js` |  | In use |
| Show the coach video | Label | `coach.js` |  | In use |
| Options | Label | `guide.js` |  | In use |
| Level {n} | Label | `helpers.js`, `screens.js` |  | In use |
| Skip | Label | `helpers.js` |  | In use |
| Note | Label | `helpers.js` |  | In use |
| Practise {nm} in {label} | Label | `key.js` |  | In use |
| Stop {nm} | Label | `key.js` |  | In use |
| Play {replace} | Label | `key.js`, `patterns.js` |  | In use |
| Stop | Label | `key.js`, `patterns.js` |  | In use |
| Stop {replace} | Label | `key.js` |  | In use |
| Home note | Label | `key.js` |  | In use |
| Major or minor | Label | `key.js` |  | In use |
| Guide level | Label | `lineup.js` |  | In use |
| Bar | Label | `lineup.js` |  | In use |
| Earlier bar | Label | `lineup.js` |  | In use |
| Later bar | Label | `lineup.js` |  | In use |
| Move this point, in milliseconds | Label | `lineup.js` |  | In use |
| Points | Label | `lineup.js` |  | In use |
| Where this point is on the track | Label | `lineup.js` |  | In use |
| Earlier by {abs} milliseconds | Label | `lineup.js` |  | In use |
| Later by {abs} milliseconds | Label | `lineup.js` |  | In use |
| chain | Label | `marks.js` |  | In use |
| {toLowerCase} breath | Label | `marks.js` |  | In use |
| carry | Label | `marks.js` |  | In use |
| note | Label | `marks.js` |  | In use |
| peak | Label | `marks.js` |  | In use |
| Octave | Label | `melody.js` |  | In use |
| Faster | Label | `melody.js`, `patterns.js` |  | In use |
| Slower | Label | `melody.js`, `patterns.js` |  | In use |
| Tempo | Label | `melody.js` |  | In use |
| The first sung line, {all} notes | Label | `melody.js` |  | In use |
| The song goes from {nameOf} to {nameOf} | Label | `melody.js` |  | In use |
| The song goes from {nameOf} to {nameOf}. Your voice, {nameOf} to {nameOf} | Label | `melody.js` |  | In use |
| Bar {barNum} | Label | `melodyplay.js` |  | In use |
| Bar {barNum}, to check | Label | `melodyplay.js` |  | In use |
| Bars a line | Label | `melodyplay.js` |  | In use |
| Fewer bars a line | Label | `melodyplay.js` |  | In use |
| More bars a line | Label | `melodyplay.js` |  | In use |
| Notes view | Label | `melodyplay.js` |  | In use |
| Give me my note | Label | `melodyplay.js` |  | In use |
| Loop | Label | `melodyplay.js`, `track.js` |  | In use |
| Sheet music guide | Label | `melodyplay.js` |  | In use |
| Your own words | Label | `onepage.js` |  | In use |
| {l} higher | Label | `patterns.js` |  | In use |
| {l} lower | Label | `patterns.js` |  | In use |
| Find your bridge | Label | `patterns.js` |  | In use |
| Your bridge, {zoneName}. Change it | Label | `patterns.js` |  | In use |
| Your voice range. Open Your voice | Label | `patterns.js` |  | In use |
| Pattern player | Label | `patterns.js` |  | In use |
| Pattern: {name}. Open Patterns | Label | `patterns.js` |  | In use |
| Sound: {soundOf} | Label | `patterns.js` |  | In use |
| Speed {spLabel}. Opens the speed slider | Label | `patterns.js` |  | In use |
| Start higher | Label | `patterns.js` |  | In use |
| Start lower | Label | `patterns.js` |  | In use |
| Stay on this key | Label | `patterns.js` |  | In use |
| Add {nm} to Favourites | Label | `patterns.js` |  | In use |
| Remove {nm} from Favourites | Label | `patterns.js` |  | In use |
| {n}, {nm}, chosen | Label | `patterns.js` |  | In use |
| {n}, {nm}, chosen, default | Label | `patterns.js` |  | In use |
| {n}, {nm}, default | Label | `patterns.js` |  | In use |
| Pattern groups | Label | `patterns.js` |  | In use |
| Favourites | Label | `patterns.js` |  | In use |
| Riffs and runs | Label | `patterns.js` |  | In use |
| Speed | Label | `patterns.js`, `track.js` |  | In use |
| Speed up each round | Label | `patterns.js` |  | In use |
| Voice type | Label | `patterns.js` |  | In use |
| Sound | Label | `patterns.js` |  | In use |
| This week, {mins} of your {WEEK_TARGET}-minute goal | Label | `saved.js` |  | In use |
| This week | Label | `saved.js`, `screens.js` | VS-001 | In use |
| {name}’s time in minutes | Label | `sclock.js` |  | In use |
| {name} took {t}. Tap to fix its time | Label | `sclock.js` |  | In use |
| Close | Label | `sclock.js`, `ui.js`, `window.js` |  | In use |
| Resume | Label | `sclock.js` |  | In use |
| Session clock | Label | `sclock.js` |  | In use |
| {fmtDate}, practised | Label | `screens.js` |  | In use |
| More | Label | `screens.js` | VS-001 | In use |
| Open practice calendar | Label | `screens.js` | VS-001 | In use |
| Suggested rotation, {name} | Label | `screens.js` | VS-001 | In use |
| This week, {mins} of your {WEEK_TARGET}-minute goal, {streak}-week streak. Open Progress | Label | `screens.js` | VS-001 | In use |
| This week, {mins} of your {WEEK_TARGET}-minute goal. Open Progress | Label | `screens.js` | VS-001 | In use |
| Nothing, {bucketName} | Label | `screens.js` |  | In use |
| Practice time by {unitOf} | Label | `screens.js` |  | In use |
| Earlier | Label | `screens.js` |  | In use |
| Later | Label | `screens.js` |  | In use |
| Show all sessions | Label | `screens.js` | VS-006 | In use |
| Range | Label | `screens.js` | VS-006 | In use |
| Show all song practice | Label | `screens.js` | VS-006 | In use |
| {dayLabel}, level {lv} | Label | `screens.js` | VS-014 | In use |
| Short, medium and full-range slides | Label | `screens.js` |  | In use |
| Notes for {name} | Label | `screens.js` |  | In use |
| Notes for {nm} | Label | `screens.js` |  | In use |
| Star {nm} | Label | `screens.js` |  | In use |
| Unstar {nm} | Label | `screens.js` |  | In use |
| {FLOW_STEPS}, not today. Tap to change | Label | `screens.js` |  | In use |
| {FLOW_STEPS}, {sum}. Tap to change | Label | `screens.js` |  | In use |
| Show | Label | `search.js` |  | In use |
| Remove {r} | Label | `search.js`, `songs.js` |  | In use |
| Clear search | Label | `search.js`, `songs.js` |  | In use |
| Search | Label | `search.js` |  | In use |
| Theme | Label | `settings.js` |  | In use |
| Vocal Sessions {APP_VERSION}, {RELEASE_DATE}. Open the changelog | Label | `settings.js` |  | In use |
| {mb} used: {shown} | Label | `settings.js` |  | In use |
| Peek length | Label | `settings.js` |  | In use |
| {n} second | Label | `settings.js` |  | In use |
| {n} seconds | Label | `settings.js` |  | In use |
| Reduce motion | Label | `settings.js` |  | In use |
| Stop Timing | Label | `songpage.js` |  | In use |
| Song controls, {n} mark to check | Label | `songpage.js` |  | In use |
| Song controls, {n} marks to check | Label | `songpage.js` |  | In use |
| Timing: {state} | Label | `songpage.js` |  | In use |
| Song | Label | `songpage.js` |  | In use |
| Search songs | Label | `songs.js` |  | In use |
| Sort: {SG_SORTS} | Label | `songs.js` |  | In use |
| {songTitle}, pinned | Label | `songs.js` |  | In use |
| Jump to a letter | Label | `songs.js` |  | In use |
| Show all songs | Label | `songs.js` |  | In use |
| Marks layer | Label | `songs.js` |  | In use |
| Peek at this line | Label | `songs.js` |  | In use |
| Suggested breath. Tap to add a breath mark | Label | `songs.js` |  | In use |
| {label} lyrics | Label | `songs.js` |  | In use |
| Undo | Label | `songs.js` |  | In use |
| Done | Label | `songs.js` |  | In use |
| Edit, {cc} mark to check | Label | `songs.js` |  | In use |
| Edit, {cc} marks to check | Label | `songs.js` |  | In use |
| New song | Label | `songs.js` |  | In use |
| Recall options | Label | `songs.js` |  | In use |
| Length {t}, linked to the track. Tap to unlink | Label | `songs.js` |  | In use |
| Length {t} | Label | `songs.js` |  | In use |
| How to add the song | Label | `songs.js` |  | In use |
| Save song | Label | `songs.js` |  | In use |
| Clear the selection | Label | `songs.js` |  | In use |
| Key for this song | Label | `songs.js` |  | In use |
| Marks for {words} | Label | `songs.js` |  | In use |
| Remove {name} | Label | `songs.js` |  | In use |
| Selected songs | Label | `songs.js` |  | In use |
| Hide more | Label | `songs.js` |  | In use |
| Hint level: {SG_HINTS}, {lv} of {SG_HINTS} | Label | `songs.js` |  | In use |
| Hints | Label | `songs.js` |  | In use |
| Show more | Label | `songs.js` |  | In use |
| Starred | Label | `takes.js` |  | In use |
| {cm} comments | Label | `takes.js` |  | In use |
| Add a comment at the playhead | Label | `takes.js` |  | In use |
| Back 5 seconds | Label | `takes.js` |  | In use |
| Clear | Label | `takes.js` |  | In use |
| Forward 5 seconds | Label | `takes.js` |  | In use |
| Star take | Label | `takes.js` |  | In use |
| Take name | Label | `takes.js` |  | In use |
| Take position | Label | `takes.js` |  | In use |
| Unstar take | Label | `takes.js` |  | In use |
| {nameOf}. Tap to rename | Label | `takes.js` |  | In use |
| Comment at {fmt} | Label | `takes.js` |  | In use |
| Delete take | Label | `takes.js` |  | In use |
| Pause take | Label | `takes.js` |  | In use |
| Play take | Label | `takes.js`, `ui.js` |  | In use |
| Takes, {n} | Label | `takes.js` |  | In use |
| Speed {spTxt}, the track plays at {spTxt}. Opens the speed slider | Label | `track.js` |  | In use |
| Speed {spTxt}. Opens the speed slider | Label | `track.js` |  | In use |
| Deselect the line | Label | `track.js` |  | In use |
| Pause {songTitle} | Label | `track.js` |  | In use |
| Play {songTitle} | Label | `track.js` |  | In use |
| Pause song | Label | `track.js` |  | In use |
| Play song | Label | `track.js` |  | In use |
| Loop marker {n} | Label | `track.js` |  | In use |
| Marker {n}, {lab}, {name}. Tap to jump there, hold for more | Label | `track.js` |  | In use |
| Marker {n}, {lab}. Tap to jump there, hold for more | Label | `track.js` |  | In use |
| Track position | Label | `track.js` |  | In use |
| {fmt} to {fmt}. Move the playhead here | Label | `track.js` |  | In use |
| {words}, at {fmt} | Label | `track.js` |  | In use |
| Marker {n}, {lab}. Tap to play and loop it, hold for more | Label | `track.js` |  | In use |
| Marker {n}, {name}, {lab}. Tap to play and loop it, hold for more | Label | `track.js` |  | In use |
| Marker {n}, {name}, {lab}. Tap to play, hold for more | Label | `track.js` |  | In use |
| Add a marker at the playhead | Label | `track.js` |  | In use |
| View | Label | `track.js` |  | In use |
| Zoom | Label | `track.js` |  | In use |
| Add marker at the playhead | Label | `track.js` |  | In use |
| Song player menu | Label | `track.js` |  | In use |
| Markers | Label | `track.js` |  | In use |
| Next marker | Label | `track.js` |  | In use |
| Replay this marker | Label | `track.js` |  | In use |
| Back to the loop start | Label | `track.js` |  | In use |
| Track player | Label | `track.js` |  | In use |
| Jog wheel | Label | `track.js` |  | In use |
| Take options | Label | `ui.js` |  | In use |
| Back to Settings | Label | `ui.js` |  | In use |
| Open coach video | Label | `ui.js` |  | In use |
| Not started. The clock starts with your first take | Label | `ui.js` |  | In use |
| Session time. Tap for the clock | Label | `ui.js` |  | In use |
| Settings | Label | `ui.js` |  | In use |
| Back to Today | Label | `ui.js` |  | In use |
| Tabs | Label | `ui.js` |  | In use |
| Stop recording | Label | `ui.js` |  | In use |
| How did it go? | Label | `ui.js` | VS-031 | In use |
| Save | Label | `ui.js` | VS-031 | In use |
| Skip and save | Label | `ui.js` | VS-031 | In use |
| Minutes practised | Label | `ui.js` | VS-032 | In use |
| Next month | Label | `ui.js` | VS-038 | In use |
| Previous month | Label | `ui.js` | VS-038 | In use |
| Total time | Label | `ui.js` |  | In use |
| Date | Label | `ui.js` |  | In use |
| Foundation minutes | Label | `ui.js` |  | In use |
| How it was tracked | Label | `ui.js` |  | In use |
| Rotation minutes | Label | `ui.js` |  | In use |

## Fixed word lists

The quick words in js/content.js.

| Words | Part | Files | Screen | Status |
|---|---|---|---|---|
| Free · Warm · In control · Clear tone · Good placement · Bit tight · Breath ran short · Strained · Cracked on passaggio · Voice tired | HOW_WORDS | `content.js` |  | In use |
| Nailed it · Good tone · Better than last time · Flat on the high note · Breathy · Rushed the run · Cracked | TAKE_WORDS | `content.js` |  | In use |
| Smooth glide · Gaps in the middle · Light and easy · Pushed at the top | EX_WORDS › slides | `content.js` |  | In use |
| Buzz in the mask · Sound fell back · Relaxed lips · Felt forward | EX_WORDS › humming | `content.js` |  | In use |
| Even trill · Lips kept stopping · Jaw relaxed · Same effort top to bottom | EX_WORDS › lip | `content.js` |  | In use |
| Steady bubbles · Air kept stopping · Soothing · Easy climb | EX_WORDS › straw | `content.js` |  | In use |
| Light and free · Too breathy · Jaw stayed loose · Wobbly | EX_WORDS › falsetto | `content.js` |  | In use |
| No bump · Clunk into chest · Smooth way down · Lost volume | EX_WORDS › upperlower | `content.js` |  | In use |
| Jaw open · Through the passaggio · Got heavy · Forward ng | EX_WORDS › rung | `content.js` |  | In use |
| Found the mix · Thinned out nicely · Squeak kept dropping · Effortless top notes | EX_WORDS › hinge | `content.js` |  | In use |
| Good blend · Too squeaky · Too heavy · Felt like real singing | EX_WORDS › half | `content.js` |  | In use |
| Tall vowel · Spread on high notes · Warm tone · Freer throat | EX_WORDS › vertical | `content.js` |  | In use |
| Low notes clear · Forward placement · Too nasal · Easy into the mix | EX_WORDS › nasal | `content.js` |  | In use |
| Clean runs · Pitch slipped · Ready to speed up · Tripped on the run | EX_WORDS › flex | `content.js` |  | In use |
| Felt good · Tight today · Clear tone · Needed more warm-up | EX_WORDS_DEFAULT | `content.js` |  | In use |
| Cracked going up · Gaps in the middle | EX_WHY › slides | `content.js` |  | In use |
| Lost the buzz · Lips felt tense | EX_WHY › humming | `content.js` |  | In use |
| Lips kept stopping · Ran out of air | EX_WHY › lip | `content.js` |  | In use |
| Air kept stopping · Too much pressure | EX_WHY › straw | `content.js` |  | In use |
| Too breathy · Wobbly | EX_WHY › falsetto | `content.js` |  | In use |
| Clunk into chest · Lost volume | EX_WHY › upperlower | `content.js` |  | In use |
| Got heavy · Jaw kept closing | EX_WHY › rung | `content.js` |  | In use |
| Squeak kept dropping · Throat felt tight | EX_WHY › hinge | `content.js` |  | In use |
| Too squeaky · Too heavy | EX_WHY › half | `content.js` |  | In use |
| Spread on high notes · Jaw felt tight | EX_WHY › vertical | `content.js` |  | In use |
| Too nasal · Low notes fuzzy | EX_WHY › nasal | `content.js` |  | In use |
| Pitch slipped · Tripped on the run | EX_WHY › flex | `content.js` |  | In use |
| Cracked at the top · Ran out of air | EX_WHY_DEFAULT | `content.js` |  | In use |
| Still warming up · Voice felt tired · Short on time · Kept it easy today | EX_WHY_ALL | `content.js` |  | In use |

## Couldn't read

Text the code builds entirely from a value, so the scan can't say what it is. Each is listed with what the code passes; the words are wherever that value is made.

| Call | Passes | File | Screen |
|---|---|---|---|
| `toast` | `msg` | `backup.js` |  |
| `toast` | `text` | `clock.js` |  |
| `toastBtn` | `text` | `clock.js` |  |
| `toast` | `ERR.broken` | `melody.js` |  |
| `toast` | `ERR.notpdf` | `melody.js` |  |
| `toast` | `errText(m.code, m.info \|\| {})` | `melody.js` |  |
| `toast` | `needText()` | `onepage.js` |  |
| `toast` | `MIC_FAIL[why] \|\| MIC_FAIL.none` | `patterns.js` |  |
| `toastBtn` | `what` | `sclock.js` |  |
| `toast` | `PAT.micFail(e)` | `session.js` |  |
| `toast` | `THEME_WAIT[themeWait()]` | `settings.js` |  |
| `toast` | `TRK_BAD` | `track.js` |  |
| `toast` | `msg` | `track.js` |  |

Screens: VS-001 · Today, VS-006 · Progress, VS-007 · All sessions, VS-008 · Songs, VS-011 · Check timing, VS-012 · Song practice, VS-013 · Exercises, VS-014 · Exercise page, VS-027 · Changelog, VS-031 · How did it go?, VS-032 · How long did you practise?, VS-033 · Exercise notes, VS-034 · Your own words, VS-037 · Discard session, VS-038 · Calendar, VS-041 · Delete session, VS-043 · Delete song practice, VS-045 · Add song, VS-046 · Delete song, VS-048 · Take notes, VS-049 · Delete take, VS-055 · Take menu, VS-056 · Delete this take, VS-059 · Unlink from track, VS-060 · Relink to track, VS-061 · Expressive cue, VS-062 · Unlink this section, VS-063 · Unpin a song first, VS-064 · Rename song, VS-065 · Delete song (from its page), VS-067 · Remove the track, VS-068 · Marker menu, VS-069 · Section start, VS-070 · Rename marker, VS-071 · Clear all markers, VS-072 · The new track is shorter, VS-073 · This file is large, VS-074 · Add exercise, VS-075 · Exercise description, VS-076 · Delete exercise, VS-077 · Recordings (storage), VS-078 · Delete all recordings, VS-079 · Remove the coach video, VS-080 · Delete the rescued copy, VS-081 · Reset this month, VS-082 · Reset all data, VS-084 · Backup ready, VS-085 · Storage protection, VS-100 · Sheet music read, VS-101 · Already on another song, VS-102 · A different song?, VS-103 · Replace the sheet music?, VS-104 · Big or long PDF, VS-105 · Remove the prints?, VS-107 · Delete sheet music with no song?, VS-110 · Session options, VS-111 · Day, VS-113 · Allow faster than 1.2×?
