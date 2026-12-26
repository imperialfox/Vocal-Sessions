/* ===== Time from the sheet (Q75, song hub phase 2b) =====
   On a song that's lined up with its track (lineup.js), the sheet's words time the lyrics (MAINTAINING › The timing
   guard › From the sheet). Offered, never silent, and your own timing always wins unless you pick the sheet's.
   - SHEETTIME.match(sg): each lyric line's first sung word on the sheet: {mode, at: [{tick, sure}|null]}, in ckLines
     order. No times and no line-up in it, so it can be tested on its own.
       1. The syllables as words (MELODY.printWords) and the lyrics as words, in running order.
       2. Lines whose words come once in the lyrics and once in the print are locked in place, in order. A chorus
          missing from one side then can't take another chorus's place.
       3. Between the locks, word by word, in order (one best path): exact words count most, near spellings and two
          pieces that make one word less, little words little; words side by side on both count a bit more, and so
          does a printed section name that agrees with the lyric's label.
       4. A line counts only with enough of its words together: FS_WORDS of them, or FS_SHARE of the line.
       5. With no words on the sheet: section names only, matched by kind in running order.
   - SHEETTIME.time(id): works out the times through MAP and offers them as one ckWrite, source 'sheet', with the
     preview (VS-114) and one Undo.
   - SHEETTIME.differs(sg): lines you (or a marker) placed more than FS_OFF from the sheet, for Check timing. */
const FS_WORDS = 2, // words of a line that must match…
  FS_SHARE = 0.45, // …or this share of it (decision 5)
  FS_OFF = 0.5, // s: yours and the sheet's differ
  FS_LOOSE = 5, // words: matches further apart than this on the sheet (beyond the lyrics' own gap) aren't one line
  FS_CELLS = 6e6; // the most cells one stretch may take (about 48 MB for a moment); longer is left as estimates
const FS_LITTLE = new Set(
  'a an and the i im you your it its is to of in on at my me we be so but for that this oh ooh ooo yeah yea hey ah uh la na mm hoo do dont will not are am have'.split(' ')
);

// short forms, written out the same way on both sides: "I'll" and "I will", "gonna" and "going to"
const FS_SHORT = { wont: 'will not', cant: 'can not', cannot: 'can not', gonna: 'going to', wanna: 'want to', gotta: 'got to', cause: 'because', til: 'until' };
const FS_ENDS = [
  [/^(\p{L}+)n['’]t$/iu, 'not'],
  [/^(\p{L}+)['’]ll$/iu, 'will'],
  [/^(\p{L}+)['’]re$/iu, 'are'],
  [/^(\p{L}+)['’]ve$/iu, 'have'],
  [/^(i)['’]m$/iu, 'am'],
  [/^(it|that|there|he|she|what|where|who)['’]s$/iu, 'is'],
];

const SHEETTIME = (() => {
  const norm = (w) => fold(w).replace(/ /g, '');
  // a word as it's compared: one or two plain words
  function plain(w) {
    const s = FS_SHORT[norm(w)];
    if (s) return s.split(' ');
    const t = w.replace(/^[^\p{L}]+|[^\p{L}'’]+$/gu, '');
    for (const [re, end] of FS_ENDS) {
      const m = t.match(re);
      if (m) return [norm(m[1]), end];
    }
    return [norm(w)].filter(Boolean);
  }
  const weight = (w) => (FS_LITTLE.has(w) ? 0.3 : w.length < 4 ? 0.8 : 1);
  /* ----- the matcher ----- */
  // how well two words agree, 0 to 1
  function same(a, b) {
    if (a === b) return 1;
    if (a.length > 3 && b.length > 3 && near(a, b)) return 0.6;
    return 0;
  }
  // words run together, with where each one starts: UG's prints break words with no dash ("tal king", "e very"), so
  // whole lines are compared by their letters
  function joined(W) {
    const at = new Map(), // letter → the word starting there
      from = []; // word → its first letter
    let text = '';
    W.forEach((w, i) => {
      from.push(text.length);
      if (w) at.set(text.length, i);
      text += w;
    });
    from.push(text.length);
    return { text, at, from };
  }
  // where a line's letters come in a run of words, whole words only: [{a, n}]
  function find(J, x) {
    const out = [];
    for (let c = J.text.indexOf(x); c >= 0 && out.length < 2; c = J.text.indexOf(x, c + 1)) {
      const a = J.at.get(c),
        e = c + x.length === J.text.length ? J.from.length - 1 : J.at.get(c + x.length);
      if (a != null && e != null) out.push({ a, n: e - a });
    }
    return out;
  }
  // lines sung once in the lyrics and printed once on the sheet, the best set in order: [{a, n, b, m, pairs}], n lyric
  // words from a, m sheet words from b
  function locks(lines, A, B) {
    const JA = joined(A),
      JB = joined(B),
      cand = [];
    lines.forEach((l) => {
      const n = l.w.length;
      if (n < 3 || l.w.filter((w) => !FS_LITTLE.has(w)).length < 2) return;
      const x = l.w.join(''),
        on = find(JB, x);
      if (on.length !== 1 || find(JA, x).length !== 1) return;
      const pairs = [],
        { a: b, n: m } = on[0];
      let j = b;
      for (let k = 0; k < n; k++) {
        const c = JA.from[l.a + k] - JA.from[l.a] + JB.from[b];
        while (j + 1 < b + m && JB.from[j + 1] <= c) j++;
        pairs.push([l.a + k, j]);
      }
      cand.push({ a: l.a, n, b, m, pairs });
    });
    // the most words that are in the same order on both
    const best = cand.map((c) => c.n),
      from = cand.map(() => -1);
    let top = -1;
    cand.forEach((c, x) => {
      for (let y = 0; y < x; y++)
        if (cand[y].b + cand[y].m <= c.b && best[y] + c.n > best[x]) {
          best[x] = best[y] + c.n;
          from[x] = y;
        }
      if (top < 0 || best[x] > best[top]) top = x;
    });
    const out = [];
    for (let x = top; x >= 0; x = from[x]) out.unshift(cand[x]);
    return out;
  }
  // the best in-order path through lyric words a0…a1 and sheet words b0…b1: calls hit(i, j, e) for each lyric word matched, on
  // sheet words j to e
  function path(A, B, a0, a1, b0, b1, agree, hit) {
    const n = a1 - a0,
      m = b1 - b0;
    if (n <= 0 || m <= 0 || n * m > FS_CELLS) return;
    const W = m + 1,
      // the best from here on: F after a gap, G straight after a match (side by side counts FS_BESIDE more)
      F = new Float32Array((n + 1) * W),
      G = new Float32Array((n + 1) * W),
      BESIDE = 0.25;
    // every way to go on from (i, j): [score, lyric words taken, sheet words taken]
    const steps = (i, j, tight, yes) => {
      const a = A[a0 + i],
        b = B[b0 + j],
        up = (tight ? BESIDE : 0) + (agree(a0 + i, b0 + j) ? 0.1 : 0);
      const s = same(a, b);
      if (s) yes(weight(a) * (s + up), 1, 1);
      // one word here, two to four pieces there: "talking" on "tal" "king", "cannot" on "can not"
      if (a.length > 3 && a !== b && a.startsWith(b)) for (let k = 2, x = b; k <= 4 && j + k <= m && x.length < a.length; k++) if ((x += B[b0 + j + k - 1]) === a) yes(weight(a) * (0.8 + up), 1, k);
      if (b.length > 3 && a !== b && b.startsWith(a)) for (let k = 2, x = a; k <= 4 && i + k <= n && x.length < b.length; k++) if ((x += A[a0 + i + k - 1]) === b) yes(weight(b) * (0.8 + up), k, 1);
    };
    for (let i = n - 1; i >= 0; i--)
      for (let j = m - 1; j >= 0; j--) {
        const skip = Math.max(F[(i + 1) * W + j], F[i * W + j + 1]);
        let f = skip,
          g = skip;
        const a = A[a0 + i], b = B[b0 + j];
        // most pairs share no letters at the start: only look closer when they could match
        if (a === b || a[0] === b[0] || (a.length > 3 && b.length > 3)) {
          steps(i, j, false, (s, x, y) => (f = Math.max(f, s + G[(i + x) * W + j + y])));
          steps(i, j, true, (s, x, y) => (g = Math.max(g, s + G[(i + x) * W + j + y])));
        }
        F[i * W + j] = f;
        G[i * W + j] = g;
      }
    let i = 0,
      j = 0,
      tight = false;
    const EPS = 1e-4;
    while (i < n && j < m) {
      const now = (tight ? G : F)[i * W + j];
      if (now < EPS) return;
      let go = null;
      // of equal paths, the earliest match
      steps(i, j, tight, (s, x, y) => !go && s + G[(i + x) * W + j + y] >= now - EPS && (go = [x, y]));
      if (go) {
        for (let x = 0; x < go[0]; x++) hit(a0 + i + x, b0 + j, b0 + j + go[1] - 1);
        i += go[0];
        j += go[1];
        tight = true;
      } else {
        tight = false;
        if (F[i * W + j + 1] >= now - EPS) j++;
        else i++;
      }
    }
  }
  // which printed section each tick is in
  const kindAt = (secs, tick) => {
    let k = '';
    for (const c of secs) if (c.tick <= tick) k = c.kind;
    return k;
  };
  function byWords(L, label, print, secs) {
    const P = print.flatMap((p) => plain(p.w).map((w) => ({ w, tick: p.tick, bar: p.bar }))),
      lines = [],
      A = [],
      line = [];
    L.forEach((l, i) => {
      const w = l.words.flatMap(plain);
      lines.push({ a: A.length, w });
      w.forEach((x) => (A.push(x), line.push(i)));
    });
    const B = P.map((p) => p.w),
      kinds = P.map((p) => kindAt(secs, p.tick)),
      to = A.map(() => -1),
      till = A.map(() => -1),
      used = new Set(),
      hit = (i, j, e) => {
        to[i] = j;
        till[i] = e;
        for (let x = j; x <= e; x++) used.add(x);
      },
      agree = (i, j) => !!kinds[j] && kinds[j] === label[line[i]];
    const K = locks(lines, A, B);
    let a = 0,
      b = 0;
    K.concat([{ a: A.length, b: B.length, n: 0, m: 0, pairs: [] }]).forEach((k) => {
      path(A, B, a, k.a, b, k.b, agree, hit);
      k.pairs.forEach((x, y) => hit(x[0], x[1], Math.max(x[1], (k.pairs[y + 1] ? k.pairs[y + 1][1] : k.b + k.m) - 1)));
      a = k.a + k.n;
      b = k.b + k.m;
    });
    // each line's matches that sit together on the sheet: the heaviest run of them
    const run = lines.map((l) => {
      let best = null,
        cur = null;
      for (let i = l.a; i < l.a + l.w.length; i++) {
        if (to[i] < 0) continue;
        if (!cur || to[i] - cur.b1 > i - cur.a1 + FS_LOOSE) cur = { a0: i, b0: to[i], n: 0, big: 0, sum: 0 };
        cur.a1 = i;
        cur.b1 = till[i];
        cur.n++;
        cur.big += FS_LITTLE.has(A[i]) ? 0 : 1;
        cur.sum += weight(A[i]);
        if (!best || cur.sum > best.sum) best = cur;
      }
      return best;
    });
    let last = -1;
    const at = lines.map((l, i) => {
      const r = run[i];
      if (!r || r.b0 <= last) return null;
      const share = r.n / l.w.length;
      if (!(r.n >= FS_WORDS || share >= FS_SHARE)) return null;
      // little words alone, or one word on its own, could be anywhere: only beside a line that's placed next to it
      if (!r.big || r.n < FS_WORDS || share < 0.25) {
        const p = run[i - 1],
          q = run[i + 1],
          by = (o, d) => o && o.big && o.n >= FS_WORDS && d >= 0 && d <= FS_LOOSE;
        if (!by(p, p && r.b0 - p.b1 - 1) && !by(q, q && q.b0 - r.b1 - 1)) return null;
      }
      // its first sung word: back over the words just before that nothing else took (spelled another way)
      let j = r.b0;
      for (let back = r.a0 - l.a; back > 0 && j - 1 > last && !used.has(j - 1) && P[j - 1].bar >= P[r.b0].bar - 1; back--) j--;
      last = r.b1;
      return { tick: P[j].tick, sure: share };
    });
    return at;
  }
  // no words: the sections by kind, in the order they're sung (the most that agree), each at its first note
  function byNames(sg, L, s) {
    const X = sg.order.map((x) => (sg.sections[x.sid] || {}).label),
      Y = s.sections || [],
      n = X.length,
      m = Y.length,
      D = Array.from({ length: n + 1 }, () => new Uint16Array(m + 1)),
      at = L.map(() => null);
    for (let i = n - 1; i >= 0; i--) for (let j = m - 1; j >= 0; j--) D[i][j] = X[i] === Y[j].kind ? D[i + 1][j + 1] + 1 : Math.max(D[i + 1][j], D[i][j + 1]);
    const notes = MELODY.line(s);
    let i = 0,
      j = 0;
    while (i < n && j < m) {
      if (X[i] === Y[j].kind) {
        const f = ckFirst(L, i),
          end = j + 1 < m ? Y[j + 1].tick : Infinity,
          note = notes.find((x) => x.tick >= Y[j].tick && x.tick < end);
        if (f >= 0 && note) at[f] = { tick: note.tick, sure: 1 };
        i++;
        j++;
      } else if (D[i][j + 1] >= D[i + 1][j]) j++;
      else i++;
    }
    return at;
  }
  // kept while the score and the lyrics stay as they are (Check timing asks on every redraw)
  let kept = null;
  function match(sg) {
    const s = sg && MELODY.raw(sg.id);
    if (!s || !hasLyrics(sg)) return null;
    const L = ckLines(sg),
      label = L.map((l) => sg.sections[l.sid].label),
      key = sg.id + '|' + L.map((l, i) => l.o + label[i] + ':' + l.words.join(' ')).join('|');
    if (kept && kept.s === s && kept.key === key) return kept.r;
    const P = MELODY.printWords(s),
      mode = P.length ? 'words' : (s.sections || []).length ? 'names' : 'none',
      r = { mode, at: mode === 'words' ? byWords(L, label, P, s.sections || []) : mode === 'names' ? byNames(sg, L, s) : L.map(() => null) };
    kept = { s, key, r };
    return r;
  }
  // the same in the track's seconds, through the line-up: null for a line with no match or outside the track
  function times(sg) {
    const r = match(sg),
      len = ckLenOf(sg);
    if (!r) return null;
    return {
      mode: r.mode,
      t: r.at.map((x) => {
        if (!x) return null;
        const t = +MAP.toTrack(sg.id, x.tick).toFixed(3);
        return t >= 0 && (len == null || t <= len) ? t : null;
      }),
    };
  }

  /* ----- where it's offered (decision 4): a lined-up song with lyrics; before that, the door to Line up ----- */
  // '' (nothing to offer), 'line' (line it up first), 'empty' (nothing on the print to time from) or 'ok'
  function state(id) {
    const sg = songById(id);
    if (!sg || !hasLyrics(sg) || !LINEUP.can(id) || LINEUP.repeats(id)) return '';
    const s = MELODY.raw(id);
    if (!(s.sections || []).length && !s.notes.some((n) => n.syl)) return 'empty';
    return LINEUP.ready(id) ? 'ok' : 'line';
  }
  function row(id) {
    const st = state(id);
    if (!st) return '';
    if (st === 'empty')
      return '<div class="row" aria-disabled="true"><span class="lbl">Time from the sheet<small>This print has no words or section names. The Download PDF from Ultimate Guitar has both</small></span></div>';
    if (st === 'line')
      return '<button class="row" data-a="fsLineUp" data-k="' + id + '"><span class="lbl">Time from the sheet<small>Line up the sheet with the track first</small></span><span class="mut">Line up</span>' + chev + '</button>';
    return '<button class="row" data-a="fsTime" data-k="' + id + '"><span class="lbl acc">Time from the sheet<small>Sets the times of your sections and lines from the print. Any you set yourself stay the same</small></span></button>';
  }
  const menuRows = (id) => {
    const r = row(id);
    return r ? '<div class="hdr">Timing</div><div class="grp">' + r + '</div>' : '';
  };

  /* ----- Time from the sheet: one change through the guard ----- */
  // a line you or a marker placed, or a section start set before lines kept their source (3.77)
  const yours = (sg, M, i) => {
    const s = ckSrc(sg, M.L[i]);
    return s === 'hand' || s === 'marker' || (M.placed[i] && s !== 'sheet');
  };
  function shown() {
    CK.lastA = -2;
    CK.sig = '';
    rerender();
    if (U.view === 'trk') TRACK.refresh();
    ckTick();
  }
  // the whole new timing. Yours stay; the sheet's lines go in where they fit between yours, in order; every other line
  // loses its old estimate and is spread between its neighbours, as any line with no time is (ckFill)
  function plan(sg) {
    const X = times(sg);
    if (!X) return null;
    const M = ckModel(sg),
      L = M.L,
      src = L.map((l) => ckSrc(sg, l)),
      mine = L.map((l, i) => yours(sg, M, i)),
      T = L.map((l, i) => (mine[i] ? M.raw[i].slice(0, 2) : [null, null])),
      set = L.map(() => false);
    let lo = -Infinity;
    for (let i = 0; i < L.length; i++) {
      if (mine[i]) {
        lo = Math.max(lo, T[i][0]);
        continue;
      }
      const t = X.t[i];
      if (t == null || t < lo + CK_MIN) continue;
      let ok = true;
      for (let j = i + 1; ok && j < L.length; j++) if (mine[j] && T[j][0] < t + CK_MIN) ok = false;
      if (!ok) continue;
      T[i] = [t, null];
      set[i] = true;
      lo = t;
    }
    const anch = M.anch.slice(),
      starts = [];
    sg.order.forEach((x, k) => {
      const f = ckFirst(L, k);
      if (f < 0 || mine[f]) return;
      anch[k] = set[f];
      if (set[f]) starts.push(k);
    });
    const clears = {};
    M.raw.forEach((r, i) => r[0] != null && T[i][0] == null && (clears[i] = true));
    return {
      mode: X.mode,
      set,
      ch: { T, anch, marks: M.marks.map((m, i) => m && !set[i]), flags: { est: false } },
      clears,
      n: { sections: starts.length, lines: set.filter(Boolean).length, yours: mine.filter(Boolean).length, left: L.filter((l, i) => !mine[i] && !set[i]).length },
      same: L.every((l, i) => mine[i] || (set[i] ? src[i] === 'sheet' && ckSame(M.raw[i][0], T[i][0]) : M.raw[i][0] == null)),
    };
  }
  const num = (n, w) => n + ' ' + w + (n === 1 ? '' : 's');
  function say(p) {
    const n = p.n;
    return (
      (n.sections ? num(n.sections, 'section') + ' and ' : '') +
      num(n.lines, 'line') +
      (n.lines === 1 && !n.sections ? ' gets its time' : ' get times') +
      ' from the sheet.' +
      (n.yours ? ' ' + n.yours + ' of yours stay' + (n.yours === 1 ? 's as it is.' : ' as they are.') : '') +
      (n.left
        ? p.mode === 'names'
          ? ' The print has no words, so the other ' + num(n.left, 'line') + (n.left === 1 ? ' is' : ' are') + ' spread between the sections.'
          : ' ' + num(n.left, 'line') + ' didn’t match and stay' + (n.left === 1 ? 's' : '') + ' estimated.'
        : '')
    );
  }
  function time(id) {
    const sg = songById(id);
    if (!sg || state(id) !== 'ok') return false;
    if (rec) return toast('Finish the take first');
    const p = plan(sg);
    if (!p || !p.n.lines) {
      const all = p && p.n.yours && !p.n.left;
      return toast(all ? 'Every line has your own time already' : p && p.mode === 'names' ? 'The print’s section names don’t match this song’s sections' : 'The sheet’s words don’t match these lyrics closely enough', 4000, 'long');
    }
    if (p.same) return toast('These lines already have the sheet’s times');
    return ckWrite(sg, p.ch, {
      source: 'sheet',
      clears: p.clears,
      preview: 'always',
      say: say(p),
      toast: 'Timed ' + num(p.n.lines, 'line') + ' from the sheet',
      after: shown,
    });
  }

  /* ----- where yours and the sheet's disagree (Check timing › Sheet music differs) ----- */
  // the sheet and the line-up as they are now, short: Keep mine holds until this changes
  function mark(id) {
    const s = MELODY.raw(id),
      text = MAP.key(id) + '|' + s.notes.map((n) => n.tick + (n.syl || '')).join(',');
    let h = 5381;
    for (let i = 0; i < text.length; i++) h = ((h * 33) ^ text.charCodeAt(i)) >>> 0;
    return h.toString(36);
  }
  // [{i, yours, sheet}]
  function differs(sg) {
    if (!sg || state(sg.id) !== 'ok') return [];
    const X = times(sg);
    if (!X) return [];
    const M = ckModel(sg),
      R = M.raw,
      now = mark(sg.id),
      out = [];
    M.L.forEach((l, i) => {
      if (X.t[i] == null || R[i][0] == null || Math.abs(X.t[i] - R[i][0]) <= FS_OFF || !yours(sg, M, i)) return;
      const x = ckLineExt(sg, l);
      if (x && x.keep === now) return;
      out.push({ i, yours: R[i][0], sheet: X.t[i] });
    });
    return out;
  }
  const tenths = (t) => {
    const d = Math.round(t * 10);
    return Math.floor(d / 600) + ':' + String(((d % 600) / 10).toFixed(1)).padStart(4, '0');
  };
  function group(sg) {
    const D = differs(sg);
    if (!D.length) return '';
    const L = ckLines(sg);
    return (
      '<div class="hdr">Sheet music differs</div><div class="grp">' +
      D.map(
        (d) =>
          '<div class="row fsrow" data-i="' + d.i + '"><span class="lbl">' + esc(L[d.i].words.join(' ')) + '<small>Yours ' + tenths(d.yours) + ' · Sheet ' + tenths(d.sheet) +
          '</small></span><span class="fsbtns"><button class="sgpill sm" data-a="fsKeep" data-v="' + d.i + '">Keep mine</button><button class="sgpill sm blue" data-a="fsUse" data-v="' + d.i + '">Use sheet</button></span></div>'
      ).join('') +
      '</div><p class="foot">Lines you placed that start more than half a second from where the print has them.</p>'
    );
  }
  function keep(sg, i) {
    const l = sg && ckLines(sg)[i];
    if (!l || state(sg.id) !== 'ok') return;
    ckSnap(sg);
    ckLineExt(sg, l, { keep: mark(sg.id) });
    shown();
    ckToast('Kept your time for “' + ckShort(l) + '”', ckUndo);
  }
  function use(sg, i) {
    const d = differs(sg).find((x) => x.i === i);
    if (!d) return;
    const M = ckModel(sg),
      T = M.raw.map((r) => r.slice(0, 2)),
      fix = M.est.map((e) => !e),
      anch = M.anch.slice(),
      t = d.sheet;
    // it can't pass a line that's placed: say which one is in the way
    const by = (j) => (j < i ? T[j][0] > t - CK_MIN : T[j][0] < t + CK_MIN),
      block = M.L.findIndex((l, j) => j !== i && M.placed[j] && by(j));
    if (block >= 0) return toast('That would pass “' + ckShort(M.L[block]) + '”. Move that line first', 4000, 'long');
    T[i] = [t, T[i][1] != null && T[i][1] >= t + CK_MIN ? T[i][1] : null];
    for (let j = i - 1; j >= 0; j--)
      if (M.placed[j]) {
        if (T[j][1] != null && T[j][1] > t) T[j][1] = t;
        break;
      }
    fix[i] = true;
    if (ckFirst(M.L, M.L[i].k) === i) anch[M.L[i].k] = true;
    const ok = ckWrite(sg, { T: ckOrder(T, M.placed), anch, marks: M.marks, fix }, { source: 'sheet', lines: [i], asked: true, srcOf: (x) => (x === i ? 'sheet' : ckSrc(sg, M.L[x]) || 'est') });
    if (!ok) return;
    shown();
    ckToast('“' + ckShort(M.L[i]) + '” uses the sheet’s time', ckUndo);
  }

  Object.assign(SG_ACT, {
    fsTime: (el, v, k) => time(k || U.songId),
    fsLineUp: (el, v, k) => LINEUP.open(k || U.songId),
    fsKeep: (el, v) => keep(songById(U.songId), +v),
    fsUse: (el, v) => use(songById(U.songId), +v),
  });

  return { match, times, state, row, menuRows, plan, say, time, differs, group };
})();
