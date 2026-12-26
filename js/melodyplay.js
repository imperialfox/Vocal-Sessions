/* ===== The Sheet music page and its guide (Q47) =====
   MELPLAY (also MELODY.play) is milestone M1b of Ivan's Sheet Music Reader Blueprint: a song's score shown as dots or as
   the print's own lines, the vocal line played as a guide, a loop in bars, the speed, and the starting note in one tap.
   - Q64: this is the song hub's Notes view (VS-010, track.js; VS-108 merged into it). TRACK draws the hub, its bar and
     its dock; page() and dock() here give the Notes parts. The ⋯ (VS-066) holds the score's settings (VS-099 merged).
   - The guide borrows the pattern player's sounds and output (PAT.guide, H2) and keeps its own state here, under NOW kind
     'melody' (H58). Notes are scheduled a third of a second ahead on the audio clock. Muted notes (the catcher's fret,
     range and jump) are silent; unsure notes play. It stops when its page goes (H28), when the app is hidden, or when
     anything else starts.
   - The loop is bars on the score (score.loop = {from, to, on} in ticks, H14); the track player's sg.loop is never
     touched. Q64: the speed is the hub's one speed (TRACK.hubSpeed(), PAT.SPEEDS); Notes plays at every stop.
   - Q64: the guide keeps playing when you leave the hub, in the floating window ("Playing the guide"); switching to
     Waveform pauses it. J, K and L work here too (TRACK's keymap calls shuttle, step, bars and inOut).
   - Tap a bar to play from there. Tap a dot: its note when stopped; a jump while playing (H15). Give me my note plays the
     next note from the playhead (PAT.tone when stopped; on the guide's own bus while playing, so nothing stops).
   - The sheet view cuts the print's lines again each time it opens (decision 22, MELODY.cut), keeps only the last song's
     lines as small PNGs, and decodes only the lines near the screen (H42, H47).
   - This device's choices (vocalSongPrefs, never backed up): melView ('dots' or 'sheet') and melBars (bars a line in the
     dots view, 1 to 8; unset is 2 on an iPhone and 4 wider). melSpeed (an index into PAT.SPEEDS) is read once, into
     hubSpeed (track.js), and left as it was.
   See MAINTAINING › Sheet music. */
const MELPLAY = (() => {
  const TPB = MELODY.TPB;
  const AHEAD = 0.35, // s of notes scheduled ahead
    EVERY = 50, // ms between scheduling passes
    CHUNK = 0.1, // s scheduled in one step
    REST_MIN = 0.12; // Q86 s: less than this left of a held note isn't worth sounding
  const P = {
    id: null, // the song playing (or last played)
    on: false,
    bus: null,
    seg: [], // [{tick, time}]: where the playhead was at a time on the audio clock (a loop wrap or a jump adds one)
    cur: null, // {tick, time}: the next tick to schedule and when it sounds
    join: false, // Q86 cur is a start, a jump or a loop wrap: a note already under way there sounds its rest
    endAt: null, // the audio time the song ends (no loop)
    timer: 0,
    raf: 0,
    tps: 0, // ticks a second, at the speed
    tog: null, // Q71 playing together with the track (below)
  };
  const bus = () => PAT.guide.bus(LINEUP.gain()); // Q71 a bus at the guide's level
  const pos = {}; // song id → the tick the playhead rests at
  let pick = null, // choosing a loop: {step: 1 | 2, a}
    sheet = { id: null, at: 0, state: 'none', lines: [], urls: [] }, // the sheet view's lines, last song only (at: which print, Q86)
    seen = null, // the IntersectionObserver for the sheet view's pictures
    lastLn = -1;
  const q = (sel) => document.querySelector(sel);

  /* ----- this device's choices ----- */
  const SPEEDS = () => PAT.SPEEDS;
  function prefs() {
    const p = sgp();
    if (p.melView !== 'dots' && p.melView !== 'sheet') p.melView = 'dots';
    if (p.melBars != null && !(Number.isInteger(p.melBars) && p.melBars >= 1 && p.melBars <= 8)) delete p.melBars;
    return p;
  }
  // Q64 the hub's one speed; L's shuttle (for now only) when it runs
  let shut = null; // {dir, rate, slow}
  const speed = () => (shut && shut.dir > 0 ? shut.rate : TRACK.hubSpeed());
  const wide = () => window.innerWidth >= 700;
  const perLine = () => prefs().melBars || (wide() ? 4 : 2);

  /* ----- the score ----- */
  // the score, read once per redraw (MELODY.get copies it) and once per start of the guide
  let shown = null; // {id, s}
  function score(id) {
    const k = id || U.songId;
    if (shown && shown.id === k) return shown.s;
    const s = MELODY.get(k);
    shown = s ? { id: k, s } : null;
    return s;
  }
  const fresh = () => (shown = null);
  // Q86 (MELODY.edit) the octave or tempo changed: a guide playing this song carries on with it from where it is
  function settingsChanged(id) {
    if (shown && shown.id === id) fresh();
    if (P.on && P.id === id) resync();
  }
  // Q86 (MELODY.keep) the song has a new score: the guide playing the old one stops, and its place starts again
  function replaced(id) {
    if (P.on && P.id === id) stop();
    if (shown && shown.id === id) fresh();
    delete pos[id];
  }
  const here = () => U.view === 'trk' && !!U.songId && TRACK.view(U.songId) === 'notes'; // Q64 the hub's Notes view
  const lastTick = (s) => {
    const b = s.bars[s.bars.length - 1];
    return b ? b.tick + b.len : 0;
  };
  const tpsOf = (s) => ((TPB * (s.tempo || 100)) / 60) * speed();
  function barAt(s, t) {
    let i = 0;
    for (let k = 0; k < s.bars.length; k++) if (s.bars[k].tick <= t) i = k;
    return i;
  }
  const barNum = (b, i) => (b.n != null ? b.n : i + 1);
  // the loop in ticks, when on
  function loopOf(s) {
    const L = s && s.loop;
    if (!L || !L.on || !(L.to > L.from)) return null;
    return { a: L.from, b: Math.min(L.to, lastTick(s)) };
  }
  // flagged bars: the reader's own flags and the "to check" list's bars
  function flagged(s) {
    const set = new Set();
    s.bars.forEach((b, i) => {
      if (b.f && b.f.length) set.add(i);
    });
    const byN = new Map(s.bars.map((b, i) => [b.n, i]));
    MELODY.checks(s).forEach((c) => {
      if (c.n != null && byN.has(c.n)) set.add(byN.get(c.n));
    });
    return set;
  }

  /* ----- the guide ----- */
  function nowTick() {
    const ac = PAT.guide.ctx();
    if (P.on && P.tog) return togTick0(ac);
    if (!P.on || !ac || !P.seg.length) return pos[P.id] || 0;
    const t = ac.currentTime;
    let sg = P.seg[0];
    for (const x of P.seg) if (x.time <= t) sg = x;
    if (t < sg.time) return sg.tick;
    return sg.tick + (t - sg.time) * P.tps;
  }
  function sched() {
    const ac = PAT.guide.ctx(),
      s = P.s;
    if (!P.on || !ac || !s) return stop();
    if (P.endAt != null) {
      if (ac.currentTime >= P.endAt + 0.15) {
        P.done = true; // the song's end: the playhead goes back to the start
        stop();
      }
      return;
    }
    const L = loopOf(s),
      end = lastTick(s),
      notes = P.notes;
    let guard = 0;
    while (P.cur.time < ac.currentTime + AHEAD && guard++ < 200) {
      const stopAt = L ? L.b : end,
        to = Math.min(stopAt, P.cur.tick + P.tps * CHUNK);
      const join = P.join;
      P.join = false;
      notes.forEach((n) => {
        const held = join && n.tick < P.cur.tick && (Math.min(n.tick + n.len, stopAt) - P.cur.tick) / P.tps >= REST_MIN;
        if ((n.tick < P.cur.tick && !held) || n.tick >= to) return;
        const from = held ? P.cur.tick : n.tick,
          at = P.cur.time + (from - P.cur.tick) / P.tps,
          d = ((Math.min(n.tick + n.len, stopAt) - from) / P.tps) * 0.96;
        if (at >= ac.currentTime - 0.01) PAT.guide.note(n.midi, at, Math.max(0.06, d), P.bus, 1);
      });
      P.cur.time += (to - P.cur.tick) / P.tps;
      P.cur.tick = to;
      if (to >= stopAt) {
        if (L) {
          P.cur.tick = L.a;
          P.join = true;
          P.seg.push({ tick: L.a, time: P.cur.time });
          if (P.seg.length > 6) P.seg.splice(0, P.seg.length - 6);
        } else {
          P.endAt = P.cur.time;
          break;
        }
      }
    }
  }
  // start the guide from tick t (in a tap)
  function play(t) {
    const s = score();
    if (!s) return;
    // Q71 a lined-up song: the guide with the track under it, the track leading the time
    if (LINEUP.ready(U.songId)) return together(U.songId, t != null ? t : pos[U.songId] || 0);
    if (rec) return toast('Finish the take first');
    const ac = PAT.guide.audio();
    if (!ac) return toast('Sound isn’t available on this device');
    stop(false, true);
    const id = U.songId;
    fwHeld = false;
    NOW.start('melody', id, () => stop(true));
    const L = loopOf(s),
      end = lastTick(s);
    let from = t != null ? t : pos[id] || 0;
    if (L && (from < L.a || from >= L.b)) from = L.a;
    if (from >= end) from = 0;
    P.id = id;
    P.on = true;
    P.s = s;
    P.notes = MELODY.line(s);
    P.tps = tpsOf(s);
    P.bus = bus();
    P.endAt = null;
    const at = ac.currentTime + 0.06;
    P.cur = { tick: from, time: at };
    P.join = true;
    P.seg = [{ tick: from, time: at }];
    sched();
    P.timer = setInterval(sched, EVERY);
    frame();
    paintDock();
    fwUpdate(); // Q64 the guide's window
  }
  // from somewhere else while playing (a jump, a new speed, a loop change): what was scheduled fades and it carries on
  function resync(t) {
    const ac = PAT.guide.ctx(),
      s = score(P.id);
    if (!P.on || !ac || !s) return;
    if (P.tog) return togResync(t, s);
    const from = t != null ? t : nowTick();
    P.s = s;
    P.notes = MELODY.line(s);
    PAT.guide.fade(P.bus, 0.02);
    P.bus = bus();
    P.tps = tpsOf(s);
    P.endAt = null;
    const at = ac.currentTime + 0.04,
      L = loopOf(s);
    let f = from;
    if (L && (f < L.a || f >= L.b)) f = L.a;
    P.cur = { tick: f, time: at };
    P.join = true;
    P.seg = [{ tick: f, time: at }];
    sched();
  }
  // byNow: another sound started (NOW already moved on); quiet: about to start again
  function stop(byNow, quiet) {
    if (!P.on) return;
    const t = nowTick(),
      s = score(P.id),
      T = P.tog;
    if (T) {
      // Q71 together: the track stops with it (one sound, never one alone)
      clearTimeout(T.wrapT);
      P.tog = null;
      if (TRACK.following() === T.id) TRACK.alongPause();
      if (TRACK.el() && TRACK.el().ended) P.done = true;
    }
    clearInterval(P.timer);
    cancelAnimationFrame(P.raf);
    P.timer = 0;
    P.raf = 0;
    P.on = false;
    if (s) {
      const L = loopOf(s);
      pos[P.id] = P.done ? 0 : L && t >= L.b ? L.a : Math.min(t, lastTick(s));
    }
    P.done = false;
    PAT.guide.fade(P.bus, 0.06);
    P.bus = null;
    // Q66: paused from the window (fwHeld), it keeps its place in one sound at a time, so a new sound closes its window
    if (!byNow && !fwHeld) NOW.ended('melody', P.id);
    if (!quiet) {
      paintDock();
      paintHead();
      fwUpdate();
    }
  }
  // Q71 (H13, decision 2): locking the phone pauses both, and coming back shows them paused at the same bar (the
  // window stays, as when paused from it)
  document.addEventListener('visibilitychange', () => {
    if (!document.hidden) return;
    if (P.on && P.tog) fwHeld = true;
    stop();
  });

  /* ----- Q71 playing together (song hub phase 2a, B): the guide planned from the track's time -----
     The track leads (R4, Gemini 3A option 1): it plays through TRACK.along with the guide as its owner, and the guide
     reads its currentTime every TOG_EVERY ms through the map (MAP, lineup.js). A gap under TOG_JUMP is nudged out a
     part at a time; a gap of TOG_JUMP or more (a seek, a loop wrap, a stall) starts the plan again from the track's
     time. Nothing is planned until the track is really moving (G11), and only TOG_AHEAD ahead. While together only
     octave moves apply (H11): the score's key move is kept but paused. The loop is the one of the view you're in,
     in track seconds; at its end the track jumps and the guide waits for it to land, then plans again. */
  const TOG_EVERY = 25, // ms between checks
    TOG_JUMP = 0.08, // s of real time: a fresh plan
    TOG_PULL = 0.25, // the part of a smaller gap taken out at each check
    TOG_AHEAD = 0.18; // s planned ahead
  // the notes as sung under the track: octave moves only, each with its start and end in track seconds
  function togNotes(id, s) {
    const sh = s.shift || 0;
    return MELODY.line(s).map((n) => ({ tick: n.tick, len: n.len, midi: n.midi - sh, tt: MAP.toTrack(id, n.tick), te: MAP.toTrack(id, n.tick + n.len) }));
  }
  // the loop in force, in track seconds: Notes' loop on Notes, the track's on Waveform (E18: the view you're in)
  function liveLoop(id) {
    if (TRACK.view(id) === 'notes') {
      const L = loopOf(score(id));
      return L ? { start: MAP.toTrack(id, L.a), end: MAP.toTrack(id, L.b) } : null;
    }
    const sg = songById(id),
      l = sg && sg.loop;
    return l && l.on && l.end > l.start ? { start: l.start, end: l.end } : null;
  }
  // where the guide is, in ticks: the track's time as the guide's clock has it
  function togTick0(ac) {
    const T = P.tog;
    if (!T.started || !ac) return T.wait != null ? MAP.toTick(T.id, T.wait) : T.from;
    if (T.wait != null) return MAP.toTick(T.id, T.wait);
    return MAP.toTick(T.id, T.tt0 + (ac.currentTime - T.ac0) * T.rate);
  }
  // start both from tick `from` (in a tap). tryout: Hear it on the Line up sheet (the sheet's working map)
  function together(id, from, tryout) {
    const s = score(id);
    if (!s || !TRACK.has(id)) return;
    if (rec) return toast('Finish the take first');
    const ac = PAT.guide.audio();
    if (!ac) return toast('Sound isn’t available on this device');
    stop(false, true);
    fwHeld = false;
    NOW.start('melody', id, () => stop(true));
    const end = lastTick(s);
    if (from == null || from >= end || from < 0) from = 0;
    let t0 = Math.max(0, MAP.toTrack(id, from));
    const L = liveLoop(id);
    if (L && (t0 < L.start - 0.01 || t0 >= L.end - 0.01)) t0 = L.start;
    P.id = id;
    P.on = true;
    P.s = s;
    P.notes = MELODY.line(s);
    P.tps = tpsOf(s);
    P.bus = bus();
    P.endAt = null;
    P.cur = { tick: from, time: ac.currentTime };
    P.seg = [{ tick: from, time: ac.currentTime }];
    const T = (P.tog = {
      id,
      tryout: !!tryout,
      nt: togNotes(id, s),
      from: MAP.toTick(id, t0),
      started: false,
      first: null,
      wait: null,
      ac0: ac.currentTime,
      tt0: t0,
      rate: TRACK.rate(),
      next: 0,
      wrapT: 0,
      replans: 0,
      nudges: 0,
      log: [], // the last notes planned, for the tests: {tick, at}
    });
    TRACK.along(id, () => t0, false, () => P.tog === T && stop(), true).then((ok) => {
      if (!ok && P.tog === T) stop();
    });
    P.timer = setInterval(togCheck, TOG_EVERY);
    frame();
    paintDock();
    media();
    fwUpdate();
  }
  function togCheck() {
    const T = P.tog,
      ac = PAT.guide.ctx();
    if (!P.on || !T || !ac) return;
    const tt = TRACK.alongNow(T.id);
    if (tt == null) return; // not moving yet, or stalled: nothing is planned
    const rate = TRACK.rate();
    if (!T.started) {
      // G11: only once the track is really moving
      if (T.first == null) return void (T.first = tt);
      if (Math.abs(tt - T.first) < 1e-4) return;
      T.started = true;
      return replan(tt, rate);
    }
    if (T.wait != null) {
      // a jump or a loop wrap: wait for the track to land there
      if (Math.abs(tt - T.wait) < 0.3) {
        T.wait = null;
        replan(tt, rate);
      }
      return;
    }
    const L = liveLoop(T.id);
    if (L && tt >= L.end - 0.004) return wrap(L);
    const pred = T.tt0 + (ac.currentTime - T.ac0) * T.rate,
      gap = (tt - pred) / rate;
    if (Math.abs(rate - T.rate) > 1e-6 || Math.abs(gap) >= TOG_JUMP) return replan(tt, rate);
    T.tt0 = pred + (tt - pred) * TOG_PULL;
    T.ac0 = ac.currentTime;
    T.nudges++;
    plan();
    // the loop's end, as close as a timer gets (the track can't wrap on its own while the guide owns it)
    if (L && !T.wrapT) {
      const left = (L.end - tt) / rate;
      if (left > 0 && left < (TOG_EVERY * 2) / 1000)
        T.wrapT = setTimeout(() => {
          T.wrapT = 0;
          const L2 = P.tog === T && liveLoop(T.id);
          if (L2 && Math.abs(L2.end - L.end) < 1e-3 && T.wait == null) wrap(L2);
        }, Math.max(0, left * 1000 - 3));
    }
  }
  function replan(tt, rate) {
    const T = P.tog,
      ac = PAT.guide.ctx();
    if (!T || !ac) return;
    T.replans++;
    PAT.guide.fade(P.bus, 0.02);
    P.bus = bus();
    T.ac0 = ac.currentTime;
    T.tt0 = tt;
    T.rate = rate;
    T.next = T.nt.findIndex((n) => n.tt >= tt + 0.005);
    if (T.next < 0) T.next = T.nt.length;
    // Q86 a note already under way here sounds its rest. Only on a fresh plan: the nudges in togCheck never come here
    const L = liveLoop(T.id),
      h = T.nt.find((n) => n.tt < tt + 0.005 && (Math.min(n.te, L ? L.end : Infinity) - tt) / rate >= REST_MIN);
    if (h) {
      PAT.guide.note(h.midi, ac.currentTime + 0.01, ((Math.min(h.te, L ? L.end : Infinity) - tt) / rate) * 0.96, P.bus, 1);
    }
    plan();
  }
  function plan() {
    const T = P.tog,
      ac = PAT.guide.ctx();
    if (!T || !ac) return;
    const until = ac.currentTime + TOG_AHEAD,
      L = liveLoop(T.id);
    while (T.next < T.nt.length) {
      const n = T.nt[T.next],
        at = T.ac0 + (n.tt - T.tt0) / T.rate;
      if (L && n.tt >= L.end - 1e-3) break;
      if (at > until) break;
      T.next++;
      if ((L && n.tt < L.start - 1e-3) || at < ac.currentTime - 0.01) continue;
      const d = Math.max(0.06, ((Math.min(n.te, L ? L.end : Infinity) - n.tt) / T.rate) * 0.96);
      PAT.guide.note(n.midi, at, d, P.bus, 1);
      T.log.push({ tick: n.tick, at, rate: T.rate });
      if (T.log.length > 600) T.log.splice(0, 100);
    }
  }
  // the loop's end: the track jumps back (it can't wrap without a gap) and the guide waits for it to land
  function wrap(L) {
    const T = P.tog;
    if (!T) return;
    clearTimeout(T.wrapT);
    T.wrapT = 0;
    PAT.guide.fade(P.bus, 0.02);
    P.bus = bus();
    T.wait = L.start;
    T.wraps = (T.wraps || 0) + 1;
    TRACK.seek(L.start);
  }
  // a jump (t, in ticks), a new speed or a changed loop or score while together
  function togResync(t, s) {
    const T = P.tog;
    P.s = s;
    P.notes = MELODY.line(s);
    T.nt = togNotes(T.id, s);
    if (t != null) {
      let x = Math.max(0, MAP.toTrack(T.id, t));
      const L = liveLoop(T.id);
      if (L && (x < L.start || x >= L.end)) x = L.start;
      PAT.guide.fade(P.bus, 0.02);
      P.bus = bus();
      T.wait = x;
      TRACK.seek(x);
      return;
    }
    T.rate = -1; // the next check plans again
  }
  // the map changed (the Line up sheet, Done, Clear): the notes' track times are worked out again
  function mapChanged() {
    fresh();
    const T = P.tog;
    if (T) {
      const s = score(T.id);
      if (!s || (!T.tryout && !LINEUP.ready(T.id))) stop();
      else togResync(null, s);
    }
    TRACK.redraw();
    if (here()) rerender();
  }
  function levelChanged() {
    if (P.bus) PAT.guide.level(P.bus, LINEUP.gain());
  }
  // a place on Notes from elsewhere (the hub's switch on a lined-up song: one playhead)
  function place(id, tick) {
    if (P.on && P.id === id) return;
    const s = score(id);
    if (!s || !isFinite(tick)) return;
    pos[id] = Math.max(0, Math.min(tick, lastTick(s)));
  }
  // H30, G5 the lock screen and AirPods while together: pause stops both, a seek moves the track (the guide follows),
  // play starts both again. The track playing alone takes them back (its play event)
  function media() {
    if (!('mediaSession' in navigator) || !P.tog) return;
    const ms = navigator.mediaSession,
      on = (a, f) => {
        try {
          ms.setActionHandler(a, f);
        } catch (e) {}
      },
      id = P.id,
      seekTo = (t) => {
        if (!P.tog) return;
        PAT.guide.fade(P.bus, 0.02);
        P.bus = bus();
        P.tog.wait = Math.max(0, t);
        TRACK.seek(t);
      };
    on('play', () => {
      if (P.on || !LINEUP.ready(id)) return;
      FW.winAt = Date.now();
      together(id, pos[id] || 0);
    });
    on('pause', () => {
      if (!P.on) return;
      FW.winAt = Date.now();
      fwHeld = true;
      stop();
      fwUpdate();
    });
    on('seekbackward', (d) => seekTo(TRACK.now() - ((d && d.seekOffset) || 5)));
    on('seekforward', (d) => seekTo(TRACK.now() + ((d && d.seekOffset) || 5)));
    on('seekto', (d) => d && isFinite(d.seekTime) && seekTo(d.seekTime));
    const sg = songById(id);
    try {
      if (window.MediaMetadata) ms.metadata = new MediaMetadata({ title: sg ? songTitle(sg) : 'Song', artist: 'Track and guide', album: 'Vocal Sessions' });
    } catch (e) {}
  }

  /* ----- the playhead ----- */
  function frame() {
    cancelAnimationFrame(P.raf);
    if (!P.on) return;
    paintHead();
    if (FW.shown === 'melody') fwTick();
    P.raf = requestAnimationFrame(frame);
  }
  // the dots view's lines: [{a, b, el}] read once per redraw
  let lines = null;
  function readLines() {
    lines = [...document.querySelectorAll('#mpBody .mpln')].map((el) => ({ a: +el.dataset.a, b: +el.dataset.b, el }));
  }
  function paintHead() {
    const head = q('#mpHead'),
      s = here() && score();
    if (!head || !s) return;
    const t = P.on && P.id === U.songId ? nowTick() : pos[U.songId] || 0;
    const body = q('#mpBody');
    if (prefs().melView === 'sheet') {
      // the bar being sung, outlined on its line picture
      const bi = barAt(s, t),
        bar = s.bars[bi],
        box = bar && q('#mpBody .mpbar[data-v="' + bi + '"]');
      if (!box) return (head.style.opacity = '0');
      const img = box.parentNode,
        f = Math.max(0, Math.min(1, (t - bar.tick) / bar.len));
      head.style.opacity = '1';
      head.style.height = img.offsetHeight + 'px';
      head.style.transform = 'translate(' + (img.offsetLeft + box.offsetLeft + f * box.offsetWidth).toFixed(1) + 'px,' + img.offsetTop + 'px)';
      follow(img, bi);
      return;
    }
    if (!lines || !lines.length || !lines[0].el.isConnected) readLines();
    const i = lines.findIndex((l) => t >= l.a && t < l.b),
      L = lines[i < 0 ? (t >= (lines[lines.length - 1] || {}).b ? lines.length - 1 : 0) : i];
    if (!L || !body) return (head.style.opacity = '0');
    const svg = L.el.querySelector('svg'),
      vb = svg && svg.viewBox && svg.viewBox.baseVal;
    if (!vb || !vb.width) return;
    const k = svg.clientWidth / vb.width,
      f = Math.max(0, Math.min(1, (t - L.a) / (L.b - L.a))),
      x = (34 + f * (vb.width - 40)) * k; // PITCH.svg's left and right edges (L 34, R 6)
    head.style.opacity = '1';
    head.style.height = Math.round(svg.clientHeight - 24 * k) + 'px';
    head.style.transform = 'translate(' + (L.el.offsetLeft + x).toFixed(1) + 'px,' + (L.el.offsetTop + 8 * k).toFixed(1) + 'px)';
    follow(L.el, lines.indexOf(L));
  }
  // while playing, a line about to leave the screen is brought into view (once per line)
  function follow(el, n) {
    if (!P.on || n === lastLn) return;
    lastLn = n;
    const r = el.getBoundingClientRect(),
      top = 110,
      bottom = window.innerHeight - 130;
    if (r.top >= top && r.bottom <= bottom) return;
    const smooth = !document.documentElement.classList.contains('motion-reduced') && !document.documentElement.classList.contains('motion-off');
    window.scrollTo({ top: window.scrollY + r.top - top, behavior: smooth ? 'smooth' : 'auto' });
  }

  // Q64 a bar's top note: the highest sounding note in its bar (the first, if it's sung more than once)
  let topsOf = null; // {s, set}
  function isTop(s, i) {
    if (!topsOf || topsOf.s !== s) {
      const best = new Map();
      MELODY.drawn(s, 0, lastTick(s)).forEach((x) => {
        if (x.flag === 'fret' || x.flag === 'range' || x.flag === 'jump') return;
        const b = barAt(s, x.tick),
          o = best.get(b);
        if (!o || x.midi > o.midi) best.set(b, x);
      });
      topsOf = { s, set: new Set([...best.values()].map((x) => x.i)) };
    }
    return topsOf.set.has(i);
  }

  /* ----- drawing ----- */
  // one line of the dots view: bars a to b (indexes), as a PITCH.svg with the notes as dots
  function lineSVG(s, a, b, rg, flags, lanesFn) {
    const A = s.bars[a].tick,
      Bt = s.bars[b].tick + s.bars[b].len,
      beats = (Bt - A) / TPB,
      L = loopOf(s),
      notes = MELODY.drawn(s, A, Bt);
    // Q71 (E18) the track's loop, faintly, on a lined-up song
    const sg = songById(U.songId),
      TL = sg && sg.loop && sg.loop.end > sg.loop.start && LINEUP.ready(U.songId) ? [MAP.toTick(U.songId, sg.loop.start), MAP.toTick(U.songId, sg.loop.end)] : null;
    const under = (x, y, box) => {
      let g = '';
      if (TL && TL[1] > A && TL[0] < Bt) {
        const xa = x((Math.max(A, TL[0]) - A) / TPB),
          xb = x((Math.min(Bt, TL[1]) - A) / TPB);
        g += '<rect class="mptrkloop" x="' + xa.toFixed(1) + '" y="' + box.T + '" width="' + Math.max(1, xb - xa).toFixed(1) + '" height="' + (box.H - box.T - box.B) + '"><title>The track’s loop</title></rect>';
      }
      for (let i = a; i <= b; i++) {
        const bar = s.bars[i],
          x0 = x((bar.tick - A) / TPB),
          x1 = x((bar.tick + bar.len - A) / TPB);
        const inLoop = L && bar.tick >= L.a && bar.tick < L.b,
          picked = pick && pick.step === 2 && i === pick.a;
        g +=
          '<rect class="mpbarbg' + (flags.has(i) ? ' flag' : '') + (inLoop ? ' loop' : '') + (picked ? ' picked' : '') + '" data-a="mpBar" data-v="' + i +
          '" x="' + x0.toFixed(1) + '" y="' + box.T + '" width="' + Math.max(1, x1 - x0).toFixed(1) + '" height="' + (box.H - box.T - box.B) +
          '"><title>Bar ' + barNum(bar, i) + (flags.has(i) ? ', to check' : '') + '</title></rect>';
        g += '<line class="mpbl" x1="' + x0.toFixed(1) + '" x2="' + x0.toFixed(1) + '" y1="' + box.T + '" y2="' + (box.H - box.B) + '"/>';
      }
      const xe = x(beats).toFixed(1);
      g += '<line class="mpbl" x1="' + xe + '" x2="' + xe + '" y1="' + box.T + '" y2="' + (box.H - box.B) + '"/>';
      return g;
    };
    const over = (x, y, box) => {
      const h = Math.max(5, Math.min(10, (box.H - box.T - box.B) / (box.hi - box.lo) - 1));
      return notes
        .map((n) => {
          const x0 = x((Math.max(n.tick, A) - A) / TPB) + 0.8,
            x1 = x((Math.min(n.tick + n.len, Bt) - A) / TPB) - 0.8,
            yy = y(n.midi) - h / 2,
            muted = n.flag === 'fret' || n.flag === 'range' || n.flag === 'jump',
            w = Math.max(h, x1 - x0);
          return (
            '<g data-a="mpDot" data-v="' + n.i + '"><rect class="mphit" x="' + (x0 - 3).toFixed(1) + '" y="' + (yy - 7).toFixed(1) + '" width="' + (w + 6).toFixed(1) +
            '" height="' + (h + 14).toFixed(1) + '"/><rect class="mpn' + (muted ? ' muted' : '') + (n.flag === 'unsure' ? ' unsure' : '') + (!muted && isTop(s, n.i) ? ' top' : '') + '" x="' + x0.toFixed(1) +
            '" y="' + yy.toFixed(1) + '" width="' + w.toFixed(1) + '" height="' + h.toFixed(1) + '" rx="' + (h / 2).toFixed(1) + '"><title>' +
            PITCH.name(n.midi) + (muted ? ', silent: caught as a misread' : n.flag === 'unsure' ? ', unsure' : '') + '</title></rect></g>'
          );
        })
        .join('');
    };
    const axis = [];
    for (let i = a; i <= b; i++) axis.push({ t: (s.bars[i].tick - A) / TPB + 0.08, label: barNum(s.bars[i], i) });
    const names = (s.sections || []).filter((c) => c.bar >= a && c.bar <= b); // Q75 the print's section names, above the bars
    return PITCH.svg([], {
      w: wide() ? 640 : 340,
      h: wide() ? 200 : 150,
      lo: rg.lo,
      hi: rg.hi,
      dur: beats,
      axis,
      under,
      over,
      lanes: lanesFn,
      cls: 'mpsvg',
      label: 'Bars ' + barNum(s.bars[a], a) + ' to ' + barNum(s.bars[b], b) + names.map((c) => ', ' + c.name + ' from bar ' + barNum(s.bars[c.bar], c.bar)).join(''),
    });
  }
  // Q75 a line's section names, above its bars: [{x (% across), name}]. Notes › Dots places them by the bar's tick, Sheet
  // by its place on the print; a name that would run into the next is cut short
  function namesHTML(list) {
    if (!list.length) return '';
    return (
      '<div class="mpsecs">' +
      list.map((c, i) => '<span class="mpsec" style="left:' + c.x.toFixed(2) + '%;max-width:' + Math.max(0, (list[i + 1] ? list[i + 1].x : 100) - c.x).toFixed(2) + '%">' + esc(c.name) + '</span>').join('') +
      '</div>'
    );
  }
  function dotsView(s) {
    const rg0 = MELODY.range(s) || { lo: 57, hi: 69 },
      rg = { lo: Math.floor(rg0.lo) - 1, hi: Math.ceil(rg0.hi) + 1 };
    if (rg.hi - rg.lo < 12) {
      const c = Math.round((rg.hi + rg.lo) / 2);
      rg.lo = c - 6;
      rg.hi = c + 6;
    }
    const sg = songById(U.songId),
      k = sg && SONGKEY && SONGKEY.of(sg),
      lanesFn = k ? (lo, hi) => SONGKEY.lanes(k, lo, hi) : null,
      flags = flagged(s),
      n = perLine();
    let out = '';
    for (let a = 0; a < s.bars.length; a += n) {
      const b = Math.min(s.bars.length - 1, a + n - 1),
        A = s.bars[a].tick,
        Bt = s.bars[b].tick + s.bars[b].len;
      const W = wide() ? 640 : 340, // as lineSVG draws it: 34 left of the bars, 6 right
        names = (s.sections || []).filter((c) => c.bar >= a && c.bar <= b).map((c) => ({ name: c.name, x: ((34 + ((c.tick - A) / (Bt - A)) * (W - 40)) / W) * 100 }));
      out += namesHTML(names) + '<div class="mpln" data-a="' + A + '" data-b="' + Bt + '">' + lineSVG(s, a, b, rg, flags, lanesFn) + '</div>';
    }
    return '<div class="mpdots">' + out + '</div>';
  }
  // bar → the picture it's on: its own picture index (pi, since 3.60), or the nth picture holding notation and tab
  function pictureOf(bar) {
    if (bar.pi != null) return bar.pi;
    const both = sheet.lines.filter((l) => l.both);
    return both[bar.ln] ? both[bar.ln].i : -1;
  }
  function sheetView(s) {
    const id = U.songId;
    if (!MELODY.hasPrint(id))
      return '<div class="mpmsg"><p class="note">Print not on ' + thisDev() + '</p><p class="foot">The dots still play. Add the print again from the ⋯ menu’s Sheet music group to see its lines.</p></div>';
    if (sheet.id !== id || sheet.at !== MELODY.printAt(id) || sheet.state === 'none') cutFor(id);
    if (sheet.state === 'cutting') return '<div class="mpmsg"><p class="note">Getting the print ready…</p></div>';
    if (sheet.state === 'fail') return '<div class="mpmsg"><p class="note">The print couldn’t be opened</p><p class="foot">The dots still play.</p></div>';
    const flags = flagged(s),
      L = loopOf(s),
      byPic = new Map();
    s.bars.forEach((b, i) => {
      const pi = pictureOf(b);
      if (pi < 0) return;
      if (!byPic.has(pi)) byPic.set(pi, []);
      byPic.get(pi).push(i);
    });
    let out = '';
    [...byPic.keys()]
      .sort((u, v) => u - v)
      .forEach((pi) => {
        const ln = sheet.lines.find((l) => l.i === pi);
        if (!ln) return;
        const W = ln.W || ln.w * 2,
          ox = ln.ox || 0; // Q57 a drawn line (score PDF) maps its bars from PDF units; a cut picture from its pixels at full size
        out +=
          namesHTML((s.sections || []).filter((c) => byPic.get(pi).includes(c.bar)).map((c) => ({ name: c.name, x: Math.max(0, ((s.bars[c.bar].x0 - ox) / W) * 100) }))) +
          '<div class="mpimg" data-pi="' + pi + '" style="aspect-ratio:' + ln.w + ' / ' + ln.h + '"><img alt="" data-src="' + ln.url + '" draggable="false">' +
          byPic
            .get(pi)
            .map((i) => {
              const b = s.bars[i],
                inLoop = L && b.tick >= L.a && b.tick < L.b,
                picked = pick && pick.step === 2 && i === pick.a;
              return (
                '<button class="mpbar' + (flags.has(i) ? ' flag' : '') + (inLoop ? ' loop' : '') + (picked ? ' picked' : '') + '" data-a="mpBar" data-v="' + i +
                '" style="left:' + (((b.x0 - ox) / W) * 100).toFixed(2) + '%;width:' + (((b.x1 - b.x0) / W) * 100).toFixed(2) + '%" aria-label="Bar ' + barNum(b, i) +
                (flags.has(i) ? ', to check' : '') + '"></button>'
              );
            })
            .join('') +
          '</div>';
      });
    return '<div class="mpsheet">' + (out || '<div class="mpmsg"><p class="note">No lines of music found in the print</p></div>') + '</div>';
  }
  // the print's lines, cut again (decision 22): only the last song's are kept, as PNGs
  async function cutFor(id) {
    const at = MELODY.printAt(id);
    if (sheet.id === id && sheet.at === at && sheet.state !== 'none') return;
    sheet.urls.forEach((u) => URL.revokeObjectURL(u));
    const mine = (sheet = { id, at, state: 'cutting', lines: [], urls: [] }); // Q86 a newer print's cut takes over from this one
    // Q57 the view's width, read once it's drawn. Q64 (2a): only ever called with Notes › Sheet on screen, so #mpBody has
    // its real width; the width used is kept (sheet.w) so turning the phone draws again only when it changed
    let usedW = 0;
    const got = await MELODY.cut(id, () => (usedW = (q('#mpBody') || {}).clientWidth || 0));
    if (sheet !== mine) return;
    if (!got) {
      sheet.state = 'fail';
      return here() && U.songId === id && rerender();
    }
    const out = [];
    for (const l of got) {
      const url = l.url || (await pngOf(l)); // Q57 a score PDF's lines come drawn already
      out.push({ i: l.i, w: l.w, h: l.h, both: l.both, url, W: l.W, ox: l.ox });
      if (sheet !== mine) return url && URL.revokeObjectURL(url);
      if (url) sheet.urls.push(url);
      l.g = null; // let the grey pixels go (H47)
      await new Promise((r) => setTimeout(r, 0));
      if (sheet !== mine) return;
    }
    sheet.lines = out;
    sheet.state = 'ready';
    sheet.w = usedW;
    if (here() && U.songId === id && prefs().melView === 'sheet') rerender();
  }
  function pngOf(l) {
    return new Promise((res) => {
      try {
        const c = document.createElement('canvas');
        c.width = l.w;
        c.height = l.h;
        const cx = c.getContext('2d'),
          im = cx.createImageData(l.w, l.h),
          d = im.data;
        for (let i = 0, j = 0; i < l.g.length; i++, j += 4) {
          d[j] = d[j + 1] = d[j + 2] = l.g[i];
          d[j + 3] = 255;
        }
        cx.putImageData(im, 0, 0);
        c.toBlob((b) => {
          c.width = c.height = 0;
          res(b ? URL.createObjectURL(b) : '');
        }, 'image/png');
      } catch (e) {
        res('');
      }
    });
  }
  // H47: only the pictures near the screen are decoded; the rest let go of theirs
  function watchPictures() {
    if (seen) seen.disconnect();
    seen = null;
    const imgs = [...document.querySelectorAll('#mpBody .mpimg img[data-src]')];
    if (!imgs.length) return;
    if (!('IntersectionObserver' in window)) return imgs.forEach((im) => (im.src = im.dataset.src));
    seen = new IntersectionObserver(
      (es) =>
        es.forEach((e) => {
          const im = e.target;
          if (e.isIntersecting) {
            if (im.getAttribute('src') !== im.dataset.src) im.src = im.dataset.src;
          } else if (im.getAttribute('src')) im.removeAttribute('src');
        }),
      { rootMargin: '100% 0px' }
    );
    imgs.forEach((im) => seen.observe(im));
  }

  /* ----- the page ----- */
  // Q64 Notes with no sheet music: what it gives, and the door to add it (keyDoor: Practise in key from the song key,
  // when the song has neither a track nor sheet music)
  function emptyHTML(sg, keyDoor) {
    const note = sg && sg.ext && sg.ext.melody;
    return (
      '<div class="sgempty trkempty">' + NOTE + '<b>' + (note ? 'Sheet music not on ' + thisDev() : 'Add sheet music') + '</b>' +
      (rec
        ? 'Finish the take first.'
        : note
        ? 'Add the print again to read it.'
        : 'Add a PDF from Ultimate Guitar to get the song’s melody and key. You can play it as a guide, loop bars and slow it down.') +
      '<div style="margin-top:18px"><button class="cta ink" data-a="melAdd" data-k="' + sg.id + '"' + (rec ? ' aria-disabled="true"' : '') +
      ' style="max-width:260px;margin:0 auto">Add sheet music</button></div>' + (keyDoor || '') + '</div>'
    );
  }
  // Q64 the Notes view's part of the hub (TRACK.page draws the switch above it): row 2 is Dots · Sheet and Bars
  function page(keyDoor) {
    fresh();
    const sg = songById(U.songId),
      s = score();
    if (!s) {
      if (!MELODY.loaded()) return '<div class="mp"><div class="mpmsg"><p class="note">Loading…</p></div></div>';
      return sg ? emptyHTML(sg, keyDoor) : '';
    }
    const p = prefs(),
      L = s.loop,
      bars = s.bars.length ? barNum(s.bars[s.bars.length - 1], s.bars.length - 1) : 0;
    let strip = '';
    if (pick)
      strip =
        '<div class="mploop picking" role="status"><span>' + (pick.step === 1 ? 'Tap the first bar of the loop' : 'Now tap its last bar') +
        '</span><button class="mpchip" data-a="mpPickX">Cancel</button></div>';
    else if (L && L.to > L.from) {
      const a = barAt(s, L.from),
        b = barAt(s, L.to - 1);
      strip =
        '<div class="mploop' + (L.on ? ' on' : '') + '"><span>' + (L.on ? 'Looping' : 'Loop off') + ' · bars ' + barNum(s.bars[a], a) + (b !== a ? '–' + barNum(s.bars[b], b) : '') +
        '</span>' + (LINEUP.ready(U.songId) ? '<button class="mpchip" data-a="mpUseTrack">Use on the track</button>' : '') + '<button class="mpchip" data-a="mpPick">Change</button></div>';
    }
    // Q71 the line-up: lined up (and the track's loop in Waveform, when there is one), or what's in the way
    const lu = LINEUP.check(U.songId)
      ? '<p class="foot mplu red">The track changed length. Check the line-up in the ⋯ menu to play them together again.</p>'
      : LINEUP.ready(U.songId) && s.shift
      ? '<p class="foot mplu">Your key change is off while the track plays with the guide. Octave changes still work.</p>'
      : '';
    return (
      '<div class="mp">' +
      '<div class="mpctl"><div class="seg pk-seg mpview" role="group" aria-label="Notes view"><span class="pk-seg-ind" aria-hidden="true"></span>' +
      [['dots', 'Dots'], ['sheet', 'Sheet']]
        .map((x) => '<button data-a="mpView" data-v="' + x[0] + '" class="' + (p.melView === x[0] ? 'on' : '') + '" aria-pressed="' + (p.melView === x[0]) + '">' + x[1] + '</button>')
        .join('') +
      '</div>' +
      (p.melView === 'dots'
        ? '<div class="mpstep mpzoom" role="group" aria-label="Bars a line"><span class="lbl">Bars</span>' +
          '<button class="shbtn glass" data-a="mpZoom" data-v="-1" aria-label="Fewer bars a line"' + (perLine() <= 1 ? ' disabled' : '') + '>−</button>' +
          '<span class="mpval">' + perLine() + '</span>' +
          '<button class="shbtn glass" data-a="mpZoom" data-v="1" aria-label="More bars a line"' + (perLine() >= 8 ? ' disabled' : '') + '>+</button></div>'
        : '') +
      '</div>' +
      '<p class="foot mpsub">' + esc(['Sheet music', bars + ' bars', 'tempo ' + (s.tempo || 100)].concat(LINEUP.ready(U.songId) ? ['lined up with the track'] : []).join(' · ')) + '</p>' +
      lu +
      strip +
      '<div id="mpBody" class="mpbody ' + p.melView + '">' + (p.melView === 'sheet' ? sheetView(s) : dotsView(s)) + '<div id="mpHead" class="mphead" aria-hidden="true"></div></div>' +
      '</div>'
    );
  }
  const NOTE =
    '<svg class="i" viewBox="0 0 24 24"><path d="M9 18V6l10-2v12"/><circle cx="6.5" cy="18" r="2.5" fill="currentColor" stroke="none"/><circle cx="16.5" cy="16" r="2.5" fill="currentColor" stroke="none"/></svg>';
  const LOOPI =
    '<svg class="i" viewBox="0 0 24 24"><path d="M17 2l3 3-3 3M4 11V9a4 4 0 0 1 4-4h12M7 22l-3-3 3-3M20 13v2a4 4 0 0 1-4 4H4"/></svg>';
  // the transport, in the dock: the track player's (give me my note, play, loop)
  function dock() {
    if (!here() || U.sheet || !score()) return '';
    const on = P.on && P.id === U.songId,
      s = score(),
      lo = !!(s.loop && s.loop.on);
    return (
      '<div class="trktr glass mptr" role="group" aria-label="Sheet music guide"><button class="trkb" data-a="mpMy" aria-label="Give me my note">' + NOTE +
      '</button><button class="trkpp" id="mpPP" data-a="mpPP" data-on="' + on + '" aria-label="' + (on ? 'Pause' : 'Play') + '">' + (on ? ICON.pause : ICON.play) +
      '</button><button class="trkb trkloopb' + (lo ? ' on' : '') + '" id="mpLoopB" data-a="mpLoop" aria-pressed="' + lo + '" aria-label="Loop">' + LOOPI + '</button></div>'
    );
  }
  // the dock's buttons in place (no redraw, so the page doesn't jump)
  function paintDock() {
    const pp = q('#mpPP'),
      on = P.on && P.id === U.songId;
    if (pp) {
      pp.dataset.on = on;
      pp.setAttribute('aria-label', on ? 'Pause' : 'Play');
      pp.innerHTML = on ? ICON.pause : ICON.play;
    }
  }

  /* ----- doors ----- */
  // Q64 the hub's Notes view (TRACK.open lands there)
  function open(id) {
    if (!songById(id)) return;
    TRACK.open(id, { view: 'notes' });
  }
  // after every redraw: the playhead and the pictures are put back. Q64: the guide no longer stops when you leave the
  // hub (it floats in the window); it stops when its score goes, or when the hub switches to Waveform (track.js)
  function after() {
    if (P.on && !MELODY.has(P.id)) stop();
    if (!here()) {
      pick = null;
      if (seen) seen.disconnect();
      seen = null;
      return;
    }
    lines = null;
    lastLn = -1;
    if (prefs().melView === 'sheet') watchPictures();
    paintHead();
    if (!U.sheet) LINEUP.offer(U.songId); // Q71 offered once on a song with both
  }
  // Q64 2a: a score PDF's sheet view is drawn at #mpBody's width, read once it's on screen; turning the phone draws it
  // again only when that width changed
  window.addEventListener('resize', () => {
    if (!here() || prefs().melView !== 'sheet' || sheet.id !== U.songId || sheet.state !== 'ready' || !sheet.w) return;
    const b = q('#mpBody');
    if (!b || !b.clientWidth || Math.abs(b.clientWidth - sheet.w) < 3) return;
    sheet.urls.forEach((u) => URL.revokeObjectURL(u));
    sheet = { id: null, at: 0, state: 'none', lines: [], urls: [] };
    rerender();
  });

  /* ----- Q64 J, K and L on Notes (TRACK's keymap calls these) ----- */
  let back = null; // J: the playhead moving backward, sounding each note it passes ({raf, at, tick})
  const curTick = () => (P.on && P.id === U.songId ? nowTick() : pos[U.songId] || 0);
  function shuttle(dir, slow) {
    const s = score();
    if (!s) return;
    const was = shut;
    let r = slow ? TRACK.hubSpeed() / 2 : was && was.dir === dir && !was.slow ? fasterStop(was.rate) : TRACK.hubSpeed();
    if (!slow && was && was.slow) r = TRACK.hubSpeed();
    shut = { dir, rate: r, slow: !!slow };
    if (dir > 0) {
      backStop();
      if (P.on && P.id === U.songId) resync();
      else play(curTick());
      return;
    }
    const t = curTick();
    if (P.on) stop();
    pos[U.songId] = t;
    backGo();
  }
  const fasterStop = (r) => SPEEDS().find((x) => x > r + 1e-9) || r;
  function backGo() {
    const s = score();
    backStop();
    if (!s) return;
    const notes = MELODY.line(s),
      tps0 = (TPB * (s.tempo || 100)) / 60;
    back = { raf: 0, at: performance.now() };
    const f = (ts) => {
      if (!back || !shut || shut.dir > 0) return;
      const dt = Math.min(0.1, (ts - back.at) / 1000);
      back.at = ts;
      const from = pos[U.songId] || 0,
        to = Math.max(0, from - dt * tps0 * shut.rate);
      notes.forEach((n) => {
        if (n.tick < from && n.tick >= to) PAT.tone(n.midi);
      });
      pos[U.songId] = to;
      paintHead();
      if (to <= 0) return shuttleEnd(true);
      back.raf = requestAnimationFrame(f);
    };
    back.raf = requestAnimationFrame(f);
  }
  function backStop() {
    if (back) cancelAnimationFrame(back.raf);
    back = null;
  }
  // K: stop, back to your speed
  function shuttleEnd(halt) {
    backStop();
    const had = !!shut;
    shut = null;
    if (halt && P.on && P.id === U.songId) stop();
    else if (had && P.on) resync();
  }
  // K held, tap L or J: one note, sounded
  function step(dir) {
    const s = score();
    if (!s) return;
    shuttleEnd(true);
    const t = curTick(),
      ns = MELODY.line(s),
      n = dir > 0 ? ns.find((x) => x.tick > t + 1) : ns.filter((x) => x.tick < t - 1).pop();
    if (!n) return;
    pos[U.songId] = n.tick;
    PAT.tone(n.midi);
    paintHead();
  }
  // ← → a bar (Shift 4); ↑ ↓ a line of the dots view
  function bars(d) {
    const s = score();
    if (!s || !s.bars.length) return;
    const bi = Math.max(0, Math.min(s.bars.length - 1, barAt(s, curTick()) + d)),
      t = s.bars[bi].tick;
    if (P.on && P.id === U.songId) return resync(t);
    pos[U.songId] = t;
    paintHead();
  }
  const linesBy = (d) => bars(d * perLine());
  function toggle() {
    shuttleEnd(false);
    if (P.on && P.id === U.songId) stop();
    else play();
  }
  // I / O set the loop's first and last bar at the playhead; Option + I, O or X clear its start, end or all of it
  function inOut(cmd) {
    const s = score();
    if (!s || !s.bars.length) return;
    const L = s.loop && s.loop.to > s.loop.from ? s.loop : null,
      bi = barAt(s, curTick()),
      b = s.bars[bi],
      end = lastTick(s);
    let from = L ? L.from : 0,
      to = L ? L.to : end;
    if (cmd === 'in') from = b.tick;
    else if (cmd === 'out') to = b.tick + b.len;
    else if (cmd === 'clearIn') from = 0;
    else if (cmd === 'clearOut') to = end;
    else if (cmd === 'clear') {
      if (!L) return;
      return MELODY.edit(U.songId, { loop: null }).then(() => {
        fresh();
        if (P.on) resync();
        rerender();
        toast('Loop cleared');
      });
    }
    if (cmd === 'in' && to <= from) to = b.tick + b.len;
    if (cmd === 'out' && to <= from) from = b.tick;
    setLoop(from, to, cmd === 'in' || cmd === 'out' ? true : !!(L && L.on));
    setTimeout(rerender, 0);
  }

  /* ----- actions (data-a="mp…") ----- */
  function setLoop(from, to, on) {
    MELODY.edit(U.songId, { loop: { from, to, on } }).then(() => {
      fresh();
      if (P.on) resync();
    });
  }
  function myNote() {
    const s = score();
    if (!s) return;
    const L = loopOf(s);
    let t = P.on && P.id === U.songId ? nowTick() : pos[U.songId] || 0;
    if (L && (t < L.a || t >= L.b)) t = L.a;
    const n = MELODY.line(s, t).find((x) => x.tick + x.len > t);
    if (!n) return toast('No notes after here');
    if (P.on && P.id === U.songId) {
      // H15: while the guide plays, its own bus sounds the note; nothing else stops
      const ac = PAT.guide.ctx();
      if (ac && P.bus) PAT.guide.note(n.midi, ac.currentTime + 0.02, 1.1, P.bus, 1);
      return;
    }
    PAT.tone(n.midi);
  }
  Object.assign(SG_ACT, {
    mpPP: () => {
      if (P.on && P.id === U.songId) stop();
      else play();
    },
    mpMy: () => myNote(),
    mpLoop: () => {
      const s = score();
      if (!s) return;
      const L = s.loop;
      if (L && L.to > L.from) return setLoop(L.from, L.to, !L.on);
      // no loop yet: the bars of the line the playhead is on
      const t = P.on && P.id === U.songId ? nowTick() : pos[U.songId] || 0,
        n = perLine(),
        bi = barAt(s, t),
        a = Math.floor(bi / n) * n,
        b = Math.min(s.bars.length - 1, a + n - 1);
      setLoop(s.bars[a].tick, s.bars[b].tick + s.bars[b].len, true);
    },
    // Q71 (E18) the Notes loop onto the track, through the map
    mpUseTrack: () => {
      const s = score(),
        L = s && s.loop,
        id = U.songId;
      if (!L || !(L.to > L.from) || !LINEUP.ready(id)) return;
      if (TRACK.loopTo(id, MAP.toTrack(id, L.from), MAP.toTrack(id, Math.min(L.to, lastTick(s))))) {
        rerender();
        toast('The track loops these bars too');
      }
    },
    mpPick: () => {
      pick = { step: 1 };
      rerender();
    },
    mpPickX: () => {
      pick = null;
      rerender();
    },
    mpBar: (el, v) => {
      const s = score(),
        i = +v;
      if (!s || !s.bars[i]) return;
      if (pick) {
        if (pick.step === 1) {
          pick = { step: 2, a: i };
          return rerender();
        }
        const a = Math.min(pick.a, i),
          b = Math.max(pick.a, i);
        pick = null;
        return setLoop(s.bars[a].tick, s.bars[b].tick + s.bars[b].len, true);
      }
      const t = s.bars[i].tick;
      if (P.on && P.id === U.songId) return resync(t);
      pos[U.songId] = t;
      play(t);
    },
    mpDot: (el, v) => {
      const s = score(),
        n = s && s.notes[+v];
      if (!n) return;
      if (n.flag === 'fret' || n.flag === 'range' || n.flag === 'jump') return toast('The app probably misread this note, so it stays silent', 4000, 'long');
      if (P.on && P.id === U.songId) return resync(n.tick);
      pos[U.songId] = n.tick;
      const m = n.midi + 12 * (s.octave || 0) + (s.shift || 0);
      PAT.tone(m);
      paintHead();
      // Q64 a bar's top note: Practise in key (VS-097) from there, in the song's key
      if (isTop(s, +v)) {
        const sg = songById(U.songId),
          bi = barAt(s, n.tick);
        toastBtn(PITCH.name(m) + ' tops bar ' + barNum(s.bars[bi], bi), 'Practise in key', () => SONGKEY.practiseFrom(sg, m), 4500);
      }
    },
    mpView: (el, v) => {
      if (v !== 'dots' && v !== 'sheet') return;
      segPick(el);
      prefs().melView = v;
      saveSGP();
      rerender();
    },
    mpZoom: (el, v) => {
      const p = prefs();
      p.melBars = Math.max(1, Math.min(8, perLine() + (+v || 0)));
      saveSGP();
      rerender();
    },
  });

  // Q64 the hub's speed changed (the slider, an old pref moved): the guide carries on at it
  function speedChanged() {
    if (P.on && !shut) resync();
  }

  /* ----- Q64 the guide's floating window (window.js): "Playing the guide", play and pause only. It shows while the
     guide plays away from its hub, and when paused from the window; pausing it in the hub closes it, as the track's. */
  let fwHeld = false; // paused from the window (or the lock screen): it stays
  const fwKind = {
    id: 'melody',
    active: () => !!P.id && MELODY.has(P.id) && !!songById(P.id) && (P.on || fwHeld),
    own: () => U.view === 'trk' && U.songId === P.id,
    info() {
      const sg = songById(P.id),
        s = score(P.id),
        t = P.on ? nowTick() : pos[P.id] || 0,
        bi = s ? barAt(s, t) : 0;
      return {
        k: sg ? songTitle(sg) : 'Sheet music',
        song: sg ? sg.id : '',
        t: s && s.bars[bi] ? 'Bar ' + barNum(s.bars[bi], bi) : '',
        p: s ? Math.min(1, t / Math.max(1, lastTick(s))) : 0,
        on: P.on,
        open: 'Back to the sheet music',
        label: 'Playing the guide, ' + (sg ? songTitle(sg) : 'sheet music'),
      };
    },
    toggle() {
      const id = P.id;
      if (P.on) {
        fwHeld = true;
        stop();
      } else if (id) {
        const was = U.songId;
        U.songId = id; // play() reads the song on screen; the window plays its own
        play();
        U.songId = was;
      }
      fwUpdate();
    },
    close() {
      fwHeld = false;
      stop();
    },
    open() {
      const id = P.id;
      if (!id) return;
      TRACK.setView(id, 'notes');
      fwGo(() => {
        U.tab = 'songs';
        U.view = 'trk';
        U.songId = id;
        U.sheet = null;
        U.sd = {};
      }, 0);
    },
  };
  {
    const i = FW_KINDS.findIndex((k) => k.id === 'track');
    FW_KINDS.splice(i < 0 ? FW_KINDS.length : i + 1, 0, fwKind);
  }

  return {
    page,
    dock,
    open,
    after,
    play,
    stop,
    // Q64 the hub
    toggle,
    shuttle,
    shuttleEnd,
    slowEnd: () => shut && shut.slow && shuttleEnd(true),
    slowing: () => !!(shut && shut.slow),
    step,
    bars,
    lines: linesBy,
    inOut,
    speedChanged,
    // Q71 playing together
    together,
    mapChanged,
    settingsChanged, // Q86
    replaced, // Q86
    levelChanged,
    place,
    togLog: () => (P.tog ? P.tog.log.map((x) => Object.assign({}, x)) : []),
    topNotes: (id) => {
      const s = score(id);
      return s ? s.notes.map((n, i) => i).filter((i) => isTop(s, i)) : [];
    },
    // for the tests
    state: () => ({
      on: P.on,
      id: P.id,
      tick: Math.round(nowTick()),
      pos: Object.assign({}, pos),
      speed: speed(),
      tps: P.tps,
      view: prefs().melView,
      bars: perLine(),
      pick: pick ? Object.assign({}, pick) : null,
      sheet: { id: sheet.id, state: sheet.state, lines: sheet.lines.length },
      kind: NOW.kind ? NOW.kind() : null,
      together: !!P.tog, // Q71
      tryout: !!(P.tog && P.tog.tryout),
      started: !!(P.tog && P.tog.started),
      replans: P.tog ? P.tog.replans : 0,
      wraps: P.tog ? P.tog.wraps || 0 : 0,
      waiting: !!(P.tog && P.tog.wait != null),
    }),
  };
})();
MELODY.play = MELPLAY;
