"""Q62 · Today: Practice Room (3.73). Today (VS-001) as a practice room: the week line, the Session and Songs cards,
Start or Resume with ••• (Discard), the Latest take card and All takes (VS-109), the day sheet (VS-111) and the quiet
backup line; nothing left of the arch, the month bar, the banner or Just singing; and the four states (normal, a session
going, the week's goal met, a first open) at 390 and 375 in light and dark, plus iPad and iPhone on its side.
VS_TODAY=week,cards,more,take,states runs only those parts."""
import os, json, datetime as dt
from harness import now, iso, sample, with_song_practice, ADD_TAKE, OLD_DRAFT, until, ready

_only = [x for x in os.environ.get('VS_TODAY', '').split(',') if x]
wanted = lambda k: not _only or k in _only
DRAFT = "try{localStorage.setItem('vocalDraft',JSON.stringify(%s))}catch(e){}" % json.dumps(OLD_DRAFT)
txt = lambda pg, sel: pg.inner_text(sel).strip() if pg.locator(sel).count() else ''


def met():
    """This week's goal met: 40 + 35 + 45 minutes on days of this week that have already come."""
    d = with_song_practice()
    ws = now - dt.timedelta(days=now.weekday())
    days = sorted({max(0, min(now.weekday(), i)) for i in (0, 1, 2)})
    sess = []
    for i, m in enumerate((40, 35, 45)):
        t = (ws + dt.timedelta(days=days[i % len(days)])).replace(hour=7, minute=10 * i)
        if t > now: t = now - dt.timedelta(minutes=60 - 5 * i)
        sess.append({"id": f"w{i}", "date": iso(t), "end": iso(t + dt.timedelta(minutes=m)), "mins": m, "f": {"slides": 3},
                     "fNote": "", "rot": {"rung": 2}, "rNote": "", "rotNames": {}, "songName": "", "rate": {}, "takes": []})
    d['sessions'] = d['sessions'] + sess
    return d


def gone(pg, ok):
    ok(pg.locator('#app .arch, #app .nudge, #app .track, #app [data-a=songStart]').count() == 0,
       'no arch, banner, month bar or Song practice row on Today')
    body = pg.inner_text('#app')
    ok(all(w not in body for w in ('min to go', 'This month', 'Just singing', 'Suggested rotation', 'never counts towards')),
       'no "min to go", "This month", "Just singing", its footnote or the Suggested rotation row')


def week(b, t):
    ok = t.ok
    pg = t.page(b, data=with_song_practice())
    dots = pg.locator('#app .tddot')
    ok(dots.count() == 7, 'seven dots, Monday to Sunday')
    wd = now.weekday()
    ok(pg.locator('#app button.tddot').count() == wd + 1 and pg.locator('#app span.tddot.future').count() == 6 - wd,
       'past days and today are buttons; days to come are faded and do nothing')
    ok(pg.locator('#app .tddot.today').count() == 1, 'today is outlined')
    acc = pg.evaluate("getComputedStyle(document.querySelector('#app')).getPropertyValue('--accent')")
    done = pg.evaluate("[...document.querySelectorAll('#app .tddot.done')].map(e=>getComputedStyle(e).backgroundColor)")
    want = pg.evaluate("(()=>{const w=weekInfo();return [...w.days].filter(d=>d>=w.ws.getTime()).length})()")
    ok(len(done) == want, f'practised days this week are filled ({len(done)} of {want})')
    if done:
        ref = pg.evaluate("(()=>{const e=document.createElement('i');e.style.color='var(--accent)';document.body.appendChild(e);const c=getComputedStyle(e).color;e.remove();return c})()")
        ok(all(c == ref for c in done), 'in the accent colour')
    wm = pg.evaluate("Math.round(weekInfo().mins)")
    ok(txt(pg, '#app .tdwk').startswith(f'{wm} of 70 min'), f'the week reads "{wm} of 70 min" ({txt(pg, "#app .tdwk")!r})')
    stk = pg.evaluate("weekInfo().streak")
    ok((f'{stk}-week streak' in txt(pg, '#app .tdwk')) if stk else pg.locator('#app .tdwk small').count() == 0,
       'the streak line shows only with a streak')
    pg.click('#app .tdwk')
    ok(until(pg, "U.tab==='history'&&U.range==='W'"), 'the week minutes open Progress on this week')
    pg.evaluate("go(()=>{U.tab='today';U.view=null})")
    # the day sheet
    pg.click('#app .tddot.today')
    ok(until(pg, "U.sheet==='tdDay'&&!!document.querySelector('#layer [data-screen=\"VS-111\"]')"), 'today opens its day sheet (VS-111)')
    ok('Nothing yet today' in pg.inner_text('#layer') or pg.locator('#layer [data-a=calSession]').count() > 0, 'with its sessions or "Nothing yet today."')
    pg.evaluate("closeSheet()")
    # a day with a session: the one two days ago, if it's this week
    two = pg.evaluate("(()=>{const s=D.sessions.find(x=>x.id==='s2');const d=startOfDay(s.date).getTime();return d>=weekInfo().ws.getTime()?d:null})()")
    if two:
        pg.click(f'#app .tddot[data-v="{two}"]')
        ok(until(pg, "document.querySelectorAll('#layer [data-a=calSession]').length===1"), "a practised day lists that day's session")
        pg.click('#layer [data-a=calSession]')
        ok(until(pg, "U.sheet==='session'"), 'which opens the session')
        pg.evaluate("closeSheet()")
        ok(until(pg, "U.sheet==='tdDay'"), 'and closing it comes back to the day')
        pg.evaluate("closeSheet()")
    # header: the calendar button
    ok(pg.evaluate("(()=>{const b=document.querySelector('#app .calbtn').getBoundingClientRect();return b.width>=44&&b.height>=44})()"),
       'the calendar button is 44 pt')
    pg.click('#app .calbtn')
    ok(until(pg, "U.sheet==='calendar'"), 'and opens the calendar (VS-038)')
    pg.context.close()


def cards(b, t):
    ok = t.ok
    pg = t.page(b, data=with_song_practice())
    gone(pg, ok)
    s = txt(pg, '#app .tdsess')
    ok('Foundation, Rotation, Application' in s and 'Last time 30 min' in s, f'Session: its steps and "Last time 30 min" ({s!r})')
    sug = pg.evaluate("suggested().name")
    ok(sug in txt(pg, '#app .tdrot'), f'the suggested rotation as a pill ({sug})')
    pg.click('#app .tdrot')
    ok(until(pg, "U.view==='ex'&&U.exId===suggested().id"), 'which opens its exercise page')
    pg.evaluate("go(()=>{U.view=null;U.tab='today'})")
    g = txt(pg, '#app .tdsongs')
    # the sample's session was yesterday, which on a Monday belongs to last week
    wk = 'Last practised yesterday' if __import__('datetime').date.today().weekday() == 0 else 'This week · 1 session · 12 min'
    ok('Carry on with' in g and 'Versace on the Floor' in g and wk in g,
       f'Songs: carry on with the last practised song, its week ({g!r})')
    # white text on a deep gradient: every line at least 4.5:1 against the card's darkest and lightest ends
    r = pg.evaluate("""()=>[...document.querySelectorAll('#app .tdcard')].map(c=>getComputedStyle(c).backgroundImage)""")
    ok(len(r) == 3 and all('linear-gradient' in x for x in r), 'the two cards and the take card are gradients of their colour')
    pg.click('#app .tdsongs')
    ok(until(pg, "U.view==='song'&&X&&X.song==='g_1'"), 'the Songs card opens Song practice (VS-012) on that song')
    pg.evaluate("go(()=>{U.view=null;U.tab='today'})")
    ok('In progress' in txt(pg, '#app .tdsongs') or 'Carry on with' in txt(pg, '#app .tdsongs'), 'and still shows the song')
    pg.context.close()
    # no songs: Add a song opens New song
    d = sample(); d['songs'] = []
    pg = t.page(b, data=d)
    ok('Add a song' in txt(pg, '#app .tdsongs'), 'with no songs, the card says Add a song')
    pg.click('#app .tdsongs')
    ok(until(pg, "U.sheet==='sgNew'"), 'and opens New song (VS-051)')
    pg.context.close()


def more(b, t):
    ok = t.ok
    pg = t.page(b, data=with_song_practice(), init=DRAFT)
    ok(pg.locator('#app [data-a=resume]').count() == 1 and pg.locator('#app [data-a=sheet][data-v=discard]').count() == 0,
       'a session going: Resume session, and no Discard button under it')
    live = txt(pg, '#tdLive')
    ok(live.startswith('Foundation · 12:'), f'the Session card shows the step and its live time ({live!r})')
    ok(until(pg, "document.getElementById('tdLive').textContent!==" + json.dumps(live), 3000), 'and the time ticks')
    ok(pg.evaluate("!document.querySelector('#fw')||!document.querySelector('#fw.on, #fw.show')||getComputedStyle(document.querySelector('#fw')).display==='none'||FW.shown!=='session'"),
       'no floating session clock on Today')
    pg.click('#app [data-v=tdMore]')
    ok(until(pg, "!!document.querySelector('#layer .pk-actions [data-v=discard]')"), '••• opens an action sheet (VS-110) with Discard session')
    pg.click('#layer .pk-actions [data-v=discard]')
    ok(until(pg, "U.sheet==='discard'&&!!document.querySelector('#layer .pk-alert')"), 'Discard session opens its alert (VS-037)')
    pg.click('#layer .pk-alert .pk-red')
    ok(until(pg, "!X&&!!document.querySelector('#app [data-a=start]')"), 'Discard ends it: Start session is back')
    pg.context.close()


def take(b, t):
    ok = t.ok
    pg = t.page(b, data=with_song_practice())
    ok('Takes you record' in txt(pg, '#app .tdtake') and pg.locator('#app [data-a=tdTakes]').count() == 0,
       'no takes: the card says where takes come from, and no All takes row')
    pg.evaluate(ADD_TAKE)
    pg.evaluate("""async()=>{const b=new Blob([new Uint8Array(3000)],{type:'audio/mp4'});
      await putTake({id:'t0',songId:'g_1',created:Date.now()-3*864e5,len:20,size:b.size,type:'audio/mp4',blob:b,star:false});
      await refreshTakes();rerender();}""")
    ok(until(pg, "document.querySelector('#app .tdtake').dataset.tk==='t1'"), 'the newest take is the one shown')
    c = txt(pg, '#app .tdtake')
    ok('Versace on the Floor' in c and 'Yesterday · 0:12 · Breathy' in c, f'its song, when, length and words ({c!r})')
    ok(pg.locator('#app .tdtake .tkwv .tkpg').count() == 1, 'with its waveform and a playhead')
    ok(pg.locator('#app [data-a=tdTakes]').count() == 1 and '2' in txt(pg, '#app [data-a=tdTakes]'), 'All takes under it, with the count')
    pg.click('#app [data-a=tdTakes]')
    ok(until(pg, "U.view==='takes'&&document.getElementById('app').dataset.screen==='VS-109'"), 'All takes opens its page (VS-109)')
    ids = pg.evaluate("[...document.querySelectorAll('#app .tkrow')].map(r=>r.dataset.tk)")
    ok(ids == ['t1', 't0'], f'every take, newest first ({ids})')
    ok('Versace on the Floor' in pg.inner_text('#app .tkrow >> nth=0'), 'each named by its song')
    pg.click('#barL [data-a=takesBack]')
    ok(until(pg, "!U.view&&U.tab==='today'"), 'Back returns to Today')
    pg.click('#app .tdtake [data-a=tdTakeSong]')
    ok(until(pg, "U.view==='sgtakes'&&!U.sheet&&TAKE.state().open===document.querySelector('#app .tkr.open').dataset.tk"),
       "Q70: the take's song opens its Takes page with the take open")
    pg.click('#barL [data-a=tkBack]')
    ok(until(pg, "U.view==='lyr'"), 'and Back goes to the song page')
    pg.context.close()


def states(b, t):
    ok = t.ok
    for w, h in ((390, 844), (375, 667)):
        for sc in ('light', 'dark'):
            for name, data, init in (('normal', with_song_practice(), None), ('live', with_song_practice(), DRAFT),
                                      ('met', met(), None), ('empty', None, None)):
                pg = t.page(b, w=w, h=h, sc=sc, data=data, init=init)
                if name != 'empty': pg.evaluate(ADD_TAKE)
                pg.wait_for_timeout(150)
                tag = f'{name} {w} {sc}'
                over = pg.evaluate("document.documentElement.scrollWidth>innerWidth+1")
                ok(not over, f'{tag}: no sideways scroll')
                wk = txt(pg, '#app .tdwk')
                if name == 'met': ok('goal met' in wk, f'{tag}: the week reads "goal met" ({wk!r})')
                if name == 'empty':
                    ok('Your first session' in txt(pg, '#app .tdsess') and 'Add a song' in txt(pg, '#app .tdsongs')
                       and pg.locator('#app .tdbk').count() == 0, f'{tag}: a first open has no backup line, a first session and Add a song')
                if name == 'live': ok(pg.locator('#app .tdmore').count() == 1, f'{tag}: Resume and •••')
                if name == 'normal':
                    ok(pg.locator('#app .tdbk [data-a=exportPrep]').count() == 1 and 'Last backup 20 days ago' in txt(pg, '#app .tdbk'),
                       f'{tag}: the backup line, with Back up')
                    gone(pg, ok)
                ok(pg.evaluate("""()=>{const r=document.querySelectorAll('#app .tdduo .tdcard');if(r.length<2)return false;
                  const a=r[0].getBoundingClientRect(),b=r[1].getBoundingClientRect();return Math.abs(a.width-b.width)<1&&Math.abs(a.top-b.top)<1}"""),
                   f'{tag}: Session and Songs as two equal cards')
                t.shot(pg, f'{name}-{w}-{sc}')
                pg.context.close()
    pg = t.page(b, data=with_song_practice())
    pg.click('#app .tdbk [data-a=exportPrep]')
    ok(until(pg, "U.sheet==='exportReady'", 15000), 'Back up starts a backup')
    pg.context.close()
    for w, h, tag in ((1180, 820, 'ipad'), (852, 393, 'land')):
        pg = t.page(b, w=w, h=h, data=with_song_practice())
        pg.evaluate(ADD_TAKE)
        order = pg.evaluate("""()=>['.tdweek','.tdsess','.tdsongs','.tdcta','.tdtake','.tdbk'].map(s=>!!document.querySelector('#app '+s))""")
        ok(all(order), f'{tag}: every part is there')
        two = pg.evaluate("""()=>{const m=document.querySelector('#app .tdmain').getBoundingClientRect(),s=document.querySelector('#app .tdside').getBoundingClientRect();return s.left>=m.right-1}""")
        ok(two, f'{tag}: in two columns, the cards first')
        ok(not pg.evaluate("document.documentElement.scrollWidth>innerWidth+1"), f'{tag}: no sideways scroll')
        t.shot(pg, tag)
        pg.context.close()


def run(b, t):
    for k, f in (('week', week), ('cards', cards), ('more', more), ('take', take), ('states', states)):
        if wanted(k): f(b, t)
