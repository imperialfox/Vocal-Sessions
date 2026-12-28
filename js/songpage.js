/* Vocal Sessions · songpage.js
   The Song page (VS-009) on an iPhone held upright (Q96). The words start near the top and everything you practise with
   is under your thumb: a big head that condenses to a small bar, two menus that stay under it, and a dock in the tab bar's
   place. iPad, Mac and an iPhone on its side keep the page songs.js draws (on its side the head, menus and dock would leave
   about three lines of words). songs.js, clock.js, ui.js, gestures.js, details.js and window.js ask SPAGE.here() and draw
   one or the other. See MAINTAINING › The Song page on iPhone. */
const SPAGE = (() => {
  const MODES = [
    ['practise', 'Practise'],
    ['recall', 'Recall'],
    ['perform', 'Perform'],
  ];
  const DOWN = '<svg class="i" viewBox="0 0 24 24" aria-hidden="true"><path d="M6 9l6 6 6-6"/></svg>';
  let menu = null; // which of its menus is open: 'mode', 'layer' or 'playing' (Song controls › Marks while playing)

  // the song on screen in this layout, or null. Editing its marks or lyrics has the plain page songs.js draws
  const upright = () => !MQ.reg.matches && !MQ.land.matches;
  const here = () => (upright() && !U.sEdit && songShown()) || null;
  const recOn = () => recHere(songShown());

  /* ----- the head: big on the page, and the small one in the top bar it condenses to ----- */
  function headHTML(sg) {
    if (CLOCK.editingHead())
      return '<section class="flood sghead2 slim">' + CLOCK.titleInput(sg) + CLOCK.headHTML(sg) + STAGE_EDGE + '</section>';
    const k = SONGKEY.of(sg),
      slim = ckHere(), // a take leaves the head as it is, so the words don't jump
      bits = [
        esc(sg.artist || ''),
        CLOCK.lenHTML(sg),
        SONGKEY.has() ? 'Key ' + (k ? esc(SONGKEY.label(k)) : 'not set') : '',
      ].filter(Boolean);
    return (
      '<section class="flood sghead2 sphead' +
      (slim ? ' slim' : '') +
      '">' +
      (slim ? '' : '<voice-ribbon place="songPage" of="' + esc(sg.id) + '"></voice-ribbon>') +
      '<h1>' +
      esc(songTitle(sg)) +
      '</h1><p class="sgart ckart">' +
      bits.join('<span aria-hidden="true"> · </span>') +
      '</p>' +
      CLOCK.lenFoot(sg) +
      STAGE_EDGE +
      '</section>'
    );
  }
  // the small head sits in the top bar behind its buttons. Its state is on itself, not on the page, so a still copy of the
  // screen (zoom.js) keeps it: .col once it has begun, .rib the ribbon once the big one has gone, .tit the name once the big one has
  function sync() {
    const bar = $('bar'),
      sg = here(),
      off = !sg || CLOCK.editingHead();
    let c = $('spcond');
    bar.classList.toggle('sp', !off);
    if (off) {
      if (c) c.remove();
      if (!sg) menu = null;
      halt();
      GRADIENT.sync();
      return;
    }
    if (!c) {
      bar.querySelector('.pk-edge').insertAdjacentHTML('afterend', '<div class="spcond" id="spcond" aria-hidden="true"></div>');
      c = $('spcond');
    }
    const on = recOn(),
      i = on ? occIdx(sg, rec.o) : -1,
      len = sg.timing && sg.timing.len,
      html =
        '<div class="spname"><b>' +
        (on ? 'Recording' + (i < 0 ? '' : ' ' + esc(occLabel(sg, i))) : esc(songTitle(sg))) +
        '</b><small>' +
        (on ? esc(songTitle(sg)) : [esc(sg.artist || ''), len ? ckFmt(len) : ''].filter(Boolean).join(' · ')) +
        '</small></div><span class="sprib"><voice-ribbon place="songIcon" of="' +
        esc(sg.id) +
        '"></voice-ribbon></span>';
    if (c._html !== html) c.innerHTML = c._html = html;
    const low = c.getBoundingClientRect().bottom,
      past = window.scrollY > 4,
      gone = (s) => {
        const e = document.querySelector('#app .sphead ' + s);
        return !e || e.getBoundingClientRect().bottom < low;
      };
    c.classList.toggle('col', past);
    c.classList.toggle('rib', past && gone('voice-ribbon'));
    c.classList.toggle('tit', on || gone('h1'));
    GRADIENT.sync(); // Q98
  }
  // the lowest point of what stays at the top of the page: the small head, and the menus under it. 0 on any other page
  function floor() {
    const c = here() && $('spcond'),
      m = c && document.querySelector('#app .spmenus');
    return c ? c.getBoundingClientRect().bottom + (m ? m.offsetHeight : 0) : 0;
  }

  /* ----- a small scroll condenses it -----
     Let go part way and the page carries on to the small bar, or back to the top. Only after your own scroll, never one the
     app makes, and it stops as soon as a finger lands. With Reduce Motion it goes there without moving */
  const REST = 120; // ms without a scroll before it counts as let go
  let touching = false,
    yours = false,
    stop = null,
    rest = 0,
    from = 0;
  function halt() {
    if (stop) stop();
    stop = null;
  }
  function settle() {
    const m = here() && document.querySelector('#app .spmenus'),
      y = window.scrollY;
    if (!m || !yours || touching || stop || U.sheet || menu) return;
    const end = Math.round(m.previousElementSibling.getBoundingClientRect().bottom + y - parseFloat(getComputedStyle(m).top)),
      most = document.documentElement.scrollHeight - window.innerHeight;
    yours = false;
    if (y <= 0 || y >= end || most < end) return void (from = y);
    const to = y > from && y > 12 ? end : 0;
    from = to;
    if (!MOTION.on()) return window.scrollTo(0, to);
    stop = MOTION.spring({ y }, { y: to }, { y: 0 }, { spring: 'gentle', frame: (p) => window.scrollTo(0, p.y), done: () => (stop = null) });
  }
  const resting = () => {
    clearTimeout(rest);
    if (yours && !touching) rest = setTimeout(settle, REST);
  };
  function touch(e) {
    touching = !!e.touches.length;
    if (e.type === 'touchstart') {
      if (!yours && !stop) from = window.scrollY;
      halt();
    } else if (e.type === 'touchmove') yours = true;
    resting();
  }
  ['touchstart', 'touchmove', 'touchend', 'touchcancel'].forEach((t) =>
    window.addEventListener(t, touch, { passive: true, capture: true })
  );
  window.addEventListener(
    'wheel',
    () => {
      if (!yours && !stop) from = window.scrollY;
      halt();
      yours = true;
      resting();
    },
    { passive: true, capture: true }
  );
  window.addEventListener('scroll', resting, { passive: true });

  /* ----- the top bar's right side: … (Song controls), or Done while the song plays in time ----- */
  function barRight(sg) {
    if (!hasLyrics(sg) || CLOCK.editingHead()) return '';
    if (ckHere()) return '<button class="txtbtn glass" data-a="spOff" aria-label="Stop Timing">Done</button>';
    const n = checkCount(sg);
    return (
      '<button class="circ glass" data-a="ckGrid" aria-label="Song controls' +
      (n ? ', ' + n + ' mark' + (n > 1 ? 's' : '') + ' to check' : '') +
      '">' +
      SGI.more +
      (n ? '<span class="sgbadge">' + n + '</span>' : '') +
      '</button>'
    );
  }

  /* ----- the two menus under the head ----- */
  const chip = (id, act, v, name, text, cls) =>
    '<button class="spchip' +
    (cls || '') +
    '" id="' +
    id +
    '" data-a="' +
    act +
    '" data-v="' +
    v +
    '" aria-haspopup="menu" aria-label="' +
    name +
    ': ' +
    text +
    '">' +
    text +
    DOWN +
    '</button>';
  function menusHTML(sg) {
    const m = U.sMode || 'practise';
    return (
      '<div class="spmenus' +
      (recHere(sg) ? ' locked" aria-disabled="true' : '') +
      '">' +
      chip('spmode', 'spMenu', 'mode', 'Mode', MODES.find((x) => x[0] === m)[1]) +
      (m === 'practise'
        ? chip('splayer', 'spMenu', 'layer', 'Marks', mkLayerName(MARKS.layer()), ' col')
        : m === 'recall'
          ? chip('sgrbtn', 'sgRMenu', '', 'Recall order', U.sOrder === 'end' ? 'From the end' : 'From the start')
          : '<p class="spnote">' + sgPerfNote() + '</p>') +
      '</div>'
    );
  }
  const radio = (act, list, cur) =>
    list
      .map(
        (x) =>
          '<button role="menuitemradio" aria-checked="' +
          (x[0] === cur) +
          '" data-a="' +
          act +
          '" data-v="' +
          x[0] +
          '">' +
          x[1] +
          (x[0] === cur ? ICON.check : '<span></span>') +
          '</button>'
      )
      .join('');
  // the open one, for slayerHTML()'s list (songs.js)
  function openMenus() {
    if (!menu || !here() || rec) return [];
    const one = (id, anchor, name, html) => [{ id, anchor: $(anchor), kind: 'pull', close: 'spMenuClose', name, html }];
    if (menu === 'playing')
      return U.sheet === 'ckGrid'
        ? one(
            'spplayingmenu',
            'spplaying',
            'Marks while playing',
            radio('spPlaying', CK_MP.map((v) => [v, CK_MPNAME[v]]), ckPrefs().marksPlaying)
          )
        : [];
    if (U.sheet) return [];
    return menu === 'mode'
      ? one('spmodemenu', 'spmode', 'Mode', radio('sgMode', MODES, U.sMode || 'practise'))
      : one('splayermenu', 'splayer', 'Marks', radio('mkLayer', MK_LAYERS, MARKS.layer()));
  }

  /* ----- the dock: Takes, Track and Key (in Recall its level), then Timing and Record, as the pattern player's ----- */
  const pill = (act, sg, icon, text, name, door) =>
    '<button class="ppill glass" data-a="' +
    act +
    '" data-k="' +
    esc(sg.id) +
    '"' +
    (door || '') +
    ' aria-label="' +
    name +
    '">' +
    icon +
    '<span>' +
    text +
    '</span></button>';
  function topRow(sg) {
    if (recallOn()) return '<div class="sptop">' + hintCapHTML() + '</div>';
    const n = takesOf(sg.id);
    return (
      '<div class="ppills sptop">' +
      pill('tkOpenAll', sg, '', 'Takes · ' + n, 'Takes, ' + n, ' data-zk="tk:' + esc(sg.id) + '" data-push') +
      pill('trkOpen', sg, CKI.track, 'Track', 'Track', ' data-zk="trk:' + esc(sg.id) + '"') +
      pill('keyChange', sg, CKI.key, 'Key', 'Key') +
      '</div>'
    );
  }
  function lowRow(sg) {
    const lyr = hasLyrics(sg),
      i = lyr ? occIdx(sg, U.sSec) : -1,
      sec = i >= 0 ? esc(occLabel(sg, i)) : '',
      len = sg.timing && sg.timing.len,
      state = !ckCan(sg) ? 'Needs the song’s track' : !ckSynced(sg) ? 'Not set up yet' : 'With the track' + (len ? ' · ' + ckFmt(len) : '');
    return (
      '<div class="spbot' +
      (sec ? ' sec' : '') +
      (lyr ? '' : ' solo') +
      '">' +
      (lyr
        ? '<button class="sptime glass" data-a="spTime" aria-label="Timing: ' +
          state +
          '">' +
          ICON.play +
          '<span class="sptt"><b>Timing</b><small>' +
          state +
          '</small></span></button>'
        : '') +
      (sec
        ? '<button class="pplay sprec" data-a="sgRec" data-k="' + U.sSec + '">'
        : '<button class="pplay sprec" data-a="sgPractise" data-k="' + esc(sg.id) + '" data-zk="sgp:' + esc(sg.id) + '" data-push>') +
      SGI.mic +
      '<span>Record' +
      (sec ? ' ' + sec : '') +
      '</span></button></div>'
    );
  }
  const dockHTML = (sg) =>
    CLOCK.editingHead()
      ? ''
      : '<div class="pdock spdock" role="group" aria-label="Song">' + topRow(sg) + lowRow(sg) + '</div>';
  // a section tapped (sgRefocus, songs.js): Record names it and grows over Timing, which keeps its play circle
  function refocus() {
    const sg = here(),
      low = sg && document.querySelector('#dock .spbot');
    if (!low) return;
    const x0 = low.querySelector('.sprec').getBoundingClientRect().left;
    low.outerHTML = lowRow(sg);
    const r = document.querySelector('#dock .sprec'),
      dx = x0 - r.getBoundingClientRect().left;
    SCR.screen(); // the new buttons' part names
    if (Math.abs(dx) > 1) MOTION.animate(r, [{ marginLeft: dx + 'px' }, { marginLeft: '0px' }], { spring: 'gentle' });
    document
      .querySelectorAll('#dock .sprec > span, #dock .sptt')
      .forEach((e) => MOTION.animate(e, [{ opacity: 0 }, { opacity: 1 }], { fade: true }));
  }

  /* ----- Song controls (VS-050) as a list ----- */
  const row = (v, text, sub, n) =>
    '<button class="row" data-a="spDo" data-v="' +
    v +
    '"><span class="lbl">' +
    text +
    (sub ? '<small>' + sub + '</small>' : '') +
    '</span>' +
    (n ? '<span class="sgbadge spbadge">' + n + '</span>' : '') +
    chev +
    '</button>';
  const sw = (v, text, sub, on) =>
    '<button class="row" role="switch" aria-checked="' +
    !!on +
    '" data-a="spSwitch" data-v="' +
    v +
    '"><span class="lbl">' +
    text +
    (sub ? '<small>' + sub + '</small>' : '') +
    '</span>' +
    switchHTML(!!on) +
    '</button>';
  function sheetHTML(sg) {
    const p = ckPrefs(),
      k = SONGKEY.of(sg),
      n = takesOf(sg.id);
    return sheetWrap(
      'Song controls',
      // in Recall the level has these three's place in the dock
      (recallOn()
        ? '<div class="grp spgrp">' +
          row('takes', 'Takes', n + ' saved') +
          row('track', 'Track') +
          row('key', 'Key', k ? esc(SONGKEY.label(k)) : 'Not set') +
          '</div>'
        : '') +
        '<div class="grp spgrp">' +
        row('edit', 'Edit', 'Title, artist and length') +
        row('lyrics', 'Lyrics') +
        row('marks', 'Marks', '', checkCount(sg)) +
        row('check', 'Check timing') +
        '</div><div class="hdr">While the song plays</div><div class="grp">' +
        '<button class="row" id="spplaying" data-a="spMenu" data-v="playing" aria-haspopup="menu"><span class="lbl">Marks while playing</span><span class="mut spval">' +
        CK_MPNAME[p.marksPlaying] +
        SGI.updown +
        '</span></button>' +
        sw('blurAhead', 'Blur ahead', '', p.blurAhead) +
        sw('snapping', 'Snapping', 'Adjusts by itself', p.snapping) +
        sw('stayAwake', 'Stay awake', '', p.stayAwake) +
        '</div><div class="grp spgrp"><button class="row" data-a="gdOpen" data-v="home"><span class="lbl">Marks guide</span>' +
        chev +
        '</button></div>',
      'Song controls'
    );
  }

  /* ----- what its buttons do ----- */
  Object.assign(SG_ACT, {
    spMenu(el, v) {
      if (rec) return;
      menu = v;
      rerender();
    },
    spMenuClose() {
      menu = null;
      rerender();
    },
    spPlaying(el, v) {
      menu = null;
      ckPref('marksPlaying', v);
      CK.sig = '';
      rerender();
    },
    spSwitch(el, v) {
      ckPref(v, !ckPrefs()[v]);
      CK.sig = '';
      if (v === 'stayAwake') ckWake();
      rerender();
    },
    spTime() {
      ckTileAct('timing', false);
    },
    spOff() {
      ckOff();
    },
    spDo(el, v) {
      const id = U.songId;
      if (v === 'lyrics' || v === 'check') return ckTileAct(v, false); // these close the sheet themselves
      U.sheet = null;
      U.sd = {};
      if (v === 'edit') {
        window.scrollTo(0, 0);
        return SG_ACT.ckPencil();
      }
      if (v === 'marks') return SG_ACT.sgEdit();
      rerender();
      SG_ACT[{ takes: 'tkOpenAll', track: 'trkOpen', key: 'keyChange' }[v]](el, '', id);
    },
  });
  return {
    here,
    headHTML,
    menusHTML,
    openMenus,
    closeMenu: () => (menu = null),
    barRight,
    dockHTML,
    refocus,
    sheetHTML,
    sync,
    floor,
    // for the tests: whether the head is on its way to the small bar or the top
    settling: () => !!stop,
  };
})();
