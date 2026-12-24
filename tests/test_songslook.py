"""Q78 Songs in the new look: the A to Z strip and By artist, the covers on iPad and Mac, the song page's head, one song
colour carried through Takes, the player and the floating window, New song's two ways in, Sheet music read (the first line
and your voice), the nav bar's put-away search field with no blur, and text at 4.5:1 on every one of them in every song
colour, light and dark. Set VS_SONGSLOOK=strip,page,read,field,contrast to run only those."""
import os
from harness import with_song_practice, until, settle
from test_batch12 import wav_take, lyric_song
from test_melody import START

LAUNCH_ARGS = ['--autoplay-policy=no-user-gesture-required']
_only = [x for x in os.environ.get('VS_SONGSLOOK', '').split(',') if x]
NAMES = ['Amber Road', 'Blue Hour', 'Cold Tea', 'Dance Again', 'Early Train', 'Far Away', 'Glass Boat', 'Half a Mile', 'Iron Gate', 'June', 'Kites', 'Lantern', 'Morning', 'Night Bus', '99 Doors']
MANY = """names=>{const by=['Zed','Ada','Moss',''];D.songs=names.map((n,i)=>({id:'n'+i,name:n,artist:by[i%4],order:[],secs:{},added:1e12+i}));save();
  sgp().sort='az';go(()=>{U.tab='songs';U.view=null})}"""
SORT = "v=>{SG_ACT.sgSetSort(null,v);}"
# every piece of text on screen with less contrast than it needs: its colour over the colours under it, see-through ones laid
# over each other. Text over a picture, on glass, faded for effect (a line you aren't on) or switched off is left out
LOW = r"""()=>{const P=c=>{let m=c.match(/^color\(srgb ([\d.e-]+) ([\d.e-]+) ([\d.e-]+)(?: \/ ([\d.]+))?/);if(m)return [m[1]*255,m[2]*255,m[3]*255,m[4]==null?1:+m[4]];
   m=c.match(/[\d.]+/g).map(Number);return [m[0],m[1],m[2],m[3]==null?1:m[3]]},
  on=(a,b)=>[0,1,2].map(i=>a[i]*a[3]+b[i]*(1-a[3])).concat(1),
  L=c=>{const f=v=>{v/=255;return v<=.03928?v/12.92:((v+.055)/1.055)**2.4};return .2126*f(c[0])+.7152*f(c[1])+.0722*f(c[2])},bad=[],seen=new Set();let n=0;
  const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);
  for(let t;t=w.nextNode();){const e=t.parentElement;if(!t.textContent.trim()||!e||seen.has(e)||e.closest('script,style,svg,option,#side,#bar,#dock,.pk-toast,.glass,[disabled],[aria-hidden=true],[hidden]'))continue;seen.add(e);
   const r=e.getBoundingClientRect(),cs=getComputedStyle(e);if(!r.width||!r.height||cs.visibility!=='visible')continue;
   let faded=false,lay=[];for(let a=e;a;a=a.parentElement){const s=getComputedStyle(a);if(+s.opacity<1||s.filter!=='none')faded=true;let c=P(s.backgroundColor);if(a.classList.contains('flood'))c=P(getComputedStyle(a,'::before').backgroundColor);if(c[3])lay.push(c);if(c[3]>=.999)break}
   if(faded)continue;let bg=P(getComputedStyle(document.documentElement).backgroundColor);if(!bg[3])bg=[255,255,255,1];for(const c of lay.reverse())bg=on(c,bg);
   const fg=on(P(cs.color),bg),a=L(fg),b=L(bg),k=(Math.max(a,b)+.05)/(Math.min(a,b)+.05);n++;if(k<4.5)bad.push(t.textContent.trim().slice(0,24)+' ['+(e.className||e.tagName)+'] '+k.toFixed(2))}
  return [n,bad]}"""


def strip(b, t):
    ok = t.ok
    pg = t.page(b, touch=True)
    pg.evaluate(MANY, NAMES); pg.wait_for_timeout(200)
    heads = pg.evaluate("[...document.querySelectorAll('#slist .azh')].map(h=>h.textContent)")
    ok(heads[0] == 'A' and heads[-1] == '#' and len(heads) == 15, f'By title: a letter over each group, # last ({heads})')
    ok(pg.locator('#slayer .az i').count() == 27 and pg.get_attribute('#slayer .az', 'data-own-gesture') is not None, 'a long list has the A to Z strip, with its own gesture')
    r = pg.evaluate("(()=>{const i=[...document.querySelectorAll('.az i')],b=x=>x.getBoundingClientRect(),z=document.querySelector('.az');return [b(z).left+10,b(i[0]).top,b(i[26]).bottom,b(z).right]})()")
    row = pg.evaluate("Math.max(...[...document.querySelectorAll('#slist .rowc')].map(x=>x.getBoundingClientRect().right))")
    ok(r[3] <= 390 and row <= r[3] - 24 + 1, f'the rows end before it ({row:.0f} and {r[3] - 24:.0f})')
    at = lambda l: r[1] + (r[2] - r[1]) * ((ord(l) - 65) + 0.5) / 27
    pg.mouse.move(r[0], at('A')); pg.mouse.down(); pg.mouse.move(r[0], at('K'), steps=4)
    st = pg.evaluate("[scrollY,document.querySelector('.azb').textContent,document.querySelector('.az i.on').textContent,document.querySelector('.az').getAttribute('aria-valuetext'),document.querySelector('.azh[data-l=K]').getBoundingClientRect().top-document.getElementById('bar').getBoundingClientRect().bottom]")
    ok(st[0] > 0 and st[1:4] == ['K', 'K', 'K'] and abs(st[4] - 8) < 3, f'sliding to K jumps there, with the letter beside the finger ({st})')
    pg.mouse.move(r[0], at('X')); ok(pg.inner_text('.azb') == '#', 'a letter with no songs takes the next that has some')
    pg.mouse.up(); pg.wait_for_timeout(100)
    ok(pg.locator('.az.drag, #slist.scrub').count() == 0, 'letting go puts the letter away')
    pg.evaluate("scrollTo(0,0)"); ok(until(pg, "['','Top'].includes(document.querySelector('.az').getAttribute('aria-valuetext'))||document.querySelector('.az').getAttribute('aria-valuetext')==='A'"), 'scrolling moves its letter')
    # By artist
    pg.click('#hdrsort'); pg.wait_for_timeout(250); pg.click('#sortmenu [data-v=artist]'); pg.wait_for_timeout(250)
    a = pg.evaluate("[[...document.querySelectorAll('#slist .azh')].map(h=>h.textContent),D.songs.length&&sgp().sort]")
    ok(a == [['A', 'M', 'Z', 'No artist'], 'artist'], f'By artist groups by the artist, songs with none last ({a})')
    pg.click('#hdrsort'); pg.wait_for_timeout(250); pg.click('#sortmenu [data-v=recent]'); pg.wait_for_timeout(250)
    ok(pg.locator('.az').count() == 0 and pg.locator('#slist .azh').count() == 0, 'by when they were practised there are no letters and no strip')
    pg.evaluate("n=>{D.songs=D.songs.slice(0,n);save();SG_ACT.sgSetSort(null,'az');rerender()}", 6); pg.wait_for_timeout(150)
    ok(pg.locator('.az').count() == 0, 'nor on a short list')
    pg.context.close()
    # covers across the page on iPad and Mac
    for nm, w, h in (('iPad', 820, 1180), ('Mac', 1440, 900)):
        pg = t.page(b, w, h, ua=None if nm == 'Mac' else 'Mozilla/5.0 (iPad; CPU OS 18_0 like Mac OS X)')
        pg.evaluate(MANY, NAMES); pg.wait_for_timeout(200)
        g = pg.evaluate("[...document.querySelectorAll('#slist .srow')].map(r=>r.getBoundingClientRect()).filter((r,i,a)=>r.top===a[0].top).length")
        ok(pg.locator('.az').count() == 1 and pg.evaluate("document.documentElement.scrollWidth<=innerWidth") and pg.evaluate("!document.querySelector('.sgcol,.sgpane')"),
           f'{nm}: covers across the page with the strip, no list beside a song (D27; {g} in the first row)')
        pg.context.close()


def page(b, t):
    ok = t.ok
    pg = t.page(b, data=with_song_practice(), touch=True)
    sid = lyric_song(pg); pg.evaluate(wav_take(4), ['a1', sid, None, 9])
    until(pg, "!!TAKE.peaks('a1')", 10000)
    pg.evaluate("id=>openSong(id)", sid); settle(pg)
    c = pg.evaluate("songCol(U.songId)")
    ok(pg.locator('#app .flood voice-ribbon[place=songPage]').count() == 1 and pg.evaluate("c=>document.body.classList.contains(c)", c), f'a song’s page is headed by its ribbon, in its colour ({c})')
    pg.evaluate("id=>TAKE.openAt(id)", 'a1'); settle(pg)
    ok(pg.locator('#app .flood voice-ribbon[place=takePage]').count() == 1 and pg.evaluate("c=>document.body.classList.contains(c)", c), 'its take’s page has the take’s sound wave, in the song’s colour')
    pg.click('#app #tkPP'); pg.wait_for_function("!!player&&!player.paused", timeout=5000); pg.wait_for_timeout(300)
    ok(pg.locator('#app #tkPP').get_attribute('aria-label').startswith('Pause') and until(pg, "parseFloat(document.querySelector('#tkWave voice-ribbon').style.getPropertyValue('--p'))>0"), 'played, the wave fills as it goes')
    pg.evaluate("go(()=>{U.tab='today';U.view=null})"); settle(pg)
    fw = pg.evaluate("(()=>{const f=document.getElementById('fw');return [f.classList.contains('fwsong'),[...f.classList].filter(c=>c.startsWith('c-')).join(),f.querySelectorAll('voice-ribbon[place=songMini]').length,f.offsetWidth,f.offsetHeight]})()")
    ok(fw[:3] == [True, c, 1], f'its floating window is the song’s colour with its ribbon ({fw})')
    pg.evaluate("stopPlayback()"); settle(pg)
    pg.evaluate("newSession();go(()=>{U.tab='songs';U.view=null})"); settle(pg)
    ok(pg.evaluate("FW.shown") == 'session' and pg.locator('#fw.fwsong, #fw voice-ribbon').count() == 0, 'a session’s window stays as it was: nothing of the song’s carries over')
    pg.evaluate("X=null;saveDraft();go(()=>{U.tab='songs';U.view=null})"); settle(pg)
    pg.evaluate("SG_ACT.sgNew()"); pg.wait_for_timeout(300)
    ok(pg.locator('.sheet .sgway').count() == 2 and pg.evaluate("document.querySelector('.sgway voice-ribbon').innerHTML.includes('<svg')"), 'New song’s two ways in are tiles side by side')
    pg.context.close()


def read(b, t):
    ok = t.ok
    pg = t.page(b, data=with_song_practice())
    def go(name):
        pg.evaluate("go(()=>{U.tab='songs';U.view='lyr';U.songId='g_1';U.sheet=null;U.sd={}})"); pg.evaluate(START, [name, {'id': 'g_1'}, None, True])
        for _ in range(4):
            until(pg, "['melRead','melTitle','melSame','melReplace'].includes(U.sheet)", 20000)
            s = pg.evaluate("U.sheet")
            if s == 'melRead': break
            pg.evaluate({'melTitle': "SG_ACT.melTitleHere()", 'melSame': "SG_ACT.melSameGo()", 'melReplace': "SG_ACT.melReplaceYes()"}.get(s, '0'))
        pg.wait_for_timeout(150)
        return ' '.join(pg.inner_text('.sheet').split())
    x = go('rain-on-the-ferry.pdf')
    ok('First line, as it was read' in x and '3 flats: E♭ major or C minor · 4/4 · 8 bars, every bar adds up' in x, 'Sheet music read: the first line, its key, time and bars')
    n = pg.evaluate("[document.querySelectorAll('.rline ellipse').length,document.querySelector('.rline').getAttribute('aria-label')]")
    ok(n[0] >= 5 and str(n[0]) in n[1], f'its notes are drawn on a staff ({n})')
    ok('E♭4 to C5. Most of it sits' in x and pg.locator('.kboard .kbv').count() == 0 and pg.locator('.kboard .on').count() > 5 and 'Your voice isn’t set' in x, 'the song’s notes on a keyboard, and it says when your voice isn’t set')
    pg.evaluate("D.prefs.pat=Object.assign(D.prefs.pat||{},{voice:{lo:45,hi:66,bridge:{lo:61,hi:64}}});save();rerender()"); pg.wait_for_timeout(150)
    x = ' '.join(pg.inner_text('.sheet').split())
    ok('C5 is above your top' in x and 'in your bridge' in x and pg.locator('.kboard .kbv').count() == 1 and pg.locator('.kboard .kbr').count() == 1, 'against your voice: what’s outside it, and your bridge')
    pg.click('.sheet [data-a=melOct][data-v="-1"]'); pg.wait_for_timeout(150)
    ok('E♭3 to C4. It sits inside your voice' in ' '.join(pg.inner_text('.sheet').split()), 'Lower moves it an octave down and says so')
    x = go('night-bus-home.pdf')
    ok('No sharps or flats' in x and 'every bar adds up' not in x and 'To check' in x, 'a print with bars to check lists them instead')
    pg.context.close()


def field(b, t):
    """The nav bar's search field while it's put away has no glass for the phone to blur; open, it's the kit's glass as before."""
    ok = t.ok
    pg = t.page(b, touch=True)
    BL = "(()=>{const c=getComputedStyle(document.querySelector('.findrow .pk-search-field'));return [c.backdropFilter,c.opacity]})()"
    a = pg.evaluate(BL)
    ok(a == ['none', '0'], f'on Today the hidden search field has no blur, and doesn’t show ({a})')
    pg.click('[data-a=tab][data-v=find]'); settle(pg)
    a = pg.evaluate(BL)
    ok('blur' in a[0] and a[1] == '1', f'on Search it’s glass again ({a})')
    pg.click('[data-a=tab][data-v=songs]') if pg.locator('[data-a=tab][data-v=songs]:visible').count() else pg.evaluate("go(()=>{U.tab='songs';U.view=null})")
    settle(pg); ok(pg.evaluate(BL) == ['none', '0'], 'and none once you leave')
    pg.context.close()


def contrast(b, t):
    ok = t.ok
    for sc in ('light', 'dark'):
        pg = t.page(b, sc=sc, data=with_song_practice())
        sid = lyric_song(pg); pg.evaluate("n=>{n.forEach((x,i)=>D.songs.push({id:'n'+i,name:x,artist:'Ada',order:[],secs:{}}));save()}", NAMES)
        pg.evaluate(wav_take(4), ['a1', sid, None, 9]); pg.evaluate(wav_take(3), ['a2', sid, None, 3])
        pg.evaluate("id=>{songById(id).takeNotes={a2:{comments:[{t:1,text:'Open here'}]}};songById(id).timing={len:60,slots:{}};save()}", sid)
        until(pg, "!!TAKE.peaks('a1')&&!!TAKE.peaks('a2')", 10000)
        low, seen = [], 0
        def look(where):
            nonlocal seen
            pg.wait_for_timeout(60); n, bad = pg.evaluate(LOW); seen += n; low.extend(where + ': ' + x for x in bad)
        pg.evaluate("go(()=>{U.tab='songs';U.view=null})"); look('Songs')
        pg.evaluate("SG_ACT.sgNew()"); look('New song'); pg.evaluate("U.sheet=null;rerender()")
        # each of the five song colours: the song's colour is worked out from its id, so it's put in its place here
        for i, c in enumerate(pg.evaluate("SONG_COLS")):
            paint = f"(()=>{{const b=document.body.classList;SONG_COLS.forEach(x=>b.remove('c-'+x));b.add('c-{c}')}})()"
            for nm, js in (('song page', f"openSong('{sid}')"), ('Song controls', "SG_ACT.ckGrid()"), ('Takes', f"U.sheet=null;TAKE.open('{sid}')"),
                           ('take', "TAKE.openAt('a2')"), ('check timing', f"go(()=>{{U.tab='songs';U.view='ckCheck';U.songId='{sid}'}})")):
                pg.evaluate(js); pg.wait_for_timeout(60); pg.evaluate(paint); look(f'{c} {nm}')
        ok(seen > 300 and not low, f'{sc}: every word on Songs, New song, the song page, its controls, Takes, a take and Check timing is at least 4.5:1 in all five song colours ({seen} read; {sorted(set(low))[:12]})')
        pg.context.close()


def run(b, t):
    for f in (strip, page, read, field, contrast):
        if not _only or f.__name__ in _only: f(b, t)
