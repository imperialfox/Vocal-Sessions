/* Ribbon 1.0 · THE reference for the ribbon and the sound wave in Vocal Sessions (Ivan, 21 Dec 2026).
   Everything about how they look, how big they are, where they go and how they move is set in the four lists below.
   Change it here and every place follows. Screens never hold a ribbon number, colour or drawing of their own: they write
     <voice-ribbon place="songIcon" of="a song's id"></voice-ribbon>
   and say once, with RIBBON.connect(), where the data comes from.
   After a change, run make.py beside this file: it rebuilds the rules page, the rules document's tables and the redesign prototype. */
const RIBBON = (() => {
  const VERSION = '1.0';

  /* ===== 1. LOOK: colours. --c is the field of colour behind, --v that song's deep colour, --bg the page ===== */
  const LOOK = {
    face: '#fff',         // the ribbon itself, on any field of colour
    bandMix: 0.52,        // the darker band inside: this much of the field's colour mixed into the face
    waveOnPage: 'var(--v)', waveOnPageRest: 'color-mix(in srgb, var(--c) 62%, var(--bg))',     // sound wave on the page: played, and still to play
    waveOnColour: '#fff', waveOnColourRest: 'rgba(255,255,255,.62)',                           // sound wave on a field of colour
    waveOnColourPlayed: 'var(--ink, #0d1a33)',                                                 // its played part on a take's own page
  };

  /* ===== 2. RULES: sizes, in points, and shares ===== */
  const RULES = {
    box: { minW: 44, minH: 28, maxW: 760, maxH: 240 }, // smaller: draw no ribbon. wider: the tails run on
    fieldPad: 0.18,       // empty share above and below when it sits on its own field of colour (from the app icon)
    width: 0.27,          // widest part, as a share of the drawn height …
    widthMin: 5, widthMax: 34, // … kept between these
    rest: 0.05, restMin: 2, restMax: 6, // thinnest part: tails, silence, slopes
    swingMin: 0.16,       // the smallest wave that isn't silence, as a share of full height
    band: 0.46,           // the darker band's share of the width, along the lower edge (0: no band)
    lean: 0.25,           // how far a turn may lean from even spacing towards its real moment
    turns: { S: 4, M: 6, least: 3, most: 14, gap: 26 }, // small picture, picture, strip: a strip gets one turn per 26 pt at most
    small: 72, strip: 1.6,  // small: up to 72 pt wide. strip: more than 1.6 times as wide as it's tall. anything else is a picture
    tune: { beats: 16, octave: 12, floor: 0.45 }, // a song: the stretch round its top note; an octave or more fills the height
    voice: { silence: 0.08, secondsPerTurn: 2 },  // a song drawn from its first take: under 8% of the loudest moment is silence
    week: { full: 45, small: 0.22 },              // minutes that fill the height; one minute still shows
    take: { step: 5, least: 9, most: 152, lower: 0.86, silence: 0.08, thin: 3, peak: 0.4, ends: 0.3 }, // the sound wave: a point every 5 pt, lower half 86% of the upper, 3 pt thick in silence; each point 60% average, 40% loudest
    live: { seconds: 6 },                         // a recording shows this much, newest on the right
  };

  /* ===== 3. PLACES: every place one is used. height 'fill' takes the height of the tile it's in ===== */
  const PLACES = {
    songIcon:  { name: 'Song icon', draws: 'song', height: 'fill' },
    songCard:  { name: 'Song card on Today, Songs and in a session', draws: 'song', height: 128 },
    songPage:  { name: 'Top of a song’s page', draws: 'song', height: 112 },
    songHit:   { name: 'Best match in Search', draws: 'song', height: 96 },
    songMini:  { name: 'Floating player', draws: 'song', height: 64 },
    week:      { name: 'Your week on Today', draws: 'week', height: 176 },
    launch:    { name: 'Launch screen', draws: 'icon', height: 240 },
    take:      { name: 'A take in a list', draws: 'take', height: 64, on: 'page' },
    takePage:  { name: 'A take’s own page', draws: 'take', height: 120, on: 'played' },
    takeIcon:  { name: 'Choose audio, in New song', draws: 'take', height: 64, on: 'colour' },
    recording: { name: 'While you record', draws: 'live', height: 96, on: 'colour' },
  };

  /* ===== 4. MOVES: the Parts kit's own springs, by name ===== */
  const MOVES = { spring: 'gentle', stagger: 0.03, length: 1.6 }; // each turn starts 0.03 s after the one before

  /* ----- nothing below is a setting ----- */
  // the app icon's own turns, measured from it: the launch screen
  const ICON = [[135, 122], [265, -190], [435, 330], [632, -333], [795, 155], [915, -102]].map(([x, s]) => ({ x: x / 1024, s: s / 333 }));
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), R = RULES;
  const sizeOf = (w, h) => (w <= R.small ? 'S' : w / h > R.strip ? 'L' : 'M');
  const maxTurns = (w, h) => { const k = sizeOf(w, h); return k === 'L' ? clamp(Math.floor(Math.min(w, R.box.maxW) / R.turns.gap), R.turns.M, R.turns.most) : R.turns[k]; };

  // only the turns: neighbours that alternate high, low, high; the smallest wiggles go first until n are left
  function toTurns(p, n) {
    let a = [];
    p.forEach((q) => { const l = a[a.length - 1]; if (l && l.v === q.v) return; if (a.length > 1 && (l.v - a[a.length - 2].v) * (q.v - l.v) > 0) a.pop(); a.push({ x: q.x, v: q.v }); });
    while (a.length > n && a.length > 2) {
      let k = 0, best = Infinity;
      for (let i = 0; i < a.length - 1; i++) { const d = Math.abs(a[i + 1].v - a[i].v); if (d < best) { best = d; k = i; } }
      if (k === 0) a.shift(); else if (k === a.length - 2) a.pop();
      else if (a.length - 2 >= n) a.splice(k, 2);
      else { if (Math.abs(a[1].v - a[0].v) < Math.abs(a[a.length - 1].v - a[a.length - 2].v)) a.shift(); else a.pop(); }
    }
    return a;
  }
  /* ----- what each kind of data becomes: turns [{x: 0..1, s: -1..1}] ----- */
  // a song: notes [{tick, len, midi}] → the stretch round its longest top note
  function tune(notes, w, h) {
    if (!notes || notes.length < 2) return [];
    const T = R.tune, hi = Math.max(...notes.map((n) => n.midi)), tops = notes.filter((n) => n.midi === hi), top = tops.reduce((a, b) => (b.len > a.len ? b : a));
    const half = T.beats * 240, last = notes[notes.length - 1], end = last.tick + last.len;
    const from = clamp(top.tick - half, notes[0].tick, Math.max(notes[0].tick, end - half * 2)), to = from + half * 2;
    const win = notes.filter((n) => n.tick + n.len > from && n.tick < to), lo = Math.min(...win.map((n) => n.midi)), range = hi - lo;
    if (!range) return [];
    const all = toTurns(win.map((n) => ({ x: (n.tick + n.len / 2 - from) / (half * 2), v: n.midi })), maxTurns(w, h)), full = clamp(range / T.octave, T.floor, 1);
    const out = all.map((p) => ({ x: p.x, s: ((p.v - lo) / range * 2 - 1) * full, top: p.v === hi }));
    // the tails sit at the middle, so an end point the line only passes through on its way isn't a turn
    const passes = (a, b) => a && b && a.s * (b.s - a.s) > 0;
    while (passes(out[0], out[1])) out.shift();
    while (passes(out[out.length - 1], out[out.length - 2])) out.pop();
    return out;
  }
  // a voice: loudness 0..1 at an even rate, and its seconds. Up and down take turns; only the distance from the middle counts
  function voice(peaks, secs, w, h) {
    if (!peaks || !peaks.length) return [];
    const V = R.voice, n = clamp(Math.round((secs || 0) / V.secondsPerTurn), R.turns.least, maxTurns(w, h)), a = [];
    for (let i = 0; i < n; i++) { const f = Math.floor(i * peaks.length / n), t = Math.max(f + 1, Math.floor((i + 1) * peaks.length / n)); let s = 0; for (let j = f; j < t; j++) s += peaks[j] || 0; a.push(s / (t - f)); }
    const top = Math.max(...a); if (!(top > 0)) return a.map((_, i) => ({ x: (i + .5) / n, s: 0 }));
    const loud = Math.max(...peaks); let up = 1;
    return a.map((v, i) => { const q = v / top; if (v / loud < V.silence) return { x: (i + .5) / n, s: 0 }; const s = up * Math.max(R.swingMin, q); up = -up; return { x: (i + .5) / n, s }; });
  }
  // a week: minutes for seven days → seven crests from a line at the bottom
  function week(mins) { return mins.map((m, i) => ({ x: (i + .5) / 7, s: m > 0 ? R.week.small + (1 - R.week.small) * Math.min(1, m / R.week.full) : 0 })); }

  /* ----- drawing ----- */
  const ease = (u) => u * u * (3 - 2 * u); // level at every turn, so the line never swings past the data
  function through(P) { return (x) => { if (x <= P[0][0]) return P[0][1]; for (let i = 1; i < P.length; i++) if (x <= P[i][0]) { const a = P[i - 1], b = P[i]; return a[1] + (b[1] - a[1]) * ease((x - a[0]) / (b[0] - a[0])); } return P[P.length - 1][1]; }; }
  function geometry(o) {
    const { w, h } = o, rise = o.stance === 'rise', grow = o.grow == null ? 1 : o.grow, field = o.field !== false;
    const dh = field ? h * (1 - 2 * R.fieldPad) : h - 4, wMax = clamp(R.width * dh, R.widthMin, R.widthMax), wRest = clamp(R.rest * dh, R.restMin, R.restMax);
    const body = Math.min(w, R.box.maxW), x0 = (w - body) / 2, A = (rise ? dh : dh / 2) - wRest / 2, mid = rise ? h - (h - dh) / 2 - wRest / 2 : h / 2;
    let t = (o.turns || []).filter(Boolean); const n = t.length, gap = body / (rise ? 7 : n + 1);
    t = t.map((p, i) => { const even = rise ? p.x : (i + 1) / (n + 1), lo = t[0].x, hi = t[n - 1].x, real = hi > lo ? (1 + (p.x - lo) / (hi - lo) * (n - 1)) / (n + 1) : even;
      return { x: x0 + body * (rise ? even : even + clamp(real - even, -R.lean / (n + 1), R.lean / (n + 1))), s: p.s * (typeof grow === 'function' ? grow(i) : grow) }; });
    for (let i = 1; i < n; i++) if (t[i].x - t[i - 1].x < gap * .7) t[i].x = t[i - 1].x + gap * .7;
    const over = n ? t[n - 1].x - (x0 + body - gap * .55) : 0; if (over > 0) t.forEach((p) => (p.x -= over * (p.x - x0) / (t[n - 1].x - x0)));
    // the outer edge goes through the data; the inner edge is the same wave, smaller, so it's widest at a turn
    const E = [], M = [], pt = (x, e, m) => { E.push([x, mid - e * A]); M.push([x, mid - m * A]); }, side = gap * (rise ? .5 : .8);
    pt((n ? t[0].x : x0 + body / 2) - side, 0, 0);
    t.forEach((p, i) => {
      const a = Math.abs(p.s), prev = t[i - 1], turnUp = rise || (i ? p.s > prev.s : n > 1 ? p.s > t[1].s : true);
      if (rise && prev && p.s && prev.s) { const d = Math.min(p.s, prev.s) * .34; pt((p.x + prev.x) / 2, d, d * .8); }
      const next = t[i + 1], step = Math.min(prev ? Math.abs(p.s - prev.s) : 9, next ? Math.abs(p.s - next.s) : 9, rise ? 9 : 2);
      const k = p.s === 0 ? 0 : Math.min((wRest + (wMax - wRest) * (rise ? a : Math.max(a, step / 2))) / A, rise ? a * .62 : step * .4);
      pt(p.x, p.s, p.s === 0 ? 0 : p.s + (turnUp ? -k : k));
    });
    pt((n ? t[n - 1].x : x0 + body / 2) + side, 0, 0);
    return { E: through(E), M: through(M), t, wMax, wRest, mid, A, gap, x0, body };
  }
  function svg(o) {
    const g = geometry(o), { w, h } = o, N = Math.max(72, Math.round(w * .8)), f = (v) => v.toFixed(1), bleed = o.edges !== 'round', a = bleed ? -6 : g.wRest, b = bleed ? w + 6 : w - g.wRest; const X = []; for (let i = 0; i <= N; i++) X.push(a + (b - a) * i / N);
    const poly = (p, q) => 'M' + X.map((x) => f(x) + ' ' + f(p(x))).join('L') + 'L' + X.slice().reverse().map((x) => f(x) + ' ' + f(q(x))).join('L') + 'Z';
    const face = poly(g.E, g.M), st = `stroke-width="${f(g.wRest)}" stroke-linejoin="round"`;
    // the band inside: the lower part of the ribbon all the way along, with the face's own edge left showing beneath it
    const bk = R.band, half = g.wRest / 2, off = (x) => Math.abs(g.E(x) - g.mid) / g.wRest, live = (x) => clamp(Math.max(off(x - g.gap * .2), off(x), off(x + g.gap * .2)), 0, 1), lo = (x) => Math.max(g.E(x), g.M(x)) + half * .15, hi = (x) => { const a = Math.min(g.E(x), g.M(x)) - half, b = Math.max(g.E(x), g.M(x)) + half; return Math.min(lo(x), b - (b - a) * bk * live(x)); };
    const band = bk ? `<path class="rb-band" d="${poly(hi, lo)}"/>` : '';
    return `<svg class="rib" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}" aria-hidden="true"><path class="rb-face" d="${face}" ${st}/>${band}${o.over ? o.over(g) : ''}</svg>`;
  }
  /* ----- a take or a recording: the outline of how loud the voice was, both sides of the middle ----- */
  function levels(peaks, n) {
    if (!peaks || !peaks.length) return Array(n).fill(0);
    const a = [], k = R.take.peak;
    for (let i = 0; i < n; i++) { const f = Math.floor(i * peaks.length / n), t = Math.max(f + 1, Math.floor((i + 1) * peaks.length / n)); let s = 0, m = 0; for (let j = f; j < t; j++) { s += peaks[j] || 0; if (peaks[j] > m) m = peaks[j]; } a.push((1 - k) * s / (t - f) + k * m); }
    const top = Math.max(...a); return a.map((v) => (top > 0 && v / top >= R.take.silence ? v / top : 0));
  }
  const points = (w) => clamp(Math.round(Math.min(w, R.box.maxW) / R.take.step), R.take.least, R.take.most);
  function take(o) { // o: { peaks | levels, w, h, grow }
    const { w, h } = o, T = R.take, body = Math.min(w, R.box.maxW), n = o.levels ? o.levels.length : points(body), L = o.levels || levels(o.peaks, n), g = o.grow == null ? 1 : o.grow;
    const half = (h - 2) / (1 + T.lower), mid = 1 + half, thin = T.thin / 2, x0 = (w - body) / 2, f = (v) => v.toFixed(1), up = [], dn = [];
    L.forEach((v, i) => { const q = (typeof g === 'function' ? g(i / (n - 1)) : g) * (!o.levels && (i === 0 || i === n - 1) ? T.ends : 1), e = clamp(thin + v * q * (half - thin), thin, half), x = x0 + body * i / (n - 1); up.push([x, mid - e]); dn.unshift([x, mid + Math.max(thin, e * T.lower)]); });
    const curve = (a) => a.map((p, i) => (i ? `Q${f(a[i - 1][0])} ${f(a[i - 1][1])} ${f((p[0] + a[i - 1][0]) / 2)} ${f((p[1] + a[i - 1][1]) / 2)}` : `${f(p[0])} ${f(p[1])}`)).join('') + `L${f(a[a.length - 1][0])} ${f(a[a.length - 1][1])}`;
    return `<svg class="rib" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}" aria-hidden="true"><path class="rb-voice" d="M${curve(up)}L${curve(dn)}Z"/></svg>`;
  }

  /* ----- the styles, all from LOOK and PLACES ----- */
  const css = () => `voice-ribbon{display:block;position:relative;width:100%}voice-ribbon svg{position:absolute;left:0;top:0}.rib{display:block;overflow:visible}
.rb-face{fill:var(--rb-face,${LOOK.face});stroke:var(--rb-face,${LOOK.face})}.rb-band{fill:color-mix(in srgb,var(--c) ${LOOK.bandMix * 100}%,var(--rb-face,${LOOK.face}))}
.rb-page{--rb-on:${LOOK.waveOnPage};--rb-off:${LOOK.waveOnPageRest}}.rb-colour{--rb-on:${LOOK.waveOnColour};--rb-off:${LOOK.waveOnColourRest}}.rb-played{--rb-on:${LOOK.waveOnColourPlayed};--rb-off:${LOOK.waveOnColourRest}}
.rb-voice{fill:var(--rb-on)}.rb-off .rb-voice{fill:var(--rb-off)}.rb-now{position:absolute;inset:0;clip-path:inset(-8px calc(100% - var(--p,0%)) -8px -8px)}.rb-pic{position:relative}
${Object.entries(PLACES).map(([k, p]) => `voice-ribbon[place=${k}]{height:${p.height === 'fill' ? '100%' : p.height + 'px'}}`).join('')}`;

  /* ----- one picture: the place, its data, its real size ----- */
  // data: { notes } or { peaks, secs } for a song, { mins } for a week, { peaks } for a take, { levels } while recording
  function turns(place, d, w, h) { const k = PLACES[place].draws; return k === 'icon' ? ICON : k === 'week' ? week(d.mins || []) : d.notes && d.notes.length ? tune(d.notes, w, h) : voice(d.peaks, d.secs, w, h); }
  function picture(place, d, w, h, o = {}) {
    const P = PLACES[place]; if (!P) throw new Error('No such place for a ribbon: ' + place);
    if (w < R.box.minW || h < R.box.minH) return '';
    d = d || {}; if (P.draws !== 'take' && P.draws !== 'live') return svg({ turns: turns(place, d, w, h), w, h, stance: P.draws === 'week' ? 'rise' : '', ...o });
    const s = take({ peaks: d.peaks, levels: d.levels, w, h, ...o });
    return P.draws === 'live' ? `<div class="rb-pic rb-${P.on}">${s}</div>` : `<div class="rb-pic rb-${P.on}" style="width:${w}px;height:${h}px"><div class="rb-off">${s}</div><div class="rb-now">${s}</div></div>`;
  }

  /* ----- movement ----- */
  const C = { song: () => ({}), take: () => ({}), week: () => [], calm: () => matchMedia('(prefers-reduced-motion: reduce)').matches, speed: () => 1 };
  function rise(t) { const s = Parts.motion.springs()[MOVES.spring], wn = 2 * Math.PI * s.f, wd = wn * Math.sqrt(1 - s.z * s.z); return t <= 0 ? 0 : 1 - Math.exp(-s.z * wn * t) * (Math.cos(wd * t) + s.z * wn / wd * Math.sin(wd * t)); }
  // calls draw(i => how grown turn i is) until it has settled, then draw() once; returns a way to stop it
  function grow(draw) { if (C.calm()) { draw(); return () => {}; } let id; const t0 = performance.now(), k = C.speed() || 1, step = (n) => { const t = (n - t0) / 1000 / k; if (t >= MOVES.length) { draw(); return; } draw((i) => rise(t - i * MOVES.stagger)); id = requestAnimationFrame(step); }; id = requestAnimationFrame(step); draw(() => 0); return () => cancelAnimationFrame(id); }
  // a recording: heard(seconds) gives the loudness 0..1 at a moment; box() gives the element and its size, or nothing once it's gone
  function record(heard, box) {
    let live = [], last = 0, id;
    const step = (n) => { const b = box(); if (!b) return; const { el, w, h } = b, k = points(w), every = R.live.seconds * 1000 / k;
      if (w >= R.box.minW) {
        if (live.length !== k + 3) { live = Array.from({ length: k + 3 }, (_, i) => heard((n - (k + 2 - i) * every) / 1000)); last = n; }
        if (n - last > 2000) last = n; while (n - last > every) { last += every; live.push(heard(last / 1000)); live.shift(); }
        const gap = w / k, W = w + 2 * gap; el.innerHTML = `<div style="width:${W}px;transform:translateX(${-gap * (n - last) / every}px)">${picture('recording', { levels: live }, W, h)}</div>`;
      }
      if (!C.calm() || w < R.box.minW) id = requestAnimationFrame(step); };
    id = requestAnimationFrame(step); return () => cancelAnimationFrame(id);
  }

  /* ----- the element screens use ----- */
  // RIBBON.connect({ song: id => ({ notes, peaks, secs }), take: id => ({ peaks }), week: () => minutes, calm, speed })
  function connect(o) { Object.assign(C, o); }
  if (typeof HTMLElement !== 'undefined') {
    const style = document.createElement('style'); style.id = 'ribbon-css'; style.textContent = css(); document.head.prepend(style);
    let queue = new Set(); // sizes are all read before anything is drawn, so a long list of songs lays out once
    const later = (el) => { if (!queue.size) queueMicrotask(() => { const q = [...queue].map((e) => [e, e.clientWidth, e.clientHeight]); queue = new Set(); q.forEach(([e, w, h]) => e.isConnected && e.draw(w, h)); }); queue.add(el); };
    const sizes = new ResizeObserver((a) => a.forEach((x) => x.target.fits() || later(x.target)));
    customElements.define('voice-ribbon', class extends HTMLElement {
      connectedCallback() { this.setAttribute('aria-hidden', 'true'); sizes.observe(this); later(this); }
      disconnectedCallback() { sizes.unobserve(this); if (this.stop) this.stop(); }
      fits() { return this.w === this.clientWidth && this.h === this.clientHeight; }
      data() { const k = PLACES[this.getAttribute('place')].draws, id = this.getAttribute('of'); return k === 'week' ? { mins: C.week() } : k === 'song' ? C.song(id) : k === 'take' ? C.take(id) : {}; }
      draw(w = this.clientWidth, h = this.clientHeight, o) { this.w = w; this.h = h; if (PLACES[this.getAttribute('place')].draws !== 'live') this.innerHTML = w ? picture(this.getAttribute('place'), this.data(), w, h, o) : ''; }
      // grow in from flat, or for a week from other minutes
      grow(from) { if (this.stop) this.stop(); const to = from && C.week(); this.stop = grow((g) => { if (!g || !from) return this.draw(undefined, undefined, { grow: g }); this.innerHTML = picture(this.getAttribute('place'), { mins: to.map((v, i) => Math.max(0, from[i] + (v - from[i]) * g(i))) }, this.clientWidth, this.clientHeight); }); }
      listen(heard) { if (this.stop) this.stop(); this.stop = record(heard, () => this.isConnected && { el: this, w: this.clientWidth, h: this.clientHeight }); }
    });
  }
  return { VERSION, LOOK, RULES, PLACES, MOVES, ICON, connect, css, picture, turns, grow, record, points, levels, take, sizeOf, tune, voice, week, geometry, svg };
})();
if (typeof module !== 'undefined') module.exports = RIBBON;
