/* Vocal Sessions · ribbon.data.js (Q77)
   What the ribbon and the sound wave draw. How they look is js/ribbon.js, a pinned copy of the ribbon reference that is
   never edited here: a screen only writes <voice-ribbon place="…" of="…">, and this file answers with the data.
   - A song: its top phrase from the sheet music, else its first take's loudness, else flat. The shape is kept on the song
     (sg.ext.ribbon) and only worked out again when the sheet music or the first take changes, so a list never reads a
     whole score. It can always be worked out again, so a backup without it still restores.
   - A take: its saved loudness (takes.js). A take that is nearly silent draws flat instead of being blown up.
   - The week: minutes a day, Monday to Sunday: the same sessions as the days and the count under it.
   Plain script (not a module): files share one global scope and load in the order listed in index.html. */
const SONG_COLS = ['sky', 'marigold', 'pink', 'lilac', 'teal'];
// a song's colour (.c-sky …): picked by its id, so it stays the same everywhere and nothing is saved for it
function songCol(id) {
  let h = 7;
  for (const c of String(id || '')) h = (h * 31 + c.codePointAt(0)) >>> 0;
  return 'c-' + SONG_COLS[h % SONG_COLS.length];
}
// a song's cover: its colour with its ribbon (size: '' fills its box, 's' is a list row's)
const songCover = (id, size) =>
  '<span class="cov ' +
  songCol(id) +
  (size ? ' ' + size : '') +
  '" aria-hidden="true"><voice-ribbon place="songIcon" of="' +
  esc(id) +
  '"></voice-ribbon></span>';

const RIBBONS = (() => {
  const QUIET = 0.02; // a take whose loudest moment is under this (1 is full scale) is silence
  const POINTS = 64; // a take's loudness kept on its song, in this many steps
  const round = (v) => Math.round(v);
  // the notes round the longest highest one, twice as wide as the ribbon shows, so it finds the same phrase again
  function phrase(score) {
    const notes = (score && score.notes ? score.notes : []).filter((n) => n.midi != null && n.len > 0);
    if (notes.length < 2) return null;
    const hi = Math.max(...notes.map((n) => n.midi)),
      top = notes.filter((n) => n.midi === hi).reduce((a, b) => (b.len > a.len ? b : a)),
      room = RIBBON.RULES.tune.beats * MELODY.TPB;
    return notes.filter((n) => n.tick + n.len > top.tick - room && n.tick < top.tick + room).map((n) => [n.tick, n.len, n.midi]);
  }
  function loudness(id) {
    const p = heard(id);
    if (!p) return null;
    const out = [];
    for (let i = 0; i < POINTS; i++) {
      const a = Math.floor((i * p.length) / POINTS),
        b = Math.max(a + 1, Math.floor(((i + 1) * p.length) / POINTS));
      let sum = 0;
      for (let j = a; j < b; j++) sum += p[j] || 0;
      out.push(round(sum / (b - a)));
    }
    return out;
  }
  // a take's peaks, or null until they've been read
  function heard(id) {
    const p = TAKE.peaks(id);
    if (!p) return null;
    const top = TAKE.top(id);
    return top != null && top < QUIET ? new Uint8Array(p.length) : p;
  }
  const firstTake = (id) => TAKES.find((t) => t.songId === id);
  // what the song's shape should come from now: its key says whether the kept one is still right
  function source(sg) {
    if (MELODY.has(sg.id)) return { key: 'sheet:' + ((sg.ext && sg.ext.melody && sg.ext.melody.at) || 0), sheet: true };
    const t = firstTake(sg.id);
    return t ? { key: 'take:' + t.id, take: t } : null;
  }
  function shape(sg) {
    const from = source(sg);
    if (!from) return null;
    if (from.sheet) {
      const notes = phrase(MELODY.raw(sg.id));
      return notes && { key: from.key, notes };
    }
    const peaks = loudness(from.take.id);
    return peaks && { key: from.key, peaks, secs: round(from.take.len || 0) };
  }
  // keeps every song's shape up to date; saves once, and only if one changed
  function sync() {
    if (!D || !MELODY.loaded() || !TAKES_READ) return;
    const changed = [];
    D.songs.forEach((sg) => {
      const from = source(sg),
        had = sg.ext && sg.ext.ribbon;
      if (from ? had && had.key === from.key : !had) return;
      const now = shape(sg);
      if (!now && from) return; // its take hasn't been read yet
      const ext = Object.assign({}, sg.ext);
      if (now) ext.ribbon = now;
      else delete ext.ribbon;
      if (Object.keys(ext).length) sg.ext = ext;
      else delete sg.ext;
      changed.push(sg.id);
    });
    if (!changed.length) return;
    save();
    changed.forEach((id) => redraw(id));
  }
  const redraw = (id) => document.querySelectorAll('voice-ribbon[of="' + CSS.escape(id) + '"]').forEach((r) => r.draw());
  // a kept shape that can't be drawn is dropped (cleanSong), so one bad record never stops a page
  function clean(ext) {
    const r = ext && ext.ribbon;
    if (!r) return;
    const nums = (a) => Array.isArray(a) && a.every((n) => typeof n === 'number' && isFinite(n));
    const ok =
      typeof r === 'object' &&
      typeof r.key === 'string' &&
      (r.notes ? Array.isArray(r.notes) && r.notes.every((n) => nums(n) && n.length === 3) : nums(r.peaks));
    if (!ok) delete ext.ribbon;
  }
  function week() {
    const from = weekStart(new Date()),
      mins = [0, 0, 0, 0, 0, 0, 0];
    D.sessions.forEach((s) => {
      const day = Math.round((startOfDay(s.date) - from) / 864e5);
      if (day >= 0 && day < 7) mins[day] += s.mins || 0;
    });
    return mins;
  }
  // the wave on New song's Choose audio tile: a picture of a sound, not of a recording
  const ANY = [0.3, 0.55, 0.42, 0.8, 1, 0.62, 0.35, 0.7, 0.92, 0.5, 0.28, 0.6, 0.85, 0.72, 0.4, 0.66, 0.95, 0.58, 0.32, 0.5].flatMap((p, i, a) => [p, (p + a[(i + 1) % a.length]) / 2]);
  RIBBON.connect({
    song(id) {
      const sg = songById(id),
        r = sg && sg.ext && sg.ext.ribbon;
      if (!r) return {};
      return r.notes ? { notes: r.notes.map(([tick, len, midi]) => ({ tick, len, midi })) } : { peaks: r.peaks, secs: r.secs };
    },
    take: (id) => ({ peaks: id === 'new' ? ANY : heard(id) }),
    week,
    calm: () => !Parts.motion.on() || Parts.motion.reduced(),
    speed: () => MOTION.speed(),
  });
  // a take has just been read: its wave grows from flat, and a song may take its shape from it
  function read(id) {
    document.querySelectorAll('voice-ribbon[of="' + CSS.escape(id) + '"]').forEach((r) => r.grow());
    sync();
  }
  // after a page is drawn: the week grows from flat the first time, then from what it was when its minutes change
  let shown = null;
  function after() {
    // a take on the page that hasn't been read yet (a restored one) is read now
    if (TAKES_READ && [...document.querySelectorAll('#app voice-ribbon[place=take]')].some((r) => TAKE.waiting(r.getAttribute('of')))) TAKE.catchUp();
    const r = document.querySelector('#app voice-ribbon[place=week]');
    if (!r || (typeof LAUNCH !== 'undefined' && LAUNCH.busy())) return;
    const now = week();
    if (shown && shown.join() === now.join()) return;
    if (SET.gradOn()) r.grow(shown || [0, 0, 0, 0, 0, 0, 0]); // Settings › Appearance › Moving wave
    shown = now;
  }
  // Q79 your voice as it's heard, on the recording card and in Song practice: the reference's live wave, drawn from the
  // recording's own microphone. Its element is found again only when the page has been drawn again. With motion off or
  // reduced the reference draws one still picture, so it's drawn afresh now and then, as loud as you are at that moment
  function listen(r) {
    const an = r.mic && r.mic.analyser(512);
    if (!an) return;
    const buf = new Uint8Array(an.fftSize);
    let el = null;
    const level = () => {
      an.getByteTimeDomainData(buf);
      let sum = 0;
      for (let i = 0; i < buf.length; i++) sum += (buf[i] - 128) * (buf[i] - 128);
      return Math.min(1, (Math.sqrt(sum / buf.length) / 128) * 4);
    };
    const box = () => {
      if (rec !== r || r.stopping) return null;
      if (!el || !el.isConnected) el = document.querySelector('#app voice-ribbon[place=recording]');
      return { el, w: el ? el.clientWidth : 0, h: el ? el.clientHeight : 0 };
    };
    let stop = RIBBON.record(level, box);
    const again = setInterval(() => {
      if (rec !== r || r.stopping) return clearInterval(again);
      if (Parts.motion.on() && !Parts.motion.reduced()) return;
      stop();
      stop = RIBBON.record(level, box);
    }, 500);
    r.meterOff = () => {
      clearInterval(again);
      stop();
    };
  }
  return { sync, clean, read, after, week, listen };
})();
