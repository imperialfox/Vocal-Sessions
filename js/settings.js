/* Vocal Sessions · settings.js (3.21)
   Settings as a main list of icon rows, each opening its own page, like the iPhone's Settings app.
   - Main list: Backup and Storage; Recall, Coach video, Marks guide (Q04, guide.js), Appearance and Accessibility; Changelog and View on GitHub; the two resets;
     then the app's icon, name and version at the bottom.
   - Pages are U.view = 'set' with U.setPg = 'backup' | 'storage' | 'recall' | 'coach' | 'appear' | 'access'. Backup
     and Storage open with a hero card (big icon, title and a short explanation); the others are plain pages.
   - Every row pushes its page in from the right (data-zk="set:<page>" with data-push, 3.23) and Back slides it away.
   - Appearance (3.23, Q08) holds this device's look (localStorage 'vocalLook', never in a backup): (Q76) Theme and (Q36) Show
     screen IDs. Later look options join that page.
   - Accessibility holds this device's motion settings: Reduce motion (Match iPhone, On or Off, kept in localStorage
     'vocalReduce') and Slow motion (MOTION speed 4), and (Q33) Reduce transparency ('vocalTransp'). None is ever in a
     backup.
   Plain script (not a module): files share one global scope and load in the order listed in index.html. */

const SET = (() => {
  // the icon tiles: iOS-style colours, a white glyph of our own on each. Q97: Ivan's picks, drawn as the exercise icons are
  // (GLYPH, config.js): .gldot solid, .glsoft a soft fill, first, under its outline
  const G = {
    // into the box
    backup:
      '<svg viewBox="0 0 24 24"><path class="glsoft" d="M3 13h4.6l1.5 2.6h5.8L16.4 13H21v5a2.8 2.8 0 0 1-2.8 2.8H5.8A2.8 2.8 0 0 1 3 18z"/><path d="M3 13h4.6l1.5 2.6h5.8L16.4 13H21v5a2.8 2.8 0 0 1-2.8 2.8H5.8A2.8 2.8 0 0 1 3 18z"/><path d="M12 2.8v8.4M8.5 8 12 11.5 15.5 8"/></svg>',
    // drum
    storage:
      '<svg viewBox="0 0 24 24"><path class="glsoft" d="M4 12.2c0 1.8 3.6 3.2 8 3.2s8-1.4 8-3.2v6c0 1.8-3.6 3.2-8 3.2s-8-1.4-8-3.2z"/><ellipse cx="12" cy="5.8" rx="8" ry="3.2"/><path d="M4 5.8v12.4c0 1.8 3.6 3.2 8 3.2s8-1.4 8-3.2V5.8M4 12.2c0 1.8 3.6 3.2 8 3.2s8-1.4 8-3.2"/></svg>',
    // hidden line
    recall:
      '<svg viewBox="0 0 24 24"><path d="M3.5 4.5h17M3.5 19.5h11"/><rect class="glsoft" x="2.7" y="8.6" width="18.6" height="6.8" rx="3.4"/><rect x="2.7" y="8.6" width="18.6" height="6.8" rx="3.4"/><circle class="gldot" cx="8" cy="12" r="1.3"/><circle class="gldot" cx="12" cy="12" r="1.3"/><circle class="gldot" cx="16" cy="12" r="1.3"/></svg>',
    // whistle
    coach:
      '<svg viewBox="0 0 24 24"><path class="glsoft" d="M14.5 8.7H2.7v4.2H9a5.8 5.8 0 1 0 5.5-4.2z"/><path d="M14.5 8.7H2.7v4.2H9a5.8 5.8 0 1 0 5.5-4.2z"/><circle class="gldot" cx="14.5" cy="14.5" r="2.1"/><path d="M14.5 5.3V2.6M18.3 6l1.5-2.3"/></svg>',
    // breath mark
    guide:
      '<svg viewBox="0 0 24 24"><path d="M7.8 5.8 11.2 10 16.8 2.8"/><rect class="glsoft" x="2.7" y="14" width="18.6" height="6.8" rx="3.4"/><rect x="2.7" y="14" width="18.6" height="6.8" rx="3.4"/><path d="M7.5 17.4h9"/></svg>',
    // low to high
    voice:
      '<svg viewBox="0 0 24 24"><rect class="glsoft" x="3.5" y="3.5" width="17" height="17"/><path d="M2.5 3.5h19M2.5 20.5h19"/><path d="M5.5 15.5c4.5 0 3.5-7 8-7h1.5"/><circle class="gldot" cx="5.8" cy="15.5" r="2"/><circle class="gldot" cx="17.3" cy="8.5" r="2"/></svg>',
    // piano keys
    player:
      '<svg viewBox="0 0 24 24"><rect class="glsoft" x="2.8" y="4" width="6.133" height="16" rx="2.8"/><rect x="2.8" y="4" width="18.4" height="16" rx="3.2"/><path d="M8.93 13v7M15.07 13v7"/><path class="gldot" d="M6.9 4h4.1v8a1.3 1.3 0 0 1-1.3 1.3H8.2A1.3 1.3 0 0 1 6.9 12zM13 4h4.1v8a1.3 1.3 0 0 1-1.3 1.3h-1.5A1.3 1.3 0 0 1 13 12z"/></svg>',
    // paint palette
    appear:
      '<svg viewBox="0 0 24 24"><path class="glsoft" d="M12 3a9.1 9.1 0 0 0 0 18.2c1.7 0 2.3-1.2 1.8-2.5-.6-1.6.3-3 2-3h2.2c2.1 0 3.2-1.5 3.2-3.7C21.2 6.9 17.1 3 12 3z"/><path d="M12 3a9.1 9.1 0 0 0 0 18.2c1.7 0 2.3-1.2 1.8-2.5-.6-1.6.3-3 2-3h2.2c2.1 0 3.2-1.5 3.2-3.7C21.2 6.9 17.1 3 12 3z"/><circle class="gldot" cx="7.3" cy="13" r="1.6"/><circle class="gldot" cx="9.3" cy="8.1" r="1.6"/><circle class="gldot" cx="14.7" cy="7.9" r="1.6"/></svg>',
    // person
    access:
      '<svg viewBox="0 0 24 24"><circle class="glsoft" cx="12" cy="12" r="9.5"/><circle cx="12" cy="12" r="9.5"/><circle class="gldot" cx="12" cy="7" r="1.8"/><path d="M7.6 10.6h8.8M12 10.6v3l-2.2 4M12 13.6l2.2 4"/></svg>',
    // what's new list
    log:
      '<svg viewBox="0 0 24 24"><path class="gldot" d="M5.8 1.8c.5 2.7 1.4 3.6 4.1 4.1-2.7.5-3.6 1.4-4.1 4.1-.5-2.7-1.4-3.6-4.1-4.1 2.7-.5 3.6-1.4 4.1-4.1z"/><path d="M13.5 6h7.5"/><rect class="glsoft" x="3" y="12.7" width="18" height="8" rx="2.6"/><rect x="3" y="12.7" width="18" height="8" rx="2.6"/><path d="M7 16.7h7"/></svg>',
    // branches
    code:
      '<svg viewBox="0 0 24 24"><path d="M6.5 7.5v9M17.5 10.5c0 4.5-11 1.5-11 6"/><circle class="gldot" cx="6.5" cy="5" r="2.9"/><circle class="gldot" cx="17.5" cy="8" r="2.9"/><circle class="gldot" cx="6.5" cy="19" r="2.9"/></svg>',
  };
  const COL = {
    backup: '#2ea596',
    storage: 'var(--sys-gray)',
    recall: 'var(--sys-indigo)',
    coach: 'var(--sys-orange)',
    appear: '#ff6b57',
    access: 'var(--sys-blue)',
    log: 'var(--sys-purple)',
    guide: 'var(--sys-pink)',
    voice: 'var(--sys-teal)',
    player: 'var(--sys-indigo)',
    code: 'var(--tile-ink)',
  };
  const TITLE = {
    backup: 'Backup',
    storage: 'Storage',
    recall: 'Recall',
    coach: 'Coach video',
    voice: 'Your voice',
    player: 'Pattern player',
    appear: 'Appearance',
    access: 'Accessibility',
  };
  const PAGES = Object.keys(TITLE);
  const ico = (k, big) =>
    '<span class="tile settile' +
    (big ? ' big' : '') +
    '" style="background:' +
    COL[k] +
    '" aria-hidden="true">' +
    G[k] +
    '</span>';
  const out = '<svg class="i" viewBox="0 0 24 24" aria-hidden="true"><path d="M8 16L16 8M9.5 8H16v6.5"/></svg>';

  /* ----- this device's motion settings ----- */
  const RKEY = 'vocalReduce';
  function reduceMode() {
    try {
      const m = localStorage.getItem(RKEY);
      return m === 'on' || m === 'off' ? m : 'system';
    } catch (e) {
      return 'system';
    }
  }
  function setReduce(m) {
    try {
      if (m === 'on' || m === 'off') localStorage.setItem(RKEY, m);
      else localStorage.removeItem(RKEY);
    } catch (e) {}
    Parts.motion.setReduced(m === 'on' ? true : m === 'off' ? false : null); // Q41 the kit runs the motion (D18)
  }
  const slow = () => MOTION.speed() === 4;

  /* ----- Q33 Reduce transparency: the glass tint more solid (alpha × 0.5 + 0.4, between 0.4 and 0.8), the blur kept.
     localStorage 'vocalTransp' ('on'), this device only, never in backups. Safari can't report the iPhone's own setting,
     so this switch is how it's turned on there; a browser that does report it is followed too. <html> gets
     .glass-solid, which app.css follows ----- */
  const TKEY = 'vocalTransp';
  const tmq = window.matchMedia ? matchMedia('(prefers-reduced-transparency: reduce)') : null;
  function transpSet() {
    try {
      return localStorage.getItem(TKEY) === 'on';
    } catch (e) {
      return false;
    }
  }
  const transpOn = () => transpSet() || !!(tmq && tmq.matches);
  const transpPublish = () => document.documentElement.classList.toggle('glass-solid', transpOn());
  function setTransp(on) {
    try {
      if (on) localStorage.setItem(TKEY, 'on');
      else localStorage.removeItem(TKEY);
    } catch (e) {}
    transpPublish();
  }
  transpPublish();
  if (tmq && tmq.addEventListener) tmq.addEventListener('change', transpPublish);

  /* ----- this device's look (3.23, Q08): localStorage 'vocalLook', an object so later options can join it ----- */
  const LKEY = 'vocalLook';
  function look() {
    try {
      const o = JSON.parse(localStorage.getItem(LKEY) || '{}');
      return o && typeof o === 'object' && !Array.isArray(o) ? o : {};
    } catch (e) {
      return {};
    }
  }
  // {grad: false} is Classic's Today gradient switched off: kept as it is, and not read here (Q95)
  // Q36 Show screen IDs: {ids: true} when on (off unless switched on)
  const idsOn = () => look().ids === true;
  function setIds(on) {
    const o = look();
    if (on) o.ids = true;
    else delete o.ids;
    try {
      if (Object.keys(o).length) localStorage.setItem(LKEY, JSON.stringify(o));
      else localStorage.removeItem(LKEY);
    } catch (e) {}
  }
  /* ----- Q76 Theme: which look opens, the new one (this repo's main page) or Classic (the 3.x app kept whole in classic/).
     {theme: 'new' | 'classic'} in vocalLook, this device only; nothing saved means the default in index.html's opening
     script. Each look is its own page on the same saved data, so switching saves the choice and opens the other page ----- */
  const THEME = 'new'; // the look this copy of the app is
  const THEMES = [
    ['new', 'New look', THEME === 'new' ? './' : '../'],
    ['classic', 'Classic', THEME === 'new' ? 'classic/' : './'],
  ];
  // not while recording, nor while a take that couldn't be saved is waiting in memory: opening the other page would lose it
  const themeWait = () => (rec || recBusy ? 'rec' : UNSAVED.length ? 'take' : '');
  const THEME_WAIT = {
    rec: 'You can switch once the recording has finished.',
    take: 'You can switch once the take that’s waiting has been saved.',
  };
  function saveTheme(v) {
    const o = look();
    o.theme = v;
    try {
      localStorage.setItem(LKEY, JSON.stringify(o));
    } catch (e) {}
    return look().theme === v;
  }
  // the other look can open: it's saved on this device, or it answers now. Without this, a switch with no signal before
  // that look was ever opened would leave the app on the browser's error page, every time it's opened
  async function themeReady(url) {
    try {
      if (window.caches && (await caches.match(url))) return true;
    } catch (e) {}
    try {
      const r = await Promise.race([fetch(url, { cache: 'no-store' }), new Promise((_, no) => setTimeout(no, 6000))]);
      return r.ok;
    } catch (e) {
      return false;
    }
  }
  let themeBusy = false;
  async function setTheme(v) {
    const t = THEMES.find((x) => x[0] === v);
    if (!t || themeBusy) return;
    if (v === THEME) return void saveTheme(v); // picked by hand, so it's kept when the default changes
    if (themeWait()) return toast(THEME_WAIT[themeWait()]);
    const url = new URL(t[2], location.href).href;
    themeBusy = true;
    const ready = await themeReady(url);
    themeBusy = false;
    if (themeWait()) return toast(THEME_WAIT[themeWait()]);
    if (!ready) return toast('Switching needs a connection the first time. Try again when you’re online.', 5000, 'long');
    if (!saveTheme(v)) return toast('Couldn’t save your choice');
    location.replace(url);
  }
  const themeRows = () =>
    '<div class="hdr">Theme</div><div class="grp" role="radiogroup" aria-label="Theme">' +
    THEMES.map(
      (t) =>
        '<button class="row" data-a="setTheme" data-v="' +
        t[0] +
        '" role="radio" aria-checked="' +
        (t[0] === THEME) +
        '"' +
        (themeWait() ? ' aria-disabled="true" style="opacity:0.4"' : '') +
        '><span class="lbl">' +
        t[1] +
        '</span><span class="acc setchk" aria-hidden="true">' +
        (t[0] === THEME ? ICON.check : '') +
        '</span></button>'
    ).join('') +
    '</div>' +
    '<p class="foot">' +
    (THEME_WAIT[themeWait()] ||
      'Classic is the app as it was before the redesign. Both use the same songs, takes and sessions, and switching reopens the app. This setting stays on ' +
        thisDev() +
        ' and isn’t in backups.') +
    '</p>';
  const REDUCE = [
    ['system', () => 'Match ' + deviceName()],
    ['on', () => 'On'],
    ['off', () => 'Off'],
  ];

  /* ----- what the main list shows on the right ----- */
  function backupVal() {
    const lb = D.lastBackup;
    if (!lb) return { t: 'Never', warn: true };
    const r = relDay(lb);
    return { t: r.charAt(0).toUpperCase() + r.slice(1), warn: (Date.now() - new Date(lb)) / 864e5 > 14 };
  }
  // bytes on this device, by kind (app data is the saved JSON, which is what a restore brings back)
  function sizes() {
    let app = 0;
    try {
      app = (localStorage.getItem('vocalTracker') || '').length + (localStorage.getItem('vocalDraft') || '').length;
    } catch (e) {}
    app += SAFE.bytes(); // Q11: the safety copies (before an upgrade, and any rescued data) are your data too
    const cm = COACH.meta();
    return [
      { k: 'rec', l: 'Recordings', b: TAKES.reduce((a, t) => a + (+t.size || 0), 0), c: 'var(--marigold)' },
      { k: 'trk', l: 'Song tracks', b: TRACK.bytes(), c: 'var(--sky)' },
      { k: 'cv', l: 'Coach video', b: cm ? +cm.size || 0 : 0, c: 'var(--teal)' },
      { k: 'app', l: 'Sessions and songs', b: app, c: 'var(--lilac)' },
      { k: 'mel', l: 'Sheet music', b: MELODY.bytes(), c: 'var(--pink)' }, // Q42; read by k, not by position (H45)
    ];
  }
  const total = () => sizes().reduce((a, s) => a + s.b, 0);
  const mb = (b) => {
    const m = b / 1048576;
    return (m >= 100 ? Math.round(m) : m >= 10 ? m.toFixed(0) : m >= 0.1 ? m.toFixed(1) : m > 0 ? '0.1' : '0') + ' MB';
  };
  function vals() {
    const b = backupVal();
    return {
      backup: b,
      storage: { t: mb(total()) },
      recall: { t: peekSecs() + ' s' },
      coach: { t: COACH.busy() ? 'Adding…' : COACH.has() ? 'Added' : 'Not added' },
      voice: { t: PAT.vals().voice },
      player: { t: PAT.vals().player },
      appear: { t: '' },
      access: { t: { system: 'System', on: 'On', off: 'Off' }[reduceMode()] },
    };
  }

  /* ----- the main list ----- */
  function row(k, v) {
    return (
      '<button class="row" data-a="setPg" data-v="' +
      k +
      '" data-zk="set:' +
      k +
      '" data-push>' +
      ico(k) +
      '<span class="lbl">' +
      TITLE[k] +
      '</span><span class="mut' +
      (v.warn ? ' setwarn' : '') +
      '">' +
      esc(v.t) +
      '</span>' +
      chev +
      '</button>'
    );
  }
  function main() {
    const v = vals();
    return (
      '<h1>Settings</h1>' +
      '<div class="grp tiled">' +
      row('backup', v.backup) +
      row('storage', v.storage) +
      '</div>' +
      '<div class="grp tiled setgap">' +
      row('recall', v.recall) +
      row('coach', v.coach) +
      // Q04: the Marks guide's door (no value; its pages are the guide's own, so Back returns here)
      '<button class="row" data-a="gdOpen" data-v="home" data-zk="mk:guide" data-push>' +
      ico('guide') +
      '<span class="lbl">Marks guide</span>' +
      chev +
      '</button>' +
      row('voice', v.voice) + // Q32: your voice range and the pattern player's sound (patterns.js)
      row('player', v.player) +
      row('appear', v.appear) +
      row('access', v.access) +
      '</div>' +
      '<div class="grp tiled setgap">' +
      '<button class="row" data-zk="log" data-push data-a="openLog">' +
      ico('log') +
      '<span class="lbl">Changelog</span><span class="mut">' +
      APP_VERSION +
      '</span>' +
      chev +
      '</button>' +
      '<a class="row" href="' +
      REPO +
      '" target="_blank" rel="noopener" id="githubLink">' +
      ico('code') +
      '<span class="lbl">View on GitHub</span><span class="mut">' +
      out +
      '</span></a></div>' +
      '<div class="grp setgap">' +
      '<button class="row" data-a="sheet" data-v="resetMonth"><span class="lbl dng">Reset this month’s minutes</span></button>' +
      '<button class="row" data-a="sheet" data-v="resetAll"><span class="lbl dng">Reset all data</span></button></div>' +
      '<button class="setfoot" data-zk="log" data-push data-a="openLog" aria-label="Vocal Sessions ' +
      APP_VERSION +
      ', ' +
      RELEASE_DATE +
      '. Open the changelog"><img src="icon.png?v=4" alt="" width="60" height="60"><b>Vocal Sessions</b><span>' +
      APP_VERSION +
      ' · ' +
      RELEASE_DATE +
      '</span></button>'
    );
  }

  /* ----- the pages ----- */
  const hero = (k, text) =>
    '<div class="sethero">' + ico(k, true) + '<h1>' + TITLE[k] + '</h1><p>' + text + '</p></div>';

  // Q80 a page's first line, under its title
  const lead = (t) => '<p class="gdlead">' + t + '</p>';

  function backup() {
    const b = backupVal(),
      lb = D.lastBackup;
    return (
      hero(
        'backup',
        'Saves your sessions, minutes, exercises, songs with their lyrics and marks, and recordings in one file. Keep it in iCloud Drive. Import it if you add the app again or move to a new device.'
      ) +
      '<div class="grp setgap">' +
      '<button class="row" data-a="exportPrep"><span class="lbl acc">Export backup</span>' +
      ICON.share +
      '</button>' +
      '<button class="row" data-a="importPick"><span class="lbl acc">Import backup</span>' +
      chev +
      '</button>' +
      '<button class="row" data-a="checkPick"><span class="lbl acc">Check a backup</span>' +
      chev +
      '</button>' +
      (UNDO
        ? '<button class="row" data-a="sheet" data-v="undoRestore"><span class="lbl acc">Undo last restore<small>Restored ' +
          shortDate(UNDO.at) +
          ' at ' +
          timeOf(UNDO.at) +
          '</small></span>' +
          chev +
          '</button>'
        : '') +
      '</div>' +
      '<p class="foot' +
      (b.warn ? ' warn' : '') +
      '">' +
      (lb ? 'Last backed up ' + shortDate(lb) + ' at ' + timeOf(lb) : 'Never backed up') +
      (b.warn && lb ? '. It’s been over two weeks.' : '') +
      '</p>' +
      '<p class="foot">You can leave recordings out when you export. Song tracks and the coach video stay on this ' +
      deviceName() +
      ' and are never backed up.</p>' +
      rescuedRows() +
      '<div class="hdr">Backup files</div><div class="grp">' +
      '<button class="row" data-a="sheet" data-v="bkLog"><span class="lbl">Backup history</span><span class="mut">' +
      loadLog().length +
      '</span>' +
      chev +
      '</button>' +
      '<button class="row" data-a="sheet" data-v="bkGuide"><span class="lbl">Where backups go</span>' +
      chev +
      '</button>' +
      '<button class="row" data-a="saveReadme"><span class="lbl acc">Save a read-me file</span>' +
      ICON.share +
      '</button></div>'
    );
  }

  // Q11: saved data that couldn't be read, kept exactly as it was, to save as a file or delete
  function rescuedRows() {
    const r = SAFE.rescued();
    if (!r.length) return '';
    return (
      '<div class="hdr">Rescued data</div><div class="grp">' +
      r
        .map(
          (c) =>
            '<button class="row" data-a="rescueSave" data-k="' +
            esc(c.key) +
            '"><span class="lbl acc">Save the rescued copy<small>' +
            (c.why === 'song' ? 'A song couldn’t be read' : c.why === 'melody' ? 'Sheet music couldn’t be read' : 'Couldn’t be read') +
            ' on ' +
            shortDate(c.at) +
            ' at ' +
            timeOf(c.at) +
            ' · ' +
            mb(c.bytes) +
            '</small></span>' +
            ICON.share +
            '</button>' +
            '<button class="row" data-a="sheet" data-v="rescueDel" data-k="' +
            esc(c.key) +
            '"><span class="lbl dng">Delete the rescued copy</span></button>'
        )
        .join('') +
      '</div><p class="foot">This is a copy of the data the app couldn’t read, kept on ' +
      thisDev() +
      ' so you don’t lose it. Save it to Files. It can usually be repaired.</p>'
    );
  }

  function storage() {
    const s = sizes(),
      all = s.reduce((a, x) => a + x.b, 0),
      shown = s.filter((x) => x.b > 0);
    return (
      hero('storage', 'What’s using space on this ' + deviceName() + '. Everything stays on your device.') +
      '<div class="setuse" role="img" aria-label="' +
      mb(all) +
      ' used: ' +
      shown.map((x) => x.l + ' ' + mb(x.b)).join(', ') +
      '"><div class="setuse-t">' +
      mb(all).replace(' ', '<small>') +
      '</small></div><div class="setbar" aria-hidden="true">' +
      (all
        ? shown
            .map((x) => '<i style="flex:' + Math.max(x.b / all, 0.012).toFixed(4) + ';background:' + x.c + '"></i>')
            .join('')
        : '<i style="flex:1;background:var(--fill)"></i>') +
      '</div><div class="setkey" aria-hidden="true">' +
      s.map((x) => '<span><i style="background:' + x.c + '"></i>' + x.l + '</span>').join('') +
      '</div></div>' +
      '<div class="grp setgap">' +
      TAKE.storageRows() + // Recordings · n takes · x MB, and Review old takes (3.20)
      TRACK.storageRow() +
      MELODY.storageRows() + // Q42 sheet music: scores and prints, Remove prints, keep scores
      COACH.storageRow() +
      '<div class="row"><span class="lbl">Sessions and songs</span><span class="mut">' +
      mb(s.find((x) => x.k === 'app').b) +
      '</span></div></div>' +
      MELODY.orphanRows() + // Q42 Sheet music without a song, each with Delete
      '<div class="grp setgap">' +
      '<button class="row" data-a="sheet" data-v="persist"><span class="lbl">Storage protection<small>' +
      (PERSIST === true
        ? 'iOS won’t clear the app’s data to free up space'
        : PERSIST === false
          ? 'iOS could clear it if your ' + deviceName() + ' runs very low on space'
          : PERSIST === 'na'
            ? 'This browser doesn’t offer it. Keep backing up.'
            : 'Checking…') +
      '</small></span><span class="mut">' +
      persistVal() +
      '</span>' +
      chev +
      '</button></div>'
    );
  }

  function recall() {
    return (
      '<h1>Recall</h1>' +
      lead('How long a hidden line shows when you tap it in Recall. Hold a line to keep it showing until you let go.') +
      '<div class="hdr">Peek length</div>' +
      '<div class="seg pk-seg wide" role="group" aria-label="Peek length"><span class="pk-seg-ind" aria-hidden="true"></span>' +
      PEEKS.map(
        (n) =>
          '<button data-a="peekLen" data-v="' +
          n +
          '" class="' +
          (peekSecs() === n ? 'on' : '') +
          '" aria-pressed="' +
          (peekSecs() === n) +
          '" aria-label="' +
          n +
          (n === 1 ? ' second' : ' seconds') +
          '">' +
          n +
          ' s</button>'
      ).join('') +
      '</div>' +
      // Q80 a hidden line to try it on (from the redesign's page review): it shows for the length picked
      '<div class="hdr">Try it: tap the line</div><button class="trypeek c-lilac" data-a="peekTry"><span>Let the river know my name</span></button>'
    );
  }

  function coach() {
    return '<h1>Coach video</h1>' + COACH.settings(true);
  }

  function appear() {
    return (
      '<h1>Appearance</h1>' +
      lead('Light and dark follow your ' + deviceName() + '.') +
      themeRows() +
      '<div class="grp setgap">' +
      '<button class="row" data-a="setIds" role="switch" aria-checked="' +
      idsOn() +
      '"><span class="lbl">Show screen IDs</span>' +
      switchHTML(idsOn()) +
      '</button></div>' +
      '<p class="foot">A small label in the corner with each screen’s ID, such as VS-001, for pointing at a screen in a note. This setting stays on ' +
      thisDev() +
      ' and isn’t in backups.</p>'
    );
  }

  function access() {
    const m = reduceMode();
    return (
      '<h1>Accessibility</h1>' +
      lead('Reduce movement and make the glass less see-through.') +
      '<div class="hdr">Reduce motion</div><div class="grp" role="radiogroup" aria-label="Reduce motion">' +
      REDUCE.map(
        (r) =>
          '<button class="row" data-a="setReduce" data-v="' +
          r[0] +
          '" role="radio" aria-checked="' +
          (m === r[0]) +
          '"><span class="lbl">' +
          r[1]() +
          '</span><span class="acc setchk" aria-hidden="true">' +
          (m === r[0] ? ICON.check : '') +
          '</span></button>'
      ).join('') +
      '</div>' +
      '<p class="foot">Swaps zooms and slides for short fades. Match ' +
      deviceName() +
      ' follows Reduce Motion in your ' +
      deviceName() +
      '’s Accessibility settings' +
      (m === 'system' ? ', which is ' + (MOTION.reduced() ? 'on' : 'off') + ' at the moment' : '') +
      '.</p>' +
      '<div class="hdr">Transparency</div><div class="grp">' +
      '<button class="row" data-a="setTransp" role="switch" aria-checked="' +
      transpSet() +
      '"><span class="lbl">Reduce transparency</span>' +
      switchHTML(transpSet()) +
      '</button></div>' +
      '<p class="foot">Makes the glass more solid, so what’s on it is easier to read. ' +
      (transpSet() || !(tmq && tmq.matches)
        ? 'This setting stays on ' + thisDev() + ' and isn’t in backups.'
        : 'On at the moment, because this browser’s own Reduce Transparency setting is on.') +
      '</p>' +
      '<div class="hdr">Tuning</div><div class="grp">' +
      '<button class="row" data-a="setSlow" role="switch" aria-checked="' +
      slow() +
      '"><span class="lbl">Slow motion</span>' +
      switchHTML(slow()) +
      '</button></div>' +
      '<p class="foot">Plays every animation four times slower, to check how it feels. This setting stays on ' +
      thisDev() +
      ' and isn’t in backups.</p>'
    );
  }

  function page() {
    const f = { backup, storage, recall, coach, appear, access, voice: PAT.voicePage, player: PAT.playerPage }[U.setPg];
    return f ? f() : main();
  }
  const title = () => TITLE[U.setPg] || 'Settings';

  let tryT; // Recall's Try it: hides the line again

  /* ----- getting around ----- */
  function open(k) {
    if (!PAGES.includes(k)) return;
    U.setFrom = null;
    go(() => {
      U.tab = 'settings';
      U.view = 'set';
      U.setPg = k;
    });
  }
  // Back to the main list, or (Q32) to the exercise page Your voice was opened from
  function back() {
    const f = U.setFrom;
    U.setFrom = null;
    go(() => {
      U.setPg = null;
      if (f) {
        U.tab = f.tab;
        U.view = f.view;
        return;
      }
      U.tab = 'settings';
      U.view = null;
    });
  }
  // Settings is on screen (the main list or one of its pages), so it can be redrawn when something changes
  const shown = () => U.tab === 'settings' && (!U.view || U.view === 'set');

  Object.assign(SG_ACT, {
    setPg: (el, v) => open(v),
    setPgBack: () => back(),
    peekTry: (el) => {
      clearTimeout(tryT);
      el.classList.add('show');
      tryT = setTimeout(() => el.classList.remove('show'), peekSecs() * 1000);
    },
    setReduce: (el, v) => {
      setReduce(v);
      rerender();
    },
    setSlow: () => {
      MOTION.setSpeed(slow() ? 1 : 4);
      rerender();
    },
    setTransp: () => {
      setTransp(!transpSet());
      rerender();
    },
    setTheme: (el, v) => setTheme(v),
    setIds: () => {
      setIds(!idsOn());
      rerender();
    },
  });

  return {
    main,
    page,
    title,
    open,
    back,
    shown,
    reduceMode,
    setReduce,
    sizes,
    PAGES,
    idsOn,
    setIds,
    transpOn,
    setTransp,
  };
})();

function scrSettings() {
  return SET.main();
}
