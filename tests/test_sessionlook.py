"""Q79 the session and the exercises in the new look: every exercise in its focus's colour, on the list, its page and
beside the list; History's bars; Song practice's picked song, round record button and live wave; the ladder's cards;
Session saved on the red page; words that never move what's under them; and F-01, Today to Done, in no more taps."""
from harness import until, ready
from test_batch12 import wav_take
from test_onepage import ROW
from test_songslook import LOW, lyric_song

LAUNCH_ARGS = ['--autoplay-policy=no-user-gesture-required', '--use-fake-device-for-media-stream', '--use-fake-ui-for-media-stream']

BG = "s=>{const e=document.querySelector(s);return e?getComputedStyle(e).backgroundColor:null}"
TOKEN = "n=>{const i=document.createElement('i');i.style.background='var(--'+n+')';document.body.append(i);const c=getComputedStyle(i).backgroundColor;i.remove();return c}"


def exercises(b, t):
    ok = t.ok
    pg = t.page(b)
    pg.evaluate("go(()=>{U.tab='exercises';U.view=null})"); pg.wait_for_timeout(200)
    bad = pg.evaluate("""()=>[...FOUND,...ROT].filter(e=>{const b=document.querySelector('#app .exbig[data-k="'+e.id+'"]');
      return !b||!b.classList.contains(focusCls(e))||!b.querySelector('svg')||!b.innerText.includes(e.name)}).map(e=>e.id)""")
    ok(not bad, f'every exercise is a tile in its focus’s colour, with its picture and name ({bad})')
    low = pg.evaluate("()=>Math.min(...[...document.querySelectorAll('#app .exbig')].map(e=>Math.min(e.offsetWidth,e.offsetHeight)))")
    ok(low >= 100, f'each at least 100 pt each way ({low})')
    for id, name in [('slides', 'marigold'), ('humming', 'teal'), ('falsetto', 'lilac'), ('rung', 'sky'), ('half', 'pink')]:
        pg.evaluate("id=>go(()=>{U.tab='exercises';U.view='ex';U.exId=id;U.exTab='summary'})", id); pg.wait_for_timeout(120)
        ok(pg.evaluate(BG, '#app .exsteps li') is not None and pg.evaluate("getComputedStyle(document.querySelector('#app .exsteps li'),'::before').backgroundColor") == pg.evaluate(TOKEN, name),
           f'{id}: its page’s steps are in {name}, as its tile is')
    pg.context.close()
    # beside the list on an iPad
    pg = t.page(b, w=1180, h=820)
    pg.evaluate("go(()=>{U.tab='exercises';U.view=null;U.exId='slides'})"); pg.wait_for_timeout(200)
    ok(pg.locator('#app .pane.c-marigold .exsteps').count() == 1 and pg.locator('#app .exbig.sel').count() == 1, 'beside the list, the page keeps its colour and its tile is ringed')
    pg.click('#app .exbig[data-k=humming]'); pg.wait_for_timeout(200)
    ok(pg.locator('#app .pane.c-teal').count() == 1, 'and changes with the exercise')
    pg.context.close()


# an exercise's icon where it's drawn: [its parts' paint is right, the line's width, its caps]
ICON = """s=>[...document.querySelectorAll(s)].map(v=>{const g=(e,p)=>getComputedStyle(e)[p],soft='color(srgb 1 1 1 / 0.5)',ink=g(v,'color'),
  all=c=>[...v.querySelectorAll('.'+c)];
  return {n:all('gldot').length+all('glsoft').length+all('glline').length,
    ok:all('gldot').every(e=>g(e,'fill')===ink&&g(e,'stroke')==='none')&&all('glsoft').every(e=>g(e,'fill')===soft&&g(e,'stroke')==='none')
      &&all('glline').every(e=>g(e,'stroke')===soft&&g(e,'fill')==='none')
      &&[...v.children].filter(e=>!e.classList.length).every(e=>g(e,'stroke')===ink&&g(e,'fill')==='none'),
    w:parseFloat(g(v,'strokeWidth')),cap:g(v,'strokeLinecap')}})"""


def icons(b, t):
    """Q83: the same drawing wherever an exercise's icon is, light and dark, iPhone and iPad."""
    ok = t.ok
    for sc, w, h in [('light', 390, 844), ('dark', 390, 844), ('light', 1180, 820)]:
        pg = t.page(b, w=w, h=h, sc=sc); at = f'{sc} {w}'
        def look(where, sel, least, js=None):
            if js: pg.evaluate(js); pg.wait_for_timeout(150)
            r = pg.evaluate(ICON, sel)
            ok(len(r) >= least and all(x['n'] and x['ok'] and x['w'] >= 1.7 and x['cap'] == 'round' for x in r),
               f'{at}: {where}: the icons keep their solid and soft parts and a full, round line ({len(r)}; {[x for x in r if not x["ok"] or x["w"] < 1.7][:2]})')
        look('Today’s suggestion', '#app .tdglyph svg', 1)
        look('Exercises', '#app .exbig svg', 12, "go(()=>{U.tab='exercises';U.view=null})")
        look('your own exercise', '#app .tile svg', 1)
        look('an exercise’s page', '#app .tile.big svg', 1, "go(()=>{U.view='ex';U.exId='flex'})")
        look('Search’s best match', '#app .fglyph svg', 1, "go(()=>{U.tab='find';U.view=null})||(()=>{const i=document.querySelector('#fq');i.value='straw';i.dispatchEvent(new Event('input',{bubbles:true}))})()")
        look('Search’s list', '#app .cov.s > svg:not(.i)', 2)
        pg.evaluate("go(()=>{U.tab='today';U.view=null})"); pg.click('#app [data-a=start]'); pg.wait_for_timeout(150)
        look('the session', '#app .rgi .tile svg', 4)
        pg.context.close()


# a tab's icon: its soft part is the tab's own colour, thinned, never the exercises' white
TAB = """s=>[...document.querySelectorAll(s)].map(v=>{const g=(e,p)=>getComputedStyle(e)[p],ink=g(v,'color'),all=c=>[...v.querySelectorAll('.'+c)];
  return {tint:all('gltint').length,flat:!v.querySelector('[transform]'),
    ok:all('gltint').every(e=>g(e,'fill')===ink&&g(e,'stroke')==='none'&&Math.abs(g(e,'fillOpacity')-.26)<.01)&&all('gldot').every(e=>g(e,'fill')===ink&&g(e,'stroke')==='none')
      &&[...v.children].filter(e=>!e.classList.length).every(e=>g(e,'stroke')===ink&&g(e,'fill')==='none'),
    w:parseFloat(g(v,'strokeWidth')),html:v.innerHTML}})"""


def tabicons(b, t):
    """Q92: the five tabs' own icons in the iPhone's bar (upright, on its side) and the Mac's sidebar, light and dark."""
    ok = t.ok
    drawn = set()
    for sc, w, h, sel in [('light', 390, 844, '#dock .pk-tab svg'), ('dark', 390, 844, '#dock .pk-tab svg'),
                          ('light', 844, 390, '#dock .pk-tab svg'), ('dark', 1440, 900, '#side .sbi svg')]:
        pg = t.page(b, w=w, h=h, sc=sc)
        for tab in ['today', 'exercises']:
            pg.evaluate("t=>go(()=>{U.tab=t;U.view=null})", tab); pg.wait_for_timeout(500)
            r = pg.evaluate(TAB, sel)
            ok(len(r) == 5 and all(x['ok'] and x['tint'] and x['flat'] and x['w'] == 1.9 for x in r),
               f'{sc} {w}, on {tab}: five icons, each with a soft part in its own colour, the 1.9 line and no transform ({len(r)}; {[i for i, x in enumerate(r) if not x["ok"] or x["w"] != 1.9]})')
            drawn |= {x['html'] for x in r}
        pg.context.close()
    ok(len(drawn) == 5, f'and they are the same five drawings everywhere ({len(drawn)})')


def history(b, t):
    ok = t.ok
    pg = t.page(b)
    pg.evaluate("""()=>{const day=864e5,n=Date.now();D.sessions=[1,2,3,1,2,3,3,2,1,3].map((l,i)=>({id:'h'+i,date:new Date(n-(12-i)*day).toISOString(),end:new Date(n-(12-i)*day+18e5).toISOString(),mins:30,f:{humming:l},rot:{},xn:{},rate:{},takes:[],how:[],howNote:''}));save();
      go(()=>{U.tab='exercises';U.view='ex';U.exId='humming';U.exTab='history'})}""")
    pg.wait_for_timeout(200)
    bars = pg.evaluate("[...document.querySelectorAll('#app .exbars button')].map(b=>[b.innerText.trim().split(/\\s+/)[0],b.querySelector('i').offsetHeight,b.dataset.k])")
    ok(len(bars) == 8 and [x[0] for x in bars] == ['3', '1', '2', '3', '3', '2', '1', '3'], f'History draws the last 8 sessions, each with its level ({[x[0] for x in bars]})')
    hs = {x[0]: x[1] for x in bars}
    ok(abs(hs['3'] - hs['1'] * 3) < 4 and abs(hs['2'] - hs['1'] * 2) < 4, f'a bar is as tall as its level ({hs})')
    ok(pg.locator('#app .grp .row').count() == 10, 'and every session is listed under them')
    pg.click('#app .exbars button >> nth=-1'); pg.wait_for_timeout(300)
    ok(pg.evaluate("U.sheet") == 'session', 'a tap on a bar opens that session')
    pg.context.close()


def practice(b, t):
    ok = t.ok
    pg = t.page(b, touch=True)
    pg.evaluate("(()=>{if(!X)newSong();go(()=>{U.tab='today';U.view='song'})})()"); pg.wait_for_timeout(200)
    pg.click('[data-a=song][data-k=g_1]'); pg.wait_for_timeout(150)
    ok(pg.locator('#app .spsong').count() == 1 and pg.locator('#app [data-a=song]').count() == 0, 'Song practice: the song picked is one card')
    ok(pg.evaluate("[...document.body.classList].some(c=>c===songCol(X.song))"), 'and the page takes its colour')
    pg.click('#app [data-a=spChange]'); pg.wait_for_timeout(150)
    ok(pg.locator('#app [data-a=song]').count() == pg.evaluate("D.songs.filter(s=>!s.del).length"), 'Change opens every song')
    pg.click('#app [data-a=spChange]'); pg.wait_for_timeout(150)
    ok(pg.evaluate("X.song") == 'g_1' and pg.locator('#app [data-a=song]').count() == 0, 'Keep folds them away, with the song unchanged')
    pg.click('[data-a=rec]')
    ok(until(pg, "!!rec&&!!document.querySelector('#app voice-ribbon[place=recording] svg')", 8000), 'while it records, the live wave is drawn')
    pg.evaluate("rerender()")
    ok(until(pg, "!!document.querySelector('#app voice-ribbon[place=recording] svg')", 4000), 'and carries on when the page is drawn again')
    pg.click('[data-a=rec]')
    ok(until(pg, "!rec&&TAKES.length===1", 8000) and pg.locator('#app voice-ribbon[place=recording]').count() == 0, 'stopping keeps the take, and the live wave goes')
    pg.context.close()


def journey(b, t):
    """F-01 with the same taps in Classic and in the new look: Start, each Foundation exercise, Log, one Rotation
    exercise, Log, Sing, Stop, Done, Finish, Done."""
    ok = t.ok
    counts = {}
    for look in ['classic', 'new']:
        pg = t.page(b, touch=True)
        if look == 'classic':
            pg.evaluate("localStorage.setItem('vocalLook','{\"theme\":\"classic\"}')"); pg.goto(pg.url.split('/index.html')[0] + '/classic/'); ready(pg)
        n = 0

        def tap(s, wait='true'):
            nonlocal n
            until(pg, "s=>!!document.querySelector(s)", 6000, s)
            pg.locator(s).first.click(timeout=5000); n += 1; pg.wait_for_timeout(250)
            return until(pg, wait, 8000)
        tap('#app [data-a=start]')
        for e in pg.evaluate("FOUND.map(e=>e.id)"): tap(ROW('f', e) + ' [data-a=ring]')
        tap('#dock [data-a=cta]', "U.view==='rot'")
        tap(ROW('r', 'rung') + ' [data-a=ring]')
        rested = "!(OP.settling&&OP.settling())"  # Q85: the pinned button rests a moment after a step changes (not in Classic)
        until(pg, rested); tap('#dock [data-a=cta]', "U.view==='app'"); until(pg, rested)
        if not pg.locator('#app [data-a=apSing]').count(): tap('#app [data-a=apSong]')
        tap('#app [data-a=apSing]', '!!rec'); pg.wait_for_timeout(900)
        tap('#app [data-a=apStop], #app [data-a=apSing]', '!rec&&TAKES.length===1')
        tap('#app [data-a=apDone]')
        tap('#dock [data-a=cta]', "U.view==='saved'")
        if look == 'new': ok(pg.evaluate(BG, '#app .week .svd-now') == pg.evaluate(TOKEN, 'on-stage'), 'Session saved is Today’s red page, with today filled in white')
        ok(tap('#app .svd-done', "!U.view&&U.tab==='today'") and pg.evaluate("D.sessions.length") == 4, f'F-01 in {look}: from Today to Done, saved ({n} taps)')
        counts[look] = n
        pg.context.close()
    ok(counts['new'] <= counts['classic'], f'the new look takes no more taps than Classic ({counts})')


def contrast(b, t):
    """Every word on the session, Song practice and the exercises at least 4.5:1, light and dark (the step still to
    come is faded on purpose, so it's left out)."""
    ok = t.ok
    for sc in ('light', 'dark'):
        pg = t.page(b, sc=sc, data='sample')
        sid = lyric_song(pg); pg.evaluate(wav_take(3), ['a1', sid, None, 60 * 24])
        low, seen = [], 0

        def look(where, js=None):
            nonlocal seen
            if js: pg.evaluate(js)
            pg.wait_for_timeout(120); pg.evaluate("document.querySelectorAll('#app .osec.preview').forEach(e=>e.remove())")
            n, bad = pg.evaluate(LOW); seen += n; low.extend(where + ': ' + x for x in bad)
        look('Exercises', "go(()=>{U.tab='exercises';U.view=null})")
        for id in ['slides', 'humming', 'falsetto', 'rung', 'half']:
            for tab in ['summary', 'history']: look(f'{id} {tab}', f"go(()=>{{U.tab='exercises';U.view='ex';U.exId='{id}';U.exTab='{tab}'}})")
            look(f'{id} patterns', "go(()=>{U.view='pat'})")
        look('Find your bridge', "go(()=>{U.view='ex';U.sheet='bridge'})")
        look('Coach video', "U.sheet=null;go(()=>{U.view='coach'})")
        pg.evaluate("U.sheet=null;go(()=>{U.tab='today';U.view=null})"); pg.click('#app [data-a=start]'); look('Foundation')
        pg.evaluate("FOUND.forEach(e=>X.f[e.id]=2);X.fEnd=Date.now();X.fE=1;saveDraft();OP.advance()"); look('Rotation')
        look('Session clock', "U.clock=true;renderSheet()"); pg.evaluate("U.clock=false;renderSheet()")
        pg.evaluate("OP.advance()"); look('Application')
        # the trill's and the hum's words are faded on purpose (Q37: they're a guide, not to be sung), so they're left out
        look('Ladder', "(()=>{const s=songById(X.sing?X.sing.id:APPL.state().id);s.ext={...(s.ext||{}),ladder:true};rerender();document.querySelectorAll('#app .ladcur p').forEach(e=>e.closest('.ladnow')||e.remove())})()")
        # the red is drawn behind the page by .stage::before, which the reader can't see: laid under it here
        pg.evaluate("X.start-=12*6e4;finishSession()"); look('Session saved', "document.querySelector('#app .stage').style.background='var(--stage)'")
        look('Song practice', "(()=>{newSong();X.song='%s';go(()=>{U.tab='today';U.view='song'})})()" % sid)
        ok(seen > 400 and not low, f'{sc}: every word on the session, Song practice and the exercises is at least 4.5:1 ({seen} read; {sorted(set(low))[:14]})')
        pg.context.close()


def run(b, t):
    print('-- contrast'); contrast(b, t)
    print('-- exercises'); exercises(b, t)
    print('-- icons'); icons(b, t)
    print('-- tab icons'); tabicons(b, t)
    print('-- history'); history(b, t)
    print('-- song practice'); practice(b, t)
    print('-- F-01'); journey(b, t)
