/* Vocal Sessions · clock.js
   Song Clock (3.18, phase A1): timing for a song's lyrics. Play along with the words filling as they're sung, and check
   the timing line by line. Q05 (Song Clock: Tap Re-Anchor): timing runs off the song's own track on this device. Section
   starts and lines are placed on the track's waveform (the track player's line lane), fixed in place while playing along
   (punch-in), or flagged with a marker; the hold menu on a lyric line retimes it, plays from it or marks it. Sync by
   sections (tapping along to music on another device) is retired.
   Timing says when; marks say how. Timing is its own layer on the song record (sg.timing) and never changes the
   lyrics, sections, marks or takes.
   Plain script (not a module): files share one global scope and load in the order listed in index.html. */

/* ===== Song Clock: the numbers ===== */
const CK_LAG = 0.15; // seconds taken off every tap or press, for the time a finger takes
const CK_MIN = 0.1; // a line lasts at least this long, and starts at least this long after the one before
const CK_DOT = 1.2; // a gap after a line longer than this gets an automatic breath dot
const CK_GAP = 0.35; // the gap left between lines spread evenly
const CK_SB = 0.25; // Q05: a gap this long after a placed line (with no breath mark of Ivan's) is a suggested breath
const CK_HOLD = 500; // Q05: ms held for punch-in (the lyric line's hold menu is the parts kit's 700 ms since Q41)
const CK_MAXLEN = 20 * 60 + 59; // the song length picker goes to 20:59
const CK_TILES = ['timing', 'check', 'key', 'marks', 'blur', 'snap', 'awake', 'lyrics', 'track']; // 3.19: track; Q05: Sync again retired
const CK_MP = ['off', 'breaths', 'active']; // Marks while playing (Q03 added Active layer to the cycle)

// what's on screen now; nothing here is saved
const CK = {
  songId: null, // the song play-along belongs to
  on: false, // play-along is on
  ever: false, // it has been started since it was turned on
  pc: { base: 0, perf: 0, run: false }, // the play-along clock
  head: false, // the pencil: title, artist and length edited in place
  gridEdit: false, // the controls grid is choosing what to pin
  ret: null, // where Check timing goes back to
  undo: {}, // Q17: each song's own Undo steps (song id → the timing as it was before each change), for the Undo toasts
  undoId: null, // Q17: the song the last change was made to: an Undo toast undoes that song's last step
  lastA: -2, // the line play-along last drew as current
  sig: '', // what the play-along view was built from
  raf: 0,
  fake: null, // tests: a clock that only moves when told (ms)
  wlWant: false, // the wake lock is wanted now (held through AWAKE, Q22)
  pk: null, // the length picker on screen
  lastTxt: '',
  mute: false, // Q02: the backing audio muted (this time only; it starts on)
  pi: null, // Q05 punch-in: holding the lyrics while playing along {x, y, t (when pressed), timer, on, i}
  piAt: 0, // when a punch-in ended (its click isn't also a tap on a line)
  lm: null, // Q05 the hold menu on a lyric line: {o, li}
  mdl: null, // Q14: the timing model kept between frames ({sg, t, o, s, M}), dropped by every redraw and ckStore
  dom: null, // Q14: the big view's lines, words and dots, looked up once per build (ckDom)
  drawn: null, // Q14: what the big view's lines were built from ({base, tim}), so a timing change patches its dots
  input: null, // Q64 the timing input running ('punch' or 'lane'): the others wait (the timing guard)
  pending: null, // Q64 a change waiting on the preview's Apply ({id, ch, o})
  lastRefused: '', // Q64 why the guard last refused a write (for the tests)
  lastWrite: null, // Q64 the last write the guard let through ({id, changed, kept, source})
};

/* ===== Song Clock: the clock ===== */
const ckMs = () => (CK.fake != null ? CK.fake : performance.now());
const ckClk = (c) => (c.run ? c.base + (ckMs() - c.perf) / 1000 : c.base);
// Q02: while play-along plays the song's track, its time is the track's (so speed, a stall or a seek all follow);
// until the audio is playing, Song Clock's own clock carries on
function ckNow(c) {
  if (c === CK.pc && c.run) {
    const v = TRACK.alongNow(CK.songId);
    if (v != null) return v;
  }
  return ckClk(c);
}
// the track stopped under play-along (lock screen, another sound, the end of the track): play-along pauses too
function ckAlongStopped() {
  if (CK.pc.run) ckPause();
}
function ckSet(c, t) {
  c.base = Math.max(0, t);
  c.perf = ckMs();
}
function ckGo(c) {
  if (c.run) return;
  c.perf = ckMs();
  c.run = true;
}
function ckHalt(c) {
  if (!c.run) return;
  c.base = ckNow(c);
  c.run = false;
}
const ckFmt = (t) => {
  t = Math.max(0, t || 0);
  const m = Math.floor(t / 60),
    s = Math.floor(t - m * 60);
  return m + ':' + String(s).padStart(2, '0');
};
// vowel groups: how a line's time is shared between its words
const ckSyl = (w) =>
  Math.max(
    1,
    (
      String(w)
        .toLowerCase()
        .match(/[aeiouy]+/g) || []
    ).length
  );

/* ===== Song Clock: this device's settings (in vocalSongPrefs, never backed up) ===== */
function ckPrefs() {
  const p = sgp();
  if (p.ckReady) return p;
  const o = Object.assign({}, p); // sgp() keeps these keys as they were stored; they're checked here
  // Marks while playing is a string, so Marks 1 can add 'active' without changing anything stored
  p.marksPlaying = CK_MP.includes(o.marksPlaying) ? o.marksPlaying : 'breaths';
  p.blurAhead = typeof o.blurAhead === 'boolean' ? o.blurAhead : true;
  p.snapping = typeof o.snapping === 'boolean' ? o.snapping : true;
  p.stayAwake = typeof o.stayAwake === 'boolean' ? o.stayAwake : true;
  p.pins = Array.isArray(o.pins)
    ? o.pins.filter((x, i, a) => CK_TILES.includes(x) && a.indexOf(x) === i).slice(0, 3)
    : ['timing', 'key'];
  Object.defineProperty(p, 'ckReady', { value: true, enumerable: false });
  return p;
}
function ckPref(k, v) {
  ckPrefs()[k] = v;
  saveSGP();
}

/* ===== Song Clock: checking saved timing =====
   sg.timing = {len, est, slots: {o: {lines: [[start, end|null], …], anch, marks: [line…]}}}
   Timing belongs to places in the running order (o), not to sections: Chorus 2 is sung at a different time from
   Chorus 1. Anything malformed is dropped without touching the rest of the song.
   Q15: fields this version doesn't know are kept at every level (the timing, each slot, and each line's items after
   its start and end), as they are; new ones go in `ext` (`timing.ext`, `slot.ext`, `[start, end, ext]`). ckStore()
   keeps them too.
   Q17: `real` (until 3.37: the clock matched the music app's time) was never used. It stays a known field so old
   saved timing that has it still loads, and it's dropped as the timing is checked; nothing writes it now. */
const CK_T_KNOWN = ['len', 'real', 'est', 'lenLink', 'slots'],
  CK_S_KNOWN = ['lines', 'anch', 'marks', 'fix', 'sb'];
// a line's items after its start and end (Q15: its `ext`), copied
const ckLineExtra = (r) => (Array.isArray(r) && r.length > 2 ? JSON.parse(JSON.stringify(r.slice(2))) : []);
// timing with nothing in it: no length, no slots and nothing a newer version added
const ckEmpty = (t) =>
  t.len == null && !Object.keys(t.slots || {}).length && !Object.keys(dataExtras(t, CK_T_KNOWN)).length;
function cleanTiming(t, sg) {
  if (!t || typeof t !== 'object' || Array.isArray(t)) return null;
  const num = (x) => typeof x === 'number' && isFinite(x) && x >= 0;
  const out = Object.assign(dataExtras(t, CK_T_KNOWN), {
    len: num(t.len) && t.len > 0 && t.len <= CK_MAXLEN ? Math.round(t.len) : null,
    est: t.est === true,
    slots: {},
  });
  // 3.20: the length follows the song's track (set when a track is added; unlinked by hand)
  if (t.lenLink === true && out.len != null) out.lenLink = true;
  const order = sg && Array.isArray(sg.order) ? sg.order : [];
  const src = t.slots && typeof t.slots === 'object' && !Array.isArray(t.slots) ? t.slots : {};
  order.forEach((x) => {
    const sec = sg.sections && sg.sections[x.sid],
      s = src[x.o];
    if (!sec || !s || typeof s !== 'object' || Array.isArray(s) || !Array.isArray(s.lines)) return;
    const n = sec.lines.length;
    let prev = null;
    const lines = [];
    for (let i = 0; i < n; i++) {
      const r = s.lines[i];
      let a = Array.isArray(r) && num(r[0]) ? r[0] : null,
        b = Array.isArray(r) && num(r[1]) ? r[1] : null;
      // in order and never overlapping: a line that starts too soon after the one before loses its time
      if (a != null && prev && prev[0] != null && a < prev[0] + CK_MIN - 1e-6) a = null;
      if (a == null) b = null;
      else {
        if (prev && prev[1] != null && prev[1] > a) prev[1] = a;
        if (b != null && b < a + CK_MIN - 1e-6) b = null;
      }
      const l = [a, b].concat(ckLineExtra(r));
      lines.push(l);
      if (a != null) prev = l;
    }
    const list = (a) =>
      (Array.isArray(a) ? a : [])
        .filter((m, i, arr) => Number.isInteger(m) && m >= 0 && m < n && arr.indexOf(m) === i)
        .sort((p, q) => p - q);
    const slot = Object.assign(dataExtras(s, CK_S_KNOWN), { lines, anch: s.anch === true, marks: list(s.marks) });
    // Q05 (optional, older versions drop them): lines placed by hand on an estimated song, and suggested breaths (a gap
    // after a placed line). A suggested breath goes once the line has a breath mark of Ivan's
    const fix = list(s.fix),
      sb = list(s.sb).filter((li) => lines[li][0] != null && !MARKS.breaths(sec, li).some(Boolean));
    if (fix.length) slot.fix = fix;
    if (sb.length) slot.sb = sb;
    out.slots[x.o] = slot;
  });
  if (ckEmpty(out)) return null;
  return out;
}

/* ===== Song Clock: the song's lines, one after another ===== */
// every line in running order: {o, sid, li, k (place in the order), words, br (a breath mark of Ivan's on it)}
function ckLines(sg) {
  const L = [];
  if (!hasLyrics(sg)) return L;
  sg.order.forEach((x, k) => {
    const sec = sg.sections[x.sid];
    sec.lines.forEach((words, li) =>
      L.push({
        o: x.o,
        sid: x.sid,
        li,
        k,
        words,
        syl: words.map(ckSyl),
        br: MARKS.breaths(sec, li), // Q03: the layered marks (marks.js)
      })
    );
  });
  return L;
}
// a section's first line, as an index into ckLines
const ckFirst = (L, k) => L.findIndex((l) => l.k === k);
const ckEstDur = (l) => Math.max(1.2, l.syl.reduce((a, b) => a + b, 0) * 0.3);
const ckSynced = (sg) => !!(sg && sg.timing && hasLyrics(sg) && ckRaw(sg, ckLines(sg)).some((t) => t[0] != null));
// the saved times, one [start, end] per line (null where there's none)
function ckRaw(sg, L) {
  const s = (sg.timing && sg.timing.slots) || {};
  return L.map((l) => {
    const r = s[l.o] && s[l.o].lines[l.li];
    return r ? [r[0], r[1]] : [null, null];
  });
}
// times to play from: lines without a time are spread between their neighbours, and the estimates are kept in order.
// placed (Q12): the lines Ivan placed, which are never moved (ckOrder)
function ckFill(L, raw, placed) {
  const T = raw.map((r) => [r[0], r[1]]),
    n = T.length;
  let i = 0;
  while (i < n) {
    if (T[i][0] != null) {
      i++;
      continue;
    }
    let j = i;
    while (j < n && T[j][0] == null) j++;
    const p = i - 1,
      durs = [];
    for (let m = i; m < j; m++) durs.push(ckEstDur(L[m]));
    const tot = durs.reduce((a, b) => a + b, 0) + CK_GAP * (durs.length - 1);
    let from = p >= 0 ? ckEnd(L, T, p) + CK_GAP : null,
      to = j < n ? T[j][0] - CK_GAP : null,
      sc = 1;
    if (from == null) from = to != null ? Math.max(0, to - tot) : 0;
    if (to != null && to - from > 0.2) sc = Math.min(1, (to - from) / tot);
    else if (to != null) {
      // Q12: no room (the lines either side touch): squeeze them in between the two starts, so neither line moves
      const lo = p >= 0 ? T[p][0] : 0,
        st = (T[j][0] - lo) / (j - i + 1);
      if (st > 0) {
        for (let m = i; m < j; m++) {
          const a = lo + st * (m - i + 1);
          T[m] = [+a.toFixed(3), +(a + st).toFixed(3)];
        }
        i = j;
        continue;
      }
    }
    let t = from;
    for (let m = i; m < j; m++) {
      const d = durs[m - i] * sc;
      T[m] = [+t.toFixed(3), +(t + d).toFixed(3)];
      t += d + CK_GAP * sc;
    }
    i = j;
  }
  ckOrder(T, placed);
  return T;
}
// a line's end: its own, else the next line's start or an estimate (0.3 s a syllable, at least 1.2 s)
function ckEnd(L, T, i) {
  if (T[i][1] != null) return T[i][1];
  const nx = i + 1 < T.length && T[i + 1][0] != null ? T[i + 1][0] : Infinity;
  return Math.min(nx, T[i][0] + ckEstDur(L[i]));
}
// lines in order and never overlapping: each starts at least 0.1 s after the one before, which ends by then.
// placed (Q12): lines Ivan placed by hand are never rewritten, only estimates; placed lines out of order are left as they
// are and flagged on Check timing (ckOverlaps). Without it every line counts as an estimate
function ckOrder(T, placed) {
  let prev = null,
    pi = -1;
  T.forEach((l, i) => {
    if (l[0] == null) return;
    if (!(placed && placed[i])) {
      if (l[0] < 0) l[0] = 0;
      if (prev && l[0] < prev[0] + CK_MIN) l[0] = +(prev[0] + CK_MIN).toFixed(3);
      if (l[1] != null && l[1] < l[0] + CK_MIN) l[1] = +(l[0] + CK_MIN).toFixed(3);
    }
    // the line before (an estimate) ends by the time this one starts
    if (prev && !(placed && placed[pi]) && prev[1] != null && prev[1] > l[0] && l[0] >= prev[0] + CK_MIN - 1e-6) prev[1] = l[0];
    prev = l;
    pi = i;
  });
  return T;
}
// Q12: placed lines that overlap (start before an earlier placed line, or begin before the one before ends), for Check
// timing. Nothing is rewritten: Ivan re-times them
function ckOverlaps(M) {
  const out = M.L.map(() => false);
  let top = -1,
    pp = -1;
  M.raw.forEach((r, i) => {
    if (!M.placed[i]) return;
    if (top >= 0 && r[0] < M.raw[top][0] + CK_MIN - 1e-6) out[i] = out[top] = true;
    if (pp >= 0 && M.raw[pp][1] != null && M.raw[pp][1] > r[0] + 1e-3) out[i] = out[pp] = true;
    if (top < 0 || r[0] > M.raw[top][0]) top = i;
    pp = i;
  });
  return out;
}
// Q12: the starts of the nearest placed lines before and after line i: the limits for punch-in, Start here and dragging
// on the lane. Estimates are never limits. Placed lines out of order give no limits
function ckBounds(M, i) {
  let lo = null,
    hi = null;
  for (let j = i - 1; j >= 0; j--)
    if (M.placed[j]) {
      lo = M.raw[j][0];
      break;
    }
  for (let j = i + 1; j < M.L.length; j++)
    if (M.placed[j]) {
      hi = M.raw[j][0];
      break;
    }
  return lo != null && hi != null && hi < lo + 2 * CK_MIN ? [null, null] : [lo, hi];
}
function ckAt(T, t) {
  let a = -1;
  for (let i = 0; i < T.length; i++) {
    if (T[i][0] == null) continue;
    if (T[i][0] <= t) a = i;
    else break;
  }
  return a;
}
// everything play-along and Check timing need for one song
function ckModel(sg) {
  const L = ckLines(sg),
    raw = ckRaw(sg, L);
  const slots = (sg.timing && sg.timing.slots) || {},
    est = !!(sg.timing && sg.timing.est),
    has = (l, k) => !!(slots[l.o] && (slots[l.o][k] || []).includes(l.li)),
    first = sg.order.map((x, k) => ckFirst(L, k)),
    // Q12: a section start only counts as set while its first line has a time
    anch = sg.order.map((x, k) => !!(slots[x.o] && slots[x.o].anch) && first[k] >= 0 && raw[first[k]][0] != null),
    // Q05: a line is estimated until it has its own time: filled in between its neighbours, or spread evenly from
    // section starts and not yet placed by hand (drawn dashed on the line lane)
    E = L.map((l, i) => raw[i][0] == null || (est && !has(l, 'fix'))),
    // Q12: placed: a time Ivan set (a line placed by hand, or a set section start). Never moved by ckOrder, and the
    // only limits for punch-in and the lane (ckBounds)
    placed = L.map((l, i) => raw[i][0] != null && (!E[i] || (anch[l.k] && first[l.k] === i))),
    T = ckFill(L, raw, placed);
  return {
    sg,
    L,
    raw,
    T,
    anch,
    marks: L.map((l) => has(l, 'marks')),
    est: E,
    placed,
    sb: L.map((l) => has(l, 'sb')),
    end: (i) => ckEnd(L, T, i),
  };
}
// Q14: the same model, kept between frames for the readers that run every frame (ckTick, the window's text), as
// track.js keeps its own. It's built again after every redraw (CLOCK.after), any change written through ckStore, or a
// new timing, order or sections object. Writers never use it: they build their own with ckModel
function ckModelK(sg) {
  const c = CK.mdl;
  if (c && c.sg === sg && c.t === sg.timing && c.o === sg.order && c.s === sg.sections) return c.M;
  const M = ckModel(sg);
  CK.mdl = { sg, t: sg.timing, o: sg.order, s: sg.sections, M };
  return M;
}
// write lines' times (and section starts, to-do markers) back into the song, and save. fix (Q05): which lines were
// placed by hand, one per line (left out: as they were)
function ckStore(sg, L, T, anch, marks, flags, fix) {
  const old = sg.timing || {},
    os = old.slots || {},
    slots = {};
  // Q15: each slot keeps the fields this version doesn't know, and each line its items after start and end
  sg.order.forEach((x, k) => {
    slots[x.o] = Object.assign(dataExtras(os[x.o], CK_S_KNOWN), { lines: [], anch: !!(anch && anch[k]), marks: [] });
  });
  const fx = L.map((l, i) => (fix ? !!fix[i] : !!(os[l.o] && (os[l.o].fix || []).includes(l.li))));
  L.forEach((l, i) => {
    const s = slots[l.o];
    s.lines[l.li] = [T[i][0] == null ? null : +T[i][0].toFixed(3), T[i][1] == null ? null : +T[i][1].toFixed(3)].concat(
      ckLineExtra(os[l.o] && Array.isArray(os[l.o].lines) && os[l.o].lines[l.li])
    );
    if (marks && marks[i]) s.marks.push(l.li);
    if (fx[i]) (s.fix || (s.fix = [])).push(l.li);
  });
  const t = Object.assign(
    dataExtras(old, CK_T_KNOWN),
    { len: old.len == null ? null : old.len, est: !!old.est },
    old.lenLink && old.len != null ? { lenLink: true } : {},
    flags || {},
    { slots }
  );
  // Q05: an estimated song stops being estimated once every line has been placed by hand
  if (t.est && L.length && fx.every(Boolean)) t.est = false;
  if (!t.est) Object.keys(slots).forEach((o) => delete slots[o].fix);
  // suggested breaths: a gap of CK_SB or more between a placed line's end and the next placed line's start, on a line
  // with no breath mark of Ivan's (they only become marks when he taps one, in Phrasing)
  const real = (i) => T[i][0] != null && (!t.est || fx[i]);
  for (let i = 0; i + 1 < L.length; i++) {
    if (!real(i) || !real(i + 1) || T[i][1] == null || L[i].br.some(Boolean)) continue;
    if (T[i + 1][0] - T[i][1] < CK_SB - 1e-6) continue;
    const s = slots[L[i].o];
    (s.sb || (s.sb = [])).push(L[i].li);
  }
  sg.timing = t;
  CK.mdl = null; // Q14
  save();
}
/* ===== Q64 the timing guard (MAINTAINING › The timing guard) =====
   One door for every timing input: ckWrite(sg, change, {source}) works out the new timing, checks it, and only then
   calls ckStore(). Nothing else writes a song's line times (test_clock.py › guard checks the code).
   - change: {T, anch, marks, flags, fix}, the whole new timing in ckLines order (as ckStore takes it).
   - source: who it's from, kept on each line it sets, in the line's ext (Q15): 'hand' (you placed it: punch-in, the
     lane, Start here / End here, Retime), 'marker' (a marker made a section start), 'sheet' (from sheet music:
     Q75, fromsheet.js) or 'est' (estimated). Old lines with none count as 'hand' if fix says so or the song isn't
     estimated, else 'est'. Who wins: hand, marker, sheet, est. A lower source never replaces a higher one: those lines
     stay as they were (the preview says how many).
   - The check: every time a finite number from 0 to the song's length, each start before its end, the lines it moves
     in order with the placed lines either side (CK_MIN apart), and nothing that had a time losing it (unless the input
     clears on purpose: a shorter track's Trim). If anything fails nothing is written: a toast, and the reason in the
     console ([timing guard]).
   - One input at a time: while punch-in or a lane drag runs (CK.input), any other write is refused with "Finish
     tapping first", and the lane and its buttons are dimmed (body.ckbusy). Reading timing is never blocked.
   - A preview first when a change made for you (spread from a marker, a new estimate) would change more than one
     line: "34 lines get times. 6 of yours stay as they are." Apply · Cancel (sheet ckPrev).
   - Undo: the timing before each write, the last 10 for each song, kept on this device (vocalTimingUndo), never in
     backups. Every write's toast has Undo; ⋯ › Undo timing change steps back further. */
const CK_SRC = ['hand', 'marker', 'sheet', 'est']; // who wins, highest first
const CK_UNDO_KEY = 'vocalTimingUndo',
  CK_UNDO_MAX = 10;
// a line's ext (Q15), or null; with a patch, its fields are set there and saved (Q75's Keep mine: no time changes, so it
// isn't a write through the door). An ext that isn't ours is left as it is
function ckLineExt(sg, l, patch) {
  const sl = sg.timing && sg.timing.slots && sg.timing.slots[l.o],
    r = sl && Array.isArray(sl.lines) ? sl.lines[l.li] : null;
  if (!r) return null;
  const ours = r[2] == null || (typeof r[2] === 'object' && !Array.isArray(r[2]));
  if (patch && ours) {
    r[2] = Object.assign({}, r[2] || {}, patch);
    save();
  }
  return ours ? r[2] || null : null;
}
const ckRank = (s) => (CK_SRC.includes(s) ? CK_SRC.indexOf(s) : CK_SRC.length);
// a line's source, as saved: its ext's src, else the old rule
function ckSrc(sg, l) {
  const t = sg.timing,
    sl = t && t.slots && t.slots[l.o],
    r = sl && Array.isArray(sl.lines) ? sl.lines[l.li] : null;
  if (!r || r[0] == null) return null;
  const x = r[2];
  if (x && typeof x === 'object' && !Array.isArray(x) && CK_SRC.includes(x.src)) return x.src;
  return t.est && !(sl.fix || []).includes(l.li) ? 'est' : 'hand';
}
// the song's length for the check: the timing's, else the track's on this device
function ckLenOf(sg) {
  const t = sg.timing;
  if (t && t.len > 0) return t.len;
  const m = typeof TRACK !== 'undefined' && TRACK.meta(sg.id);
  if (m && m.dur > 0) return m.dur;
  return sg.track && sg.track.dur > 0 ? sg.track.dur : null;
}
const ckSame = (a, b) => (a == null ? b == null : b != null && Math.abs(a - b) < 1e-6);
// the check: '' when the new timing is fine, else why not
function ckCheck(sg, L, B, T, o) {
  const len = ckLenOf(sg),
    ok = (x) => x == null || (typeof x === 'number' && isFinite(x) && x >= 0 && (len == null || x <= len + 0.05));
  if (!Array.isArray(T) || T.length !== L.length) return 'wrong number of lines';
  const moved = [];
  const num = (x) => x == null || (typeof x === 'number' && isFinite(x) && x >= 0);
  for (let i = 0; i < T.length; i++) {
    const r = T[i];
    if (!Array.isArray(r) || !num(r[0]) || !num(r[1])) return 'line ' + i + ' has a time that isn’t a number from 0';
    // past the song's length: only for what this change moves (older timing past a length set later stays as it is)
    const mv = !ckSame(B[i][0], r[0]) || !ckSame(B[i][1], r[1]);
    if (mv && (!ok(r[0]) || !ok(r[1]))) return 'line ' + i + ' is past the song’s length';
    if (r[0] == null && r[1] != null) return 'line ' + i + ' has an end with no start';
    if (r[0] != null && r[1] != null && r[1] < r[0] + CK_MIN - 1e-6) return 'line ' + i + ' ends before it starts';
    if (B[i][0] != null && r[0] == null && !(o.clears && o.clears[i])) return 'line ' + i + ' would lose its time';
    if (mv) moved.push(i);
  }
  // the lines that moved stay in order with the timed lines either side, CK_MIN apart (a pair that was already out of
  // order may stay so: Q12's nudge moves every line, in order or not)
  for (const i of moved) {
    const s = T[i][0];
    if (s == null) continue;
    for (let j = i - 1; j >= 0; j--)
      if (T[j][0] != null) {
        const was = B[j][0] != null && B[i][0] != null && B[i][0] < B[j][0] + CK_MIN - 1e-6;
        if (s < T[j][0] + CK_MIN - 1e-6 && !was) return 'line ' + i + ' starts before line ' + j;
        break;
      }
    for (let j = i + 1; j < T.length; j++)
      if (T[j][0] != null) {
        const was = B[j][0] != null && B[i][0] != null && B[j][0] < B[i][0] + CK_MIN - 1e-6;
        if (T[j][0] < s + CK_MIN - 1e-6 && !was) return 'line ' + j + ' starts before line ' + i;
        break;
      }
  }
  return '';
}
// Q87: the app's own guesses (free) make room for the lines either side, and for the end of the song. Each run of
// guesses that's in the way is moved and squeezed into the space left, its shape kept; with no room at all its lines
// lose their times (clears) and are filled in again (ckFill). Runs that fit, and every other line, stay as they are
function ckGiveWay(L, B, T, free, len) {
  const out = T.map((r) => r.slice()),
    clears = {},
    ix = T.map((r, i) => i).filter((i) => T[i][0] != null),
    was = (x, y) => B[x][0] != null && B[y][0] != null && B[y][0] < B[x][0] + CK_MIN - 1e-6,
    hit = (x, y) => T[y][0] < T[x][0] + CK_MIN - 1e-6 && !was(x, y),
    past = (i) => len != null && Math.max(T[i][0], T[i][1] || 0) > len && !(ckSame(B[i][0], T[i][0]) && ckSame(B[i][1], T[i][1])),
    r3 = (x) => +x.toFixed(3);
  for (let a = 0, b; a < ix.length; a = b + 1) {
    b = a;
    if (!free[ix[a]]) continue;
    while (b + 1 < ix.length && free[ix[b + 1]]) b++;
    const run = ix.slice(a, b + 1),
      n = run.length,
      z = run[n - 1],
      p = a ? ix[a - 1] : -1,
      q = b + 1 < ix.length ? ix[b + 1] : -1;
    if (!((p >= 0 && hit(p, run[0])) || (q >= 0 && hit(z, q)) || run.some((i, m) => past(i) || (m && hit(run[m - 1], i))))) continue;
    const S = T[run[0]][0],
      E = Math.max(S + n * CK_MIN, T[z][1] != null ? T[z][1] : T[z][0] + ckEstDur(L[z])),
      floor = p >= 0 ? T[p][0] + CK_MIN : 0,
      top = q >= 0 ? T[q][0] : len != null ? len : Infinity,
      need = n * 2 * CK_MIN;
    // after the line before has ended, if there's room; else from just after its start
    let lo = Math.max(S, p >= 0 && T[p][1] != null ? Math.max(floor, T[p][1]) : floor);
    if (top - lo < need) lo = Math.max(floor, top - need);
    const hi = Math.min(top, lo + (E - S)),
      st = (hi - lo) / n;
    if (st < CK_MIN + 0.002) {
      run.forEach((i) => {
        out[i] = [null, null];
        clears[i] = true;
      });
      continue;
    }
    const f = (x) => (x == null ? null : r3(lo + ((x - S) * (hi - lo)) / (E - S))),
      W = run.map((i) => [f(T[i][0]), f(T[i][1])]),
      fits = W.every(
        (r, m) => (r[1] == null || (r[1] >= r[0] + CK_MIN && r[1] <= hi + 1e-3)) && r[0] >= lo - 1e-3 && (m + 1 < n ? W[m + 1][0] : hi) >= r[0] + CK_MIN
      );
    run.forEach((i, m) => (out[i] = fits ? W[m] : [r3(lo + st * m), r3(lo + st * (m + 1))]));
  }
  return { T: out, clears };
}
// one input at a time: punch-in or a lane drag running
function ckInput(kind) {
  CK.input = kind || null;
  document.body.classList.toggle('ckbusy', !!kind);
}
/* the door. o: {source, lines (the lines the input sets; left out: every line it changes), srcOf(i) (a line's source,
   for inputs that set several kinds), clears ({i: true} lines allowed to lose their time), preview (ask first when
   more than one line changes; 'always': whatever changes), say (the preview's own words, Q75), withMarks (Undo puts markers and the loop back too), before() (run once it's going
   ahead, e.g. removing the marker), toast (text, with Undo), quiet, confirmed (from the preview's Apply)} */
function ckWrite(sg, ch, o) {
  o = o || {};
  if (!sg || !hasLyrics(sg)) return false;
  if (CK.input && !o.confirmed && !o.sys) {
    toast('Finish tapping first');
    return false;
  }
  const M = ckModel(sg),
    L = M.L,
    B = M.raw,
    T = ch.T.map((r) => [r[0] == null ? null : +r[0], r[1] == null ? null : +r[1]]),
    fix = (ch.fix || M.est.map((e) => !e)).slice(),
    srcB = L.map((l) => ckSrc(sg, l)),
    targets = o.lines ? new Set(o.lines) : null,
    srcA = srcB.slice();
  let kept = 0,
    changed = 0;
  // who wins: a line set by a lower source than it already has stays as it was
  for (let i = 0; i < L.length; i++) {
    if (ckSame(B[i][0], T[i][0]) && ckSame(B[i][1], T[i][1])) continue;
    const nw = o.srcOf ? o.srcOf(i) : !o.source ? srcB[i] : !targets || targets.has(i) ? o.source : srcB[i] || 'est';
    // a lower source never replaces a higher one, unless the input asked you about that very line (o.asked: the
    // marker's section picker shows where the start is now)
    if (o.source && srcB[i] && !(o.asked && targets && targets.has(i)) && ckRank(nw) > ckRank(srcB[i])) {
      T[i] = B[i].slice(0, 2);
      kept++;
      continue;
    }
    if (T[i][0] == null) srcA[i] = null;
    else srcA[i] = nw || srcB[i] || 'est';
    changed++;
  }
  // after keeping your lines, estimates fall back in order around them (never a placed line, Q12)
  // (Q75: nor the sheet's own lines, when it's the sheet that writes: they already sit between yours)
  const placed = L.map((l, i) => srcA[i] === 'hand' || srcA[i] === 'marker' || (o.source === 'sheet' && srcA[i] === 'sheet') || (!srcA[i] && M.placed[i]));
  let TT = kept ? ckOrder(T, placed) : T;
  let why = ckCheck(sg, L, B, TT, { placed, clears: o.clears });
  // Q87: a line you place is never refused because of the app's own guesses: they move out of its way
  if (why && o.source !== 'est') {
    const G = ckGiveWay(L, B, TT, L.map((l, i) => srcA[i] === 'est' && !M.placed[i]), ckLenOf(sg));
    if (!ckCheck(sg, L, B, G.T, { placed, clears: Object.assign({}, o.clears, G.clears) })) {
      why = '';
      G.T.forEach((r, i) => {
        if (r[0] == null) srcA[i] = null;
        const was = ckSame(B[i][0], TT[i][0]) && ckSame(B[i][1], TT[i][1]);
        if (was && !(ckSame(B[i][0], r[0]) && ckSame(B[i][1], r[1]))) changed++;
      });
      TT = G.T;
    }
  }
  if (why) {
    console.warn('[timing guard] ' + why);
    CK.lastRefused = why;
    if (!o.quiet) toast('That timing didn’t fit, so nothing changed');
    return false;
  }
  if (o.preview && (changed > 1 || o.preview === 'always') && !o.confirmed) {
    CK.pending = { id: sg.id, ch, o };
    U.sheet = 'ckPrev';
    U.sd = { k: sg.id, n: changed, kept };
    rerender();
    return 'ask';
  }
  if (!o.noSnap) ckSnap(sg, o.withMarks);
  if (o.before) o.before();
  if (o.relabel) Object.keys(o.relabel).forEach((i) => TT[i] && TT[i][0] != null && (srcA[i] = o.relabel[i]));
  ckStore(sg, L, TT, ch.anch || M.anch, ch.marks || M.marks, ch.flags || null, fix);
  // each line keeps its source in its ext (Q15: a third item, kept by older versions)
  L.forEach((l, i) => {
    if (srcA[i] == null || ckSrc(sg, l) === srcA[i]) return;
    const r = sg.timing.slots[l.o] && sg.timing.slots[l.o].lines[l.li];
    if (!r || r[0] == null) return;
    const x = r[2];
    if (x != null && (typeof x !== 'object' || Array.isArray(x))) return; // not ours: kept as it is
    r[2] = Object.assign({}, x || {}, { src: srcA[i] || 'est' });
  });
  save();
  CK.lastWrite = { id: sg.id, changed, kept, source: o.source || null };
  if (o.toast) ckToast(o.toast, ckUndo);
  return true;
}
// the preview's Apply: the same change, now
function ckPrevApply() {
  const p = CK.pending;
  CK.pending = null;
  U.sheet = null;
  U.sd = {};
  const sg = p && songById(p.id);
  if (!sg) return rerender();
  const ok = ckWrite(sg, p.ch, Object.assign({}, p.o, { confirmed: true }));
  if (p.o.after) p.o.after(ok);
  else rerender();
}
function ckPrevSheet() {
  const sd = U.sd || {};
  if (!CK.pending) return '';
  const n = sd.n || 0,
    k = sd.kept || 0;
  return sheetWrap(
    'Change the timing?',
    '<p class="note">' + (CK.pending.o.say ? esc(CK.pending.o.say) : n + ' line' + (n === 1 ? ' gets a time' : 's get times') + '.' + (k ? ' ' + k + ' of yours stay' + (k === 1 ? 's' : '') + ' as ' + (k === 1 ? 'it is' : 'they are') + '.' : '')) +
      '</p><button class="cta" data-a="ckPrevApply">Apply</button><button class="ghost" data-a="close" data-v="cancel">Cancel</button>',
    '',
    '',
    'alert'
  );
}
// Undo, kept on the device: each song's last 10 steps (vocalTimingUndo), read once
function ckUndoLoad() {
  try {
    const o = JSON.parse(localStorage.getItem(CK_UNDO_KEY) || '{}') || {};
    Object.keys(o).forEach((id) => {
      if (Array.isArray(o[id])) CK.undo[id] = o[id].filter((u) => u && typeof u.t === 'string' && u.id === id).slice(-CK_UNDO_MAX);
    });
  } catch (e) {}
}
function ckUndoSave() {
  try {
    const o = {};
    Object.keys(CK.undo).forEach((id) => {
      if (CK.undo[id] && CK.undo[id].length && songById(id)) o[id] = CK.undo[id].slice(-CK_UNDO_MAX);
    });
    localStorage.setItem(CK_UNDO_KEY, JSON.stringify(o));
  } catch (e) {}
}

/* ===== Q12 changes that come from outside the timing =====
   ckMoved: a section moved in the running order (sgEndDrag, after sg.order changes; its Undo is the song's). If that
   place has times, its lines become estimates (dashed, listed on Check timing) with its start kept, and no other
   section's times change: the song is marked estimated with every other placed line kept as placed (fix). */
function ckMoved(sg, o) {
  const s = sg.timing && sg.timing.slots && sg.timing.slots[o];
  if (!s || !hasLyrics(sg) || !s.lines.some((r) => r && r[0] != null)) return false;
  const M = ckModel(sg),
    rel = {};
  M.L.forEach((l, i) => l.o === o && (rel[i] = 'est')); // Q64 the moved place's lines are estimates now
  // Q64 through the door; the song's own Undo (sgSnap) covers it
  return ckWrite(sg, { T: M.raw, anch: M.anch, marks: M.marks, flags: { est: true }, fix: M.L.map((l, i) => l.o !== o && !M.est[i]) }, { sys: true, noSnap: true, quiet: true, relabel: rel }) === true;
}
// replacing a track with a shorter one (dur): how many lines start at or after its end
function ckPast(sg, dur) {
  if (!sg.timing || !hasLyrics(sg)) return 0;
  return ckRaw(sg, ckLines(sg)).filter((r) => r[0] != null && r[0] >= dur - 1e-6).length;
}
// …and Trim: those lines lose their time and get a to-do marker (a section's first line takes its set start with it),
// and nothing ends after the end. Everything else is kept as it is
function ckTrim(sg, dur) {
  if (!sg.timing || !hasLyrics(sg)) return;
  const M = ckModel(sg),
    T = M.raw.map((r) => r.slice()),
    marks = M.marks.slice(),
    anch = M.anch.slice(),
    fix = M.est.map((e) => !e);
  const clears = {};
  T.forEach((r, i) => {
    if (r[0] == null) return;
    if (r[0] >= dur - 1e-6) {
      clears[i] = true;
      T[i] = [null, null];
      marks[i] = true;
      fix[i] = false;
      if (ckFirst(M.L, M.L[i].k) === i) anch[M.L[i].k] = false;
    } else if (r[1] != null && r[1] > dur) r[1] = r[0] + CK_MIN <= dur ? dur : null;
  });
  // Q64 through the door: the trimmed lines may lose their time; attach() took the Undo step (with the markers)
  ckWrite(sg, { T, anch, marks, fix }, { sys: true, noSnap: true, clears });
}
// withMarks (Q02): a marker made into a section start; the same Undo puts the marker (and its loop) back too
// Q17: each song keeps its own steps, so an Undo only ever puts back the song it was made for
function ckSnap(sg, withMarks) {
  const u = { id: sg.id, t: JSON.stringify(sg.timing || null) };
  if (withMarks) u.mk = JSON.stringify({ markers: sg.markers || null, loop: sg.loop || null });
  const st = CK.undo[sg.id] || (CK.undo[sg.id] = []);
  st.push(u);
  if (st.length > CK_UNDO_MAX) st.shift(); // Q64 the last 10, kept on the device (was 40, this visit only)
  CK.undoId = sg.id;
  ckUndoSave();
}
// id: the song to undo (left out: the song the last change was made to)
function ckUndo(id) {
  const st = CK.undo[id == null ? CK.undoId : id],
    u = st && st.pop(),
    sg = u && songById(u.id);
  ckUndoSave();
  if (!sg) return;
  const t = JSON.parse(u.t);
  if (t) sg.timing = t;
  else delete sg.timing;
  if (u.mk) {
    const o = JSON.parse(u.mk);
    if (o.markers) sg.markers = o.markers;
    else delete sg.markers;
    if (o.loop) sg.loop = o.loop;
    else delete sg.loop;
  }
  save();
  CK.lastA = -2;
  CK.sig = '';
  rerender();
  ckTick();
  toast('Undone');
}
// a toast with an Undo button (Q41: the parts kit's toast)
function ckToast(text, undo) {
  if (!undo) return toast(text);
  const id = CK.undoId; // Q17: the toast undoes the song its change was made to, whatever changes after it
  toastBtn(text, 'Undo', () => undo(id), 4500);
}

/* ===== Song Clock: spreading lines evenly between section starts =====
   starts[k] is when place k in the running order starts (null if it isn't set). Each section's lines are spread by
   syllables. Q12: every section before a set start fits in before it (ending a second early), so the start lands
   where it was set; at their natural pace if they fit (the last one stretched to fill), else squeezed. Q87: the
   sections after the last set start keep their natural pace, squeezed only to end by the song's end. With no room
   at all they're left without times: estimates, filled in by play-along. */
function ckSpread(sg, L, starts) {
  const T = L.map(() => [null, null]),
    K = sg.order.length,
    idx = sg.order.map(() => []),
    songLen = ckLenOf(sg),
    set = (k) => starts[k] != null;
  L.forEach((l, i) => idx[l.k] && idx[l.k].push(i));
  const durs = idx.map((ix) => ix.map((i) => ckEstDur(L[i]))),
    len = (k) => durs[k].reduce((a, b) => a + b, 0) + CK_GAP * Math.max(0, durs[k].length - 1);
  let a = 0,
    cursor = 0;
  while (a < K) {
    let b = a + 1;
    while (b < K && !set(b)) b++;
    // places a … b-1: a run from a set start (or the song's beginning) to the next set start (or the end)
    const run = [];
    for (let k = a; k < b; k++) if (idx[k].length) run.push(k);
    const s0 = set(a) ? starts[a] : a ? cursor + 1.5 : 0,
      nat = run.reduce((t, k) => t + len(k), 0) + 1.5 * Math.max(0, run.length - 1),
      nLines = run.reduce((t, k) => t + idx[k].length, 0),
      // Q87: after the last set start, lines that would run past the end of the song are squeezed in before it
      over = b === K && songLen != null && s0 + nat > songLen,
      next = b < K ? starts[b] : songLen,
      lim = b < K ? next - 1 : over ? next : null,
      least = over ? Math.min(...run.map((k) => Math.min(...durs[k]))) : Infinity;
    let sc = 1,
      last = 1;
    if (lim != null && run.length) {
      const room = lim - s0;
      if (room < Math.max(0.5, nLines * 2 * CK_MIN) || (over && (least * room) / nat < CK_MIN)) {
        // no room: only a set start keeps its time; the rest are estimates
        if (set(a) && idx[a].length) {
          const i = idx[a][0];
          const e = Math.min(starts[a] + durs[a][0], Math.max(starts[a] + CK_MIN, next - CK_MIN));
          T[i] = [+starts[a].toFixed(3), over && e > next ? null : +e.toFixed(3)];
        }
        cursor = next;
        a = b;
        continue;
      }
      if (nat > room) sc = room / nat;
      else {
        const z = run[run.length - 1];
        last = len(z) > 0 ? (room - (nat - len(z))) / len(z) : 1;
      }
    }
    let t = s0;
    run.forEach((k, r) => {
      if (r) t += 1.5 * sc;
      const f = sc * (k === run[run.length - 1] ? last : 1);
      idx[k].forEach((i, m) => {
        const d = durs[k][m] * f;
        T[i] = [+t.toFixed(3), +(t + d).toFixed(3)];
        t += d + (m < idx[k].length - 1 ? CK_GAP * f : 0);
      });
    });
    cursor = t;
    a = b;
  }
  // a set start's first line is never pushed by the lines before it
  const placed = L.map((l, i) => set(l.k) && idx[l.k][0] === i);
  return ckOrder(T, placed);
}
// piecewise-linear stretch through a set of [from, to] points; before the first and after the last, a plain shift
function ckWarp(pts) {
  const P = [];
  pts
    .filter((p) => isFinite(p[0]) && isFinite(p[1]))
    .sort((a, b) => a[0] - b[0])
    .forEach((p) => {
      if (!P.length || p[0] - P[P.length - 1][0] > 1e-4) P.push(p);
    });
  return (x) => {
    if (!P.length) return x;
    if (x <= P[0][0]) return x + P[0][1] - P[0][0];
    const Z = P[P.length - 1];
    if (x >= Z[0]) return x + Z[1] - Z[0];
    for (let j = 0; j < P.length - 1; j++) {
      const a = P[j],
        b = P[j + 1];
      if (x <= b[0]) return a[1] + ((x - a[0]) / (b[0] - a[0])) * (b[1] - a[1]);
    }
    return x;
  };
}

/* ===== Song Clock: lyric edits =====
   Called before a section's lines change. Only lines whose text changed lose their time; they get a to-do marker,
   and play-along spreads them between their neighbours until they're timed again. */
function ckLyricsChanged(sg, sid, oldLines, newLines) {
  if (!sg.timing || !sg.timing.slots) return;
  const key = (l) => ({ n: sgNorm(l.join(' ')) });
  const ops = align(oldLines.map(key), newLines.map(key));
  sg.order.forEach((x) => {
    if (x.sid !== sid) return;
    const s = sg.timing.slots[x.o];
    if (!s) return;
    const lines = [],
      marks = [],
      fix = [],
      sb = [];
    let changed = false;
    ops.forEach((op) => {
      if (op[0] === '=') {
        lines[op[2]] = (s.lines[op[1]] || [null, null]).slice();
        if (s.marks.includes(op[1])) marks.push(op[2]);
        if ((s.fix || []).includes(op[1])) fix.push(op[2]); // Q05: placed lines and suggested breaths follow their line
        if ((s.sb || []).includes(op[1])) sb.push(op[2]);
      } else if (op[0] === '+') {
        // align() gives ['=', old, new], ['-', old] and ['+', new]
        lines[op[1]] = [null, null];
        marks.push(op[1]);
        changed = true;
      } else changed = true;
    });
    for (let i = 0; i < newLines.length; i++) if (!lines[i]) lines[i] = [null, null];
    s.lines = lines;
    s.marks = marks.sort((a, b) => a - b);
    if (fix.length) s.fix = fix.sort((a, b) => a - b);
    else delete s.fix;
    if (sb.length) s.sb = sb.sort((a, b) => a - b);
    else delete s.sb;
    // Q12: a section start only counts as set while its first line has a time
    if (!lines[0] || lines[0][0] == null) s.anch = false;
  });
}

/* ===== Song Clock: where it is ===== */
const ckSong = () => songById(CK.songId);
// play-along is on for the song on screen
function ckHere() {
  const sg = songShown();
  return !!(sg && CK.on && sg.id === CK.songId);
}
// the big lyric view shows while play-along runs (and before its first line, to tap it)
const ckBig = () => ckHere() && (CK.pc.run || !CK.ever) && !U.sEdit && !CK.head && !rec && !U.sheet;
const ckReturnPlace = () => ({ tab: 'songs', view: 'lyr' });

/* ===== Song Clock: play-along =====
   Q05: play-along always plays the song's track on this device. Without one, Timing asks for it (the track picker);
   timing saved on an older song (or with its track on another device) is kept and shows on Check timing. */
const ckCan = (sg) => !!(sg && TRACK.has(sg.id));
// the Timing tile and icon without the song's track: the same door as the song's Track row (Add track)
function ckAskTrack(sg) {
  if (U.sheet === 'ckGrid') {
    U.sheet = null;
    U.sd = {};
  }
  rerender();
  TRACK.pick(sg.id);
}
function ckOn(sg) {
  if (!ckCan(sg)) return ckAskTrack(sg);
  // not timed yet: straight to the track player, to place the section starts and lines on the waveform
  if (!ckSynced(sg)) return ckRetime(sg, 0);
  ckArm(sg);
  const M = ckModel(sg);
  ckSet(CK.pc, M.T.length ? M.T[0][0] : 0);
  if (U.sMode === 'recall') U.sMode = 'practise';
  U.sSec = null;
  CK.lastA = -2;
  CK.sig = '';
  rerender();
}
// play-along on for a song, not playing yet
function ckArm(sg) {
  CK.songId = sg.id;
  CK.on = true;
  CK.ever = false;
  CK.mute = false;
  ckHalt(CK.pc);
}
function ckOff() {
  CK.on = false;
  CK.ever = false;
  ckHalt(CK.pc);
  TRACK.alongPause();
  CK.sig = '';
  ckWake();
  rerender();
}
// the track has played to its end. CK_END: the clock stops a moment before or after the length worked out on import
const CK_END = 0.3;
function ckAtEnd(sg) {
  const m = TRACK.meta(sg.id);
  return !!(m && m.dur > CK_END && !CK.pc.run && ckNow(CK.pc) >= m.dur - CK_END);
}
// play from a line (or carry on from where the clock is)
function ckPlay(i) {
  const sg = ckSong();
  if (!sg || !CK.on) return;
  if (!ckCan(sg)) return ckOff(); // Q05: no play-along without the song's track on this device
  // Q87: the track has finished, so Play starts from the first line again
  if (i == null && ckAtEnd(sg)) i = 0;
  if (i != null) {
    const M = ckModel(sg);
    if (M.T[i]) ckSet(CK.pc, M.T[i][0]);
  }
  NOW.start('clock', sg.id, () => ckPause()); // one sound at a time (3.20)
  CK.ever = true;
  ckGo(CK.pc);
  // Q02: play-along plays the song's track and follows its time (where it should be is fixed now: a redraw below
  // would otherwise read the track's old place back)
  const t0 = ckClk(CK.pc),
    m0 = ckMs();
  TRACK.along(sg.id, () => t0 + (ckMs() - m0) / 1000, CK.mute, ckAlongStopped); // Q71: Song Clock owns it
  CK.lastA = -2;
  // Q14: a tap on a line in the big view (it stays up): only the transport and the view change, so no full redraw
  const big = $('ckpa');
  if (ckHere() && big && !big.hidden && ckBig()) {
    renderDock();
    CLOCK.after();
    fwUpdate();
  } else if (ckHere()) rerender();
  else fwUpdate();
  ckWake();
  ckLoop();
}
// pausing shows the song page, with the current line kept where your eye was
function ckPause() {
  if (!CK.pc.run) return;
  const cur = document.querySelector('#ckpa:not([hidden]) .ckl.now'),
    y = cur ? cur.getBoundingClientRect().top : null;
  ckHalt(CK.pc);
  TRACK.alongPause();
  ckWake();
  // Q66: paused from the window (or the lock screen), it keeps its place in one sound at a time, so a new sound stops
  // it properly and its window goes (Q63's redraw) instead of coming back
  if (!fwFromWin()) NOW.ended('clock');
  fwPaused('clock'); // 3.20: paused anywhere but the window (or lock screen): no window follows
  if (!ckHere()) return fwUpdate();
  rerender();
  const line = document.querySelector('.sgl.ckcur');
  if (line && y != null) window.scrollTo(0, Math.max(0, window.scrollY + line.getBoundingClientRect().top - y));
}
function ckNudge(d) {
  const sg = ckSong();
  if (!sg || !ckSynced(sg)) return;
  // Q12: every line moves together, so placed lines keep their order and nothing is squashed into them. Only a line
  // pushed against 0:00 (as before) is kept in order like an estimate. Q64: through the door (each keeps its source)
  const M = ckModel(sg),
    T = M.raw.map((r) => [r[0] == null ? null : Math.max(0, r[0] + d), r[1] == null ? null : Math.max(0, r[1] + d)]),
    pl = M.placed.map((p, i) => p && M.raw[i][0] + d >= 0);
  if (!ckWrite(sg, { T: ckOrder(T, pl), anch: M.anch, marks: M.marks }, {})) return;
  CK.lastA = -2;
  CK.sig = '';
  if (!CK.pc.run) rerender();
  else CLOCK.after();
  ckTick();
  ckToast('Lyrics 0.2 s ' + (d < 0 ? 'earlier' : 'later'), ckUndo);
}

/* ===== Q05 fixing lines in place =====
   ckSetLines: new times for some lines ({i: [start, end]}, i an index into ckLines), from the track player's line
   lane, its Start here / End here, or punch-in. One timing system: written through ckStore, with Undo. The lines become
   placed by hand (no longer estimated), lose their to-do marker, and a section's first line sets its start. */
const ckShort = (l) => {
  const t = l.words.join(' ');
  return t.length > 30 ? t.slice(0, 28).trimEnd() + '…' : t;
};
function ckSetLines(sg, ch, quiet) {
  const ks = Object.keys(ch).map(Number);
  if (!sg || !hasLyrics(sg) || !ks.length) return;
  const M = ckModel(sg);
  if (ks.some((i) => !M.L[i])) return;
  // Q12: the saved times (never the filled-in estimates), and only estimates are kept in order around the change
  const T = M.raw.map((r) => r.slice()),
    fix = M.est.map((e) => !e),
    placed = M.placed.slice(),
    marks = M.marks.slice(),
    anch = M.anch.slice();
  ks.forEach((i) => {
    const v = ch[i];
    T[i] = [Math.max(0, +v[0]), v[1] == null ? null : Math.max(0, +v[1])];
    fix[i] = placed[i] = true;
    marks[i] = false;
    if (ckFirst(M.L, M.L[i].k) === i) anch[M.L[i].k] = true;
  });
  // what was changed stays clear of its placed neighbours: the placed line before ends by its new start, and its own
  // end comes by the next placed line's start (as ckOrder used to do for every line)
  ks.forEach((i) => {
    const s = T[i][0];
    for (let j = i - 1; j >= 0; j--)
      if (placed[j]) {
        if (!(j in ch) && T[j][1] != null && T[j][1] > s && s >= T[j][0] + CK_MIN - 1e-6) T[j][1] = s;
        break;
      }
    for (let j = i + 1; j < T.length; j++)
      if (placed[j]) {
        const e = T[j][0];
        if (T[i][1] != null && T[i][1] > e && e >= s + CK_MIN - 1e-6) T[i][1] = e;
        break;
      }
  });
  // Q64 through the door: your lines (hand); nothing is written if the check fails
  if (!ckWrite(sg, { T: ckOrder(T, placed), anch, marks, fix }, { source: 'hand', lines: ks })) {
    if (U.view === 'trk') TRACK.refresh();
    return false;
  }
  CK.lastA = -2;
  CK.sig = '';
  if (U.view === 'trk') TRACK.refresh();
  else if (!CK.pc.run) rerender();
  else CLOCK.after();
  ckTick();
  if (!quiet) ckToast((ks.length > 1 ? 'Moved ' : 'Re-timed ') + '“' + ckShort(M.L[ks[ks.length > 1 ? 1 : 0]]) + '”', ckUndo);
  return true;
}
// Retime: the track player in Line view, on line i (pushed in, like Check timing). Check timing's rows, its Section
// starts row and Time each line, the hold menu's Retime line and play-along's Retime (paused) all come here
function ckRetime(sg, i) {
  if (!sg || !hasLyrics(sg)) return;
  if (rec) return toast('Stop recording first');
  if (CK.pc.run) ckPause();
  const M = ckModel(sg);
  i = Math.max(0, Math.min(M.L.length - 1, i | 0));
  ckPickClose();
  CK.head = false;
  TRACK.retime(sg.id, i, M.T[i] ? M.T[i][0] : 0);
}
// the line play-along is on (or the first)
function ckCurLine(sg) {
  const M = ckModel(sg);
  return Math.max(0, ckAt(M.T, ckNow(CK.pc)));
}
// Flag (Q05): a marker on the song's track at the current time (one marker system, 3.20), with Undo
function ckFlag() {
  const sg = ckSong();
  if (!sg || !CK.on) return;
  const t = Math.round(Math.max(0, ckNow(CK.pc) - CK_LAG) * 100) / 100,
    mk = Array.isArray(sg.markers) ? sg.markers : [];
  if (mk.some((m) => Math.abs(m.t - t) < 0.05)) return toast('There’s a marker here already');
  ckSnap(sg, true);
  sg.markers = mk
    .concat([{ id: 'm' + Date.now().toString(36) + Math.random().toString(36).slice(2, 5), t }])
    .sort((a, b) => a.t - b.t);
  save();
  ckToast('Marker ' + (sg.markers.findIndex((m) => m.t === t) + 1) + ' at ' + ckFmt(t), ckUndo);
}

// the big lyric view: its own layer over the song page, so pausing just shows the page underneath
function ckLayer() {
  let el = $('ckpa');
  if (el) return el;
  el = document.createElement('div');
  el.id = 'ckpa';
  el.className = 'ckpa';
  el.hidden = true;
  el.innerHTML = '<div class="ckview"><div class="ckin"></div></div><p class="ckcap" aria-live="polite"></p>';
  document.body.appendChild(el);
  el.addEventListener('click', (e) => {
    const l = e.target.closest('.ckl');
    if (CK.piAt && Date.now() - CK.piAt < 450) {
      CK.piAt = 0; // the lift that ends a punch-in isn't a tap
      return;
    }
    if (!l || !CK.on) return;
    ckPlay(+l.dataset.i); // tap a line to jump the clock there (the first tap starts it)
  });
  el.addEventListener('contextmenu', (e) => e.preventDefault());
  // Q05 punch-in: while playing, hold the lyrics for half a second as a line starts. The line nearest the press (the
  // one being sung or the next) starts where the finger went down; letting go sets its end. A quick tap still jumps
  el.addEventListener('pointerdown', (e) => {
    CK.piAt = 0; // a new press: its click is a real tap
    if (e.button > 0 || !CK.on || !CK.pc.run || CK.pi) return;
    const t = ckNow(CK.pc);
    CK.pi = { x: e.clientX, y: e.clientY, t, id: e.pointerId, on: false };
    CK.pi.timer = setTimeout(ckPunchIn, CK_HOLD);
  });
  return el;
}
function ckPunchOff() {
  const p = CK.pi;
  if (!p) return null;
  clearTimeout(p.timer);
  CK.pi = null;
  if (CK.input === 'punch') ckInput(null); // Q64 the timing guard: other inputs can go again
  document.querySelectorAll('#ckpa .ckl.punch').forEach((l) => l.classList.remove('punch'));
  CK.lastA = -2; // the caption goes back
  return p;
}
function ckPunchIn() {
  const p = CK.pi,
    sg = ckSong();
  if (!p || !sg || !CK.pc.run) return ckPunchOff();
  const M = ckModel(sg),
    a = ckAt(M.T, p.t),
    c = [a, a + 1].filter((i) => i >= 0 && i < M.L.length);
  if (!c.length) return ckPunchOff();
  if (CK.input) {
    // Q64 one timing input at a time
    ckPunchOff();
    return toast('Finish tapping first');
  }
  ckInput('punch');
  p.i = c.reduce((b, i) => (Math.abs(M.T[i][0] - p.t) < Math.abs(M.T[b][0] - p.t) ? i : b), c[0]);
  p.on = true;
  CK.piAt = Date.now();
  const ln = document.querySelector('#ckpa .ckl[data-i="' + p.i + '"]');
  if (ln) ln.classList.add('punch');
  const cap = document.querySelector('#ckpa .ckcap');
  if (cap) cap.textContent = 'Let go when “' + ckShort(M.L[p.i]) + '” ends';
}
function ckPunchUp(e) {
  const p = CK.pi;
  if (!p || (e && e.pointerId !== p.id)) return;
  ckPunchOff();
  if (!p.on) return;
  CK.piAt = Date.now();
  const sg = ckSong();
  if (!sg || (e && e.type === 'pointercancel')) return ckTick();
  const M = ckModel(sg),
    i = p.i,
    [prev, next] = ckBounds(M, i);
  // Q12: in order with the placed lines either side (never estimates): after the one before starts, before the next
  let s = Math.max(0, p.t - CK_LAG);
  if (prev != null) s = Math.max(s, prev + CK_MIN);
  if (next != null) s = Math.min(s, next - CK_MIN);
  let en = Math.max(s + CK_MIN, ckNow(CK.pc) - CK_LAG);
  if (next != null) en = Math.min(en, next);
  if (en < s + CK_MIN - 1e-6) en = null;
  ckSetLines(sg, { [i]: [s, en] });
}
document.addEventListener('pointermove', (e) => {
  const p = CK.pi;
  if (p && !p.on && e.pointerId === p.id && Math.hypot(e.clientX - p.x, e.clientY - p.y) > 10) ckPunchOff();
});
['pointerup', 'pointercancel'].forEach((t) => document.addEventListener(t, ckPunchUp));
// Marks while playing: an automatic dot only on a line with a long gap after it and no breath mark of Ivan's
function ckDotAt(M, i, mp) {
  const l = M.L[i],
    gap = i + 1 < M.T.length ? M.T[i + 1][0] - M.end(i) : 0;
  return mp !== 'off' && !l.br.some(Boolean) && gap > CK_DOT;
}
const CK_DOTHTML = '<span class="ckdot" aria-label="breathe"></span>';
function ckBuild(sg) {
  const M = ckModel(sg),
    mp = ckPrefs().marksPlaying,
    L = MARKS.layer(),
    // Q03 Active layer: the chosen layer's marks are drawn on every line, but show only on the line being sung and
    // the next one (CSS, from .now and .nx), so lines never change height as the song moves on; breaths show on all
    show = mp === 'active' ? (m) => m.L === L && m.type !== 'breath' : () => false;
  let h = '',
    lastK = -1;
  M.L.forEach((l, i) => {
    if (l.k !== lastK) {
      lastK = l.k;
      h += '<p class="cklab" data-k="' + l.k + '">' + esc(occLabel(sg, l.k)) + '</p>';
      const it = mp === 'active' && L === 'delivery' && MARKS.intention(sg.sections[l.sid]);
      if (it) h += '<p class="mint ckint" data-k="' + l.k + '">' + esc(it.text) + '</p>';
    }
    // Marks while playing, Breaths only: Ivan's breath marks on every line; an automatic dot only on a line with a
    // long gap after it and no breath mark of his. Bookmarks never show while playing.
    const mine = mp !== 'off' && l.br.some(Boolean),
      dot = ckDotAt(M, i, mp);
    const r = MARKS.line(sg.sections[l.sid], l.li, show, (wi, w, d) => {
      const lab = MARKS.labRow(d),
        word = '<span class="ckw">' + esc(w) + '</span>',
        br = mine && l.br[wi] ? '<span class="ckbr" aria-label="breath">' + SG_BR + '</span>' : '';
      return (
        (lab || d.cls.length
          ? '<span class="ckwd' +
            (lab ? ' hv' : '') +
            (d.cls.length ? ' ' + d.cls.join(' ') : '') +
            '">' +
            lab +
            word +
            '</span>'
          : word) + br
      );
    });
    // data-a="ckLine" names the line for the random taps; a tap on it is handled by the layer's own click handler
    h +=
      '<p class="ckl fut' +
      (r.labelled ? ' hasv' : '') +
      '" data-a="ckLine" data-i="' +
      i +
      '">' +
      r.html +
      (dot ? CK_DOTHTML : '') +
      '</p>';
  });
  return h;
}
// what the big view is built from, apart from the timing (Q14: a timing change alone only patches the dots, ckDots)
function ckSig(sg) {
  const p = ckPrefs();
  return (
    sg.id +
    '|' +
    JSON.stringify(sg.order) +
    '|' +
    p.marksPlaying +
    '|' +
    p.blurAhead +
    '|' +
    MARKS.layer() +
    '|' +
    sg.order.map((x) => JSON.stringify(sg.sections[x.sid].marks)).join()
  );
}
// Q14: the big view's lines, their words and dots, found once per build (not every frame), with what was last written
// to each, so a frame writes only what changed. Dropped (CK.dom = null) whenever the view is built again
function ckDom(el) {
  if (CK.dom && CK.dom.el === el && CK.dom.inn.isConnected) return CK.dom;
  const inn = el.querySelector('.ckin'),
    lines = [...inn.querySelectorAll('.ckl')],
    words = lines.map((ln) => [...ln.querySelectorAll('.ckw')]);
  CK.dom = {
    el,
    inn,
    view: inn.parentNode,
    cap: el.querySelector('.ckcap'),
    lines,
    words,
    wp: words.map((w) => w.map(() => null)),
    dots: lines.map((ln) => ln.querySelector('.ckdot')),
    labs: [...inn.querySelectorAll('.cklab')].map((lb) => ({ el: lb, k: +lb.dataset.k, op: null })),
    st: lines.map(() => ({ c: null, nx: null, op: null, f: null, p: null })),
    dotOn: null,
    y: null,
  };
  return CK.dom;
}
// Q14: only the timing changed (a punch-in, a nudge, Undo): the lines stay as they are and only their automatic dots
// (the one part of a line that comes from the timing) are added or taken away, instead of building the view again
function ckDots(sg) {
  const D = ckDom($('ckpa')),
    M = ckModelK(sg),
    mp = ckPrefs().marksPlaying;
  D.lines.forEach((ln, i) => {
    if (!M.L[i]) return;
    const want = ckDotAt(M, i, mp),
      d = D.dots[i];
    if (want && !d) {
      ln.insertAdjacentHTML('beforeend', CK_DOTHTML);
      D.dots[i] = ln.lastElementChild;
    } else if (!want && d) {
      if (D.dotOn === d) D.dotOn = null;
      d.remove();
      D.dots[i] = null;
    }
  });
}
// draw the current line, word fill, distance blur and dots; called every frame while the clock runs
function ckTick() {
  // Q02: Song Clock's own clock keeps up with the track, so a jump or a pause carries on from the right place
  if (CK.pc.run) {
    const v = TRACK.alongNow(CK.songId);
    if (v != null) {
      CK.pc.base = v;
      CK.pc.perf = ckMs();
    }
  }
  const el = $('ckpa');
  const sg = ckSong();
  if (el && !el.hidden && sg) {
    // Q14: the model and the lines are kept between frames (ckModelK, ckDom), and only what changed is written
    const M = ckModelK(sg),
      t = ckNow(CK.pc),
      a = ckAt(M.T, t),
      D = ckDom(el),
      lines = D.lines;
    if (a !== CK.lastA && lines.length) {
      CK.lastA = a;
      const blurOn = ckPrefs().blurAhead,
        // Q14: every read comes first (the view's height and where each line sits), then the writes, so a line change
        // costs one layout at most. Classes, fades and blur never change a line's size, so these hold for the writes
        H = D.view.clientHeight,
        tops = lines.map((ln) => ln.offsetTop),
        hts = lines.map((ln) => ln.offsetHeight),
        y = Math.round(H * 0.3 - tops[Math.max(a, 0)]),
        // Q14: blur only the lines on screen as the view moves from where it was to here, with a screen to spare either
        // side, so a line is already blurred before it comes into view; the rest keep no filter
        y0 = Math.min(y, D.y == null ? y : D.y),
        y1 = Math.max(y, D.y == null ? y : D.y),
        seen = (i) => tops[i] + hts[i] + y1 >= -H && tops[i] + y0 <= 2 * H;
      D.y = y;
      lines.forEach((ln, i) => {
        const S = D.st[i],
          d = i - a,
          c = i < a ? 'past' : i === a ? 'now' : 'fut',
          nx = i === a + 1; // Q03 Active layer shows on this line and the next
        if (S.c !== c) {
          ln.classList.toggle('past', c === 'past');
          ln.classList.toggle('now', c === 'now');
          ln.classList.toggle('fut', c === 'fut');
          S.c = c;
        }
        if (S.nx !== nx) {
          ln.classList.toggle('nx', nx);
          S.nx = nx;
        }
        const op = String(i < a ? '0.4' : d > 0 && blurOn ? MOTION.dim(d) : '');
        if (S.op !== op) {
          ln.style.opacity = op;
          S.op = op;
        }
        const b = d > 0 && blurOn && seen(i) ? MOTION.blur(d) : 0,
          f = b ? 'blur(' + b + 'px)' : '';
        if (S.f !== f) {
          ln.style.filter = f;
          S.f = f;
        }
        if (i === a) S.p = null; // the line being sung fills word by word, below
        else {
          const p = i < a ? 1 : 0;
          if (S.p !== p) {
            D.words[i].forEach((w, k) => {
              w.style.setProperty('--p', p);
              D.wp[i][k] = String(p);
            });
            S.p = p;
          }
        }
      });
      D.labs.forEach((L) => {
        const d = ckFirst(M.L, L.k) - a,
          op = String(d > 0 && blurOn ? MOTION.dimLabel(d) : '');
        if (L.op !== op) {
          L.el.style.opacity = op;
          L.op = op;
        }
      });
      D.inn.style.transform = 'translateY(' + y + 'px)';
      const ct = CK.pc.run ? 'Tap a line to jump to it · hold to fix it' : 'Tap the first line as it’s sung';
      if (D.cap.textContent !== ct && !(CK.pi && CK.pi.on)) D.cap.textContent = ct;
    }
    if (a >= 0 && lines[a]) {
      const s = M.T[a][0],
        e = M.end(a),
        sy = M.L[a].syl,
        tot = sy.reduce((x, y) => x + y, 0),
        wp = D.wp[a];
      let c = 0;
      D.words[a].forEach((w, k) => {
        const w0 = s + ((e - s) * c) / tot;
        c += sy[k];
        const w1 = s + ((e - s) * c) / tot,
          v = Math.max(0, Math.min(1, (t - w0) / Math.max(0.05, w1 - w0))).toFixed(3);
        if (wp[k] !== v) {
          w.style.setProperty('--p', v);
          wp[k] = v;
        }
      });
    }
    // an automatic dot brightens through the gap after its line
    const on = a >= 0 && lines[a] && t > M.end(a) ? D.dots[a] : null;
    if (on !== D.dotOn) {
      if (D.dotOn) D.dotOn.classList.remove('on');
      if (on) on.classList.add('on');
      D.dotOn = on;
    }
  }
  // the transport's time changes only its text (motion rule 8: digits never animate)
  const tt = $('ckT');
  if (tt) {
    const v = ckFmt(ckNow(CK.pc));
    if (tt.textContent !== v) tt.textContent = v;
  }
  // Q03 marking while listening: the timer pill in the top bar, and a soft highlight on the line being sung (the page
  // never scrolls by itself, so it stays where Ivan is marking)
  const mt = $('mkT');
  if (mt) {
    const v = ckFmt(ckNow(CK.pc));
    if (mt.textContent !== v) mt.textContent = v;
  }
  if (U.sEdit === 'annotate' && sg && ckHere()) {
    const M = ckModelK(sg),
      a = CK.ever ? ckAt(M.T, ckNow(CK.pc)) : -1,
      l = a >= 0 ? M.L[a] : null,
      key = l ? l.o + '|' + l.li : '';
    if (key !== CK.mkLine) {
      CK.mkLine = key;
      document.querySelectorAll('.sgl.mknow').forEach((x) => x.classList.remove('mknow'));
      if (l) {
        const line = document.querySelector('.sgl[data-o="' + l.o + '"][data-li="' + l.li + '"]');
        if (line) line.classList.add('mknow');
      }
    }
  }
  if (FW.shown === 'clock') {
    const v = ckFwText();
    if (v !== CK.lastTxt) {
      CK.lastTxt = v;
      fwTick();
    }
  }
}
function ckLoop() {
  if (CK.raf) return;
  const f = () => {
    CK.raf = 0;
    if (!CK.pc.run) return;
    ckTick();
    CK.raf = requestAnimationFrame(f);
  };
  CK.raf = requestAnimationFrame(f);
}

/* ===== Song Clock: keeping the screen awake while timing (Stay awake) =====
   Q22: through the shared wake lock (AWAKE, helpers.js), which a running session uses too */
function ckWake() {
  const want =
    ckPrefs().stayAwake &&
    !document.hidden &&
    CK.pc.run &&
    ckHere();
  CK.wlWant = !!want;
  AWAKE.set('ck', CK.wlWant);
}
document.addEventListener('visibilitychange', () => ckWake());

function ckBack() {
  const r = CK.ret || ckReturnPlace();
  CK.ret = null;
  go(() => {
    U.tab = r.tab;
    U.view = r.view;
    U.sheet = null;
    U.sd = {};
  });
}
// 3.23 (Q08): from a song page, Check timing pushes in from the right, so Back (or Done) slides away to the song page
function ckPushFrom(key) {
  if (U.view === 'lyr') ZOOM.armPush(key);
}
function ckOpenCheck(sg, keepRet) {
  if (!keepRet || !CK.ret) CK.ret = ckReturnPlace();
  CK.head = false;
  ckPushFrom('ck:check');
  go(() => {
    U.songId = sg.id;
    U.view = 'ckCheck';
    U.sheet = null;
    U.sd = {};
  });
}
/* ===== Song Clock: Check timing =====
   Q05: every line row opens the track player in Line view on that line, as do Section starts and Time each line (the
   first estimated line). A song with timing but no track on this device shows it all, and says play-along needs it. */
function ckCheckPage() {
  const sg = songById(U.songId);
  if (!sg || !hasLyrics(sg)) return '<div class="sgempty"><b>This song was deleted.</b></div>';
  const M = ckModel(sg),
    synced = ckSynced(sg),
    can = ckCan(sg),
    nAnch = M.anch.filter(Boolean).length,
    nMarks = M.marks.filter(Boolean).length,
    len = sg.timing && sg.timing.len,
    firstSet = M.anch.findIndex(Boolean),
    ov = ckOverlaps(M);
  let h =
    '<h1>Check timing</h1><p class="sgart">' +
    esc(songTitle(sg)) +
    '</p><div class="grp"><button class="row" data-a="ckLen"><span class="lbl">Song length</span><span class="mut">' +
    (len ? ckFmt(len) : 'Add') +
    '</span>' +
    chev +
    '</button><button class="row" data-a="ckRetime" data-v="' +
    Math.max(0, firstSet >= 0 ? ckFirst(M.L, firstSet) : 0) +
    '"><span class="lbl">Section starts</span><span class="mut">' +
    nAnch +
    ' of ' +
    sg.order.length +
    ' set</span>' +
    chev +
    '</button>' +
    (nMarks
      ? '<div class="row"><span class="lbl">To-do markers</span><span class="mut">' + nMarks + '</span></div>'
      : '') +
    (SHEETTIME.row(sg.id) || '') + // Q75 Time from the sheet, or the door to Line up
    '</div>';
  if (!synced)
    return (
      h +
      '<p class="foot ckfootc">' +
      (can
        ? 'This song isn’t timed yet. Place its sections and lines on the track’s waveform.'
        : 'The app times a song from its track. Add the track from Files to start.') +
      '</p>' +
      (can
        ? '<button class="cta ink ckcta" data-a="ckRetime" data-v="0">Time it on the track</button>'
        : '<button class="cta ink ckcta" data-a="ckAddTrack">Add a track to time this song</button>')
    );
  if (!can)
    h +=
      '<div class="cknote2">' +
      (sg.track ? 'The song’s track isn’t on this ' + deviceName() + '. ' : '') +
      'Add the song’s track to play along. The timing you set is still saved.<div><button class="sgpill blue" data-a="ckAddTrack">Add track</button></div></div>';
  const firstEst = M.est.indexOf(true);
  if (firstEst >= 0)
    h +=
      '<div class="cknote2">' +
      (sg.timing.est && M.est.every(Boolean)
        ? 'Lines are spread evenly between the section starts. For exact timing, place each line on the track.'
        : 'Dashed lines are estimated. Place them on the track for exact timing.') +
      '<div><button class="sgpill blue" data-a="ckRetime" data-v="' +
      firstEst +
      '">Time each line</button></div></div>';
  h += SHEETTIME.group(sg); // Q75 Sheet music differs
  let lastK = -1;
  M.L.forEach((l, i) => {
    if (l.k !== lastK) {
      if (lastK >= 0) h += '</div>';
      lastK = l.k;
      h +=
        '<div class="hdr">' +
        (M.anch[l.k] ? '<span class="ckadot" aria-label="Start set"></span>' : '') +
        esc(occLabel(sg, l.k)) +
        '</div><div class="grp ckgrp">';
    }
    const dur = M.end(i) - M.T[i][0],
      // Q12: placed lines out of order are flagged, never rewritten
      flag = ov[i] ? 'Overlaps' : dur < 0.4 ? 'Very short' : dur > 15 ? 'Very long' : '';
    h +=
      '<button class="ckr" data-a="ckRetime" data-v="' +
      i +
      '" data-i="' +
      i +
      '" aria-label="' +
      esc(l.words.join(' ')) +
      (M.est[i] ? ', estimated' : '') +
      '. Retime on the track"><span class="ckt">' +
      esc(l.words.join(' ')) +
      '</span><span class="cktl">' +
      (M.marks[i] ? '<span class="ckmk" role="img" aria-label="To-do marker"></span>' : '') +
      (flag
        ? '<span class="ckflag">' + flag + '</span>'
        : '<i class="ckd' +
          (M.est[i] ? ' est' : '') +
          '" style="width:' +
          Math.max(8, Math.round(Math.min(dur / 8, 1) * 80)) +
          'px"></i><span class="cksec">' +
          dur.toFixed(1) +
          ' s</span>') +
      '</span></button>';
  });
  if (lastK >= 0) h += '</div>';
  h += '<button class="cta ink ckcta" data-a="ckCheckDone" data-pop>Done</button>';
  return h;
}

/* ===== Song Clock: the song header ===== */
// "Artist · 3:58", up to three pinned icons, then ⋯
function ckHeadHTML(sg, takes) {
  const len = sg.timing && sg.timing.len,
    p = ckPrefs();
  if (CK.head)
    return (
      '<div class="ckedrow"><input class="ckin2" id="ckArtist" aria-label="Artist" placeholder="Artist" autocomplete="off" value="' +
      esc(sg.artist || '') +
      '"><span class="mut" aria-hidden="true">·</span><button class="cklen ed" data-a="ckLen" aria-label="Song length">' +
      (len ? ckFmt(len) : 'Add length') +
      '</button></div><div class="ckerow">' +
      // Q96: on iPhone, Marks and Lyrics have their own rows in Song controls
      (SPAGE.here()
        ? ''
        : '<div class="cksw" role="group" aria-label="Edit"><button data-a="ckHeadMarks">Marks' +
          (checkCount(sg) ? '<span class="sgbadge">' + checkCount(sg) + '</span>' : '') +
          '</button><button data-a="ckHeadLyrics">Lyrics</button></div>') +
      '<span class="sp"></span><button class="sgpill blue" data-a="ckHeadDone">Done</button></div>'
    );
  const art = esc(sg.artist || ''),
    lenB = ckLenHTML(sg);
  const pins = p.pins
    .map((id) => {
      const t = ckTile(id, sg);
      return (
        '<button class="ckpi' +
        (t.on ? ' on' : '') +
        '" data-a="ckTile" data-v="' +
        id +
        '" aria-label="' +
        t.l +
        '"' +
        (t.toggle ? ' aria-pressed="' + !!t.on + '"' : '') +
        '>' +
        t.ic +
        '</button>'
      );
    })
    .join('');
  // Q78 the artist and length on their own line, then the Takes button with the pinned controls and ⋯
  return (
    '<p class="sgart ckart">' +
    art +
    (art && lenB ? '<span aria-hidden="true"> · </span>' : '') +
    lenB +
    '</p>' +
    ckLenFoot(sg) +
    '<div class="ckrow">' +
    (takes || '') +
    pins +
    '<button class="ckpi" data-a="ckGrid" aria-label="Song controls">' +
    SGI.more +
    '</button></div>'
  );
}
// 3.20 the length and its link to the song's track: 'on' follows the track, 'off' is a custom length beside one
function ckLinkState(sg) {
  const len = sg && sg.timing && sg.timing.len;
  if (!sg || !sg.track || !len) return '';
  return sg.timing.lenLink ? 'on' : 'off';
}
function ckLenHTML(sg) {
  const len = sg.timing && sg.timing.len,
    st = ckLinkState(sg);
  if (!len) return '';
  return (
    '<button class="cklen" data-a="ckLen" aria-label="Song length ' +
    ckFmt(len) +
    (st === 'on' ? ', linked to the track' : '') +
    '">' +
    ckFmt(len) +
    (st === 'on' ? '<span class="lnk on">' + SG_LNK + '</span>' : '') +
    '</button>' +
    (st === 'off'
      ? '<button class="lnk off" data-a="ckRelink" aria-label="Relink to the track">' + SG_UNLNK + '</button>'
      : '')
  );
}
function ckLenFoot(sg) {
  return ckLinkState(sg) === 'off'
    ? '<p class="cklenf">Custom · track is ' + ckFmt(Math.round(sg.track.dur)) + '</p>'
    : '';
}
function ckTitleInput(sg) {
  return (
    '<input class="ckin2 ckh1" id="ckTitle" aria-label="Song title" autocomplete="off" value="' +
    esc(songTitle(sg)) +
    '">'
  );
}
// keep what's typed in the title and artist fields
function ckCommitHead() {
  const sg = songById(U.songId),
    t = $('ckTitle'),
    a = $('ckArtist');
  if (!sg || (!t && !a)) return false;
  let ch = false;
  if (t) {
    const v = titleCase(t.value);
    if (v && v !== sg.name) {
      sg.name = v;
      ch = true;
    }
  }
  if (a) {
    const v = titleCase(a.value);
    if (v !== (sg.artist || '')) {
      sg.artist = v;
      ch = true;
    }
  }
  if (ch) save();
  return ch;
}
function ckHeadEnd() {
  ckCommitHead();
  CK.head = false;
}

/* ===== Song Clock: the controls grid ===== */
const CKI = {
  clock: SGI.clock,
  list: '<svg class="i" viewBox="0 0 24 24"><path d="M10 6h10M10 12h10M10 18h10"/><path d="M3.5 6l1.2 1.2L7 5M3.5 12l1.2 1.2L7 11M3.5 18l1.2 1.2L7 17"/></svg>',
  key: SGI.music,
  marks:
    '<svg class="i" viewBox="0 0 24 24" style="fill:currentColor;stroke:none"><circle cx="5" cy="12" r="2.4"/><circle cx="12" cy="12" r="2.4" opacity=".6"/><circle cx="19" cy="12" r="2.4" opacity=".3"/></svg>',
  blur: '<svg class="i" viewBox="0 0 24 24"><path d="M4 7h16"/><path d="M5.5 12h13" opacity=".6"/><path d="M8 17h8" opacity=".3"/></svg>',
  snap: '<svg class="i" viewBox="0 0 24 24"><path d="M6 4v8a6 6 0 0012 0V4"/><path d="M6 8h3.5M14.5 8H18"/></svg>',
  awake:
    '<svg class="i" viewBox="0 0 24 24"><circle cx="12" cy="12" r="4"/><path d="M12 3v2M12 19v2M3 12h2M19 12h2M5.6 5.6L7 7M17 17l1.4 1.4M5.6 18.4L7 17M17 7l1.4-1.4"/></svg>',
  lyrics:
    '<svg class="i" viewBox="0 0 24 24"><path d="M4 6h16M4 11h16M4 16h9"/><path d="M16.5 16.5l3 3-3 .6.6-3z"/></svg>',
  track:
    '<svg class="i" viewBox="0 0 24 24"><path d="M3.5 12h1M7 8.5v7M10.5 5v14M14 9v6M17.5 6.5v11M21 10.5v3"/></svg>',
  // Q05 Flag (a marker at the current time) and, paused, Retime (this line on the track's waveform)
  flag: '<svg class="i" viewBox="0 0 24 24"><path d="M6 3.5v17"/><path d="M6 4h11l-2.8 3.8L17 11.6H6" fill="currentColor" fill-opacity=".18"/></svg>',
  retime:
    '<svg class="i" viewBox="0 0 24 24"><path d="M3.5 6v12M20.5 6v12"/><rect x="7" y="9" width="10" height="6" rx="2"/><path d="M7 6.5h3M14 17.5h3"/></svg>',
  // Q02 the backing track's sound, and muted
  sound:
    '<svg class="i" viewBox="0 0 24 24"><path d="M4 9.5h3.5L12 5.5v13l-4.5-4H4z"/><path d="M15.5 9a4.5 4.5 0 010 6M18 6.5a8 8 0 010 11"/></svg>',
  muted:
    '<svg class="i" viewBox="0 0 24 24"><path d="M4 9.5h3.5L12 5.5v13l-4.5-4H4z"/><path d="M16 9.5l5 5M21 9.5l-5 5"/></svg>',
};
const CK_MPNAME = { off: 'Off', breaths: 'Breaths only', active: 'Active layer' };
// each tile: its label, icon, whether it's on (blue), and its value line where it has one
function ckTile(id, sg) {
  const p = ckPrefs(),
    playing = !!(sg && CK.on && CK.songId === sg.id);
  return (
    {
      // Q05: timing needs the song's track on this device
      timing: ckCan(sg)
        ? { l: 'Timing', ic: CKI.clock, toggle: true, on: playing }
        : { l: 'Add a track to time this song', ic: CKI.clock },
      check: { l: 'Check timing', ic: CKI.list },
      key: { l: 'Key', ic: CKI.key },
      marks: {
        l: 'Marks while playing',
        ic: CKI.marks,
        toggle: true,
        on: p.marksPlaying !== 'off',
        val: CK_MPNAME[p.marksPlaying],
      },
      blur: { l: 'Blur ahead', ic: CKI.blur, toggle: true, on: p.blurAhead },
      snap: { l: 'Snapping', ic: CKI.snap, toggle: true, on: p.snapping, auto: true },
      awake: { l: 'Stay awake', ic: CKI.awake, toggle: true, on: p.stayAwake },
      lyrics: { l: 'Lyrics', ic: CKI.lyrics },
      // 3.19 the track player: opens it, or adds the song's track
      track: { l: sg && TRACK.has(sg.id) ? 'Track' : 'Add track', ic: CKI.track },
    }[id] || { l: id, ic: '' }
  );
}
function ckGridSheet() {
  if (SPAGE.here()) return SPAGE.sheetHTML(SPAGE.here()); // Q96 a list on iPhone
  const sg = songById(U.songId),
    p = ckPrefs(),
    ed = CK.gridEdit;
  const tiles = CK_TILES.map((id) => {
    const t = ckTile(id, sg),
      pin = p.pins.includes(id),
      on = t.on && !ed;
    return (
      '<button class="cktile' +
      (on ? ' on' : '') +
      '" data-a="ckTile" data-v="' +
      id +
      '"' +
      (t.toggle && !ed ? ' aria-pressed="' + !!t.on + '"' : '') +
      (ed ? ' aria-label="' + (pin ? 'Unpin ' : 'Pin ') + t.l + '"' : '') +
      '><span class="ckc">' +
      t.ic +
      (t.auto && t.on && !ed ? '<span class="ckab" aria-hidden="true">A</span>' : '') +
      (ed ? '<span class="ckpb' + (pin ? ' on' : '') + '" aria-hidden="true">' + (pin ? '✓' : '+') + '</span>' : '') +
      '</span><span class="cktl2">' +
      t.l +
      (t.val ? '<small>' + t.val + '</small>' : '') +
      '</span></button>'
    );
  }).join('');
  return sheetWrap(
    'Song controls',
    '<div class="ckgrid">' +
      tiles +
      '</div><p class="foot ckgnote">' +
      (ed
        ? 'Choose up to 3 to pin beside the artist. ' + p.pins.length + ' of 3 pinned.'
        : 'Coloured tiles are on. Tiles marked A adjust by themselves.') +
      '</p>' +
      // Q04 the Marks guide: a row under the tiles (not pinnable, so it stays as it is in Edit)
      '<div class="grp tiled ckgguide"><button class="row gdrow" data-a="gdOpen" data-v="home"><span class="gdg gdbook" aria-hidden="true">' +
      MKG.BOOK +
      '</span><span class="lbl">Marks guide</span>' +
      chev +
      '</button></div>',
    'Song controls',
    '<button class="txtbtn glass ckgedit" data-a="ckGridEdit">' + (ed ? 'Done' : 'Edit') + '</button>'
  );
}
function ckTileAct(id, fromGrid) {
  const sg = songById(U.songId),
    p = ckPrefs();
  if (fromGrid && CK.gridEdit) {
    const i = p.pins.indexOf(id);
    if (i >= 0) p.pins.splice(i, 1);
    else {
      if (p.pins.length >= 3) return toast('You can pin up to 3. Unpin one first.');
      p.pins.push(id);
    }
    saveSGP();
    return rerender();
  }
  const close = () => {
    if (U.sheet === 'ckGrid') {
      U.sheet = null;
      U.sd = {};
    }
  };
  switch (id) {
    case 'timing':
      if (!sg || !hasLyrics(sg)) return;
      if (CK.on && CK.songId === sg.id) {
        close();
        return ckOff();
      }
      if (!ckCan(sg)) return ckAskTrack(sg);
      close();
      return ckOn(sg);
    case 'check':
      if (!sg || !hasLyrics(sg)) return;
      close();
      return ckOpenCheck(sg);
    case 'key':
      U.sheet = 'sgKey';
      U.sd = {};
      return rerender();
    case 'marks': {
      // Q03: Off → Breaths only → Active layer → Off
      const n = CK_MP[(CK_MP.indexOf(p.marksPlaying) + 1) % CK_MP.length];
      ckPref('marksPlaying', n);
      CK.sig = '';
      rerender();
      return toast(
        'Marks while playing: ' + CK_MPNAME[n] + (n === 'active' ? ' (' + mkLayerName(MARKS.layer()) + ')' : '')
      );
    }
    case 'blur':
      ckPref('blurAhead', !p.blurAhead);
      CK.sig = '';
      rerender();
      return toast(p.blurAhead ? 'Blur ahead on' : 'Blur ahead off');
    case 'snap':
      ckPref('snapping', !p.snapping);
      rerender();
      return toast(p.snapping ? 'Snapping on' : 'Snapping off');
    case 'awake':
      ckPref('stayAwake', !p.stayAwake);
      ckWake();
      rerender();
      return toast(p.stayAwake ? 'The screen stays awake while timing' : 'The screen can sleep');
    case 'lyrics':
      if (!sg || !hasLyrics(sg)) return;
      close();
      return ckLyricsEdit();
    case 'track':
      if (!sg) return;
      close();
      if (TRACK.has(sg.id)) return TRACK.open(sg.id, { view: 'wave' }); // Q64 the Track tile lands on Waveform
      rerender();
      return TRACK.pick(sg.id);
  }
}

/* ===== Song Clock: the song length picker =====
   Clock-style wheels: minutes 0–20 and seconds 00–59, not looping, one band across with the units in it. It pops
   over just below whatever was tapped. */
const CK_RH = 36;
function ckPick(anchor, value, onSet) {
  ckPickClose();
  const v = Math.max(0, Math.min(CK_MAXLEN, Math.round(value || 0)));
  const pk = { vals: { m: Math.floor(v / 60), s: v % 60 }, onSet };
  CK.pk = pk;
  const el = document.createElement('div');
  el.id = 'ckpk';
  el.className = 'ckpk';
  el.innerHTML =
    '<div class="ckpscrim" data-a="ckPickCancel"></div><div class="ckpop glass" role="dialog" aria-modal="true" aria-label="Song length" data-own-gesture><div class="ckphd"><span>Song length</span><b id="ckpOut"></b></div><div class="ckwh"><div class="ckband"></div></div><div class="ckpft"><button class="lnkbtn mut" data-a="ckPickCancel">Cancel</button><button class="lnkbtn" data-a="ckPickSet">Set</button></div></div>';
  document.body.appendChild(el);
  const wh = el.querySelector('.ckwh');
  const inits = [];
  const col = (key, n, pad, unit) => {
    const wrap = document.createElement('div');
    wrap.className = 'ckwwrap';
    const c = document.createElement('div');
    c.className = 'ckwcol';
    c.tabIndex = 0;
    c.dataset.k = key;
    c.setAttribute('role', 'spinbutton');
    c.setAttribute('aria-label', key === 'm' ? 'Minutes' : 'Seconds');
    let h = '<div class="ckwp"></div>';
    for (let i = 0; i < n; i++) h += '<div data-v="' + i + '">' + (pad ? String(i).padStart(2, '0') : i) + '</div>';
    c.innerHTML = h + '<div class="ckwp"></div>';
    wrap.appendChild(c);
    const u = document.createElement('span');
    u.className = 'ckwu';
    u.textContent = unit;
    wrap.appendChild(u);
    wh.appendChild(wrap);
    const items = [...c.querySelectorAll('[data-v]')];
    const paint = () => {
      if (CK.pk !== pk) return;
      const pos = c.scrollTop / CK_RH;
      items.forEach((it, i) => {
        const d = Math.min(Math.abs(i - pos), 3);
        it.style.opacity = (1 - d * 0.28).toFixed(2);
      });
      const i = Math.max(0, Math.min(n - 1, Math.round(pos)));
      if (pk.vals[key] !== i) {
        pk.vals[key] = i;
        ckPickOut();
      }
      c.setAttribute('aria-valuenow', i);
    };
    c.addEventListener('scroll', () => requestAnimationFrame(paint), { passive: true });
    c.addEventListener('click', (e) => {
      const it = e.target.closest('[data-v]');
      if (it) c.scrollTo({ top: +it.dataset.v * CK_RH, behavior: MOTION.on() ? 'smooth' : 'auto' });
    });
    c.addEventListener('keydown', (e) => {
      if (e.key !== 'ArrowDown' && e.key !== 'ArrowUp') return;
      e.preventDefault();
      e.stopPropagation(); // Q13: the wheel's key, not the song list's (↓ used to open the next song too)
      const i = Math.max(0, Math.min(n - 1, pk.vals[key] + (e.key === 'ArrowDown' ? 1 : -1)));
      c.scrollTop = i * CK_RH;
      paint();
    });
    inits.push(() => {
      c.scrollTop = pk.vals[key] * CK_RH;
      paint();
    });
  };
  col('m', 21, false, 'min');
  col('s', 60, true, 'sec');
  // pops over just below what was tapped (above it if there's no room)
  const pop = el.querySelector('.ckpop'),
    r = anchor && anchor.getBoundingClientRect ? anchor.getBoundingClientRect() : null,
    vw = document.documentElement.clientWidth,
    vh = window.innerHeight,
    w = pop.offsetWidth,
    h = pop.offsetHeight;
  let left = r ? r.left + r.width / 2 - w / 2 : (vw - w) / 2;
  left = Math.max(12, Math.min(vw - w - 12, left));
  let top = r ? r.bottom + 8 : (vh - h) / 2;
  if (r && top + h > vh - 12) top = r.top - h - 8;
  // Q23: the page runs behind the status bar, so stay below it
  const sat = parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--sat')) || 0;
  if (top < 12 + sat) top = Math.max(12 + sat, (vh - h) / 2);
  pop.style.left = left + 'px';
  pop.style.top = top + 'px';
  inits.forEach((f) => f());
  ckPickOut();
  MOTION.animate(
    pop,
    [
      { opacity: 0, transform: 'scale(.94)' },
      { opacity: 1, transform: 'none' },
    ],
    {
      spring: 'gentle',
      fade: true,
    }
  );
  const first = el.querySelector('.ckwcol');
  try {
    first.focus({ preventScroll: true });
  } catch (e) {}
  fwUpdate();
}
function ckPickOut() {
  const o = $('ckpOut');
  if (o && CK.pk) o.textContent = CK.pk.vals.m + ':' + String(CK.pk.vals.s).padStart(2, '0');
}
function ckPickClose() {
  const el = $('ckpk');
  if (el) el.remove();
  CK.pk = null;
}
function ckSetLen(sg, v) {
  if (!sg) return;
  ckSnap(sg);
  if (!sg.timing) sg.timing = { len: null, est: false, slots: {} };
  sg.timing.len = v > 0 ? Math.min(CK_MAXLEN, Math.round(v)) : null;
  delete sg.timing.lenLink; // a length set by hand is the song's own (3.20)
  if (ckEmpty(sg.timing)) delete sg.timing;
  save();
  rerender();
  ckToast(v > 0 ? 'Song length ' + ckFmt(v) : 'Song length cleared', ckUndo);
}

/* ===== Song Clock: the floating window ===== */
// Q26: the name first (the section it's at, or the song before its first line), the time below; no "Paused ·"
function ckFwParts() {
  const sg = ckSong();
  if (!sg) return { k: '', t: '' };
  const M = ckModelK(sg), // Q14: called every frame while the window shows
    t = ckNow(CK.pc),
    a = ckAt(M.T, t);
  return { k: a >= 0 ? occLabel(sg, M.L[a].k) : songTitle(sg), t: ckFmt(t) };
}
function ckFwText() {
  const p = ckFwParts();
  return p.k + ' · ' + p.t;
}
const CK_FW = {
  id: 'clock',
  active: () => !!(CK.on && CK.ever && hasLyrics(ckSong())),
  // its own screen is the song it plays from
  own() {
    const sg = songShown();
    return !!(sg && sg.id === CK.songId);
  },
  info() {
    const p = ckFwParts(),
      sg = ckSong();
    return {
      k: p.k,
      song: sg ? sg.id : '',
      t: p.t,
      p: null,
      on: CK.pc.run,
      open: 'Back to the song',
      label: 'Playing along, ' + (sg ? songTitle(sg) : 'song'),
    };
  },
  toggle() {
    if (CK.pc.run) ckPause();
    else ckPlay();
    fwTick();
  },
  close() {
    if (CK.pc.run) ckPause();
    CK.ever = false;
  },
  open() {
    const sg = ckSong();
    if (!sg) return;
    ckPickClose();
    CK.lastA = -2;
    CK.sig = '';
    const r = ckReturnPlace();
    fwGo(() => {
      U.tab = r.tab;
      U.view = r.view;
      U.songId = sg.id;
      U.sheet = null;
      U.sd = {};
      if (U.sMode === 'recall') U.sMode = 'practise';
    }, 0);
    // paused: back on the song page at the line it stopped on
    const line = document.querySelector('.sgl.ckcur');
    if (line && !CK.pc.run) line.scrollIntoView({ block: 'center' });
  },
};
// take → video → playing along → session
FW_KINDS.splice(
  Math.max(
    0,
    FW_KINDS.findIndex((k) => k.id === 'session')
  ),
  0,
  CK_FW
);

// the big view's place: the song's column, from just below its header row to the bottom of the screen
function ckPlace(el) {
  const r = $('app').getBoundingClientRect(),
    head = document.querySelector('#app .flood'),
    bar = Math.max(0, $('bar').getBoundingClientRect().bottom),
    top = Math.max(bar, head ? head.getBoundingClientRect().bottom : bar);
  el.style.left = r.left + 'px';
  el.style.width = r.width + 'px';
  el.style.top = Math.round(top) + 'px';
}
// Q59 the screen changes width (the phone turns, a window is resized): the length picker closes, as menus do (Q49).
// It's placed once when it opens, so after a turn Set and Cancel could sit off the screen under its dim
let ckPkW = window.innerWidth;
window.addEventListener('resize', () => {
  if (window.innerWidth !== ckPkW) {
    ckPkW = window.innerWidth;
    if (CK.pk) ckPickClose();
  }
  const el = $('ckpa');
  if (el && !el.hidden) {
    ckPlace(el);
    CK.lastA = -2;
    ckTick();
  }
});

/* ===== Song Clock: after every redraw ===== */
const CLOCK = {
  // Q03 marking while listening: the clock is running under the Marks side
  marking: () => !!(U.sEdit === 'annotate' && ckHere() && CK.ever),
  timerPill() {
    if (!CLOCK.marking()) return '';
    return (
      '<button class="pill glass mktp" data-a="ckPP" aria-label="' +
      (CK.pc.run ? 'Pause play-along' : 'Play along') +
      '">' +
      (CK.pc.run ? ICON.pause : ICON.play) +
      '<span id="mkT">' +
      ckFmt(ckNow(CK.pc)) +
      '</span></button>'
    );
  },
  before() {
    // keep what's typed in the pencil's fields; leave it (and stop timing passes) when the song isn't on screen
    if (CK.head) ckCommitHead();
    if (CK.head && !songShown()) CK.head = false;
  },
  after() {
    CK.mdl = null; // Q14: the kept model is read again after every redraw
    if (CK.pending && U.sheet !== 'ckPrev') CK.pending = null; // Q64 the preview was cancelled
    if (U.view !== 'ckCheck' && CK.pk && !songShown()) ckPickClose();
    // Q05: play-along needs the song's lyrics and its track on this device (Remove track turns it off)
    if (CK.on && (!hasLyrics(ckSong()) || !ckCan(ckSong()))) {
      CK.on = false;
      ckHalt(CK.pc);
      TRACK.alongPause();
    }
    const el = ckLayer(),
      sg = ckSong(),
      big = ckBig();
    if (big) {
      // it covers the song below its header, so the title, the pinned icons and ⋯ stay in reach; the page goes
      // to its top when the view appears and can't scroll away underneath it
      if (el.hidden) window.scrollTo(0, 0);
      document.documentElement.classList.add('ckplay');
      ckPlace(el);
      const base = ckSig(sg),
        tim = JSON.stringify(sg.timing),
        sig = base + '|' + tim;
      el.classList.toggle('mpact', ckPrefs().marksPlaying === 'active'); // Q03 Active layer
      const inn = el.querySelector('.ckin'),
        dr = CK.drawn;
      if (CK.sig !== sig && !el.hidden && dr && dr.base === base && dr.tim !== tim && CK.dom) {
        // Q14: only the timing changed (a punch-in, a nudge, Undo): the lines stay and only their dots are brought up
        // to date, then drawn in place without easing, just as a new build would be
        CK.sig = sig;
        dr.tim = tim;
        ckDots(sg);
        inn.classList.add('nofx');
        CK.lastA = -2;
        ckTick();
        void inn.offsetWidth;
        inn.classList.remove('nofx');
      } else if (CK.sig !== sig || el.hidden) {
        CK.sig = sig;
        CK.drawn = { base, tim };
        inn.innerHTML = ckBuild(sg);
        CK.dom = null; // Q14: its lines are looked up again, once
        inn.classList.add('nofx');
        el.hidden = false;
        CK.lastA = -2;
        ckTick();
        void inn.offsetWidth;
        inn.classList.remove('nofx');
      } else ckTick();
    } else if (!el.hidden) {
      el.hidden = true;
      CK.sig = '';
      CK.drawn = null;
    }
    document.body.classList.toggle('ckplay', big);
    if (!big) document.documentElement.classList.remove('ckplay');
    // 3.20: paused, the song page has room below its end, so the current line can stay where the eye was (a taller
    // header or wider fonts could leave too little page to scroll)
    document.body.classList.toggle('ckpaused', !!(CK.on && ckHere() && !CK.pc.run && !U.sEdit));
    // paused: the song page shows the current line
    document.querySelectorAll('.sgl.ckcur').forEach((l) => l.classList.remove('ckcur'));
    if (ckHere() && CK.ever && !CK.pc.run && !U.sEdit) {
      const M = ckModel(sg),
        a = Math.max(0, ckAt(M.T, ckNow(CK.pc))),
        l = M.L[a];
      const line = l && document.querySelector('.sgl[data-o="' + l.o + '"][data-li="' + l.li + '"]');
      if (line) line.classList.add('ckcur');
    }
    ckWake();
    CK.mkLine = null; // the song page was redrawn: the marking highlight goes back on at the next tick
    if (CLOCK.marking()) ckTick();
    if (CK.pc.run) ckLoop();
    ckLmAfter();
  },
  // the transport, in the dock
  dock() {
    if (!ckHere() || U.sEdit || CK.head || recallOn()) return '';
    return (
      '<div class="cktr glass" role="group" aria-label="Play along"><button class="cknb" data-a="ckNudge" data-v="-0.2" aria-label="Move all lyrics 0.2 seconds earlier">−0.2</button><button class="ckpp" data-a="ckPP" aria-label="' +
      (CK.pc.run ? 'Pause' : 'Play') +
      '">' +
      (CK.pc.run ? ICON.pause : ICON.play) +
      '<span id="ckT">' +
      ckFmt(ckNow(CK.pc)) +
      '</span></button><button class="cknb" data-a="ckNudge" data-v="0.2" aria-label="Move all lyrics 0.2 seconds later">+0.2</button>' +
      // Q02: the song's track plays under play-along (on by default); without it on this device, no mute button.
      // Q17: kept, as it isn't dead: Remove track with play-along on leaves this transport up until the next redraw
      (TRACK.has(CK.songId)
        ? '<button class="cknb ckmute' +
          (CK.mute ? ' on' : '') +
          '" id="ckMute" data-a="ckMute" aria-pressed="' +
          CK.mute +
          '" aria-label="' +
          (CK.mute ? 'Unmute the track' : 'Mute the track') +
          '">' +
          (CK.mute ? CKI.muted : CKI.sound) +
          '</button>'
        : '') +
      // Q05: Flag while playing (a marker on the track); paused, the same slot is Retime (this line on the waveform)
      (CK.pc.run
        ? '<button class="cknb ckfl" data-a="ckFlag" aria-label="Add a marker here">' + CKI.flag + '</button>'
        : '<button class="cknb ckfl" data-a="ckRetimeNow" aria-label="Retime this line">' + CKI.retime + '</button>') +
      '</div>'
    );
  },
  bar() {
    return {
      l: '<button class="circ glass" data-a="ckCheckBack" aria-label="Back">' + ICON.back + '</button>',
      t: 'Check timing',
      r: '',
    };
  },
  page: () => ckCheckPage(),
  headHTML: ckHeadHTML,
  lenHTML: ckLenHTML,
  lenFoot: ckLenFoot,
  titleInput: ckTitleInput,
  editingHead: () => CK.head,
  gridSheet: ckGridSheet,
  lyricsChanged: ckLyricsChanged,
  synced: ckSynced,
  // for the tests: a clock that only moves when told
  fake(ms) {
    CK.fake = ms;
  },
  advance(sec) {
    if (CK.fake == null) CK.fake = performance.now();
    CK.fake += sec * 1000;
    ckTick();
  },
  tick: ckTick,
  model: (id) => ckModel(songById(id || U.songId)),
  now: () => ckNow(CK.pc),
  pick: (anchor, v, f) => ckPick(anchor, v, f),
  pickClose: ckPickClose,
  play: ckPlay,
  // Q05
  setLines: ckSetLines,
  retime: ckRetime,
  flag: ckFlag,
  sbAt(sg, o) {
    const s = sg && sg.timing && sg.timing.slots && sg.timing.slots[o];
    return s && s.sb ? s.sb.slice() : [];
  },
  // a suggested breath became a real Breath mark: it goes from every place that section is sung
  clearSb(sg, sid, li) {
    const sl = sg && sg.timing && sg.timing.slots;
    if (!sl) return;
    sg.order.forEach((x) => {
      const s = sl[x.o];
      if (x.sid !== sid || !s || !s.sb) return;
      s.sb = s.sb.filter((v) => v !== li);
      if (!s.sb.length) delete s.sb;
    });
  },
  lineMenu: () => (CK.lm ? Object.assign({}, CK.lm) : null),
  lineMenuHTML: ckLmHTML,
  pause: ckPause,
  off: ckOff,
  state: () => ({
    on: CK.on,
    ever: CK.ever,
    run: CK.pc.run,
    songId: CK.songId,
    punch: !!(CK.pi && CK.pi.on),
    head: CK.head,
    wake: CK.wlWant,
    picker: !!CK.pk,
    undo: CK.undoId && CK.undo[CK.undoId] ? CK.undo[CK.undoId].length : 0,
    mute: CK.mute,
  }),
  undos: (id) => (CK.undo[id] || []).length, // Q17 tests: one song's Undo steps
  // Q64 the timing guard, for the tests: each line's source, the check on the saved timing, what it last refused
  srcs: (id) => {
    const sg = songById(id);
    return sg && hasLyrics(sg) ? ckLines(sg).map((l) => ckSrc(sg, l)) : [];
  },
  guardCheck: (id) => {
    const sg = songById(id);
    if (!sg || !hasLyrics(sg)) return '';
    const M = ckModel(sg),
      none = M.raw.map(() => [null, null]);
    return ckCheck(sg, M.L, none, M.raw, { placed: M.placed });
  },
  guard: () => ({ input: CK.input, refused: CK.lastRefused, last: CK.lastWrite, pending: !!CK.pending }),
  write: (id, T, o) => {
    const sg = songById(id);
    if (!sg) return false;
    const M = ckModel(sg);
    return ckWrite(sg, { T, anch: M.anch, marks: M.marks }, o || {});
  },
  // stop everything (Reset all data, a restore)
  reset() {
    CK.on = CK.ever = false;
    ckHalt(CK.pc);
    TRACK.alongPause();
    ckPunchOff();
    CK.lm = null;
    CK.head = false;
    CK.undo = {};
    CK.undoId = null;
    ckPickClose();
    ckWake();
  },
};

/* ===== Song Clock: actions (data-a="ck…") ===== */
Object.assign(SG_ACT, {
  // Q64 the timing guard: the preview's Apply, and ⋯ › Undo timing change (one step further back each tap)
  ckPrevApply() {
    ckPrevApply();
  },
  ckUndoStep(el, v, k) {
    U.sheet = null;
    U.sd = {};
    ckUndo(k || U.songId);
    if (U.view === 'trk') TRACK.refresh();
  },
  ckTile(el, v) {
    ckTileAct(v, !!el.closest('.sheet'));
  },
  ckGrid() {
    if (rec) return toast('Stop recording first');
    CK.gridEdit = false;
    U.sheet = 'ckGrid';
    U.sd = {};
    rerender();
  },
  ckGridEdit() {
    CK.gridEdit = !CK.gridEdit;
    rerender();
  },
  ckLen(el) {
    const sg = songById(U.songId);
    if (!sg) return;
    ckCommitHead();
    // 3.20: a length linked to the track asks before it's changed by hand
    if (ckLinkState(sg) === 'on') {
      U.sheet = 'sgLenUnlink';
      U.sd = { k: sg.id };
      return rerender();
    }
    ckPick(el, (sg.timing && sg.timing.len) || 210, (v) => ckSetLen(sg, v));
  },
  ckRelink() {
    sgRelink(songById(U.songId));
  },
  ckPencil() {
    const sg = songById(U.songId);
    if (!hasLyrics(sg)) return;
    if (rec) return toast('Stop recording first');
    // Q03 marking while listening: with play-along running, the pencil goes straight to Marks and the clock carries on
    if (CK.pc.run && ckHere()) return SG_ACT.sgEdit();
    U.sSec = null;
    CK.head = true;
    rerender();
    setTimeout(() => {
      const i = $('ckTitle');
      if (i) i.focus({ preventScroll: true });
    }, 60);
  },
  ckHeadDone() {
    ckHeadEnd();
    rerender();
  },
  ckHeadLyrics() {
    ckHeadEnd();
    ckLyricsEdit();
  },
  ckHeadMarks() {
    ckHeadEnd();
    SG_ACT.sgEdit();
  },
  ckPP() {
    if (CK.pc.run) ckPause();
    else ckPlay();
  },
  ckNudge(el, v) {
    ckNudge(+v);
  },
  // Q02: mute the track under play-along (the lyrics still follow its time)
  ckMute() {
    CK.mute = !CK.mute;
    TRACK.alongMute(CK.mute);
    const b = $('ckMute');
    if (b) {
      b.classList.toggle('on', CK.mute);
      b.setAttribute('aria-pressed', CK.mute);
      b.setAttribute('aria-label', CK.mute ? 'Unmute the track' : 'Mute the track');
      b.innerHTML = CK.mute ? CKI.muted : CKI.sound;
    }
    toast(CK.mute ? 'Track muted' : 'Track on');
  },
  ckCheckBack() {
    ckBack();
  },
  ckCheckDone() {
    ckBack();
  },
  // Q05: Check timing's rows, Section starts and Time each line; play-along's Retime (paused); its Flag (playing)
  ckRetime(el, v) {
    ckRetime(songById(U.songId), +v || 0);
  },
  ckRetimeNow() {
    const sg = ckSong();
    if (sg) ckRetime(sg, ckCurLine(sg));
  },
  ckFlag() {
    ckFlag();
  },
  ckAddTrack() {
    const sg = songById(U.songId);
    if (sg) TRACK.pick(sg.id);
  },
  ckPickSet() {
    const pk = CK.pk;
    if (!pk) return;
    const val = pk.vals.m * 60 + pk.vals.s;
    ckPickClose();
    pk.onSet(val);
  },
  ckPickCancel() {
    ckPickClose();
  },
});
// straight into editing the lyrics
function ckLyricsEdit() {
  if (CK.pc.run) ckPause();
  SG_ACT.sgEdit();
  if (U.sEdit) {
    U.sEdit = 'lyrics';
    rerender();
  }
}

document.addEventListener('keydown', (e) => {
  if (U.sheet) return;
  const typing = KEYS.typing(e);
  if (e.key === 'Escape') {
    if (CK.lm) {
      ckLmClose();
      return;
    }
    if (CK.pk) {
      ckPickClose();
      return;
    }
    if (CK.head && songShown()) {
      ckHeadEnd();
      rerender();
    }
  }
  if (KEYS.enter(e) && typing && CK.head && (e.target.id === 'ckTitle' || e.target.id === 'ckArtist')) {
    e.preventDefault();
    ckHeadEnd();
    rerender();
  }
});

/* ===== Q05 the hold menu on a lyric line =====
   Hold a line on the song page (700 ms, the parts kit's long-press since Q41, D16) in Practise or Perform (not Recall, where a hold peeks; not while
   editing or recording): it lifts, the rest dims, and a menu offers Retime line (the track player on that line), Play
   from here (play-along from that line) and Annotate (the Marks side, the whole line selected, on the last-used layer).
   The hold never also taps (section focus), and moving the finger (a scroll) lets it go. */
const ckLmOk = () => {
  const sg = songShown();
  return !!(
    sg &&
    hasLyrics(sg) &&
    !U.sEdit &&
    !recallOn() &&
    !rec &&
    !U.sheet &&
    !CK.head &&
    !SG.drag &&
    !ckBig() &&
    U.view === 'lyr'
  );
};
function ckLmLine() {
  const sg = songShown(),
    m = CK.lm;
  if (!sg || !m) return -1;
  return ckLines(sg).findIndex((l) => l.o === m.o && l.li === m.li);
}
// Q41 the menu's buttons: the parts kit draws the menu (KMENU in ui.js, opened by sgMenus)
function ckLmHTML() {
  if (!CK.lm || !ckLmOk() || ckLmLine() < 0) return '';
  return (
    '<button role="menuitem" data-a="ckLmRetime">Retime line' +
    CKI.retime +
    '</button><button role="menuitem" data-a="ckLmPlay">Play from here' +
    ICON.play +
    '</button><button role="menuitem" data-a="ckLmMark">Annotate' +
    SGI.pen +
    '</button>'
  );
}
function ckLmAfter() {
  if (CK.lm && (!ckLmOk() || ckLmLine() < 0)) CK.lm = null;
}
function ckLmShow() {
  const sl = $('slayer');
  if (sl) sl.innerHTML = slayerHTML();
  sgMenus();
}
function ckLmClose() {
  CK.lm = null;
  ckLmShow();
}
// Q41 the hold is the parts kit's: a line that can hold gets .pk-hold as the finger lands, so the kit lifts it from
// 200 ms and sends pk:hold at 700 ms (a right-click at once); the kit's own rule keeps that hold from also being a tap
document.addEventListener(
  'pointerdown',
  (e) => {
    const ln = e.target.closest && e.target.closest('#app .sgl[data-o][data-li]');
    if (ln) ln.classList.toggle('pk-hold', !CK.lm && ckLmOk());
  },
  true
);
document.addEventListener('pk:hold', (e) => {
  const ln = e.target.closest && e.target.closest('#app .sgl[data-o][data-li]');
  if (!ln || CK.lm || !ckLmOk()) return;
  CK.lm = { o: ln.dataset.o, li: +ln.dataset.li };
  ckLmShow();
});
Object.assign(SG_ACT, {
  ckLmClose() {
    ckLmClose();
  },
  ckLmRetime() {
    const sg = songShown(),
      i = ckLmLine();
    CK.lm = null;
    if (sg && i >= 0) ckRetime(sg, i);
    else ckLmShow();
  },
  ckLmPlay() {
    const sg = songShown(),
      i = ckLmLine();
    CK.lm = null;
    if (!sg || i < 0) return ckLmShow();
    if (!ckCan(sg)) {
      ckLmShow();
      toast('Add a track to play along');
      return TRACK.pick(sg.id);
    }
    if (!ckSynced(sg)) return ckRetime(sg, i); // not timed yet: place it on the track first
    if (!(CK.on && CK.songId === sg.id)) {
      if (CK.pc.run) ckPause();
      ckArm(sg);
      if (U.sMode === 'recall') U.sMode = 'practise';
      U.sSec = null;
      CK.sig = '';
    }
    ckPlay(i);
  },
  ckLmMark() {
    const sg = songShown(),
      m = CK.lm;
    CK.lm = null;
    const sec = sg && m && sg.sections[(sg.order.find((x) => x.o === m.o) || {}).sid];
    if (!sec || !sec.lines[m.li]) return ckLmShow();
    const sid = sg.order.find((x) => x.o === m.o).sid;
    SG_ACT.sgEdit();
    if (U.sEdit !== 'annotate') return;
    SG.sel = { o: m.o, sid, li: m.li, w0: 0, w1: sec.lines[m.li].length - 1, a: 0 };
    rerender();
    const ln = document.querySelector('#app .sgl[data-o="' + m.o + '"][data-li="' + m.li + '"]');
    if (ln) ln.scrollIntoView({ block: 'center' });
  },
});
