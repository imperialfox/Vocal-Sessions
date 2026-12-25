/* Vocal Sessions · helpers.js
   Small helpers (dates, text, icons, layout), and the on-screen state (U).
   Plain script (not a module): files share one global scope and load in the order listed in index.html. */

/* ===== Helpers ===== */
const $ = (id) => document.getElementById(id);
const esc = (s) =>
  String(s == null ? '' : s).replace(
    /[&<>"']/g,
    (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]
  );
const mmss = (s) => {
  s = Math.max(0, Math.round(s));
  const m = Math.floor(s / 60),
    x = String(s % 60).padStart(2, '0');
  return m + ':' + x;
};
const hm = (m) => {
  m = Math.round(m);
  return m >= 60 ? Math.floor(m / 60) + 'h ' + (m % 60) + 'm' : m + 'm';
};
// Q66: let go of a media element's recording safely. Its handlers come off first (so nothing it does now redraws
// anything), then it's paused, its address taken away and the element told to forget it (load()), and only a moment
// later is the blob URL revoked. Revoking while the element could still be reading it gave Chromium's
// "Failed to load resource: net::ERR_FILE_NOT_FOUND" (test_ladder's old failure). el or url may be missing
const MEDIA_ONS = ['onplay', 'onpause', 'onended', 'onerror', 'onloadedmetadata', 'ondurationchange', 'ontimeupdate'];
function letGoMedia(el, url) {
  if (el) {
    MEDIA_ONS.forEach((k) => (el[k] = null));
    try {
      el.pause();
    } catch (e) {}
    el.removeAttribute('src');
    try {
      el.load();
    } catch (e) {}
  }
  if (url) setTimeout(() => URL.revokeObjectURL(url), 1000);
}
const monthKey = (d = new Date()) => d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0');
const monthMins = () => D.months[monthKey()] || 0;
// Q49 one formatter per date format, made once and kept: toLocaleDateString built a new one on every call (up to a
// sixth of a draw on Progress and Today). Same text; a date that can't be read still says Invalid Date
const DTF = {};
function fmtDate(d, o) {
  const t = d instanceof Date ? d : new Date(d);
  if (isNaN(t)) return 'Invalid Date';
  const k = JSON.stringify(o || {});
  return (DTF[k] || (DTF[k] = new Intl.DateTimeFormat('en-GB', o))).format(t);
}
const dayLabel = (iso) =>
  fmtDate(new Date(iso), { weekday: 'short', day: 'numeric', month: 'short' });
const shortDate = (d) => fmtDate(new Date(d), { day: 'numeric', month: 'short' });
const fileDate = (d) => fmtDate(d, { day: 'numeric', month: 'short', year: 'numeric' });
const timeOf = (d) => fmtDate(new Date(d), { hour: '2-digit', minute: '2-digit' });
const allRot = () => ROT.concat(D.custom.map((c) => Object.assign({ custom: true }, c)));
const exById = (id) => FOUND.concat(allRot()).find((e) => e.id === id);
const sessEnd = (s) => s.end || s.date;
function startOfDay(d) {
  const x = new Date(d);
  x.setHours(0, 0, 0, 0);
  return x;
}
// Q20: a time (ms or date) on today's date
const sameDay = (d) => +startOfDay(d) === +startOfDay(new Date());
function weekStart(d) {
  const x = startOfDay(d);
  x.setDate(x.getDate() - ((x.getDay() + 6) % 7));
  return x;
}
function relDay(iso) {
  const days = Math.round((startOfDay(new Date()) - startOfDay(iso)) / 864e5);
  if (days <= 0) return 'today';
  if (days === 1) return 'yesterday';
  if (days < 7) return days + ' days ago';
  return shortDate(iso);
}
function lastDone(id) {
  const e = D.ex[id];
  if (e && e.last) return 'last done ' + relDay(e.last);
  if (e && e.n) return 'last done before ' + UPDATE_DAY;
  return 'Not done yet';
}
// longest since last done: never done first, then practice from before dates were saved (fewest first), then the oldest date
function suggested() {
  const r = allRot();
  const score = (e) => {
    const x = D.ex[e.id];
    if (!x || (!x.n && !x.last)) return -2e13;
    if (!x.last) return -1e13 + (x.n || 0);
    return new Date(x.last).getTime();
  };
  return r.map((e, i) => ({ e, i, s: score(e) })).sort((a, b) => a.s - b.s || a.i - b.i)[0].e;
}
const isSong = () => !!X && X.kind === 'song';
// song practice is timed from its first take; until then it's only a choice of song and isn't kept
const unstarted = () => isSong() && !X.start;
function elapsedSec() {
  if (!X || !X.start) return 0;
  const now = X.paused ? X.pausedAt : Date.now();
  return Math.max(0, (now - X.start - (X.pausedTotal || 0)) / 1000);
}
const finalMins = () => (X && X.minsOverride ? X.minsOverride : Math.max(1, Math.round(elapsedSec() / 60)));
const clk = (s) => {
  s = Math.max(0, Math.floor(s));
  const h = Math.floor(s / 3600),
    m = Math.floor((s % 3600) / 60),
    x = String(s % 60).padStart(2, '0');
  return h ? h + ':' + String(m).padStart(2, '0') + ':' + x : m + ':' + x;
};
const noteStr = (n) =>
  !n ? '' : typeof n === 'string' ? n : (n.w || []).join(', ') + (n.t ? ((n.w || []).length ? ' — ' : '') + n.t : '');
const howStr = (ss) =>
  (ss.how || []).join(', ') + (ss.howNote ? ((ss.how || []).length ? ' — ' : '') + ss.howNote : '');
const exIds = (ss) =>
  FOUND.filter((e) => (ss.f || {})[e.id])
    .map((e) => e.id)
    .concat(Object.keys(ss.rot || {}).filter((id) => ss.rot[id]));
const wordList = (key, base) => base.concat((D.words[key] || []).filter((w) => !base.includes(w)));
const findSess = (id) => D.sessions.find((x) => x.id === id) || D.songSessions.find((x) => x.id === id);
const isoDay = (d) =>
  d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
function lastFor(id) {
  let m = null;
  D.sessions.forEach((s) => {
    if ((s.f && s.f[id]) || (s.rot && s.rot[id])) {
      const t = sessEnd(s);
      if (!m || new Date(t) > new Date(m)) m = t;
    }
  });
  return m;
}
// minutes per step: real timings when you tapped through, otherwise the coach video's lengths (scaled by levels done)
function vidSplit(ss) {
  const tot = +ss.mins || 0;
  let f = 0,
    r = 0;
  FOUND.forEach((e) => {
    const lv = +(ss.f || {})[e.id] || 0;
    f += (VID[e.id] * lv) / 3;
  });
  Object.keys(ss.rot || {}).forEach((id) => {
    const lv = +ss.rot[id] || 0;
    r += ((VID[id] || VID_DEFAULT) * lv) / 3;
  });
  f /= 60;
  r /= 60;
  if (f + r > tot && f + r > 0) {
    const k = tot / (f + r);
    f *= k;
    r *= k;
  }
  return { f, r, a: Math.max(0, tot - f - r), mixed: true };
}
function splitOf(ss) {
  const sp = ss.split,
    tot = +ss.mins || 0;
  if (!ss.mixed && sp && [sp.f, sp.r, sp.a].every((v) => isFinite(+v) && +v >= 0)) {
    const sum = +sp.f + +sp.r + +sp.a;
    if (sum > 0) {
      const k = tot / sum;
      return { f: sp.f * k, r: sp.r * k, a: sp.a * k, mixed: false };
    }
  }
  return vidSplit(ss);
}
function songWeek() {
  const ws = weekStart(new Date());
  const l = D.songSessions.filter((s) => new Date(s.date) >= ws);
  return { n: l.length, m: l.reduce((a, s) => a + s.mins, 0) };
}
function minsIn(from, to) {
  return D.sessions
    .filter((s) => {
      const t = new Date(s.date);
      return t >= from && t < to;
    })
    .reduce((a, s) => a + s.mins, 0);
}
function weekInfo() {
  const ws = weekStart(new Date()),
    we = new Date(ws);
  we.setDate(we.getDate() + 7);
  const mins = minsIn(ws, we);
  let streak = 0;
  const w = new Date(ws);
  for (let i = 0; i < 520; i++) {
    const a = new Date(w);
    a.setDate(a.getDate() - 7);
    if (minsIn(a, w) >= WEEK_TARGET) {
      streak++;
      w.setDate(w.getDate() - 7);
    } else break;
  }
  if (mins >= WEEK_TARGET) streak++;
  const days = new Set(D.sessions.map((s) => startOfDay(s.date).getTime()));
  return { ws, mins, streak, days };
}
const ICON = {
  mic: '<svg class="i" viewBox="0 0 24 24"><rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0 0 14 0M12 18v3"/></svg>',
  clock: '<svg class="i" viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg>',
  chart: '<svg class="i" viewBox="0 0 24 24"><path d="M5 20V11M10.5 20V5M16 20v-6M21.5 20H2.5"/></svg>',
  list: '<svg class="i" viewBox="0 0 24 24"><path d="M9 6h11M9 12h11M9 18h11M4.5 6h.01M4.5 12h.01M4.5 18h.01"/></svg>',
  gear: '<svg class="i" viewBox="0 0 24 24"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.7 1.7 0 0 0 .3 1.8l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.7 1.7 0 0 0-1.8-.3 1.7 1.7 0 0 0-1 1.5V21a2 2 0 1 1-4 0v-.1a1.7 1.7 0 0 0-1.1-1.5 1.7 1.7 0 0 0-1.8.3l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1a1.7 1.7 0 0 0 .3-1.8 1.7 1.7 0 0 0-1.5-1H3a2 2 0 1 1 0-4h.1a1.7 1.7 0 0 0 1.5-1.1 1.7 1.7 0 0 0-.3-1.8l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1a1.7 1.7 0 0 0 1.8.3H9a1.7 1.7 0 0 0 1-1.5V3a2 2 0 1 1 4 0v.1a1.7 1.7 0 0 0 1 1.5 1.7 1.7 0 0 0 1.8-.3l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1a1.7 1.7 0 0 0-.3 1.8V9a1.7 1.7 0 0 0 1.5 1H21a2 2 0 1 1 0 4h-.1a1.7 1.7 0 0 0-1.5 1z"/></svg>',
  back: '<svg class="i" viewBox="0 0 24 24"><path d="M15 5l-7 7 7 7"/></svg>',
  down: '<svg class="i" viewBox="0 0 24 24"><path d="M6 9l6 6 6-6"/></svg>',
  // Q62 Today's calendar button
  cal: '<svg class="i" viewBox="0 0 24 24"><rect x="3.5" y="5" width="17" height="15.5" rx="3"/><path d="M3.5 10h17M8 3v4M16 3v4"/></svg>',
  fwd: '<svg class="i" viewBox="0 0 24 24"><path d="M9 5l7 7-7 7"/></svg>',
  gh: '<svg class="i" viewBox="0 0 24 24"><path d="M9 19c-4.3 1.4-4.3-2.5-6-3m12 5v-3.5c0-1 .1-1.4-.5-2 2.8-.3 5.5-1.4 5.5-6a4.6 4.6 0 0 0-1.3-3.2 4.2 4.2 0 0 0-.1-3.2s-1.1-.3-3.5 1.3a12.3 12.3 0 0 0-6.2 0C6.5 2.8 5.4 3.1 5.4 3.1a4.2 4.2 0 0 0-.1 3.2A4.6 4.6 0 0 0 4 9.5c0 4.6 2.7 5.7 5.5 6-.6.6-.6 1.2-.5 2V21"/></svg>',
  play: '<svg class="i" viewBox="0 0 24 24"><path d="M7 5v14l12-7z" fill="currentColor" stroke="none"/></svg>',
  pause: '<svg class="i" viewBox="0 0 24 24"><path d="M8 5v14M16 5v14"/></svg>',
  // Q26: open the full player, from the coach video's picture in picture
  expand: '<svg class="i" viewBox="0 0 24 24"><path d="M14 4h6v6M10 20H4v-6M20 4l-7 7M4 20l7-7"/></svg>',
  // Q26: a drawn note, for the red track window (it used the ♪ character)
  music: '<svg class="i" viewBox="0 0 24 24"><path d="M9 18V5.5l11-2V16"/><circle cx="6.5" cy="18" r="2.5"/><circle cx="17.5" cy="16" r="2.5"/></svg>',
  video:
    '<svg class="i" viewBox="0 0 24 24"><rect x="2.5" y="5.5" width="19" height="13" rx="4"/><path d="M10 9.5v5l4.5-2.5z" fill="currentColor" stroke="none"/></svg>',
  star: '<svg class="i" viewBox="0 0 24 24"><path d="M12 3l2.7 5.6 6.1.9-4.4 4.3 1 6.1L12 17l-5.4 2.9 1-6.1-4.4-4.3 6.1-.9z"/></svg>',
  share: '<svg class="i" viewBox="0 0 24 24"><path d="M12 15V3M8 7l4-4 4 4M6 11H5v10h14V11h-1"/></svg>',
  trash: '<svg class="i" viewBox="0 0 24 24"><path d="M4 7h16M9 7V4h6v3M6 7l1 13h10l1-13"/></svg>',
  x: '<svg class="i" viewBox="0 0 24 24"><path d="M6 6l12 12M18 6L6 18"/></svg>',
  pen: '<svg class="i" viewBox="0 0 24 24"><path d="M4 20h4L19 9l-4-4L4 16z"/><path d="M13.5 6.5l4 4"/></svg>',
  save: '<svg class="i" viewBox="0 0 24 24"><path d="M12 3v12M8 11l4 4 4-4M5 21h14"/></svg>',
  okc: '<svg class="i" viewBox="0 0 24 24"><circle cx="12" cy="12" r="9.5"/><path d="M7.5 12.5l3 3 6-6.5"/></svg>',
  warn: '<svg class="i" viewBox="0 0 24 24"><path d="M12 3.8L21.3 20H2.7z"/><path d="M12 10v4.5M12 17.4h.01"/></svg>',
  bad: '<svg class="i" viewBox="0 0 24 24"><circle cx="12" cy="12" r="9.5"/><path d="M9 9l6 6M15 9l-6 6"/></svg>',
  check: '<svg class="i" viewBox="0 0 24 24" style="width:20px;height:20px"><path d="M5 12l5 5 9-10"/></svg>',
  plus: '<svg class="i" viewBox="0 0 24 24"><path d="M12 5v14M5 12h14"/></svg>',
};
const chev = '<span class="mut" aria-hidden="true" style="font-size:var(--t-title3)">›</span>';
/* Layout: phone (compact), phone on its side (land), iPad or Mac window (reg), wide enough for a sidebar (wide) */
const MQ = {
  reg: matchMedia('(min-width:700px) and (min-height:501px)'),
  wide: matchMedia('(min-width:1100px) and (min-height:501px)'),
  land: matchMedia('(orientation:landscape) and (max-height:500px)'),
};
const split = () => MQ.reg.matches;
function layout() {
  const b = document.body.classList;
  b.toggle('reg', MQ.reg.matches);
  b.toggle('wide', MQ.wide.matches);
  b.toggle('land', MQ.land.matches && !MQ.reg.matches);
  b.toggle('phone', !MQ.reg.matches && !MQ.land.matches); // 3.23 (Q08): iPhone upright, where the bars sit as Apple's do
}
// Q92 the tabs' own icons, in the exercise icons' style: solid parts (.gldot) and a soft one in the tab's own colour
// (.gltint). No transform in a drawing: the parts kit's bubble draws them again and leaves it out
const TABI = {
  // the sun coming up over a voice line
  today:
    '<svg class="i" viewBox="0 0 24 24"><path class="gltint" d="M5.7 15.5a6.3 6.3 0 0 1 12.6 0z"/><path d="M5.7 15.5a6.3 6.3 0 0 1 12.6 0M12 2.8v2.5M3.7 6.9l1.8 1.7M20.3 6.9l-1.8 1.7"/><path d="M2.5 19.8q2.375-3.8 4.75 0t4.75 0 4.75 0 4.75 0"/></svg>',
  progress:
    '<svg class="i" viewBox="0 0 24 24"><rect class="gltint" x="3" y="13.8" width="3.8" height="7.2" rx="1.7"/><rect class="gltint" x="10.1" y="8.7" width="3.8" height="12.3" rx="1.7"/><rect x="3" y="13.8" width="3.8" height="7.2" rx="1.7"/><rect x="10.1" y="8.7" width="3.8" height="12.3" rx="1.7"/><rect class="gldot" x="16.3" y="2.3" width="5.6" height="19.6" rx="2.6"/></svg>',
  songs:
    '<svg class="i" viewBox="0 0 24 24"><path class="gltint" d="M4.5 5.2a2.7 2.7 0 0 1 2.7-2.7h9.6a2.7 2.7 0 0 1 2.7 2.7v13.6a2.7 2.7 0 0 1-2.7 2.7H7.2a2.7 2.7 0 0 1-2.7-2.7z"/><path d="M4.5 5.2a2.7 2.7 0 0 1 2.7-2.7h9.6a2.7 2.7 0 0 1 2.7 2.7v13.6a2.7 2.7 0 0 1-2.7 2.7H7.2a2.7 2.7 0 0 1-2.7-2.7zM12.4 15.4V7c.4 1.7 2.6 1.8 3.1 3.8"/><circle class="gldot" cx="10.3" cy="15.6" r="2.6"/></svg>',
  // the page's tiles, one picked
  exercises:
    '<svg class="i" viewBox="0 0 24 24"><rect class="gltint" x="3" y="3" width="7.6" height="7.6" rx="2.2"/><rect class="gltint" x="13.4" y="13.4" width="7.6" height="7.6" rx="2.2"/><rect x="3" y="3" width="7.6" height="7.6" rx="2.2"/><rect x="13.4" y="13.4" width="7.6" height="7.6" rx="2.2"/><rect x="3" y="13.4" width="7.6" height="7.6" rx="2.2"/><circle class="gldot" cx="17.2" cy="6.8" r="4.3"/></svg>',
  search:
    '<svg class="i" viewBox="0 0 24 24"><circle class="gltint" cx="10.2" cy="10.2" r="6.9"/><circle cx="10.2" cy="10.2" r="6.9"/><path d="M15.1 15.1 18 18"/><path d="M17.6 17.6 20.2 20.2" stroke-width="3.7"/></svg>',
};
// 3.17: Today, Progress, Songs, Exercises (the tab bar, iPad's top capsule, the sidebar and Cmd/Ctrl + 1–5); Q77
// (D24) Search is the fifth
const TABS = () => [
  ['today', 'Today', TABI.today],
  ['history', 'Progress', TABI.progress],
  ['songs', 'Songs', TABI.songs],
  ['exercises', 'Exercises', TABI.exercises],
  ['find', 'Search', TABI.search],
];
// Settings opens from the gear on Today, so it belongs to Today
const tabOf = (t) => (t === 'settings' ? 'today' : t);

/* ===== Keyboard (Q13) =====
   One "is the user typing?" check and one place every shortcut goes through, so a shortcut never fires twice, while
   typing, or while a picker, sheet or recording is open. A shortcut is added with KEYS.add({when, run, repeat, typing,
   busy}); gestures.js listens once (KEYS.route, after every other keydown listener) and gives each key to the first
   shortcut whose when(e) is true. Fields that confirm with Enter check KEYS.enter(e). Escape isn't a shortcut: the
   handlers that close things keep doing so (songs.js, clock.js, events.js, search.js). */
const KEYS = (() => {
  const nav = typeof navigator === 'undefined' ? {} : navigator;
  // an iPhone, iPad or Mac (an iPad asking for the desktop site says Macintosh)
  const apple =
    /Mac|iPhone|iPad|iPod/.test(nav.platform || '') || /Macintosh|Mac OS X|iPhone|iPad|iPod/.test(nav.userAgent || '');
  const FIELD = 'input, textarea, select, [contenteditable=""], [contenteditable="true"]';
  const field = (n) => !!(n && n.nodeType === 1 && (n.isContentEditable || (n.matches && n.matches(FIELD))));
  // the key's own target, or whatever has the focus, takes text
  const typing = (e) => field(e && e.target) || field(document.activeElement);
  // Cmd on Apple devices, Ctrl elsewhere, never both: Ctrl+E, N, F and the rest stay text editing on a Mac or iPad
  const mod = (e) => (apple ? e.metaKey && !e.ctrlKey : e.ctrlKey && !e.metaKey);
  // still composing text in another script (Japanese, Chinese, Korean…); Safari's last key reports 229
  const composing = (e) => !!(e.isComposing || e.keyCode === 229);
  // Enter that confirms a field, not the Enter that ends composing
  const enter = (e) => e.key === 'Enter' && !composing(e);
  // a picker, sheet or recording is open
  const busy = () => !!(U.sheet || rec || (typeof CK !== 'undefined' && CK.pk));
  const list = [];
  /* {when(e): is this the shortcut, run(e), repeat: a held key repeats it (moves, not toggles),
      typing: it works while typing, busy: it works while a picker, sheet or recording is open} */
  const add = (s) => list.push(s);
  function route(e) {
    if (e.defaultPrevented || composing(e)) return; // another control has it, or it's text being composed
    for (const s of list) {
      if (!s.when(e)) continue;
      if ((!s.typing && typing(e)) || (!s.busy && busy())) continue;
      e.preventDefault();
      if (e.repeat && !s.repeat) return; // holding the key: once only
      s.run(e);
      return;
    }
  }
  /* Q64 keys held down (J, K, L as in Resolve): KEYS.held is the lower-case keys down now, from the same keydown
     listener (route) and a keyup one (up). It's cleared when the window loses focus or the app is hidden, so a key
     let go elsewhere never stays held. ups: {when(e), run(e)} for a key let go (K and L ending a slow play). seen: a
     key has been pressed on this device since the app opened (a keyboard is attached), for ⋯ › Keyboard shortcuts. */
  const held = new Set(),
    ups = [];
  let seen = false;
  const kname = (e) => String(e.key || '').toLowerCase();
  function down(e) {
    seen = true;
    if (!composing(e) && !typing(e)) held.add(kname(e));
  }
  function up(e) {
    const k = kname(e),
      was = held.has(k);
    held.delete(k);
    if (!was) return;
    for (const s of ups) if (s.when(e)) s.run(e);
  }
  function clearHeld() {
    if (!held.size) return;
    const was = [...held];
    held.clear();
    was.forEach((k) => ups.forEach((s) => s.when({ key: k, blur: true }) && s.run({ key: k, blur: true })));
  }
  const addUp = (s) => ups.push(s);
  const route0 = route;
  const routeAll = (e) => {
    down(e);
    route0(e);
  };
  if (typeof window !== 'undefined') {
    window.addEventListener('keyup', up);
    window.addEventListener('blur', clearHeld);
    document.addEventListener('visibilitychange', () => document.hidden && clearHeld());
  }
  return {
    apple,
    typing,
    mod,
    composing,
    enter,
    busy,
    add,
    route: routeAll,
    held,
    isHeld: (k) => held.has(k),
    addUp,
    clearHeld,
    seen: () => seen,
  };
})();
const seg = (a, key, v) =>
  '<div class="seg pk-seg" role="group"><span class="pk-seg-ind" aria-hidden="true"></span>' +
  [1, 2, 3]
    .map(
      (n) =>
        '<button data-a="' +
        a +
        '" data-k="' +
        esc(key) +
        '" data-v="' +
        n +
        '" class="' +
        (v === n ? 'on' : '') +
        '" aria-pressed="' +
        (v === n) +
        '" aria-label="Level ' +
        n +
        '">' +
        n +
        '</button>'
    )
    .join('') +
  '</div>';
const segF = (a, key, v) =>
  '<div class="seg pk-seg" role="group"><span class="pk-seg-ind" aria-hidden="true"></span>' +
  [0, 1, 2, 3]
    .map(
      (n) =>
        '<button data-a="' +
        a +
        '" data-k="' +
        esc(key) +
        '" data-v="' +
        n +
        '" class="' +
        (n ? '' : 'sk ') +
        (v === n ? 'on' : '') +
        '" aria-pressed="' +
        (v === n) +
        '" aria-label="' +
        (n ? 'Level ' + n : 'Skip') +
        '">' +
        (n || 'Skip') +
        '</button>'
    )
    .join('') +
  '</div>';
const songTile =
  '<span class="tile" style="background:var(--coral)">' +
  GL('<rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0 0 14 0M12 18v3"/>') +
  '</span>';
// Q53: picking chips are the kit's (part 18); .pk-static, since the app's own action decides what's picked
const chipsHTML = (list, sel, key) =>
  '<div class="chips pk-chips pk-static">' +
  list
    .map(
      (w) =>
        '<button class="chip pk-chip' +
        (sel.includes(w) ? ' on' : '') +
        '" data-a="wTog" data-v="' +
        esc(w) +
        '" aria-pressed="' +
        sel.includes(w) +
        '">' +
        esc(w) +
        '</button>'
    )
    .join('') +
  '<button class="chip add" data-a="addWord" data-k="' +
  esc(key) +
  '">+ Your own</button></div>';
function noteBlock(id, val, ph) {
  return (
    '<div class="notebox"><textarea class="field" id="' +
    id +
    '" maxlength="200" placeholder="' +
    esc(ph) +
    '" aria-label="Note">' +
    esc(val || '') +
    '</textarea></div>'
  );
}
// swipe-to-delete row wrapper
const sw = (inner, sheet, k) =>
  '<div class="sw" data-sw="1" data-fk="' +
  esc(sheet + ':' + k) +
  '"><button class="swdel" data-a="sheet" data-v="' +
  sheet +
  '" data-k="' +
  esc(k) +
  '" tabindex="-1">Delete</button><div class="fg">' +
  inner +
  '</div></div>';

/* ===== Keeping the screen on (Q22) =====
   One screen wake lock shared by everything that wants the screen to stay on: Song Clock's Stay awake while timing
   ('ck', clock.js) and a running session ('sess', sclock.js). The lock is held while anyone wants it and released when
   nobody does. iOS releases it when the app is hidden; the next set() asks again. It fails quietly: no Wake Lock (an
   older iPhone, or a Home Screen app that refuses it) just means the screen may sleep. cb(granted) runs once, when the
   request settles. */
const AWAKE = (() => {
  const want = {},
    cbs = [];
  let lock = null,
    busy = false;
  const any = () => Object.keys(want).some((k) => want[k]);
  function settle(ok) {
    cbs.splice(0).forEach((f) => {
      try {
        f(ok);
      } catch (e) {}
    });
  }
  function sync() {
    try {
      if (any() && !lock && !busy) {
        if (!navigator.wakeLock || !navigator.wakeLock.request) return settle(false);
        busy = true;
        navigator.wakeLock
          .request('screen')
          .then((l) => {
            busy = false;
            if (!any()) {
              settle(false);
              return l.release().catch(() => {});
            }
            lock = l;
            l.addEventListener('release', () => {
              if (lock === l) lock = null;
            });
            settle(true);
          })
          .catch(() => {
            busy = false;
            settle(false);
          });
      } else if (!any() && lock) {
        const l = lock;
        lock = null;
        settle(false);
        l.release().catch(() => {});
      } else if (any() && lock) settle(true);
      else if (!any()) settle(false);
    } catch (e) {
      busy = false;
      settle(false);
    }
  }
  function set(who, on, cb) {
    want[who] = !!on;
    if (cb && on) cbs.push(cb);
    sync();
  }
  return { set, held: () => !!lock, wants: (w) => !!want[w] };
})();

/* ===== UI state ===== */
// Q90 Progress's range, as last picked on its pill: {range} in vocalLook (settings.js), this device only. W, or anything
// that isn't a range, is the default
const RANGES = ['D', 'W', 'M', '6M', 'Y', 'All'];
function lookObj() {
  try {
    const o = JSON.parse(localStorage.getItem('vocalLook') || '{}');
    return o && typeof o === 'object' && !Array.isArray(o) ? o : {};
  } catch (e) {
    return {};
  }
}
const savedRange = () => {
  const r = lookObj().range;
  return RANGES.includes(r) ? r : 'W';
};
function saveRange(r) {
  const o = lookObj();
  o.range = r;
  try {
    localStorage.setItem('vocalLook', JSON.stringify(o));
  } catch (e) {}
}
const freshU = () => ({
  logOpen: [],
  logAll: false,
  logPick: null,
  logDrawn: false,
  range: savedRange(),
  roff: 0,
  pick: null,
  tab: 'today',
  view: null,
  exId: null,
  exTab: 'summary',
  coachBack: null, // where the coach video player's Back goes (3.16)
  setPg: null, // the Settings page open when view is 'set' (3.21)
  sheet: null,
  sd: {},
  histTab: 'sessions',
  clock: false,
  noteOpen: null,
  calMonth: null,
  calDay: null,
  songId: null,
  sMode: 'practise',
  sEdit: null,
  sq: '',
  sFocus: false,
  sList: false,
  sSel: [],
  sDraft: null,
  sRet: null,
  sSec: null,
  sHint: 0,
  sOrder: 'start',
  fq: '', // 3.22 Search: what's typed on the search page, the groups showing all, and focus on the next draw
  fAll: [],
  fFocus: false,
  // Q19 the one-page session: each exercise row's box ('open', 'fold' or 'shut', keyed 'f:<id>' or 'r:<id>'), the
  // finished step reopened (0 or 1, else null), the order of More exercises, and the coach window's choice for this
  // step (null: the step's default)
  rings: {},
  fEdit: null,
  rSort: 'old',
  cvWin: null,
  saved: null, // Q21 the Session saved screen: {k: the session's id}
});
let U = freshU();
let E = null,
  bgRec = null, // Q84 the recording that leaving the app stopped, until coming back has said what became of it
  lastLayerKey = '';
let rec = null,
  player = null,
  playingId = null,
  pendingImport = null,
  pendingExport = null;
