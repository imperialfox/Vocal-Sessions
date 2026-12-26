/* Vocal Sessions · events.js
   Taps and typing: swipe to delete, no zooming, and every button action.
   Plain script (not a module): files share one global scope and load in the order listed in index.html. */

/* ===== Swipe to delete ===== */
let swT = null,
  swOpen = null,
  swJustMoved = 0;
function closeSwipes(except) {
  document.querySelectorAll('.sw.open').forEach((s) => {
    if (s !== except) {
      s.classList.remove('open');
      s.querySelector('.fg').style.transform = '';
    }
  });
  if (!except) swOpen = null;
}
document.addEventListener(
  'touchstart',
  (e) => {
    const s = e.target.closest('.sw');
    if (swOpen && swOpen !== s) closeSwipes();
    if (!s) return;
    const t = e.touches[0];
    swT = { s, x: t.clientX, y: t.clientY, dx: 0, base: s.classList.contains('open') ? -88 : 0, lock: null };
  },
  { passive: true }
);
document.addEventListener(
  'touchmove',
  (e) => {
    if (!swT) return;
    const t = e.touches[0],
      dx = t.clientX - swT.x,
      dy = t.clientY - swT.y;
    if (swT.lock === null) {
      if (Math.abs(dx) < 8 && Math.abs(dy) < 8) return;
      swT.lock = Math.abs(dx) > Math.abs(dy) ? 'x' : 'y';
    }
    if (swT.lock !== 'x') return;
    swT.dx = dx;
    swT.s.classList.add('dragging');
    const x = Math.max(-120, Math.min(0, swT.base + dx));
    swT.s.querySelector('.fg').style.transform = 'translateX(' + x + 'px)';
  },
  { passive: true }
);
document.addEventListener('touchend', () => {
  if (!swT) return;
  const s = swT.s;
  s.classList.remove('dragging');
  if (swT.lock === 'x') {
    swJustMoved = Date.now();
    const x = swT.base + swT.dx;
    const open = x < -44;
    s.classList.toggle('open', open);
    s.querySelector('.fg').style.transform = open ? 'translateX(-88px)' : '';
    swOpen = open ? s : null;
  }
  swT = null;
});

/* ===== No zooming (iOS ignores user-scalable=no, so block pinch and double-tap here) ===== */
['gesturestart', 'gesturechange', 'gestureend'].forEach((t) =>
  document.addEventListener(t, (e) => e.preventDefault(), { passive: false })
);
document.addEventListener(
  'touchmove',
  (e) => {
    if (e.touches.length > 1) e.preventDefault();
  },
  { passive: false }
);
// double-tap zoom is turned off by touch-action:manipulation in the CSS, which keeps quick taps working

/* ===== Events ===== */
$('importIn').addEventListener('change', (e) => {
  const f = e.target.files && e.target.files[0];
  e.target.value = '';
  if (f) readBackupFile(f);
});
document.addEventListener('click', (e) => {
  if (ZOOM.swallow(e) || SCLOCK.swallow(e)) {
    e.preventDefault();
    return;
  }
  const el = e.target.closest('[data-a]');
  if (Date.now() - swJustMoved < 350 && !(el && el.classList.contains('swdel'))) {
    e.preventDefault();
    return;
  }
  if (swOpen && !(el && el.classList.contains('swdel')) && !e.target.closest('#layer')) {
    const inOpen = e.target.closest('.sw') === swOpen;
    closeSwipes();
    if (inOpen) {
      e.preventDefault();
      return;
    }
  }
  if (!el) return;
  if (el.classList.contains('scrim') && e.target !== el) return;
  ZOOM.tap(el); // a card (data-zk) zooms into the page it opens; a Back button shrinks the page back into its card
  const a = el.dataset.a,
    v = el.dataset.v,
    k = el.dataset.k;
  const here = () => (U.sheet ? { sheet: U.sheet, sd: U.sd } : null);
  switch (a) {
    case 'tab':
      U.clock = false;
      if (sgTabTap(v)) break;
      if (v === 'find') return FIND.open(); // Q77 Search, with its field ready to type in
      go(() => {
        U.tab = v;
        U.view = null;
      });
      break;
    case 'openSettings':
      U.clock = false;
      // Q50 the door rule: a top bar button that opens a page pushes it (iPhone; iPad and Mac keep their own doors), and
      // Back to Today (setBack) slides it away
      if (!MQ.reg.matches) ZOOM.armPush('settings');
      go(() => {
        U.tab = 'settings';
        U.view = null;
      });
      break;
    case 'setBack':
      go(() => {
        U.tab = 'today';
        U.view = null;
      });
      break;
    case 'openCal':
      U.calMonth = new Date(new Date().getFullYear(), new Date().getMonth(), 1);
      U.calDay = null;
      U.sheet = 'calendar';
      U.sd = {};
      rerender();
      DET.calendarIn();
      break;
    case 'calMove': {
      const m = U.calMonth;
      U.calMonth = new Date(m.getFullYear(), m.getMonth() + +v, 1);
      U.calDay = null;
      rerender();
      DET.calendarIn();
      break;
    }
    case 'calDay': {
      const r = el.getBoundingClientRect();
      U.calDay = U.calDay === +v ? null : +v;
      rerender();
      if (U.calDay) ZOOM.dayIn(r); // the day's sessions grow out of the day
      break;
    }
    case 'calSession':
      // Q62 from Today's day sheet, back to it
      U.sd = { k, ret: U.sheet === 'tdDay' ? { sheet: 'tdDay', sd: U.sd } : 'calendar' };
      U.sheet = D.songSessions.some((x) => x.id === k) ? 'songSession' : 'session';
      rerender();
      break;
    case 'start':
      if (X)
        return toast(isSong() ? 'Save or discard your song practice first' : 'Finish or discard your session first');
      newSession();
      go(() => {
        U.view = 'found';
      });
      break;
    case 'tdSong': {
      // Q62 Today's Songs card: Song practice (VS-012) on the song it shows; no songs yet opens New song (VS-051)
      if (isSong() && X.start && songById(X.song)) {
        go(() => {
          U.view = 'song';
        });
        break;
      }
      const p = tdSongPick();
      if (!p) {
        SG_ACT.sgNew();
        break;
      }
      SG_ACT.sgPractise(el, null, p.sg.id);
      break;
    }
    case 'tdDay':
      // Q62 a day on Today's week line: that day's sessions (VS-111), as the calendar's day shows them
      U.sheet = 'tdDay';
      U.sd = { d: +v };
      rerender();
      break;
    case 'tdTakes':
      // Q62 Today's All takes row pushes the All takes page (VS-109)
      go(() => {
        U.view = 'takes';
      });
      break;
    case 'takesBack':
      go(() => {
        U.view = null;
        U.tab = 'today';
      });
      break;
    case 'tdTakeSong': {
      // Q62 the Latest take's song: (Q70) its Takes page over its song page with the take open, as Search opens it
      const tk = TAKES.find((t) => t.id === k);
      if (!tk || !songById(tk.songId)) break;
      if (rec) return toast('Stop recording first');
      TAKE.openAt(k);
      break;
    }
    case 'resume':
      go(() => {
        U.view = isSong() ? 'song' : X.fEnd ? (X.rEnd ? 'app' : 'rot') : 'found';
      });
      break;
    case 'discardYes':
      if (rec) stopRec();
      stopPlayback();
      X = null;
      saveDraft();
      U.clock = false;
      U.sheet = null;
      if (U.view)
        go(() => {
          U.view = null;
          U.tab = 'today';
        });
      else rerender();
      break;
    case 'exit': {
      U.clock = false;
      // Q50 Song practice opened from a song page goes back there (and slides away); everything else goes to Today
      const f = U.view === 'song' && U.spFrom && U.spFrom.tab === U.tab ? U.spFrom : null; // not after a Resume from Today
      U.spFrom = null;
      go(() => {
        if (f) {
          U.tab = f.tab;
          U.view = f.view;
          return;
        }
        U.view = null;
        U.tab = 'today';
      });
      break;
    }
    case 'view':
      go(() => {
        U.view = v;
      });
      break;
    case 'openEx':
      if (split()) {
        const was = U.tab;
        U.exId = k;
        U.exTab = 'summary';
        U.exLv = U.exMore = null;
        if (was !== 'exercises')
          go(() => {
            U.tab = 'exercises';
            U.view = null;
          });
        else rerender();
        break;
      }
      go(() => {
        U.prevTab = U.tab;
        U.view = 'ex';
        U.exId = k;
        U.exTab = 'summary';
        U.exLv = U.exMore = null;
      });
      break;
    case 'openLog':
      LOGSEEN.clear();
      fetchChangelog();
      go(() => {
        U.prevTab = U.tab;
        U.view = 'log';
        U.logPick = null;
        U.logDrawn = false;
      });
      break;
    case 'logRetry':
      LOG_STATE = 'idle';
      fetchChangelog();
      rerender();
      break;
    case 'logBack':
      go(() => {
        U.view = null;
        U.tab = 'settings';
      });
      break;
    case 'logMode':
      segPick(el);
      U.logAll = v === 'all';
      setTimeout(rerender, 180);
      break;
    case 'logMore': {
      const i = U.logOpen.indexOf(k);
      if (i < 0) U.logOpen.push(k);
      else U.logOpen.splice(i, 1);
      const card = el.closest('.tl-item'),
        top = card ? card.getBoundingClientRect().top : 0;
      rerender();
      const nc = $(logId(k));
      if (nc) {
        if (i >= 0) window.scrollBy(0, nc.getBoundingClientRect().top - top);
      }
      break;
    }
    case 'lgpick':
      U.logPick = U.logPick === +k ? null : +k;
      updateLogCard();
      break;
    case 'lgjump': {
      const t = $(logId(k));
      if (t) {
        t.classList.add('seen');
        LOGSEEN.add(t.dataset.r);
        const y = t.getBoundingClientRect().top + window.scrollY - 110;
        window.scrollTo({
          top: y,
          behavior: MOTION.reduced() ? 'auto' : 'smooth',
        });
        const c = t.querySelector('.tl-card');
        setTimeout(() => {
          c.classList.add('flash');
          setTimeout(() => c.classList.remove('flash'), 1200);
        }, 350);
      }
      break;
    }
    case 'exBack':
      go(() => {
        U.view = null;
        U.tab = U.prevTab || 'exercises';
      });
      break;
    case 'exLevel': // Q32: the page shows that level's facts, words and starting notes
      U.exLv = { id: U.exId, lv: +v };
      rerender();
      break;
    case 'exMore':
      U.exMore = U.exId;
      rerender();
      break;
    case 'exTab':
      segPick(el);
      U.exTab = v;
      setTimeout(() => {
        rerender();
        if (v === 'history') DET.exLine();
      }, 180);
      break;
    case 'histTab':
      segPick(el);
      U.histTab = v;
      setTimeout(() => {
        rerender();
        DET.listIn();
      }, 180);
      break;
    case 'eflv':
      if (E) {
        E.f = E.f || {};
        E.f[k] = +v;
        segPick(el);
      }
      break;
    case 'erlv':
      if (E) {
        E.rot[k] = +v;
        segPick(el);
      }
      break;
    case 'song':
      if (rec) return toast('Stop recording first');
      stopPlayback();
      X.song = k;
      U.spPick = false;
      saveDraft();
      rerender();
      break;
    case 'spChange': // Q79 Song practice's card opens the list of songs
      U.spPick = !U.spPick;
      rerender();
      break;
    case 'rec':
      rec ? stopRec() : startRec();
      break;
    case 'recOver': // Q16: record over the track, with headphones or through the speaker
      recOver(v);
      break;
    case 'playTake':
      playTake(k);
      break;
    case 'shareTake':
      shareTake(k);
      break;
    case 'star':
      (async () => {
        const t = TAKES.find((x) => x.id === k);
        if (!t) return;
        t.star = !t.star;
        await putTake(t);
        await refreshTakes();
        rerender();
        if (t.star)
          DET.starPop(
            document.querySelector('#layer .ibtn.star.on[data-k="' + k + '"], .ibtn.star.on[data-k="' + k + '"]')
          );
      })();
      break;
    case 'cta':
      if (U.view === 'song') {
        if (!X.start)
          return toast(X.song ? 'Your practice starts with your first take' : 'Pick a song, then record a take');
        if (!X.song) return toast('Pick a song first');
        if (rec) return toast('Stop recording first');
        stopPlayback();
        startFinish();
      } else if (!OP.settling()) OP.advance(); // Q19: Foundation, Rotation and Application on one page (onepage.js)
      break;
    // Q19 the one-page session
    case 'ring':
      OP.ring(el);
      break;
    case 'rcue':
      OP.cue(el);
      break;
    case 'rown':
      OP.own(el);
      break;
    case 'flowOpen':
      OP.reopen(+v);
      break;
    case 'flowDone':
      OP.reclose();
      break;
    case 'rSort':
      OP.sortMenu(el);
      break;
    case 'rSortPick':
      OP.sortPick(v);
      break;
    case 'finHere':
      if (!OP.settling()) OP.finishHere(); // Q85: not the second half of a double tap
      break;
    case 'longOk': {
      const m = Math.round(+($('longMins') || {}).value || 0);
      const max = Math.round(elapsedSec() / 60);
      if (!(m >= 1)) return toast('Enter the minutes you practised');
      X.minsOverride = Math.min(m, max);
      saveDraft();
      afterLong(); // Q20: a focused session is saved; song practice asks how it went
      break;
    }
    case 'longAll':
      X.minsOverride = null;
      saveDraft();
      afterLong();
      break;
    case 'saveHow':
      finishSession();
      break;
    case 'skipHow':
      X.how = [];
      X.howNote = '';
      finishSession();
      break;
    // Q22 the session clock (sclock.js): out of the timer pill, and back into it
    case 'clock':
      SCLOCK.open();
      break;
    case 'clockClose':
      SCLOCK.close();
      break;
    case 'pauseToggle':
      if (!X || !X.start) break;
      togglePause();
      rerender();
      break;
    /* 3.16 the coach video (coach.js) */
    case 'openCoach':
      COACH.open(k);
      break;
    case 'coachBack':
      COACH.back();
      break;
    case 'coachSettings':
      COACH.toSettings();
      break;
    case 'coachAdd':
      $('coachIn').click();
      break;
    case 'coachDel':
      COACH.remove();
      break;
    case 'coachPlay':
      COACH.toggle();
      break;
    case 'coachFS':
      COACH.fullscreen();
      break;
    case 'coachSkip':
      COACH.skip(+v);
      break;
    case 'coachLv':
      segPick(el);
      COACH.setLevel(+v);
      break;
    case 'coachLoop':
      COACH.toggleLoop();
      break;
    case 'coachSpeed':
      COACH.cycleSpeed();
      break;
    case 'coachEx':
      COACH.cue(k, 1, true); // Level 1 (Q25)
      break;
    case 'coachX':
    case 'fwX':
      fwClose(); // 3.20: ✕ on the floating window, for every kind of sound
      break;
    case 'fwOpen': {
      const fk = fwKindNow();
      if (fk) fk.open();
      break;
    }
    // Q26: the coach video's picture in picture (window.js)
    case 'fwVTap':
      fwVTap();
      break;
    case 'fwSkip':
      COACH.skip(+v);
      fwCtl(true);
      fwTick();
      break;
    case 'fwLv':
      COACH.setLevel(+v); // as the player's L1 · L2 · L3 (Q25): the lit level starts again
      fwCtl(true);
      fwTick();
      break;
    case 'fwTab':
      fwTuckOut();
      break;
    case 'fwToggle': {
      const fk = fwKindNow();
      if (!fk) break;
      if (FW.ctl) fwCtl(true); // Q26: the controls stay a while longer
      FW.winAt = Date.now(); // 3.20: paused from the window, so the window stays
      fk.toggle();
      fwUpdate();
      break;
    }
    case 'exNote':
      U.noteOpen = null;
      {
        const r = here();
        U.sheet = 'exNote';
        U.sd = { k, src: el.dataset.src || '', ret: r };
      }
      rerender();
      break;
    case 'takeNote':
      U.noteOpen = null;
      {
        const r = here();
        U.sheet = 'takeNote';
        U.sd = { k, ret: r };
      }
      rerender();
      break;
    case 'xnClear': {
      const T = noteTarget();
      if (T && T.xn) delete T.xn[U.sd.k];
      if (T === X) saveDraft();
      closeSheet();
      break;
    }
    case 'wTog': {
      const arr = selArr();
      if (!arr) break;
      const i = arr.indexOf(v);
      if (i < 0) arr.push(v);
      else arr.splice(i, 1);
      el.classList.toggle('on', i < 0);
      el.setAttribute('aria-pressed', i < 0);
      if (U.sheet === 'how' || (U.sheet === 'exNote' && noteTarget() === X)) saveDraft();
      if (U.sheet === 'takeNote') noteSoon(U.sd.k); // Q85
      break;
    }
    case 'addWord': {
      const r = here();
      U.sheet = 'addWord';
      U.sd = { key: k, ret: r };
      rerender();
      setTimeout(() => {
        const i = $('wordIn');
        if (i) i.focus();
      }, 250);
      break;
    }
    case 'saveWord': {
      const w = (($('wordIn') || {}).value || '').trim().replace(/\s+/g, ' ');
      const key = U.sd.key,
        r = U.sd.ret;
      if (w) {
        D.words[key] = D.words[key] || [];
        if (!D.words[key].includes(w)) D.words[key].push(w);
        save();
      }
      if (r) {
        U.sheet = r.sheet;
        U.sd = r.sd || {};
      } else U.sheet = null;
      if (w) {
        const arr = selArr();
        if (arr && !arr.includes(w)) arr.push(w);
        if (U.sheet === 'how' || (U.sheet === 'exNote' && noteTarget() === X)) saveDraft();
        if (U.sheet === 'takeNote') noteSoon(U.sd.k); // Q85
        toast('Saved for next time');
      }
      rerender();
      break;
    }
    case 'editSess': {
      const ss = findSess(k);
      if (!ss) break;
      E = JSON.parse(JSON.stringify(ss));
      E.kind = ss.kind || 'focused';
      E.dateStr = isoDay(new Date(ss.date));
      E.how = E.how || [];
      E.howNote = E.howNote || '';
      E.xn = E.xn || {};
      if (E.kind !== 'song' && (!E.split || E.mixed)) {
        E.mixed = true;
      }
      const r = here();
      U.noteOpen = null;
      U.sheet = 'edit';
      U.sd = { k, ret: r };
      rerender();
      break;
    }
    case 'saveEdit':
      if (E) {
        const m = +E.mins;
        if (!(m >= 1 && m <= 600)) {
          toast('Enter minutes between 1 and 600');
          break;
        }
        if (E.kind !== 'song' && !E.mixed && E.split) {
          const f = +E.split.f,
            r = +E.split.r;
          if (!(f >= 0 && r >= 0) || f + r > m) {
            toast('Foundation and Rotation can’t add up to more than the total');
            break;
          }
        }
        applyEdit();
        toast('Changes saved');
      }
      closeSheet();
      break;
    case 'sheet':
      if ((v === 'session' || v === 'songSession') && split() && U.view === 'all' && !U.sheet) {
        U.sel = k;
        rerender();
        break;
      }
      if (U.sheet === 'takeNote') noteKeep(true); // Q85: Delete take opens over the note, and Cancel keeps it
      U.sheet = v;
      U.sd = { k };
      rerender();
      break;
    case 'peekLen':
      segPick(el);
      D.prefs = D.prefs || {};
      D.prefs.peek = +v;
      save();
      break;
    case 'goalOpen':
      // the weekly goal opens Progress on this week's focused sessions (song practice never counts towards it); the
      // remembered range (Q90) stays as it was picked
      U.histTab = 'sessions';
      U.range = 'W';
      U.roff = 0;
      U.pick = null;
      U.sheet = null;
      U.clock = false;
      go(() => {
        U.tab = 'history';
        U.view = null;
      });
      break;
    case 'openAll':
      U.histTab = v === 'songs' ? 'songs' : 'sessions';
      U.sel = null;
      U.sheet = null;
      go(() => {
        U.prevTab = U.tab;
        U.tab = 'history';
        U.view = 'all';
      });
      break;
    case 'allBack':
      go(() => {
        U.view = null;
        U.tab = U.prevTab && U.prevTab !== 'history' ? U.prevTab : 'history';
      });
      break;
    case 'prange':
      segPick(el);
      U.range = v;
      saveRange(v);
      U.roff = 0;
      U.pick = null;
      setTimeout(() => updatePcard({ dir: 0 }), 150);
      break;
    case 'pnav':
      U.roff = Math.min(0, (U.roff || 0) + +v);
      U.pick = null;
      updatePcard({ dir: +v < 0 ? -1 : 1 });
      break;
    case 'esplit':
      if (E) {
        segPick(el);
        if (v === 'timed') {
          const sp = E.split && !E.mixed ? E.split : vidSplit(E);
          E.split = { f: Math.round(sp.f), r: Math.round(sp.r), a: 0 };
          E.mixed = false;
        } else {
          E.mixed = true;
        }
        setTimeout(rerender, 160);
      }
      break;
    case 'close':
      closeSheet();
      break;
    case 'focus':
      document.querySelectorAll('#focusChips .chip').forEach((c) => c.classList.toggle('on', c === el));
      break;
    case 'saveEx': {
      const n = ($('exName').value || '').trim(),
        err = $('exErr');
      if (!n) {
        err.textContent = 'Enter a name';
        err.hidden = false;
        return;
      }
      const f = (document.querySelector('#focusChips .chip.on') || {}).dataset;
      const id = 'c_' + Date.now().toString(36);
      DET.arm();
      D.custom.push({ id, name: n, focus: f ? f.v : 'custom', what: ($('exWhat').value || '').trim() });
      save();
      U.sheet = null;
      rerender();
      toast('Exercise added');
      if (X && U.view === 'rot') OP.nudge('r:' + id); // Q19: it's in More exercises, ready to tap
      break;
    }
    case 'saveWhat': {
      const e = D.custom.find((x) => x.id === k);
      if (e) {
        e.what = ($('whatIn').value || '').trim();
        save();
      }
      U.sheet = null;
      rerender();
      break;
    }
    case 'saveSong': {
      const n = ($('songIn').value || '').trim(),
        err = $('songErr');
      if (!n) {
        err.textContent = 'Enter a song name';
        err.hidden = false;
        return;
      }
      const id = 'g_' + Date.now().toString(36);
      D.songs.push({ id, name: titleCase(n), artist: '', added: Date.now(), pinned: false });
      save();
      if (X && (U.view === 'app' || U.view === 'song')) {
        X.song = id;
        saveDraft();
      }
      U.sheet = null;
      rerender();
      toast('Song added');
      break;
    }
    case 'delEx':
      DET.arm();
      D.custom = D.custom.filter((x) => x.id !== k);
      save();
      if (X && k in X.rot) {
        delete X.rot[k];
        saveDraft();
      }
      if (U.view === 'ex' && U.exId === k) {
        U.view = null;
      }
      U.sheet = null;
      rerender();
      toast('Exercise deleted');
      break;
    case 'delSong':
      (async () => {
        D.songs = D.songs.filter((x) => x.id !== k);
        save();
        for (const t of TAKES.filter((t) => t.songId === k)) await delTake(t.id);
        if (X && X.song === k) {
          X.song = null;
          saveDraft();
        }
        await refreshTakes();
        U.sheet = null;
        rerender();
        toast('Song deleted');
      })();
      break;
    case 'delTake':
      (async () => {
        await TAKE.del(k); // 3.20: its name, comments and waveform go with it
        await refreshTakes();
        U.sheet = null;
        rerender();
        toast('Take deleted');
      })();
      break;
    case 'delSession':
      DET.arm();
      deleteSession(k);
      U.sheet = null;
      rerender();
      toast('Session deleted');
      break;
    case 'delSongSess':
      DET.arm();
      D.songSessions = D.songSessions.filter((x) => x.id !== k);
      save();
      U.sheet = null;
      rerender();
      toast('Song practice deleted');
      break;
    case 'clearRec':
      (async () => {
        stopPlayback();
        await clearTakes();
        await refreshTakes();
        U.sheet = null;
        rerender();
        toast('Recordings deleted');
      })();
      break;
    case 'resetMonth':
      D.months[monthKey()] = 0;
      save();
      U.sheet = null;
      rerender();
      toast('This month reset');
      break;
    case 'resetAll':
      (async () => {
        stopPlayback();
        await clearTakes();
        await clearUndo();
        UNDO = null;
        try {
          localStorage.removeItem(BLOG);
        } catch (e) {}
        D = { v2: true };
        migrate();
        save();
        X = null;
        saveDraft();
        await refreshTakes();
        U = freshU();
        render();
        toast('All data deleted');
      })();
      break;
    case 'exportPrep':
      prepareExport();
      break;
    case 'exportSave':
      saveExport();
      break;
    case 'exportNoRec':
      if (pendingExport && !pendingExport.busy) prepareExport(!pendingExport.noRec, true);
      break;
    case 'importPick':
      pickMode = 'import';
      $('importIn').click();
      break;
    case 'checkPick':
      pickMode = 'check';
      $('importIn').click();
      break;
    case 'bkToImport':
      U.sd.mode = 'import';
      rerender();
      {
        const sh = document.querySelector('.sheet');
        if (sh) sh.scrollTop = 0;
      }
      break;
    case 'importYes':
      restoreImport();
      break;
    case 'undoYes':
      undoRestore();
      break;
    case 'persistAsk':
      checkPersist(true).then((r) => {
        rerender();
        toast(r === true ? 'Storage protection is on' : 'iOS didn’t turn on storage protection. You can ask again later.', 4000, 'long');
      });
      break;
    case 'bkGuideFrom':
      U.sheet = 'bkGuide';
      U.sd = { ret: 'exportReady' };
      rerender();
      break;
    // Q11: the rescued copy of saved data that couldn't be read (Settings › Backup)
    case 'rescueSave': {
      const c = SAFE.rescued().find((x) => x.key === k);
      if (!c) break;
      const name =
        ('Vocal Sessions rescued data · ' + fileDate(new Date(c.at))).replace(/[\/\\:*?"<>|]/g, '-') + '.txt';
      shareFile(new File([c.text], name, { type: 'text/plain' })).then((r) => {
        if (r !== 'cancelled') toast(r === 'shared' ? 'Rescued copy saved' : 'Rescued copy downloaded');
      });
      break;
    }
    case 'rescueDel':
      SAFE.del(k).then(
        () => {
          U.sheet = null;
          rerender();
          toast('Rescued copy deleted');
        },
        () => toast('Couldn’t delete the copy')
      );
      break;
    case 'saveReadme':
      shareFile(new File([readmeText()], README_NAME, { type: 'text/plain' })).then((r) => {
        if (r !== 'cancelled') toast(r === 'shared' ? 'Read-me saved' : 'Read-me downloaded');
      });
      break;
    default:
      if (SG_ACT[a]) SG_ACT[a](el, v, k, e);
  }
});
// anim ({dir}) is passed only when the range or period changes, so the bars ripple; scrubbing never passes it
function updatePcard(anim) {
  const a = $('pcard'),
    b = $('pbrk');
  if (!a && !b) return;
  const was = anim ? DET.bars() : null;
  const c = pcardHTML();
  if (a) a.innerHTML = c.card;
  if (b) b.innerHTML = c.brk;
  if (anim) DET.pcardIn(was, anim.dir);
}
// tap a bar, or slide a finger across them like Health
function pickAt(x, y) {
  const el = document.elementFromPoint(x, y),
    b = el && el.closest && el.closest('[data-pick]');
  if (!b) return;
  const i = +b.dataset.pick;
  if (i !== U.pick) {
    U.pick = i;
    updatePcard();
  }
}
let pickT = 0;
document.addEventListener('pointerdown', (e) => {
  if (e.target.closest && e.target.closest('#pchart')) {
    const b = e.target.closest('[data-pick]');
    if (b) {
      const i = +b.dataset.pick;
      U.pick = U.pick === i && e.pointerType === 'mouse' ? null : i;
      pickT = Date.now();
      updatePcard();
    }
  }
});
document.addEventListener('pointermove', (e) => {
  if (U.pick == null || !(e.buttons || e.pointerType === 'touch')) return;
  if (e.target.closest && e.target.closest('#pchart')) pickAt(e.clientX, e.clientY);
});
document.addEventListener(
  'click',
  (e) => {
    if (
      U.pick != null &&
      Date.now() - pickT > 400 &&
      e.target.isConnected &&
      !(e.target.closest && e.target.closest('#pcard'))
    ) {
      U.pick = null;
      updatePcard();
    }
  },
  true
);
document.addEventListener('input', (e) => {
  const t = e.target,
    id = t.id,
    v = t.value;
  if ((id === 'edF' || id === 'edR') && E && E.split) {
    E.split[id === 'edF' ? 'f' : 'r'] = v;
    const a = $('edA');
    if (a)
      a.textContent =
        Math.max(0, Math.round(+E.mins || 0) - Math.round(+E.split.f || 0) - Math.round(+E.split.r || 0)) + ' min';
  }
  if (id === 'edMins' && E && E.split && $('edA'))
    $('edA').textContent =
      Math.max(0, Math.round(+v || 0) - Math.round(+E.split.f || 0) - Math.round(+E.split.r || 0)) + ' min';
  if (id === 'howNote' && X) {
    X.howNote = v;
    saveDraft();
  } else if (id === 'xnText') {
    const T = noteTarget();
    if (T && T.xn && T.xn[U.sd.k]) {
      T.xn[U.sd.k].t = v;
      if (T === X) saveDraft();
    }
  } else if (id === 'tnText') {
    const tk = TAKES.find((x) => x.id === U.sd.k);
    if (tk && tk.note) {
      tk.note.t = v;
      noteSoon(tk.id); // Q85
    }
  } else if (id === 'edHowNote' && E) E.howNote = v;
  else if (id === 'edDate' && E) E.dateStr = v;
  else if (id === 'edMins' && E) E.mins = v;
});
/* Q65 Escape closes one layer at a time: the kit's own Escape (a bubbling listener added before this one) closes its
   newest overlay first and has already let go of it by the time this runs, so whether one was open is read on the way
   down, before any listener */
let escKit = false;
document.addEventListener('keydown', (e) => e.key === 'Escape' && (escKit = Parts.open > 0), true);
document.addEventListener('keydown', (e) => {
  if (e.key !== 'Escape' || escKit) return;
  if (U.sheet) closeSheet();
  else if (U.clock) SCLOCK.close();
});
