/* Vocal Sessions · songs.js
   Songs: the list, pasting lyrics, the lyrics screen with marks and cues, editing, search and pinned songs.
   Plain script (not a module): files share one global scope and load in the order listed in index.html. */

/* ===== Songs: constants and icons ===== */
const SG_LABELS = [
  'Intro',
  'Verse',
  'Pre-chorus',
  'Chorus',
  'Post-chorus',
  'Bridge',
  'Hook',
  'Interlude',
  'Tag',
  'Outro',
];
const MAXPIN = 3;
// Q78 az and artist group the list by letter, with the A to Z strip beside a long one
const SG_SORTS = { recent: 'Recently practised', added: 'Recently added', az: 'By title', artist: 'By artist' };
const SG_BR =
  '<svg viewBox="0 0 10 17" aria-hidden="true"><circle cx="5" cy="5" r="4.2"/><path d="M9 6C9 11 6.6 14.6 2.4 16.4" stroke="currentColor" stroke-width="2.6" fill="none" stroke-linecap="round"/></svg>';
const SGI = {
  music:
    '<svg class="i" viewBox="0 0 24 24"><path d="M9 18V5.5l11-2.5v12.5"/><circle cx="6" cy="18" r="3"/><circle cx="17" cy="15.5" r="3"/></svg>',
  search: '<svg class="i" viewBox="0 0 24 24"><circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5L20 20"/></svg>',
  pin: '<svg class="i" viewBox="0 0 24 24" style="fill:currentColor;stroke:none"><path d="M15.2 3.3a1 1 0 011.4 0l4.1 4.1a1 1 0 010 1.4l-1.2 1.2a1 1 0 01-1.1.2l-.6-.2-3.3 3.3.3 2.6a1 1 0 01-.3.8l-1 1a1 1 0 01-1.4 0l-3-3-4.2 4.2a1 1 0 01-1.4-1.4l4.2-4.2-3-3a1 1 0 010-1.4l1-1a1 1 0 01.8-.3l2.6.3 3.3-3.3-.2-.6a1 1 0 01.2-1.1z"/></svg>',
  unpin:
    '<svg class="i" viewBox="0 0 24 24"><path d="M15.5 4l4.5 4.5-1.6 1.2-3.6 3.6.3 2.9-1.4 1.4-7.4-7.4 1.4-1.4 2.9.3 3.6-3.6z"/><path d="M8.5 15.5L4 20M3 3l18 18"/></svg>',
  clock: '<svg class="i" viewBox="0 0 24 24"><circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 2"/></svg>',
  xc: '<svg class="i" viewBox="0 0 24 24" style="fill:currentColor;stroke:none"><path d="M12 2.5a9.5 9.5 0 110 19 9.5 9.5 0 010-19zm-3.3 5L7.5 8.7 10.8 12l-3.3 3.3 1.2 1.2 3.3-3.3 3.3 3.3 1.2-1.2-3.3-3.3 3.3-3.3-1.2-1.2-3.3 3.3z"/></svg>',
  link: '<svg class="i" viewBox="0 0 24 24"><path d="M10 14a4 4 0 005.66 0l3-3a4 4 0 00-5.66-5.66l-1 1"/><path d="M14 10a4 4 0 00-5.66 0l-3 3a4 4 0 005.66 5.66l1-1"/></svg>',
  note: '<svg class="i" viewBox="0 0 24 24"><path d="M5 5h14v10h-7l-4 4v-4H5z"/></svg>',
  undo: '<svg class="i" viewBox="0 0 24 24"><path d="M9 7L4 12l5 5"/><path d="M4 12h10a6 6 0 010 12"/></svg>',
  grip: '<svg class="i" viewBox="0 0 24 24"><path d="M5 8h14M5 12h14M5 16h14"/></svg>',
  down: '<svg class="i" viewBox="0 0 24 24"><path d="M6 9l6 6 6-6"/></svg>',
  wave: '<svg class="i" viewBox="0 0 24 24"><path d="M5 10v4M9 6v12M13 8v8M17 4v16M21 10v4"/></svg>',
  // Q42 sheet music: a staff with a note
  sheet:
    '<svg class="i" viewBox="0 0 24 24"><path d="M3 7h18M3 11h18M3 15h18"/><circle cx="10" cy="15" r="2.2"/><path d="M12.2 15V5.5l4 1"/></svg>',
  // 3.19 New song from track: a short waveform with a plus
  trackNew:
    '<svg class="i" viewBox="0 0 24 24"><path d="M3 12h1M6.5 9v6M10 6v12M13.5 10v4"/><path d="M19 8v8M15 12h8"/></svg>',
  pen: '<svg class="i" viewBox="0 0 24 24"><path d="M4 20h4L19 9l-4-4L4 16z"/><path d="M13.5 6.5l4 4"/></svg>',
  check: '<svg class="i" viewBox="0 0 24 24"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>',
  trash:
    '<svg class="i" viewBox="0 0 24 24"><path d="M4 7h16M10 11v6M14 11v6M6 7l1 12a2 2 0 002 2h6a2 2 0 002-2l1-12M9 7V4h6v3"/></svg>',
  x: '<svg class="i" viewBox="0 0 24 24"><path d="M6 6l12 12M18 6L6 18"/></svg>',
  mic: '<svg class="i" viewBox="0 0 24 24"><rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5.5 11a6.5 6.5 0 0013 0M12 17.5V21"/></svg>',
  eye: '<svg class="i" viewBox="0 0 24 24"><path d="M2.5 12S6 5.5 12 5.5 21.5 12 21.5 12 18 18.5 12 18.5 2.5 12 2.5 12z"/><circle cx="12" cy="12" r="3"/></svg>',
  eyeOff:
    '<svg class="i" viewBox="0 0 24 24"><path d="M10.6 5.6A10 10 0 0112 5.5c6 0 9.5 6.5 9.5 6.5a17 17 0 01-2.6 3.4M6.6 6.6C3.9 8.3 2.5 12 2.5 12S6 18.5 12 18.5c1.9 0 3.6-.6 5-1.5M9.9 9.9a3 3 0 004.2 4.2M3 3l18 18"/></svg>',
  updown: '<svg class="i" viewBox="0 0 12 18"><path d="M2.5 6.5L6 3l3.5 3.5M2.5 11.5L6 15l3.5-3.5"/></svg>',
  more: '<svg class="i" viewBox="0 0 24 24" style="fill:currentColor;stroke:none"><circle cx="6" cy="12" r="1.8"/><circle cx="12" cy="12" r="1.8"/><circle cx="18" cy="12" r="1.8"/></svg>',
  shuffle:
    '<svg class="i" viewBox="0 0 24 24"><path d="M3 7h3.5c4.5 0 6.5 10 11 10H21M3 17h3.5c1.8 0 3-1.6 4.1-3.6M14.4 9.6C15.5 7.6 16.7 7 18 7h3M18 4l3 3-3 3M18 14l3 3-3 3"/></svg>',
};
// Recall: how much of the lyrics to hide. Letters turn into grey lines in place, so the layout never moves
const SG_HINTS = ['Full lyrics', 'Word shapes', 'First words', 'Cues only', 'Blank'];
const PEEKS = [1, 2, 3, 5]; // Settings › Recall › Peek length, in seconds
const peekSecs = () => (PEEKS.includes(+(D.prefs || {}).peek) ? +D.prefs.peek : 2);
const HOLD_MS = 350; // holding a line this long keeps it showing until you let go
// moments on screen that don't need saving: the selected word, undo steps, open menus, a drag in progress
const SG = {
  word: null,
  undo: [],
  pend: null,
  ctx: null,
  sortMenu: false,
  drag: null,
  pulse: null,
  told: false,
  sw: null,
  swOpen: null,
  noSync: false,
  rMenu: false,
  hMenu: false,
};

/* ===== Songs: small helpers ===== */
const sgId = (p) => p + Date.now().toString(36) + Math.random().toString(36).slice(2, 6);
const songById = (id) => (id ? D.songs.find((s) => s.id === id) : null);
const hasLyrics = (s) => !!(s && s.sections && Array.isArray(s.order) && s.order.length);
const sgNorm = (w) => (w || '').toLowerCase().replace(/[^\p{L}\p{N}']/gu, '');
const toLines = (t) =>
  String(t || '')
    .split('\n')
    .map((l) => l.trim())
    .filter(Boolean)
    .map((l) => l.split(/\s+/));
const uses = (sg, sid) => sg.order.filter((x) => x.sid === sid).length;
const occIdx = (sg, o) => sg.order.findIndex((x) => x.o === o);
function occLabel(sg, idx) {
  const lab = sg.sections[sg.order[idx].sid].label;
  const all = sg.order.filter((x) => sg.sections[x.sid].label === lab);
  if (all.length < 2) return lab;
  return lab + ' ' + sg.order.slice(0, idx + 1).filter((x) => sg.sections[x.sid].label === lab).length;
}
function checkCount(sg) {
  if (!hasLyrics(sg)) return 0;
  let n = 0;
  for (const k in sg.sections) n += MARKS.checks(sg.sections[k]); // Q03: marks.js
  return n;
}
const takesOf = (id) => TAKES.filter((t) => t.songId === id).length;
// takes recorded from one place in a song (an entry in its order), oldest first
const takesAt = (id, o) => TAKES.filter((t) => t.songId === id && t.o === o);
// a section of this song is being recorded: the screen is locked to it
const recHere = (sg) => !!(rec && rec.o && !rec.app && sg && rec.songId === sg.id); // Q20: not Application's takes
// Recall is on for the song on screen (not while editing)
const recallOn = () => U.sMode === 'recall' && !U.sEdit && hasLyrics(songShown());
const hintLv = () => (recallOn() ? U.sHint || 0 : 0);
// hide letters without moving them: 'shape' keeps each word's first letter, 'all' hides every letter
function maskText(t, mode) {
  let out = '',
    run = '',
    seen = false;
  const flush = () => {
    if (run) out += '<span class="hx" aria-hidden="true">' + esc(run) + '</span>';
    run = '';
  };
  for (const c of String(t)) {
    const letter = /[\p{L}\p{N}]/u.test(c);
    if (letter && (mode === 'all' || seen)) run += c;
    else {
      flush();
      out += esc(c);
    }
    if (letter) seen = true;
  }
  flush();
  return out;
}
const nTakes = (n) => n + ' take' + (n === 1 ? '' : 's');
function takeWhen(t) {
  const r = sgRel(t);
  return r.startsWith('on ') ? r.slice(3) : r.charAt(0).toUpperCase() + r.slice(1);
}
// practised means a take was recorded: in song practice now, and from a song's sections later
function lastPractised(s, map) {
  const t = map ? map[s.id] || 0 : TAKES.reduce((a, k) => (k.songId === s.id && k.created > a ? k.created : a), 0);
  return Math.max(t, +s.practised || 0) || null;
}
function practisedMap() {
  const m = {};
  TAKES.forEach((t) => {
    if (t.songId && t.created > (m[t.songId] || 0)) m[t.songId] = t.created;
  });
  return m;
}
function sgRel(t) {
  const d0 = startOfDay(new Date()),
    diff = Math.round((d0 - startOfDay(new Date(t))) / 864e5);
  if (diff <= 0) return 'today';
  if (diff === 1) return 'yesterday';
  if (diff < 7) return diff + ' days ago';
  return 'on ' + shortDate(t);
}
const practisedText = (t) => 'Practised ' + sgRel(t);
// capitalise each all-lowercase word; words that already have a capital (OPM, iPhone) are left alone
const titleCase = (t) =>
  String(t || '')
    .trim()
    .replace(/\s+/g, ' ')
    .split(' ')
    .map((w) => (w && w === w.toLowerCase() ? w.replace(/^(\P{L}*)(\p{L})/u, (m, a, b) => a + b.toUpperCase()) : w))
    .join(' ');
const songTitle = (s) => (s && s.name && s.name.trim()) || 'Untitled song';
/* ===== Songs: checking saved songs =====
   Each song is checked on its own, so one damaged song can't affect the others. Fields this version doesn't know
   about are kept, so a backup from a newer version loses nothing. If a song's lyrics are damaged but its original
   paste is there, the lyrics are rebuilt from the paste. */
function cleanSong(x) {
  if (
    !x ||
    typeof x !== 'object' ||
    Array.isArray(x) ||
    !x.id ||
    typeof x.id !== 'string' ||
    typeof x.name !== 'string'
  )
    return null;
  const s = Object.assign({}, x);
  if ('artist' in s && typeof s.artist !== 'string') delete s.artist;
  if ('pinned' in s && typeof s.pinned !== 'boolean') delete s.pinned;
  if ('added' in s && !(+s.added > 0 && isFinite(+s.added))) delete s.added;
  if ('practised' in s && !(+s.practised > 0 && isFinite(+s.practised))) delete s.practised;
  if ('original' in s && typeof s.original !== 'string') delete s.original;
  if ('sections' in s || 'order' in s) {
    const lyr = cleanLyrics(s.sections, s.order);
    delete s.sections;
    delete s.order;
    if (lyr) Object.assign(s, lyr);
    else if (s.original) {
      const b = splitBlocks(s.original);
      if (b.length) Object.assign(s, buildLyrics(b));
    }
  }
  // 3.18 Song Clock: timing is its own layer, checked against the running order; anything malformed is dropped
  if ('timing' in s) {
    const t = cleanTiming(s.timing, s);
    if (t) s.timing = t;
    else delete s.timing;
  }
  // 3.19 the track player: the track's name and length (the audio itself stays on the device, never in backups) and
  // the song's last loop, kept even without the track so a restore loses nothing (cleanLoop in track.js)
  if ('track' in s) {
    const k = s.track;
    if (k && typeof k === 'object' && !Array.isArray(k) && typeof k.dur === 'number' && isFinite(k.dur) && k.dur > 0)
      s.track = { name: typeof k.name === 'string' ? k.name.slice(0, 200) : '', dur: Math.round(k.dur * 100) / 100 };
    else delete s.track;
  }
  // 3.20 markers (chips on the track player), kept with the song like its loop (cleanMarkers in track.js)
  if ('markers' in s) {
    // Q12: not trimmed to the track's length here, so markers kept past a shorter track's end (Keep) aren't lost
    const m = cleanMarkers(s.markers);
    if (m) s.markers = m;
    else delete s.markers;
  }
  if ('loop' in s) {
    const l = cleanLoop(s.loop, s.track && s.track.dur);
    if (l) s.loop = l;
    else delete s.loop;
  }
  // the marker a loop belongs to must still be a marker (Q02: one without an end loops to the next marker, from the
  // Markers grid; 3.20–3.22 needed an end)
  if (s.loop && s.loop.mk && !(s.markers || []).some((m) => m.id === s.loop.mk)) delete s.loop.mk;
  // 3.20 takes' names and timestamped comments live with the song, so they're in every backup (cleanTakeNotes, takes.js)
  if ('takeNotes' in s) {
    const n = cleanTakeNotes(s.takeNotes);
    if (n) s.takeNotes = n;
    else delete s.takeNotes;
  }
  // Q37 the song's own extras: ext.ladder is true when Application's card sings it as a ladder. Fields this version
  // doesn't know are kept as they are
  if ('ext' in s) {
    if (!s.ext || typeof s.ext !== 'object' || Array.isArray(s.ext)) delete s.ext;
    else {
      s.ext = Object.assign({}, s.ext);
      if ('ladder' in s.ext && s.ext.ladder !== true) delete s.ext.ladder;
      if (typeof RIBBONS !== 'undefined') RIBBONS.clean(s.ext); // Q77 ext.ribbon, the song's kept shape
      if (typeof SONGKEY !== 'undefined') SONGKEY.clean(s.ext); // Q39 ext.key {tonic, mode}: one of the 24 keys, or dropped
      if (typeof MELODY !== 'undefined') MELODY.cleanNote(s.ext); // Q42 ext.melody {ug, at}: the song has sheet music
    }
  }
  return s;
}
function cleanLyrics(secs, order) {
  if (!secs || typeof secs !== 'object' || Array.isArray(secs) || !Array.isArray(order)) return null;
  const sections = {},
    out = [],
    seen = new Set();
  for (const x of order) {
    if (!x || typeof x.o !== 'string' || typeof x.sid !== 'string' || seen.has(x.o)) continue;
    if (!sections[x.sid]) {
      const c = cleanSection(secs[x.sid]);
      if (!c) continue;
      sections[x.sid] = c;
    }
    seen.add(x.o);
    out.push(Object.assign({}, x));
  }
  return out.length ? { sections, order: out } : null;
}
function cleanSection(c) {
  if (!c || typeof c !== 'object' || Array.isArray(c)) return null;
  const lines = (Array.isArray(c.lines) ? c.lines : [])
    .filter(Array.isArray)
    .map((l) => l.filter((w) => typeof w === 'string' && w.trim()).map((w) => w.trim()))
    .filter((l) => l.length);
  if (!lines.length) return null;
  // Q03: the layered marks (marks.js), moved across from the older `ann` the first time; `ann` and `orphans` are
  // kept in the older shape beside them, so a backup made now still opens in 3.26
  const mk = MARKS.clean(c, lines);
  return Object.assign({}, c, {
    label: typeof c.label === 'string' && c.label.trim() ? c.label.trim().slice(0, 30) : 'Verse',
    cue: typeof c.cue === 'string' ? c.cue.slice(0, 200) : '',
    lines,
    marks: mk.marks,
    held: mk.held,
    ann: mk.ann,
    orphans: mk.orphans,
  });
}
/* ===== Songs: reading pasted lyrics =====
   Cleans the paste (links, website clutter, curly quotes), finds section labels anywhere ([Chorus], Verse 2:, PRECHORUS),
   splits a chorus that repeats itself into two, links exact repeats so marks are added once, and flags guesses. */
const LABEL_KEYS = {
  intro: 'Intro',
  verse: 'Verse',
  prechorus: 'Pre-chorus',
  prehook: 'Pre-chorus',
  chorus: 'Chorus',
  refrain: 'Chorus',
  postchorus: 'Post-chorus',
  posthook: 'Post-chorus',
  bridge: 'Bridge',
  hook: 'Hook',
  interlude: 'Interlude',
  instrumental: 'Interlude',
  tag: 'Tag',
  outro: 'Outro',
  preverse: 'Pre-chorus', // Q75: words UG's prints use, read as the kinds there already are
  break: 'Interlude',
  solo: 'Interlude',
  guitarsolo: 'Interlude',
  fadeout: 'Outro',
};
// Q87: what may follow a label word outside [ ] and still be a heading: "CHORUS (X2)", "VERSE ONE", "INSTRUMENTAL BREAK"
const LABEL_REST = /^[(]?([x×]\d+|\d+[a-d]?|one|two|three|four|five|six|again|repeat(ed)?)[)]?$/;
// the sections that come back with the same words: a bare [Chorus] is the last one, whatever its number (Q87)
const LABEL_BACK = ['Chorus', 'Pre-chorus', 'Post-chorus', 'Hook'];
function labelKey(t) {
  t = t.split(/:|\s[-–—]\s/)[0];
  // the number goes, UG's "Verse 1-1" too (Q75)
  t = t.replace(/\s*[x×]\s*\d+\s*$/i, '').replace(/\s*\d+(\s*[-–—]\s*\d+)?\s*$/, '');
  return t.toLowerCase().replace(/[\s\-–—_.]/g, '');
}
// inside [ ] a label word at the start is enough. Outside, the whole line must be the label (Q87), so lines that only
// start with one ("(Hook me up)", "TAG ALONG NOW") stay lyrics
function findLabel(key, inSquare) {
  if (LABEL_KEYS[key]) return LABEL_KEYS[key];
  const k = Object.keys(LABEL_KEYS)
    .sort((a, b) => b.length - a.length)
    .find((k) => key.startsWith(k) && (inSquare || LABEL_KEYS[key.slice(k.length)] || LABEL_REST.test(key.slice(k.length))));
  return k ? LABEL_KEYS[k] : null;
}
// a heading as written, to tell [Verse 2] from [Verse 1] (Q87): its number stays; a singer's name and ×2 go
const labelName = (t) =>
  t
    .split(/:|\s[-–—]\s/)[0]
    .replace(/\s*[(]?[x×]\s*\d+[)]?\s*$/i, '')
    .toLowerCase()
    .replace(/[\s\-–—_.]/g, '');
function readLabel(line) {
  if (/^[[(]?\s*capo\b/i.test(line)) return null; // Q75: never a label
  const br = line.match(/^\[(.+?)\]$|^\((.+?)\)$/);
  if (br) {
    const inner = br[1] || br[2];
    const l = findLabel(labelKey(inner), !!br[1]);
    if (l) return { label: l, guessed: false, name: labelName(inner), square: !!br[1] };
    if (/^\s*[x×]\s*\d+\s*$/i.test(inner) || /^\s*repeat/i.test(inner)) return null;
    return br[1] ? { label: 'Verse', guessed: true } : null;
  }
  const words = line.replace(/:$/, '').trim().split(/\s+/);
  if (words.length <= 4 && (line.endsWith(':') || (line === line.toUpperCase() && /\p{L}/u.test(line)))) {
    // "Chorus (Sam):" names who sings it (Q87)
    const l = findLabel(labelKey(line.replace(/\s*\([^)]*\):$|:$/, '')));
    if (l) return { label: l, guessed: false, name: labelName(line) };
  }
  if (words.length <= 3) {
    const k = labelKey(line.replace(/:$/, ''));
    if (LABEL_KEYS[k]) return { label: LABEL_KEYS[k], guessed: false, name: labelName(line) };
  }
  return null;
}
const CLUTTER = [
  /^\d+\s*contributors?$/i,
  /^\d*\s*embed$/i,
  /^you might also like$/i,
  /^translations?$/i,
  /^see .+ live$/i,
  /^get tickets/i,
  /^[[(]?\s*capo\s*:?\s*(on\s+)?(fret\s*)?\d+(st|nd|rd|th)?(\s*fret)?\s*[\])]?$/i, // Q75: "Capo 1" is about the guitar, never a label or a line
];
function cleanPaste(text) {
  const t = String(text || '')
    .replace(/\r/g, '')
    .replace(/[​-‍﻿]/g, '')
    .replace(/\[([^\]]+)\]\((https?:[^)\s]+)\)/g, '$1')
    .replace(/https?:\/\/\S+/g, '')
    .replace(/[‘’ʼ′`]/g, "'")
    .replace(/[“”″]/g, '"');
  let lines = t.split('\n').map((l) =>
    l
      .replace(/[ \t ]+/g, ' ')
      .trim()
      .replace(/\s*\d*Embed$/, '')
  );
  lines = lines.filter((l) => !CLUTTER.some((r) => r.test(l)));
  const first = lines.findIndex((l) => l);
  if (first > -1 && /\blyrics$/i.test(lines[first]) && lines.slice(first + 1).some((l) => l)) lines.splice(first, 1);
  return lines;
}
const sameText = (a, b) => sgNorm(a.replace(/\s+/g, '')) === sgNorm(b.replace(/\s+/g, ''));
function splitBlocks(text) {
  const lines = cleanPaste(text),
    raw = [];
  let cur = null;
  // Q87: a bare [Chorus] (nothing under it) sings the last chorus again: the same words, so it's linked below. The same
  // heading as written wins; else the last of its kind, for the sections that come back. With no match it's left out
  const again = (c) => {
    const back = raw.slice().reverse(),
      b = back.find((x) => x.name === c.name) || (LABEL_BACK.includes(c.label) && back.find((x) => x.name && x.label === c.label));
    if (b) raw.push({ lines: b.lines.slice(), label: c.label, guessed: false, name: c.name });
  };
  // next: the heading that closes it, straight under it (two headings for one section, as in [Chorus] then [Sam], aren't
  // a repeat)
  const close = (next) => {
    if (cur && cur.lines.length) raw.push(cur);
    else if (cur && cur.square && !(next && !cur.gap && (next.guessed || next.label === cur.label))) again(cur);
    cur = null;
  };
  lines.forEach((l) => {
    if (!l) {
      if (cur && cur.lines.length) close();
      else if (cur) cur.gap = true;
      return;
    }
    const lab = readLabel(l);
    if (lab) {
      close(lab);
      cur = { lines: [], label: lab.label, guessed: lab.guessed, name: lab.name, square: lab.square };
      return;
    }
    if (!cur) cur = { lines: [], label: null, guessed: true };
    cur.lines.push(l);
  });
  close();
  const blocks = [];
  raw.forEach((b) => {
    const n = b.lines.length,
      h = n / 2;
    if (n >= 2 && n % 2 === 0 && sameText(b.lines.slice(0, h).join('\n'), b.lines.slice(h).join('\n'))) {
      const half = b.lines.slice(0, h).join('\n');
      blocks.push({ text: half, label: b.label, guessed: b.guessed, match: null, linked: false });
      blocks.push({ text: half, label: b.label, guessed: b.guessed, match: null, linked: false, doubled: true });
    } else blocks.push({ text: b.lines.join('\n'), label: b.label, guessed: b.guessed, match: null, linked: false });
  });
  blocks.forEach((b, i) => {
    const j = blocks.findIndex((c, k) => k < i && sameText(c.text, b.text));
    if (j > -1) {
      b.match = blocks[j].match != null ? blocks[j].match : j;
      b.linked = true;
    }
  });
  blocks.forEach((b, i) => {
    if (b.label) return;
    if (b.match != null && blocks[b.match].label && !blocks[b.match].guessed) {
      b.label = blocks[b.match].label;
      b.guessed = false;
      return;
    }
    b.label = b.match != null || blocks.some((c) => c.match === i) ? 'Chorus' : 'Verse';
    b.guessed = true;
  });
  return blocks;
}
// blocks → stored lyrics: linked repeats share one section, listed in a running order
function buildLyrics(blocks) {
  const sections = {},
    order = [],
    sidFor = [];
  blocks.forEach((b, i) => {
    if (b.match != null && b.linked && sidFor[b.match]) sidFor[i] = sidFor[b.match];
    else {
      const sid = sgId('x');
      sidFor[i] = sid;
      sections[sid] = { label: b.label, cue: '', lines: toLines(b.text), marks: [], held: [], ann: {}, orphans: [] };
    }
    order.push({ o: sgId('o'), sid: sidFor[i] });
  });
  return { sections, order };
}

/* ===== Songs: marks follow their words =====
   When lyrics change, a word-level comparison moves each mark to where its word went (MARKS.relink in marks.js). A
   mark whose word changed is flagged to check; one whose word was removed waits at the top of its section to be moved
   or removed. */
function flat(lines) {
  const t = [];
  lines.forEach((l, li) => l.forEach((w, wi) => t.push({ li, wi, w, n: sgNorm(w) })));
  return t;
}
function align(a, b) {
  const n = a.length,
    m = b.length,
    dp = Array.from({ length: n + 1 }, () => new Uint32Array(m + 1));
  for (let i = n - 1; i >= 0; i--)
    for (let j = m - 1; j >= 0; j--)
      dp[i][j] = a[i].n === b[j].n ? dp[i + 1][j + 1] + 1 : Math.max(dp[i + 1][j], dp[i][j + 1]);
  const ops = [];
  let i = 0,
    j = 0;
  while (i < n && j < m) {
    if (a[i].n === b[j].n) {
      ops.push(['=', i, j]);
      i++;
      j++;
    } else if (dp[i + 1][j] >= dp[i][j + 1]) ops.push(['-', i++]);
    else ops.push(['+', j++]);
  }
  while (i < n) ops.push(['-', i++]);
  while (j < m) ops.push(['+', j++]);
  return ops;
}
// Q87: whole lines that are the same are matched first, and words only between them, so a new line above that shares
// words ("I", "you") can't take the marks of a line that's still there. The same ops as align(), over the flat words
function alignLines(a, b) {
  const rows = (t) => {
    const r = [];
    t.forEach((x, i) => (r.length && t[i - 1].li === x.li ? r[r.length - 1].ix.push(i) : r.push({ ix: [i] })));
    r.forEach((x) => (x.n = x.ix.map((i) => t[i].n).join(' ')));
    return r;
  };
  const A = rows(a),
    B = rows(b),
    ops = [];
  let da = [],
    db = [];
  const between = () => {
    align(da.map((i) => a[i]), db.map((j) => b[j])).forEach((op) =>
      ops.push(op[0] === '=' ? ['=', da[op[1]], db[op[2]]] : [op[0], (op[0] === '-' ? da : db)[op[1]]])
    );
    da = [];
    db = [];
  };
  align(A, B).forEach((op) => {
    if (op[0] === '=') {
      between();
      A[op[1]].ix.forEach((i, k) => ops.push(['=', i, B[op[2]].ix[k]]));
    } else if (op[0] === '-') da.push(...A[op[1]].ix);
    else db.push(...B[op[1]].ix);
  });
  between();
  return ops;
}
function relink(sec, nl) {
  const A = flat(sec.lines),
    B = flat(nl);
  const flagged = MARKS.relink(sec, A, B, alignLines(A, B)); // Q03: every layer's marks follow their words (marks.js)
  sec.lines = nl.length ? nl : [['…']];
  MARKS.mirror(sec);
  return flagged;
}
// read the lyrics editors on screen back into the song
function applyLyrics() {
  const sg = songById(U.songId);
  if (!sg || !hasLyrics(sg)) return 0;
  let changed = false,
    flagged = 0;
  document.querySelectorAll('.lyred[data-k]').forEach((ed) => {
    const sec = sg.sections[ed.dataset.k];
    if (!sec) return;
    const nl = toLines(ed.innerText),
      text = (ls) => ls.map((l) => l.join(' ')).join('\n');
    // an emptied section is kept as … (relink), so read again it hasn't changed (Q85)
    if (text(sec.lines) === text(nl.length ? nl : [['…']])) return;
    if (!changed) {
      sgSnap();
      changed = true;
    }
    CLOCK.lyricsChanged(sg, ed.dataset.k, sec.lines, nl);
    flagged += relink(sec, nl);
  });
  if (changed) save();
  return flagged;
}

/* ===== Songs: forgiving search =====
   Ignores case, punctuation, apostrophes and accents; words in any order; one-letter slips in longer words.
   Matches titles and artists first, then a lyric line, then words spread across lines. */
const fold = (t) =>
  (t || '')
    .toLowerCase()
    .normalize('NFD')
    .replace(/[̀-ͯ]/g, '')
    .replace(/[‘’'`]/g, '')
    .replace(/[^\p{L}\p{N}]+/gu, ' ')
    .trim();
function near(a, b) {
  if (Math.abs(a.length - b.length) > 1) return false;
  let i = 0,
    j = 0,
    e = 0;
  while (i < a.length && j < b.length) {
    if (a[i] === b[j]) {
      i++;
      j++;
      continue;
    }
    if (++e > 1) return false;
    if (a.length > b.length) i++;
    else if (b.length > a.length) j++;
    else {
      i++;
      j++;
    }
  }
  return e + (a.length - i) + (b.length - j) <= 1;
}
function tokHit(tok, w) {
  if (w.includes(tok)) return 2;
  if (tok.length < 5 || !w || w[0] !== tok[0]) return 0;
  return near(tok, w) || near(tok, w.slice(0, tok.length)) ? 1 : 0;
}
function scoreText(text, q, toks) {
  const f = fold(text);
  if (!f) return 0;
  if (f.includes(fold(q))) return 3;
  const ws = f.split(' ');
  let typo = false;
  for (const t of toks) {
    let best = 0;
    for (const w of ws) {
      best = Math.max(best, tokHit(t, w));
      if (best === 2) break;
    }
    if (!best) return 0;
    if (best === 1) typo = true;
  }
  return typo ? 1 : 2;
}
function hlWords(text, toks) {
  if (!toks || !toks.length) return esc(text);
  return String(text)
    .split(/(\s+)/)
    .map((p) => {
      const w = fold(p);
      return w && toks.some((t) => w.split(' ').some((x) => tokHit(t, x)))
        ? '<mark class="sgmk">' + esc(p) + '</mark>'
        : esc(p);
    })
    .join('');
}
function searchSongs(q) {
  const toks = fold(q).split(' ').filter(Boolean);
  if (!toks.length) return { list: [], toks };
  const out = [];
  sortedSongs(D.songs).forEach((s, rank) => {
    const ts = Math.max(scoreText(songTitle(s), q, toks), scoreText(s.artist || '', q, toks));
    if (ts) return out.push({ s, hit: null, score: 10 + ts, rank });
    if (!hasLyrics(s)) return;
    let best = null;
    const seen = new Set(),
      lines = [];
    s.order.forEach((x, oi) => {
      if (seen.has(x.sid)) return;
      seen.add(x.sid);
      s.sections[x.sid].lines.forEach((ln) => {
        const t = ln.join(' ');
        lines.push({ t, oi });
        const sc = scoreText(t, q, toks);
        if (sc && (!best || sc > best.score)) best = { score: sc, hit: { label: occLabel(s, oi), line: t } };
      });
    });
    if (!best) {
      const ws = lines.map((l) => fold(l.t).split(' '));
      if (toks.every((t) => ws.some((w) => w.some((x) => tokHit(t, x))))) {
        let bi = 0,
          bc = -1;
        ws.forEach((w, i) => {
          const c = toks.reduce((a, t) => a + Math.max(0, ...w.map((x) => tokHit(t, x))), 0);
          if (c > bc) {
            bc = c;
            bi = i;
          }
        });
        best = { score: 0.5, hit: { label: occLabel(s, lines[bi].oi), line: lines[bi].t } };
      }
    }
    if (best) out.push({ s, hit: best.hit, score: best.score, rank });
  });
  return { list: out.sort((a, b) => b.score - a.score || a.rank - b.rank), toks };
}

/* ===== Songs: this device's preferences (sort order, recent searches). Not part of backups. ===== */
const SGP_KEY = 'vocalSongPrefs';
let SGP = null;
function sgp() {
  if (SGP) return SGP;
  let o = {};
  try {
    o = JSON.parse(localStorage.getItem(SGP_KEY) || '{}') || {};
  } catch (e) {}
  SGP = {
    sort: SG_SORTS[o.sort] ? o.sort : 'recent',
    recent: Array.isArray(o.recent) ? o.recent.filter((x) => typeof x === 'string').slice(0, 5) : [],
  };
  // 3.18 Song Clock's settings live here too (checked in clock.js): Marks while playing, Blur ahead, Snapping,
  // Stay awake and the pinned icons
  // (3.19: and the track player's zoom level and speed, checked in track.js)
  // (3.22: and Search's recent searches, findRecent, checked in search.js)
  // (Q02: and the track player's jog wheel side, Song lyrics and the levels' layout version, checked in track.js)
  // (Q03: and the marks layer shown, mkLayer, checked in marks.js)
  [
    'marksPlaying',
    'blurAhead',
    'snapping',
    'stayAwake',
    'pins',
    'trkLevel',
    'trkSpeed',
    'findRecent',
    'trkJogPos',
    'trkSongLyrics',
    'trkLvV',
    'mkLayer',
    'singOver', // Q20 Application's Sing over the track (false when switched off)
    'melView', // Q47 the Sheet music page: dots or sheet, bars a line, the guide's speed (checked in melodyplay.js)
    'melBars',
    'melSpeed', // Q64 read once into hubSpeed, then left as it was
    'hubView', // Q64 the song hub: each song's view (Waveform or Notes), the one speed, Allow faster (checked in track.js)
    'hubSpeed',
    'hubFast',
  ].forEach((k) => {
    if (k in o) SGP[k] = o[k];
  });
  return SGP;
}
function saveSGP() {
  try {
    localStorage.setItem(SGP_KEY, JSON.stringify(sgp()));
  } catch (e) {}
}
function addRecent(q) {
  q = (q || '').trim();
  if (!q) return;
  const p = sgp();
  p.recent = [q].concat(p.recent.filter((r) => r.toLowerCase() !== q.toLowerCase())).slice(0, 5);
  saveSGP();
}
// Q78 what a song is filed under when the list goes by title or artist: The, A and An don't count, and anything that
// doesn't start with a letter (or a song with no artist) comes last, under #
const azWord = (s, by) => (by === 'artist' ? s.artist || '' : songTitle(s)).replace(/^(the|an?) /i, '');
function azLetter(s, by) {
  const c = azWord(s, by).normalize('NFD').charAt(0).toUpperCase();
  return c >= 'A' && c <= 'Z' ? c : '#';
}
const azOrder = (by) => (a, b) =>
  (azLetter(a, by) === '#') - (azLetter(b, by) === '#') ||
  azWord(a, by).localeCompare(azWord(b, by), 'en-GB', { sensitivity: 'base' }) ||
  songTitle(a).localeCompare(songTitle(b), 'en-GB', { sensitivity: 'base' });
const byLetter = () => sgp().sort === 'az' || sgp().sort === 'artist';
function sortedSongs(list) {
  const k = sgp().sort,
    pm = practisedMap();
  return list
    .slice()
    .sort(
      byLetter()
        ? azOrder(k)
        : (a, b) =>
            k === 'added'
              ? (b.added || 0) - (a.added || 0)
              : (lastPractised(b, pm) || b.added || 0) - (lastPractised(a, pm) || a.added || 0)
    );
}
const pinnedSongs = () => sortedSongs(D.songs.filter((s) => s.pinned));

/* ===== Songs: where things are on screen ===== */
// Q78 (D27) a song opens on its own page on iPad and Mac too (3.x showed it beside the list there)
const songShown = () => U.view === 'lyr' && songById(U.songId);
const searching = () => (split() ? !!(U.sq || '').trim() : U.sFocus);
function openSong(id, from) {
  if (!songById(id)) return;
  if (rec && rec.o && rec.songId !== id) return toast('Stop recording first');
  if (U.sEdit) sgEndEdit(true);
  if (U.songId !== id) U.sSec = null;
  U.sMode = 'practise';
  go(() => {
    U.sRet = from || null;
    U.songId = id;
    U.tab = 'songs';
    U.view = 'lyr';
  });
}

/* ===== Songs: the list ===== */
// 3.22 the Songs list's own filter, under the title. Q77 it's a real field on the iPhone too (it borrowed the tab bar's
// place before), with Cancel beside it while you search (.on, U.sFocus)
function songField() {
  return (
    '<div class="fbar sgqrow' +
    (U.sFocus && !split() ? ' on' : '') +
    '"><label class="sfield pk-search inl">' +
    SGI.search +
    '<input id="sgqi" class="sgq" type="search" placeholder="Search songs" autocomplete="off" autocorrect="off" spellcheck="false" enterkeyhint="search" aria-label="Search songs" value="' +
    esc(U.sq || '') +
    '"><button class="sclear" data-a="sgQClear" aria-label="Clear search"' +
    ((U.sq || '').trim() ? '' : ' hidden') +
    '>' +
    SGI.xc +
    '</button></label><button class="scancel" data-a="sgSearchEnd">Cancel</button></div>'
  );
}
function scrSongs() {
  const n = U.sSel.length,
    all = D.songs.length;
  const top =
    '<div class="sgtop"><h1>' +
    (U.sList ? (n ? n + ' selected' : 'Select songs') : 'Songs') +
    '</h1>' +
    (all && !U.sList ? songField() : '') +
    '</div>';
  if (!all)
    return (
      top +
      '<div class="sgempty">' +
      SGI.wave +
      '<b>Add your first song</b>Add its audio from Files, or paste the lyrics and the sections are labelled for you.<div style="margin-top:18px"><button class="cta ink" data-a="sgNew" style="max-width:260px;margin:0 auto">New song</button></div></div>'
    );
  return top + '<div id="slist">' + songListHTML() + '</div>';
}
/* Q78 the list: pinned songs as covers, then every other song: rows with a small cover on iPhone, a grid of covers on iPad
   and Mac. By title or artist, it's grouped by letter (headings on iPhone) */
function songListHTML() {
  if (searching()) return searchHTML();
  const pinned = pinnedSongs(),
    rest = sortedSongs(D.songs.filter((s) => !s.pinned)),
    by = byLetter() && sgp().sort,
    pm = practisedMap(),
    rows = (l, gk) =>
      '<div class="grp plain sgrp" data-gk="' + gk + '">' + l.map((s) => songRowHTML(s, null, null, pm)).join('') + '</div>';
  let h = '';
  if (pinned.length)
    h +=
      secHead('Pinned') +
      '<div class="' +
      (split() ? 'sgwide' : 'covgrid') +
      '" data-gk="pinned">' +
      pinned.map((s) => songTileHTML(s, pm)).join('') +
      '</div>';
  if (rest.length) {
    h +=
      '<h2 class="sech"><button class="hdrsort" id="hdrsort" data-a="sgSortMenu" aria-haspopup="menu" aria-label="Sort: ' +
      SG_SORTS[sgp().sort] +
      '">' +
      SG_SORTS[sgp().sort] +
      SGI.down +
      '</button></h2>';
    if (by && !split()) {
      const groups = new Map();
      rest.forEach((s) => {
        const l = azLetter(s, by);
        groups.set(l, (groups.get(l) || []).concat(s));
      });
      groups.forEach((l, k) => {
        h +=
          '<h3 class="azh" data-l="' + k + '">' + (k === '#' && by === 'artist' ? 'No artist' : k) + '</h3>' + rows(l, 'songs:' + k);
      });
    } else h += rows(rest, 'songs');
  }
  if (!U.sList)
    h +=
      '<p class="foot">' +
      (split()
        ? 'Press and hold a song, or right-click it, to pin, rename or delete it.'
        : 'Swipe a song to pin or delete it, or press and hold for more.') +
      '</p>';
  return h;
}
// a song's line under its name: practice shown automatically (3.20), never graded
function songMeta(s, pm, toks) {
  const lp = lastPractised(s, pm),
    n = takesOf(s.id);
  return [
    !split() && s.artist && hlWords(s.artist, toks), // a cover's line is short: when it was practised and its takes
    lp ? practisedText(lp) : 'Not practised yet',
    n && nTakes(n),
    !split() && !hasLyrics(s) && 'No lyrics',
  ]
    .filter(Boolean)
    .join(' · ');
}
const songTick = (s) => {
  const on = U.sSel.includes(s.id);
  return '<span class="selc' + (on ? ' on' : '') + '">' + (on ? SGI.check : '') + '</span>';
};
// what a tap on a song in the list does: opens it, or picks it while you're choosing several
const songTap = (s) =>
  (U.sList ? ' data-a="sgToggle"' : ' data-zk="sg:' + s.id + '" data-push data-a="sgOpen"') +
  ' data-k="' +
  s.id +
  '" role="button" tabindex="0" aria-label="' +
  esc(songTitle(s)) +
  (s.pinned ? ', pinned' : '') +
  '"' +
  (U.sList ? ' aria-pressed="' + U.sSel.includes(s.id) + '"' : '');
// a pinned song: its cover on iPhone, a wide card on iPad and Mac
function songTileHTML(s, pm) {
  const wide = split(),
    ed = U.sList,
    lp = lastPractised(s, pm),
    words =
      '<b>' + esc(songTitle(s)) + '</b><small>' + (lp ? practisedText(lp) : 'Not practised yet') + '</small>';
  return (
    '<div class="sgtile ' +
    (wide ? 'songcard ' + songCol(s.id) : 'covtile') +
    (ed ? '' : ' pk-hold') +
    '" data-fk="sg:' +
    s.id +
    '"' +
    songTap(s) +
    '>' +
    (wide ? words + '<voice-ribbon place="songCard" of="' + esc(s.id) + '"></voice-ribbon>' : songCover(s.id) + words) +
    (ed ? songTick(s) : TRACK.rowPlay(s)) +
    '</div>'
  );
}
function songRowHTML(s, hit, toks, pm) {
  const ed = U.sList;
  const meta = hit
    ? '<span class="hitline"><i>' + esc(hit.label) + ' ·</i> ' + hlWords(hit.line, toks) + '</span>'
    : '<span class="rmeta">' + songMeta(s, pm || practisedMap(), toks) + '</span>';
  const acts =
    ed || searching() || split()
      ? ''
      : '<div class="acts" aria-hidden="true"><button class="act pin" tabindex="-1" data-a="sgPinRow" data-k="' +
        s.id +
        '">' +
        (s.pinned ? SGI.unpin : SGI.pin) +
        (s.pinned ? 'Unpin' : 'Pin') +
        '</button><button class="act del" tabindex="-1" data-a="sgDelRow" data-k="' +
        s.id +
        '">' +
        SGI.trash +
        'Delete</button></div>';
  return (
    '<div class="srow" data-fk="sg:' +
    s.id +
    '"' +
    (byLetter() && !hit ? ' data-l="' + azLetter(s, sgp().sort) + '"' : '') +
    '>' +
    acts +
    '<div class="rowc' +
    (ed ? '' : ' pk-hold') + // Q41 the parts kit's long-press: lifts from 200 ms, the menu at 700 ms (D16)
    '"' +
    songTap(s) + // 3.23 (Q08): a song pushes in from the right on iPhone
    '>' +
    (ed ? songTick(s) : '') +
    songCover(s.id, split() ? '' : 's') +
    '<span class="rtxt"><b>' +
    hlWords(songTitle(s), toks) +
    '</b>' +
    meta +
    '</span>' +
    (ed ? '' : TRACK.rowPlay(s)) + // 3.20: play the song's track from the list
    '</div></div>'
  );
}
function searchHTML() {
  const q = (U.sq || '').trim();
  if (!q) {
    const rc = sgp().recent;
    if (!rc.length) return '<p class="note" style="margin-top:8px">Search titles, artists and lyrics.</p>';
    return (
      '<h2 class="sech"><span>Recent</span><button data-a="sgClearRecent">Clear</button></h2><div class="grp plain">' +
      rc
        .map(
          (r) =>
            '<div class="recent"><button class="rtxt2" data-a="sgRecent" data-v="' +
            esc(r) +
            '">' +
            SGI.clock +
            '<span>' +
            esc(r) +
            '</span></button><button class="rx" data-a="sgRmRecent" data-v="' +
            esc(r) +
            '" aria-label="Remove ' +
            esc(r) +
            '">' +
            SGI.x +
            '</button></div>'
        )
        .join('') +
      '</div>'
    );
  }
  const res = searchSongs(q),
    list = res.list;
  if (!list.length)
    return (
      '<div class="sgempty">' +
      SGI.search +
      '<b>No results for “' +
      esc(q) +
      '”</b>Check the spelling or try a different line.</div>'
    );
  const pm = practisedMap();
  return (
    secHead(list.length + ' song' + (list.length > 1 ? 's' : '')) +
    '<div class="grp plain sgrp">' +
    list.map((r) => songRowHTML(r.s, r.hit, res.toks, pm)).join('') +
    '</div>'
  );
}
// redraw just the list, so typing in the search field keeps the keyboard up
function updateSongList() {
  const l = $('slist');
  if (l) l.innerHTML = songListHTML();
  document.querySelectorAll('.sgq').forEach((i) => {
    const c = i.parentNode.querySelector('.sclear');
    if (c) c.hidden = !(U.sq || '').trim();
  });
  AZ.sync();
}

/* ===== Songs: the A to Z strip (Q78) =====
   Down the right edge of a long list that goes by title or artist. Slide along it to jump to a letter, with the letter
   beside your finger; the letter you've scrolled to is the coloured one. It lives beside the page (#slayer), so the
   page's own movement never carries it. */
const AZ = (() => {
  const LETTERS = [...'ABCDEFGHIJKLMNOPQRSTUVWXYZ#'],
    ENOUGH = 12; // songs in the list before the strip is worth its room
  let now = '',
    held = false,
    wait = 0,
    tops = null; // where each letter starts on the page, measured once until the list is drawn again
  const strip = () => document.querySelector('#slayer .az');
  const shows = () =>
    U.tab === 'songs' &&
    !U.view &&
    !U.sheet &&
    !searching() &&
    byLetter() &&
    D.songs.filter((s) => !s.pinned).length >= ENOUGH;
  function html() {
    if (!shows()) return '';
    const by = sgp().sort,
      has = new Set(D.songs.filter((s) => !s.pinned).map((s) => azLetter(s, by)));
    return (
      '<div class="az" data-own-gesture role="slider" tabindex="0" aria-label="Jump to a letter" aria-orientation="vertical" aria-valuemin="0" aria-valuemax="26" aria-valuenow="0" aria-valuetext="Top">' +
      LETTERS.map((l) => '<i class="' + (has.has(l) ? '' : 'no') + '">' + l + '</i>').join('') +
      '</div><div class="azb glass" aria-hidden="true"></div>'
    );
  }
  function measure() {
    if (tops) return tops;
    const under = $('bar').getBoundingClientRect().bottom + 8;
    tops = new Map();
    document.querySelectorAll('#slist [data-l]').forEach((el) => {
      if (!tops.has(el.dataset.l)) tops.set(el.dataset.l, el.getBoundingClientRect().top + window.scrollY - under);
    });
    return tops;
  }
  function mark(l) {
    const az = strip();
    if (!az || l === now) return;
    now = l;
    const i = LETTERS.indexOf(l);
    [...az.children].forEach((x, k) => x.classList.toggle('on', k === i));
    az.setAttribute('aria-valuenow', Math.max(0, i));
    az.setAttribute('aria-valuetext', l || 'Top');
  }
  function goTo(l) {
    const at = measure();
    if (!at.has(l)) return;
    window.scrollTo(0, Math.max(0, at.get(l)));
    mark(l);
    if (split()) document.querySelectorAll('#slist .srow').forEach((r) => r.classList.toggle('hit', r.dataset.l === l));
  }
  // the letter you've scrolled to
  function follow() {
    wait = 0;
    if (held || !strip()) return;
    let l = '';
    for (const [k, y] of measure()) {
      if (y > window.scrollY + 2) break;
      l = k;
    }
    mark(l);
  }
  // under the finger: that letter, or the next one with a song
  function at(e) {
    const az = strip();
    if (!az) return;
    const on = [...az.children].filter((x) => x.offsetHeight),
      a = on[0].getBoundingClientRect().top,
      z = on[on.length - 1].getBoundingClientRect().bottom,
      y = Math.max(a, Math.min(z - 0.1, e.clientY)),
      has = measure(),
      want = LETTERS.slice(Math.floor(((y - a) / (z - a)) * 27)).find((l) => has.has(l)) || [...has.keys()].pop(),
      bub = az.nextElementSibling;
    bub.textContent = want;
    bub.style.top = y + 'px';
    if (want !== now) goTo(want);
  }
  function release() {
    if (!held) return;
    held = false;
    const az = strip();
    if (az) az.classList.remove('drag');
    document.querySelectorAll('#slist.scrub, #slist .hit').forEach((x) => x.classList.remove('scrub', 'hit'));
  }
  document.addEventListener('pointerdown', (e) => {
    const az = e.target.closest && e.target.closest('.az');
    if (!az || e.button > 0) return;
    e.preventDefault();
    held = true;
    now = '';
    try {
      az.setPointerCapture(e.pointerId);
    } catch (err) {}
    az.classList.add('drag');
    $('slist').classList.add('scrub');
    at(e);
  });
  document.addEventListener('pointermove', (e) => held && at(e));
  ['pointerup', 'pointercancel'].forEach((t) => document.addEventListener(t, release));
  document.addEventListener('keydown', (e) => {
    if (!e.target.closest || !e.target.closest('.az')) return;
    const has = [...measure().keys()],
      i = has.indexOf(now),
      n = { ArrowDown: i + 1, ArrowUp: i - 1, Home: 0, End: has.length - 1 }[e.key];
    if (n == null) return;
    e.preventDefault();
    e.stopPropagation();
    goTo(has[Math.max(0, Math.min(has.length - 1, n))]);
  });
  window.addEventListener('scroll', () => !held && strip() && (wait = wait || requestAnimationFrame(follow)), { passive: true });
  window.addEventListener('resize', () => (tops = null));
  // after the page or just its list is drawn
  function sync() {
    tops = null;
    now = '';
    const old = strip(),
      h = html();
    if (!old !== !h) {
      if (old) {
        old.nextElementSibling.remove();
        old.remove();
      } else $('slayer').insertAdjacentHTML('beforeend', h);
    }
    const l = $('slist');
    if (l) l.classList.toggle('hasaz', !!h);
    if (h) requestAnimationFrame(follow);
  }
  return { html, sync };
})();

/* ===== Songs: Today's pinned songs ===== */
function pinnedCard() {
  const p = pinnedSongs();
  if (!p.length) return '';
  const pm = practisedMap();
  return (
    '<div data-rise>' +
    secHead('Pinned songs', '<button data-zk="songs" data-push data-a="sgAll" aria-label="Show all songs">All your songs</button>') +
    '</div><div class="covgrid" data-rise data-gk="todaypins">' +
    p
      .map((s) => {
        const lp = lastPractised(s, pm);
        return (
          '<div class="covtile" data-fk="tp:' +
          s.id +
          '" data-zk="sg:' +
          s.id +
          '" data-push data-a="sgOpen" data-k="' +
          s.id +
          '" data-v="today" role="button" tabindex="0">' +
          songCover(s.id) +
          '<b>' +
          esc(songTitle(s)) +
          '</b><small>' +
          (lp ? practisedText(lp) : 'Not practised yet') +
          (takesOf(s.id) ? ' · ' + nTakes(takesOf(s.id)) : '') +
          '</small>' +
          TRACK.rowPlay(s) +
          '</div>'
        );
      })
      .join('') +
    '</div>'
  );
}

/* ===== Songs: one song ===== */
// Q03: which marks the song page draws: the chosen layer (plus Notes) in Practise and while marking, brackets, chains,
// breaths and Notes in Recall, and in Perform what Marks while playing allows (marks.js)
function sgShow() {
  if (U.sEdit === 'annotate') return MARKS.show('layer', MARKS.layer());
  if (recallOn()) return MARKS.show('recall');
  if (U.sMode === 'perform' && !U.sEdit) {
    const mp = ckPrefs().marksPlaying;
    return MARKS.show(mp === 'off' ? 'none' : mp === 'breaths' ? 'breaths' : 'active', MARKS.layer());
  }
  return MARKS.show('layer', MARKS.layer());
}
// one word on the song page: d is what it wears (marks.js), mask hides its letters in Recall
function sgWord(o, sid, li, wi, w, mask, d, chk) {
  const s = SG.sel,
    ed = U.sEdit === 'annotate';
  const hit = ed && s && s.sid === sid && s.li === li && wi >= s.w0 && wi <= s.w1,
    on = hit && s.o === o,
    echo = hit && !on;
  const p = SG.pulse,
    pl = p && p.sid === sid && p.li === li && wi >= p.w0 && wi <= p.w1 && p.o !== o;
  const lab = MARKS.labRow(d),
    txt = mask ? maskText(w, mask) : esc(w);
  return (
    '<span class="w' +
    (lab ? ' hv' : '') +
    (d.cls.length ? ' ' + d.cls.join(' ') : '') +
    (chk && ed ? ' chk' : '') +
    (on ? ' on' : '') +
    (echo ? ' echo' : '') +
    (pl ? ' pulse' : '') +
    '"' +
    (on && wi === s.w0 ? ' id="sgselw"' : '') +
    (ed
      ? ' role="button" tabindex="0" data-a="sgWord" data-o="' +
        o +
        '" data-k="' +
        sid +
        '" data-li="' +
        li +
        '" data-wi="' +
        wi +
        '"' +
        (on ? ' aria-pressed="true"' : '')
      : '') +
    '>' +
    // 3.17: a word with a label is a little column, the label above the word (like a chord sheet); Q03: every
    // layer's labels sit there, joined with " · ", with the peak tick first
    (lab ? lab + '<span class="wt">' + txt + '</span>' : txt) +
    '</span>'
  );
}
// the words of a line that have a mark to check, on any layer (shown while editing)
function sgChecks(sec, li) {
  const b = new Set();
  MARKS.live(sec.marks).forEach((m) => {
    if (m.check && m.line === li) for (let w = m.w0; w <= m.w1; w++) b.add(w);
  });
  return b;
}
// the layer chips, 1–4, above the lyrics in Practise and while marking
function sgLayerChips() {
  const L = MARKS.layer();
  return (
    '<div class="mkchips" role="tablist" aria-label="Marks layer">' +
    MK_LAYERS.map(
      (x, i) =>
        '<button class="mkchip' +
        (x[0] === L ? ' on' : '') +
        '" role="tab" aria-selected="' +
        (x[0] === L) +
        '" data-a="mkLayer" data-v="' +
        x[0] +
        '"><i>' +
        (i + 1) +
        '</i>' +
        x[1] +
        '</button>'
    ).join('') +
    '</div>'
  );
}
function sgSection(sg, idx) {
  const { o, sid } = sg.order[idx],
    sec = sg.sections[sid],
    linked = uses(sg, sid) > 1,
    ed = U.sEdit === 'annotate';
  // Practise and Perform: tap a section to select it, then record it or hear its takes
  const recOn = recHere(sg),
    tap = !U.sEdit && !rec,
    sel = !U.sEdit && (recOn ? rec.o === o : U.sSec === o),
    n = U.sEdit ? 0 : takesAt(sg.id, o).length;
  let h =
    '<section class="sgsec' +
    (tap ? ' tap' : '') +
    (sel ? ' sel' : '') +
    (sel && recOn ? ' recording' : '') +
    '" data-o="' +
    o +
    '" aria-label="' +
    esc(occLabel(sg, idx)) +
    '"' +
    (tap ? ' data-a="sgSec" data-k="' + o + '" tabindex="0" aria-current="' + (sel ? 'true' : 'false') + '"' : '') +
    '><div class="sghead"><span class="sglab">' +
    esc(occLabel(sg, idx)) +
    (linked ? SGI.link : '') +
    '</span>';
  if (ed)
    h +=
      '<span class="sgbtns"><button class="sgpill sm" data-a="sgCue" data-k="' +
      sid +
      '">' +
      (sec.cue ? 'Edit cue' : '+ Cue') +
      '</button>' +
      (linked ? '<button class="sgpill sm" data-a="sgUnlink" data-k="' + o + '">Unlink</button>' : '') +
      '</span>';
  else if (n && !sel)
    // Q78 a door to that section's takes
    h +=
      '<button class="sgdoor" data-zk="tk:' +
      o +
      '" data-push data-a="sgTakes" data-k="' +
      o +
      '">' +
      nTakes(n) +
      '</button>';
  h += '</div>';
  if (ed)
    MARKS.live(sec.held).forEach((op) => {
      h +=
        '<div class="sgwarn"><span>' +
        esc(MARKS.name(op)) +
        ' was on “' +
        esc(op.was) +
        '”, which was removed</span><span class="sgbtns"><button class="sgpill sm" data-a="sgOMove" data-k="' +
        sid +
        '" data-v="' +
        op.id +
        '">Move</button><button class="sgpill sm" data-a="sgORemove" data-k="' +
        sid +
        '" data-v="' +
        op.id +
        '">Remove</button></span></div>';
    });
  // Q03: Delivery's Intention, one italic line under the section label
  const show = sgShow(),
    it = MARKS.intention(sec);
  if (it && show(it)) h += '<p class="mint">' + (hintLv() >= 2 ? maskText(it.text, 'all') : esc(it.text)) + '</p>';
  // Recall: 1 word shapes, 2 first words, 3 cues only, 4 blank. Marks stay visible
  const lv = hintLv(),
    mk = (wi) => (!lv ? null : lv === 1 ? 'shape' : lv === 2 && wi === 0 ? null : 'all'),
    peek = lv ? ' role="button" tabindex="0" aria-label="Peek at this line"' : '';
  if (sec.cue) h += '<p class="sgcue">' + (lv >= 4 ? maskText(sec.cue, 'all') : esc(sec.cue)) + '</p>';
  h += '<div class="sglines">';
  // Q05 suggested breaths (from the timing: a gap after a placed line), only in Phrasing on the Marks side, at the line's
  // end; a tap makes one a real Breath mark
  const sb = ed && MARKS.layer() === 'phrasing' ? CLOCK.sbAt(sg, o) : [];
  sec.lines.forEach((ln, li) => {
    const chk = ed ? sgChecks(sec, li) : null,
      r = MARKS.line(sec, li, show, (wi, w, d) => sgWord(o, sid, li, wi, w, mk(wi), d, chk && chk.has(wi))),
      sug =
        sb.includes(li) && !MARKS.breaths(sec, li).some(Boolean)
          ? '<button class="sgsb" data-a="sgSugBr" data-o="' +
            o +
            '" data-k="' +
            sid +
            '" data-li="' +
            li +
            '" aria-label="Suggested breath. Tap to add a breath mark">’<b>+</b></button>'
          : '';
    h +=
      '<p class="sgl' +
      (r.labelled ? ' hasv' : '') +
      (lv ? ' rl' : '') +
      '" data-o="' +
      o +
      '" data-li="' +
      li +
      '"' +
      peek +
      '>' +
      r.html +
      sug +
      '</p>';
    r.notes
      .slice()
      .sort((p, q) => p.w1 - q.w1)
      .forEach((m) => {
        h +=
          '<p class="sgnote' +
          (lv ? ' rl' : '') +
          '"' +
          peek +
          '>' +
          MKI.bookmark +
          '<span>' +
          (m.opt ? '<b>' + esc(m.opt) + '</b> ' : '') +
          (lv >= 2 ? maskText(m.text, 'all') : esc(m.text)) +
          '</span></p>';
      });
  });
  h += '</div>';
  // the focused section's controls sit on its soft patch (3.11): Record (on iPhone it's the one in the dock, Q96,
  // unless Timing has the dock), its takes, and Marks
  if (sel && !rec)
    h +=
      '<div class="sgrecp">' +
      (SPAGE.here() && !ckHere() ? '' : '<button class="sgpill main" data-a="sgRec" data-k="' + o + '">' + SGI.mic + 'Record</button>') +
      (n
        ? '<button class="sgpill" data-zk="tk:' + o + '" data-push data-a="sgTakes" data-k="' + o + '">' + nTakes(n) + '</button>'
        : '') + // Q70 pushes the Takes page on that section (zooms on iPad and Mac)
      '<button class="sgpill" data-a="sgMarks" data-k="' +
      o +
      '">' +
      SGI.pen +
      'Marks</button></div>';
  return h + '</section>';
}
function lyricsEditHTML(sg) {
  const seen = [];
  let h = '';
  sg.order.forEach((x) => {
    if (seen.includes(x.sid)) return;
    seen.push(x.sid);
    const sec = sg.sections[x.sid],
      n = uses(sg, x.sid);
    const body = sec.lines
      .map(
        (ln, li) =>
          '<div>' +
          ((mk) => ln.map((w, wi) => (mk[wi] ? '<span class="mk">' + esc(w) + '</span>' : esc(w))).join(' '))(
            MARKS.marked(sec, li)
          ) +
          '</div>'
      )
      .join('');
    h +=
      '<section class="sgsec"><div class="sghead"><button class="sglbl" data-a="sgLabel" data-k="' +
      x.sid +
      '">' +
      esc(sec.label) +
      SGI.down +
      '</button>' +
      (n > 1 ? '<span class="shared">' + SGI.link + ' Used ' + n + ' times</span>' : '') +
      '</div><div class="lyred" contenteditable="true" spellcheck="false" autocapitalize="sentences" data-k="' +
      x.sid +
      '" role="textbox" aria-multiline="true" aria-label="' +
      esc(sec.label) +
      ' lyrics">' +
      body +
      '</div></section>';
  });
  return h + '<p class="foot">Linked sections are written once and shown wherever they repeat.</p>';
}
// the controls for a song, in the top bar
function songControls(sg) {
  if (U.sEdit)
    return {
      l:
        '<button class="circ glass" data-a="sgUndo" aria-label="Undo"' +
        (SG.undo.length ? '' : ' disabled') +
        '>' +
        SGI.undo +
        '</button>' +
        CLOCK.timerPill(), // Q03 marking while listening: the play-along clock carries on, as a pill
      t: esc(songTitle(songById(U.songId))),
      r: '<button class="circ glass tinted" data-a="sgDone" aria-label="Done">' + SGI.check + '</button>',
    };
  if (recHere(sg)) {
    const i = occIdx(sg, rec.o);
    return { l: '', t: '', r: '', rec: 'Recording' + (i < 0 ? '' : ' ' + occLabel(sg, i)) };
  }
  if (SPAGE.here()) return { l: '', t: '', r: SPAGE.barRight(sg) }; // Q96
  const cc = checkCount(sg);
  return {
    l: '',
    t: '',
    r:
      hasLyrics(sg) && !CLOCK.editingHead()
        ? '<button class="circ glass" data-a="ckPencil" aria-label="Edit' +
          (cc ? ', ' + cc + ' mark' + (cc > 1 ? 's' : '') + ' to check' : '') +
          '">' +
          SGI.pen +
          (cc ? '<span class="sgbadge">' + cc + '</span>' : '') +
          '</button>'
        : '',
  };
}
// Q78 Marks · Lyrics, under the title while you edit (it was in the top bar)
const sgEditSwitch = () =>
  '<div class="seg pk-seg wide sgseg sgedseg" role="tablist"><span class="pk-seg-ind" aria-hidden="true"></span>' +
  [
    ['annotate', 'Marks'], // Q03: Marks · Lyrics (U.sEdit stays 'annotate' inside the code)
    ['lyrics', 'Lyrics'],
  ]
    .map(
      (x) =>
        '<button role="tab" data-a="sgEditMode" data-v="' +
        x[0] +
        '" class="' +
        (U.sEdit === x[0] ? 'on' : '') +
        '" aria-selected="' +
        (U.sEdit === x[0]) +
        '">' +
        x[1] +
        '</button>'
    )
    .join('') +
  '</div>';
function songViewBar() {
  const sg = songById(U.songId);
  if (!sg) return { l: '', t: '', r: '' };
  const c = songControls(sg);
  if (U.sEdit) return { l: c.l, t: c.t, r: c.r };
  if (c.rec) return { l: '', t: '<span class="rechead">' + esc(c.rec) + '</span>', r: '', always: true };
  return {
    l: '<button class="circ glass" data-a="sgBack" aria-label="Back">' + ICON.back + '</button>',
    t: esc(songTitle(sg)),
    r: c.r,
  };
}
function songListBar() {
  if (U.sList) {
    const n = U.sSel.length,
      all = D.songs.length && n === D.songs.length;
    return {
      l: '<button class="txtbtn glass" data-a="sgSelAll">' + (all ? 'Deselect all' : 'Select all') + '</button>',
      t: n ? n + ' selected' : 'Select songs',
      r: '<button class="txtbtn glass tinted" data-a="sgListDone">Done</button>',
      always: true,
    };
  }
  return {
    l: '',
    t: 'Songs',
    r:
      (D.songs.length ? '<button class="txtbtn glass" data-a="sgListEdit">Edit</button>' : '') +
      '<button class="circ glass" data-a="sgNew" aria-label="New song">' +
      ICON.plus +
      '</button>',
  };
}
function scrSongView() {
  const sg = songById(U.songId);
  if (!sg) return '<div class="sgempty"><b>This song was deleted.</b></div>';
  return songBody(sg);
}
// Q78 the top of a song's page: its colour with its ribbon, its name, and its Takes button beside the pinned controls and ⋯.
// Editing the lyrics or marks has a plain top, and play-along drops the ribbon, so the words keep the screen
function songHead(sg) {
  if (U.sEdit) return '<h1>' + esc(songTitle(sg)) + '</h1>' + sgEditSwitch();
  if (SPAGE.here()) return SPAGE.headHTML(sg); // Q96
  const lyr = hasLyrics(sg),
    editing = lyr && CLOCK.editingHead(),
    recording = recHere(sg),
    lb = lyr ? '' : CLOCK.lenHTML(sg);
  return (
    '<section class="flood sghead2' +
    (ckHere() || editing || recording ? ' slim' : '') +
    '">' +
    (ckHere() || editing || recording ? '' : '<voice-ribbon place="songPage" of="' + esc(sg.id) + '"></voice-ribbon>') +
    (editing ? CLOCK.titleInput(sg) : '<h1>' + esc(songTitle(sg)) + '</h1>') +
    (lyr
      ? CLOCK.headHTML(sg, recording ? '' : TAKE.headBtn(sg))
      : (sg.artist || lb
          ? '<p class="sgart">' +
            esc(sg.artist || '') +
            (sg.artist && lb ? '<span aria-hidden="true"> · </span>' : '') +
            lb +
            '</p>' +
            CLOCK.lenFoot(sg)
          : '') + (recording ? '' : '<div class="ckrow">' + TAKE.headBtn(sg) + '</div>')) +
    STAGE_EDGE +
    '</section>'
  );
}
function songBody(sg) {
  const ed = U.sEdit,
    phone = !!SPAGE.here(); // Q96 its menus and dock hold the mode, the layer, and what Practise it lists
  let h = songHead(sg);
  if (!hasLyrics(sg))
    return (
      h +
      '<div class="sgempty">' +
      SGI.note +
      '<b>No lyrics yet</b>Paste the lyrics to label the sections and add marks.<div style="margin-top:18px"><button class="cta ink" data-a="sgAddLyrics" data-k="' +
      sg.id +
      '" style="max-width:260px;margin:0 auto">Add lyrics</button></div></div>' +
      (phone ? '' : practiceRow(sg))
    );
  if (phone) h += SPAGE.menusHTML(sg);
  else if (!ed)
    h +=
      '<div class="sgmodes' +
      (recHere(sg) ? ' locked" aria-disabled="true' : '') +
      '"><div class="seg pk-seg wide sgseg" role="tablist"><span class="pk-seg-ind" aria-hidden="true"></span>' +
      [
        ['practise', 'Practise'],
        ['recall', 'Recall'],
        ['perform', 'Perform'],
      ]
        .map(
          (x) =>
            '<button role="tab" data-a="sgMode" data-v="' +
            x[0] +
            '" class="' +
            (U.sMode === x[0] ? 'on' : '') +
            '" aria-selected="' +
            (U.sMode === x[0]) +
            '">' +
            x[1] +
            '</button>'
        )
        .join('') +
      '</div>' +
      (U.sMode === 'recall'
        ? '<button class="circ glass sgrbtn" id="sgrbtn" data-a="sgRMenu" aria-label="Recall options" aria-haspopup="menu">' +
          SGI.more +
          '</button>'
        : '') +
      '</div>' +
      // no tip line when the level changes, so the lyrics never move down (3.10.2)
      (U.sMode === 'recall' && U.sOrder === 'end' ? '<p class="sgsub">Working from the end.</p>' : '') +
      // Q03: the layer chips in Practise (one layer shows at a time)
      (U.sMode === 'practise' && !recHere(sg) ? sgLayerChips() : '');
  else
    h +=
      (ed === 'annotate' ? sgLayerChips() : '') +
      '<p class="sgsub">' +
      (ed === 'annotate'
        ? SG.pend
          ? 'Tap the word to move the mark to.'
          : 'Tap words to mark them. Hold a section to move it.'
        : 'Marked words are highlighted. If you change one, its mark is flagged to check.') +
      '</p>';
  if (ed === 'lyrics') return h + '<div class="lyside">' + lyricsEditHTML(sg) + '</div>';
  if (SG.drag)
    return (
      h +
      '<div class="creo">' +
      sg.order
        .map((x, i) => {
          const sec = sg.sections[x.sid];
          return (
            '<div class="crow" data-o="' +
            x.o +
            '"><span class="lab">' +
            esc(occLabel(sg, i)) +
            (uses(sg, x.sid) > 1 ? SGI.link : '') +
            '</span><span class="pv">' +
            esc((sec.lines[0] || []).join(' ')) +
            '</span>' +
            SGI.grip +
            '</div>'
          );
        })
        .join('') +
      '</div>'
    );
  const perf = U.sMode === 'perform' && !ed;
  h += '<div class="sgsong' + (perf ? ' perform' : '') + (ed ? ' editing' : '') + '">';
  if (perf && !phone) h += '<p class="sgbanner">' + sgPerfNote() + '</p>';
  const idx = sg.order.map((_, i) => i);
  if (recallOn() && U.sOrder === 'end') idx.reverse();
  idx.forEach((i) => (h += sgSection(sg, i)));
  h += '</div>';
  if (!ed && !rec && !hintLv() && !sg.order.some((x) => x.o === U.sSec))
    h += '<p class="sghint">Tap a section to record it</p>';
  if (!ed && !phone) h += practiceRow(sg);
  return h;
}
// Q03: Perform shows what Marks while playing allows
function sgPerfNote() {
  const mp = ckPrefs().marksPlaying;
  return mp === 'off'
    ? 'Marks hidden. Cues only.'
    : mp === 'breaths'
      ? 'Breaths and cues only.'
      : mkLayerName(MARKS.layer()) + ' marks, breaths and cues.';
}
function practiceRow(sg) {
  const n = takesOf(sg.id);
  return (
    secHead('Practise it') +
    '<div class="grp"><button class="row" data-zk="sgp:' +
    sg.id +
    '" data-push data-a="sgPractise" data-k="' +
    sg.id +
    '">' +
    songTile +
    '<span class="lbl">Song practice<small>' +
    (n ? n + ' saved take' + (n > 1 ? 's' : '') + ' · record another' : 'Record a take and note how it went') +
    '</small></span>' +
    chev +
    '</button>' +
    TRACK.row(sg) + // Q64 one row into the song hub: the track and the sheet music (track.js)
    SONGKEY.row(sg) + // Q39 the song key (key.js)
    '</div>'
  );
}

/* ===== Songs: sheets ===== */
const sgField = (id, lab, val, ph, extra) =>
  '<label class="sglab2" for="' +
  id +
  '">' +
  lab +
  '</label><input class="field" id="' +
  id +
  '" value="' +
  esc(val || '') +
  '" placeholder="' +
  esc(ph) +
  '" autocomplete="off" ' +
  (extra || '') +
  '>';
function songSheet(s) {
  const sd = U.sd || {},
    sg = songById(U.songId);
  if (s === 'sgNew') return newSongSheet();
  if (s === 'sgLabel') {
    const cur = sd.draft
      ? ((U.sDraft && U.sDraft.blocks && U.sDraft.blocks[sd.i]) || {}).label
      : sg && sg.sections && sg.sections[sd.k] && sg.sections[sd.k].label;
    if (!cur) return '';
    return sheetWrap(
      'Section label',
      '<div class="grp">' +
        SG_LABELS.map(
          (l) =>
            '<button class="row" data-a="sgPick" data-v="' +
            l +
            '"><span class="lbl' +
            (l === cur ? ' acc' : '') +
            '">' +
            l +
            '</span>' +
            (l === cur ? '<span class="acc">' + ICON.check + '</span>' : '') +
            '</button>'
        ).join('') +
        '</div>'
    );
  }
  // Q04 Key for this song: only the marks this song uses (the general key became the Marks guide's home)
  if (s === 'sgKey') return MKG.keySheet();
  if (s === 'sgTakeMenu' || s === 'sgTakeDel' || s === 'sgReview' || s === 'sgCmtMenu') return TAKE.sheet(sd, s);
  // 3.20 the length linked to the song's track
  if (s === 'sgLenUnlink')
    return confirmSheet(
      'Unlink from track?',
      'The song’s length will stop following its track. You can relink it later.',
      'Unlink',
      'sgLenUnlinkYes',
      sd.k || '',
      '',
      true
    );
  if (s === 'sgLenRelink') {
    const d = U.sDraft,
      w = sd.draft ? d && d.media && d.len : sg && sg.timing && sg.timing.len,
      L = sd.draft ? d && d.media && Math.round(d.media.r.dur) : sg && sg.track && Math.round(sg.track.dur);
    if (!w || !L) return '';
    return sheetWrap(
      'Relink to track?',
      '<p class="note">Your custom length ' +
        fmtLen(w) +
        ' will be replaced with ' +
        fmtLen(L) +
        '.</p><button class="cta" data-a="sgLenRelinkYes" data-k="' +
        esc(sd.k || '') +
        '">Relink</button><button class="ghost" data-a="close" data-v="cancel">Cancel</button>'
    );
  }
  if (!sg && s !== 'sgDel' && s !== 'sgPinFull' && s !== 'sgRename') return '';
  if (s === 'sgCue') {
    const sec = hasLyrics(sg) && sg.sections[sd.k];
    if (!sec) return '';
    return sheetWrap(
      'Expressive cue',
      '<p class="note">The feeling or intention for this section. Shown in Perform.</p><input class="field" id="sgCueIn" maxlength="200" value="' +
        esc(sec.cue) +
        '" placeholder="Open, hopeful" autocomplete="off"><div style="margin-top:14px"><button class="cta" data-a="sgSaveCue">Save cue</button></div>'
    );
  }
  if (s === 'sgUnlink') {
    const i = hasLyrics(sg) ? occIdx(sg, sd.k) : -1;
    if (i < 0) return '';
    return sheetWrap(
      'Unlink this section?',
      '<p class="note">' +
        esc(occLabel(sg, i)) +
        ' gets its own copy of the lyrics and marks. Changes to it will no longer affect the other ' +
        esc(sg.sections[sg.order[i].sid].label.toLowerCase()) +
        ' sections. This can’t be linked back.</p><button class="cta" data-a="sgDoUnlink">Unlink</button><button class="ghost" data-a="close" data-v="cancel">Cancel</button>'
    );
  }
  if (s === 'sgPinFull') {
    const w = songById(sd.k);
    if (!w) return '';
    return sheetWrap(
      'Unpin a song first',
      '<p class="note">You can pin up to ' +
        MAXPIN +
        ' songs. Unpin one to make room for “' +
        esc(songTitle(w)) +
        '”.</p><div class="grp">' +
        pinnedSongs()
          .map(
            (x) =>
              '<div class="row"><span class="lbl">' +
              esc(songTitle(x)) +
              '</span><button class="sgpill sm" data-a="sgSwapPin" data-k="' +
              x.id +
              '">Unpin</button></div>'
          )
          .join('') +
        '</div>'
    );
  }
  if (s === 'sgRename') {
    const r = songById(sd.k);
    if (!r) return '';
    return sheetWrap(
      'Rename song',
      sgField('sgRenIn', 'Title', r.name, 'Song title', 'maxlength="80" autocapitalize="words"') +
        sgField(
          'sgRenArt',
          'Artist (optional)',
          r.artist || '',
          'Who sings it',
          'maxlength="80" autocapitalize="words"'
        ) +
        '<div style="margin-top:16px"><button class="cta" data-a="sgSaveRename">Save</button></div>'
    );
  }
  if (s === 'sgDel') {
    const list = D.songs.filter((x) => (sd.ids || []).includes(x.id));
    if (!list.length) return '';
    const r = list.reduce((n, x) => n + takesOf(x.id), 0),
      one = list.length === 1;
    return sheetWrap(
      one ? 'Delete “' + esc(songTitle(list[0])) + '”?' : 'Delete ' + list.length + ' songs?',
      '<p class="note">' +
        (one ? 'Its' : 'Their') +
        ' lyrics' +
        (r ? ', marks and ' + r + ' recording' + (r > 1 ? 's' : '') : ' and marks') +
        ' will be deleted. Song practice already logged stays in Progress. This can’t be undone.</p><button class="cta red" data-a="sgDoDel">Delete' +
        (one ? '' : ' ' + list.length + ' songs') +
        '</button><button class="ghost" data-a="close" data-v="cancel">Cancel</button>',
      one ? 'Delete song' : 'Delete songs'
    );
  }
  return '';
}
// 3.20 the + sheet: Add media (a song's audio from Files, then the form) or Manually (the form as before). The
// picked file stays with the draft until Save, so cancelling leaves nothing behind
const sgBase = (n) =>
  String(n || '')
    .replace(/\.[^./]{1,5}$/, '')
    .replace(/\s+/g, ' ')
    .trim()
    .slice(0, 80);
const SG_LNK =
  '<svg class="i" viewBox="0 0 24 24"><path d="M10 14a4 4 0 005.66 0l3-3a4 4 0 00-5.66-5.66l-1 1"/><path d="M14 10a4 4 0 00-5.66 0l-3 3a4 4 0 005.66 5.66l1-1"/></svg>';
const SG_UNLNK =
  '<svg class="i" viewBox="0 0 24 24"><path d="M15.5 13.5l3-3a4 4 0 00-5.66-5.66l-1 1"/><path d="M8.5 10.5l-3 3a4 4 0 005.66 5.66l1-1"/><path d="M4 4l3 3M20 20l-3-3M9 3.5V5M3.5 9H5M15 20.5V19M20.5 15H19"/></svg>';
function sgLenRow(d) {
  const m = d.media,
    len = d.len,
    t = len ? fmtLen(len) : 'Add';
  let h = '<label class="sglab2">Length</label><div class="sglenrow">';
  if (m && d.lenLink && len)
    h +=
      '<button class="sglenv" data-a="sgAddLen" aria-label="Length ' +
      t +
      ', linked to the track. Tap to unlink">' +
      t +
      '<span class="lnk on">' +
      SG_LNK +
      '</span></button>';
  else {
    h += '<button class="sglenv" data-a="sgAddLen" aria-label="Length ' + t + '">' + t + '</button>';
    if (m && len)
      h +=
        '<button class="lnk off" data-a="sgAddRelink" aria-label="Relink to the track">' +
        SG_UNLNK +
        '</button><span class="sglenc">Custom · track is ' +
        fmtLen(Math.round(m.r.dur)) +
        '</span>';
  }
  h += '</div>';
  if (!m) h += '<p class="foot sglenf">Add a track later and its length can link to it.</p>';
  return h;
}
// Q65 whole seconds first, so 59.6 reads 1:00, not 0:00
const fmtLen = (s) => ((s = Math.round(s)), Math.floor(s / 60) + ':' + String(s % 60).padStart(2, '0'));
// Q41 (D09, D10) New song opens at the 45% stop on Add media, and grows to full once a file is picked, Manually is
// chosen, or it's the lyrics form (adding lyrics to a song, labelling sections)
function sgNewFull() {
  const d = U.sDraft;
  return !!d && (!!d.forId || d.step !== 1 || d.mode === 'manual' || !!d.media || !!d.melody);
}
function newSongSheet() {
  const d = U.sDraft;
  if (!d) return '';
  if (d.step === 1 && d.forId)
    return sheetWrap(
      'Add lyrics',
      sgField('sgTitle', 'Title', d.title, 'Song title', 'maxlength="80" autocapitalize="words"') +
        sgField('sgArtist', 'Artist (optional)', d.artist, 'Who sings it', 'maxlength="80" autocapitalize="words"') +
        '<label class="sglab2" for="sgLyr">Lyrics</label><textarea class="field sglyr" id="sgLyr" placeholder="Paste lyrics here. Leave a blank line between sections.">' +
        esc(d.text) +
        '</textarea><p class="foot">Labels like [Chorus] or Verse 2: start a new section. Blank lines split sections too.</p>' +
        (d.err ? '<p class="err">' + esc(d.err) + '</p>' : '') +
        '<div style="margin-top:14px"><button class="cta" data-a="sgSplit">Next</button></div>'
    );
  if (d.step === 1) {
    const media = d.mode !== 'manual';
    let h =
      '<div class="seg pk-seg wide sgaddseg" role="tablist" aria-label="How to add the song"><span class="pk-seg-ind" aria-hidden="true"></span>' +
      [
        ['media', 'Add media'],
        ['manual', 'Manually'],
      ]
        .map(
          (x) =>
            '<button role="tab" data-a="sgAddMode" data-v="' +
            x[0] +
            '" class="' +
            ((x[0] === 'media') === media ? 'on' : '') +
            '" aria-selected="' +
            ((x[0] === 'media') === media) +
            '">' +
            x[1] +
            '</button>'
        )
        .join('') +
      '</div>';
    if (media && d.reading)
      return sheetWrap(
        'New song',
        h +
          '<div class="sgdrop busy" role="status" aria-busy="true">' +
          SGI.wave +
          '<b>Reading the track…</b><span>' +
          esc(d.reading) +
          '</span></div>'
      );
    // Q42 a UG print being read for this song
    const mr = MELODY.reading();
    if (media && mr && mr.draft)
      return sheetWrap(
        'New song',
        h +
          '<div class="sgdrop busy melbusyd" role="status" aria-busy="true">' +
          SGI.sheet +
          '<b>Reading the print…</b><span>' +
          esc(MELODY.busyText()) +
          '</span></div><button class="ghost" data-a="melCancel">Cancel</button>'
      );
    if (media && !d.media && !d.melody)
      return sheetWrap(
        'New song',
        h +
          '<div class="sgtiles"><button class="sgway c-sky" data-a="sgAddPick"><i><voice-ribbon place="takeIcon" of="new"></voice-ribbon></i><b>Choose audio</b><span>MP3, M4A or WAV from Files</span></button>' +
          '<button class="sgway c-lilac" data-a="sgAddPdf"><i>' +
          SGI.sheet +
          '</i><b>Choose sheet music</b><span>A PDF from Ultimate Guitar. It fills in the title, artist, notes and key</span></button></div>' +
          '<p class="foot">The track and the print stay on this ' +
          deviceName() +
          ' and aren’t included in backups. You can paste the lyrics next, or later.</p>'
      );
    if (media && d.media)
      h +=
        '<p class="sgadded">' +
        ICON.check +
        '<span>' +
        esc(d.media.name) +
        ' added</span></p><button class="lnkbtn sgswap" data-a="sgAddPick">Choose a different file</button>';
    if (media && d.melody)
      h +=
        '<p class="sgadded">' +
        ICON.check +
        '<span>Sheet music · ' +
        esc(d.melody.name) +
        (d.melody.r && d.melody.r.tempo ? ' · tempo ' + d.melody.r.tempo + ' from the print' : '') + // Q57 offered, kept on Save
        '</span></p><button class="lnkbtn sgswap" data-a="sgAddPdf">Choose a different print</button>';
    if (media && !d.media)
      h += '<button class="lnkbtn sgswap" data-a="sgAddPick">Add the track too</button>';
    else if (media && !d.melody)
      h += '<button class="lnkbtn sgswap" data-a="sgAddPdf">Add sheet music too</button>';
    h +=
      sgField(
        'sgTitle',
        'Title',
        d.title,
        media && d.media ? sgBase(d.media.name) || 'Song title' : 'Song title',
        'maxlength="80" autocapitalize="words"'
      ) +
      sgField('sgArtist', 'Artist (optional)', d.artist, 'Who sings it', 'maxlength="80" autocapitalize="words"') +
      sgLenRow(media && d.media ? d : Object.assign({}, d, { media: null })) +
      '<label class="sglab2" for="sgLyr">Lyrics' +
      (media ? ' (optional)' : '') +
      '</label><textarea class="field sglyr" id="sgLyr" placeholder="Paste lyrics here. Leave a blank line between sections.">' +
      esc(d.text) +
      '</textarea><p class="foot">Labels like [Chorus] or Verse 2: start a new section. Blank lines split sections too.</p>' +
      (d.err ? '<p class="err">' + esc(d.err) + '</p>' : '') +
      '<div style="margin-top:14px"><button class="cta" data-a="sgSplit">' +
      (media && !(d.text || '').trim() ? 'Save song' : 'Next') +
      '</button></div>';
    return sheetWrap('New song', h);
  }
  const gc = d.blocks.filter((b) => b.guessed).length;
  let h =
    '<p class="note">Tap a label to change it. Exact repeats are linked, so you only add marks once.' +
    (gc ? ' Check the ' + gc + ' marked “Guessed”.' : '') +
    '</p>';
  d.blocks.forEach((b, i) => {
    h +=
      '<div class="blk"><div class="sghead"><span class="sgbtns"><button class="sglbl" data-a="sgBlockLabel" data-k="' +
      i +
      '">' +
      esc(b.label) +
      SGI.down +
      '</button>' +
      (b.guessed ? '<span class="guess">Guessed</span>' : '') +
      '</span><span class="shared">Block ' +
      (i + 1) +
      '</span></div><pre>' +
      esc(b.text) +
      '</pre>' +
      (b.doubled
        ? '<p class="foot" style="margin:6px 0 0">Split from a section that repeated itself, so it plays twice.</p>'
        : '') +
      (b.match != null
        ? '<div class="match"><span>Same words as block ' +
          (b.match + 1) +
          '</span><button class="sgpill sm' +
          (b.linked ? ' blue' : '') +
          '" data-a="sgLink" data-k="' +
          i +
          '" aria-pressed="' +
          b.linked +
          '">' +
          SGI.link +
          (b.linked ? 'Linked' : 'Link') +
          '</button></div>'
        : '') +
      '</div>';
  });
  h +=
    '<div style="margin-top:16px"><button class="cta" data-a="sgSave">Save song</button></div><button class="ghost" data-a="sgBackStep">Back</button>';
  return sheetWrap(
    'Label sections',
    h,
    'Label sections',
    '<button class="shbtn glass ok" data-a="sgSave" aria-label="Save song">' + ICON.check + '</button>'
  );
}

/* ===== Songs: editing ===== */
function sgSnap() {
  const sg = songById(U.songId);
  if (!sg) return;
  SG.undo.push(JSON.stringify(sg));
  if (SG.undo.length > 40) SG.undo.shift();
}
/* ===== Songs: marking words (Q03) =====
   SG.sel = {o, sid, li, w0, w1, a}: the selected words, one line of one place in the song (a is the word the selection
   grew from). Repeats of a linked section show the same marks, so the same words light up in every copy. */
function sgSecOf(sel) {
  const sg = songById(U.songId);
  return sel && hasLyrics(sg) && sg.sections[sel.sid] ? sg.sections[sel.sid] : null;
}
// after a change on a linked section: its repeats pulse once, and the first time a toast says so
function sgLinked(sel) {
  const sg = songById(U.songId);
  if (!sg || uses(sg, sel.sid) < 2) return;
  SG.pulse = Object.assign({}, sel);
  setTimeout(() => (SG.pulse = null), 950);
  if (!SG.told) {
    SG.told = true;
    const n = uses(sg, sel.sid) - 1;
    setTimeout(() => toast('Also updated in ' + n + ' linked section' + (n > 1 ? 's' : '')), 2000);
  }
}
// tap a word: select it; another word on the same line extends the selection to it; a word inside a selection of
// several starts again from it; the only selected word clears it; a word on another line starts a new selection
function selectWord(w) {
  const sg = songById(U.songId);
  if (!hasLyrics(sg) || !sg.sections[w.sid]) return;
  if (SG.pend) {
    const pm = SG.pend,
      src = sg.sections[pm.sid],
      op = src && MARKS.live(src.held).find((x) => x.id === pm.id);
    SG.pend = null;
    if (op) {
      sgSnap();
      const dst = sg.sections[w.sid];
      src.held = src.held.filter((x) => x !== op);
      MARKS.mirror(src);
      // Q15: the moved mark keeps its own extra fields (`ext`)
      const r = MARKS.add(dst, { li: w.li, w0: w.wi, w1: w.wi }, op.type, op.opt, op.text, op);
      if (r) r.m.id = op.id;
      const m = op;
      save();
      SG.sel = { o: w.o, sid: w.sid, li: w.li, w0: w.wi, w1: w.wi, a: w.wi };
      if (m.L !== 'note' && m.L !== MARKS.layer()) MARKS.setLayer(m.L);
      rerender();
      toast('Mark moved');
      return;
    }
  }
  const s = SG.sel,
    wi = w.wi;
  if (s && s.o === w.o && s.li === w.li) {
    if (s.w0 === s.w1 && s.w0 === wi) SG.sel = null;
    else if (wi >= s.w0 && wi <= s.w1) SG.sel = Object.assign({}, s, { w0: wi, w1: wi, a: wi });
    else SG.sel = Object.assign({}, s, { w0: Math.min(s.w0, wi), w1: Math.max(s.w1, wi) });
  } else SG.sel = { o: w.o, sid: w.sid, li: w.li, w0: wi, w1: wi, a: wi };
  MK.open = null;
  MK.err = '';
  rerender();
}
// the marks sheet's own state: the mark whose options are open, a message under the text field
const MK = { open: null, err: '' };
// "Added Peak" with Undo (the same toast as Song Clock's nudges)
function mkUndoToast(text, undo) {
  ckToast(text, () => {
    undo();
    save();
    rerender();
    toast('Undone');
  });
}
// add a mark to the selection (from the sheet)
function mkPut(type, opt, text) {
  const sel = SG.sel,
    sec = sgSecOf(sel);
  if (!sec) return;
  if (mkNeedsText(type, opt) && !(text || '').trim()) {
    MK.err = 'Type something first';
    return rerender();
  }
  sgSnap();
  const r = MARKS.add(sec, sel, type, opt, text);
  save();
  MK.open = null;
  MK.err = '';
  sgLinked(sel);
  MARKS.fresh = r.m.id;
  rerender();
  setTimeout(() => (MARKS.fresh = null), 50);
  const sid = sel.sid;
  mkUndoToast('Added ' + MK_DEF[type].n, () => {
    const s2 = songById(U.songId),
      c = s2 && s2.sections[sid];
    if (!c) return;
    c.marks = c.marks.filter((x) => x.id !== r.m.id).concat(r.gone);
    MARKS.mirror(c);
  });
}
function sgEndEdit(quiet) {
  let f = 0;
  if (U.sEdit === 'lyrics') f = applyLyrics();
  U.sEdit = null;
  SG.sel = null;
  SG.pend = null;
  SG.drag = null;
  save();
  if (!quiet) {
    const c = checkCount(songById(U.songId));
    toast(c ? c + ' mark' + (c > 1 ? 's' : '') + ' to check' : 'Changes saved');
  }
  return f;
}
// the + sheet's typed fields, kept in the draft before it's drawn again
function sgReadDraft() {
  const d = U.sDraft;
  if (!d) return;
  const v = (id) => ($(id) ? $(id).value : null);
  if (v('sgTitle') != null) d.title = v('sgTitle');
  if (v('sgArtist') != null) d.artist = v('sgArtist');
  if (v('sgLyr') != null) d.text = v('sgLyr');
}
// 3.20: relink a song's length to its track (asking first if they differ)
function sgRelink(sg, ok) {
  if (!sg || !sg.track) return;
  const L = Math.round(sg.track.dur);
  if (!(L > 0) || L > CK_MAXLEN) return;
  const len = sg.timing && sg.timing.len;
  if (!ok && len && len !== L) {
    U.sheet = 'sgLenRelink';
    U.sd = { k: sg.id };
    return rerender();
  }
  if (!sg.timing) sg.timing = { len: null, est: false, slots: {} };
  sg.timing.len = L;
  sg.timing.lenLink = true;
  save();
  rerender();
  toast('Relinked to track');
}
async function sgSaveDraft() {
  const d = U.sDraft;
  if (!d || !d.blocks || (!d.blocks.length && !((d.media || d.melody) && d.mode !== 'manual'))) return;
  if (d.saving) return;
  const lyr = d.blocks.length ? buildLyrics(d.blocks) : {},
    media = !d.forId && d.mode !== 'manual' ? d.media : null,
    // 3.20: a blank title uses the file's name, so a song is never nameless
    title = titleCase(d.title) || (media && sgBase(media.name)) || (d.melody && d.melody.name) || 'Untitled song',
    artist = titleCase(d.artist);
  let sg = d.forId && songById(d.forId);
  const fresh = !sg;
  if (sg) Object.assign(sg, { name: title, artist, original: d.text }, lyr);
  else {
    sg = Object.assign(
      { id: 'g_' + Date.now().toString(36), name: title, artist, added: Date.now(), pinned: false },
      d.text && d.blocks.length ? { original: d.text } : {},
      lyr
    );
    // the picked audio goes into vocalTracks only now, on Save
    if (media) {
      d.saving = true;
      try {
        await TRACK.attach(sg, media.file, media.r);
      } catch (e) {
        d.saving = false;
        return toast('Couldn’t save the track. Storage may be full.');
      }
      d.saving = false;
      if (U.sDraft !== d) return; // closed meanwhile: nothing is kept
    }
    // the length as set on the sheet: linked to the track, or the song's own
    if (d.len) {
      if (!sg.timing) sg.timing = { len: null, est: false, slots: {} };
      sg.timing.len = d.len;
      if (media && d.lenLink && d.len === Math.round(media.r.dur)) sg.timing.lenLink = true;
      else delete sg.timing.lenLink;
    } else if (sg.timing) delete sg.timing.lenLink;
    D.songs.push(sg);
    // Q42 the print read for it: the score, then the song's note (the print last)
    if (d.melody && !d.forId && d.mode !== 'manual') {
      d.saving = true;
      await MELODY.attachDraft(sg, d.melody);
      d.saving = false;
    }
  }
  save();
  // 3.15: a new song's sheet shrinks into its row in Songs, then the row opens the song (iPhone, motion on)
  const sh = fresh ? ZOOM.sheetShot() : null;
  if (sh) HOST.drop(); // Q41 the kit's sheet goes at once: its still copy shrinks into the row instead
  U.sDraft = null;
  U.sheet = null;
  U.sd = {};
  U.sFocus = false;
  U.sq = '';
  if (sh) {
    go(() => {
      U.tab = 'songs';
      U.view = null;
    });
    toast('Song saved');
    const id = sg.id;
    ZOOM.sheetInto(sh, 'sg:' + id, () => {
      if (U.sheet || U.view || U.tab !== 'songs') return; // something else happened meanwhile
      ZOOM.arm(document.querySelector('#app [data-zk="sg:' + id + '"]'));
      openSong(id);
    });
    return;
  }
  openSong(sg.id);
  toast(d.forId ? 'Lyrics added' : 'Song saved');
}
function togglePin(id) {
  const s = songById(id);
  if (!s) return;
  if (!s.pinned && D.songs.filter((x) => x.pinned).length >= MAXPIN) {
    U.sheet = 'sgPinFull';
    U.sd = { k: id };
    rerender();
    return;
  }
  DET.arm();
  s.pinned = !s.pinned;
  save();
  rerender();
  toast(s.pinned ? 'Pinned' : 'Unpinned');
}
async function deleteSongs(ids) {
  stopPlayback();
  DET.arm();
  D.songs = D.songs.filter((x) => !ids.includes(x.id));
  save();
  for (const t of TAKES.filter((t) => ids.includes(t.songId))) await delTake(t.id);
  await TRACK.forget(ids); // 3.19: a deleted song's track goes from this device too
  await MELODY.forget(ids); // Q42: and its sheet music score and print
  if (X && ids.includes(X.song) && !rec) {
    X.song = null;
    saveDraft();
  }
  await refreshTakes();
  U.sSel = [];
  if (!D.songs.length) U.sList = false;
  if (ids.includes(U.songId)) {
    U.songId = null;
    U.sEdit = null;
    if (U.view === 'lyr') U.view = null;
  }
  U.sheet = null;
  U.sd = {};
  rerender();
  toast(ids.length > 1 ? ids.length + ' songs deleted' : 'Song deleted');
}
// ends the search: the whole list comes back, and the field is drawn empty
function endSearch() {
  U.sFocus = false;
  U.sq = '';
  rerender();
}
function startSearch() {
  const i = $('sgqi');
  if (i) i.focus({ preventScroll: true });
}
// Q77 the field takes the focus: on the iPhone, recent searches show until you type, and Cancel beside the field. Only
// the list is drawn again, so the field and the keyboard stay
document.addEventListener('focusin', (e) => {
  if (e.target.id !== 'sgqi' || split() || U.sFocus) return;
  U.sFocus = true;
  SG.ctx = null;
  SG.sortMenu = false;
  e.target.closest('.sgqrow').classList.add('on');
  updateSongList();
  window.scrollTo(0, 0);
});
// a tab chosen while searching songs ends the search first
function sgTabTap(v) {
  if (U.sFocus && !split()) {
    U.sFocus = false;
    U.sq = '';
    if (v === 'songs') {
      rerender();
      return true;
    }
  }
  if (U.sEdit && (v !== 'songs' || U.view === 'lyr')) sgEndEdit(true);
  return false;
}

/* ===== Songs: actions (data-a="sg…") ===== */
const SG_ACT = {
  sgOpen(el, v, k) {
    if (searching()) addRecent(U.sq);
    openSong(k, v);
  },
  sgAll() {
    U.clock = false;
    go(() => {
      U.tab = 'songs';
      U.view = null;
    });
  },
  sgBack() {
    if (U.sEdit) sgEndEdit(true);
    const r = U.sRet;
    U.sRet = null;
    go(() => {
      U.view = null;
      U.tab = r || 'songs';
    });
  },
  sgToggle(el, v, k) {
    const i = U.sSel.indexOf(k);
    if (i < 0) U.sSel.push(k);
    else U.sSel.splice(i, 1);
    rerender();
  },
  sgListEdit() {
    U.sList = true;
    U.sSel = [];
    U.sFocus = false;
    U.sq = '';
    SG.ctx = null;
    rerender();
  },
  sgListDone() {
    U.sList = false;
    U.sSel = [];
    rerender();
  },
  sgSelAll() {
    U.sSel = U.sSel.length === D.songs.length ? [] : D.songs.map((x) => x.id);
    rerender();
  },
  sgLPin() {
    const ids = U.sSel.filter(songById);
    if (!ids.length) return;
    const ap = ids.every((id) => songById(id).pinned);
    if (!ap && D.songs.filter((x) => x.pinned || ids.includes(x.id)).length > MAXPIN)
      return toast('You can pin up to ' + MAXPIN + ' songs');
    ids.forEach((id) => (songById(id).pinned = !ap));
    save();
    U.sList = false;
    U.sSel = [];
    rerender();
    toast(ap ? 'Unpinned' : 'Pinned');
  },
  sgLDel() {
    if (!U.sSel.length) return;
    U.sheet = 'sgDel';
    U.sd = { ids: U.sSel.slice() };
    rerender();
  },
  sgPinRow(el, v, k) {
    sgCloseSwipes();
    togglePin(k);
  },
  sgDelRow(el, v, k) {
    sgCloseSwipes();
    U.sheet = 'sgDel';
    U.sd = { ids: [k] };
    rerender();
  },
  sgDoDel() {
    deleteSongs((U.sd && U.sd.ids) || []);
  },
  sgSwapPin(el, v, k) {
    const a = songById(k),
      b = songById(U.sd && U.sd.k);
    DET.arm();
    if (a) a.pinned = false;
    if (b) b.pinned = true;
    save();
    U.sheet = null;
    U.sd = {};
    rerender();
    toast('Pinned');
  },
  sgCtxClose() {
    SG.ctx = null;
    rerender();
  },
  sgCtxPin() {
    const id = SG.ctx;
    SG.ctx = null;
    togglePin(id);
  },
  sgCtxRename() {
    const id = SG.ctx;
    SG.ctx = null;
    U.sheet = 'sgRename';
    U.sd = { k: id, focus: 'sgRenIn' };
    rerender();
  },
  sgCtxDel() {
    const id = SG.ctx;
    SG.ctx = null;
    U.sheet = 'sgDel';
    U.sd = { ids: [id] };
    rerender();
  },
  sgSaveRename() {
    const r = songById(U.sd && U.sd.k),
      t = titleCase(($('sgRenIn') || {}).value),
      a = titleCase(($('sgRenArt') || {}).value);
    if (r && t) {
      r.name = t;
      r.artist = a;
      save();
    }
    U.sheet = null;
    U.sd = {};
    rerender();
    if (r && t) toast('Saved');
  },
  sgSortMenu() {
    SG.sortMenu = true;
    rerender();
  },
  sgSortClose() {
    SG.sortMenu = false;
    rerender();
  },
  sgSetSort(el, v) {
    DET.arm({ stagger: true });
    if (SG_SORTS[v]) {
      sgp().sort = v;
      saveSGP();
    }
    SG.sortMenu = false;
    rerender();
  },
  sgSearchEnd() {
    endSearch();
  },
  sgQClear() {
    U.sq = '';
    document.querySelectorAll('.sgq').forEach((i) => (i.value = ''));
    updateSongList();
    const i = $('sgqi');
    if (i) i.focus();
  },
  sgRecent(el, v) {
    U.sq = v;
    const i = $('sgqi');
    if (i) {
      i.value = v;
      i.blur();
    }
    updateSongList();
  },
  sgRmRecent(el, v) {
    sgp().recent = sgp().recent.filter((r) => r !== v);
    saveSGP();
    updateSongList();
  },
  sgClearRecent() {
    sgp().recent = [];
    saveSGP();
    updateSongList();
  },
  sgNew() {
    // 3.20: one door, two ways in: Add media (the default) or Manually
    U.sDraft = { step: 1, mode: 'media', title: '', artist: '', text: '', len: null, lenLink: false, media: null };
    U.sheet = 'sgNew';
    U.sd = {};
    SG.ctx = null;
    rerender();
  },
  sgAddMode(el, v) {
    const d = U.sDraft;
    if (!d || d.mode === v) return;
    sgReadDraft();
    d.mode = v === 'manual' ? 'manual' : 'media';
    if (d.mode === 'manual' && d.lenLink) d.lenLink = false; // Manually has no track to follow
    if (d.mode === 'media' && d.media && d.len === Math.round(d.media.r.dur)) d.lenLink = true;
    segPick(el);
    rerender();
  },
  sgAddPick() {
    sgReadDraft();
    if (rec) return toast('Stop recording first');
    TRACK.pick('draft');
  },
  // a file read for the draft: the form opens with the length linked to it. Metadata isn't trusted, so the title
  // and artist stay as they were (empty to start); a blank title becomes the file's name on Save
  sgMedia(file, r) {
    const d = U.sDraft;
    if (!d) return;
    const L = Math.round(r.dur);
    d.media = { file, r, name: String(file.name || 'Track') };
    d.mode = 'media';
    if (L > 0 && L <= CK_MAXLEN) {
      d.len = L;
      d.lenLink = true;
    }
    d.err = '';
    U.sheet = 'sgNew';
    rerender();
  },
  sgAddLen(el) {
    const d = U.sDraft;
    if (!d) return;
    sgReadDraft();
    if (d.mode !== 'manual' && d.media && d.lenLink) {
      U.sheet = 'sgLenUnlink';
      U.sd = { draft: true, ret: { sheet: 'sgNew', sd: {} } };
      return rerender();
    }
    ckPick(el, d.len || (d.media ? Math.round(d.media.r.dur) : 210), (v) => {
      d.len = v > 0 ? v : null;
      d.lenLink = !!(d.media && d.mode !== 'manual' && d.len === Math.round(d.media.r.dur));
      rerender();
    });
  },
  sgAddRelink() {
    const d = U.sDraft;
    if (!d || !d.media) return;
    sgReadDraft();
    const L = Math.round(d.media.r.dur);
    if (d.len && d.len !== L) {
      U.sheet = 'sgLenRelink';
      U.sd = { draft: true, ret: { sheet: 'sgNew', sd: {} } };
      return rerender();
    }
    d.len = L;
    d.lenLink = true;
    rerender();
    toast('Relinked to track');
  },
  // 3.20 the length linked to the track: unlink (then the picker), or relink
  sgLenUnlinkYes() {
    const sd = U.sd || {};
    if (sd.draft) {
      const d = U.sDraft;
      if (!d) return;
      d.lenLink = false;
      U.sheet = 'sgNew';
      U.sd = {};
      rerender();
      const b = document.querySelector('#layer [data-a=sgAddLen]');
      ckPick(b, d.len || 210, (v) => {
        d.len = v > 0 ? v : null;
        rerender();
      });
      return;
    }
    const sg = songById(sd.k);
    U.sheet = null;
    U.sd = {};
    if (!sg || !sg.timing) return rerender();
    delete sg.timing.lenLink;
    save();
    rerender();
    const b = document.querySelector('#app .cklen, #app [data-a=ckLen]');
    ckPick(b, sg.timing.len || 210, (v) => ckSetLen(sg, v));
  },
  sgLenRelinkYes() {
    const sd = U.sd || {};
    if (sd.draft) {
      const d = U.sDraft;
      if (d && d.media) {
        d.len = Math.round(d.media.r.dur);
        d.lenLink = true;
      }
      U.sheet = 'sgNew';
      U.sd = {};
      rerender();
      return toast('Relinked to track');
    }
    U.sheet = null;
    U.sd = {};
    sgRelink(songById(sd.k), true);
  },
  sgAddLyrics(el, v, k) {
    const s = songById(k);
    if (!s) return;
    U.sDraft = { step: 1, title: s.name, artist: s.artist || '', text: '', forId: k };
    U.sheet = 'sgNew';
    U.sd = { focus: 'sgLyr' };
    rerender();
  },
  sgSplit() {
    const d = U.sDraft;
    if (!d) return;
    sgReadDraft();
    const b = splitBlocks(d.text);
    // 3.20: a song added from its audio can be saved without lyrics, to paste later
    if (!b.length && !d.forId && d.mode !== 'manual' && (d.media || d.melody)) {
      d.blocks = [];
      return sgSaveDraft();
    }
    if (!b.length) {
      d.err = 'Paste some lyrics first.';
      return rerender();
    }
    d.err = '';
    d.blocks = b;
    d.step = 2;
    rerender();
    const sh = document.querySelector('.sheet');
    if (sh) sh.scrollTop = 0;
  },
  sgBackStep() {
    if (U.sDraft) U.sDraft.step = 1;
    rerender();
  },
  sgBlockLabel(el, v, k) {
    U.sheet = 'sgLabel';
    U.sd = { i: +k, draft: true, ret: { sheet: 'sgNew', sd: {} } };
    rerender();
  },
  sgLink(el, v, k) {
    const b = U.sDraft && U.sDraft.blocks[+k];
    if (b) b.linked = !b.linked;
    rerender();
  },
  sgSave() {
    sgSaveDraft();
  },
  // Q05 a suggested breath becomes a real Breath mark on the line's last word, with Undo
  sgSugBr(el) {
    const sg = songShown(),
      sid = el.dataset.k,
      li = +el.dataset.li,
      sec = sg && sg.sections[sid];
    if (!sec || !sec.lines[li] || U.sEdit !== 'annotate') return;
    const n = sec.lines[li].length,
      was = JSON.stringify(sg.timing || null);
    sgSnap();
    const r = MARKS.add(sec, { sid, li, w0: n - 1, w1: n - 1 }, 'breath', '', '');
    CLOCK.clearSb(sg, sid, li);
    save();
    MARKS.fresh = r.m.id;
    rerender();
    setTimeout(() => (MARKS.fresh = null), 50);
    mkUndoToast('Added Breath', () => {
      const s2 = songById(sg.id),
        c = s2 && s2.sections[sid];
      if (!c) return;
      c.marks = c.marks.filter((x) => x.id !== r.m.id).concat(r.gone);
      MARKS.mirror(c);
      const t = JSON.parse(was);
      if (t) s2.timing = t;
    });
  },
  sgSec(el, v, k) {
    if (rec || U.sEdit) return;
    U.sSec = U.sSec === k ? null : k;
    sgRefocus();
  },
  // Marks on a focused section: Annotate, scrolled to that section
  sgMarks(el, v, k) {
    if (rec) return toast('Stop recording first');
    SG_ACT.sgEdit();
    if (U.sEdit) scrollToSec(k);
  },
  sgRec(el, v, k) {
    const sg = songShown();
    if (!hasLyrics(sg) || occIdx(sg, k) < 0) return;
    if (rec) return toast('Stop recording first');
    if (U.sEdit) return;
    stopPlayback();
    U.sheet = null;
    U.sd = {};
    U.sSec = k;
    startRec({ songId: sg.id, o: k });
  },
  sgStop() {
    stopRec();
  },
  sgMode(el, v) {
    if (rec) return;
    const menu = !!SPAGE.here(); // Q96 picked from a menu, so there's no knob to wait for
    SPAGE.closeMenu();
    if (U.sMode === v) return void (menu && rerender());
    if (!menu) segPick(el);
    U.sMode = v;
    U.sSec = null;
    SG.rMenu = SG.hMenu = false;
    if (v === 'recall') {
      // Recall always starts with the full lyrics, from the start
      U.sHint = 0;
      U.sOrder = 'start';
    }
    if (menu) rerender();
    else setTimeout(rerender, 180);
  },
  sgHint(el, v) {
    const n = Math.max(0, Math.min(SG_HINTS.length - 1, (U.sHint || 0) + +v));
    if (n === U.sHint) return;
    const was = DET.hxSnap();
    U.sHint = n;
    rerender();
    hxFadeIn();
    DET.hxWave(was);
  },
  sgHMenu() {
    SG.hMenu = true;
    rerender();
  },
  sgSetHint(el, v) {
    const was = DET.hxSnap();
    U.sHint = Math.max(0, Math.min(SG_HINTS.length - 1, +v || 0));
    SG.hMenu = false;
    rerender();
    hxFadeIn();
    DET.hxWave(was);
  },
  sgRMenu() {
    SG.rMenu = true;
    rerender();
  },
  sgMClose() {
    SG.rMenu = SG.hMenu = false;
    rerender();
  },
  sgOrder(el, v) {
    U.sOrder = v === 'end' ? 'end' : 'start';
    SG.rMenu = false;
    rerender();
    window.scrollTo({ top: 0, behavior: 'smooth' });
  },
  sgAnywhere() {
    const sg = songShown();
    SG.rMenu = false;
    if (!hasLyrics(sg)) return rerender();
    const o = sg.order[Math.floor(Math.random() * sg.order.length)].o;
    rerender();
    scrollToSec(o);
    const el = document.querySelector('.sgsec[data-o="' + o + '"]');
    if (el) {
      el.classList.add('flash');
      setTimeout(() => el.classList.remove('flash'), 1400);
    }
    toast('Start from ' + occLabel(sg, occIdx(sg, o)));
  },
  sgKey() {
    U.sheet = 'sgKey';
    U.sd = {};
    rerender();
  },
  sgEdit() {
    if (!hasLyrics(songById(U.songId))) return;
    if (rec) return toast('Stop recording first');
    U.sSec = null;
    U.sEdit = 'annotate';
    SG.sel = null;
    SG.undo = [];
    SG.pend = null;
    SG.told = false;
    rerender();
  },
  sgEditMode(el, v) {
    if (U.sEdit === v) return;
    let f = 0;
    if (U.sEdit === 'lyrics') f = applyLyrics();
    segPick(el);
    U.sEdit = v;
    SG.sel = null;
    SG.pend = null;
    setTimeout(rerender, 180);
    if (f) toast(f + ' mark' + (f > 1 ? 's' : '') + ' to check');
  },
  sgDone() {
    sgEndEdit(false);
    rerender();
  },
  sgUndo() {
    if (U.sEdit === 'lyrics') applyLyrics();
    if (!SG.undo.length) return;
    const prev = JSON.parse(SG.undo.pop()),
      i = D.songs.findIndex((s) => s.id === prev.id);
    if (i > -1) D.songs[i] = prev;
    save();
    SG.sel = null;
    SG.noSync = true; // the editors on screen still show the text being undone
    rerender();
    toast('Undone');
  },
  sgWord(el) {
    selectWord({ o: el.dataset.o, sid: el.dataset.k, li: +el.dataset.li, wi: +el.dataset.wi });
  },
  // Q03 the layer chips: switch layer in place, keeping the line you're looking at where it is
  mkLayer(el, v) {
    const menu = !!SPAGE.here(); // Q96
    SPAGE.closeMenu();
    if (!MK_BY[v] || v === MARKS.layer()) return void (menu && rerender());
    const under = Math.max(90, SPAGE.floor()),
      anchor =
        document.querySelector('.w.on') ||
        [...document.querySelectorAll('#app .sgl')].find((l) => l.getBoundingClientRect().top >= under);
    const line = anchor && (anchor.closest('.sgl') || anchor),
      key = line && line.dataset.o + '|' + line.dataset.li,
      y0 = line ? line.getBoundingClientRect().top : 0;
    MARKS.setLayer(v);
    MK.open = null;
    MK.err = '';
    CK.sig = '';
    rerender();
    if (key) {
      const [o, li] = key.split('|'),
        l2 = document.querySelector('.sgl[data-o="' + o + '"][data-li="' + li + '"]');
      if (l2) window.scrollBy(0, l2.getBoundingClientRect().top - y0);
    }
  },
  // a mark button in the sheet: added at once, or its options shown underneath (tap again to close them)
  mkPick(el, v) {
    const d = MK_DEF[v];
    if (!d || !SG.sel) return;
    if (!d.opts.length && !mkTakesText(v, '')) return mkPut(v, '', '');
    MK.open = MK.open && MK.open.type === v ? null : { type: v, opt: d.opts.length ? null : '' };
    MK.err = '';
    rerender();
    sgFocusMk();
  },
  // an option chip: added at once, or its text field shown
  mkOpt(el, v) {
    const o = MK.open;
    if (!o) return;
    if (!mkTakesText(o.type, v)) return mkPut(o.type, v, '');
    o.opt = v;
    MK.err = '';
    rerender();
    sgFocusMk();
  },
  mkText() {
    const o = MK.open;
    if (!o || o.opt == null) return;
    mkPut(o.type, o.opt, (($('mkIn') || {}).value || '').trim());
  },
  // remove a mark from "On these words"
  mkRm(el, v) {
    const sec = sgSecOf(SG.sel);
    if (!sec) return;
    sgSnap();
    const m = MARKS.remove(sec, v);
    if (!m) return;
    save();
    sgLinked(SG.sel);
    rerender();
    const sid = SG.sel.sid;
    mkUndoToast('Removed ' + MK_DEF[m.type].n, () => {
      const s2 = songById(U.songId),
        c = s2 && s2.sections[sid];
      if (!c) return;
      c.marks = c.marks.concat(m);
      MARKS.mirror(c);
    });
  },
  // a mark flagged after a lyric edit: it's right where it is
  mkKeep(el, v) {
    const sec = sgSecOf(SG.sel),
      m = sec && sec.marks.find((x) => x.id === v);
    if (!m) return;
    sgSnap();
    delete m.check;
    delete m.was;
    MARKS.mirror(sec);
    save();
    rerender();
  },
  mkClear() {
    SG.sel = null;
    MK.open = null;
    MK.err = '';
    rerender();
  },
  sgOMove(el, v, k) {
    SG.pend = { sid: k, id: v };
    SG.sel = null;
    rerender();
    toast('Tap a word to move it to');
  },
  sgORemove(el, v, k) {
    const sg = songById(U.songId),
      s = hasLyrics(sg) && sg.sections[k];
    if (!s) return;
    sgSnap();
    s.held = (s.held || []).filter((x) => x.id !== v);
    MARKS.mirror(s);
    save();
    rerender();
  },
  sgCue(el, v, k) {
    SG.sel = null;
    U.sheet = 'sgCue';
    U.sd = { k, focus: 'sgCueIn' };
    rerender();
  },
  sgSaveCue() {
    const sg = songById(U.songId),
      sec = hasLyrics(sg) && sg.sections[U.sd.k];
    if (sec) {
      sgSnap();
      sec.cue = (($('sgCueIn') || {}).value || '').trim().slice(0, 200);
      save();
    }
    closeSheet();
  },
  sgLabel(el, v, k) {
    const f = applyLyrics();
    U.sheet = 'sgLabel';
    U.sd = { k };
    rerender();
    if (f) toast(f + ' mark' + (f > 1 ? 's' : '') + ' to check');
  },
  sgPick(el, v) {
    const sd = U.sd || {};
    if (sd.draft) {
      const b = U.sDraft && U.sDraft.blocks[sd.i];
      if (b) {
        b.label = v;
        b.guessed = false;
      }
    } else {
      const sg = songById(U.songId),
        sec = hasLyrics(sg) && sg.sections[sd.k];
      if (sec) {
        sgSnap();
        sec.label = v;
        save();
      }
    }
    closeSheet();
  },
  sgUnlink(el, v, k) {
    SG.sel = null;
    U.sheet = 'sgUnlink';
    U.sd = { k };
    rerender();
  },
  sgDoUnlink() {
    const sg = songById(U.songId),
      x = hasLyrics(sg) && sg.order.find((y) => y.o === U.sd.k);
    if (x) {
      sgSnap();
      const sid = sgId('x');
      sg.sections[sid] = JSON.parse(JSON.stringify(sg.sections[x.sid]));
      x.sid = sid;
      save();
    }
    U.sheet = null;
    U.sd = {};
    rerender();
    if (x) toast('Unlinked');
  },
  sgPractise(el, v, k) {
    if (X && !isSong()) return toast('Finish or discard your session first');
    if (rec) return toast('Stop recording first');
    if (U.sEdit) sgEndEdit(true);
    if (!X) newSong();
    stopPlayback();
    X.song = k;
    saveDraft();
    // Q50 Back returns to the page it was opened from (the song page), not Today
    U.spFrom = U.view === 'lyr' ? { tab: U.tab, view: 'lyr' } : null;
    go(() => {
      U.view = 'song';
    });
  },
};

/* ===== Songs: after drawing ===== */
// Q51 the old Songs search bar (#sgbar, its shrunk tab bar and the --kb lift) is retired: the dock's field took its place
function sgEnsure() {
  if ($('slayer')) return;
  const l = document.createElement('div');
  l.id = 'slayer';
  document.body.appendChild(l);
}
function mkCapHTML() {
  return (
    '<div class="mkcap glass" id="mkcap" role="status">' +
    (SG.pend
      ? 'Tap the word to move the mark to'
      : // Q04: the capsule's door to the Marks guide
        'Select words to mark<button class="mkcapl" data-a="gdOpen" data-v="home">Marks guide</button>') +
    '</div>'
  );
}
function mkSheetHTML(sg) {
  const sel = SG.sel,
    sec = sg.sections[sel.sid];
  if (!sec || !sec.lines[sel.li]) return '';
  const L = MARKS.layer(),
    words = sec.lines[sel.li].slice(sel.w0, sel.w1 + 1).join(' '),
    on = MARKS.onSel(sec, sel, L),
    o = MK.open;
  let h =
    '<div class="mksheet glass" id="mksheet" role="dialog" aria-label="Marks for ' +
    esc(words) +
    '"><div class="mkhd"><span class="mkwd">“' +
    esc(words) +
    '”<small>' +
    mkLayerNum(L) +
    ' · ' +
    mkLayerName(L) +
    '</small></span><button class="circ glass sm mkq" data-a="gdKey" aria-label="Key for this song">?</button>' + // Q04
    '<button class="circ glass sm" data-a="mkClear" aria-label="Clear the selection">' +
    ICON.x +
    '</button></div>';
  if (on.length)
    h +=
      '<div class="mkon"><span class="mkonl">On these words</span>' +
      on
        .map(
          (m) =>
            '<span class="mkchipx' +
            (m.check ? ' chk' : '') +
            '"><span>' +
            (m.L !== L && m.L !== 'note' ? mkLayerNum(m.L) + ' · ' : '') +
            esc(MARKS.name(m)) +
            (m.check ? ' · was “' + esc(m.was || '') + '”' : '') +
            '</span>' +
            (m.check ? '<button class="mkkeep" data-a="mkKeep" data-v="' + m.id + '">Keep</button>' : '') +
            '<button class="mkx" data-a="mkRm" data-v="' +
            m.id +
            '" aria-label="Remove ' +
            esc(MARKS.name(m)) +
            '">' +
            ICON.x +
            '</button></span>'
        )
        .join('') +
      '</div>';
  h +=
    '<div class="mkbtns">' +
    MK_BY[L].concat('note')
      .map(
        (t) =>
          '<button class="mkb ' +
          mkCol(t) +
          (o && o.type === t ? ' open' : '') +
          '" data-a="mkPick" data-v="' +
          t +
          '" aria-expanded="' +
          !!(o && o.type === t) +
          '"><span class="mkt" aria-hidden="true">' +
          mkGlyph(t) +
          '</span><span>' +
          MK_DEF[t].n +
          '</span></button>'
      )
      .join('') +
    '</div>';
  if (o) {
    const d = MK_DEF[o.type];
    if (d.opts.length)
      h +=
        '<div class="mkopts ' +
        mkCol(o.type) +
        '" role="group" aria-label="' +
        d.n +
        '">' +
        d.opts
          .map(
            (x) =>
              '<button class="mkopt' +
              (o.opt === x ? ' on' : '') +
              '" data-a="mkOpt" data-v="' +
              esc(x) +
              '">' +
              esc(x) +
              '</button>'
          )
          .join('') +
        '</div>';
    if (o.opt != null && mkTakesText(o.type, o.opt)) {
      const ph =
        { say: 'mor-nin', intention: 'Who you’re singing to', vowel: o.opt === 'Sing as…' ? 'wah' : 'ah→ee' }[o.type] ||
        'A reminder (optional)';
      h +=
        '<div class="mktxt"><input class="field" id="mkIn" maxlength="' +
        mkMax(o.type) +
        '" placeholder="' +
        esc(ph) +
        '" autocomplete="off" enterkeyhint="done" aria-label="' +
        esc(d.n + (o.opt ? ' · ' + o.opt : '')) +
        '"><button class="sgpill blue" data-a="mkText">Add</button></div>' +
        (MK.err ? '<p class="mkerr" role="alert">' + esc(MK.err) + '</p>' : '');
    }
  }
  return h + '</div>';
}
// the text field in the sheet takes the focus when it appears (and keeps what was typed after a message)
document.addEventListener('keydown', (e) => {
  if (KEYS.enter(e) && e.target && e.target.id === 'mkIn') {
    e.preventDefault();
    SG_ACT.mkText();
  }
});
function sgFocusMk() {
  const i = $('mkIn');
  if (i) i.focus({ preventScroll: true });
}
function slayerHTML() {
  let h = '';
  const sg = songShown();
  // Q03 the marks sheet: rises when words are selected, in place of the dock; with nothing selected, a capsule
  if (sg && U.sEdit === 'annotate' && !U.sheet && !SG.drag) h += SG.sel ? mkSheetHTML(sg) : mkCapHTML();
  // Q41 the menus are the parts kit's: slayerHTML() lists them in SG.menus and sgMenus() opens them (KMENU, ui.js)
  const M = (SG.menus = []);
  // Q05 the hold menu on a lyric line (clock.js)
  const lm = CLOCK.lineMenu();
  if (lm && CLOCK.lineMenuHTML())
    M.push({
      id: 'lmenu',
      html: CLOCK.lineMenuHTML(),
      anchor: document.querySelector('#app .sgl[data-o="' + lm.o + '"][data-li="' + lm.li + '"]'),
      kind: 'row',
      close: 'ckLmClose',
      name: 'Line',
    });
  if (sg && recallOn() && !U.sheet && !rec) {
    if (SG.rMenu)
      M.push({
        id: 'rmenu',
        anchor: $('sgrbtn'),
        kind: 'pull',
        close: 'sgMClose',
        name: 'Recall order',
        html:
        '<button role="menuitem" data-a="sgAnywhere">Start anywhere' +
        SGI.shuffle +
        '</button>' +
        [
          ['start', 'From the start'],
          ['end', 'From the end'],
        ]
          .map(
            (x) =>
              '<button role="menuitemradio" aria-checked="' +
              ((U.sOrder || 'start') === x[0]) +
              '" data-a="sgOrder" data-v="' +
              x[0] +
              '">' +
              x[1] +
              ((U.sOrder || 'start') === x[0] ? ICON.check : '<span></span>') +
              '</button>'
          )
          .join(''),
      });
    if (SG.hMenu)
      M.push({
        id: 'hmenu',
        anchor: $('sghname'),
        kind: 'pull',
        close: 'sgMClose',
        name: 'Hint level',
        html: SG_HINTS.map(
          (l, i) =>
            '<button role="menuitemradio" aria-checked="' +
            (U.sHint === i) +
            '" data-a="sgSetHint" data-v="' +
            i +
            '">' +
            l +
            (U.sHint === i ? ICON.check : '<span></span>') +
            '</button>'
        ).join(''),
      });
  }
  M.push(...SPAGE.openMenus()); // Q96
  const list = U.tab === 'songs' && !U.view && !U.sheet;
  if (list && SG.sortMenu)
    M.push({
      id: 'sortmenu',
      anchor: $('hdrsort'),
      kind: 'pull',
      close: 'sgSortClose',
      name: 'Sort songs',
      html: Object.keys(SG_SORTS)
        .map(
          (k) =>
            '<button role="menuitemradio" aria-checked="' +
            (sgp().sort === k) +
            '" data-a="sgSetSort" data-v="' +
            k +
            '">' +
            SG_SORTS[k] +
            (sgp().sort === k ? ICON.check : '<span></span>') +
            '</button>'
        )
        .join(''),
    });
  if (list && SG.ctx && songById(SG.ctx)) {
    const cs = songById(SG.ctx);
    M.push({
      id: 'ctxmenu',
      anchor: document.querySelector('#app :is(.rowc, .sgtile)[data-k="' + SG.ctx + '"]'),
      kind: 'row',
      close: 'sgCtxClose',
      name: 'Song',
      html:
      '<button role="menuitem" data-a="sgCtxPin">' +
      (cs.pinned ? 'Unpin' + SGI.unpin : 'Pin' + SGI.pin) +
      '</button><button role="menuitem" data-a="sgCtxRename">Rename' +
      SGI.pen +
      '</button><button role="menuitem" class="dng" data-a="sgCtxDel">Delete' +
      SGI.trash +
      '</button>',
    });
  }
  if (list && U.sList) {
    const n = U.sSel.length,
      ap = n && U.sSel.every((id) => (songById(id) || {}).pinned);
    h +=
      '<div class="etool glass" role="toolbar" aria-label="Selected songs"><button data-a="sgLPin"' +
      (n ? '' : ' disabled') +
      '>' +
      (ap ? SGI.unpin + 'Unpin' : SGI.pin + 'Pin') +
      '</button><button class="dng" data-a="sgLDel"' +
      (n ? '' : ' disabled') +
      '>' +
      SGI.trash +
      'Delete' +
      (n ? ' (' + n + ')' : '') +
      '</button></div>';
  }
  return h;
}
function songsAfter() {
  sgEnsure();
  if (rec && rec.o && !rec.app && !rec.stopping) {
    const sh = songShown();
    if (!sh || sh.id !== rec.songId) {
      stopRec();
      toast('Recording stopped and saved');
    }
  }
  if (SG.ctx && !(U.tab === 'songs' && !U.view)) SG.ctx = null;
  if ((SG.rMenu || SG.hMenu) && !recallOn()) SG.rMenu = SG.hMenu = false;
  $('slayer').innerHTML = slayerHTML();
  AZ.sync();
  if (songShown()) {
    sgFit();
    sgPlaceMenu();
    sgFocusPaint(false);
  }
  sgMenus();
  if (U.sheet && U.sd && U.sd.focus) {
    const f = U.sd.focus;
    U.sd.focus = null;
    setTimeout(() => {
      const i = $(f);
      if (i) {
        i.focus();
        if (i.setSelectionRange && i.value) i.setSelectionRange(i.value.length, i.value.length);
      }
    }, 250);
  }
}
// Q41 the menus slayerHTML() listed, as the parts kit's (KMENU in ui.js)
function sgMenus() {
  KMENU.sync(SG.menus || []);
}
// one phrase per line: one size for a whole section, shrunk to fit like iOS, wrapping with a hanging indent as a last resort
/* ===== Songs: focusing a section (3.11) =====
   The lyrics are one continuous page. Tapping a section gives it a soft patch with its controls,
   and everything else dims and blurs more the further it is (MOTION.blur, at most 1.5 px).
   Labels only dim, so every section stays easy to aim at. Focusing updates the page in place
   rather than redrawing it, so the fade can ease instead of snapping. */
function sgRefocus() {
  const sg = songShown(),
    box = document.querySelector('.sgsong');
  if (!sg || !box || U.sEdit || SG.drag || !hasLyrics(sg)) return rerender();
  const t = document.createElement('div');
  sg.order.forEach((x, i) => {
    const live = box.querySelector('.sgsec[data-o="' + x.o + '"]');
    if (!live) return;
    t.innerHTML = sgSection(sg, i);
    const nw = t.firstElementChild;
    [...live.attributes].forEach((a) => !nw.hasAttribute(a.name) && live.removeAttribute(a.name));
    [...nw.attributes].forEach((a) => live.getAttribute(a.name) !== a.value && live.setAttribute(a.name, a.value));
    const lh = live.querySelector('.sghead'),
      nh = nw.querySelector('.sghead');
    if (lh && nh && lh.innerHTML !== nh.innerHTML) lh.innerHTML = nh.innerHTML;
    const lc = live.querySelector('.sgrecp'),
      nc = nw.querySelector('.sgrecp');
    if (lc) lc.remove();
    if (nc) {
      live.appendChild(nc);
      MOTION.animate(
        nc,
        [
          { opacity: 0, transform: 'translateY(-4px)' },
          { opacity: 1, transform: 'none' },
        ],
        { fade: true }
      );
    }
  });
  const want = !rec && !hintLv() && !sg.order.some((x) => x.o === U.sSec),
    nx = box.nextElementSibling,
    hint = nx && nx.classList.contains('sghint') ? nx : null;
  if (want && !hint) box.insertAdjacentHTML('afterend', '<p class="sghint">Tap a section to record it</p>');
  if (!want && hint) hint.remove();
  SPAGE.refocus(); // Q96 the dock's Record names it
  sgFocusPaint(true);
}
function sgFocusPaint(animate) {
  const box = document.querySelector('.sgsong');
  if (!box) return;
  const sel = box.querySelector('.sgsec.sel'),
    rows = [];
  box
    .querySelectorAll('.sgsec')
    .forEach((sec) =>
      sec
        .querySelectorAll('.sghead,.sgcue,.sgl,.sgnote')
        .forEach((el) => rows.push({ el, own: sec === sel, label: el.classList.contains('sghead') }))
    );
  let first = -1,
    last = -1;
  rows.forEach((r, i) => {
    if (r.own) {
      if (first < 0) first = i;
      last = i;
    }
  });
  if (!animate) box.classList.add('nofx');
  box.classList.toggle('focused', !!sel);
  rows.forEach((r, i) => {
    const st = r.el.style;
    if (!sel || r.own) {
      st.removeProperty('--fo');
      st.removeProperty('--ff');
      return;
    }
    const d = i < first ? first - i : i - last,
      b = r.label ? 0 : MOTION.blur(d);
    st.setProperty('--fo', r.label ? MOTION.dimLabel(d) : MOTION.dim(d));
    if (b) st.setProperty('--ff', 'blur(' + b + 'px)');
    else st.removeProperty('--ff');
  });
  if (!animate) {
    void box.offsetWidth;
    box.classList.remove('nofx');
  }
}
const SG_FS = 20; // Q78 (17 from 3.11)
function sgFit() {
  document.querySelectorAll('.sglines').forEach((box) => {
    const ls = [...box.querySelectorAll('.sgl')];
    ls.forEach((l) => {
      l.classList.remove('wrap');
      l.style.fontSize = '';
    });
    // lyrics are Title 3 (20px) since Q78; long lines shrink a little, then wrap
    let size = SG_FS;
    ls.forEach((l) => {
      if (l.scrollWidth > l.clientWidth + 1)
        size = Math.min(size, Math.floor(((SG_FS * l.clientWidth) / l.scrollWidth) * 2) / 2 - 0.5);
    });
    size = Math.max(17, size);
    if (size < SG_FS)
      ls.forEach((l) => {
        l.style.fontSize = size + 'px';
        if (l.scrollWidth > l.clientWidth + 1) l.classList.add('wrap');
      });
  });
}
// Q03 the marks sheet and its capsule sit over the song's column, and the page leaves room under its last line
function sgPlaceMenu() {
  const m = $('mksheet') || $('mkcap'),
    col = document.querySelector('#app .sgsong') || document.querySelector('.sgsong');
  document.body.classList.toggle('mkopen', !!$('mksheet'));
  document.body.classList.toggle('mkcapon', !!$('mkcap'));
  if (!m) return;
  if (col && split()) {
    // centred on the song's column (iPad and Mac), never past the screen's edges
    const r = col.getBoundingClientRect(),
      vw = document.documentElement.clientWidth,
      w = Math.min(430, r.width + 16, vw - 16);
    if (m.id === 'mksheet') m.style.width = w + 'px';
    const half = (m.id === 'mksheet' ? w : m.offsetWidth) / 2;
    m.style.left = Math.round(Math.max(8 + half, Math.min(vw - 8 - half, r.left + r.width / 2))) + 'px';
  } else {
    m.style.left = '';
    m.style.width = '';
  }
  if ($('mksheet')) document.documentElement.style.setProperty('--mkh', $('mksheet').offsetHeight + 'px');
}
// the hint level menu opens above the hint capsule
// the hint capsule at the bottom in Recall: show more, the level (tap for the menu), hide more
function hintCapHTML() {
  const lv = U.sHint || 0,
    last = SG_HINTS.length - 1;
  return (
    '<div class="hcap glass" role="group" aria-label="Hints"><button class="hb" data-a="sgHint" data-v="-1" aria-label="Show more"' +
    (lv === 0 ? ' disabled' : '') +
    '>' +
    SGI.eye +
    '</button><button class="hname" id="sghname" data-a="sgHMenu" aria-haspopup="menu" aria-label="Hint level: ' +
    SG_HINTS[lv] +
    ', ' +
    (lv + 1) +
    ' of ' +
    SG_HINTS.length +
    '"><span class="hrow">' +
    SG_HINTS[lv] +
    SGI.updown +
    '</span><span class="hdots" aria-hidden="true">' +
    SG_HINTS.map((_, i) => '<i class="' + (i === lv ? 'on' : '') + '"></i>').join('') +
    '</span></button><button class="hb" data-a="sgHint" data-v="1" aria-label="Hide more"' +
    (lv === last ? ' disabled' : '') +
    '>' +
    SGI.eyeOff +
    '</button></div>'
  );
}
/* ===== Songs: swipe a row (pin or delete), press and hold (menu) ===== */
let sgSuppress = 0;
function sgCloseSwipes() {
  document.querySelectorAll('.rowc').forEach((r) => {
    if (+r.dataset.x) {
      r.style.transform = '';
      r.dataset.x = 0;
      setTimeout(() => r.parentElement && r.parentElement.classList.remove('swp'), 360);
    }
  });
  SG.swOpen = null;
}
function sgSetX(el, x) {
  el.style.transform = x ? 'translateX(' + x + 'px)' : '';
  el.dataset.x = x;
  SG.swOpen = x ? el : null;
  if (!x)
    setTimeout(() => {
      if (!+el.dataset.x && el.parentElement) el.parentElement.classList.remove('swp');
    }, 360);
}
function sgOpenCtx(id) {
  if (SG.ctx) return;
  sgCloseSwipes();
  SG.ctx = id;
  rerender();
}
document.addEventListener('pointerdown', (e) => {
  const rc = e.target.closest && e.target.closest('.rowc');
  if (!rc || U.sList || U.sheet || SG.ctx || searching() || split() || e.button > 0) return; // Q78 iPad and Mac have covers, with no swipe
  if (SG.swOpen && SG.swOpen !== rc) sgCloseSwipes();
  SG.sw = {
    el: rc,
    id: rc.dataset.k,
    x0: e.clientX,
    y0: e.clientY,
    base: +(rc.dataset.x || 0),
    x: +(rc.dataset.x || 0),
    mode: null,
    pid: e.pointerId,
  };
});
// Q41 hold a row: the parts kit lifts it from 200 ms and sends pk:hold at 700 ms (a right-click at once); its menu is
// the kit's (SG.ctx, opened by sgMenus)
document.addEventListener('pk:hold', (e) => {
  const rc = e.target.closest && e.target.closest('.rowc, .sgtile');
  if (!rc || U.sList || U.sheet || SG.ctx || searching() || (SG.sw && SG.sw.mode)) return;
  if (SG.sw) SG.sw.mode = 'lp';
  else sgSuppress = Date.now();
  sgOpenCtx(rc.dataset.k);
});
document.addEventListener('pointermove', (e) => {
  const s = SG.sw;
  if (!s) return;
  const dx = e.clientX - s.x0,
    dy = e.clientY - s.y0;
  if (!s.mode) {
    if (Math.abs(dx) > 8 && Math.abs(dx) > Math.abs(dy)) {
      s.mode = 'swipe';
      s.el.classList.add('drag');
      s.el.parentElement.classList.add('swp');
      try {
        s.el.setPointerCapture(s.pid);
      } catch (err) {}
    } else if (Math.abs(dy) > 8) {
      s.mode = 'scroll';
    }
  }
  if (s.mode === 'swipe') {
    s.x = Math.max(-130, Math.min(280, s.base + dx));
    s.el.style.transform = 'translateX(' + s.x + 'px)';
  }
});
function sgEndSwipe() {
  const s = SG.sw;
  SG.sw = null;
  if (!s) return;
  if (s.mode === 'lp') {
    sgSuppress = Date.now();
    return;
  }
  if (s.mode !== 'swipe') return;
  sgSuppress = Date.now();
  s.el.classList.remove('drag');
  if (s.x > 170) {
    s.el.style.transform = 'translateX(110%)';
    setTimeout(() => togglePin(s.id), 200);
  } else if (s.x > 50) sgSetX(s.el, 88);
  else if (s.x < -44) sgSetX(s.el, -88);
  else sgSetX(s.el, 0);
}
document.addEventListener('pointerup', sgEndSwipe);
document.addEventListener('pointercancel', sgEndSwipe);
window.addEventListener('scroll', () => SG.swOpen && sgCloseSwipes(), { passive: true });

/* ===== Songs: hold a section in Annotate to move it ===== */
let sgDL = null,
  sgDT = null;
document.addEventListener('pointerdown', (e) => {
  if (U.sEdit !== 'annotate' || U.sheet || SG.drag || !songShown() || e.button > 0) return;
  const sec = e.target.closest && e.target.closest('.sgsec[data-o]');
  if (!sec || e.target.closest('button')) return;
  sgDL = { x0: e.clientX, y0: e.clientY, y: e.clientY, o: sec.dataset.o };
  clearTimeout(sgDT);
  sgDT = setTimeout(sgStartDrag, 450);
});
function sgStartDrag() {
  if (!sgDL) return;
  const o = sgDL.o,
    y = sgDL.y;
  sgDL = null;
  SG.sel = null;
  SG.drag = { o };
  rerender();
  const rows = [...document.querySelectorAll('.crow')],
    el = rows.find((r) => r.dataset.o === o);
  if (!el) {
    SG.drag = null;
    return rerender();
  }
  const b = el.getBoundingClientRect();
  if (y < b.top || y > b.bottom) window.scrollBy(0, b.top + b.height / 2 - y);
  const b2 = el.getBoundingClientRect();
  Object.assign(SG.drag, {
    rows,
    el,
    from: rows.indexOf(el),
    to: rows.indexOf(el),
    mids: rows.map((r) => {
      const q = r.getBoundingClientRect();
      return q.top + window.scrollY + q.height / 2;
    }),
    h: b2.height + 8,
    startY: b2.top + b2.height / 2 + window.scrollY,
  });
  el.classList.add('dragging');
  sgSuppress = Date.now();
}
document.addEventListener('pointermove', (e) => {
  if (sgDL) {
    sgDL.y = e.clientY;
    if (Math.hypot(e.clientX - sgDL.x0, e.clientY - sgDL.y0) > 8) {
      clearTimeout(sgDT);
      sgDL = null;
    }
  }
  const d = SG.drag;
  if (!d || !d.el) return;
  if (e.clientY < 90) window.scrollBy(0, -6);
  else if (e.clientY > window.innerHeight - 90) window.scrollBy(0, 6);
  const y = e.clientY + window.scrollY;
  d.el.style.transform = 'translateY(' + (y - d.startY) + 'px)';
  let to = 0;
  d.mids.forEach((m, i) => {
    if (i !== d.from && m < y) to++;
  });
  d.to = to;
  d.rows.forEach((r, i) => {
    if (i === d.from) return;
    const t = i > d.from && i <= to ? -d.h : i < d.from && i >= to ? d.h : 0;
    r.style.transform = t ? 'translateY(' + t + 'px)' : '';
  });
});
function sgEndDrag() {
  clearTimeout(sgDT);
  sgDL = null;
  const d = SG.drag;
  if (!d) return;
  const sg = songById(U.songId),
    moved = d.el && d.to !== d.from && hasLyrics(sg);
  let est = false;
  if (moved) {
    sgSnap();
    const item = sg.order.splice(d.from, 1)[0];
    sg.order.splice(d.to, 0, item);
    // Q12: a timed section's line times become estimates (its start kept); no other section's times change
    est = ckMoved(sg, item.o);
    save();
  }
  SG.drag = null;
  sgSuppress = Date.now();
  rerender();
  if (moved) toast(est ? 'Section moved · times estimated' : 'Section moved');
}
document.addEventListener('pointerup', sgEndDrag);
document.addEventListener('pointercancel', sgEndDrag);
document.addEventListener(
  'touchmove',
  (e) => {
    if (SG.drag && e.cancelable) e.preventDefault();
  },
  { passive: false }
);

/* ===== Songs: taps that aren't on a button ===== */
document.addEventListener(
  'click',
  (e) => {
    // the tap that ends a swipe, a press and hold or a drag isn't a tap
    if (
      Date.now() - sgSuppress < 400 &&
      e.target.closest &&
      (e.target.closest('.rowc, .sgtile') || e.target.closest('.sgsong,.creo'))
    ) {
      e.preventDefault();
      e.stopPropagation();
      return;
    }
    if (SG.swOpen && !(e.target.closest && e.target.closest('.act'))) {
      sgCloseSwipes();
      e.preventDefault();
      e.stopPropagation();
      return;
    }
    // Recall: tapping a hidden line shows it for a moment, without selecting its section
    const rl = hintLv() && !U.sheet && e.target.closest && e.target.closest('.rl');
    if (rl) {
      e.preventDefault();
      e.stopPropagation();
      if (Date.now() - holdEnded > 400) peekLine(rl); // letting go of a hold hides the line rather than peeking again
      return;
    }
    const el = e.target.closest && e.target.closest('[data-a]');
    // tapping away from a focused section lets it melt back into the page (3.11)
    if (
      !el &&
      U.sSec &&
      !U.sEdit &&
      !rec &&
      !U.sheet &&
      songShown() &&
      e.target.closest &&
      e.target.closest('#app') &&
      !e.target.closest('.sgsec')
    ) {
      U.sSec = null;
      sgRefocus();
      return;
    }
    // iPhone search: tapping empty space ends an empty search, or just puts the keyboard away
    if (!el && U.sFocus && !split() && U.tab === 'songs' && !U.view && !e.target.closest('#dock,.sgqrow')) {
      if (!(U.sq || '').trim()) endSearch();
      else {
        const i = $('sgqi');
        if (i) i.blur();
      }
      return;
    }
    if (!el && U.sEdit === 'annotate' && songShown() && !U.sheet) {
      // a tap near a word picks the nearest word on that line
      const line = e.target.closest('.sgl');
      if (line) {
        let best = null,
          bd = 1e9;
        line.querySelectorAll('.w').forEach((w) => {
          const r = w.getBoundingClientRect(),
            d = Math.hypot(e.clientX - (r.left + r.width / 2), (e.clientY - (r.top + r.height / 2)) * 2);
          if (d < bd) {
            bd = d;
            best = w;
          }
        });
        if (best) selectWord({ o: best.dataset.o, sid: best.dataset.k, li: +best.dataset.li, wi: +best.dataset.wi });
        return;
      }
      if (SG.sel && !e.target.closest('#mksheet, .pk-toast, #barL, #barR, #barT')) {
        SG.sel = null;
        rerender();
      }
    }
  },
  true
);

// changing hint level fades the pills in; nothing moves, as the letters keep their place
function hxFadeIn() {
  document.body.classList.remove('hxin');
  void document.body.offsetWidth;
  document.body.classList.add('hxin');
  clearTimeout(hxFadeIn.t);
  hxFadeIn.t = setTimeout(
    () => document.body.classList.remove('hxin'),
    400 + 60 * MOTION.STAGGER.word * MOTION.speed()
  );
}
// only the tapped line shows; tapping it again while it shows starts its time again
function endPeeks(except) {
  document.querySelectorAll('.rl.peeking').forEach((x) => {
    if (x === except) return;
    clearTimeout(x._peek);
    x.classList.remove('peeking', 'held');
  });
}
function peekLine(ln) {
  endPeeks(ln);
  if (!ln.classList.contains('peeking')) DET.peek(ln);
  ln.classList.add('peeking');
  clearTimeout(ln._peek);
  ln._peek = setTimeout(() => ln.classList.remove('peeking'), peekSecs() * 1000);
}
// hold a line to keep it showing until you let go
let PH = null,
  holdEnded = 0;
document.addEventListener(
  'pointerdown',
  (e) => {
    if (PH) clearTimeout(PH.t);
    PH = null;
    if (e.button || !hintLv() || U.sheet) return;
    const ln = e.target.closest && e.target.closest('.rl');
    if (!ln) return;
    PH = { ln, x: e.clientX, y: e.clientY, on: false };
    PH.t = setTimeout(() => {
      if (!PH || PH.ln !== ln) return;
      PH.on = true;
      endPeeks(ln);
      clearTimeout(ln._peek);
      if (!ln.classList.contains('peeking')) DET.peek(ln);
      ln.classList.add('peeking', 'held');
    }, HOLD_MS);
  },
  true
);
document.addEventListener(
  'pointermove',
  (e) => {
    if (PH && !PH.on && Math.hypot(e.clientX - PH.x, e.clientY - PH.y) > 10) {
      clearTimeout(PH.t);
      PH = null;
    }
  },
  true
);
function holdEnd() {
  if (!PH) return;
  clearTimeout(PH.t);
  if (PH.on) {
    PH.ln.classList.remove('peeking', 'held');
    holdEnded = Date.now();
  }
  PH = null;
}
['pointerup', 'pointercancel'].forEach((t) => document.addEventListener(t, holdEnd, true));
// iOS's long-press menu would interrupt a hold
document.addEventListener('contextmenu', (e) => {
  if (hintLv() && e.target.closest && e.target.closest('.rl')) e.preventDefault();
});

/* ===== Songs: typing ===== */
document.addEventListener('input', (e) => {
  const t = e.target;
  if (t.classList && t.classList.contains('sgq')) {
    U.sq = t.value;
    updateSongList();
    return;
  }
  const d = U.sDraft;
  if (!d) return;
  if (t.id === 'sgTitle') d.title = t.value;
  else if (t.id === 'sgArtist') d.artist = t.value;
  else if (t.id === 'sgLyr') d.text = t.value;
});
document.addEventListener('keydown', (e) => {
  if (e.target.classList && e.target.classList.contains('sgq') && KEYS.enter(e)) {
    e.preventDefault();
    addRecent(U.sq);
    e.target.blur();
  }
});
// paste plain text into the lyrics editor
document.addEventListener('paste', (e) => {
  const ed = e.target.closest && e.target.closest('.lyred');
  if (!ed) return;
  e.preventDefault();
  const t = (e.clipboardData || window.clipboardData).getData('text/plain');
  document.execCommand('insertText', false, t);
});

/* ===== Songs: keyboard =====
   Escape closes menus, the selected word and search. Cmd+F opens Search (3.22), Cmd+N adds a song, Cmd+E edits the
   open song (and again for Done), Cmd+, opens Settings, and ↑ ↓ on a song's page move between songs on iPad and Mac. Since Q13 the
   shortcuts go through KEYS (helpers.js): Cmd only on Apple devices (Ctrl elsewhere), once per press, never with a
   sheet, picker or recording open, and ↑ ↓ never while typing or after another control (the length picker's wheels)
   has used the key. */
document.addEventListener(
  'keydown',
  (e) => {
    const typing = KEYS.typing(e);
    if (
      (e.key === 'Enter' || e.key === ' ') &&
      !typing &&
      e.target.matches &&
      e.target.matches('[role=button][data-a],.sgsec[data-a],.rl[role=button]')
    ) {
      e.preventDefault();
      e.target.click();
      return;
    }
    if (e.key === 'Escape') {
      if (U.sheet) return;
      if (SG.ctx || SG.sortMenu || SG.rMenu || SG.hMenu) {
        SG.ctx = null;
        SG.sortMenu = SG.rMenu = SG.hMenu = false;
        rerender();
      } else if (SG.pend) {
        SG.pend = null;
        rerender();
      } else if (SG.sel) {
        SG.sel = null;
        rerender();
      } else if (U.tab === 'songs' && !U.view && (U.sFocus || (split() && U.sq))) endSearch();
      else if (U.sList) SG_ACT.sgListDone();
      return;
    }
  },
  true
);
// Cmd+F, N, E and , work while typing, as before (Cmd+E is Done while editing the lyrics), but not on a session's step
const sgMod = (e, k) => KEYS.mod(e) && !e.altKey && e.key.toLowerCase() === k && !(X && isFlow(U.view));
KEYS.add({
  typing: true,
  when: (e) => sgMod(e, 'f'),
  run() {
    // 3.22: Cmd+F opens Search (search.js)
    if (U.sEdit) sgEndEdit(true);
    FIND.open();
  },
});
KEYS.add({ typing: true, when: (e) => sgMod(e, 'n') && U.tab === 'songs' && !U.sEdit, run: () => SG_ACT.sgNew() });
KEYS.add({
  typing: true,
  when: (e) => sgMod(e, 'e') && !!songShown() && hasLyrics(songShown()),
  run() {
    if (U.sEdit) SG_ACT.sgDone();
    else SG_ACT.sgEdit();
  },
});
KEYS.add({
  typing: true,
  when: (e) => sgMod(e, ','),
  run() {
    if (U.sEdit) sgEndEdit(true);
    go(() => {
      U.tab = 'settings';
      U.view = null;
    });
  },
});
// ↑ ↓ on a song's page open the one before or after it, in the list's order (a held key keeps going)
KEYS.add({
  repeat: true,
  when: (e) =>
    (e.key === 'ArrowDown' || e.key === 'ArrowUp') &&
    split() &&
    !!songShown() &&
    !U.sEdit &&
    !(rec && rec.o),
  run(e) {
    const ids = pinnedSongs()
        .concat(sortedSongs(D.songs.filter((s) => !s.pinned)))
        .map((s) => s.id),
      i = ids.indexOf(U.songId),
      n = Math.max(0, Math.min(ids.length - 1, i + (e.key === 'ArrowDown' ? 1 : -1)));
    if (ids[n] === U.songId) return;
    U.songId = ids[n];
    U.sSec = null;
    rerender();
    window.scrollTo(0, 0);
  },
});
window.addEventListener('resize', () => {
  if (songShown()) {
    sgFit();
    sgPlaceMenu();
  }
});
