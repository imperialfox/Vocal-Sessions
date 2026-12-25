"""Progress tab: the chart ranges, picking a bar, the doors to All sessions, and time per step."""
import json
from harness import with_song_practice, settle, ready

KNOB = """async () => {
  // the range pill's knob on each frame, from the tap on: as a slot number
  const o = [];
  document.querySelector('[data-a=tab][data-v=history]').click();
  for (let i = 0; i < 30; i++) {
    await new Promise(requestAnimationFrame);
    const k = document.querySelector('#app .r6 .pk-seg-ind');
    if (k && !k.closest('.zm')) o.push(Math.round((parseFloat(getComputedStyle(k).translate) || 0)) / 100);
  }
  return o;
}"""


def in_place(b, t, data):
    """Q90: the range pill opens on the picked range, still from its first frame, and the range is remembered on this device."""
    ok = t.ok
    pg = t.page(b, data=data, init="try{localStorage.setItem('vocalMotion','1')}catch(e){}")
    range_ = "document.querySelector('#app .r6 > .on').dataset.v"
    for r, slot in (('W', 1), ('Y', 4)):
        if r != 'W':
            pg.click(f'[data-a=prange][data-v={r}]')
        pg.click('[data-a=tab][data-v=songs]'); pg.wait_for_function("U.tab==='songs'"); settle(pg)
        at = pg.evaluate(KNOB)
        ok(at and set(at) == {slot}, f'Progress opens with the pill still on {r}, from its first frame ({at[:5]})')
    mid = pg.evaluate("""async () => {
      const o = [], k = document.querySelector('#app .r6 .pk-seg-ind');
      document.querySelector('[data-a=prange][data-v=M]').click();
      for (let i = 0; i < 60; i++) { await new Promise(requestAnimationFrame); o.push((parseFloat(getComputedStyle(k).translate) || 0) / 100); }
      return o;
    }""")
    ok(any(2.1 < v < 3.9 for v in mid) and abs(mid[-1] - 2) < 0.02, f'tapping another range still slides ({[round(v, 2) for v in mid[:5]]})')
    # a pill whose page is drawn again part way through a tap's slide (All sessions, 180 ms) carries on, both ways
    pg.click('[data-a=openAll][data-v=sessions]'); pg.wait_for_function("U.view==='all'"); pg.wait_for_timeout(600)
    for v, end in (('songs', 1), ('sessions', 0)):
        got = pg.evaluate("""async (v) => {
          const o = []; document.querySelector('#app [data-a=histTab][data-v=' + v + ']').click();
          for (let i = 0; i < 60; i++) { await new Promise(requestAnimationFrame);
            const k = document.querySelector('#app .pk-seg-ind'); if (k) o.push((parseFloat(getComputedStyle(k).translate) || 0) / 100); }
          return o;
        }""", v)
        back = [abs(y - end) - abs(x - end) for x, y in zip(got, got[1:])]
        ok(abs(got[-1] - end) < 0.02 and max(back) < 0.1, f'All sessions: the pill slides to {v} without starting over ({max(back):.2f})')
    pg.click('[data-a=allBack]'); pg.wait_for_function("U.view===null"); settle(pg)

    def relaunch():
        pg.reload(); ready(pg)
        pg.click('[data-a=tab][data-v=history]'); settle(pg)
        return pg.evaluate("U.range"), pg.evaluate(range_)
    ok(relaunch() == ('M', 'M'), 'the range is still there after the app has closed')
    ok(pg.evaluate("U.roff") == 0, 'on the current month')
    ok(pg.evaluate("JSON.parse(localStorage.vocalLook).range") == 'M' and not pg.evaluate("'range' in D || 'range' in (D.prefs || {})"),
       "it's saved on this device, not in the backup")
    pg.click('[data-a=tab][data-v=today]'); settle(pg); pg.click('[data-a=goalOpen]'); pg.wait_for_function("U.tab==='history'"); settle(pg)
    ok(pg.evaluate(range_) == 'W', "Today's week card opens this week")
    ok(relaunch() == ('M', 'M'), 'and leaves the remembered range as it was')
    for bad in ('{"range":"constructor"}', '{"range":7}', 'nonsense', '[]'):
        pg.evaluate("v=>localStorage.setItem('vocalLook',v)", bad)
        ok(relaunch() == ('W', 'W'), f'a saved view that can\'t be read opens on W ({bad})')
    pg.context.close()


def run(b, t):
    ok = t.ok
    data = with_song_practice()
    pg = t.page(b, data=data)
    sp = pg.evaluate("splitOf(D.sessions.find(s=>s.id==='s2'))")
    # Q25: the measured lengths (content.js VID)
    exp_f = (437.2 + 355.5 + 377.2 * 2 / 3 + 354.9) / 60; exp_r = (520.9 + 435.9 / 3) / 60
    k = 30 / (exp_f + exp_r) if exp_f + exp_r > 30 else 1
    ok(sp['mixed'] and abs(sp['f'] - exp_f * k) < 0.01 and abs(sp['f'] + sp['r'] + sp['a'] - 30) < 0.01,
       'an older session is split using the coach video, scaled to its 30 minutes')
    pg.click('[data-a=tab][data-v=history]'); pg.wait_for_timeout(300)
    ok(pg.locator('main .grp >> nth=0').locator('[data-v=session]').count() >= 1, 'Recent shows sessions')
    ok(pg.locator('#pchart rect[data-pick]').count() == 7, 'the week chart has 7 bars')
    for r, nb in [('D', 24), ('M', None), ('6M', 26), ('Y', 12), ('All', None), ('W', 7)]:
        pg.click(f'[data-a=prange][data-v="{r}"]'); pg.wait_for_timeout(300)
        n = pg.locator('#pchart rect[data-pick]').count(); ok((nb is None and n > 0) or n == nb, f'{r} range draws {n} bars')
    bx = pg.locator('#pchart').bounding_box(); pg.mouse.click(bx['x'] + bx['width'] * 0.2, bx['y'] + bx['height'] * 0.6); pg.wait_for_timeout(200)
    ok(pg.locator('#pchart.picked').count() == 1 and pg.inner_text('#pcard .prange .t') == pg.evaluate("bucketName(period().bk[U.pick])"), 'tapping a bar shows that day')  # Q77: no small heading; the date line says which
    t.shot(pg, 'picked')
    pg.wait_for_timeout(400); pg.click('h1'); pg.wait_for_timeout(200)
    ok(pg.locator('#pchart.picked').count() == 0 and pg.inner_text('#pcard .prange .t') == pg.evaluate("period().label"), 'tapping elsewhere goes back to the total')
    pg.click('[data-a=pnav][data-v="-1"]'); pg.wait_for_timeout(200); ok(pg.evaluate("U.roff") == -1, 'the back arrow steps back a week')
    pg.click('[data-a=prange][data-v="W"]'); pg.wait_for_timeout(300)
    t.shot(pg, 'progress', full_page=True)

    pg.click('[data-a=openAll][data-v=songs]'); pg.wait_for_timeout(300)
    ok(pg.evaluate("U.view") == 'all' and pg.evaluate("U.histTab") == 'songs', 'Show all song practice opens the list on its tab')
    pg.click('[data-a=allBack]'); pg.wait_for_timeout(200); ok(pg.evaluate("U.view") is None and pg.evaluate("U.tab") == 'history', 'back returns to Progress')
    pg.click('[data-a=openAll][data-v=sessions]'); pg.wait_for_timeout(200)
    ok(pg.evaluate("U.histTab") == 'sessions' and pg.locator('.ptag').count() >= 1, 'Show all sessions lists them, older ones tagged as filled in at the end')
    pg.click('[data-a=allBack]'); pg.click('[data-a=tab][data-v=exercises]'); pg.wait_for_timeout(200)
    ok(pg.locator('main [data-a=openAll][data-v=songs]').count() == 0 and 'Versace' not in pg.inner_text('main'), 'songs live in Songs now, not Exercises')

    # a timed session
    pg.click('[data-a=tab][data-v=today]'); pg.click('[data-a=start]'); pg.wait_for_timeout(200)
    pg.evaluate("for(const e of FOUND)X.f[e.id]=3;X.rot={rung:3};X.start=Date.now()-50*60000;X.fE=25*60;X.rE=40*60;X.fEnd=Date.now();X.rEnd=Date.now();saveDraft();U.view='app';render()")
    pg.click('[data-a=cta]'); pg.wait_for_function("X===null", timeout=5000); pg.wait_for_timeout(300)  # Q20: no How did it go?
    ss = pg.evaluate("D.sessions[D.sessions.length-1]")
    ok(ss['mixed'] is False and ss['split'] == {'f': 25, 'r': 15, 'a': 10}, 'a timed session saves its real split ' + json.dumps(ss.get('split')))
    pg.click('[data-a=savedDone]'); pg.wait_for_timeout(300)  # Q21: Session saved, then Today
    # filled in at the end
    pg.click('[data-a=start]'); pg.wait_for_timeout(200)
    pg.evaluate("for(const e of FOUND)X.f[e.id]=3;X.rot={vertical:2};X.start=Date.now()-45*60000;X.fE=44*60;X.rE=44.5*60;X.fEnd=Date.now();X.rEnd=Date.now();saveDraft();U.view='app';render()")
    pg.click('[data-a=cta]'); pg.wait_for_function("X===null", timeout=5000); pg.wait_for_timeout(300)  # Q20: no How did it go?
    pg.click('[data-a=savedDone]'); pg.evaluate("U.sheet='session';U.sd={k:D.sessions[D.sessions.length-1].id};rerender()")  # Q21: its sheet, as from the calendar
    ss = pg.evaluate("D.sessions[D.sessions.length-1]"); sp = pg.evaluate("splitOf(D.sessions[D.sessions.length-1])")
    ok(ss['mixed'] is True and 'split' not in ss, 'quick steps mark the session as filled in at the end')
    ok(abs(sp['f'] - 25.4) < 0.1 and abs(sp['r'] - 460 * 2 / 3 / 60) < 0.1, 'and it is split by the coach video')
    pg.click('.shead [data-a=editSess]'); pg.wait_for_timeout(500); pg.click('[data-a=esplit][data-v=timed]'); pg.wait_for_timeout(400)
    pg.fill('#edF', '20'); pg.fill('#edR', '10'); a = pg.inner_text('#edA'); t.shot(pg, 'edit-split', full_page=True)
    pg.click('[data-a=saveEdit]'); pg.wait_for_timeout(400); ss = pg.evaluate("D.sessions[D.sessions.length-1]")
    ok(ss['mixed'] is False and ss['split'] == {'f': 20, 'r': 10, 'a': 15}, f'Edit sets timed minutes ({a} shown for Application)')
    pg.click('.shead [data-a=editSess]'); pg.wait_for_timeout(500); pg.fill('#edF', '40'); pg.click('[data-a=saveEdit]'); pg.wait_for_timeout(300)
    ok(pg.evaluate("U.sheet") == 'edit', 'Edit refuses steps adding up to more than the total')
    pg.click('[data-a=esplit][data-v=mixed]'); pg.wait_for_timeout(400); pg.click('[data-a=saveEdit]'); pg.wait_for_timeout(300)
    ok(pg.evaluate("D.sessions[D.sessions.length-1].mixed") is True, 'Edit can switch back to filled in at the end')
    pg.click('.xbtn[data-a=close]'); pg.wait_for_timeout(300)
    # sessions started 45-50 minutes ago fall on yesterday just after midnight, so pin them to today for the Day view
    pg.evaluate("D.sessions.slice(-2).forEach((s,i)=>{const d=startOfDay(new Date());d.setMinutes(i);s.date=d.toISOString();s.end=new Date(+d+s.mins*6e4).toISOString()});save()")
    pg.click('[data-a=tab][data-v=history]'); pg.click('[data-a=prange][data-v=D]'); pg.wait_for_timeout(300)
    ok(pg.evaluate("period().sess.length") == 2, 'Day view shows both new sessions')
    ok(not pg.evaluate("document.documentElement.scrollWidth>innerWidth"), 'no sideways scroll')

    in_place(b, t, data)

    ip = t.page(b, 1180, 820, data=data); ip.click('[data-a=tab][data-v=history]'); ip.wait_for_timeout(300)
    ip.click('[data-a=openAll][data-v=sessions]'); ip.wait_for_timeout(300)
    ok(ip.locator('.pane .ph').count() == 1, 'on iPad, All sessions has a detail pane'); t.shot(ip, 'ipad-all')
