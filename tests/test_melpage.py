"""Q47 · Songs: Sheet Music Guide and Views. The Sheet music page (VS-108): a song's score as dots or as the print's own
lines, the guide playing the vocal line, a loop in bars, the speed, and the starting note in one tap.

The prints are the made-up tunes from tools/make_melody_fixtures.py (tests/fixtures/melody/): no real music.
Parts (VS_MELPAGE=page,guide,taps,loop,sheet,drawn,follow,screens):
- page: the Song page row opens VS-108 (and zooms from its card); the top bar's circle opens VS-099; Back returns to the
  Song page; the dots view has a line per few bars, bar numbers, flagged bars shaded, muted notes hollow, unsure marked;
  the bars stepper; a song with no score; the written line as 10 ms points (H35)
- guide: Play starts the guide under NOW kind 'melody' and its notes come from the pattern player's output (scheduled,
  muted notes silent); Pause keeps the place; leaving the page, hiding the app or another sound stops it (H2, H28);
  the speed steps along PAT's stops and is kept on this device (H12)
- taps: a bar plays from there; a dot sounds its note when stopped and jumps while playing (H15); give me my note when
  stopped (PAT.tone) and while playing (the guide's own bus, nothing stops)
- loop: Loop on the line, the guide wrapping inside it, Change by tapping two bars, off and on again, saved on the score
  (H14) and never on the track player's sg.loop
- sheet: the print's lines cut again from the kept print (decision 22), a button per bar on its line, the playhead on the
  bar, the fallback on the page when pdf.js won't load in the Worker, Print not on this iPhone, only lines near the
  screen decoded (H47)
- drawn (Q57): a score PDF's lines drawn from the PDF on the page at the view's width × the pixel ratio, a button per
  bar in order on its line, a tap plays from there, the playhead in its bar, at 375 px and on iPad, light and dark
- follow (Q86): Sheet's pictures change with the print; a playing guide takes a new octave or tempo at once and stops
  when its sheet is replaced; a start, a jump or a loop inside a held note sounds its rest
- screens: VS-108 at 375 px and on iPad, light and dark, with Reduce Motion; the transport in the dock"""
import os, json
from harness import ready, until, settle, OUT
from test_melody import read_save, fresh

PARTS = set((os.environ.get('VS_MELPAGE') or 'page,guide,taps,loop,sheet,drawn,follow,screens').split(','))
SONG = "go(()=>{U.tab='songs';U.view='lyr';U.songId='g_1';U.sheet=null})"
OPEN = "TRACK.open('g_1',{view:'notes'})"  # Q64: the song player on Notes (VS-108 merged into VS-010)
MEL = "U.view==='trk'&&TRACK.view()==='notes'"
# a made-up score with no print: 8 bars of 4/4, two notes a beat, one muted and one unsure
SCORE = """async()=>{const n=[];for(let b=0;b<8;b++)for(let k=0;k<8;k++)n.push({tick:b*1920+k*240,len:240,midi:60+((b+k)%7)});
  n[3].flag='jump';n[5].flag='unsure';
  const bars=[];for(let b=0;b<8;b++)bars.push({tick:b*1920,len:1920,n:b+1,ln:Math.floor(b/4),x0:100+(b%4)*500,x1:600+(b%4)*500});
  bars[6].f=['numbers'];
  await MELODY._put('g_1',{v:1,rev:1,at:5,tempo:120,time:[4,4],key:0,octave:0,shift:0,bars,notes:n,rests:[],anchors:[],loop:null,ug:{id:'77'}},0);
  const sg=songById('g_1');sg.ext=Object.assign({},sg.ext,{melody:{ug:'77',at:5}});save();await MELODY._reloadAll();rerender()}"""
# count the notes the guide sends to the pattern player's output
SPY = """(()=>{window.__notes=[];const g=PAT.guide,o=g.note;g.note=function(m,t,d,b,v){window.__notes.push({m,t,d});return o.apply(this,arguments)}})()"""
TONES = """(()=>{window.__tones=[];const o=PAT.tone;PAT.tone=function(m){window.__tones.push(m);return o.apply(this,arguments)}})()"""
ST = 'MELPLAY.state()'


from test_track import ROW

def page_with_score(t, b, **kw):
    pg = fresh(t, b, **kw)
    pg.evaluate(SCORE)
    pg.evaluate(SONG)
    return pg


def run(b, t):
    if 'page' in PARTS:
        pg = page_with_score(t, b)
        row = pg.locator('[data-a="trkOpen"]')
        t.ok(row.count() == 1 and row.get_attribute('data-zk') == 'trk:g_1' and 'Sheet music' in pg.evaluate(ROW, 'g_1'), 'the Song page has one door to the track and sheet music, which zooms from its button; iPad’s row names the sheet music (Q64, Q96)')
        row.click()
        t.ok(until(pg, MEL + "&&document.querySelector('#app').dataset.screen==='VS-010'"), 'the row opens the song player on Notes when there’s only sheet music (VS-010)')
        t.ok(pg.evaluate("document.querySelector('.mpsub').textContent").startswith('Sheet music'), 'the page says Sheet music under the song\'s title')
        n = pg.evaluate("document.querySelectorAll('#mpBody .mpln').length")
        t.ok(n == 4, 'the dots view draws a line every 2 bars on an iPhone (8 bars, 4 lines): %s' % n)
        t.ok(pg.evaluate("[...document.querySelectorAll('.mpln:first-child .pt')].map(x=>x.textContent).join(',')") == '1,2', 'each line is labelled with its bar numbers')
        t.ok(pg.evaluate("document.querySelectorAll('.mpbarbg.flag').length") >= 1, 'a flagged bar is shaded')
        t.ok(pg.evaluate("document.querySelectorAll('.mpn.muted').length") == 1, 'a muted note is drawn hollow')
        t.ok(pg.evaluate("document.querySelectorAll('.mpn.unsure').length") == 1, 'an unsure note is marked')
        t.ok(pg.evaluate("document.querySelectorAll('.mpn').length") == 64, 'every note is drawn')
        pg.click('[data-a="mpZoom"][data-v="1"]')
        t.ok(pg.evaluate("document.querySelectorAll('#mpBody .mpln').length") == 3 and pg.evaluate("sgp().melBars") == 3, 'More bars a line: 3 a line, kept on this device')
        pg.click('[data-a="mpZoom"][data-v="-1"]')
        pg.click('#barR [data-a="trkMenu"]')
        t.ok(until(pg, "U.sheet==='trkMenu'&&document.querySelector('#layer [data-screen=\"VS-066\"]')&&document.querySelector('#layer .hubgh')"), 'the one ⋯ opens VS-066 with the score\'s settings in its Sheet music group (Q64)')
        pg.evaluate("U.sheet=null;U.sd={};rerender()")
        pts = pg.evaluate("(()=>{const s=MELODY.get('g_1');const p=MELODY.points(s,3840,5760);let gap=0;for(let i=1;i<p.length;i++)gap=Math.max(gap,p[i].t-p[i-1].t);return {n:p.length,gap}})()")
        t.ok(pts['gap'] <= 0.0101 and pts['n'] > 180, 'the written line is a point every 10 ms inside notes, with no gaps between joined notes (H35): %s' % pts)
        pg.click('#barL [data-a="trkBack"]')
        t.ok(until(pg, "U.view==='lyr'"), 'Back returns to the Song page')
        pg.evaluate("if(!songById('g_2')){D.songs.push({id:'g_2',name:'Second',added:Date.now()});save()}")
        pg.evaluate("go(()=>{U.tab='songs';U.view='mel';U.songId='g_2';U.sheet=null})")
        t.ok(until(pg, MEL) and pg.locator('#app [data-a="melAdd"]').count() == 1 and 'Add sheet music' in pg.inner_text('#app'),
             'the old Sheet music page’s address lands on Notes; a song with no score says Add sheet music (Q64) (%s)' % pg.evaluate("[U.view,TRACK.view(),document.querySelector('#app').innerText.slice(0,160)]"))
        pg.close()

    if 'guide' in PARTS:
        pg = page_with_score(t, b)
        pg.evaluate(OPEN)
        until(pg, MEL)
        pg.evaluate(SPY)
        pg.click('#mpPP')
        t.ok(until(pg, ST + ".on&&NOW.kind()==='melody'"), 'Play starts the guide under NOW kind melody')
        t.ok(until(pg, "window.__notes.length>=3", 3000), 'its notes go to the pattern player\'s output, scheduled ahead')
        t.ok(pg.evaluate("document.querySelector('#mpPP').dataset.on") == 'true', 'the play button turns to Pause in place')
        t.ok(until(pg, ST + ".tick>500", 3000), 'the playhead moves through the score')
        t.ok(pg.evaluate("parseFloat(getComputedStyle(document.querySelector('#mpHead')).opacity)") == 1, 'the playhead shows on its line')
        until(pg, ST + ".tick>1000", 3000)
        gaps = pg.evaluate("(()=>{const a=window.__notes.map(x=>x.t);const t0=a[0];return a.map(x=>Math.round((x-t0)*100)/100).slice(0,7)})()")
        t.ok(0.75 not in gaps and 0.5 in gaps and 1.0 in gaps, 'a muted note stays silent (the 4th, a jump), the notes around it play: %s' % gaps)
        pg.click('#mpPP')
        t.ok(until(pg, "!" + ST + ".on") and pg.evaluate(ST + ".pos.g_1") > 0, 'Pause stops it and keeps the place')
        at = pg.evaluate(ST + ".pos.g_1")
        pg.click('#mpPP')
        t.ok(until(pg, ST + ".on") and pg.evaluate(ST + ".tick") >= at - 5, 'Play carries on from there')
        pg.evaluate("PAT.tone(60)")
        t.ok(until(pg, "!" + ST + ".on"), 'another sound starting stops the guide')
        pg.click('#mpPP')
        until(pg, ST + ".on")
        pg.evaluate("Object.defineProperty(document,'hidden',{configurable:true,get:()=>true});document.dispatchEvent(new Event('visibilitychange'));Object.defineProperty(document,'hidden',{configurable:true,get:()=>false})")
        t.ok(until(pg, "!" + ST + ".on"), 'hiding the app stops the guide')
        pg.click('#mpPP')
        until(pg, ST + ".on")
        pg.click('#barL [data-a="trkBack"]')
        t.ok(until(pg, "U.view==='lyr'&&" + ST + ".on&&NOW.kind()==='melody'&&fwPick()&&fwPick().id==='melody'"), 'leaving the song player, the guide keeps playing in the floating window (Q64)')
        pg.evaluate("MELPLAY.stop()")
        t.ok(until(pg, "!" + ST + ".on&&(!fwPick()||fwPick().id!=='melody')"), 'stopping it closes its window')
        pg.evaluate(OPEN)
        until(pg, MEL)
        sp0 = pg.evaluate(ST + ".speed")
        pg.evaluate("TRACK.setSpeed(0.8)")
        t.ok(sp0 == 1 and pg.evaluate(ST + ".speed") == 0.8 and pg.inner_text('#hubSpd') == '0.8×', 'the speed pill follows the pattern player\'s stops: 1× to 0.8× (H12, Q64)')
        t.ok(pg.evaluate("JSON.parse(localStorage.getItem('vocalSongPrefs')).hubSpeed") == 0.8, 'the speed is kept on this device, one speed for both views (hubSpeed)')
        pg.click('#mpPP')
        until(pg, ST + ".on")
        t.ok(abs(pg.evaluate(ST + ".tps") - 480 * 2 * 0.8) < 0.01, 'the guide plays at 0.8× (ticks a second)')
        pg.evaluate("TRACK.setSpeed(0.9)")
        t.ok(until(pg, "Math.abs(" + ST + ".tps-480*2*0.9)<0.01") and pg.evaluate(ST + ".on"), 'a new speed while playing carries on at it')
        pg.click('#mpPP')
        pg.close()

    if 'taps' in PARTS:
        pg = page_with_score(t, b)
        pg.evaluate(OPEN)
        until(pg, MEL)
        pg.evaluate(SPY + ';' + TONES)
        pg.evaluate("document.querySelector('.mpbarbg[data-v=\"2\"]').dispatchEvent(new MouseEvent('click',{bubbles:true}))")
        t.ok(until(pg, ST + ".on") and pg.evaluate(ST + ".tick") >= 3840, 'tapping a bar plays from there (bar 3)')
        pg.evaluate("document.querySelector('[data-a=\"mpDot\"][data-v=\"40\"] .mphit').dispatchEvent(new MouseEvent('click',{bubbles:true}))")
        t.ok(until(pg, ST + ".on&&" + ST + ".tick>=9600&&" + ST + ".tick<11000") and pg.evaluate("window.__tones.length") == 0, 'a dot tapped while playing jumps there; nothing else sounds and it keeps playing (H15)')
        n0 = pg.evaluate("window.__notes.length")
        pg.click('[data-a="mpMy"]')
        t.ok(pg.evaluate(ST + ".on") and pg.evaluate("window.__notes.length") > n0 and pg.evaluate("window.__tones.length") == 0, 'Give me my note while playing sounds on the guide\'s own bus and nothing stops')
        pg.click('#mpPP')
        until(pg, "!" + ST + ".on")
        pg.evaluate("document.querySelector('[data-a=\"mpDot\"][data-v=\"9\"] .mphit').dispatchEvent(new MouseEvent('click',{bubbles:true}))")
        t.ok(pg.evaluate("window.__tones") == [pg.evaluate("MELODY.get('g_1').notes[9].midi")] and pg.evaluate(ST + ".pos.g_1") == 1920 + 240, 'a dot tapped when stopped sounds its note and moves the playhead there')
        pg.click('[data-a="mpMy"]')
        t.ok(len(pg.evaluate("window.__tones")) == 2 and pg.evaluate("window.__tones[1]") == pg.evaluate("MELODY.get('g_1').notes[9].midi"), 'Give me my note when stopped plays the next note from the playhead')
        pg.evaluate("document.querySelector('[data-a=\"mpDot\"][data-v=\"3\"] .mphit').dispatchEvent(new MouseEvent('click',{bubbles:true}))")
        t.ok(len(pg.evaluate("window.__tones")) == 2 and 'misread' in ' '.join(pg.evaluate("window.__toasts||[]")), 'a muted dot stays silent and says why')
        pg.close()

    if 'loop' in PARTS:
        pg = page_with_score(t, b)
        pg.evaluate("songById('g_1').loop=null;save()")
        pg.evaluate(OPEN)
        until(pg, MEL)
        pg.click('#mpLoopB')
        t.ok(until(pg, "(MELODY.get('g_1').loop||{}).on===true"), 'Loop turns on a loop')
        L = pg.evaluate("MELODY.get('g_1').loop")
        t.ok(L['from'] == 0 and L['to'] == 3840, 'over the line the playhead is on (bars 1–2): %s' % L)
        t.ok(until(pg, "document.querySelector('.mploop.on')&&document.querySelector('#mpLoopB.on')"), 'the strip says Looping and the button lights')
        t.ok(pg.evaluate("songById('g_1').loop") is None, 'the track player\'s loop is never touched (H14)')
        pg.evaluate("TRACK.setSpeed(2,true)")
        pg.click('#mpPP')
        until(pg, ST + ".on")
        t.ok(until(pg, "window.__wrapped=(window.__wrapped||0)+(" + ST + ".tick<500&&window.__lastT>3000?1:0),window.__lastT=" + ST + ".tick,window.__wrapped>0", 6000), 'the guide wraps back to the loop\'s start')
        t.ok(pg.evaluate(ST + ".tick") < 3840, 'and stays inside the loop')
        pg.click('#mpPP')
        pg.click('[data-a="mpPick"]')
        t.ok(until(pg, "document.querySelector('.mploop.picking')"), 'Change asks for the first bar')
        pg.evaluate("document.querySelector('.mpbarbg[data-v=\"4\"]').dispatchEvent(new MouseEvent('click',{bubbles:true}))")
        t.ok(until(pg, "document.querySelector('.mpbarbg.picked')") and 'last bar' in pg.inner_text('.mploop'), 'then its last bar, with the first one marked')
        pg.evaluate("document.querySelector('.mpbarbg[data-v=\"6\"]').dispatchEvent(new MouseEvent('click',{bubbles:true}))")
        t.ok(until(pg, "MELODY.get('g_1').loop.from===7680&&MELODY.get('g_1').loop.to===13440"), 'the loop is now bars 5–7, saved on the score')
        t.ok(until(pg, "document.querySelector('.mploop').textContent.includes('5–7')"), 'the strip names the bars')
        pg.click('#mpLoopB')
        t.ok(until(pg, "MELODY.get('g_1').loop.on===false&&document.querySelector('.mploop:not(.on)')"), 'Loop again turns it off, kept for next time')
        pg.click('#mpLoopB')
        t.ok(until(pg, "MELODY.get('g_1').loop.on===true&&MELODY.get('g_1').loop.from===7680"), 'and on again over the same bars')
        pg.evaluate("location.reload()")
        ready(pg)
        until(pg, "MELODY.loaded()")
        t.ok(pg.evaluate("MELODY.get('g_1').loop.from") == 7680, 'the loop is still there after a relaunch')
        pg.close()

    if 'sheet' in PARTS:
        pg = fresh(t, b)
        t.ok(read_save(pg, 'rain-on-the-ferry.pdf'), 'a print read onto the song')
        t.ok(pg.evaluate("MELODY.get('g_1').bars.every(b=>Number.isInteger(b.pi))"), 'each bar keeps the picture it\'s on (pi)')
        pg.evaluate(OPEN)
        until(pg, MEL)
        pg.click('[data-a="mpView"][data-v="sheet"]')
        t.ok(pg.evaluate("sgp().melView") == 'sheet', 'the view is kept on this device')
        t.ok(until(pg, ST + ".sheet.state==='ready'&&document.querySelectorAll('.mpsheet .mpimg').length>0", 20000), 'the sheet view cuts the print\'s lines again and shows them')
        nb = pg.evaluate("document.querySelectorAll('.mpsheet .mpbar').length")
        t.ok(nb == pg.evaluate("MELODY.get('g_1').bars.length"), 'a button per bar, on its line: %s' % nb)
        t.ok(until(pg, "[...document.querySelectorAll('.mpsheet img')].some(i=>i.getAttribute('src'))"), 'the lines on screen are decoded')
        pg.evaluate("document.querySelector('.mpbar[data-v=\"2\"]').dispatchEvent(new MouseEvent('click',{bubbles:true}))")
        t.ok(until(pg, ST + ".on"), 'tapping a bar on the print plays from there')
        t.ok(until(pg, "parseFloat(document.querySelector('#mpHead').style.opacity)===1"), 'the playhead sits on the print')
        pg.click('#mpPP')
        # the fallback: pdf.js on the page
        pg.evaluate("MELODY._cutOpt({nopdf:true});SG_ACT.mpView(document.querySelector('[data-a=mpView][data-v=dots]'),'dots')")
        pg.evaluate("go(()=>{U.view='lyr'})")
        pg.evaluate("go(()=>{U.view='mel';U.songId='g_1'})")
        t.ok(pg.evaluate("MELODY.cut('g_1').then(l=>l&&l.length)") > 0, 'when pdf.js won\'t load in the Worker, the page cuts the lines itself')
        pg.evaluate("MELODY._cutOpt(null)")
        pg.evaluate("async()=>{await MELODY.removePrints()}")
        pg.evaluate("go(()=>{U.view='lyr'})")
        pg.evaluate("Object.assign(sgp(),{melView:'sheet'});saveSGP();go(()=>{U.view='mel';U.songId='g_1'})")
        t.ok(until(pg, "document.querySelector('#app').textContent.includes('Print not on '+thisDev())"), 'with the print removed: Print not on this iPhone, and the dots still play')
        pg.close()

    if 'drawn' in PARTS:
        # Q57 a score PDF's lines are drawn from the PDF on the page (page.render), at the view's width × the pixel ratio
        for (w, h, sc, name) in [(375, 812, 'light', '375-light'), (375, 812, 'dark', '375-dark'), (820, 1180, 'light', 'ipad'), (820, 1180, 'dark', 'ipad-dark')]:
            pg = fresh(t, b, w=w, h=h, sc=sc)
            pg.evaluate("songById('g_1').name='Lantern Walk';save()")
            t.ok(read_save(pg, 'score-lantern-walk.pdf'), f'{name}: a score PDF read onto the song')
            pg.evaluate("Object.assign(sgp(),{melView:'sheet'});saveSGP()")
            pg.evaluate(OPEN)
            until(pg, MEL)
            t.ok(until(pg, ST + ".sheet.state==='ready'&&document.querySelectorAll('.mpsheet .mpimg').length===2", 20000), f'{name}: each of its 2 lines is drawn from the PDF')
            t.ok(until(pg, "[...document.querySelectorAll('.mpsheet img')].every(i=>i.complete&&i.naturalWidth>0)"), f'{name}: and shown')
            iw = pg.evaluate("Math.max(...[...document.querySelectorAll('.mpsheet img')].map(i=>i.naturalWidth))")
            cw = pg.evaluate("document.querySelector('#mpBody').clientWidth*devicePixelRatio")
            t.ok(abs(iw - cw) <= 2, f'{name}: drawn at the view\'s width × the pixel ratio ({iw} for {cw})')
            nb = pg.evaluate("document.querySelectorAll('.mpsheet .mpbar').length")
            t.ok(nb == pg.evaluate("MELODY.get('g_1').bars.length"), f'{name}: a button per bar, on its line ({nb})')
            # the bar buttons sit between the line's bar lines: bar 2 starts right of bar 1, inside the picture
            bx = pg.evaluate("[...document.querySelectorAll('.mpsheet .mpimg[data-pi=\"0\"] .mpbar')].map(e=>[e.offsetLeft,e.offsetWidth,e.parentNode.offsetWidth])")
            t.ok(len(bx) == 4 and all(0 < a and a + w_ <= W + 1 for a, w_, W in bx) and all(bx[i][0] + bx[i][1] <= bx[i + 1][0] + 1 for i in range(3)), f'{name}: line 1\'s 4 bars in order inside its picture ({bx})')
            pg.evaluate("document.querySelector('.mpbar[data-v=\"1\"]').dispatchEvent(new MouseEvent('click',{bubbles:true}))")
            t.ok(until(pg, ST + ".on"), f'{name}: tapping a bar on the drawn line plays from there')
            pg.click('#mpPP')
            pg.evaluate("MELPLAY.paintHead&&MELPLAY.paintHead()")
            hx = pg.evaluate("(()=>{const h=document.querySelector('#mpHead'),b=document.querySelector('.mpbar[data-v=\"1\"]'),r=b.getBoundingClientRect(),q=h.getBoundingClientRect();return [q.left-r.left,r.width,parseFloat(h.style.opacity)]})()")
            t.ok(hx[2] == 1 and -1 <= hx[0] <= hx[1] + 1, f'{name}: the playhead sits in bar 2 on the print ({hx})')
            t.ok(pg.evaluate("document.documentElement.scrollWidth<=innerWidth+1"), f'{name}: no sideways scroll')
            t.shot(pg, 'melpage-drawn-' + name)
            pg.close()

    if 'follow' in PARTS:
        # Q86 the pictures follow the print, and a playing guide follows its score
        pg = fresh(t, b)
        read_save(pg, 'score-harbour-steps.pdf')
        pg.evaluate("Object.assign(sgp(),{melView:'sheet'});saveSGP()")
        pg.evaluate(OPEN)
        PICS = "[...document.querySelectorAll('#mpBody .mpimg img')].map(i=>i.dataset.src)"
        until(pg, ST + ".sheet.state==='ready'&&" + PICS + ".length===2", 20000)
        old = pg.evaluate(PICS)
        t.ok(len(old) == 2 and read_save(pg, 'score-lantern-walk.pdf'), 'a second print replaces the first, whose lines were on screen')
        pg.evaluate("U.sheet=null;U.sd={};rerender()")
        pg.evaluate(OPEN)
        t.ok(until(pg, ST + ".sheet.state==='ready'&&" + PICS + ".length===2&&!" + PICS + ".some(x=>" + json.dumps(old) + ".includes(x))", 20000), 'Sheet shows the new print’s own lines, never the old ones')
        t.ok(until(pg, "[...document.querySelectorAll('#mpBody .mpimg img')].every(i=>i.complete&&i.naturalWidth>0)"), 'and they load')
        now = pg.evaluate(PICS)
        pg.evaluate("MELODY.edit('g_1',{octave:-1})"); pg.wait_for_timeout(300)
        t.ok(pg.evaluate(PICS) == now, 'a new octave draws nothing again: it’s the same print')
        # the sheet replaced while the guide plays it: the guide stops
        pg.evaluate("MELPLAY.play(0)"); until(pg, ST + ".on")
        read_save(pg, 'score-harbour-steps.pdf')
        t.ok(not pg.evaluate(ST + ".on"), 'replacing the sheet stops the guide playing the old one')
        pg.close()
        pg = page_with_score(t, b)
        pg.evaluate(OPEN); until(pg, MEL); pg.evaluate(SPY)
        pg.click('#mpPP'); until(pg, ST + ".tick>300")
        pg.click('#barR [data-a="trkMenu"]'); until(pg, "document.querySelector('#melTempoIn')"); settle(pg)
        pg.fill('#melTempoIn', '60'); pg.evaluate("document.querySelector('#melTempoIn').blur()")
        t.ok(until(pg, "MELODY.get('g_1').tempo===60&&" + ST + ".on&&" + ST + ".tps===480"), 'a tempo typed while the guide plays changes its speed at once (120 to 60)')
        n = pg.evaluate("window.__notes.length")
        pg.click('#layer [data-a="melOct"][data-v="-1"]')
        t.ok(until(pg, "n=>window.__notes.length>=n+3", 4000, n) and until(pg, "window.__notes.slice(-2).every(x=>x.m<60)", 3000) and pg.evaluate(ST + ".on"), 'Lower while it plays: the notes carry on an octave down')
        pg.evaluate("MELPLAY.stop();U.sheet=null;U.sd={};rerender()")
        # a held note: 67 from beat 3 of bar 1 to the end of bar 2, then 64
        pg.evaluate("""async()=>{const s=MELODY.get('g_1');await MELODY._put('g_1',Object.assign({},s,{rev:s.rev+1,tempo:120,octave:0,notes:[{tick:0,len:480,midi:60},{tick:960,len:2880,midi:67},{tick:3840,len:960,midi:64}]}),s.rev);rerender()}""")
        pg.evaluate("window.__notes=[]"); pg.evaluate("SG_ACT.mpBar(null,'1')")
        t.ok(until(pg, ST + ".tick>2500") and [x['m'] for x in pg.evaluate("window.__notes")] == [67], 'started on a note held over the bar line: it sounds once, not silence')
        t.ok(abs(pg.evaluate("window.__notes[0].d") - 1920 / 960 * 0.96) < 0.02, 'for the rest of its length')
        pg.evaluate("window.__notes=[]"); pg.evaluate("SG_ACT.mpBar(null,'1')")
        t.ok(pg.evaluate("window.__notes.map(x=>x.m)") == [67], 'a jump there while playing sounds it too')
        pg.evaluate("MELPLAY.stop();MELPLAY.place('g_1',3820);window.__notes=[];MELPLAY.play()")
        t.ok(pg.evaluate("window.__notes.map(x=>x.m)") == [64], 'a sliver left of a held note is left out')
        pg.evaluate("MELPLAY.stop()")
        pg.evaluate("MELODY.edit('g_1',{loop:{from:1920,to:3840,on:true}})"); pg.wait_for_timeout(200); pg.evaluate("rerender();TRACK.setSpeed(2,true);window.__notes=[]")
        pg.evaluate("MELPLAY.play(1920)")
        t.ok(until(pg, "window.__notes.length>=3", 6000) and set(pg.evaluate("window.__notes.map(x=>x.m)")) == {67}, 'and each time a loop starts on it')
        pg.evaluate("MELPLAY.stop()")
        pg.close()

    if 'screens' in PARTS:
        for (w, h, sc, name) in [(375, 812, 'light', '375-light'), (375, 812, 'dark', '375-dark'), (820, 1180, 'light', 'ipad')]:
            pg = page_with_score(t, b, w=w, h=h, sc=sc)
            pg.evaluate(OPEN)
            until(pg, MEL)
            t.ok(pg.evaluate("document.documentElement.scrollWidth<=innerWidth+1"), 'VS-010 › Notes has no sideways scroll at %s' % name)
            t.ok(pg.locator('#dock .mptr').count() == 1, 'the transport is in the dock at %s' % name)
            bad = pg.evaluate("/\\b(undefined|NaN|null)\\b/.test(document.querySelector('#app').innerText)")
            t.ok(not bad, 'no undefined, NaN or null on screen at %s' % name)
            if name == 'ipad':
                t.ok(pg.evaluate("document.querySelectorAll('#mpBody .mpln').length") == 2, 'iPad shows 4 bars a line')
            t.shot(pg, 'melpage-' + name)
            pg.close()
        pg = page_with_score(t, b, w=375, h=812)
        pg.evaluate("document.documentElement.classList.add('motion-reduced')")
        pg.evaluate(OPEN)
        t.ok(until(pg, MEL), 'VS-010 › Notes opens with Reduce Motion')
        pg.close()
