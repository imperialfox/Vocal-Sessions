/* Vocal Sessions · config.js
   App settings and fixed design: limits, focus areas and their colours, and the exercise icons.
   The practice content you might want to change (exercises, write-ups, words, goals, video timings) is in content.js.
   Plain script (not a module): files share one global scope and load in the order listed in index.html. */

/* ===== Config ===== */
const REPO = 'https://github.com/imperialfox/Vocal-Sessions',
  APP_URL = 'https://imperialfox.github.io/Vocal-Sessions/';
const UPDATE_DAY = '14 Oct'; // counts saved before this date have no dates
const OLD_ROT_IDS = ['falsetto', 'upperlower', 'rung', 'hinge', 'half', 'vertical', 'nasal', 'flex'];
const FOCI = ['cord-closure', 'register', 'resonance', 'agility', 'blend'];
const LONG_MINS = 90; // ask "how long did you actually practise?" past this
const MAX_TAKE = 120; // 3.20: every take is kept (the keep-last-3 rule is gone)
const VID_DEFAULT = 420,
  QUICK_STEP = 120; // own exercises ≈ 7 min; a step under 2 min means the form was filled in at the end
const FLOW = { found: 1, rot: 1, app: 1, song: 1 };
const isFlow = (v) => !!FLOW[v];
/* Q37 the song ladder: a section sung four ways, in this order (application.js). A ladder take keeps its rung's id in
   ext.rung, so never rename an id. lyr is the lyric view: faint words, the vowel letters picked out, or the words */
const RUNGS = [
  {
    id: 'trill',
    name: 'Lip trill',
    short: 'Trill',
    col: 'var(--sys-indigo)',
    lyr: 'faint',
    how: 'Sing the section on a lip trill. Keep it easy and let your lips do the work.',
  },
  {
    id: 'hum',
    name: 'Hum',
    short: 'Hum',
    col: 'var(--sys-teal)',
    lyr: 'faint',
    how: 'Now hum it on “ng”, lips lightly closed. Feel the buzz at the front of your face.',
  },
  {
    id: 'vowels',
    name: 'Vowels only',
    short: 'Vowels',
    col: 'var(--sys-orange)',
    lyr: 'vowels',
    how: 'Sing just the vowels of the words, joined up. Keep the trill’s easy feeling.',
  },
  {
    id: 'words',
    name: 'Words',
    short: 'Words',
    col: 'var(--sys-pink)',
    lyr: 'words',
    how: 'Now the real words. Hold on to what the trill felt like.',
  },
];
const rungOf = (id) => RUNGS.find((r) => r.id === id) || null;
// a take's rung, if it's a ladder take (an id this version doesn't know is an ordinary take)
const takeRung = (t) => (t && t.ext && typeof t.ext.rung === 'string' ? rungOf(t.ext.rung) : null);

/* One glyph per exercise (Q83), a 24 pt drawing of what you do in it. Its colour is its focus area's (focusCls, screens.js).
   Besides lines, three parts: .gldot solid, .glsoft a soft white fill, .glline a soft white line (app.css) */
const GL = (p) => '<svg viewBox="0 0 24 24" aria-hidden="true">' + p + '</svg>';
const GLYPH = {
  slides: GL(
    '<path class="glsoft" d="M2.8 20c4.6 0 4.6-14.2 9.2-14.2S16.6 20 21.2 20z"/><path d="M2.8 20c4.6 0 4.6-14.2 9.2-14.2s4.6 14.2 9.2 14.2"/><circle class="gldot" cx="7.4" cy="12.9" r="2.9"/>'
  ),
  humming: GL(
    '<path class="glsoft" d="M2.5 15c2.8-3 5.2-4.3 7-4.3 1.1 0 1.6.7 2.5.7s1.4-.7 2.5-.7c1.8 0 4.2 1.3 7 4.3-2.4 3.7-5.7 5.5-9.5 5.5S4.9 18.7 2.5 15z"/><path d="M2.5 15c2.8-3 5.2-4.3 7-4.3 1.1 0 1.6.7 2.5.7s1.4-.7 2.5-.7c1.8 0 4.2 1.3 7 4.3-2.4 3.7-5.7 5.5-9.5 5.5S4.9 18.7 2.5 15z"/><path d="M6.8 15.2c1.8.5 3.5.7 5.2.7s3.4-.2 5.2-.7"/><path d="M5.5 5.3q1.625-3.6 3.25 0t3.25 0 3.25 0 3.25 0"/>'
  ),
  lip: GL(
    '<path class="glsoft" d="M2.5 16.2c1.7-2.5 3.3-3.7 4.7-3.7.8 0 1.2.5 1.8.5s1-.5 1.8-.5c1.4 0 3 1.2 4.7 3.7-1.7 3.1-3.9 4.6-6.5 4.6s-4.8-1.5-6.5-4.6z"/><path d="M2.5 16.2c1.7-2.5 3.3-3.7 4.7-3.7.8 0 1.2.5 1.8.5s1-.5 1.8-.5c1.4 0 3 1.2 4.7 3.7-1.7 3.1-3.9 4.6-6.5 4.6s-4.8-1.5-6.5-4.6z"/><path d="M6.6 16.6h4.8"/><circle class="glsoft" cx="17" cy="7" r="4"/><circle cx="17" cy="7" r="4"/><circle class="gldot" cx="9" cy="6.5" r="1.7"/><circle class="gldot" cx="20" cy="15" r="1.4"/>'
  ),
  falsetto: GL(
    '<path class="glsoft" d="M20.8 3.2C13.5 2.6 6.5 7 6 17.9c4.3.2 7.5-.8 9.7-2.9l-1.4-1.7 3.7-.6c2.3-2.5 3.1-5.7 2.8-9.5z"/><path d="M20.8 3.2C13.5 2.6 6.5 7 6 17.9c4.3.2 7.5-.8 9.7-2.9l-1.4-1.7 3.7-.6c2.3-2.5 3.1-5.7 2.8-9.5z"/><path d="M2.8 21.2 14.5 9.5"/>'
  ),
  upperlower: GL(
    '<path class="glsoft" d="M5 5h3.5c7 0 3 14 9.5 14H5z"/><path d="M5 5h3.5c7 0 3 14 9.5 14h2.5"/><path d="m17.7 15.7 3.3 3.3-3.3 3.3"/><circle class="gldot" cx="5" cy="5" r="2.9"/>'
  ),
  straw: GL(
    '<path class="glsoft" d="M5.2 12h13.6l-.9 8.2a1.6 1.6 0 0 1-1.6 1.4H7.7a1.6 1.6 0 0 1-1.6-1.4z"/><path d="M4.7 8h14.6l-1.4 12.2a1.6 1.6 0 0 1-1.6 1.4H7.7a1.6 1.6 0 0 1-1.6-1.4z"/><path d="M19.5 2.5h-3.7L11.2 16.5"/><circle class="gldot" cx="15.3" cy="17.7" r="1.2"/><circle class="gldot" cx="15.8" cy="13" r="1.2"/>'
  ),
  rung: GL(
    '<path class="glsoft" d="M5 6.5h14v11H5z"/><path d="M5 2.5v19M19 2.5v19M5 6.5h14M5 12h14M5 17.5h14"/><circle class="gldot" cx="12" cy="12" r="3"/>'
  ),
  hinge: GL(
    '<path class="glsoft" d="M4.5 21V3.5l9 2.7V21z"/><path d="M4.5 21V3.5l9 2.7V21M2.5 21h13.5"/><circle class="gldot" cx="10.3" cy="13.7" r="1.3"/><path d="m17.3 9.2 2.6-2.2M17.8 13h3.7M17.3 16.8l2.6 2.2"/>'
  ),
  half: GL(
    '<path class="glsoft" d="M11 13c1.8 7 3.7 6 5-1s3.2-7 5 0z"/><path d="M2.5 13 3.9 6.5 6.2 17.5 8.5 6.5 11 13"/><path d="M11 13c1.8 7 3.7 6 5-1s3.2-7 5 0"/>'
  ),
  vertical: GL(
    '<ellipse class="glsoft" cx="12" cy="12" rx="8.5" ry="9.7"/><ellipse cx="12" cy="12" rx="8.5" ry="9.7"/><circle class="gldot" cx="8.7" cy="8" r="1.3"/><circle class="gldot" cx="15.3" cy="8" r="1.3"/><ellipse class="gldot" cx="12" cy="14.7" rx="2.4" ry="4"/>'
  ),
  nasal: GL(
    '<path class="glsoft" d="M7 2.5c.3 4.3 2.2 6.9 5.1 10 1.7 1.9.7 4.5-1.7 4.5H8.2c-1.2 0-1.7.7-1.7 1.8v2.7z"/><path d="M7 2.5c.3 4.3 2.2 6.9 5.1 10 1.7 1.9.7 4.5-1.7 4.5H8.2c-1.2 0-1.7.7-1.7 1.8v2.7"/><path d="M16.2 10.7c1.5 2 1.5 4.6 0 6.6M19.3 8c2.9 3.6 2.9 8.4 0 12"/>'
  ),
  flex: GL(
    '<path class="glline" d="M3.9 18.2 7.7 11.7 12 5l4.3 4.7 3.8 6"/><circle class="gldot" cx="3.9" cy="18.2" r="2.1"/><circle class="gldot" cx="7.7" cy="11.7" r="2.1"/><circle class="gldot" cx="12" cy="5" r="2.1"/><circle class="gldot" cx="16.3" cy="9.7" r="2.1"/><circle class="gldot" cx="20.1" cy="15.7" r="2.1"/>'
  ),
  custom: GL(
    '<path class="glsoft" d="m4.5 11.7 9.2-9.2 4.3 4.3-9.2 9.2-5.3 1z"/><path d="m4.5 11.7 9.2-9.2 4.3 4.3-9.2 9.2-5.3 1zM11.2 5l4.3 4.3"/><path d="M4 21q1.6-2.6 3.2 0t3.2 0 3.2 0 3.2 0 3.2 0"/>'
  ),
};
const exGlyph = (e) => GLYPH[e.id] || GLYPH.custom;
const tile = (e, big) =>
  '<span class="tile ' + focusCls(e) + (big ? ' big' : '') + '">' + exGlyph(e) + '</span>';
