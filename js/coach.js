/* Vocal Sessions · coach.js
   The coach video (3.16): Ivan adds his coach's video on the phone (Settings › Coach video). It stays on the device in
   IndexedDB, never in backups and never on the public site. One <video id="cv"> plays it everywhere: the player page,
   inside a session step, and the floating window. render() replaces #app with innerHTML, so the video never lives
   in #app for good: it's parked in a hidden holder on <body> before each redraw and moved into the new screen's
   .cv-slot afterwards (or into the floating window). Moving it within the same task doesn't pause it.
   Chapters: the video is exercises 1–12 of the course. Where each level starts comes from COACH_TIMES in content.js
   (Q25: measured frame by frame); an exercise given one time there has no levels. A jump lands just inside a level's
   first frame (COACH_IN), so nothing of the one before shows. A video whose length isn't within 10 s of COACH_END is
   treated as a plain video with no chapters.
   Plain script (not a module): files share one global scope and load in the order listed in index.html. */

/* ===== Chapters ===== */
// '1:04:30.25', '7:17.21', '1:04:30' or '7:15' in seconds (NaN if it isn't a time). Q25: the seconds can have a part
// after the point (hundredths), rounded to the hundredth so '7:17.21' is exactly 437.21
const coachSecs = (x) => {
  const p = String(x).trim().split(':');
  if (p.length < 2 || p.length > 3 || p.some((v, i) => !(i === p.length - 1 ? /^\d+(\.\d+)?$/ : /^\d+$/).test(v))) return NaN;
  return Math.round(p.reduce((a, v) => a * 60 + +v, 0) * 100) / 100;
};
// the chapters, numbered in the order they start: COACH_CH[n] is [start] or [Level 1, Level 2, Level 3] in seconds;
// COACH_MAP[id] is the exercise's number. Built from COACH_TIMES (content.js), skipping anything that doesn't parse.
const COACH_CH = {},
  COACH_MAP = {};
(() => {
  const rows = Object.keys(typeof COACH_TIMES === 'object' ? COACH_TIMES : {})
    .filter((id) => FOUND.concat(ROT).some((e) => e.id === id))
    .map((id) => {
      let t = (Array.isArray(COACH_TIMES[id]) ? COACH_TIMES[id] : [COACH_TIMES[id]]).map(coachSecs);
      // levels only when there are three times, all valid and in order
      if (!(t.length === 3 && t.every((v, i) => isFinite(v) && (!i || v > t[i - 1])))) t = [t[0]];
      return { id, t };
    })
    .filter((r) => isFinite(r.t[0]))
    .sort((a, b) => a.t[0] - b.t[0]);
  rows.forEach((r, i) => {
    COACH_CH[i + 1] = r.t;
    COACH_MAP[r.id] = i + 1;
  });
})();
const COACH_N = Object.keys(COACH_CH).length; // 12
const COACH_IDS = Object.keys(COACH_MAP).sort((a, b) => COACH_MAP[a] - COACH_MAP[b]);
const COACH_END = 4773, // 79:33, the length of the coach video Ivan keeps in Files
  COACH_SLACK = 10;
// Q25: a jump goes this far past a level's start, so it lands inside the level's first frame. A frame is 1/24 s
// (0.042 s) and the times are rounded to 0.01 s, so a start is at most 0.005 s either side of its frame
const COACH_IN = 0.01,
  COACH_EDGE = 0.005; // at() counts a time this close before a start as that level (seconds)
// short names for the floating window's slim bar
const COACH_SHORT = {
  slides: 'Slides',
  lip: 'Lip bubbling',
  upperlower: 'Upper to lower',
  straw: 'Straw',
  rung: 'On the rung',
  hinge: 'Squeaky hinge',
  half: 'Half squeaky',
  vertical: 'Vertical mouth',
  nasal: 'Nasal',
  flex: 'Flexibility',
  falsetto: 'Falsetto',
};
const COACH_SPEEDS = [0.75, 1, 1.25];
const COACH_PREF = 'vocalCoach'; // this device only, never backed up: {t, speed, loop}

const COACH = (() => {
  let meta = null; // {name, size, type, dur, chapters} once a video is added
  let url = null;
  let el = null; // the one <video id="cv">
  let hold = null; // where it waits when no screen shows it
  let busy = false; // adding a video
  let woke = false; // played since the app opened (so a paused video from last time doesn't pop up a window)
  let dismissed = false; // ✕ on the floating window, until the next play
  let cur = null; // the level being played, for Loop
  let lastEx = null; // the exercise the player page was drawn for
  let seekBy = 0; // a seek you made (not Loop), so Loop follows you to the new level
  let drag = null; // scrubbing
  let raf = 0;
  let savedAt = 0;
  // where the video was last on screen, for the floating window's tap: {view, y, back}
  let where = null;
  let prefs = { t: 0, speed: 1, loop: false };
  try {
    const p = JSON.parse(localStorage.getItem(COACH_PREF) || '{}');
    if (+p.t >= 0 && isFinite(+p.t)) prefs.t = +p.t;
    if (COACH_SPEEDS.includes(+p.speed)) prefs.speed = +p.speed;
    prefs.loop = p.loop === true;
  } catch (e) {}
  const savePrefs = () => {
    try {
      localStorage.setItem(COACH_PREF, JSON.stringify(prefs));
    } catch (e) {}
  };

  /* ----- stored on the device (its own database, apart from recordings and backups) ----- */
  // its own database through the shared helper (Q11, storage.js): name, version and store as before
  const CDB = IDB.define('vocalCoach', 1, { video: null });
  const ctx = (mode, fn) => CDB.tx('video', mode, fn);
  const okRec = (r) => r && r.blob instanceof Blob && r.blob.size > 0 && +r.dur > 0;
  const chaptersFor = (dur) => Math.abs(dur - COACH_END) <= COACH_SLACK;

  /* ----- the video element ----- */
  function video() {
    if (el) return el;
    hold = document.createElement('div');
    hold.id = 'cvHold';
    hold.setAttribute('aria-hidden', 'true');
    document.body.appendChild(hold);
    el = document.createElement('video');
    el.id = 'cv';
    el.setAttribute('playsinline', '');
    el.setAttribute('webkit-playsinline', '');
    el.preload = 'metadata';
    el.disablePictureInPicture = true;
    el.setAttribute('aria-label', 'Coach video');
    pitch();
    el.addEventListener('play', () => {
      woke = true;
      // 3.17: after ✕, only a play you asked for brings the window back: COACH.play() (Play, a "Play with coach" row,
      // the window's button) clears dismissed itself, and so does playing the video where it's on screen (its slot,
      // or full screen from there). A play event while it waits in the holder (iOS can fire one when it's moved) never does
      // 3.20: through the one owner, so whatever else plays stops (a play from where it's on screen is explicit)
      if (el.closest && el.closest('#app')) {
        dismissed = false;
        NOW.start('video', null, () => pause());
      } else if (NOW.kind() !== 'video') NOW.start('video', null, () => pause());
      media();
      loop();
      changed();
    });
    el.addEventListener('pause', () => {
      clearTimeout(wrapT);
      wrapT = 0;
      keep(true);
      // paused on its own screen: leaving shows no window (3.20). Q19: over the session's page the window is its place,
      // so pausing there is pausing in the window
      if (!el.ended && !sessWin()) fwPaused('video');
      changed();
    });
    el.addEventListener('ended', () => {
      if (prefs.loop && meta && meta.chapters && cur) {
        el.currentTime = cur.s + COACH_IN;
        el.play().catch(() => {});
        return;
      }
      keep(true);
      NOW.ended('video');
      changed();
    });
    el.addEventListener('timeupdate', () => {
      tick();
      keep();
    });
    el.addEventListener('seeked', () => {
      if (el) prevT = el.currentTime;
      if (!el.paused) armWrap();
      paint();
    });
    el.addEventListener('loadedmetadata', () => {
      if (prefs.t > 0 && prefs.t < el.duration - 1 && el.currentTime < 0.5) el.currentTime = prefs.t;
      el.playbackRate = prefs.speed;
      pitch();
      cur = chapters() ? at(el.currentTime) : null;
      // the Exercises row says where you paused, once the video knows
      if (!U.view && U.tab === 'exercises') rerender();
      else paint();
    });
    media();
    return el;
  }
  // the lock screen's buttons control the video (3.19: set again on each play, since the song's track takes them while
  // it plays)
  function media() {
    if (!('mediaSession' in navigator)) return;
    const ms = navigator.mediaSession,
      on = (a, f) => {
        try {
          ms.setActionHandler(a, f);
        } catch (e) {}
      };
    on('play', () => play());
    on('pause', () => pause());
    on('seekbackward', (d) => skip(-((d && d.seekOffset) || 10)));
    on('seekforward', (d) => skip((d && d.seekOffset) || 10));
    on('seekto', (d) => d && isFinite(d.seekTime) && seek(d.seekTime));
  }
  function pitch() {
    if (!el) return;
    el.preservesPitch = true;
    el.webkitPreservesPitch = true;
    el.mozPreservesPitch = true;
  }
  function setSrc(blob) {
    const v = video(),
      old = url;
    url = URL.createObjectURL(blob);
    v.src = url;
    if (old) letGoMedia(null, old); // Q66: the old address revoked a moment after the new one is in, never before
    v.playbackRate = prefs.speed;
  }
  // remember where you got to (every few seconds while playing, and on pause)
  function keep(now) {
    if (!el || !meta) return;
    if (!now && Date.now() - savedAt < 4000) return;
    savedAt = Date.now();
    prefs.t = el.ended ? 0 : Math.round(el.currentTime * 10) / 10;
    savePrefs();
  }
  window.addEventListener('pagehide', () => keep(true));

  /* ----- where it is on screen ----- */
  // back to the holder, just before #app is redrawn (render() in ui.js)
  function park() {
    if (!el || el.parentNode === hold) return;
    if (el.closest && el.closest('#app')) where = Object.assign({}, where || {}, { y: window.scrollY });
    hold.appendChild(el);
  }
  // after a redraw or a change to the floating window: into this screen's slot, the window, or the holder
  function place() {
    if (!el) return;
    const slot = document.querySelector('#app .cv-slot'),
      fwv = FW.shown === 'video' && FW.el ? FW.el.querySelector('.cv-fw') : null,
      to = slot || fwv || hold;
    if (slot) where = { view: U.view, y: (where && where.view === U.view && where.y) || 0, back: U.coachBack };
    else if (fwv && sessWant()) where = { view: U.view, y: window.scrollY }; // Q19: shown over the session's page
    if (el.parentNode !== to) to.insertBefore(el, to.firstChild);
    paint();
  }
  window.addEventListener(
    'scroll',
    () => {
      if (el && where && el.closest && el.closest('#app') && !U.sheet) where.y = window.scrollY;
    },
    { passive: true }
  );

  /* ----- chapters ----- */
  const has = () => !!(meta && url);
  const chapters = () => !!(meta && meta.chapters);
  const end = () => (el && isFinite(el.duration) && el.duration > 0 ? el.duration : (meta && meta.dur) || COACH_END);
  const idOf = (n) => COACH_IDS.find((id) => COACH_MAP[id] === n);
  const exEnd = (n) => {
    if (n < COACH_N) return COACH_CH[n + 1][0];
    const c = COACH_CH[n];
    return Math.max(c[c.length - 1] + 1, Math.min(end(), COACH_END));
  };
  // the exercise (and level, when it has levels) at a time: {n, id, l, lv, s, e}. lv is how many levels it has
  // (3, or 1 when only its start is known); s and e are where that level, or the whole exercise, starts and ends
  function at(t) {
    let n = 1;
    for (let i = 1; i <= COACH_N; i++) if (t >= COACH_CH[i][0] - COACH_EDGE) n = i;
    const c = COACH_CH[n],
      lv = c.length;
    let l = 1;
    for (let i = 1; i <= lv; i++) if (t >= c[i - 1] - COACH_EDGE) l = i;
    return { n, id: idOf(n), l, lv, s: c[l - 1], e: l < lv ? c[l] : exEnd(n) };
  }
  const hasLevels = (id) => !!(COACH_MAP[id] && COACH_CH[COACH_MAP[id]].length === 3);
  // what the chapters hold, e.g. "12 exercises" or "12 exercises · 3 levels each"
  const sumTxt = () => {
    const nl = Object.values(COACH_CH).filter((c) => c.length === 3).length;
    return COACH_N + ' exercises' + (nl === COACH_N ? ' · 3 levels each' : nl ? ' · ' + nl + ' with levels' : '');
  };
  const lvTxt = (a, short) => (a && a.lv === 3 ? (short ? ' · L' : ' · Level ') + a.l : '');
  const now = () => (drag ? drag.t : el && el.readyState >= 1 ? el.currentTime : prefs.t) || 0;
  const here = () => (chapters() ? at(now()) : null);
  const exName = (id) => (exById(id) || { name: 'Exercise' }).name;

  /* ----- playing ----- */
  function play() {
    if (!has()) return;
    const v = video();
    dismissed = false;
    NOW.start('video', null, () => pause()); // one sound at a time (3.20)
    v.play().catch(() => {
      toast('Couldn’t play the coach video');
      changed();
    });
  }
  function pause() {
    if (el && !el.paused) el.pause();
  }
  const toggle = () => (el && !el.paused ? pause() : play());
  function seek(t) {
    if (!has()) return;
    const v = video();
    seekBy = Date.now();
    v.currentTime = Math.max(0, Math.min(end() - 0.2, t));
    if (v.readyState < 1) prefs.t = v.currentTime; // not loaded yet: it starts from here once it has
    cur = chapters() ? at(v.currentTime) : null;
    session();
    // a different exercise on the player page: draw its list and scrubber again
    if (cur && U.view === 'coach' && cur.n !== lastEx && document.querySelector('#app .cvpage')) rerender();
    else paint();
  }
  const skip = (d) => seek(now() + d);
  // to the start of a level (or of an exercise without levels): just inside its first frame (Q25)
  const toStart = (s) => seek(s ? s + COACH_IN : 0);
  // an exercise at a level (Level 1 unless one is given), playing or not. Q25: opening an exercise, from anywhere,
  // always starts at Level 1; the level switch picks another. The video's level never changes the level logged
  function cue(id, lv, andPlay) {
    const n = COACH_MAP[id];
    if (!n || !chapters()) return false;
    const c = COACH_CH[n];
    toStart(c.length === 3 ? c[Math.max(1, Math.min(3, lv || 1)) - 1] : c[0]);
    if (andPlay) play();
    else pause();
    changed();
    return true;
  }
  // Loop: at the end of the level you're on, back to its start. Q16: as the track player does it (track.js armWrap):
  // a check every frame and on timeupdate (the only one while the screen is locked), and a timer set for the very end
  // once it's under WRAP_SOON away, so the end of a level isn't cut short (it used to jump on timeupdate, up to ¼ s early)
  const WRAP_SOON = 0.3; // seconds of real time before the end that the timer is set
  const WRAP_NEAR = 0.012; // seconds of real time: close enough to the end to jump now
  let wrapT = 0,
    prevT = 0;
  const wraps = []; // the last jumps back, for the tests: {t, start, end, rate, by}
  const looping = () => !!(prefs.loop && chapters() && cur && el && !drag);
  function wrapTo(t, by) {
    wraps.push({ t: Math.round(t * 1000) / 1000, start: cur.s, end: cur.e, rate: el.playbackRate, by });
    if (wraps.length > 30) wraps.shift();
    clearTimeout(wrapT);
    wrapT = 0;
    el.currentTime = cur.s + COACH_IN; // just inside the level's first frame (Q25)
    prevT = cur.s;
  }
  // crossing the level's end jumps back. True when it did
  function keepLoop(by) {
    if (!el) return false;
    const t = el.currentTime;
    if (looping() && Date.now() - seekBy > 400 && prevT < cur.e && t >= cur.e - 0.005 && t < cur.e + 3) {
      wrapTo(t, by);
      return true;
    }
    prevT = t;
    return false;
  }
  // Q66: as the track's (track.js armWrap): set again only when there's no timer or its moment moved by more than
  // WRAP_KEEP; a seek, a new speed or another level moves it
  const WRAP_KEEP = 8; // ms
  let wrapAt = 0, // performance.now() when the timer is due
    wrapArms = 0; // timers set, for the tests
  function armWrap() {
    let due = 0;
    if (looping() && !el.paused && el.readyState >= 1) {
      const t = el.currentTime,
        left = (cur.e - t) / (el.playbackRate || 1);
      if (t >= cur.s - 0.3 && left > 0 && left <= WRAP_SOON) due = performance.now() + Math.max(0, left * 1000 - 4);
    }
    if (wrapT && due && Math.abs(due - wrapAt) <= WRAP_KEEP) return; // the same moment: keep the timer
    clearTimeout(wrapT);
    wrapT = 0;
    if (!due) return;
    wrapAt = due;
    wrapArms++;
    wrapT = setTimeout(
      () => {
        wrapT = 0;
        if (!looping() || el.paused) return;
        const t2 = el.currentTime;
        if (t2 < cur.s - 0.3 || t2 > cur.e + 0.25) return; // moved away meanwhile: the frame check decides
        if ((cur.e - t2) / (el.playbackRate || 1) > WRAP_NEAR) return armWrap(); // the timer came early: once more
        wrapTo(t2, 'timer');
      },
      Math.max(0, due - performance.now())
    );
  }
  function tick(by) {
    const t = el ? el.currentTime : 0;
    if (chapters()) {
      if (keepLoop(by || 'tick')) return;
      armWrap();
      // looping, the level is held right to its end (at() moves on ¼ s before the next level starts)
      const hold = looping() && t >= cur.s - 0.3 && t < cur.e;
      const a = at(t);
      if (!hold && (!cur || a.s !== cur.s)) {
        const was = cur;
        cur = a;
        if (!was || was.n !== a.n || was.l !== a.l) chapterChanged();
      }
    }
    paint();
  }
  function loop() {
    cancelAnimationFrame(raf);
    const f = () => {
      if (!el || el.paused) return;
      if (chapters() && prefs.loop) {
        keepLoop('frame');
        armWrap();
      }
      paint();
      if (FW.shown === 'video') fwTick();
      raf = requestAnimationFrame(f);
    };
    raf = requestAnimationFrame(f);
  }
  function chapterChanged() {
    meta && meta.chapters && session();
    // the player page's exercise list and level picker follow along
    if (U.view === 'coach' && document.querySelector('#app .cvpage')) {
      const a = here();
      if (a && a.n !== lastEx) rerender();
      else paintLevel();
    }
    if (FW.shown === 'video') fwUpdate();
  }
  // the lock screen and Control Centre show what's playing
  function session() {
    if (!('mediaSession' in navigator) || !window.MediaMetadata) return;
    const a = here();
    try {
      navigator.mediaSession.metadata = new MediaMetadata({
        title: a ? exName(a.id) + lvTxt(a) : (meta && meta.name) || 'Coach video',
        artist: 'Coach video',
        album: 'Vocal Sessions',
      });
    } catch (e) {}
  }
  function changed() {
    session();
    if (U.view === 'coach' || document.querySelector('#app .cv-slot')) paint();
    fwUpdate();
  }

  /* ----- drawing in place (no redraw while playing: stillness) ----- */
  const fmt = (s) => {
    s = Math.max(0, Math.round(s));
    const h = Math.floor(s / 3600),
      m = Math.floor((s % 3600) / 60),
      x = String(s % 60).padStart(2, '0');
    return h ? h + ':' + String(m).padStart(2, '0') + ':' + x : m + ':' + x;
  };
  // the stretch the scrubber covers: the current exercise, or the whole video without chapters
  function span() {
    if (!chapters()) return { s: 0, e: end(), segs: [end()] };
    const a = here(),
      c = COACH_CH[a.n],
      e = exEnd(a.n),
      b = c.concat([e]);
    return { s: c[0], e, segs: c.map((v, i) => b[i + 1] - v), a };
  }
  function paint() {
    const v = el,
      t = now(),
      pg = document.querySelector('#app .cvpage');
    document.querySelectorAll('#app .cv-slot').forEach((s) => s.classList.toggle('paused', !v || v.paused));
    if (pg) {
      const sp = span(),
        len = Math.max(0.01, sp.e - sp.s);
      // each level's segment fills on its own; the thumb sits where the time is, gaps between segments allowed for
      const segs = pg.querySelectorAll('.cvsegs i'),
        th = $('cvThumb');
      let a = sp.s,
        x = 0;
      segs.forEach((g, j) => {
        const w = sp.segs[j] || 0,
          f = Math.max(0, Math.min(1, (t - a) / Math.max(0.01, w)));
        g.firstChild.style.width = (f * 100).toFixed(2) + '%';
        if (t >= a - 0.01 && (t < a + w || j === segs.length - 1)) x = g.offsetLeft + f * g.offsetWidth;
        a += w;
      });
      if (th) th.style.left = x.toFixed(1) + 'px';
      const sc = $('cvScrub');
      if (sc) {
        sc.setAttribute('aria-valuenow', Math.round(t - sp.s));
        sc.setAttribute('aria-valuetext', fmt(t - sp.s) + ' of ' + fmt(len));
      }
      const elT = $('cvEl'),
        rem = $('cvRem');
      if (elT) elT.textContent = fmt(t - sp.s);
      if (rem) rem.textContent = '−' + fmt(sp.e - t);
      const pp = $('cvPP');
      if (pp) {
        const on = !!(v && !v.paused);
        if (pp.dataset.on !== String(on)) {
          pp.dataset.on = String(on);
          pp.innerHTML = on ? ICON.pause : ICON.play;
          pp.setAttribute('aria-label', on ? 'Pause' : 'Play');
        }
      }
      paintLevel();
    }
  }
  // "Level 2 of 3 · Medium slides on hee, hoo, hah, hay."
  const lvWords = (a) => (a.lv === 3 ? 'Level ' + a.l + ' of 3' + (EX_PAGE[a.id] ? ' · ' + EX_PAGE[a.id].L[a.l - 1][0] : '') : '');
  function paintLevel() {
    const a = here();
    if (!a) return;
    const tt = $('cvTitle'),
      lt = $('cvLevel');
    if (tt) tt.textContent = 'Exercise ' + a.n + ' · ' + exName(a.id);
    if (lt) lt.textContent = lvWords(a);
    const sg = document.querySelector('#app .cvlv');
    if (sg) {
      const on = sg.querySelector('button.on');
      if (!on || +on.dataset.v !== a.l) {
        const b = sg.querySelector('button[data-v="' + a.l + '"]');
        if (b) segPick(b);
      }
    }
  }

  /* ----- screens ----- */
  const thumb = (big) =>
    '<span class="cvthumb' + (big ? ' big' : '') + '" aria-hidden="true">' + ICON.play + '</span>';
  const WAVE =
    '<svg class="cvwave" viewBox="0 0 18 14" aria-hidden="true"><rect x="0" y="5" width="3" height="9" rx="1.5"/><rect x="5" y="1" width="3" height="13" rx="1.5"/><rect x="10" y="3" width="3" height="11" rx="1.5"/><rect x="15" y="7" width="3" height="7" rx="1.5"/></svg>';
  const FS =
    '<svg class="i" viewBox="0 0 24 24"><path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/></svg>';
  const B10 =
    '<svg class="i" viewBox="0 0 24 24"><path d="M4 12a8 8 0 1 0 2.3-5.6M4 4v4h4"/><text x="12" y="15.5" text-anchor="middle" font-size="7" font-weight="700" fill="currentColor" stroke="none">10</text></svg>';
  const F10 =
    '<svg class="i" viewBox="0 0 24 24"><path d="M20 12a8 8 0 1 1-2.3-5.6M20 4v4h-4"/><text x="12" y="15.5" text-anchor="middle" font-size="7" font-weight="700" fill="currentColor" stroke="none">10</text></svg>';
  const LOOP =
    '<svg class="i" viewBox="0 0 24 24"><path d="M17 2l3 3-3 3M4 11V9a4 4 0 0 1 4-4h12M7 22l-3-3 3-3M20 13v2a4 4 0 0 1-4 4H4"/></svg>';
  const speedTxt = () => String(prefs.speed).replace(/^0\./, '0.') + '×';

  // Exercises tab: the row at the top (a door into the player, or into Settings › Coach video)
  function exercisesRow() {
    if (!has())
      return (
        '<div class="grp" style="margin-top:8px"><button class="row cvrow" data-zk="set:coach" data-push data-a="coachSettings">' +
        thumb() +
        '<span class="lbl"><span class="acc">Add coach video</span><small>Watch it here, kept on this ' +
        deviceName() +
        '</small></span>' +
        chev +
        '</button></div>'
      );
    const a = here(),
      playing = el && !el.paused;
    const sub = !chapters()
      ? (playing ? 'Playing' : now() > 0.5 ? 'Paused at ' + fmt(now()) : 'No chapters')
      : now() > 0.5 || playing
        ? (playing ? 'Playing ' : 'Paused at ') + exName(a.id) + lvTxt(a)
        : COACH_N + ' exercises';
    return (
      '<div class="grp" style="margin-top:8px"><button class="row cvrow" data-zk="coach" data-a="openCoach">' +
      thumb() +
      '<span class="lbl">Coach video<small>' +
      esc(sub) +
      '</small></span>' +
      chev +
      '</button></div>'
    );
  }
  // an exercise's page: Play with coach (exercises 1–12, once a video with chapters is added)
  function exerciseRow(id) {
    if (!chapters() || !COACH_MAP[id]) return '';
    return (
      '<div class="grp" style="margin-top:14px"><button class="row cvrow tall" data-zk="coach:' +
      id +
      '" data-a="openCoach" data-k="' +
      id +
      '">' +
      thumb(true) +
      '<span class="lbl">Play with coach<small>' +
      (hasLevels(id) ? 'From Level 1' : 'From the start of the exercise') +
      '</small></span>' +
      chev +
      '</button></div>'
    );
  }
  // the exercises a session step goes through, in order, that have a chapter
  function stepList(view) {
    if (!X || X.kind === 'song') return [];
    if (view === 'found') return FOUND.map((e) => e.id).filter((id) => COACH_MAP[id]);
    if (view === 'rot') {
      const picked = Object.keys(X.rot || {}).filter((id) => COACH_MAP[id]);
      if (picked.length) return picked.sort((a, b) => COACH_MAP[a] - COACH_MAP[b]);
      const s = suggested();
      return ROT.map((e) => e.id)
        .filter((id) => COACH_MAP[id])
        .sort((a, b) => (a === s.id ? -1 : b === s.id ? 1 : COACH_MAP[a] - COACH_MAP[b]));
    }
    return [];
  }
  // the one to start a step on: the first without a level yet (Foundation), or the first picked (Rotation)
  function stepEx(view) {
    const l = stepList(view);
    if (!l.length) return null;
    if (view === 'found') return l.find((id) => !(id in (X.f || {}))) || l[0];
    return l[0];
  }
  // the player page
  function page() {
    let h = '<h1>Coach video</h1>';
    if (!has())
      return (
        h +
        '<p class="note">' +
        sumTxt() +
        '</p><div class="grp"><div class="empty">Add the coach video from Files to watch it here. It stays on this ' +
        deviceName() +
        ' and isn’t put online.</div><button class="row acc" data-zk="set:coach" data-push data-a="coachSettings"><span class="lbl">Add coach video…</span>' +
        chev +
        '</button></div>'
      );
    const ch = chapters(),
      sp = span(),
      a = sp.a,
      len = Math.max(0.01, sp.e - sp.s);
    lastEx = a ? a.n : null;
    const on = !!(el && !el.paused);
    h +=
      '<p class="note">' +
      (ch ? sumTxt() : esc(meta.name) + ' · No chapters') +
      '</p><div class="cvpage">' +
      '<div class="cv-slot" data-a="coachPlay"><button class="cvfs" data-a="coachFS" aria-label="Full screen">' +
      FS +
      '</button></div>' +
      (ch
        ? '<div class="cvnow"><b id="cvTitle">Exercise ' +
          a.n +
          ' · ' +
          esc(exName(a.id)) +
          '</b><small id="cvLevel">' +
          esc(lvWords(a)) +
          '</small></div>'
        : '') +
      '<div class="cvscrub" id="cvScrub" data-own-gesture role="slider" tabindex="0" aria-label="' +
      (ch ? 'Position in this exercise' : 'Position in the video') +
      '" aria-valuemin="0" aria-valuemax="' +
      Math.round(len) +
      '"><div class="cvsegs">' +
      sp.segs.map((w) => '<i style="flex:' + Math.max(1, w) + '"><b></b></i>').join('') +
      '</div><div class="cvthumb2" id="cvThumb"></div></div>' +
      '<div class="cvtimes"><span id="cvEl">0:00</span><span id="cvRem">−0:00</span></div>' +
      '<div class="cvtrans"><button class="circ cvskip" data-a="coachSkip" data-v="-10" aria-label="Back 10 seconds">' +
      B10 +
      '</button><button class="cvpp" id="cvPP" data-a="coachPlay" data-on="' +
      on +
      '" aria-label="' +
      (on ? 'Pause' : 'Play') +
      '">' +
      (on ? ICON.pause : ICON.play) +
      '</button><button class="circ cvskip" data-a="coachSkip" data-v="10" aria-label="Forward 10 seconds">' +
      F10 +
      '</button></div>' +
      '<div class="cvctl">' +
      (ch && a.lv === 3
        ? '<div class="seg pk-seg cvlv" role="group" aria-label="Level"><span class="pk-seg-ind" aria-hidden="true"></span>' +
          [1, 2, 3]
            .map(
              (l) =>
                '<button data-a="coachLv" data-v="' +
                l +
                '" class="' +
                (a.l === l ? 'on' : '') +
                '" aria-pressed="' +
                (a.l === l) +
                '">L' +
                l +
                '</button>'
            )
            .join('') +
          '</div>'
        : '<span style="flex:1"></span>') +
      // Loop repeats the level you're on, or the whole exercise when its levels aren't known
      (ch
        ? '<button class="cvpill' +
          (prefs.loop ? ' on' : '') +
          '" data-a="coachLoop" aria-pressed="' +
          prefs.loop +
          '" aria-label="Loop this ' +
          (a.lv === 3 ? 'level' : 'exercise') +
          '">' +
          LOOP +
          '<span class="cvlt">Loop</span></button>'
        : '') +
      '<button class="cvpill" data-a="coachSpeed" aria-label="Speed ' +
      speedTxt() +
      '. Tap to change">' +
      speedTxt() +
      '</button></div></div>';
    if (ch)
      h +=
        '<div class="hdr">Exercises</div><div class="grp tiled">' +
        COACH_IDS.map((id) => {
          const e = exById(id),
            me = a && a.id === id;
          return (
            '<button class="row' +
            (me ? ' cvon' : '') +
            '" data-a="coachEx" data-k="' +
            id +
            '"' +
            (me ? ' aria-current="true"' : '') +
            '>' +
            tile(e) +
            '<span class="lbl">' +
            esc(e.name) +
            '</span>' +
            (me ? WAVE : '') +
            '</button>'
          );
        }).join('') +
        '</div>';
    return h;
  }
  // Settings › Coach video
  function settings(page) {
    let h = page ? '<div class="grp setgap" id="cvset">' : '<div class="hdr" id="cvset">Coach video</div><div class="grp">';
    if (busy) h += '<div class="row"><span class="lbl mut">Adding the coach video…</span></div>';
    else if (!has())
      h += '<button class="row" data-a="coachAdd"><span class="lbl acc">Add coach video…</span>' + chev + '</button>';
    else
      h +=
        '<div class="row cvrow">' +
        thumb() +
        '<span class="lbl">' +
        esc(meta.name) +
        '<small>' +
        (meta.chapters ? sumTxt() + ' · ' : 'No chapters · ') +
        mb(meta.size) +
        '</small></span></div>' +
        '<button class="row" data-a="coachAdd"><span class="lbl acc">Replace video…</span>' +
        chev +
        '</button>' +
        '<button class="row" data-a="sheet" data-v="coachDel"><span class="lbl dng">Remove video</span></button>';
    return (
      h +
      '</div><p class="foot">Stays on this ' +
      deviceName() +
      ' and isn’t included in backups. Keep the file in Files to add it again.</p>'
    );
  }
  const mb = (b) => (b / 1048576).toFixed(b >= 10 * 1048576 ? 0 : 1) + ' MB';
  // Settings › Storage
  const storageRow = () =>
    has()
      ? '<div class="row"><span class="lbl">Coach video</span><span class="mut">' + mb(meta.size) + '</span></div>'
      : '';

  /* ----- adding and removing ----- */
  function duration(blob) {
    return new Promise((res) => {
      const v = document.createElement('video'),
        u = URL.createObjectURL(blob);
      let done = false,
        late = 0;
      const fin = (d) => {
        if (done) return;
        done = true;
        clearTimeout(late); // Q66: the 15 s fallback goes once it's answered
        letGoMedia(v, u); // Q66: handlers off, address let go of, then the URL revoked a moment later
        res(d);
      };
      v.preload = 'metadata';
      v.muted = true;
      v.onloadedmetadata = () => {
        // some files only know their length after a seek to the end
        if (isFinite(v.duration) && v.duration > 0) fin(v.duration);
        else {
          v.ondurationchange = () => isFinite(v.duration) && v.duration > 0 && fin(v.duration);
          v.currentTime = 1e7;
        }
      };
      v.onerror = () => fin(0);
      late = setTimeout(() => fin(isFinite(v.duration) ? v.duration : 0), 15000);
      v.src = u;
    });
  }
  async function add(file) {
    if (!file || busy) return;
    if (file.type && !/^video\//.test(file.type)) return toast('That isn’t a video file');
    busy = true;
    if (SET.shown()) rerender();
    const dur = await duration(file);
    if (!(dur > 0)) {
      busy = false;
      rerender();
      return toast('Couldn’t read that video');
    }
    const rec = {
      name: file.name || 'Coach video',
      size: file.size,
      type: file.type || 'video/mp4',
      dur,
      added: Date.now(),
      blob: file,
    };
    try {
      await ctx('readwrite', (s) => s.put(rec, 'v'));
    } catch (e) {
      busy = false;
      rerender();
      return toast('Couldn’t save the video. Storage may be full.');
    }
    const replaced = has();
    pause();
    meta = { name: rec.name, size: rec.size, type: rec.type, dur, chapters: chaptersFor(dur) };
    prefs.t = 0;
    savePrefs();
    cur = null;
    dismissed = true;
    setSrc(file);
    busy = false;
    rerender();
    toast(replaced ? 'Coach video replaced' : 'Coach video added');
  }
  async function remove() {
    try {
      await ctx('readwrite', (s) => s.delete('v'));
    } catch (e) {}
    pause();
    meta = null;
    cur = null;
    if (el) {
      park();
      el.removeAttribute('src');
      try {
        el.load();
      } catch (e) {}
    }
    if (url) letGoMedia(null, url); // Q66: revoked a moment after the video has let go of it
    url = null;
    prefs.t = 0;
    savePrefs();
    if (X && X.cv) {
      delete X.cv;
      saveDraft();
    }
    U.sheet = null;
    rerender();
    toast('Coach video removed');
  }
  // at launch (boot.js): the stored video, if there is one
  async function load() {
    try {
      const r = await ctx('readonly', (s) => s.get('v'));
      if (!okRec(r)) return;
      meta = { name: String(r.name || 'Coach video'), size: +r.size || r.blob.size, type: r.type, dur: +r.dur, chapters: chaptersFor(+r.dur) };
      setSrc(r.blob);
    } catch (e) {}
  }

  /* ----- doors ----- */
  // where the player's Back goes: the exercise page or the tab you came from
  const backHere = () =>
    U.view === 'ex' ? { view: 'ex', exId: U.exId, prevTab: U.prevTab, tab: U.tab } : { view: null, tab: U.tab };
  function open(id) {
    const b = U.view === 'coach' ? U.coachBack : backHere();
    go(() => {
      U.coachBack = b;
      U.view = 'coach';
      if (id) cue(id, 1, true); // Level 1 (Q25), before the page is drawn, so it's drawn for this exercise
    });
  }
  function back() {
    const b = U.coachBack || { view: null, tab: 'exercises' };
    go(() => {
      U.coachBack = null;
      if (b.view === 'ex' && exById(b.exId)) {
        U.view = 'ex';
        U.exId = b.exId;
        U.prevTab = b.prevTab;
      } else if (isFlow(b.view) && X && !isSong()) U.view = fwResumeView(); // Q19: back to the session's page
      else U.view = null;
      U.tab = b.tab || 'exercises';
    });
  }
  // the player's empty state: Settings › Coach video (3.21: its own page)
  // Q50 opened from Exercises (VS-013), Coach video (VS-022) is pushed on the Exercises tab and Back returns there, the
  // way Your voice opens from an exercise (U.setFrom); its row carries data-zk and data-push. Anywhere else it's
  // Settings' own page, as before
  function toSettings() {
    U.coachBack = null;
    if (U.tab === 'settings') return SET.open('coach');
    go(() => {
      U.setFrom = { tab: U.tab, view: U.view };
      U.view = 'set';
      U.setPg = 'coach';
    });
  }
  // Q19 the one-page session: in Foundation and Rotation the video sits in the floating window (cued to the step's
  // exercise, paused, the first time it shows: X.cv on the draft), and Application shows a "Coach ▸" pill instead.
  // The pill brings the window back; the window's ✕ tucks it into the pill. U.cvWin is that choice for this step
  // (null: the step's own default), cleared when the step changes
  const sessWant = () => !!(X && X.kind !== 'song' && isFlow(U.view) && U.view !== 'song' && has() && chapters());
  const sessWin = () => sessWant() && (U.cvWin == null ? U.view !== 'app' : !!U.cvWin);
  function sessCue() {
    if (!sessWin() || X.cv) return;
    X.cv = true;
    FW.dis.video = false; // the session asks for it, whatever was closed before
    saveDraft();
    const id = stepEx(U.view);
    if (id) cue(id, 1, false); // Level 1 (Q25)
  }
  function sessShow() {
    U.cvWin = true;
    FW.dis.video = false; // asked for: the window comes back
    sessCue();
    fwUpdate();
  }
  function sessTuck() {
    U.cvWin = false;
    pause();
    fwUpdate();
  }
  // Next / Back between steps: cue the new step's exercise, paused; a step with nothing to show pauses the video
  function stepped(was) {
    if (!X || !X.cv || !chapters() || !isFlow(was) || !isFlow(U.view) || was === U.view) return;
    if (sessWin()) FW.dis.video = false; // Q19: a new step asks for its window again
    const id = stepEx(U.view);
    if (id) cue(id, 1, false); // Level 1 (Q25)
    else pause();
  }
  function fullscreen() {
    const v = video();
    try {
      if (v.webkitEnterFullscreen && !document.fullscreenEnabled) v.webkitEnterFullscreen();
      else if (v.requestFullscreen) v.requestFullscreen().catch(() => {});
      else if (v.webkitEnterFullscreen) v.webkitEnterFullscreen();
    } catch (e) {}
  }
  // the L1 · L2 · L3 switch: to that level's first frame; the lit level goes back to its start (Q25)
  function setLevel(l) {
    const a = here();
    if (!a) return;
    if (a.lv === 3) toStart(COACH_CH[a.n][Math.max(1, Math.min(3, l)) - 1]);
  }
  function toggleLoop() {
    prefs.loop = !prefs.loop;
    savePrefs();
    cur = here();
    const b = document.querySelector('#app [data-a=coachLoop]');
    if (b) {
      b.classList.toggle('on', prefs.loop);
      b.setAttribute('aria-pressed', prefs.loop);
    }
  }
  function cycleSpeed() {
    prefs.speed = COACH_SPEEDS[(COACH_SPEEDS.indexOf(prefs.speed) + 1) % COACH_SPEEDS.length];
    savePrefs();
    if (el) {
      el.playbackRate = prefs.speed;
      pitch();
    }
    const b = document.querySelector('#app [data-a=coachSpeed]');
    if (b) {
      b.textContent = speedTxt();
      b.setAttribute('aria-label', 'Speed ' + speedTxt() + '. Tap to change');
    }
  }

  /* ----- scrubbing: follows the finger at once, within the exercise ----- */
  function scrubAt(x) {
    const sc = $('cvScrub');
    if (!sc || !drag) return;
    // the same mapping the drawing uses: segment by segment, with the gaps between them
    const sp = span(),
      segs = [...sc.querySelectorAll('.cvsegs i')];
    let a = sp.s,
      t = sp.s;
    segs.forEach((g, j) => {
      const r = g.getBoundingClientRect(),
        w = sp.segs[j] || 0;
      if (x >= r.left) t = a + Math.max(0, Math.min(1, (x - r.left) / Math.max(1, r.width))) * w;
      a += w;
    });
    drag.t = Math.max(drag.s, Math.min(drag.e, t));
    paint();
    if (el) {
      seekBy = Date.now();
      if (el.fastSeek && !el.paused) el.fastSeek(drag.t);
      else el.currentTime = drag.t;
    }
  }
  document.addEventListener('pointerdown', (e) => {
    const sc = e.target.closest && e.target.closest('#cvScrub');
    if (!sc || !has() || e.button > 0) return;
    const sp = span();
    drag = { id: e.pointerId, s: sp.s, e: sp.e - 0.2, t: now() };
    try {
      sc.setPointerCapture(e.pointerId);
    } catch (x) {}
    sc.classList.add('drag');
    scrubAt(e.clientX);
  });
  document.addEventListener('pointermove', (e) => {
    if (drag && e.pointerId === drag.id) scrubAt(e.clientX);
  });
  const endDrag = (e) => {
    if (!drag || e.pointerId !== drag.id) return;
    const t = drag.t;
    drag = null;
    const sc = $('cvScrub');
    if (sc) sc.classList.remove('drag');
    if (el) el.currentTime = t;
    cur = chapters() ? at(t) : null;
    keep(true);
    paint();
  };
  document.addEventListener('pointerup', endDrag);
  document.addEventListener('pointercancel', endDrag);
  document.addEventListener('keydown', (e) => {
    if (!(e.target && e.target.id === 'cvScrub')) return;
    if (e.key === 'ArrowLeft') skip(-5);
    else if (e.key === 'ArrowRight') skip(5);
    else return;
    e.preventDefault();
  });
  $('coachIn').addEventListener('change', (e) => {
    const f = e.target.files && e.target.files[0];
    e.target.value = '';
    if (f) add(f);
  });

  /* ----- the floating window (window.js): coach video, between a playing take and a session ----- */
  const fwKind = {
    id: 'video',
    // Q19: on the session's page it shows while it's wanted there (sessWin), played or not; elsewhere as before
    active: () =>
      sessWant() ? sessWin() : !!(has() && el && woke && !dismissed && !el.ended && (!el.paused || el.currentTime > 0.5)),
    own: () => U.view === 'coach' || !!document.querySelector('#app .cv-slot'),
    info() {
      const a = here(),
        on = !el.paused,
        inSess = sessWant();
      return {
        k: a ? (COACH_SHORT[a.id] || exName(a.id)) + lvTxt(a, true) : 'Coach video',
        t: fmt(now()),
        p: Math.min(1, now() / Math.max(1, end())),
        on,
        open: inSess
          ? 'Open the coach video'
          : where && isFlow(where.view) && X && !isSong()
            ? 'Back to ' + VIEWS[fwResumeView()][0]
            : 'Back to the coach video',
        label: 'Coach video' + (a ? ', ' + (COACH_SHORT[a.id] || exName(a.id)) + lvTxt(a) : ''), // Q26: steady
        lv: a && a.lv === 3 ? a.l : 0,
      };
    },
    toggle: () => toggle(),
    close: () => dismiss(),
    // Q19: ✕ over the session's page tucks it into the Coach pill instead (window.js fwClose)
    tuck() {
      if (!sessWant()) return false;
      sessTuck();
      return true;
    },
    open() {
      // Q19: over the session's page, the window opens the player, whose Back returns to the session
      if (sessWant()) {
        const v = U.view;
        go(() => {
          U.coachBack = { view: v, tab: U.tab };
          U.view = 'coach';
          U.sheet = null;
          U.sd = {};
        });
        return;
      }
      if (where && isFlow(where.view) && X && X.cv && !isSong()) {
        const v = fwResumeView(),
          y = where.view === v ? where.y || 0 : 0;
        fwGo(() => {
          U.view = v;
          U.sheet = null;
          U.sd = {};
        }, y);
        return;
      }
      const b = where && where.back ? where.back : backHere();
      fwGo(() => {
        U.coachBack = b;
        U.view = 'coach';
        U.sheet = null;
        U.sd = {};
      }, where && where.view === 'coach' ? where.y : 0);
    },
    // Q26: picture in picture. Just the picture; a tap shows the controls over it (window.js fwVTap), which fade
    // after 3 s: ✕ (top left), open the player (top right), −10 · play · +10, and L1 L2 L3 as in the player (Q25)
    draw(fw, i) {
      if (FW.build !== 'pip') {
        FW.build = 'pip';
        fw.innerHTML =
          '<div class="fwopen fwvopen" data-a="fwVTap" role="button" tabindex="0" aria-describedby="fwT"><span class="cv-fw"></span></div>' +
          '<div class="fwvc" data-a="fwVTap" role="group" aria-label="Coach video controls">' +
          '<button class="fwx" data-a="fwX" aria-label="Close the coach video">' +
          ICON.x +
          '</button><button class="fwvexp" data-a="fwOpen" aria-label="Open the player">' +
          ICON.expand +
          '</button><div class="fwvmid"><button class="fwvskip" data-a="fwSkip" data-v="-10" aria-label="Back 10 seconds">−10</button>' +
          '<button class="fwbtn" data-a="fwToggle"></button>' +
          '<button class="fwvskip" data-a="fwSkip" data-v="10" aria-label="Forward 10 seconds">+10</button></div>' +
          '<div class="fwvlv" role="group" aria-label="Level">' +
          [1, 2, 3].map((l) => '<button data-a="fwLv" data-v="' + l + '" aria-label="Level ' + l + '">L' + l + '</button>').join('') +
          '</div></div><span class="fwvt" id="fwT" hidden></span><span class="fwp" aria-hidden="true"><i></i></span>';
      }
      fwVideoSize();
      fw.classList.toggle('paused', !i.on);
      fwAttr(fw.querySelector('.fwopen'), 'aria-label', i.label + '. Show the controls');
      const tt = fw.querySelector('.fwvt');
      if (tt.textContent !== i.t) tt.textContent = i.t;
      const b = fw.querySelector('.fwvc .fwbtn'),
        lab = i.on ? 'Pause' : 'Play';
      if (b.getAttribute('aria-label') !== lab) {
        b.setAttribute('aria-label', lab);
        b.innerHTML = i.on ? ICON.pause : ICON.play;
      }
      const lv = fw.querySelector('.fwvlv');
      lv.hidden = !i.lv;
      lv.querySelectorAll('button').forEach((x) => {
        const on = +x.dataset.v === i.lv;
        x.classList.toggle('on', on);
        fwAttr(x, 'aria-pressed', String(on));
      });
      const p = fw.querySelector('.fwp i'); // Q26: the same progress line as every window
      if (p) p.style.width = (i.p * 100).toFixed(1) + '%';
    },
  };
  FW_KINDS.splice(1, 0, fwKind); // take → video → session
  // Q19: the "Coach ▸" pill on the session's page, when the video window isn't showing there (Application, or after ✕)
  const pillKind = {
    id: 'coachpill',
    active: () => sessWant() && !(sessWin() && !FW.dis.video),
    own: () => false,
    info: () => ({ k: 'Coach', t: '', p: null, on: false, open: 'Show the coach video', label: 'Coach video' }),
    toggle: () => sessShow(),
    open: () => sessShow(),
    draw(fw) {
      if (FW.build !== 'coachpill') {
        FW.build = 'coachpill';
        fw.innerHTML =
          '<button class="fwopen fwpill" data-a="fwOpen" aria-label="Show the coach video">Coach<span aria-hidden="true">' +
          ICON.play +
          '</span></button>';
      }
    },
  };
  FW_KINDS.splice(2, 0, pillKind); // take → video → the Coach pill → session
  function dismiss() {
    dismissed = true;
    FW.dis.video = true;
    NOW.ended('video');
    pause();
    keep(true);
    fwUpdate();
  }

  return {
    load,
    add,
    remove,
    has,
    chapters,
    at,
    cue,
    play,
    pause,
    toggle,
    seek,
    skip,
    park,
    place,
    open,
    back,
    toSettings,
    stepped,
    sessCue,
    sessShow,
    sessWant,
    sessWin,
    stepList,
    stepEx,
    fullscreen,
    setLevel,
    toggleLoop,
    cycleSpeed,
    dismiss,
    page,
    exercisesRow,
    exerciseRow,
    settings,
    storageRow,
    busy: () => busy,
    el: () => el,
    prefs: () => Object.assign({}, prefs),
    meta: () => (meta ? Object.assign({}, meta) : null),
    where: () => (where ? Object.assign({}, where) : null),
    here,
    wraps: () => wraps.map((w) => Object.assign({}, w)), // Q16 tests
    wrapArms: () => wrapArms, // Q66
  };
})();
