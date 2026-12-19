"""3.23 Native iOS polish (Q08): the bars where Apple's are on iPhone upright (the tab bar 21 pt from the bottom with
21 pt margins, the search circle as tall as the bar, the top circles centred at 84 pt), the soft edge under the top bar
when scrolling, Today's gradient and its switch in Settings › Appearance, the native push (slide in from the right)
for the doors Ivan chose (and the zoom kept everywhere else), and the tab bar's collapse into a pill at the left.
3.33 Status bar glow (Q23): the page runs behind the status bar, and nothing sits under the clock.
Q27 Landscape tab bar fit: with the iPhone on its side, every tab's label shows in full beside the search circle.
Q52 The page behind a sheet follows the sheet (D21), the push on kit part 10's numbers (D22) and the kit's 100 ms
Reduce Motion fades (D20).
VS_NATIVE=layout,edge,gradient,push,collapse,status,landfit,rests,behind runs only those parts."""
import os
from harness import with_song_practice, now, iso, fix, until
from test_fuzz import TONES
from test_songs import LYR, ADD
from test_window import drag

SLOW = 4
ON = "try{localStorage.setItem('vocalMotion','%d')}catch(e){}" % SLOW
# iPhone 17 Pro's safe areas, stood in through the stylesheet's own variables (Chromium has no notch)
IPHONE = "document.documentElement.style.setProperty('--sat','62px');document.documentElement.style.setProperty('--sab','34px');rerender()"
QUIET = "!document.getAnimations().some(a=>(a.playState==='running'||a.playState==='pending')&&a.effect.getTiming().iterations!==Infinity)&&!ZOOM.busy()"
CLEAN = "!document.querySelector('.zm')&&!document.querySelector('.zm-src')&&!ZOOM.busy()"
BACK = '#barL [aria-label^="Back"]'
# Q52 the durations (ms, at speed 1) of the zoom layer's running opacity fades
RMS = "[...new Set([...document.querySelectorAll('.zm, .zm *')].flatMap(e=>e.getAnimations()).filter(a=>a.playState!=='finished').map(a=>Math.round(a.effect.getTiming().duration)))]"
WHERE = "U.tab+'|'+(U.view||'')"
# the push layer now: the pushed page's and the page underneath's sideways offsets, and the dimming
PUSH = """(()=>{const l=document.querySelector('.zm.push');if(!l)return null;const m=e=>new DOMMatrix(getComputedStyle(e).transform).m41;
  return {page:m(l.querySelector('.zm-page')),under:m(l.querySelector('.zm-under')),dim:+getComputedStyle(l.querySelector('.zm-dim')).opacity,
  ghost:!!document.querySelector('.zm .zm-ghost'),n:document.querySelectorAll('.zm').length}})()"""
MEAS = """(()=>{const r=e=>e.getBoundingClientRect();const tb=document.querySelector('#dock .pk-tabbar'),sc=document.querySelector('#dock .scirc'),
  g=document.querySelector('#barL .circ,#barR .circ');const o={};
  if(tb){const b=r(tb);o.bot=innerHeight-b.bottom;o.l=b.left;o.h=b.height;o.btn=[...tb.querySelectorAll('button')].map(x=>Math.round(r(x).width))}
  if(sc){const c=r(sc);o.cr=innerWidth-c.right;o.ch=c.height;o.cw=c.width;o.gap=tb?c.left-r(tb).right:null;o.mid=tb?Math.abs((c.top+c.bottom)/2-(r(tb).top+r(tb).bottom)/2):null}
  if(g){const c=r(g);o.top=c.top+c.height/2;o.th=c.height}
  o.side=document.documentElement.scrollWidth>innerWidth+1;return o})()"""


def quiet(pg, ms=30000):
    pg.wait_for_function(QUIET, timeout=ms)
    pg.wait_for_timeout(60)


def data():
    d = with_song_practice()
    d['songs'] = [{"id": "g_1", "name": "Versace on the Floor · bridge", "pinned": True, "added": 5000}] + \
        [{"id": f"g_x{i}", "name": f"Song {i:02d}", "artist": "", "added": 1000 + i, "pinned": False} for i in range(14)]
    d['lastBackup'] = iso(now)
    return d


def river(pg):
    """A song with lyrics (River Song), timed, so its page has Check timing."""
    sid = pg.evaluate(ADD, ['River Song', 'Sam Example', LYR]); pg.wait_for_timeout(150)
    pg.evaluate("id=>{const s=songById(id),L=ckLines(s);ckStore(s,L,ckSpread(s,L,s.order.map((_,i)=>i*10)),s.order.map(()=>true),L.map(()=>false),{est:true});save()}", sid)
    return sid


def wanted(name):
    only = os.environ.get('VS_NATIVE')
    return not only or name in only.split(',')


# ---------------------------------------------------------------------------------------------------------------------
def layout(b, t):
    """1 · Bar spacing on iPhone upright, measured against Ivan's screenshots; iPad, Mac and landscape unchanged."""
    ok = t.ok
    for w, h in ((375, 812), (390, 844), (402, 874)):
        for sc in ('light', 'dark'):
            pg = t.page(b, w, h, sc, data=data())
            pg.evaluate(IPHONE); pg.wait_for_timeout(150)
            m = pg.evaluate(MEAS)
            tag = f'{w}×{h} {sc}'
            ok(abs(m['bot'] - 21) < 0.6, f'{tag}: the tab bar sits 21 pt from the bottom edge ({m["bot"]})')
            ok(abs(m['l'] - 21) < 0.6 and abs(m['cr'] - 21) < 0.6, f'{tag}: with 21 pt margins either side (bar {m["l"]}, circle {m["cr"]})')
            ok(abs(m['h'] - m['ch']) < 0.6 and abs(m['cw'] - m['ch']) < 0.6 and m['mid'] < 0.6, f'{tag}: the search circle is as tall as the bar ({m["ch"]} vs {m["h"]}) and centred on it')
            ok(abs(m['gap'] - 8) < 0.6, f'{tag}: 8 pt between the bar and the search circle (Q41, D02: {m["gap"]})')
            ok(max(m['btn']) - min(m['btn']) <= 1, f'{tag}: the four tabs share the bar\'s width equally ({m["btn"]})')
            ok(abs(m['top'] - 84) < 0.6 and abs(m['th'] - 44) < 0.6, f'{tag}: the top circles are 44 pt, centred 84 pt from the top ({m["top"]})')
            ok(not m['side'], f'{tag}: nothing scrolls sideways')
            # things that take the tab bar's place sit at the same height
            pg.evaluate("go(()=>{U.tab='today';U.view=null})"); pg.click('[data-zk=start]'); pg.wait_for_timeout(200)
            cta = pg.evaluate("innerHeight-document.querySelector('#dock .cta').getBoundingClientRect().bottom")
            ok(abs(cta - 21) < 0.6, f'{tag}: a session\'s button rests where the tab bar does ({cta})')
            pg.evaluate("go(()=>{U.tab='today';U.view=null})")
            ok(pg.evaluate("parseFloat(getComputedStyle(document.querySelector('main')).paddingBottom)") == 139,
               f'{tag}: the page keeps room under its last row for the bar (139 pt)')
            if w == 390: t.shot(pg, f'bars-{sc}')
            pg.context.close()
    # without a home indicator's safe area (as in these tests' Chromium) the bar still sits 21 pt up
    pg = t.page(b, 390, 844, data=data())
    m = pg.evaluate(MEAS)
    ok(abs(m['bot'] - 21) < 0.6 and abs(m['top'] - 28) < 0.6, f'with no safe areas: 21 pt from the bottom, and the top circles stay clear of the edge ({m})')
    pg.context.close()
    # iPad, Mac and iPhone landscape: unchanged
    for w, h, name in ((852, 393, 'iPhone landscape'), (820, 1180, 'iPad'), (1440, 900, 'Mac')):
        pg = t.page(b, w, h, data=data(), **({'ua': None} if name == 'Mac' else {}))
        pg.evaluate(IPHONE.replace('62px', '0px').replace('34px', '0px')); pg.wait_for_timeout(150)
        ok(not pg.evaluate("document.body.classList.contains('phone')"), f'{name}: not the iPhone-upright layout')
        ok(pg.evaluate("getComputedStyle(document.querySelector('.dock')).paddingBottom") == '12px', f'{name}: the dock sits where it did (12 pt up)')
        ok(pg.evaluate("parseFloat(getComputedStyle(document.getElementById('bar')).marginTop)") == 0, f'{name}: the top bar where it was')
        ok(not pg.evaluate("document.documentElement.scrollWidth>innerWidth+1"), f'{name}: nothing scrolls sideways')
        if name == 'iPhone landscape':
            m = pg.evaluate(MEAS)
            ok(m['btn'] and min(m['btn']) > 60 and abs(m['bot'] - 12) < 0.6, f'{name}: the compact tab bar as before ({m})')
            pg.evaluate("go(()=>{U.tab='exercises';U.view=null})"); pg.mouse.move(400, 200)
            for _ in range(20): pg.mouse.wheel(0, 20); pg.wait_for_timeout(20)
            pg.wait_for_timeout(150)
            ok(pg.locator('#dock .pk-dock.pk-folded').count() == 0, f'{name}: the tab bar never collapses')
        pg.context.close()


# ---------------------------------------------------------------------------------------------------------------------
# Q45 what paints over a bar button's centre, top first, counting layers that let taps through (pointer-events: none)
# too, leaving out the overlay layer (#layer, the sheet's own): the button (or its icon) must come before the edge
STACK = """(sel)=>{const btn=document.querySelector(sel);if(!btn)return null;const r=btn.getBoundingClientRect();
  const st=document.createElement('style');st.textContent='*{pointer-events:auto!important}';document.head.appendChild(st);
  const l=document.elementsFromPoint(r.left+r.width/2,r.top+r.height/2).filter(e=>!e.closest('#layer'));st.remove();
  const edge=document.querySelector('#bar > .pk-edge');
  return {btn:l.findIndex(e=>btn.contains(e)),edge:l.indexOf(edge),top:l.slice(0,3).map(e=>(e.id?'#'+e.id:'')+'.'+[...e.classList].join('.'))}}"""


def edge(b, t):
    """2 · The soft edge (Q45: the parts kit's parts 2 and 51): inside the top bar, behind its buttons, the page colour
    fading out from the very top of the screen, after 36 pt of scrolling; the buttons always draw over it."""
    ok = t.ok
    for sc in ('light', 'dark'):
        pg = t.page(b, 390, 844, sc, data=data())
        pg.evaluate(IPHONE)
        for tab in ('exercises', 'history', 'songs'):
            pg.evaluate("v=>go(()=>{U.tab=v;U.view=null})", tab); pg.wait_for_timeout(100)
            pg.mouse.move(200, 500); pg.mouse.wheel(0, 300)
            ok(until(pg, "document.getElementById('bar').classList.contains('pk-scrolled')"), f'{sc} {tab}: scrolled, the bar takes the kit’s scrolled state')
            bar = pg.evaluate("(()=>{const b=document.getElementById('bar'),s=getComputedStyle(b);return {kit:b.classList.contains('pk-topbar'),bg:s.backgroundColor,bf:s.backdropFilter||s.webkitBackdropFilter,first:b.firstElementChild.className}})()")
            ok(bar['kit'] and bar['bg'] in ('rgba(0, 0, 0, 0)', 'transparent') and bar['bf'] in ('none', '') and bar['first'] == 'pk-edge',
               f'{sc} {tab}: the top bar is the kit’s, with no card of its own, its soft edge first, behind the buttons ({bar})')
            until(pg, "+getComputedStyle(document.querySelector('#bar > .pk-edge')).opacity===1", 3000)
            e = pg.evaluate("(()=>{const e=document.querySelector('#bar > .pk-edge'),r=e.getBoundingClientRect(),s=getComputedStyle(e);return {l:r.left,t:r.top,w:r.width,h:r.height,o:+s.opacity,bf:s.backdropFilter||s.webkitBackdropFilter,mask:s.maskImage||s.webkitMaskImage,bg:s.backgroundColor,page:getComputedStyle(document.body).backgroundColor}})()")
            ok(e['l'] == 0 and e['t'] == 0 and e['w'] == pg.evaluate("innerWidth") and e['o'] == 1, f'{sc} {tab}: the edge spans the full width and starts at the very top ({e["l"]},{e["t"]} {e["w"]}×{e["h"]})')
            ok(e['bf'] in ('none', '') and 'gradient' in (e['mask'] or '') and e['bg'] == e['page'] and abs(e['h'] - (62 + 46)) < 0.6,
               f'{sc} {tab}: the page colour fading out, no blur, the top area + 46 pt tall ({e["bg"]}, {e["h"]})')
            st = pg.evaluate(STACK, '#bar .circ')
            if st:
                ok(st['btn'] == 0 and st['edge'] > 0, f'{sc} {tab}: the bar’s button draws over the edge ({st})')
            if tab == 'exercises': t.shot(pg, f'edge-{sc}')
            pg.evaluate("scrollTo(0,0)")
            # wait for the fade to finish rather than a fixed time (failed on GitHub with 3.54 while it was still fading)
            ok(until(pg, "+getComputedStyle(document.querySelector('#bar > .pk-edge')).opacity===0", 3000), f'{sc} {tab}: back at the top, the edge goes')
        # Q45 the gear on Today, scrolled, with a sheet open: the page shrinks behind the sheet, and the edge with it,
        # so the gear still draws over the edge (it used to be blurred under it)
        for scrolled in (False, True):
            pg.evaluate("go(()=>{U.tab='today';U.view=null})"); pg.wait_for_timeout(150)
            if scrolled:
                pg.mouse.move(200, 500); pg.mouse.wheel(0, 300); until(pg, "document.getElementById('bar').classList.contains('pk-scrolled')")
            pg.evaluate("U.calMonth=new Date(new Date().getFullYear(),new Date().getMonth(),1);U.calDay=null;U.sheet='calendar';U.sd={};render()")
            until(pg, "document.body.classList.contains('sheet-open')")
            pg.wait_for_timeout(100)
            st = pg.evaluate(STACK, '#barR [data-a=openSettings]')
            ok(st and st['btn'] == 0 and st['edge'] > 0, f'{sc} Today{" scrolled" if scrolled else ""}, sheet open: the gear draws over the edge ({st})')
            if scrolled:
                er = pg.evaluate("(()=>{const e=document.querySelector('#bar > .pk-edge').getBoundingClientRect(),w=document.querySelector('.wrap').getBoundingClientRect();return {et:e.top,wt:w.top,el:e.left,wl:w.left,ew:e.width,ww:w.width}})()")
                ok(er['el'] < er['wl'] - 10 and er['ew'] > er['ww'], f'{sc}: under a sheet the edge reaches wider than the shrunk page ({er})')
                t.shot(pg, f'edge-sheet-{sc}')
            pg.evaluate("U.sheet=null;render()"); pg.evaluate("scrollTo(0,0)"); pg.wait_for_timeout(150)
        pg.context.close()


# ---------------------------------------------------------------------------------------------------------------------
def gradient(b, t):
    """3 and 4 · Today's gradient, and Settings › Appearance › Gradient background."""
    ok = t.ok
    G = "(()=>{const g=document.querySelector('#app .tgrad');if(!g)return null;const r=g.getBoundingClientRect();return {n:g.querySelectorAll('i').length,top:r.top,h:r.height,l:r.left,w:r.width,mask:getComputedStyle(g).maskImage||getComputedStyle(g).webkitMaskImage,anims:[...g.querySelectorAll('i')].flatMap(i=>i.getAnimations()).length}})()"
    for sc in ('light', 'dark'):
        pg = t.page(b, 390, 844, sc, data=data(), init="try{localStorage.setItem('vocalMotion','1')}catch(e){}")
        g = pg.evaluate(G)
        ok(g and g['n'] == 3 and g['top'] == 0 and g['h'] == 300 and g['l'] == 0 and g['w'] == 390, f'{sc}: Today has the wash behind its header: 300 pt tall, edge to edge, three blobs ({g})')
        ok(g and 'gradient' in (g['mask'] or ''), f'{sc}: fading out a third of the way down')
        ok(g and g['anims'] == 3, f'{sc}: its blobs drift (one slow animation each)')
        ok(pg.evaluate("[...document.querySelectorAll('.tgrad i')].flatMap(i=>i.getAnimations()).every(a=>Object.keys(a.effect.getKeyframes()[0]).every(k=>['offset','easing','composite','computedOffset','transform'].includes(k)))"),
           f'{sc}: only transforms animate')
        ok(sorted(pg.evaluate("[...document.querySelectorAll('.tgrad i')].map(i=>Math.round(i.getAnimations()[0].effect.getTiming().duration/1000))")) == [19, 24, 31], f'{sc}: at 19, 24 and 31 seconds')
        cards = pg.evaluate("[...document.querySelectorAll('#app .grp')].map(g=>getComputedStyle(g).backgroundColor)")
        ok(cards and all(c == cards[0] for c in cards) and cards[0] not in ('rgba(0, 0, 0, 0)', 'transparent'), f'{sc}: the cards stay solid')
        t.shot(pg, f'today-{sc}')
        pg.mouse.move(200, 500); pg.mouse.wheel(0, 200); pg.wait_for_timeout(200)
        ok(abs(pg.evaluate(G)['top'] + pg.evaluate("scrollY")) < 1, f'{sc}: it scrolls away with the page (not fixed)')
        for tab in ('history', 'songs', 'exercises', 'settings'):
            pg.evaluate("v=>go(()=>{U.tab=v;U.view=null})", tab); pg.wait_for_timeout(80)
            ok(pg.evaluate(G) is None, f'{sc}: no gradient on {tab}')
        pg.context.close()
    # the switch
    pg = t.page(b, 390, 844, data=data())
    pg.evaluate("go(()=>{U.tab='settings';U.view=null})"); pg.wait_for_timeout(100)
    ok(pg.locator('#app [data-zk="set:appear"] .tile').count() == 1 and 'Appearance' in pg.inner_text('#app [data-zk="set:appear"]'), 'Settings has an Appearance row with its own icon tile')
    pg.click('#app [data-zk="set:appear"]'); pg.wait_for_timeout(150)
    ok(pg.evaluate("U.view+'/'+U.setPg") == 'set/appear' and pg.locator('#app h1').inner_text() == 'Appearance', 'it opens the Appearance page')
    sw = pg.locator('#app [data-a=setGrad][role=switch]')
    ok(sw.count() == 1 and sw.get_attribute('aria-checked') == 'true' and 'Gradient background' in sw.inner_text(), 'Gradient background is on by default')
    ok('A soft moving wash behind Today’s header.' in pg.inner_text('#app'), 'with its footer')
    t.shot(pg, 'appearance')
    sw.click(); pg.wait_for_timeout(100)
    ok(pg.locator('#app [data-a=setGrad]').get_attribute('aria-checked') == 'false' and pg.evaluate("localStorage.getItem('vocalLook')") == '{"grad":false}', 'switching it off is kept on this device')
    pg.evaluate("go(()=>{U.tab='today';U.view=null})"); pg.wait_for_timeout(100)
    ok(pg.evaluate(G) is None, 'switched off: Today has no gradient')
    pg.reload(); pg.wait_for_function("!document.getElementById('splash')&&!LAUNCH.busy()", timeout=10000)
    ok(pg.evaluate(G) is None and not pg.evaluate("SET.gradOn()"), 'and it stays off after a reload')
    ok('vocalLook' not in pg.evaluate("localStorage.getItem('vocalTracker')") and 'grad' not in pg.evaluate("JSON.stringify(D)"), 'it isn’t in the app’s data')
    pg.evaluate("prepareExport(true)"); pg.wait_for_function("U.sheet==='exportReady'", timeout=10000)
    txt = pg.evaluate("pendingExport.file.text()")
    ok('vocalLook' not in txt and '"grad"' not in txt, 'so it’s never in a backup')
    pg.evaluate("U.sheet=null;SET.setGrad(true);go(()=>{U.tab='today';U.view=null})"); pg.wait_for_timeout(100)
    ok(pg.evaluate(G) is not None and pg.evaluate("localStorage.getItem('vocalLook')") is None, 'switched back on, the wash returns')
    pg.context.close()
    # Reduce motion (system, or forced in Settings) and motion off hold it still; the wash stays
    for label, init, ctx in (('Reduce Motion', "try{localStorage.setItem('vocalMotion','1')}catch(e){}", {'reduced_motion': 'reduce'}),
                             ('Reduce motion forced on in Settings', "try{localStorage.setItem('vocalMotion','1');localStorage.setItem('vocalReduce','on')}catch(e){}", None),
                             ('motion off', None, None)):
        pg = t.page(b, 390, 844, data=data(), init=init, ctx_args=ctx)
        g = pg.evaluate(G)
        ok(g and g['n'] == 3 and g['anims'] == 0, f'{label}: the wash is there and holds still ({g and g["anims"]} animations)')
        pg.context.close()


# ---------------------------------------------------------------------------------------------------------------------
def push(b, t):
    """5 · Native push for the chosen doors; the card zoom everywhere else."""
    ok = t.ok
    pg = t.page(b, 390, 844, 'dark', touch=True, data=data(), init=ON)
    quiet(pg)
    sid = river(pg)
    pg.evaluate("go(()=>{U.tab='today';U.view=null})"); quiet(pg)
    DOORS = [
        # (name, how to get there, the door, where it goes)
        ('a song in Songs', "go(()=>{U.tab='songs';U.view=null})", '#app .rowc[data-zk="sg:g_x3"]', 'songs|lyr'),
        ('a pinned song on Today', "go(()=>{U.tab='today';U.view=null})", '#app [data-zk="sg:g_1"]', 'songs|lyr'),
        ('an exercise in Exercises', "go(()=>{U.tab='exercises';U.view=null})", '#app [data-zk="ex:hinge"]', 'exercises|ex'),
        ('Backup in Settings', "go(()=>{U.tab='settings';U.view=null})", '#app [data-zk="set:backup"]', 'settings|set'),
        ('Storage in Settings', "go(()=>{U.tab='settings';U.view=null})", '#app [data-zk="set:storage"]', 'settings|set'),
        ('Recall in Settings', "go(()=>{U.tab='settings';U.view=null})", '#app [data-zk="set:recall"]', 'settings|set'),
        ('Coach video in Settings', "go(()=>{U.tab='settings';U.view=null})", '#app [data-zk="set:coach"]', 'settings|set'),
        ('Appearance in Settings', "go(()=>{U.tab='settings';U.view=null})", '#app [data-zk="set:appear"]', 'settings|set'),
        ('Accessibility in Settings', "go(()=>{U.tab='settings';U.view=null})", '#app [data-zk="set:access"]', 'settings|set'),
        ('the Changelog row', "go(()=>{U.tab='settings';U.view=null})", '#app .row[data-zk="log"]', 'settings|log'),
        ('the version footer', "go(()=>{U.tab='settings';U.view=null})", '#app .setfoot', 'settings|log'),
        # Q50 the door rule: rows push, a top bar button that opens a page pushes, Back returns to the tab you were on
        ('Today\'s suggested rotation', "go(()=>{U.tab='today';U.view=null})", '#app .dash [data-zk^="ex:"]', 'today|ex'),
        ('Show all sessions', "go(()=>{U.tab='history';U.view=null})", '#app [data-zk="all:sessions"]', 'history|all'),
        ('Show all song practice', "go(()=>{U.tab='history';U.view=null})", '#app [data-zk="all:songs"]', 'history|all'),
        ('the gear into Settings', "go(()=>{U.tab='today';U.view=null})", '#barR [data-a=openSettings]', 'settings|'),
        ('Add coach video on Exercises', "go(()=>{U.tab='exercises';U.view=null})", '#app [data-a=coachSettings]', 'exercises|set'),
    ]
    for name, to, door, dest in DOORS:
        pg.evaluate(to); quiet(pg)
        back_to = pg.evaluate(WHERE)
        pg.locator(door).first.scroll_into_view_if_needed(); pg.wait_for_timeout(100)
        pg.locator(door).first.click()
        y0 = pg.evaluate("ZOOM.stack().slice(-1)[0].y")  # where the list was at the tap (the click may scroll to reach it)
        pg.wait_for_timeout(320)
        p = pg.evaluate(PUSH)
        ok(p and not p['ghost'] and p['n'] == 1 and 1 < p['page'] < 389 and p['under'] < -8 and p['dim'] > 0.01,
           f'{name}: pushes in from the right, the page underneath shifted left and dimmed (no zoom) ({p})')
        quiet(pg)
        ok(pg.evaluate(WHERE) == dest and pg.evaluate(CLEAN), f'{name}: lands on {dest} with nothing left over')
        st = pg.evaluate("ZOOM.stack().slice(-1)[0]")
        ok(st and st['kind'] == 'push', f'{name}: on the stack as a push')
        if pg.locator(BACK).count():
            pg.click(BACK); pg.wait_for_timeout(260)
            p = pg.evaluate(PUSH)
            ok(p and p['page'] > 5 and p['under'] > -129, f'{name}: Back slides it away to the right ({p})')
            quiet(pg)
            w, c, y = pg.evaluate(WHERE), pg.evaluate(CLEAN), pg.evaluate("scrollY")
            ok(w == back_to and c and abs(y - y0) < 2, f'{name}: back on {back_to}, where the list was, nothing left over ({w}, clean {c}, {y} vs {y0})')
    # the version footer and Show all songs land on pages: Back or the tab bar
    pg.evaluate("go(()=>{U.tab='today';U.view=null})"); quiet(pg)
    pg.locator('#app [data-zk="songs"]').scroll_into_view_if_needed(); pg.click('#app [data-zk="songs"]'); pg.wait_for_timeout(320)
    p = pg.evaluate(PUSH)
    ok(p and not p['ghost'] and 1 < p['page'] < 389, f'Today › Show all songs pushes the song list ({p})')
    quiet(pg)
    ok(pg.evaluate(WHERE) == 'songs|' and pg.evaluate(CLEAN), 'and lands on the Songs list')
    # Search › a song, a lyric and an exercise
    for name, q, door, dest in (('a song result', 'river', '#flist [data-zk^="sg:"]', 'songs|lyr'),
                                ('a lyric result', 'carry me', '#flist [data-zk^="fl:"]', 'songs|lyr'),
                                ('an exercise result', 'hinge', '#flist [data-zk^="ex:"]', 'find|ex')):
        pg.evaluate("FIND.open()"); quiet(pg)
        pg.fill('#fq', q); pg.wait_for_timeout(150)
        pg.evaluate("document.activeElement.blur()"); quiet(pg)
        pg.locator(door).first.click(); pg.wait_for_timeout(320)
        p = pg.evaluate(PUSH)
        ok(p and not p['ghost'] and 1 < p['page'] < 389, f'Search › {name}: pushes ({p})')
        quiet(pg)
        ok(pg.evaluate(WHERE) == dest and pg.evaluate(CLEAN), f'Search › {name}: opens {dest} ({pg.evaluate(WHERE)})')
        pg.click(BACK); pg.wait_for_timeout(260)
        ok(pg.evaluate(PUSH) is not None, f'Search › {name}: Back slides it away')
        quiet(pg)
        ok(pg.evaluate(WHERE) == 'find|' and pg.evaluate(CLEAN), f'Search › {name}: back on the results')
    # a song page › Check timing (timed); Back and Done slide back (Q05: Sync by sections is retired)
    pg.evaluate("id=>openSong(id)", sid); quiet(pg)
    pg.evaluate("ckTileAct('check')"); pg.wait_for_timeout(320)
    p = pg.evaluate(PUSH)
    ok(p and 1 < p['page'] < 389 and pg.evaluate("U.view") == 'ckCheck', f'a song page › Check timing pushes ({p})')
    quiet(pg)
    pg.click(BACK); pg.wait_for_timeout(260)
    ok(pg.evaluate(PUSH) is not None, 'Check timing\'s Back slides it away')
    quiet(pg)
    ok(pg.evaluate("U.view") == 'lyr' and pg.evaluate(CLEAN), 'back on the song')
    pg.evaluate("ckTileAct('check')"); pg.wait_for_timeout(320); quiet(pg)
    pg.click('[data-a=ckCheckDone]'); pg.wait_for_timeout(260)
    ok(pg.evaluate(PUSH) is not None, 'Check timing\'s Done slides back to the song')
    quiet(pg)
    ok(pg.evaluate("U.view") == 'lyr' and pg.evaluate(CLEAN), 'and lands on it with nothing left over')
    # Q50 Song practice on a song page pushes, and Back returns to the song page (it went to Today before)
    pg.evaluate("id=>openSong(id)", sid); quiet(pg)
    pg.locator(f'#app [data-zk="sgp:{sid}"]').first.scroll_into_view_if_needed(); pg.wait_for_timeout(80)
    pg.locator(f'#app [data-zk="sgp:{sid}"]').first.click(); pg.wait_for_timeout(320)
    p = pg.evaluate(PUSH)
    ok(p and not p['ghost'] and 1 < p['page'] < 389, f'Song practice on a song page pushes ({p})')
    quiet(pg)
    ok(pg.evaluate(WHERE) == 'songs|song', f'and opens Song practice ({pg.evaluate(WHERE)})')
    pg.click(BACK); pg.wait_for_timeout(260)
    ok(pg.evaluate(PUSH) is not None, 'Song practice\'s Back slides it away')
    quiet(pg)
    ok(pg.evaluate(WHERE) == 'songs|lyr' and pg.evaluate(CLEAN), f'back on the song page ({pg.evaluate(WHERE)})')
    # doors that keep the card zoom (a track and the coach video added, so their rows are there)
    pg.evaluate("id=>TRACK.expect(id)", sid); pg.set_input_files('#trackIn', TONES)
    pg.wait_for_function("id=>TRACK.has(id)&&!TRACK.busy()", arg=sid, timeout=15000)
    pg.set_input_files('#coachIn', fix('coach-chapters.webm'))
    pg.wait_for_function("COACH.has()&&!COACH.busy()", timeout=15000)
    ZOOMS = [
        ('the track on a song page', "id=>openSong(id)", f'#app [data-zk="trk:{sid}"]'),
        ('the coach video on Exercises', "()=>go(()=>{U.tab='exercises';U.view=null})", '#app [data-zk="coach"]'),
        ('Start session', "()=>go(()=>{U.tab='today';U.view=null})", '#app [data-zk="start"]'),
        ('the weekly goal arch', "()=>go(()=>{U.tab='today';U.view=null})", '#app [data-zk="goal"]'),
    ]
    for name, to, door in ZOOMS:
        pg.evaluate(to, sid); quiet(pg)
        if not pg.locator(door).count():
            ok(False, f'{name}: door not found ({door})'); continue
        pg.locator(door).first.scroll_into_view_if_needed(); pg.wait_for_timeout(80)
        pg.locator(door).first.click(); pg.wait_for_timeout(60)
        ok(pg.locator('.zm .zm-ghost').count() == 1 and pg.locator('.zm.push').count() == 0, f'{name}: still zooms from its card')
        quiet(pg)
        if pg.evaluate("U.view") in ('found',):
            pg.evaluate("go(()=>{U.tab='today';U.view=null})"); quiet(pg)
    # interrupting: Back mid-push turns it round from where it is, one layer, nothing left
    pg.evaluate("go(()=>{U.tab='songs';U.view=null})"); quiet(pg)
    for wait, label in ((0, 'straight away'), (300, 'part way'), (1400, 'nearly there')):
        pg.click('#app .rowc[data-zk="sg:g_x1"]'); pg.wait_for_timeout(wait)
        pg.click(BACK); pg.wait_for_timeout(150)
        p1 = pg.evaluate(PUSH); pg.wait_for_timeout(350)
        p2 = pg.evaluate(PUSH)
        ok(p1 and p1['n'] == 1 and (p2 is None or p2['page'] >= p1['page'] - 0.5), f'Back {label}: the same push turns round, heading back out to the right (one layer: {p1 and round(p1["page"])} → {p2 and round(p2["page"])})')
        quiet(pg)
        ok(pg.evaluate(WHERE) == 'songs|' and pg.evaluate(CLEAN) and not pg.evaluate("ZOOM.stack().length"), f'Back {label}: back on Songs with nothing left over')
    # and a door mid-close opens cleanly again
    pg.click('#app .rowc[data-zk="sg:g_x1"]'); quiet(pg)
    pg.click(BACK); pg.wait_for_timeout(200)
    pg.click('#app .rowc[data-zk="sg:g_x2"]'); quiet(pg)
    ok(pg.evaluate("U.songId") == 'g_x2' and pg.evaluate(CLEAN), 'opening another song while one slides away leaves nothing behind')
    pg.click(BACK); quiet(pg)
    # slow motion, frame by frame: the page underneath shifted and dimmed, the pushed page moving in on the nav spring
    pg.click('#app .rowc[data-zk="sg:g_x1"]')
    pg.evaluate("async()=>{for(let i=0;i<3;i++)await new Promise(r=>requestAnimationFrame(r));window._an=document.getAnimations().filter(a=>a.effect.getTiming().iterations!==Infinity);window._an.forEach(a=>a.pause())}")
    d = pg.evaluate("MOTION.dur('nav')")
    seen = []
    for f in (0.05, 0.2, 0.4, 0.7, 1.0):
        pg.evaluate("t=>window._an.forEach(a=>{a.currentTime=t})", round(d * f))
        seen.append(pg.evaluate(PUSH))
    pg.evaluate("()=>window._an.forEach(a=>a.play())")
    xs = [s['page'] for s in seen if s]
    ok(len(xs) == 5 and all(xs[i] >= xs[i + 1] - 0.5 for i in range(4)) and xs[0] > 200 and xs[-1] < 1, f'the page slides in from the right edge ({[round(x) for x in xs]})')
    ok(seen[2] and seen[2]['under'] < -40 and seen[2]['dim'] > 0.04, f'mid-way the page underneath is shifted left and dimmed ({seen[2]})')
    ok(min(xs) > -1, 'with no visible bounce past its place')
    ok(pg.evaluate("[...document.querySelectorAll('.zm *')].flatMap(e=>e.getAnimations()).every(a=>Object.keys(a.effect.getKeyframes()[0]).every(k=>['offset','easing','composite','computedOffset','transform','opacity'].includes(k)))"),
       'only transforms and opacity move')
    quiet(pg)
    # swipe back from anywhere on a pushed page: follows the finger, the page underneath slides back as it goes
    cdp = pg.context.new_cdp_session(pg)
    cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': 120, 'y': 500}]})
    for i in range(1, 7):
        cdp.send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': [{'x': 120 + 10 * i, 'y': 502}]})
        pg.wait_for_timeout(16)
    p = pg.evaluate(PUSH)
    ok(p and abs(p['page'] - 60) < 2 and abs(p['under'] + 0.33 * (390 - 60)) < 2, f'mid-swipe the page follows the finger and the one underneath starts sliding back ({p})')
    # Q52 (D22): kit part 10's numbers, the page underneath 33% of the width left and the dim 10%, both in step with the page
    ok(p and abs(p['dim'] - 0.1 * (390 - 60) / 390) < 0.004, f'mid-way the dim is 10% at full cover, in step ({p})')
    ok(pg.locator('.zm.push .zm-under .zm-shot').count() == 1, 'with the screen it came from shown underneath')
    cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})
    cdp.detach()
    quiet(pg)
    ok(pg.evaluate(WHERE) == 'songs|lyr' and pg.evaluate(CLEAN), 'let go early: it springs back and stays')
    drag(pg, 60, 500, 300, 505, steps=12, ms=16)
    ok(pg.evaluate(WHERE) == 'songs|', 'past about a fifth of the width: it goes back')
    quiet(pg)
    ok(pg.evaluate(CLEAN), 'and slides away with nothing left over')
    pg.click('#app .rowc[data-zk="sg:g_x1"]'); quiet(pg)
    drag(pg, 100, 400, 170, 400, steps=3, ms=0, stamp=16)  # (Q18: stamped, so a busy machine can't slow the flick)
    quiet(pg)
    ok(pg.evaluate(WHERE) == 'songs|' and pg.evaluate(CLEAN), 'a quick flick goes back too')
    # catching a push still opening
    pg.click('#app .rowc[data-zk="sg:g_x1"]'); pg.wait_for_timeout(300)
    drag(pg, 200, 500, 380, 505, steps=8, ms=16)
    quiet(pg)
    ok(pg.evaluate(WHERE) == 'songs|' and pg.evaluate(CLEAN), 'a push caught by a swipe mid-way goes back cleanly')
    pg.context.close()
    # Reduce Motion: a short fade; motion off: instant, but Back still returns to where the list was
    pg = t.page(b, 390, 844, data=data(), init="try{localStorage.setItem('vocalMotion','1')}catch(e){}", ctx_args={'reduced_motion': 'reduce'})
    quiet(pg)
    pg.evaluate("go(()=>{U.tab='songs';U.view=null})"); quiet(pg)
    pg.click('#app .rowc[data-zk="sg:g_x1"]')
    pg.wait_for_function("document.querySelector('.zm.push .zm-page')&&document.querySelector('.zm.push .zm-page').getAnimations().length>0", timeout=5000)
    keys = pg.evaluate("[...document.querySelectorAll('.zm, .zm *')].flatMap(e=>e.getAnimations()).flatMap(a=>Object.keys(a.effect.getKeyframes()[0])).filter(k=>!['offset','easing','composite','computedOffset'].includes(k))")
    ok(keys and set(keys) == {'opacity'}, f'Reduce Motion: a push is a short fade ({sorted(set(keys))})')
    ok(pg.evaluate(RMS) == [100], f'Reduce Motion: the push fade is the kit\'s 100 ms (Q52, D20) ({pg.evaluate(RMS)})')
    quiet(pg)
    pg.click(BACK)
    keys = pg.evaluate("[...document.querySelectorAll('.zm, .zm *')].flatMap(e=>e.getAnimations()).flatMap(a=>Object.keys(a.effect.getKeyframes()[0])).filter(k=>!['offset','easing','composite','computedOffset'].includes(k))")
    ok(set(keys) <= {'opacity'}, 'and so is Back')
    ok(pg.evaluate(RMS) in ([100], []), f'and Back\'s fade is 100 ms too ({pg.evaluate(RMS)})')
    quiet(pg)
    ok(pg.evaluate(WHERE) == 'songs|' and pg.evaluate(CLEAN), 'back on Songs')
    # Q52 (D20): a kit sheet fades over the kit's 100 ms (the app's blanket rule used to stretch it to 200 ms), and so
    # does every other Reduce Motion transition; the session flash keeps its cue length
    pg.evaluate("U.calMonth=new Date(new Date().getFullYear(),new Date().getMonth(),1);U.calDay=null;U.sheet='calendar';U.sd={};render()")
    until(pg, "!!document.querySelector('.pk-sheet')")
    d = pg.evaluate("(()=>{const s=getComputedStyle(document.querySelector('.pk-sheet')),w=getComputedStyle(document.querySelector('.wrap'));const at=(st,p)=>{const ps=st.transitionProperty.split(','),ds=st.transitionDuration.split(',');const i=ps.findIndex(x=>x.trim()===p);return i<0?null:ds[i%ds.length].trim()};return {sheet:at(s,'opacity'),wrap:w.transitionDuration,ms:MOTION.reducedMs(),cue:MOTION.CUE.flash}})()")
    ok(d['sheet'] == '0.1s' and d['wrap'] == '0.1s' and d['ms'] == 100 and d['cue'] == 650,
       f'Reduce Motion: a kit sheet fades in 100 ms, the page behind too, and the cue keeps 650 ms ({d})')
    pg.context.close()
    pg = t.page(b, 390, 844, data=data())
    pg.evaluate("window._zm=0;new MutationObserver(m=>m.forEach(r=>r.addedNodes.forEach(n=>{if(n.classList&&n.classList.contains('zm'))window._zm++}))).observe(document.body,{childList:true})")
    pg.evaluate("go(()=>{U.tab='songs';U.view=null})")
    pg.locator('#app .rowc[data-zk="sg:g_x9"]').scroll_into_view_if_needed(); y0 = pg.evaluate("scrollY")
    pg.click('#app .rowc[data-zk="sg:g_x9"]')
    ok(pg.evaluate(WHERE) == 'songs|lyr' and pg.evaluate("ZOOM.stack().slice(-1)[0].kind") == 'push', 'motion off: the song opens straight away')
    pg.click(BACK)
    ok(pg.evaluate(WHERE) == 'songs|' and abs(pg.evaluate("scrollY") - y0) < 2 and pg.evaluate("window._zm") == 0, 'and Back returns to where the list was, with nothing drawn')
    pg.context.close()
    # iPad and Mac keep the zoom
    pg = t.page(b, 820, 1180, data=data(), init=ON)
    quiet(pg)
    pg.evaluate("go(()=>{U.tab='settings';U.view=null})"); quiet(pg)
    pg.click('#app [data-zk="set:backup"]'); pg.wait_for_timeout(60)
    ok(pg.locator('.zm.push').count() == 0, 'iPad: Settings rows keep the zoom')
    quiet(pg)
    pg.context.close()


# ---------------------------------------------------------------------------------------------------------------------
def collapse(b, t):
    """6 · Q41 (D01) the tab bar never folds away: the parts kit's tabBar.fold is off, so scrolling a tall page down
    and up leaves the bar as it is (3.23's collapse is gone)."""
    ok = t.ok
    pg = t.page(b, 390, 844, data=data())
    pg.evaluate(IPHONE)
    pg.mouse.move(200, 500)
    ok(pg.evaluate("Parts.current.tabBar.fold") is False, 'the kit\'s tab bar is set never to fold (D01)')
    pg.evaluate("go(()=>{U.tab='exercises';U.view=null})")
    for _ in range(20): pg.mouse.wheel(0, 30); pg.wait_for_timeout(30)
    pg.wait_for_timeout(150)
    ok(pg.evaluate("scrollY") > 200 and pg.locator('#dock .pk-dock.pk-folded, #dock .pk-tab-pill').count() == 0
       and pg.locator('#dock .pk-tabbar').is_visible(), 'scrolling down a tall page leaves the whole tab bar')
    w = pg.evaluate("document.querySelector('#dock .pk-tabbar').getBoundingClientRect().width")
    for _ in range(5): pg.mouse.wheel(0, -30); pg.wait_for_timeout(30)
    ok(abs(pg.evaluate("document.querySelector('#dock .pk-tabbar').getBoundingClientRect().width") - w) < 0.5, 'and scrolling up again changes nothing')
    t.shot(pg, 'never-folds')
    pg.context.close()


UNDER = """(sat)=>{const bad=[];for(const e of document.querySelectorAll('body *')){
  if(e.closest('.tgrad,.pk-edge,#splash'))continue;
  const own=[...e.childNodes].some(n=>n.nodeType==3&&n.textContent.trim())||['BUTTON','INPUT','IMG','svg','CANVAS','VIDEO'].includes(e.tagName);
  if(!own)continue;const r=e.getBoundingClientRect();if(!r.width||!r.height||r.bottom<=0||r.top>=sat-0.5)continue;
  let a=e,seen=true;while(a&&a!==document.body){const c=getComputedStyle(a);if(+c.opacity==0||c.visibility=='hidden'){seen=false;break}a=a.parentElement}
  if(seen)bad.push((e.id||e.tagName)+' '+Math.round(r.top)+' '+(e.textContent||'').trim().slice(0,16))}return bad.slice(0,5)}"""


def status(b, t):
    """6 · Q23: the Home Screen app draws behind the status bar, so Today's glow reaches the top of the screen."""
    ok = t.ok
    pg = t.page(b, data=data())
    ok(pg.evaluate("document.querySelector('meta[name=apple-mobile-web-app-status-bar-style]').content") == 'black-translucent',
       'the status bar setting lets the page run behind the clock (black-translucent)')
    pg.context.close()
    for sc in ('light', 'dark'):
        pg = t.page(b, 402, 874, sc, data=data())
        # a real top safe area where this Chromium can stand one in (env() itself), otherwise the stylesheet's variables
        try:
            pg.context.new_cdp_session(pg).send('Emulation.setSafeAreaInsetsOverride', {'insets': {'top': 62, 'bottom': 34, 'left': 0, 'right': 0}})
            pg.evaluate('rerender()'); real = True
        except Exception:
            pg.evaluate(IPHONE); real = False
        pg.wait_for_timeout(150)
        tag = f'{sc}{"" if real else " (stood in)"}'
        ok(pg.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--sat').trim()") == '62px', f'{tag}: the page sees the 62 pt status bar')
        ok(pg.evaluate("document.querySelector('.tgrad').getBoundingClientRect().top") <= 0, f'{tag}: Today\'s glow starts at the top of the screen')
        def clear(where):
            pg.wait_for_timeout(200)
            bad = pg.evaluate(UNDER, 62)
            ok(not bad, f'{tag}: nothing on {where} sits under the status bar {bad or ""}')
        clear('Today')
        pg.evaluate("toast('Session deleted')"); clear('a toast')
        pg.click('.titlerow [data-a=openCal]'); pg.wait_for_timeout(300); clear('the calendar sheet')
        pg.evaluate("go(()=>{U.tab='settings';U.view='set';U.setPg='backup'})"); clear('a Settings page')
        sid = river(pg)
        pg.evaluate("id=>go(()=>{U.tab='songs';U.view='lyr';U.songId=id})", sid); clear('a song')
        pg.click('[data-a=sgMode][data-v=perform]'); clear('Perform')
        pg.evaluate("go(()=>{U.tab='today';U.view=null})"); pg.wait_for_timeout(150)
        pg.click('[data-zk=start]'); clear('a session step')
        if sc == 'light': t.shot(pg, 'status-session')
        pg.evaluate("go(()=>{U.tab='today';U.view=null})"); pg.wait_for_timeout(150)
        t.shot(pg, f'status-{sc}', clip={'x': 0, 'y': 0, 'width': 402, 'height': 320})
        pg.context.close()


# ---------------------------------------------------------------------------------------------------------------------
# Q27: each tab's label (its text node), icon and box, the bar and the search circle, and the space either side
FIT = """(()=>{const r=e=>e.getBoundingClientRect();const tb=document.querySelector('#dock .pk-tabbar'),sc=document.querySelector('#dock .scirc');
  if(!tb||!sc)return null;const bar=r(tb),c=r(sc);
  return {bar:[bar.left,bar.right],circ:c.left,tabs:[...tb.querySelectorAll('button')].map(b=>{const n=b.querySelector('span');
    const g=document.createRange();g.selectNodeContents(n);const t=g.getBoundingClientRect(),x=r(b),i=r(b.querySelector('svg'));
    return {name:n.textContent.trim(),l:x.left,r:x.right,tl:t.left,tr:t.right,il:i.left,size:getComputedStyle(b).fontSize,
      full:b.scrollWidth<=b.clientWidth+0.5}}),side:document.documentElement.scrollWidth>innerWidth+1}})()"""


def fits(m):
    """What's wrong with the bar in FIT's measurements: a label or icon cut off, or under the circle (empty when all fit)."""
    bad = []
    for x in m['tabs']:
        if not (x['il'] >= x['l'] - 0.5 and x['tl'] >= x['l'] - 0.5 and x['tr'] <= x['r'] + 0.5 and x['full']):
            bad.append(f'{x["name"]} cut off')
        if x['tr'] > m['circ'] - 0.5 or x['r'] > m['bar'][1] + 0.5:
            bad.append(f'{x["name"]} under the circle')
    if m['bar'][1] > m['circ'] + 0.5: bad.append('the bar runs under the circle')
    return bad


def landfit(b, t):
    """Q27 · The iPhone on its side: every tab's label in full beside the search circle (at 844 × 390 "Exercises" read
    "Exerc"). Since Q41 the tabs are the parts kit's, equal in width, with the label beside a smaller icon."""
    ok = t.ok
    # the label size with room to spare, to compare against
    pg = t.page(b, 852, 393, data=data())
    size = pg.evaluate("getComputedStyle(document.querySelector('#dock .pk-tab')).fontSize")
    # room to spare (the dock widened for the test): the tabs exactly as before Q27, 14 pt either side
    pg.add_style_tag(content='.dock .in{max-width:760px !important}'); pg.wait_for_timeout(150)
    m = pg.evaluate(FIT)
    pads = [round(x['il'] - x['l'], 1) for x in m['tabs']] + [round(x['r'] - x['tr'], 1) for x in m['tabs']]
    # Q41 the tabs are the parts kit's: equal, so its highlight lines up; each label centred in its tab
    ok(all(abs(m['tabs'][i]['r'] - m['tabs'][i]['l'] - (m['tabs'][0]['r'] - m['tabs'][0]['l'])) < 0.6 for i in range(4)) and
       all(abs((x['il'] - x['l']) - (x['r'] - x['tr'])) < 1 for x in m['tabs']), f'with room to spare the tabs are equal, each label centred ({pads})')
    pg.context.close()
    for w, h in ((844, 390), (812, 375), (667, 375)):
        for sc in ('light', 'dark'):
            pg = t.page(b, w, h, sc, touch=True, data=data())
            tag = f'{w}×{h} {sc}'
            ok(pg.evaluate("document.body.classList.contains('land')"), f'{tag}: the iPhone-on-its-side layout')
            for tab in ('today', 'exercises'):
                pg.evaluate(f"go(()=>{{U.tab='{tab}';U.view=null}})"); pg.wait_for_timeout(150)
                m = pg.evaluate(FIT)
                bad = fits(m)
                ok(not bad, f'{tag}, on {tab}: every tab\'s icon and label show in full, clear of the search circle {bad or ""}')
                ok(all(x['size'] == size for x in m['tabs']), f'{tag}, on {tab}: labels keep their size ({size})')
                gaps = [round(x['il'] - x['l'], 1) for x in m['tabs']]
                ok(min(gaps) >= 2.9, f'{tag}, on {tab}: at least 3 pt either side of every tab ({gaps})')
                ok(not m['side'], f'{tag}, on {tab}: nothing scrolls sideways')
            if w == 844: t.shot(pg, f'landfit-{sc}', clip={'x': 0, 'y': h - 90, 'width': w, 'height': 90})
            pg.context.close()
    # a wider font than this machine's (GitHub's runner and the iPhone's differ): still no label cut off
    pg = t.page(b, 844, 390, touch=True, data=data())
    pg.add_style_tag(content='#dock .pk-tab{letter-spacing:0.06em !important}'); pg.wait_for_timeout(150)
    bad = fits(pg.evaluate(FIT))
    ok(not bad, f'with labels about 10% wider every tab still shows in full {bad or ""}')
    pg.context.close()

# ---------------------------------------------------------------------------------------------------------------------
def rests(b, t):
    """Q44 resting: Today's background shapes hold still (where they are) under a sheet, during a zoom, while the page
    scrolls and when they're out of view, and drift again afterwards; VS-014's glow pulses three times, carries on across
    redraws instead of starting again, and stops where it is when the pattern player starts."""
    ok = t.ok
    STATE = "[...document.querySelectorAll('#app .tgrad i')].map(i=>i.getAnimations()[0]&&i.getAnimations()[0].playState).join()"
    RUN, PAUSED = 'running,running,running', 'paused,paused,paused'
    # (a short screen, so Today scrolls far enough for the shapes to leave it)
    pg = t.page(b, 390, 600, 'light', touch=True, data=data(), init="try{localStorage.setItem('vocalMotion','1')}catch(e){}")
    ok(until(pg, f"{STATE}==='{RUN}'"), 'Today at rest: the shapes drift')
    # a sheet (the calendar)
    pg.click('.titlerow [data-a=openCal]')
    ok(until(pg, "document.body.classList.contains('sheet-open')") and pg.evaluate(STATE) == PAUSED, 'under a sheet they hold still')
    pg.keyboard.press('Escape')
    ok(until(pg, "!document.body.classList.contains('sheet-open')") and until(pg, f"{STATE}==='{RUN}'"), 'and drift again once it closes')
    # a zoom from Today (slow, so it's still on screen when looked at)
    pg.evaluate("MOTION.setSpeed(4)")
    pg.click('.dash [data-zk^="ex:"]')
    ok(pg.locator('.zm').count() == 1 and pg.evaluate("[...document.querySelectorAll('.tgrad i')].every(i=>getComputedStyle(i).animationPlayState==='paused')"),
       'while a zoom is on screen they hold still (the copies too)')
    ok(until(pg, "!document.querySelector('.zm')", 15000), 'the zoom ends')
    pg.click('#barL [aria-label^="Back"]')
    until(pg, "!document.querySelector('.zm')", 15000)
    pg.evaluate("scrollTo(0,0)")  # (Back puts the list where it was, which on this short screen hides them)
    ok(until(pg, f"{STATE}==='{RUN}'"), 'back on Today, they drift again')
    pg.evaluate("MOTION.setSpeed(1)")
    # scrolling: held while it moves, drifting again once it stops; out of view, held until it's back
    # (read from inside the scroll itself: a jump scroll has ended by the time a test could look)
    DURING = "y=>new Promise(r=>{addEventListener('scroll',()=>r(" + STATE + "),{once:true});scrollTo(0,y)})"
    ok(pg.evaluate(DURING, 40) == PAUSED, 'while the page scrolls they hold still')
    ok(until(pg, f"{STATE}==='{RUN}'", 3000), 'and drift again once it stops, still in view')
    pg.evaluate("document.getElementById('app').style.paddingBottom='900px'")  # Q62: Today is shorter; room to scroll the shapes away
    pg.evaluate("scrollTo(0,document.documentElement.scrollHeight)")
    away = until(pg, "document.body.classList.contains('tg-away')&&!document.body.classList.contains('scrolling')", 3000)
    ok(away and pg.evaluate(STATE) == PAUSED, f'scrolled out of view, they stay still (scrolled {pg.evaluate("scrollY")} of {pg.evaluate("document.documentElement.scrollHeight")})')
    pg.evaluate("scrollTo(0,0)")
    ok(until(pg, f"!document.body.classList.contains('tg-away')&&{STATE}==='{RUN}'", 3000), 'back in view, they drift again')
    pg.evaluate("document.getElementById('app').style.paddingBottom=''")
    # Q69 (decision B): a redraw carries the drift on instead of starting again, and 20 s after Today appears they settle
    TIME = "(()=>{const a=document.querySelector('#app .tgrad i').getAnimations()[0];return a.currentTime-(a.effect.getTiming().delay||0)})()"
    SET = "t=>document.querySelectorAll('#app .tgrad i').forEach(i=>i.getAnimations().forEach(a=>a.currentTime=t))"
    pg.evaluate(SET, 6000); pg.evaluate("rerender()")
    t1 = pg.evaluate(TIME)
    ok(6000 <= t1 < 7500 and pg.evaluate(STATE) == RUN, f'Q69: a redraw of Today carries the drift on from where it was ({t1:.0f} ms)')
    ok(not pg.evaluate("document.body.classList.contains('tg-settled')"), 'Q69: before 20 s they still drift')
    pg.evaluate(SET, 19990); pg.evaluate("rerender()")  # (a redraw at 19.99 s looks again 50 ms after 20 s, as the timer would)
    ok(until(pg, f"document.body.classList.contains('tg-settled')&&{STATE}==='{PAUSED}'", 3000), 'Q69: about 20 s after Today appears they settle and hold still')
    pg.evaluate("rerender()")
    t2 = pg.evaluate(TIME)
    ok(pg.evaluate(STATE) == PAUSED and 19990 <= t2 <= 20100, f'Q69: a redraw keeps them still, where they settled ({t2:.0f} ms)')
    pg.evaluate("go(()=>{U.tab='songs';U.view=null})"); pg.wait_for_timeout(100)
    ok(not pg.evaluate("document.body.classList.contains('tg-settled')"), 'Q69: leaving Today lets go of the settle')
    pg.evaluate("go(()=>{U.tab='today';U.view=null})")
    t3 = pg.evaluate(TIME)
    ok(until(pg, f"{STATE}==='{RUN}'", 3000) and t3 < 1500, f'Q69: coming back to Today, they drift again from the start ({t3:.0f} ms)')
    pg.context.close()

    # VS-014's glow
    GLOW = "(()=>{const a=document.querySelector('#app .exglow').getAnimations()[0];return a?{n:a.effect.getTiming().iterations,t:a.currentTime-a.effect.getTiming().delay,s:a.playState}:null})()"
    pg = t.page(b, 390, 844, 'light', touch=True, data=data(), init="try{localStorage.setItem('vocalMotion','1')}catch(e){}")
    pg.evaluate("go(()=>{U.tab='exercises';U.view=null})")
    pg.locator('#app [data-push][data-zk^="ex:"]').first.click()
    ok(until(pg, "!document.querySelector('.zm')&&!!document.querySelector('#app .exglow')", 10000), 'an exercise page with its glow')
    g = pg.evaluate(GLOW)
    ok(g and g['n'] == 3 and g['s'] == 'running', f'the glow pulses three times, not forever ({g})')
    pg.wait_for_timeout(1200)
    pg.evaluate("rerender()")
    g2 = pg.evaluate(GLOW)
    ok(g2 and g2['t'] >= 1100, f'a redraw doesn\'t start it again: it carries on ({g2})')
    d = pg.evaluate("document.querySelector('#app .exglow').getAnimations()[0].effect.getComputedTiming().activeDuration")
    ok(abs(d - 3 * 2800) < 1, f'and ends after 8.4 s ({d})')
    pg.evaluate("exGlowStop()") if not pg.locator('#pPlay').count() else pg.click('#pPlay')
    ok(until(pg, "getComputedStyle(document.querySelector('#app .exglow')).animationPlayState==='paused'", 3000), 'the pattern player starting stops it where it is')
    at = pg.evaluate("parseFloat(getComputedStyle(document.querySelector('#app .exglow')).opacity)")
    pg.evaluate("rerender()")
    ok(pg.evaluate("getComputedStyle(document.querySelector('#app .exglow')).animationPlayState") == 'paused' and
       abs(pg.evaluate("parseFloat(getComputedStyle(document.querySelector('#app .exglow')).opacity)") - at) < 0.02, 'and it stays stopped, in the same place, across a redraw')
    if pg.locator('#pPlay').count(): pg.click('#pPlay')
    # leaving and coming back pulses again
    pg.click('#barL [aria-label^="Back"]')
    until(pg, "!document.querySelector('.zm')", 10000)
    pg.locator('#app [data-push][data-zk^="ex:"]').first.click()
    until(pg, "!document.querySelector('.zm')&&!!document.querySelector('#app .exglow')", 10000)
    g3 = pg.evaluate(GLOW)
    ok(g3 and g3['s'] == 'running' and g3['t'] < 2000, f'opening the page again pulses again ({g3})')
    pg.context.close()


def behind(b, t):
    """Q52 (D21) · The page behind a sheet follows the sheet: it shrinks to 0.94 on the kit's sheet spring with no
    overshoot, and comes back on the sheet's leave timing (the kit's --dur-leave and --ease-accel), in slow motion."""
    ok = t.ok
    pg = t.page(b, 390, 844, data=data(), init=ON)
    quiet(pg)
    SC = "(()=>{const m=new DOMMatrix(getComputedStyle(document.querySelector('.wrap')).transform);return Math.round(m.a*10000)/10000})()"
    TR = "(()=>{const s=getComputedStyle(document.querySelector('.wrap'));return {d:s.transitionDuration,e:s.transitionTimingFunction}})()"
    sq = lambda e: e.replace(' ', '')
    rest = pg.evaluate(TR)
    lv = pg.evaluate("(()=>{const h=getComputedStyle(document.documentElement);return {l:parseFloat(h.getPropertyValue('--dur-leave')),e:h.getPropertyValue('--ease-accel').trim()}})()")
    ok(abs(float(rest['d'][:-1]) * 1000 - lv['l'] * SLOW) < 1 and sq(rest['e']) == sq(lv['e']),
       f'at rest .wrap comes back on the kit sheet\'s leave timing, at the speed ({rest}, {lv})')

    def sample(n=40):
        out = []
        for _ in range(n):
            out.append(pg.evaluate(SC)); pg.wait_for_timeout(30)
        return out
    pg.evaluate("U.calMonth=new Date(new Date().getFullYear(),new Date().getMonth(),1);U.calDay=null;U.sheet='calendar';U.sd={};render()")
    op = pg.evaluate(TR)
    sp = pg.evaluate("(()=>{const h=getComputedStyle(document.documentElement);return {d:parseFloat(h.getPropertyValue('--dur-sheet')),e:h.getPropertyValue('--ease-sheet').trim()}})()")
    # (the browser rewrites a linear() curve's numbers when it computes it, so the easing is checked as the spring's kind)
    ok(abs(float(op['d'][:-1]) * 1000 - sp['d']) < 1 and sp['d'] > 0 and op['e'].startswith('linear(') and sp['e'].startswith('linear('),
       f'opening, .wrap shrinks on the kit\'s sheet spring ({op["d"]}, {sp["d"]} ms)')
    xs = sample()
    ok(min(xs) >= 0.9395 and any(0.945 < x < 0.995 for x in xs) and all(xs[i + 1] <= xs[i] + 0.0005 for i in range(len(xs) - 1)),
       f'it eases down to 0.94 with no overshoot ({xs[:12]}… {xs[-1]})')
    quiet(pg)
    pg.evaluate("U.sheet=null;render()")
    ys = sample(60)
    quiet(pg)
    ys.append(pg.evaluate(SC))
    ok(max(ys) <= 1.0005 and any(0.945 < y < 0.995 for y in ys) and all(ys[i + 1] >= ys[i] - 0.0005 for i in range(len(ys) - 1)) and ys[-1] == 1,
       f'closing, it comes back to full size without passing it ({ys[:12]}… {ys[-1]})')
    pg.context.close()


def run(b, t):
    if wanted('layout'): layout(b, t)
    if wanted('edge'): edge(b, t)
    if wanted('gradient'): gradient(b, t)
    if wanted('push'): push(b, t)
    if wanted('collapse'): collapse(b, t)
    if wanted('status'): status(b, t)
    if wanted('landfit'): landfit(b, t)
    if wanted('rests'): rests(b, t)
    if wanted('behind'): behind(b, t)
