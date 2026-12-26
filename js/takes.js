/* Vocal Sessions · takes.js
   3.20: a song's takes; Q70: on their own pushed page, Takes (VS-115, U.view 'sgtakes'), instead of the VS-054 sheet.
   From a section, a switch between its takes and All takes; All takes lists every section under its own header, in
   song order. A row's round button plays it where it is; a tap on its words opens the take's own page (Q78, VS-117,
   U.view 'sgtake', U.tkp.id): its sound wave to scrub, ±5 s, its name (renamed in place) and timestamped comments that
   pop up as the playhead passes. Swipe a row left for Star and Delete, or hold it for its menu (the parts kit's swipe
   actions and long-press). Every take is kept: nothing is removed automatically, and Settings › Storage › Review old
   takes lists the ones that are safe to clear.
   Names and comments live with the song (sg.takeNotes), so they're in every backup, even with Exclude recordings.
   On this device only (vocalTakeExtras): each take's waveform peaks, read once, and for an older take whose voice is
   on one side only, a copy made for both ears. The original recording is never changed.
   Plain script (not a module): files share one global scope and load in the order listed in index.html. */

/* ===== Checking saved names and comments (used by cleanSong in songs.js) =====
   sg.takeNotes = {<take id>: {name?, comments?: [{t, text}]}}: a name up to 60 characters, comments up to 200
   characters at a time 0 or more, sorted by time. Anything malformed is dropped. */
const TK_NAME = 60,
  TK_TEXT = 200,
  TK_MAXC = 300;
function cleanTakeNotes(n) {
  if (!n || typeof n !== 'object' || Array.isArray(n)) return null;
  const out = {};
  Object.keys(n)
    .slice(0, 2000)
    .forEach((id) => {
      const v = n[id];
      if (!id || id.length > 40 || !v || typeof v !== 'object' || Array.isArray(v)) return;
      const o = {};
      if (typeof v.name === 'string' && v.name.trim()) o.name = v.name.trim().slice(0, TK_NAME);
      if (Array.isArray(v.comments)) {
        const c = v.comments
          .filter(
            (x) =>
              x &&
              typeof x === 'object' &&
              typeof x.t === 'number' &&
              isFinite(x.t) &&
              x.t >= 0 &&
              typeof x.text === 'string' &&
              x.text.trim()
          )
          .map((x) => ({ t: Math.round(x.t * 10) / 10, text: x.text.trim().slice(0, TK_TEXT) }))
          .sort((a, b) => a.t - b.t)
          .slice(0, TK_MAXC);
        if (c.length) o.comments = c;
      }
      if (o.name || o.comments) out[id] = o;
    });
  return Object.keys(out).length ? out : null;
}

const TAKE = (() => {
  const RATE = 50; // waveform peaks a second
  const ext = new Map(); // take id → {p: Uint8Array, rate, dur, side: 0|1|null, bad}
  const mono = new Map(); // take id → a both-ears copy (Blob), for a take whose voice is on one side
  const reading = new Set();
  let openId = null; // the take whose page is open
  let tab = null; // the page's switch: 'sec' or 'all'
  const pos = {}; // where each take's playhead was left (not playing)
  let prevT = 0; // the last frame's time, so a comment pops up only when playback passes it
  let pop = null; // {text, until}
  let draft = null; // the comment being typed: {id, text, t, edit: index|null, nudge}
  let renaming = null; // the take being renamed in place
  let typed = null; // the name typed so far, so a redraw or leaving the app keeps it (Q85); null: nothing typed yet
  let scrub = null;

  /* ----- stored on the device: waveform peaks and both-ears copies (never in backups) ----- */
  // through the shared helper (Q11, storage.js): name, version and stores as before
  const XDB = IDB.define('vocalTakeExtras', 1, { peaks: null, mono: null });
  const xtx = (stores, mode, fn) => XDB.tx(stores, mode, fn);
  // read already, its loudest level included (Q77: a take read before that is read once more)
  const known = (id) => ext.has(id) && (ext.get(id).bad || ext.get(id).top != null);
  const okExt = (r) => r && r.p instanceof Uint8Array && +r.rate > 0;
  // at launch (boot.js): what's already been worked out; then any take not yet read is read, one at a time
  async function load() {
    await XDB.each('peaks', (k, v) => {
      if (typeof k === 'string' && okExt(v)) ext.set(k, v);
    });
    await XDB.each('mono', (k, v) => {
      if (typeof k === 'string' && v instanceof Blob && v.size > 0) mono.set(k, v);
    });
    setTimeout(backlog, 1500);
  }
  // older takes, read in the background (at most one at a time), so every one plays in both ears soon
  let catching = false;
  async function backlog() {
    if (catching) return;
    catching = true;
    await readRest().catch(() => {});
    catching = false;
  }
  async function readRest() {
    const ids = new Set(TAKES.map((t) => t.id));
    // only once the recordings have really been read (Q11): a failed read isn't the same as none
    const gone = TAKES_READ ? [...ext.keys(), ...mono.keys()].filter((id) => !ids.has(id)) : [];
    if (gone.length) forgetExtras(gone);
    for (const t of TAKES.slice().reverse()) {
      if (known(t.id) || reading.has(t.id)) continue;
      await analyse(t.id);
      await new Promise((r) => setTimeout(r, 120));
    }
  }
  function decode(buf) {
    const OAC = window.OfflineAudioContext || window.webkitOfflineAudioContext;
    if (!OAC) return Promise.reject(new Error('no audio'));
    let ctx = null;
    for (const r of [22050, 44100])
      try {
        ctx = new OAC(2, 1, r);
        break;
      } catch (e) {}
    if (!ctx) return Promise.reject(new Error('no audio'));
    return new Promise((res, rej) => {
      try {
        const p = ctx.decodeAudioData(buf, res, rej);
        if (p && p.then) p.then(res, rej);
      } catch (e) {
        rej(e);
      }
    });
  }
  // a 16-bit mono WAV of one channel: the voice, for both ears
  function wav(ch, rate) {
    const n = ch.length,
      b = new ArrayBuffer(44 + n * 2),
      v = new DataView(b),
      w = (o, s) => [...s].forEach((c, i) => v.setUint8(o + i, c.charCodeAt(0)));
    w(0, 'RIFF');
    v.setUint32(4, 36 + n * 2, true);
    w(8, 'WAVE');
    w(12, 'fmt ');
    v.setUint32(16, 16, true);
    v.setUint16(20, 1, true);
    v.setUint16(22, 1, true);
    v.setUint32(24, rate, true);
    v.setUint32(28, rate * 2, true);
    v.setUint16(32, 2, true);
    v.setUint16(34, 16, true);
    w(36, 'data');
    v.setUint32(40, n * 2, true);
    for (let i = 0; i < n; i++) {
      const s = Math.max(-1, Math.min(1, ch[i]));
      v.setInt16(44 + i * 2, s < 0 ? s * 0x8000 : s * 0x7fff, true);
    }
    return new Blob([b], { type: 'audio/wav' });
  }
  // a take's waveform and channels, read once. A take with its voice on one side only gets a both-ears copy
  async function analyse(id) {
    if (known(id) || reading.has(id)) return;
    const t = TAKES.find((x) => x.id === id);
    if (!t || !(t.blob instanceof Blob)) return;
    reading.add(id);
    let r = null,
      m = null;
    try {
      const ab = await decode(await t.blob.arrayBuffer());
      if (!ab || !ab.length) throw new Error('empty');
      const per = ab.sampleRate / RATE,
        n = Math.max(1, Math.ceil(ab.length / per)),
        raw = new Float32Array(n),
        rms = [];
      for (let c = 0; c < ab.numberOfChannels; c++) {
        const d = ab.getChannelData(c);
        let sq = 0;
        for (let i = 0; i < n; i++) {
          const a = Math.floor(i * per),
            b = Math.min(d.length, Math.floor((i + 1) * per));
          let mx = raw[i];
          for (let j = a; j < b; j++) {
            const v = d[j] < 0 ? -d[j] : d[j];
            if (v > mx) mx = v;
            sq += d[j] * d[j];
          }
          raw[i] = mx;
        }
        rms.push(Math.sqrt(sq / Math.max(1, d.length)));
      }
      let top = 0;
      for (let i = 0; i < n; i++) if (raw[i] > top) top = raw[i];
      const p = new Uint8Array(n);
      if (top > 0) for (let i = 0; i < n; i++) p[i] = Math.round((255 * raw[i]) / top);
      // one side near silent and the other not: play the live side to both ears
      let side = null;
      if (rms.length >= 2) {
        const hi = Math.max(rms[0], rms[1]),
          lo = Math.min(rms[0], rms[1]);
        if (hi > 0.0015 && lo < hi * 0.03) side = rms[0] >= rms[1] ? 0 : 1;
      }
      r = { p, rate: RATE, dur: ab.duration, side, top }; // Q77 top: how loud its loudest moment really is (1 is full scale)
      if (side != null) m = wav(ab.getChannelData(side), ab.sampleRate);
    } catch (e) {
      r = { p: new Uint8Array(0), rate: RATE, dur: +t.len || 0, side: null, bad: true };
    }
    ext.set(id, r);
    if (m) mono.set(id, m);
    reading.delete(id);
    try {
      await xtx(['peaks', 'mono'], 'readwrite', (a, b) => {
        a.put(r, id);
        if (m) b.put(m, id);
      });
    } catch (e) {}
    RIBBONS.read(id);
  }
  async function forgetExtras(ids) {
    ids.forEach((id) => {
      ext.delete(id);
      mono.delete(id);
    });
    try {
      await xtx(['peaks', 'mono'], 'readwrite', (a, b) =>
        ids.forEach((id) => {
          a.delete(id);
          b.delete(id);
        })
      );
    } catch (e) {}
  }
  // what a take plays from: its both-ears copy if it has one, else the recording itself
  const blobFor = (t) => mono.get(t.id) || t.blob;

  /* ----- names and comments (with the song) ----- */
  const noteOf = (sg, id) => (sg && sg.takeNotes && sg.takeNotes[id]) || null;
  function noteFor(sg, id) {
    if (!sg.takeNotes || typeof sg.takeNotes !== 'object') sg.takeNotes = {};
    if (!sg.takeNotes[id]) sg.takeNotes[id] = {};
    return sg.takeNotes[id];
  }
  function tidyNote(sg, id) {
    const n = sg && sg.takeNotes && sg.takeNotes[id];
    if (!n) return;
    if (!n.name) delete n.name;
    if (n.comments && !n.comments.length) delete n.comments;
    if (!n.name && !n.comments) delete sg.takeNotes[id];
    if (!Object.keys(sg.takeNotes).length) delete sg.takeNotes;
  }
  const comments = (sg, id) => ((noteOf(sg, id) || {}).comments || []).slice();
  const songTakes = (sid) => TAKES.filter((t) => t.songId === sid); // oldest first
  // "Take 3 · Chorus": the take's number in the song, and where it was sung from
  function where(sg, t) {
    const i = t.o && hasLyrics(sg) ? occIdx(sg, t.o) : -1;
    return i < 0 ? '' : occLabel(sg, i);
  }
  function defName(sg, t) {
    const n = songTakes(t.songId).indexOf(t) + 1,
      w = where(sg, t),
      r = takeRung(t); // Q37: a ladder take is named by its rung
    return (r ? 'Ladder · ' + r.name : 'Take ' + (n || 1)) + (w ? ' · ' + w : '');
  }
  const nameOf = (sg, t) => (noteOf(sg, t.id) || {}).name || defName(sg, t);
  const fmt = (s) => {
    s = Math.max(0, Math.floor(s || 0));
    return Math.floor(s / 60) + ':' + String(s % 60).padStart(2, '0');
  };
  const lenOf = (t) => {
    const x = ext.get(t.id);
    return (x && x.dur > 0 ? x.dur : 0) || +t.len || 1;
  };

  /* ----- playing: the takes player (session.js) plays them; this follows it ----- */
  const loaded = (id) => !!(player && playingId === id);
  const isOn = (id) => takePlaying(id);
  const now = (id) => (loaded(id) ? player.currentTime || 0 : pos[id] || 0);
  function seekTo(id, t) {
    const t0 = TAKES.find((x) => x.id === id);
    if (!t0) return;
    t = Math.max(0, Math.min(lenOf(t0) - 0.05, t));
    pos[id] = t;
    prevT = t; // a jump or a scrub never pops comments up on the way
    if (loaded(id)) {
      try {
        player.currentTime = t;
      } catch (e) {}
    }
    paint();
  }
  function play(id) {
    const at = pos[id] || 0,
      t = TAKES.find((x) => x.id === id);
    if (loaded(id)) {
      if (player.paused) FW_KINDS[0].toggle();
      else player.pause();
      return;
    }
    // 3.20: a take that had finished starts again from 0:00
    playTake(id, t && at >= lenOf(t) - 0.15 ? 0 : at);
    prevT = at;
  }

  /* ----- the sheet ----- */
  const STAR = ICON.star,
    CMT = '<svg class="i" viewBox="0 0 24 24"><path d="M5 5h14v10h-7l-4 4v-4H5z"/></svg>',
    BACK5 =
      '<svg class="i" viewBox="0 0 24 24"><path d="M4 12a8 8 0 1 0 2.3-5.6"/><path d="M4 4v4h4"/><text x="12" y="15.5" text-anchor="middle" font-size="8" font-weight="700" fill="currentColor" stroke="none">5</text></svg>',
    FWD5 =
      '<svg class="i" viewBox="0 0 24 24"><path d="M20 12a8 8 0 1 1-2.3-5.6"/><path d="M20 4v4h-4"/><text x="12" y="15.5" text-anchor="middle" font-size="8" font-weight="700" fill="currentColor" stroke="none">5</text></svg>';
  // the page's place (U.tkp): {o?} the section it was opened from, if any; the song is U.songId
  const P = () => U.tkp || {};
  function listFor(sid, o) {
    const all = songTakes(sid),
      sec = o ? all.filter((t) => t.o === o) : null,
      on = tab || (o ? 'sec' : 'all');
    return { all, sec, on: sec ? on : 'all', list: (sec && on === 'sec' ? sec : all).slice().reverse() };
  }
  // Q70 All takes: one group per section with takes (in song order), and any takes without a section last ("Other
  // takes"). A take's group is its section's occurrence id, or '' for takes from no section (or one that's gone)
  const groupOf = (sg, t) => (t.o && hasLyrics(sg) && occIdx(sg, t.o) >= 0 ? t.o : '');
  function groupsFor(sg, list) {
    const by = new Map();
    list.forEach((t) => {
      const k = groupOf(sg, t),
        i = k ? occIdx(sg, k) : -1;
      if (!by.has(k)) by.set(k, { o: k, i, label: i < 0 ? 'Other takes' : occLabel(sg, i), takes: [] });
      by.get(k).takes.push(t);
    });
    return [...by.values()].sort((a, b) => (a.i < 0 ? 1e9 : a.i) - (b.i < 0 ? 1e9 : b.i));
  }
  const nTk = (n) => n + (n === 1 ? ' take' : ' takes');
  // Q70 a row is the parts kit's swipe row (39): swipe the front left for Star (orange) and Delete (red), tap one to
  // act; hold the front (46) for the take's menu (VS-055). Q78 a round play button in the song's colour, the take's
  // name, when and how long, its note, and its sound wave underneath, which fills as it plays
  function rowHTML(sg, t) {
    const cm = comments(sg, t.id),
      n = noteStr(t.note),
      nm = nameOf(sg, t),
      sub = takeWhen(t.created) + ' · ' + mmss(Math.round(lenOf(t)));
    return (
      '<div class="tkr pk-swipe" data-tk="' +
      t.id +
      '" data-own-gesture>' + // a swipe back never starts on a take (MAINTAINING › Motion › Card zoom)
      '<div class="pk-swipe-actions"><button class="pk-orange tkas" tabindex="-1" data-a="tkStar" data-k="' +
      t.id +
      '">' +
      STAR +
      (t.star ? 'Unstar' : 'Star') +
      '</button><button class="pk-red tkad" tabindex="-1" data-a="tkDel" data-k="' +
      t.id +
      '">' +
      ICON.trash +
      'Delete</button></div><div class="tkfg pk-swipe-front pk-hold" data-zk="tk:' +
      t.id +
      '" data-push><div class="takehd">' +
      bigPlay(t, 'tkplay', nm) +
      '<button class="tkhead" data-a="tkTap" data-k="' +
      t.id +
      '" aria-label="' +
      esc(nm) +
      ', ' +
      sub +
      '"><span class="tktx"><b class="lbl">' +
      esc(nm) +
      '</b><small>' +
      sub +
      '</small>' +
      (n ? '<small>' + esc(n) + '</small>' : '') +
      '</span><span class="tkic">' +
      (cm.length ? '<span class="tkcmn" aria-label="' + cm.length + ' comments">' + CMT + cm.length + '</span>' : '') +
      (t.star ? '<span class="tkstar" aria-label="Starred">' + STAR + '</span>' : chev) +
      '</span></button></div>' +
      takeWave(t) +
      '</div></div>'
    );
  }
  const bigPlay = (t, cls, nm, id) =>
    '<button' +
    (id ? ' id="' + id + '"' : '') +
    ' class="' +
    cls +
    (isOn(t.id) ? ' on' : '') +
    '" data-a="tkPlay" data-k="' +
    t.id +
    '" aria-label="' +
    (isOn(t.id) ? 'Pause' : 'Play') +
    (nm ? ' ' + esc(nm) : '') +
    '">' +
    (isOn(t.id) ? ICON.pause : ICON.play) +
    '</button>';
  // Q78 one take's own page (VS-117): the song's colour with its name, its sound wave (drag along it), its comments'
  // dots, the time and the player; under it Star, How it went and Share, its note, its comments, and the take before it
  function takePage() {
    const t = TAKES.find((x) => x.id === openId),
      sg = t && songById(t.songId);
    if (!sg) return '<h1>Take</h1><div class="grp"><div class="empty">This take was deleted.</div></div>';
    const nm = noteOf(sg, t.id) || {},
      cm = comments(sg, t.id),
      L = lenOf(t),
      cur = Math.min(L, now(t.id)),
      note = noteStr(t.note),
      before = beforeIt(t),
      fresh = P().fresh === t.id,
      dr = draft && draft.id === t.id ? draft : null;
    return (
      '<section class="flood tkpage">' +
      (renaming === t.id
        ? '<span class="tkrn"><input id="tkNameIn" class="tkni" maxlength="' +
          TK_NAME +
          '" value="' +
          esc(typed != null ? typed : nm.name || '') +
          '" placeholder="' +
          esc(defName(sg, t)) +
          '" enterkeyhint="done" autocomplete="off" aria-label="Take name"><button class="tknx" data-a="tkNameClear" aria-label="Clear">' +
          SGI.xc +
          '</button><button class="lnkbtn tknd" data-a="tkNameDone">Done</button></span>'
        : '<h1><button class="tkname" data-a="tkRename" data-k="' +
          t.id +
          '" aria-label="' +
          esc(nameOf(sg, t)) +
          '. Tap to rename">' +
          esc(nameOf(sg, t)) +
          '</button></h1>') +
      '<p class="tkabout">' +
      [nm.name ? esc(defName(sg, t)) : '', esc(songTitle(sg)), takeWhen(t.created), mmss(Math.round(L))].filter(Boolean).join(' · ') +
      '</p><div class="tkwave" id="tkWave" data-own-gesture role="slider" tabindex="0" aria-label="Take position" aria-valuemin="0" aria-valuemax="' +
      Math.round(L) +
      '" aria-valuenow="' +
      Math.round(cur) +
      '" aria-valuetext="' +
      fmt(cur) +
      ' of ' +
      fmt(L) +
      '"><voice-ribbon id="pg-' +
      t.id +
      '" place="takePage" of="' +
      t.id +
      '"></voice-ribbon></div><div class="tkdots">' +
      cm
        .map(
          (c, i) =>
            '<button class="tkdot" data-a="tkCJump" data-v="' +
            i +
            '" style="left:' +
            Math.min(100, (c.t / L) * 100).toFixed(2) +
            '%" aria-label="Comment at ' +
            fmt(c.t) +
            '"></button>'
        )
        .join('') +
      '</div><div class="tktimes"><span id="tkEl">' +
      fmt(cur) +
      '</span><span class="tkpop" id="tkPop" aria-live="polite"></span><span id="tkRm">−' +
      fmt(Math.max(0, L - cur)) +
      '</span></div><div class="tktr"><button class="tkb" data-a="tkSkip" data-v="-5" aria-label="Back 5 seconds">' +
      BACK5 +
      '</button>' +
      bigPlay(t, 'tkbig', '', 'tkPP') +
      '<button class="tkb" data-a="tkSkip" data-v="5" aria-label="Forward 5 seconds">' +
      FWD5 +
      '</button></div>' +
      STAGE_EDGE +
      '</section><div class="tkbtns"><button class="sgpill tkstb' +
      (t.star ? ' on' : '') +
      '" data-a="tkStar" data-k="' +
      t.id +
      '" aria-pressed="' +
      !!t.star +
      '" aria-label="' +
      (t.star ? 'Unstar' : 'Star') +
      ' take">' +
      STAR +
      (t.star ? 'Starred' : 'Star') +
      '</button><button class="sgpill" data-a="takeNote" data-k="' +
      t.id +
      '">' +
      ICON.pen +
      'How it went</button><button class="sgpill" data-a="shareTake" data-k="' +
      t.id +
      '">' +
      ICON.share +
      'Share</button></div>' +
      (note ? '<button class="tknote" data-a="takeNote" data-k="' + t.id + '">' + esc(note) + '</button>' : '') +
      '<h2 class="sech">Comments</h2>' +
      (cm.length
        ? '<div class="tkcl">' +
          cm
            .map(
              (c, i) =>
                '<button class="tkcm" data-a="tkCJump" data-v="' +
                i +
                '" data-ci="' +
                i +
                '"><span class="tkct">' +
                fmt(c.t) +
                '</span><span class="tkcx">' +
                esc(c.text) +
                '</span></button>'
            )
            .join('') +
          '</div>'
        : '') +
      // the comment field: the time is locked the moment typing starts
      '<div class="tkcf"><span class="tkstamp" id="tkStamp" role="button" tabindex="0" data-a="tkStamp"' +
      (dr && dr.t != null ? '' : ' hidden') +
      '>at ' +
      fmt(dr && dr.t != null ? dr.t : 0) +
      '</span><input id="tkCIn" class="tkci" maxlength="' +
      TK_TEXT +
      '" placeholder="Add a comment" enterkeyhint="send" autocomplete="off" value="' +
      esc(dr ? dr.text : '') +
      '" aria-label="Add a comment at the playhead"><button class="lnkbtn tkpost" data-a="tkPost"' +
      (dr && dr.text.trim() ? '' : ' disabled') +
      '>' +
      (dr && dr.edit != null ? 'Save' : 'Post') +
      '</button></div><p class="tkhint" id="tkHint"' +
      (dr && dr.t != null ? '' : ' hidden') +
      '>Time locked when you started typing. Tap it to change.</p><div class="tknudge" id="tkNudge"' +
      (dr && dr.nudge ? '' : ' hidden') +
      '><button class="sgpill sm" data-a="tkNudge" data-v="-1">−1 s</button><button class="sgpill sm" data-a="tkNudge" data-v="1">+1 s</button><button class="sgpill sm" data-a="tkNudge" data-v="now">Use current time</button></div>' +
      (cm.length || (dr && dr.t != null)
        ? ''
        : '<p class="foot">Pin a note to a moment, such as “breathe before the high note”.</p>') +
      (fresh ? '<p class="foot tkfresh">Listen again tomorrow. A take is easier to judge after a break.</p>' : '') +
      (before ? '<h2 class="sech">Compare with</h2><div class="tklist">' + rowHTML(sg, before) + '</div>' : '')
    );
  }
  // the take before it, from the same section if there is one
  function beforeIt(t) {
    const l = songTakes(t.songId),
      old = l.slice(0, l.indexOf(t)).reverse();
    return old.find((x) => (x.o || '') === (t.o || '')) || old[0] || null;
  }
  function sheet(sd, which) {
        if (which === 'sgReview') return reviewSheet();
    const sg = songById(sd.k);
    if (!sg) return '';
    if (which === 'sgTakeMenu' || which === 'sgTakeDel' || which === 'sgCmtMenu') {
      const t = TAKES.find((x) => x.id === sd.t);
      if (!t) return '';
      if (which === 'sgTakeMenu')
        return choiceSheet( // Q41 (D07) the parts kit's action sheet
          esc(nameOf(sg, t)),
          '<div class="grp"><button class="row" data-a="tkStar" data-k="' +
            t.id +
            '"><span class="lbl acc">' +
            (t.star ? 'Unstar' : 'Star') +
            '</span></button><button class="row" data-a="tkMenuRename" data-k="' +
            t.id +
            '"><span class="lbl acc">Rename</span></button><button class="row" data-a="tkMenuNote" data-k="' +
            t.id +
            '"><span class="lbl acc">How it went</span></button><button class="row" data-a="tkDel" data-k="' +
            t.id +
            '"><span class="lbl dng">Delete</span></button></div>',
          'Take options'
        );
      if (which === 'sgTakeDel') {
        const n = comments(sg, t.id).length;
        return confirmSheet(
          'Delete this take?',
          esc(nameOf(sg, t)) +
            ' (' +
            mmss(Math.round(lenOf(t))) +
            ')' +
            (n ? ' and its ' + (n === 1 ? 'comment' : n + ' comments') : '') +
            ' will be deleted from this ' +
            deviceName() +
            '. Copies you saved to Files stay. This can’t be undone.',
          'Delete take',
          'tkDelYes',
          t.id
        );
      }
      const c = comments(sg, t.id)[sd.c];
      if (!c) return '';
      return choiceSheet( // Q41 (D07) the parts kit's action sheet
        'Comment at ' + fmt(c.t),
        '<p class="note">' +
          esc(c.text) +
          '</p><div class="grp"><button class="row" data-a="tkCEdit"><span class="lbl acc">Edit</span></button><button class="row" data-a="tkCDel"><span class="lbl dng">Delete</span></button></div>',
        'Comment options'
      );
    }
    return '';
  }
  // Q70 the Takes page (VS-115): its large title, "River Song · 6 takes", from a section the kit's segmented control
  // (23), then the takes: a section's own list, or All takes under one header per section (kit 36 and 35)
  function page() {
    const sg = songById(U.songId);
    if (onTake()) return takePage();
    if (!sg) return '<h1>Takes</h1><div class="grp"><div class="empty">This song was deleted.</div></div>';
    const o = P().o,
      L = listFor(sg.id, o),
      secName = o && hasLyrics(sg) && occIdx(sg, o) >= 0 ? occLabel(sg, occIdx(sg, o)) : null;
    let h =
      '<h1 class="pk-large-title">Takes</h1><p class="tksub">' + esc(songTitle(sg)) + ' · ' + nTk(L.all.length) + '</p>';
    if (L.sec && secName)
      h +=
        '<div class="seg pk-seg wide tkseg" role="tablist"><span class="pk-seg-ind" aria-hidden="true"></span><button role="tab" data-a="tkTab" data-v="sec" class="' +
        (L.on === 'sec' ? 'on' : '') +
        '" aria-selected="' +
        (L.on === 'sec') +
        '">' +
        esc(secName) +
        ' · ' +
        L.sec.length +
        '</button><button role="tab" data-a="tkTab" data-v="all" class="' +
        (L.on === 'all' ? 'on' : '') +
        '" aria-selected="' +
        (L.on === 'all') +
        '">All takes · ' +
        L.all.length +
        '</button></div>';
    if (!L.list.length)
      return (
        h +
        '<p class="note tkempty">' +
        (L.on === 'sec' ? 'No takes for this section yet.' : 'No takes yet. Tap a section of the lyrics to record it.') +
        '</p>'
      );
    const list = (ts) => '<div class="tklist">' + ts.map((t) => rowHTML(sg, t)).join('') + '</div>';
    if (L.on === 'sec') h += '<div class="tkgh">' + nTk(L.list.length) + '</div>' + list(L.list);
    else
      groupsFor(sg, L.list).forEach((g) => {
        h +=
          '<div class="tkgh" data-o="' +
          esc(g.o) +
          '">' +
          esc(g.label) +
          ' · ' +
          nTk(g.takes.length) +
          '</div>' +
          list(g.takes);
      });
    return (
      h +
      '<p class="pk-section-foot tkfoot">Every take is kept. Open one for its comments, swipe it left to star or delete it, or hold it for more.</p>'
    );
  }
  // Q70 the page's dock: in a section's view, Record again (the app's tinted glass capsule, the kit's press: parts 12,
  // 13), and on a take you've just recorded (Q78)
  function dock() {
    const sg = songById(U.songId),
      o = P().o;
    if (!sg || !o || !hasLyrics(sg) || occIdx(sg, o) < 0 || (onTake() ? P().fresh !== openId : listFor(sg.id, o).on !== 'sec')) return '';
    const n = songTakes(sg.id).filter((t) => t.o === o).length;
    return (
      '<button class="cta glass tinted tkagain" data-a="tkAgain" data-k="' +
      o +
      '">' +
      SGI.mic +
      (n ? 'Record again' : 'Record') +
      '</button>'
    );
  }
  function reviewSheet() {
    const list = TAKES.filter((t) => !t.star && !comments(songById(t.songId), t.id).length).sort(
      (a, b) => a.created - b.created
    );
    if (!list.length)
      return sheetWrap(
        'Review old takes',
        '<p class="note">Nothing to review. Starred takes and takes with comments never appear here.</p>'
      );
    return sheetWrap(
      'Review old takes',
      '<p class="note">Takes with no star and no comments, oldest first. The app never deletes a take by itself.</p><div class="grp">' +
        list
          .map((t) => {
            const sg = songById(t.songId);
            return (
              '<div class="row tkrv"><button class="ibtn acc" data-a="playTake" data-k="' +
              t.id +
              '" aria-label="' +
              (isOn(t.id) ? 'Pause' : 'Play') +
              ' take">' +
              (isOn(t.id) ? ICON.pause : ICON.play) +
              '</button><span class="lbl">' +
              esc(sg ? songTitle(sg) : 'Deleted song') +
              '<small>' +
              esc(sg ? nameOf(sg, t) : 'Take') +
              ' · ' +
              takeWhen(t.created) +
              ' · ' +
              mmss(Math.round(lenOf(t))) +
              '</small></span><button class="ibtn dng" data-a="tkRvDel" data-k="' +
              t.id +
              '" aria-label="Delete take">' +
              ICON.trash +
              '</button></div>'
            );
          })
          .join('') +
        '</div>'
    );
  }
  // the Takes button beside a song's title (shown by default; opens All takes). Q70: a door that pushes the Takes
  // page on iPhone (zooms on iPad and Mac, MAINTAINING › Motion › The door rule)
  function headBtn(sg) {
    const n = songTakes(sg.id).length;
    return (
      '<button class="sgtkb" data-zk="tk:' +
      sg.id +
      '" data-push data-a="tkOpenAll" data-k="' +
      sg.id +
      '" aria-label="Takes, ' +
      n +
      '">' +
      SGI.mic +
      'Takes · ' +
      n +
      '</button>'
    );
  }
  // Settings › Storage
  function storageRows() {
    const size = TAKES.reduce((a, t) => a + (+t.size || 0), 0);
    return (
      '<button class="row" data-a="sheet" data-v="storage"><span class="lbl">Recordings</span><span class="mut">' +
      TAKES.length +
      (TAKES.length === 1 ? ' take' : ' takes') +
      ' · ' +
      (size / 1048576).toFixed(1) +
      ' MB</span>' +
      chev +
      '</button><button class="row" data-a="tkReview"><span class="lbl acc">Review old takes</span>' +
      chev +
      '</button>'
    );
  }

  /* ----- drawing in place (nothing is redrawn while it plays) ----- */
  const onTake = () => U.view === 'sgtake',
    onPage = () => U.view === 'sgtakes' || onTake();
  const shown = () => onTake() && !!openId && !!$('tkWave');
  const inPlace = () => onPage() && !!document.querySelector('#app :is(.tkr, .tkpage)');
  function paint() {
    document.querySelectorAll('#app .tkr').forEach((r) => {
      const id = r.dataset.tk,
        b = r.querySelector('.tkplay'),
        w = r.querySelector('voice-ribbon');
      face(b, isOn(id));
      if (w && !loaded(id)) w.style.removeProperty('--p');
    });
    const t = onTake() && TAKES.find((x) => x.id === openId);
    if (!t) return;
    const L = lenOf(t),
      cur = Math.min(L, now(t.id)),
      el = $('tkEl'),
      rm = $('tkRm'),
      wv = $('tkWave'),
      pe = $('tkPop');
    if (el) el.textContent = fmt(cur);
    if (rm) rm.textContent = '−' + fmt(Math.max(0, L - cur));
    if (wv) {
      wv.setAttribute('aria-valuenow', Math.round(cur));
      wv.setAttribute('aria-valuetext', fmt(cur) + ' of ' + fmt(L));
      wv.firstElementChild.style.setProperty('--p', ((cur / L) * 100).toFixed(2) + '%');
    }
    face($('tkPP'), isOn(t.id));
    if (pe) {
      const v = pop && Date.now() < pop.until ? pop.text : '';
      if (pe.textContent !== v) {
        pe.textContent = v;
        pe.classList.toggle('on', !!v);
      }
    }
  }
  // a play button shows whether its take is playing
  function face(b, on) {
    if (!b || b.classList.contains('on') === on) return;
    b.classList.toggle('on', on);
    b.innerHTML = on ? ICON.pause : ICON.play;
    b.setAttribute('aria-label', b.getAttribute('aria-label').replace(/^(Play|Pause)/, on ? 'Pause' : 'Play'));
  }
  // every frame while a take plays: comments pop up as the playhead passes them (not when it jumps past)
  function frame(p) {
    const cur = p.currentTime || 0;
    if (playingId != null) pos[playingId] = cur;
    if (!openId || !loaded(openId)) return;
    const sg = songById((TAKES.find((x) => x.id === openId) || {}).songId);
    if (cur > prevT && cur - prevT < 0.6) {
      const hit = comments(sg, openId)
        .filter((c) => c.t > prevT && c.t <= cur)
        .pop();
      if (hit) pop = { text: fmt(hit.t) + '  ' + hit.text, until: Date.now() + 2000 };
    }
    prevT = cur;
    paint();
  }
  function show(text, ms) {
    ms = ms || 2000;
    pop = { text, until: Date.now() + ms };
    paint();
    setTimeout(paint, ms + 50);
  }
  // Q70 open the Takes page (VS-115) on a song: from a section (o) on that section's view, else on All takes; or on
  // one take's own page (Q78, id), not playing. Doors with a card push (or zoom) from it; Search, Today's Latest take and the
  // floating window land on the page pushed over the song page, so Back goes to the song page
  function open(sid, o, id, more) {
    const sg = songById(sid);
    if (!sg) return;
    more = more || {};
    tab = o && !more.all ? 'sec' : 'all';
    openId = id || null;
    dropName();
    draft = null;
    if (more.push && !MQ.reg.matches && !onPage()) ZOOM.armPush('tk:' + (id || sid));
    if (U.sEdit) sgEndEdit(true);
    go(() => {
      if (more.sRet !== undefined) U.sRet = more.sRet;
      if (U.songId !== sid) {
        U.sSec = null;
        U.sMode = 'practise';
      }
      U.tab = 'songs';
      U.songId = sid;
      U.view = id ? 'sgtake' : 'sgtakes';
      U.sheet = null;
      U.sd = {};
      U.tkp = { o: o || null, fresh: more.fresh || null, id: id || null };
    });
    if (more.y != null) window.scrollTo(0, more.y);
  }
  // Q78 one take's own page, from a row of the Takes page (its card pushes, or zooms on iPad and Mac)
  function openTake(id) {
    go(() => {
      openId = id;
      dropName();
      if (draft && draft.id !== id) draft = null;
      U.view = 'sgtake';
      U.tkp = Object.assign({}, P(), { id });
      U.sheet = null;
      U.sd = {};
    });
  }
  // 3.22 Search (Q70: and Today's Latest take): this take's own page (Q78), not playing, over All takes. For a
  // comment, the playhead goes to its time and the comment shows for a few seconds
  function openAt(id, at, from) {
    const t = TAKES.find((x) => x.id === id);
    if (!t || !songById(t.songId)) return;
    open(t.songId, null, id, { push: from !== 'find', sRet: from || null }); // Search's row zooms (its own card)
    if (at != null && isFinite(at)) {
      seekTo(id, at);
      const c = comments(songById(t.songId), id).find((x) => Math.abs(x.t - at) < 0.05);
      if (c) show(fmt(c.t) + '  ' + c.text, 3500);
    }
  }
  // Q70 Back (and swipe back) from the page: the song page, where it was (the push's stack keeps its scroll). Q78 from
  // one take's page: the Takes page
  function leave(then) {
    const sid = U.songId;
    if (onTake() && !then)
      return go(() => {
        openId = null;
        dropName();
        draft = null;
        U.view = 'sgtakes';
        U.tkp = Object.assign({}, P(), { id: null });
        U.sheet = null;
        U.sd = {};
      });
    go(() => {
      U.tab = 'songs';
      U.view = 'lyr';
      U.songId = sid;
      U.sheet = null;
      U.sd = {};
    });
    if (then) then();
  }
  // where the page is, for the floating window to come back to (window.js)
  const place = () => ({ tkp: Object.assign({}, P()), tab, open: openId });
  function back2(p) {
    if (!p) return;
    tab = p.tab || null;
    openId = U.view === 'sgtake' ? p.open || null : null;
    U.tkp = Object.assign({}, P(), { id: openId });
  }
  // after every redraw: the take's place, and the field being typed in. Q70: leaving the page lets go of
  // what it held, and a paused take stops (a playing one carries on, in the floating window)
  let was = false;
  function after() {
    if (!onPage()) {
      if (was) {
        was = false;
        openId = null;
        tab = null;
        dropName();
        draft = null;
        if (playingId != null && !takePlaying(playingId)) stopPlayback();
      }
      return;
    }
    was = true;
    if (U.sheet) return;
    // the take was deleted: back to the list
    if (onTake() && !TAKES.some((t) => t.id === openId)) return leave();
    paint();
    if (renaming) {
      const i = $('tkNameIn');
      if (i && document.activeElement !== i) {
        i.focus();
        i.setSelectionRange(i.value.length, i.value.length);
      }
    }
    if (draft && draft.focus) {
      const i = $('tkCIn');
      if (i) {
        i.focus();
        i.setSelectionRange(i.value.length, i.value.length);
      }
      draft.focus = false;
    }
  }
  function stopped() {
    if (playingId == null && inPlace()) paint();
  }

  /* ----- comments: the time locks on the first character ----- */
  document.addEventListener('input', (e) => {
    const i = e.target;
    if (i.id === 'sgLyr') {
      // the + sheet's button: Save song with no lyrics (Add media), Next to label them
      const b = document.querySelector('#layer [data-a=sgSplit]'),
        d = U.sDraft;
      if (b && d && !d.forId && d.mode !== 'manual' && d.media) b.textContent = i.value.trim() ? 'Next' : 'Save song';
      return;
    }
    if (i.id === 'tkNameIn') return void (typed = i.value);
    if (i.id !== 'tkCIn' || !openId) return;
    const v = i.value;
    if (!draft || draft.id !== openId) draft = { id: openId, text: '', t: null, edit: null, nudge: false };
    draft.text = v;
    if (v && draft.t == null) draft.t = Math.round(now(openId) * 10) / 10;
    if (!v && draft.edit == null) {
      draft.t = null; // clearing the field lets go of the time
      draft.nudge = false;
    }
    stampPaint();
  });
  function stampPaint() {
    const st = $('tkStamp'),
      hi = $('tkHint'),
      nu = $('tkNudge'),
      po = document.querySelector('#app [data-a=tkPost]'),
      on = !!(draft && draft.t != null);
    if (st) {
      st.hidden = !on;
      if (on) st.textContent = 'at ' + fmt(draft.t);
    }
    if (hi) hi.hidden = !on;
    if (nu) nu.hidden = !(on && draft.nudge);
    if (po) po.disabled = !(draft && draft.text.trim());
  }
  document.addEventListener('keydown', (e) => {
    if (!KEYS.enter(e)) return; // not while composing text (Q13)
    if (e.target.id === 'tkCIn') {
      e.preventDefault();
      post();
    } else if (e.target.id === 'tkNameIn') {
      e.preventDefault();
      nameDone();
    }
  });
  document.addEventListener('focusout', (e) => {
    if (e.target.id === 'tkNameIn')
      setTimeout(() => renaming && !document.activeElement.closest('.tkrn') && nameDone(), 0);
  });
  // Q65 Clear and Done keep the field focused: Safari on a Mac doesn't focus a clicked button, so the blur above saved
  // and redrew the row between the button going down and coming up, and Clear's click was lost
  document.addEventListener('mousedown', (e) => {
    if (e.target.closest && e.target.closest('.tkrn button')) e.preventDefault();
  });
  function post() {
    if (!draft || draft.id !== openId) return;
    const text = draft.text.trim().slice(0, TK_TEXT),
      t = TAKES.find((x) => x.id === openId),
      sg = t && songById(t.songId);
    if (!text || !sg) return;
    const n = noteFor(sg, t.id);
    n.comments = n.comments || [];
    const c = { t: Math.max(0, Math.min(lenOf(t), draft.t == null ? now(t.id) : draft.t)), text };
    c.t = Math.round(c.t * 10) / 10;
    if (draft.edit != null && n.comments[draft.edit]) n.comments[draft.edit] = c;
    else n.comments.push(c);
    n.comments.sort((a, b) => a.t - b.t);
    if (n.comments.length > TK_MAXC) n.comments.length = TK_MAXC;
    save();
    draft = null;
    rerender();
  }
  // the typed name saved, with the field left open (Q85: when the app is hidden)
  function keepName() {
    const id = renaming,
      t = id && typed != null && TAKES.find((x) => x.id === id),
      sg = t && songById(t.songId);
    if (!sg) return;
    const v = typed.trim().slice(0, TK_NAME),
      n = noteFor(sg, id);
    if (v && v !== defName(sg, t)) n.name = v;
    else delete n.name; // empty: back to "Take 3 · Chorus"
    tidyNote(sg, id);
    save();
  }
  // renaming ends, keeping what was typed
  function dropName() {
    keepName();
    renaming = typed = null;
  }
  function nameDone() {
    if (!renaming) return;
    dropName();
    rerender();
  }

  /* ----- deleting and starring ----- */
  async function del(id) {
    const t = TAKES.find((x) => x.id === id),
      sg = t && songById(t.songId);
    if (playingId === id) stopPlayback();
    await delTake(id);
    if (sg && sg.takeNotes) {
      delete sg.takeNotes[id];
      if (!Object.keys(sg.takeNotes).length) delete sg.takeNotes;
      save();
    }
    forgetExtras([id]);
    await refreshTakes();
  }
  // a song's takes are going (the song was deleted)
  function forgetSong(sg) {
    if (sg) delete sg.takeNotes;
  }
  async function star(id) {
    const t = TAKES.find((x) => x.id === id);
    if (!t) return;
    t.star = !t.star;
    await putTake(t);
    await refreshTakes();
    toast(t.star ? 'Starred' : 'Unstarred');
  }

  /* ----- fingers: scrub the waveform; swipe or hold a row ----- */
  function scrubAt(x) {
    const wv = $('tkWave'),
      t = TAKES.find((y) => y.id === openId);
    if (!wv || !t) return;
    const r = wv.getBoundingClientRect();
    seekTo(openId, (Math.max(0, Math.min(r.width, x - r.left)) / Math.max(1, r.width)) * lenOf(t));
  }
  document.addEventListener('pointerdown', (e) => {
    if (!onPage() || U.sheet || e.button > 0) return;
    const wv = e.target.closest && e.target.closest('#tkWave');
    if (!wv) return;
    e.preventDefault();
    scrub = { id: e.pointerId };
    try {
      wv.setPointerCapture(e.pointerId);
    } catch (x) {}
    wv.classList.add('drag');
    scrubAt(e.clientX); // follows the finger at once
  });
  document.addEventListener('pointermove', (e) => {
    if (scrub && e.pointerId === scrub.id) scrubAt(e.clientX);
  });
  const endPtr = (e) => {
    if (!scrub || e.pointerId !== scrub.id) return;
    scrub = null;
    document.querySelectorAll('#tkWave.drag').forEach((w) => w.classList.remove('drag'));
  };
  document.addEventListener('pointerup', endPtr);
  document.addEventListener('pointercancel', endPtr);
  // Q70 hold a take (the parts kit's long-press, 46: it lifts from 200 ms, pk:hold at 700 ms, and the kit keeps the
  // hold from also being a tap): Star or Unstar · Rename · Delete (VS-055)
  document.addEventListener('pk:hold', (e) => {
    const row = e.target.closest && e.target.closest('#app .tkr');
    if (!row || !onPage() || U.sheet) return;
    const t = TAKES.find((x) => x.id === row.dataset.tk);
    if (!t) return;
    U.sheet = 'sgTakeMenu';
    U.sd = { k: t.songId, t: t.id };
    rerender();
  });
  let heldAt = 0;
  // the release after holding a comment isn't a tap on the menu that opened
  document.addEventListener(
    'click',
    (e) => {
      if (Date.now() - heldAt < 400) {
        e.stopPropagation();
        e.preventDefault();
      }
    },
    true
  );
  function askDel(id) {
    const t = TAKES.find((x) => x.id === id);
    if (!t) return;
    const r = U.sheet === 'sgReview' ? { sheet: U.sheet, sd: Object.assign({}, U.sd || {}) } : null;
    U.sheet = 'sgTakeDel';
    U.sd = { k: t.songId, t: id, ret: r };
    rerender();
  }
  // the sheet a menu or confirmation came from (on the page: none, back to the page)
  function back() {
    const r = (U.sd || {}).ret;
    if (r && r.sheet) {
      U.sheet = r.sheet;
      U.sd = r.sd || {};
    } else {
      U.sheet = null;
      U.sd = {};
    }
    rerender();
  }

  /* ----- actions (data-a="tk…") ----- */
  Object.assign(SG_ACT, {
    // Q70 the doors on the song page: Takes · n beside the title (All takes) and a section's "3 takes" pill (VS-009)
    tkOpenAll(el, v, k) {
      if (rec) return toast('Stop recording first');
      open(k || U.songId, null);
    },
    sgTakes(el, v, k) {
      const sg = songShown();
      if (!sg || rec) return;
      open(sg.id, k);
    },
    tkBack() {
      leave();
    },
    // Record again (a section's view): back to the song page with that section selected, and the take starts there
    tkAgain(el, v, k) {
      const sid = U.songId,
        o = k;
      if (!songById(sid) || rec) return;
      U.sSec = o;
      leave(() => {
        if (songShown() && songShown().id === sid) startRec({ songId: sid, o });
      });
    },
    tkTab(el, v) {
      tab = v === 'sec' ? 'sec' : 'all';
      segPick(el);
      openId = null;
      rerender();
    },
    tkTap(el, v, k) {
      openTake(k);
    },
    tkPlay(el, v, k) {
      play(k);
    },
    // Q78 the ⋯ on a take's page: the menu a held row gives (VS-055)
    tkMenu() {
      const t = TAKES.find((x) => x.id === openId);
      if (!t) return;
      U.sheet = 'sgTakeMenu';
      U.sd = { k: t.songId, t: t.id };
      rerender();
    },
    tkMenuNote(el, v, k) {
      U.noteOpen = null;
      U.sheet = 'takeNote';
      U.sd = { k };
      rerender();
    },
    tkSkip(el, v) {
      if (!openId) return;
      seekTo(openId, now(openId) + +v);
    },
    tkStar(el, v, k) {
      const wasMenu = U.sheet === 'sgTakeMenu';
      star(k).then(() => {
        if (wasMenu) back();
        else rerender();
        const b = document.querySelector('#app .tkstb.on');
        if (b) DET.starPop(b);
      });
    },
    tkDel(el, v, k) {
      askDel(k);
    },
    tkDelYes(el, v, k) {
      del(k).then(() => {
        back();
        toast('Take deleted');
      });
    },
    tkRvDel(el, v, k) {
      askDel(k);
    },
    tkMenuRename(el, v, k) {
      U.sheet = null;
      U.sd = {};
      dropName();
      renaming = k;
      if (openId === k) return rerender();
      openTake(k);
      renaming = k;
      rerender();
    },
    tkRename(el, v, k) {
      dropName();
      renaming = k;
      rerender();
    },
    tkNameClear() {
      const i = $('tkNameIn');
      if (i) {
        i.value = typed = '';
        i.focus();
      }
    },
    tkNameDone() {
      nameDone();
    },
    tkStamp() {
      if (!draft || draft.t == null) return;
      draft.nudge = !draft.nudge;
      stampPaint();
    },
    tkNudge(el, v) {
      if (!draft || draft.t == null) return;
      const t = TAKES.find((x) => x.id === draft.id);
      draft.t =
        v === 'now'
          ? Math.round(now(draft.id) * 10) / 10
          : Math.max(0, Math.min(t ? lenOf(t) : 1e9, Math.round((draft.t + +v) * 10) / 10));
      stampPaint();
      const i = $('tkCIn');
      if (i) i.focus();
    },
    tkPost() {
      post();
    },
    tkCJump(el, v) {
      const t = TAKES.find((x) => x.id === openId),
        c = t && comments(songById(t.songId), t.id)[+v];
      if (!c) return;
      seekTo(openId, c.t);
      show(fmt(c.t) + '  ' + c.text);
    },
    tkCEdit() {
      const sd = U.sd || {},
        t = TAKES.find((x) => x.id === sd.t),
        c = t && comments(songById(t.songId), t.id)[sd.c];
      if (c) {
        openId = t.id;
        draft = { id: t.id, text: c.text, t: c.t, edit: sd.c, nudge: false, focus: true };
      }
      back();
    },
    tkCDel() {
      const sd = U.sd || {},
        t = TAKES.find((x) => x.id === sd.t),
        sg = t && songById(t.songId),
        n = sg && noteOf(sg, t.id);
      if (n && n.comments && n.comments[sd.c]) {
        n.comments.splice(sd.c, 1);
        tidyNote(sg, t.id);
        save();
        toast('Comment deleted');
      }
      back();
    },
    tkReview() {
      U.sheet = 'sgReview';
      U.sd = {};
      rerender();
    },
  });
  // hold a comment: Edit · Delete
  let ch = null;
  document.addEventListener('pointerdown', (e) => {
    const b = e.target.closest && e.target.closest('#app .tkcm');
    if (!b) return;
    const t = TAKES.find((x) => x.id === openId);
    if (!t) return;
    ch = {
      x: e.clientX,
      y: e.clientY,
      done: false,
      t: setTimeout(() => {
        ch.done = true;
        U.sheet = 'sgCmtMenu';
        U.sd = { k: t.songId, t: t.id, c: +b.dataset.ci };
        rerender();
      }, 500),
    };
  });
  document.addEventListener('pointermove', (e) => {
    if (ch && !ch.done && Math.hypot(e.clientX - ch.x, e.clientY - ch.y) > 10) {
      clearTimeout(ch.t);
      ch = null;
    }
  });
  ['pointerup', 'pointercancel'].forEach((ty) =>
    document.addEventListener(ty, () => {
      if (!ch) return;
      if (ch.done)
        heldAt = Date.now(); // the click after the hold (if any) is swallowed above
      else clearTimeout(ch.t);
      ch = null;
    })
  );

  return {
    load,
    analyse,
    blobFor,
    sheet,
    page,
    dock,
    open,
    place,
    back2,
    headBtn,
    storageRows,
    after,
    paint,
    frame,
    stopped,
    inPlace,
    forgetExtras,
    forgetSong,
    del,
    keepName,
    // tests
    state: () => ({
      open: openId,
      tab,
      renaming,
      draft: draft ? Object.assign({}, draft) : null,
      pop: pop && Date.now() < pop.until ? pop.text : '',
    }),
    ext: (id) => (ext.get(id) ? Object.assign({}, ext.get(id), { p: null, n: ext.get(id).p.length }) : null),
    hasMono: (id) => mono.has(id),
    nameOf: (id) => {
      const t = TAKES.find((x) => x.id === id);
      return t ? nameOf(songById(t.songId), t) : '';
    },
    // Q20: its name if it has one, else "Take N" (its number in the song), for rows under a section's heading; Q37:
    // a ladder take is "Ladder · Lip trill" and so on
    short: (id) => {
      const t = TAKES.find((x) => x.id === id);
      if (!t) return 'Take';
      const sg = songById(t.songId);
      const r = takeRung(t);
      return (noteOf(sg, t.id) || {}).name || (r ? 'Ladder · ' + r.name : 'Take ' + (songTakes(t.songId).indexOf(t) + 1 || 1));
    },
    // Q77: takes on the page not read yet (after a restore, say) are read now, not at the next launch
    waiting: (id) => !known(id) && !reading.has(id),
    catchUp: backlog,
    // Q77: its true loudest level, or null if it was read before that was kept
    top: (id) => {
      const x = ext.get(id);
      return x && x.top != null ? x.top : null;
    },
    // Q20: its waveform's peaks (0–255, 50 a second) once read, for the rows' small waveforms
    peaks: (id) => {
      const x = ext.get(id);
      return x && !x.bad && x.p && x.p.length ? x.p : null;
    },
    now,
    seekTo,
    shown,
    openAt,
  };
})();
