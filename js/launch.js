/* Vocal Sessions · launch.js
   The launch ripple (3.13), the app's signature moment.
   On a cold launch (opening the app fresh, or the reload after an update) the icon's ribbon grows from flat across the
   screen, one turn after another (Q80; before that the old icon's bars pulsed), the launch screen fades with a slight
   zoom, then Today's blocks rise in, top to bottom. Switching tabs and coming back to the app don't replay it;
   importing a backup does, on Today.
   - The ribbon is the <voice-ribbon place="launch"> in #splash (index.html), drawn by js/ribbon.js from the icon's turns.
   - Today's blocks are the elements marked data-rise in scrToday() (screens.js), risen in the order they sit on screen.
   - Reduce Motion: the icon stays, nothing grows or rises, and the launch screen just fades. Motion off (the tests): as before 3.13, but
     with no minimum wait and no wait for its fade (Q72).
   - While it runs, LAUNCH.busy() is true and the floating window waits, so it appears after Today's rise. */
const LAUNCH = (() => {
  // Q54 its timings are named once in MOTION.LAUNCH (js/motion.js): the icon's fade, the fade, Today's rise, the replay
  const { icon: ICON, fade: FADE, rise: RISE } = MOTION.LAUNCH;
  const softFade = () => MOTION.reducedMs(); // Reduce Motion: just a fade, the kit's 100 ms (D20, Q54)
  const MIN = 600; // the launch screen stays up at least this long (from the page opening), as before 3.13
  const CAP = 2500; // and at most about this long while recordings load

  let tpl = null, // a copy of the launch screen, for replaying after an import
    t0 = 0, // when this ripple started
    state = 'idle', // idle → showing (launch screen up) → rising (Today rising in) → idle
    endT = null,
    after = null; // what to do once the launch screen has gone (the import's toast)

  const moving = () => MOTION.on();
  const soft = () => MOTION.reduced() && MOTION.speed() > 0;
  const splash = () => document.getElementById('splash');
  const busy = () => state !== 'idle';

  // the icon's own ribbon grows from flat, one turn after another, across the whole screen as the icon fades
  function ribbon(sp) {
    const r = sp.querySelector('voice-ribbon');
    if (!r || !r.grow) return;
    MOTION.animate(r, [{ opacity: 0 }, { opacity: 1 }], { ms: ICON.length, fill: 'forwards' });
    MOTION.animate(sp.querySelector('.sp-icon'), [{ opacity: 1 }, { opacity: 0 }], { ms: ICON.length, fill: 'forwards' });
    r.grow();
  }

  // the cold launch: called from boot.js once the first screen is drawn
  function start() {
    const sp = splash();
    if (!sp) return;
    tpl = sp.cloneNode(true);
    t0 = performance.now();
    if (!moving() && !soft()) return; // motion off: the launch screen behaves as it always has
    state = 'showing';
    if (moving()) ribbon(sp);
  }

  // how long to wait before hiding (never shorter than before 3.13), and the most to wait for recordings
  function minWait() {
    if (!MOTION.speed()) return 0; // Q72 motion off (the tests): no minimum, it goes once the recordings are in
    const fromStart = moving() ? FADE.at * MOTION.speed() - (performance.now() - t0) : 0;
    return Math.max(0, MIN - performance.now(), fromStart);
  }
  const capWait = () => Math.max(CAP, moving() ? t0 + FADE.at * MOTION.speed() - performance.now() + 200 : 0);

  // Today's blocks, in the order they sit on screen (top to bottom, then left to right on wide screens)
  function blocks() {
    if (U.view || U.tab !== 'today') return [];
    return [...document.querySelectorAll('#app [data-rise]')]
      .map((el) => ({ el, r: el.getBoundingClientRect() }))
      .filter((b) => b.r.height > 0 && b.r.bottom > 0 && b.r.top < innerHeight)
      .sort((a, b) => Math.round(a.r.top / 4) - Math.round(b.r.top / 4) || a.r.left - b.r.left)
      .map((b) => b.el);
  }

  function done() {
    state = 'idle';
    clearTimeout(endT);
    endT = null;
    if (typeof fwUpdate === 'function') fwUpdate(); // the floating window can appear now
    if (typeof DET !== 'undefined') DET.todayIn(); // the arch fills and the week row ripples
  }

  // the launch screen goes and Today rises in
  function finish() {
    const sp = splash();
    if (!sp || sp.dataset.going) return;
    sp.dataset.going = '1';
    const then = after;
    after = null;
    if (state === 'idle') {
      // motion off: as before 3.13
      sp.classList.add('out');
      setTimeout(() => sp.remove(), MOTION.speed() ? 500 : 0); // Q72 motion off: nothing to fade, so no wait
      if (then) then();
      return;
    }
    sp.style.pointerEvents = 'none'; // never block taps while it fades
    if (!moving()) {
      // Reduce Motion: just a short fade
      const a = sp.animate([{ opacity: 1 }, { opacity: 0 }], {
        duration: softFade() * MOTION.speed(),
        easing: MOTION.EASE.out,
        fill: 'forwards',
      });
      a.onfinish = () => {
        sp.remove();
        done();
      };
      endT = setTimeout(() => (sp.remove(), done()), softFade() * MOTION.speed() + 400);
      if (then) then();
      return;
    }
    state = 'rising';
    const fade = MOTION.animate(
      sp,
      [
        { opacity: 1, transform: 'none' },
        { opacity: 0, transform: 'scale(' + FADE.zoom + ')' },
      ],
      { ms: FADE.length, easing: FADE.ease, fill: 'forwards' }
    );
    if (fade) fade.onfinish = () => sp.remove();
    const els = blocks();
    els.forEach((el, i) =>
      MOTION.animate(
        el,
        [
          { opacity: 0, transform: 'translateY(' + RISE.from + 'px)' },
          { opacity: 1, transform: 'none' },
        ],
        { spring: 'gentle', delay: RISE.after + MOTION.stagger(i, 'row'), fill: 'backwards' }
      )
    );
    const total = Math.max(
      FADE.length,
      RISE.after + MOTION.stagger(Math.max(0, els.length - 1), 'row') + MOTION.dur('gentle') / MOTION.speed()
    );
    endT = setTimeout(
      () => {
        if (splash() === sp) sp.remove();
        done();
      },
      total * MOTION.speed() + 50
    );
    if (then) then();
  }

  // after an import lands on Today: the launch screen comes back for a moment and the ripple replays
  function replay(then) {
    if (!tpl || splash() || !moving() || U.view || U.tab !== 'today') {
      if (then) then();
      return;
    }
    const sp = tpl.cloneNode(true);
    document.body.insertBefore(sp, document.body.firstChild);
    after = then || null;
    state = 'showing';
    if (typeof fwUpdate === 'function') fwUpdate();
    const back = MOTION.LAUNCH.back;
    MOTION.animate(sp, [{ opacity: 0 }, { opacity: 1 }], { ms: back });
    t0 = performance.now() + back * MOTION.speed();
    setTimeout(() => ribbon(sp), back * MOTION.speed());
    setTimeout(finish, back * MOTION.speed() + FADE.at * MOTION.speed());
  }

  return { start, finish, replay, minWait, capWait, busy, ICON, FADE, RISE };
})();
