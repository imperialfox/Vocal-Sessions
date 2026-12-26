/* ===== Lining up the sheet with the track (Q71, song hub phase 2a) =====
   A song with both a track and sheet music can be lined up once, then played together on one playhead
   (MAINTAINING › The song player › Playing together, The anchors).
   - The anchors are score.anchors (melody.js, already in every score and backup): [{tick, t, dur, size}], a sheet tick
     to the track's seconds, with the length and size of the track they were set on. cleanMelody() drops bad ones.
   - MAP: ticks to the sheet's own seconds through every tempo mark of the print (score.tempos, scaled to your tempo),
     then through the anchors. One anchor shifts; two or more stretch, piece by piece. Outside the outer anchors it
     carries on at the nearest stretch's rate, held between 0.9 and 1.1. MAP.toTrack(id, tick) and MAP.toTick(id, t).
   - LINEUP: VS-116 · Line up with the track (U.sheet 'luSheet'): the first sung note, then a late bar, by tap (Now),
     drag and ear-nudge (Hear it plays track and guide together from 2 bars before); Add another up to LU_MAX; Done
     saves; Clear line-up (⋯) with Undo. A track replaced with a different length marks Check line-up, and playing
     together stays off until Done is pressed again. Prints with repeats can't be lined up bar for bar. */
const LU_MAX = 8; // anchors in this build (decision 6)
const LU_CHECK = 0.5; // s: a replaced track this much longer or shorter needs its line-up checked (decision 9)
const LU_RATE = [0.9, 1.1]; // outside the outer anchors: the nearest stretch's rate, held inside this
const LU_NUDGE = [-50, -10, 10, 50]; // ms

const MAP = (() => {
  const TPB = () => MELODY.TPB;
  const cache = new Map(); // id → {s, A, m}
  // the print's tempo marks as [{tick, bpm}] from tick 0, scaled so the first is your tempo (the ⋯'s Tempo)
  function marks(s) {
    const base = s.tempo || 100,
      tm = (Array.isArray(s.tempos) ? s.tempos : []).filter((x) => x && x.tick >= 0 && x.bpm > 0).sort((a, b) => a.tick - b.tick);
    if (!tm.length) return [{ tick: 0, bpm: base, sec: 0 }];
    const k = base / tm[0].bpm,
      out = [];
    tm.forEach((x, i) => {
      const tick = i ? x.tick : 0;
      if (out.length && tick <= out[out.length - 1].tick) out[out.length - 1].bpm = x.bpm * k;
      else out.push({ tick, bpm: x.bpm * k });
    });
    let sec = 0;
    out.forEach((x, i) => {
      if (i) sec += (x.tick - out[i - 1].tick) / ((TPB() * out[i - 1].bpm) / 60);
      x.sec = sec;
    });
    return out;
  }
  // a tick to the sheet's own seconds, and back
  function secOf(m, tick) {
    let x = m[0];
    for (const y of m) if (y.tick <= tick) x = y;
    return x.sec + (tick - x.tick) / ((TPB() * x.bpm) / 60);
  }
  function tickOf(m, sec) {
    let x = m[0];
    for (const y of m) if (y.sec <= sec) x = y;
    return x.tick + (sec - x.sec) * ((TPB() * x.bpm) / 60);
  }
  // the anchors that can be used: finite, from 0, ticks and times both rising (the load check does the same)
  function clean(list) {
    const out = [];
    (Array.isArray(list) ? list : [])
      .filter((a) => a && isFinite(a.tick) && isFinite(a.t) && a.tick >= 0 && a.t >= 0)
      .sort((a, b) => a.tick - b.tick)
      .forEach((a) => {
        const p = out[out.length - 1];
        if (p && (a.tick <= p.tick || a.t <= p.t)) return;
        out.push(a);
      });
    return out;
  }
  // the map for a score and a list of anchors: {m, P: [[sec, t]], k: [rate per piece]}
  function build(s, anchors) {
    const m = marks(s),
      A = clean(anchors),
      P = A.map((a) => [secOf(m, a.tick), a.t]),
      k = [];
    for (let i = 0; i < P.length - 1; i++) k.push((P[i + 1][1] - P[i][1]) / Math.max(1e-6, P[i + 1][0] - P[i][0]));
    const held = (r) => Math.max(LU_RATE[0], Math.min(LU_RATE[1], r));
    return { m, P, k, lo: P.length > 1 ? held(k[0]) : 1, hi: P.length > 1 ? held(k[k.length - 1]) : 1, n: A.length };
  }
  function fwd(M, sec) {
    const P = M.P;
    if (!P.length) return sec;
    if (sec <= P[0][0]) return P[0][1] + (sec - P[0][0]) * M.lo;
    const Z = P[P.length - 1];
    if (sec >= Z[0]) return Z[1] + (sec - Z[0]) * M.hi;
    for (let i = 0; i < P.length - 1; i++) if (sec <= P[i + 1][0]) return P[i][1] + (sec - P[i][0]) * M.k[i];
    return sec;
  }
  function back(M, t) {
    const P = M.P;
    if (!P.length) return t;
    if (t <= P[0][1]) return P[0][0] + (t - P[0][1]) / M.lo;
    const Z = P[P.length - 1];
    if (t >= Z[1]) return Z[0] + (t - Z[1]) / M.hi;
    for (let i = 0; i < P.length - 1; i++) if (t <= P[i + 1][1]) return P[i][0] + (t - P[i][1]) / M.k[i];
    return t;
  }
  // the map in use for a song: the Line up sheet's working anchors while it's open (try), else the saved ones
  let trying = null; // {id, anchors}
  function of(id) {
    const s = MELODY.raw(id);
    if (!s) return null;
    if (trying && trying.id === id) return build(s, trying.anchors);
    const c = cache.get(id);
    if (c && c.s === s) return c.M;
    const M = build(s, s.anchors);
    cache.set(id, { s, M });
    return M;
  }
  const toTrack = (id, tick) => {
    const M = of(id);
    return M ? fwd(M, secOf(M.m, tick)) : 0;
  };
  const toTick = (id, t) => {
    const M = of(id);
    return M ? tickOf(M.m, back(M, t)) : 0;
  };
  // the bars in track time: [{i, n, t}] (the bar lane on the waveform)
  function bars(id) {
    const s = MELODY.raw(id);
    if (!s || !of(id) || !of(id).n) return [];
    return s.bars.map((b, i) => ({ i, n: b.n != null ? b.n : i + 1, t: toTrack(id, b.tick) }));
  }
  // what the drawing caches key on: the anchors and every tempo (G8)
  function key(id) {
    const s = MELODY.raw(id);
    return s ? JSON.stringify([s.anchors, s.tempos || null, s.tempo, s.bars.length, s.sections || 0, trying && trying.id === id ? trying.anchors : 0]) : '';
  }
  return {
    toTrack,
    toTick,
    bars,
    key,
    clean,
    count: (id) => {
      const M = of(id);
      return M ? M.n : 0;
    },
    secs: (id, tick) => {
      const s = MELODY.raw(id);
      return s ? secOf(marks(s), tick) : 0;
    },
    try: (id, anchors) => (trying = id ? { id, anchors: anchors || [] } : null),
    trying: () => !!trying,
  };
})();

const LINEUP = (() => {
  const q = (sel) => document.querySelector(sel);
  const raw = (id) => MELODY.raw(id);
  const fmtT = (t) => {
    const s = Math.max(0, t);
    return Math.floor(s / 60) + ':' + (s % 60).toFixed(2).padStart(5, '0');
  };
  const barNum = (s, i) => (s.bars[i] && s.bars[i].n != null ? s.bars[i].n : i + 1);
  function barAt(s, t) {
    let i = 0;
    for (let k = 0; k < s.bars.length; k++) if (s.bars[k].tick <= t) i = k;
    return i;
  }
  /* ----- the state of a song's line-up ----- */
  const can = (id) => !!raw(id) && TRACK.has(id); // both, on this device
  const repeats = (id) => {
    const s = raw(id);
    return !!(s && (s.repeats || s.bars.some((b) => (b.f || []).includes('repeat'))));
  };
  const count = (id) => (raw(id) ? MAP.clean(raw(id).anchors).length : 0);
  // the track was replaced by one of a different length: kept, but marked until Done (decision 9)
  function check(id) {
    const s = raw(id),
      m = TRACK.meta(id),
      A = s ? MAP.clean(s.anchors) : [];
    if (!A.length || !m) return false;
    const d = A.find((a) => +a.dur > 0);
    return !!d && Math.abs(m.dur - d.dur) > LU_CHECK;
  }
  // playing together: lined up, the track here, no repeats, nothing to check
  const ready = (id) => !!id && can(id) && count(id) > 0 && !repeats(id) && !check(id);

  /* ----- the guide's level (decision 8): Off · Quiet · Full, on this device ----- */
  const LEVELS = [['off', 'Off', 0], ['quiet', 'Quiet', 0.35], ['full', 'Full', 1]];
  function level() {
    const p = sgp();
    if (!LEVELS.some((x) => x[0] === p.guideLevel)) p.guideLevel = 'full';
    return p.guideLevel;
  }
  const gain = () => LEVELS.find((x) => x[0] === level())[2];
  function setLevel(v) {
    if (!LEVELS.some((x) => x[0] === v)) return;
    sgp().guideLevel = v;
    saveSGP();
    MELPLAY.levelChanged();
  }
  const levelHTML = (cls) =>
    '<div class="seg pk-seg wide lulevel' + (cls ? ' ' + cls : '') + '" role="group" aria-label="Guide level"><span class="pk-seg-ind" aria-hidden="true"></span>' +
    LEVELS.map((x) => '<button data-a="luLevel" data-v="' + x[0] + '" class="' + (level() === x[0] ? 'on' : '') + '" aria-pressed="' + (level() === x[0]) + '">' + x[1] + '</button>').join('') +
    '</div>';

  /* ----- the ⋯'s rows (VS-066 › Sheet music): Line up, Clear line-up, the guide's level ----- */
  function menuRows(id) {
    if (!raw(id)) return '';
    let h = '<div class="hdr">Guide</div>' + levelHTML() + '<p class="foot">How loud the piano guide plays, here and under the track.</p>';
    if (!TRACK.has(id)) return h;
    const n = count(id);
    h += '<div class="hdr">Line up</div><div class="grp">';
    if (repeats(id))
      h += '<div class="row" aria-disabled="true"><span class="lbl">Line up with the track<small>This print has repeats, so its bars can’t be lined up with the track one for one</small></span></div>';
    else
      h +=
        '<button class="row" data-a="luOpen" data-k="' + id + '"><span class="lbl' + (check(id) ? ' red' : '') + '">' + (check(id) ? 'Check line-up' : 'Line up with the track') +
        '<small>' + (check(id) ? 'The track changed length. Check the points, then tap Done' : n ? 'Lined up · ' + n + ' point' + (n > 1 ? 's' : '') + ' · plays together' : 'Play the sheet music and the track together') +
        '</small></span>' + chev + '</button>';
    if (n) h += '<button class="row" data-a="luClear" data-k="' + id + '"><span class="lbl red">Clear line-up</span></button>';
    return h + '</div>';
  }

  /* ----- VS-116 · Line up with the track ----- */
  // the working copy while the sheet is open: {id, list: [{tick, t, bar}], at (the point being set), playing}
  let W = null;
  // the first sung note: the first note that sounds (H20, not bar 1)
  function firstNote(s) {
    const ns = MELODY.line(s);
    return ns.length ? ns[0].tick : s.bars.length ? s.bars[0].tick : 0;
  }
  // a late bar (H31): about 80% of the way in, where a phrase starts after a rest when one is near
  function lateBar(s) {
    const n = s.bars.length;
    if (n < 2) return 0;
    const mid = Math.min(n - 1, Math.round(n * 0.8)),
      ns = MELODY.line(s),
      starts = (i) => {
        const b = s.bars[i],
          first = ns.find((x) => x.tick >= b.tick && x.tick < b.tick + b.len),
          before = ns.filter((x) => x.tick < b.tick).pop();
        return first && first.tick === b.tick && (!before || before.tick + before.len <= b.tick - MELODY.TPB / 2);
      };
    for (let d = 0; d <= 4; d++) for (const i of [mid - d, mid + d]) if (i > 0 && i < n && starts(i)) return i;
    return mid;
  }
  // a time for a tick from the points set so far (or the sheet's own seconds)
  function guess(id, tick, list) {
    MAP.try(id, list);
    const t = MAP.toTrack(id, tick);
    MAP.try(id, W ? W.list : null);
    return Math.max(0, t);
  }
  function open(id) {
    const s = raw(id);
    if (!s || !TRACK.has(id) || repeats(id)) return;
    const saved = MAP.clean(s.anchors).map((a) => ({ tick: a.tick, t: a.t }));
    W = { id, list: saved, at: 0, playing: false };
    if (!W.list.length) {
      const tk = firstNote(s);
      W.list = [{ tick: tk, t: guess(id, tk, []) }];
    }
    MAP.try(id, W.list);
    TRACK.ensure(id);
    U.sheet = 'luSheet';
    U.sd = { k: id };
    rerender();
  }
  const cur = () => W && W.list[W.at];
  function stepText(s) {
    const a = cur();
    if (!a) return '';
    const bi = barAt(s, a.tick),
      first = W.at === 0 && a.tick === firstNote(s),
      n = MELODY.line(s).find((x) => x.tick === a.tick);
    return first
      ? 'The first sung note · bar ' + barNum(s, bi) + (n ? ', ' + PITCH.name(n.midi) : '')
      : 'Tap when bar ' + barNum(s, bi) + ' starts';
  }
  function sheet() {
    const s = W && raw(W.id);
    if (!s) return '';
    const a = cur(),
      n = W.list.length,
      body =
        '<p class="note luhelp">Play the track and tap <b>Now</b> when you hear this. You can also drag the waveform until the marker is on it. Tap <b>Hear it</b> to check, then nudge it into place.</p>' +
        '<div class="lustep" id="luStep" role="status">' + esc(stepText(s)) + '</div>' +
        '<div class="lupoints" role="group" aria-label="Points">' +
        W.list.map((x, i) => '<button class="cvpill' + (i === W.at ? ' on' : '') + '" data-a="luPoint" data-v="' + i + '" aria-pressed="' + (i === W.at) + '">Bar ' + barNum(s, barAt(s, x.tick)) + '</button>').join('') +
        '</div>' +
        '<div class="lubar" role="group" aria-label="Bar"><button class="shbtn glass" data-a="luBar" data-v="-1" aria-label="Earlier bar"' + (W.at === 0 && a.tick === firstNote(s) ? ' disabled' : '') + '>‹</button>' +
        '<span class="lut" id="luT">' + fmtT(a.t) + '</span><button class="shbtn glass" data-a="luBar" data-v="1" aria-label="Later bar">›</button></div>' +
        '<div class="lustrip" id="luStrip" data-own-gesture role="slider" tabindex="0" aria-label="Where this point is on the track" aria-valuetext="' + fmtT(a.t) + '"><canvas id="luC" aria-hidden="true"></canvas></div>' +
        '<div class="lunudge" role="group" aria-label="Move this point, in milliseconds"><span class="lunl">ms</span>' +
        LU_NUDGE.map((v) => '<button class="cvpill" data-a="luNudge" data-v="' + v + '" aria-label="' + (v > 0 ? 'Later by ' : 'Earlier by ') + Math.abs(v) + ' milliseconds">' + (v > 0 ? '+' : '−') + Math.abs(v) + '</button>').join('') +
        '</div>' +
        '<div class="luplay"><button class="cta ink" data-a="luPlay" id="luPlay">' + (W.playing ? 'Pause' : 'Play the track') + '</button>' +
        '<button class="cta" data-a="luNow" id="luNow">Now</button></div>' +
        '<div class="luplay"><button class="ghost" data-a="luHear" id="luHear">Hear it</button>' +
        (n < LU_MAX ? '<button class="ghost" data-a="luAdd">' + (n < 2 ? 'Next: a late bar' : 'Add another') + '</button>' : '') + '</div>' +
        (n < 2 ? '<p class="foot">A studio track needs two points, one early and one late. Add more for a live recording.</p>' : '') +
        (n > 1 ? '<button class="ghost red" data-a="luDrop">Remove this point</button>' : '') +
        '<button class="cta" data-a="luDone">Done</button>';
    return sheetWrap('Line up with the track', '<div class="lu">' + body + '</div>', 'Line up with the track');
  }
  // the strip: the track's waveform around this point, the point in the middle, the playhead in red
  const SPAN = 6; // s across the strip
  function draw() {
    const c = q('#luC'),
      a = cur();
    if (!c || !a || !W) return;
    const r = c.getBoundingClientRect(),
      dpr = window.devicePixelRatio || 1,
      w = Math.max(1, Math.round(r.width)),
      h = Math.max(1, Math.round(r.height));
    if (c.width !== w * dpr) c.width = w * dpr;
    if (c.height !== h * dpr) c.height = h * dpr;
    const g = c.getContext('2d');
    g.setTransform(dpr, 0, 0, dpr, 0, 0);
    g.clearRect(0, 0, w, h);
    const cs = getComputedStyle(document.body),
      ink = cs.getPropertyValue('--trk-wave').trim() || '#a3a3a8',
      acc = cs.getPropertyValue('--trk-line').trim() || '#007aff',
      head = cs.getPropertyValue('--trk-playhead').trim() || '#ff3b30',
      pps = w / SPAN,
      t0 = a.t - SPAN / 2,
      P = TRACK.state().id === W.id ? TRACK.peaks() : null,
      rate = TRACK.peakRate();
    g.fillStyle = ink;
    if (P && rate)
      for (let x = 0; x < w; x += 3) {
        const i0 = Math.floor((t0 + x / pps) * rate),
          i1 = Math.floor((t0 + (x + 3) / pps) * rate);
        let m = 0;
        for (let i = Math.max(0, i0); i < Math.min(P.length, i1); i++) if (P[i] > m) m = P[i];
        const bh = Math.max(1, (m / 255) * (h / 2 - 4));
        g.fillRect(x, h / 2 - bh, 2, bh * 2);
      }
    g.fillStyle = acc;
    g.fillRect(w / 2 - 1, 0, 2, h);
    const tt = TRACK.state().id === W.id ? TRACK.now() : null;
    if (tt != null && tt >= t0 && tt <= t0 + SPAN) {
      g.fillStyle = head;
      g.fillRect((tt - t0) * pps - 1, 0, 2, h);
    }
  }
  let raf = 0;
  function frames() {
    cancelAnimationFrame(raf);
    const f = () => {
      raf = 0;
      if (!W || U.sheet !== 'luSheet') return;
      draw();
      const p = q('#luPlay'),
        on = TRACK.state().playing || MELPLAY.state().on;
      if (W.playing !== on) {
        W.playing = on;
        if (p) p.textContent = on ? 'Pause' : 'Play the track';
      }
      raf = requestAnimationFrame(f);
    };
    raf = requestAnimationFrame(f);
  }
  // a point's time changed: written in place, and the map the guide plays from follows it
  function setT(t) {
    const a = cur();
    if (!a) return;
    const prev = W.list[W.at - 1],
      next = W.list[W.at + 1],
      lo = prev ? prev.t + 0.05 : 0,
      hi = next ? next.t - 0.05 : Math.max(lo, (TRACK.meta(W.id) || { dur: 1e9 }).dur);
    a.t = Math.round(Math.max(lo, Math.min(hi, t)) * 1000) / 1000;
    MAP.try(W.id, W.list);
    const el = q('#luT');
    if (el) el.textContent = fmtT(a.t);
    const st = q('#luStrip');
    if (st) st.setAttribute('aria-valuetext', fmtT(a.t));
    draw();
    MELPLAY.mapChanged();
  }
  // Hear it: track and guide together from 2 bars before this point
  function hear() {
    const s = raw(W.id),
      a = cur();
    if (!s || !a) return;
    if (MELPLAY.state().on) return MELPLAY.stop();
    const bi = Math.max(0, barAt(s, a.tick) - 2);
    MELPLAY.together(W.id, s.bars[bi] ? s.bars[bi].tick : 0, true);
    frames();
  }
  function playTrack() {
    if (TRACK.state().playing || MELPLAY.state().on) {
      if (MELPLAY.state().on) MELPLAY.stop();
      TRACK.pause();
      return;
    }
    const a = cur();
    TRACK.ensure(W.id).then(() => {
      if (!W) return;
      TRACK.seek(Math.max(0, a.t - 3));
      TRACK.play();
      frames();
    });
  }
  // Now: the track's time, less the output's delay where Safari says what it is (a first guess only)
  function now() {
    if (!TRACK.state().playing || TRACK.state().id !== W.id) return toast('Play the track first, then tap Now when you hear it');
    const ac = PAT.guide.ctx(),
      lat = ac && isFinite(ac.outputLatency) ? ac.outputLatency : 0;
    setT(TRACK.now() - lat * (TRACK.el() ? TRACK.el().playbackRate : 1));
  }
  function moveBar(d) {
    const s = raw(W.id),
      a = cur();
    if (!s || !a) return;
    const bi = barAt(s, a.tick),
      ni = Math.max(0, Math.min(s.bars.length - 1, bi + d)),
      tick = s.bars[ni].tick,
      others = W.list.filter((x, i) => i !== W.at);
    if (others.some((x) => x.tick === tick)) return toast('That bar already has a point');
    const rest = others.slice();
    a.tick = tick;
    a.t = guess(W.id, tick, rest);
    W.list.sort((x, y) => x.tick - y.tick);
    W.at = W.list.indexOf(a);
    // still in order in time too: a point that would cross its neighbour takes the guess between them
    MAP.try(W.id, W.list);
    rerender();
  }
  function add() {
    const s = raw(W.id);
    if (!s || W.list.length >= LU_MAX) return;
    let tick;
    if (W.list.length === 1) tick = s.bars[lateBar(s)].tick;
    else {
      // between the two points furthest apart
      let best = 0;
      for (let i = 0; i < W.list.length - 1; i++) if (W.list[i + 1].tick - W.list[i].tick > W.list[best + 1].tick - W.list[best].tick) best = i;
      const mid = (W.list[best].tick + W.list[best + 1].tick) / 2;
      tick = s.bars[barAt(s, mid)].tick;
    }
    if (W.list.some((x) => x.tick === tick)) {
      const free = s.bars.find((b) => b.tick > W.list[W.list.length - 1].tick);
      if (!free) return toast('No bar left to add a point to');
      tick = free.tick;
    }
    const a = { tick, t: guess(W.id, tick, W.list) };
    W.list.push(a);
    W.list.sort((x, y) => x.tick - y.tick);
    W.at = W.list.indexOf(a);
    MAP.try(W.id, W.list);
    rerender();
  }
  async function done() {
    const id = W.id,
      m = TRACK.meta(id) || {},
      list = MAP.clean(W.list.map((a) => ({ tick: a.tick, t: a.t, dur: Math.round((m.dur || 0) * 1000) / 1000, size: m.size || 0 })));
    if (!list.length) return toast('Those points are in the wrong order. Move one and try again.', 4000, 'long');
    if (list.length < W.list.length) toast('A point that crossed another was left out');
    close();
    await MELODY.edit(id, { anchors: list });
    MELPLAY.mapChanged();
    toast(list.length > 1 ? 'Lined up. Play now starts both together.' : 'Lined up with one point. Add a late bar for a better fit.', 4000, 'long');
  }
  // the sheet goes: the working map goes with it, and what it was playing stops
  function close() {
    if (!W) return;
    const was = W;
    W = null;
    MAP.try(null);
    cancelAnimationFrame(raf);
    if (MELPLAY.state().on && MELPLAY.state().id === was.id) MELPLAY.stop();
    if (TRACK.state().playing && TRACK.state().id === was.id && !MELPLAY.state().on) TRACK.pause();
    U.sheet = null;
    U.sd = {};
    rerender();
  }
  async function clear(id) {
    const s = raw(id);
    if (!s) return;
    const old = (s.anchors || []).map((a) => Object.assign({}, a));
    MELPLAY.stop();
    U.sheet = null;
    U.sd = {};
    await MELODY.edit(id, { anchors: [] });
    MELPLAY.mapChanged();
    toastBtn('Line-up cleared', 'Undo', () => MELODY.edit(id, { anchors: old }).then(() => MELPLAY.mapChanged()));
  }
  // after a redraw: the strip is drawn, and a sheet closed some other way (✕, the scrim) lets go of what it held
  function after() {
    if (W && U.sheet !== 'luSheet') {
      const id = W.id;
      W = null;
      MAP.try(null);
      cancelAnimationFrame(raf);
      if (MELPLAY.state().on && MELPLAY.state().id === id && MELPLAY.state().tryout) MELPLAY.stop();
      return;
    }
    if (W) {
      draw();
      frames();
    }
  }
  // the strip: drag the waveform to move the point (dragging left moves it later, as the track player's strip)
  let drag = null;
  document.addEventListener('pointerdown', (e) => {
    const st = e.target && e.target.closest && e.target.closest('#luStrip');
    if (!st || !W) return;
    const a = cur();
    drag = { x: e.clientX, t: a.t, w: st.getBoundingClientRect().width || 1 };
    try {
      st.setPointerCapture(e.pointerId);
    } catch (er) {}
    e.preventDefault();
  });
  document.addEventListener('pointermove', (e) => {
    if (!drag || !W) return;
    setT(drag.t - ((e.clientX - drag.x) / drag.w) * SPAN);
  });
  const up = () => (drag = null);
  document.addEventListener('pointerup', up);
  document.addEventListener('pointercancel', up);

  // offered once on Notes, for a song with both and no line-up (Blueprint A3)
  function offer(id) {
    if (!can(id) || count(id) || repeats(id)) return;
    const p = sgp();
    if (!p.luOffered || typeof p.luOffered !== 'object' || Array.isArray(p.luOffered)) p.luOffered = {};
    if (p.luOffered[id]) return;
    p.luOffered[id] = 1;
    const ks = Object.keys(p.luOffered);
    if (ks.length > 200) ks.slice(0, ks.length - 200).forEach((k) => delete p.luOffered[k]);
    saveSGP();
    setTimeout(() => toastBtn('This song has a track too. Line them up to play together', 'Line up', () => open(id), 6000), 400);
  }

  Object.assign(SG_ACT, {
    luOpen: (el, v, k) => open(k || U.songId),
    luClear: (el, v, k) => clear(k || U.songId),
    luLevel: (el, v) => {
      segPick(el);
      setLevel(v);
    },
    luPoint: (el, v) => {
      if (!W || !W.list[+v]) return;
      W.at = +v;
      rerender();
    },
    luBar: (el, v) => W && moveBar(+v),
    luNudge: (el, v) => W && setT(cur().t + (+v || 0) / 1000),
    luPlay: () => W && playTrack(),
    luNow: () => W && now(),
    luHear: () => W && hear(),
    luAdd: () => W && add(),
    luDrop: () => {
      if (!W || W.list.length < 2) return;
      W.list.splice(W.at, 1);
      W.at = Math.max(0, W.at - 1);
      MAP.try(W.id, W.list);
      MELPLAY.mapChanged();
      rerender();
    },
    luDone: () => W && done(),
  });

  return {
    can,
    ready,
    check,
    repeats,
    count,
    level,
    gain,
    setLevel,
    levelHTML,
    menuRows,
    open,
    sheet,
    after,
    offer,
    clear,
    // tests
    state: () =>
      W ? { id: W.id, at: W.at, list: W.list.map((a) => Object.assign({}, a)), playing: W.playing } : null,
    _setT: (t) => W && setT(t),
    firstNote: (id) => (raw(id) ? firstNote(raw(id)) : null),
    lateBar: (id) => (raw(id) ? lateBar(raw(id)) : null),
  };
})();
