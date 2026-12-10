# Reference sheets · Vocal Sessions

One place for the app's reference sheets. Each is written from the code where it can be; a hand-kept one carries a "Last checked" date.

| Sheet | What it lists | Built by | Status |
|---|---|---|---|
| [Element sheet](elements.md) | Every named part: its name, where, how it's found, its parts kit part, how it presses, its corner and motion, why an app's own part isn't a kit part, its status (values since 3.69, Q55); and how each kind of button presses (since 3.67, Q53) | `tools/reference/elements.py`, from `js/register.js`, `js/gestures.js` and the app itself (headless, the tests' sample data) | In use (since 3.61, Q48) |
| [Saved data](saved-data.md) | Every key, store and setting the app saves: where, what it holds, since when, whether backups carry it, its status; the fields of `D.prefs` and `vocalSongPrefs` (moved here from MAINTAINING in 3.74, Q60) | Hand-kept, with a "Last checked" date; `test_screens.py` › `saved_data` checks every storage key in the code is on it | In use (since 3.74, Q60) |
| [Wording sheet](wording.md) | Every piece of text the app shows: toasts, alerts and action sheets, empty states, button labels, screen reader labels and the fixed word lists, with their files and screens; text built from values shows its slot (`Deleted {name}`), and what can't be read is listed | `tools/reference/wording.py`, from `js/` (no browser, about a second) | In use (since 3.74, Q60) |

Statuses everywhere: In use · Phasing out · Retired. Nothing is deleted; retired rows stay, folded away.

**The page:** [index.html](index.html) shows all three sheets on one page, in the app's look (light and dark): tabs for Elements, Saved data and Wording, one search across all three, filters by screen and kind, and Retired rows hidden until **Show retired** is on. A kit part links to its entry in the Parts gallery. Open it from the repo's Pages address, `…/Vocal-Sessions/reference/`; the app doesn't link to it. Built by `tools/reference/page.py` from the three sheets (into `index.html` and `sheets.js`), so run it after any sheet changes (since 3.74, Q60).

**After a change:** run the sheet's own script (`elements.py` or `wording.py`), or edit `saved-data.md` by hand, then `python3 tools/reference/page.py`. `tests/test_screens.py` fails when any of them is out of date.
