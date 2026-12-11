"""Q64 · Songs: Song Hub Phase 1. The song player (VS-010): Waveform · Notes, one speed, the timing guard, J/K/L.

Made-up songs and tunes only (the tests' own lyrics, tones and score), no real music.
Parts (VS_HUB=doors,speed,sheet,guard,writers,keys):
- doors: every door lands on its view (the song page's Track row, TRACK.open with a view, the old Sheet music page's
  address, Retime, the Song controls' Track tile, adding a track, the floating window's track and guide); the view is
  kept per song; switching views pauses what plays; never two sounds
- speed: the old speeds move into hubSpeed (each old value, the old keys untouched); one speed for both views; on
  Waveform above 1.2× the pill shows the lock and the track plays at 1.2× with a toast that offers Allow faster; the
  alert (VS-113); the slider's locked stops; Allow faster from the ⋯ switch and back
- sheet: Q57's sheet view drawn at its real width when Notes opens second (2a)
- guard: the mixed-input check: hundreds of random writes from every source (hand, marker, estimate, garbage),
  Undo, the track playing or not and view switches; the timing passes the check after every step, a refused write
  changes nothing, and hand lines only change when a hand input (or Undo) touches them; the preview (VS-114); one
  input at a time; Undo is kept on the device
- writers: only the door writes sg.timing (a static read of js/, with the writers allowed by name)
- keys: the J/K/L keymap in both views: L forward and faster, J back, K stops and puts the speed back, K held + tap
  for a fine step, K held + L for slow, held keys cleared on blur, nothing while typing; the shortcuts sheet (VS-112)"""
import os, re, glob
from harness import ready, until
from test_track import track, loaded
from test_waveform import lyric_song, with_track, TL, LAUNCH_ARGS  # noqa: F401 (LAUNCH_ARGS: autoplay)
from test_melpage import SCORE
from test_melody import fresh, read_save

PARTS = set((os.environ.get('VS_HUB') or 'doors,speed,sheet,guard,writers,keys').split(','))
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SONG = "id=>go(()=>{U.tab='songs';U.view='lyr';U.songId=id;U.sheet=null;U.sd={}})"
HUB = "([id,v])=>U.view==='trk'&&U.songId===id&&TRACK.view()===v&&document.querySelector('#app .hub')&&document.querySelector('#app .hub').dataset.view===v"
TWO = "(()=>{const t=TRACK.state(),g=MELPLAY.state();return t.playing&&g.on})()"


def on(pg, sid, v):
    return until(pg, "(" + HUB + ")(" + '["%s","%s"]' % (sid, v) + ")")


def doors(b, t):
    ok = t.ok
    pg = fresh(t, b)
    pg.evaluate(SCORE)  # g_1 has sheet music, no track: its row opens Notes
    pg.evaluate(SONG, 'g_1'); pg.wait_for_timeout(200)
    pg.click('#app [data-a=trkOpen]')
    ok(on(pg, 'g_1', 'notes'), 'a song with only sheet music: the Track row opens the song player on Notes')
    pg.click('#app [data-a=hubView][data-v=wave]')
    ok(on(pg, 'g_1', 'wave') and pg.locator('#app [data-a=trkAdd]').count() == 1, 'Waveform there says Add the track')
    pg.evaluate(SONG, 'g_1'); pg.wait_for_timeout(150); pg.click('#app [data-a=trkOpen]')
    ok(on(pg, 'g_1', 'wave'), 'the view is kept per song: the row opens it on Waveform now')
    ok(pg.evaluate("JSON.parse(localStorage.getItem('vocalSongPrefs')).hubView.g_1") == 'wave', 'kept on this device (hubView)')
    pg.evaluate("go(()=>{U.tab='songs';U.view='mel';U.songId='g_1';U.sheet=null})")
    ok(on(pg, 'g_1', 'notes'), 'the old Sheet music page’s address lands on Notes')
    # adding a track lands on Waveform, with the guide stopped
    pg.click('#mpPP'); until(pg, "MELPLAY.state().on")
    pg.click('#app [data-a=hubView][data-v=wave]')
    ok(until(pg, "!MELPLAY.state().on") and on(pg, 'g_1', 'wave'), 'switching to Waveform stops the guide')
    with pg.expect_file_chooser() as fc: pg.click('#app [data-a=trkAdd]')
    fc.value.set_files(track()); loaded(pg)
    ok(on(pg, 'g_1', 'wave'), 'adding the track lands on Waveform')
    pg.evaluate("TRACK.play()"); until(pg, "TRACK.state().playing")
    pg.click('#app [data-a=hubView][data-v=notes]')
    ok(until(pg, "!TRACK.state().playing") and on(pg, 'g_1', 'notes'), 'switching to Notes pauses the track')
    pg.click('#mpPP'); until(pg, "MELPLAY.state().on")
    pg.evaluate("TRACK.play()"); pg.wait_for_timeout(250)
    ok(not pg.evaluate(TWO), 'the track starting stops the guide: never two sounds')
    pg.evaluate("TRACK.pause()")
    # TRACK.open with a view, the floating window's guide, Retime and the Track tile
    pg.evaluate("TRACK.open('g_1',{view:'notes'})")
    ok(on(pg, 'g_1', 'notes'), 'TRACK.open(id, {view: notes}) lands on Notes')
    pg.click('#mpPP'); until(pg, "MELPLAY.state().on")
    pg.evaluate(SONG, 'g_1')
    ok(until(pg, "fwPick()&&fwPick().id==='melody'&&FW.shown==='melody'"), 'leaving with the guide playing: it floats, in the floating window')
    ok('Bar' in pg.inner_text('#fw'), 'the window says which bar')
    pg.evaluate("fwPick().open()")
    ok(on(pg, 'g_1', 'notes') and pg.evaluate("MELPLAY.state().on"), 'the guide’s window opens the song player on Notes, still playing')
    pg.evaluate("MELPLAY.stop()")
    pg.evaluate("TRACK.open('g_1',{view:'notes'})"); on(pg, 'g_1', 'notes')
    pg.evaluate("TRACK.open('g_1',{view:'wave',level:2})")
    ok(on(pg, 'g_1', 'wave') and pg.evaluate("TRACK.level()") == 2, 'TRACK.open(id, {view: wave, level}) lands on Waveform at that level')
    pg.evaluate("TRACK.setView('g_1','notes');TRACK.play()"); until(pg, "TRACK.state().playing")
    pg.evaluate(SONG, 'g_1')
    ok(until(pg, "FW.shown==='track'"), 'the track floats when you leave it playing')
    pg.evaluate("fwPick().open()")
    ok(on(pg, 'g_1', 'wave'), 'the track’s window lands on Waveform')
    pg.evaluate("TRACK.pause()")
    pg.close()
    # Retime and the Track tile, on a song with lyrics
    pg = t.page(b)
    sid = lyric_song(pg)
    with_track(pg, sid, 60)
    pg.evaluate("id=>TRACK.setView(id,'notes')", sid)
    pg.evaluate("id=>TRACK.retime&&TRACK.retime(id)", sid); pg.wait_for_timeout(300)
    ok(pg.evaluate("id=>TRACK.view(id)", sid) == 'wave', 'Retime lands on Waveform')
    pg.close()


def speed(b, t):
    ok = t.ok
    # the old speeds move into hubSpeed: the speed that isn't 1×, else the track's; 0.75 becomes 0.8
    for old, want in [({'trkSpeed': 0.75}, 0.8), ({'trkSpeed': 1, 'melSpeed': 8}, 1.35), ({'trkSpeed': 0.5, 'melSpeed': 8}, 0.5),
                      ({'melSpeed': 3}, 0.8), ({}, 1), ({'trkSpeed': 'odd', 'melSpeed': 99}, 1)]:
        import json
        pg = t.page(b, init="localStorage.setItem('vocalSongPrefs',%r)" % json.dumps(old))
        got = pg.evaluate("TRACK.hubSpeed()")
        p = pg.evaluate("JSON.parse(localStorage.getItem('vocalSongPrefs'))")
        ok(got == want and all(p.get(k) == v for k, v in old.items()), f'old speeds {old} become {want}× ({got}); the old keys are left as they were')
        pg.close()
    pg = fresh(t, b)
    pg.evaluate(SCORE)
    pg.evaluate("TRACK.open('g_1',{view:'wave'})"); on(pg, 'g_1', 'wave')
    with pg.expect_file_chooser() as fc: pg.click('#app [data-a=trkAdd]')
    fc.value.set_files(track()); loaded(pg)
    pg.evaluate("window.__toasts=[]")
    # the slider
    pg.click('#hubSpd'); until(pg, "TRACK.state().hud")
    ok(pg.locator('#hubBar[data-name="speed-slider"]').count() == 1 and pg.locator('#hubLockZ').is_visible(), 'the speed pill opens the kit’s slider, with the stops above 1.2× locked')
    n = pg.evaluate("PAT.SPEEDS.length")
    ok(pg.evaluate("+document.getElementById('hubBar').dataset.max") == n - 1, f'one list of {n} stops, 0.5× to 2×')
    pg.evaluate("Parts.setSlider(document.getElementById('hubBar'),PAT.SPEEDS.indexOf(1.5));document.getElementById('hubBar').dispatchEvent(new CustomEvent('pk:input',{bubbles:true,detail:{value:PAT.SPEEDS.indexOf(1.5)}}));document.getElementById('hubBar').dispatchEvent(new CustomEvent('pk:change',{bubbles:true,detail:{value:PAT.SPEEDS.indexOf(1.5)}}))")
    ok(until(pg, "U.sheet==='trkFast'") and 'choppy or warbly' in pg.inner_text('#layer'), 'moving onto a locked stop asks first (VS-113): choppy or warbly above 1.2×')
    pg.click('.pk-alert-btn[data-a="no"]'); until(pg, "!U.sheet")
    ok(pg.evaluate("TRACK.hubSpeed()") <= 1.2 and not pg.evaluate("TRACK.fast()"), f'Cancel keeps the lock ({pg.evaluate("TRACK.hubSpeed()")}×)')
    pg.evaluate("TRACK.hudClose&&TRACK.hudClose()")
    # set 1.5× on Notes: the speed is kept; on Waveform the track plays at 1.2× with the toast
    pg.click('#app [data-a=hubView][data-v=notes]'); on(pg, 'g_1', 'notes')
    pg.evaluate("TRACK.setSpeed(1.5)")
    ok(pg.evaluate("MELPLAY.state().speed") == 1.5 and pg.inner_text('#hubSpd') == '1.5×', 'on Notes 1.5× is just the speed: the guide plays at it')
    pg.click('#app [data-a=hubView][data-v=wave]'); on(pg, 'g_1', 'wave')
    ok(pg.locator('#hubSpd.capped').count() == 1 and '1.2×' in pg.get_attribute('#hubSpd', 'aria-label'), 'on Waveform the pill shows the lock and says the track plays at 1.2×')
    pg.evaluate("window.__toasts=[]"); pg.click('#trkPP'); until(pg, "TRACK.state().playing")
    ok(pg.evaluate("TRACK.el().playbackRate") == 1.2 and pg.evaluate("TRACK.el().preservesPitch") is not False, 'the track plays at 1.2×, pitch kept')
    ok(until(pg, "document.querySelector('.pk-toast')&&document.querySelector('.pk-toast').textContent.includes('1.2× at most')"), 'a toast: Track plays at 1.2× at most')
    ok('Allow faster' in pg.inner_text('.pk-toast'), 'with Allow faster')
    pg.click('#trkPP'); until(pg, "!TRACK.state().playing")
    pg.evaluate("TRACK.askFast(1.5)"); until(pg, "U.sheet==='trkFast'")
    pg.click('.pk-alert-btn[data-a="yes"]'); until(pg, "!U.sheet")
    ok(pg.evaluate("TRACK.fast()") and pg.evaluate("JSON.parse(localStorage.getItem('vocalSongPrefs')).hubFast") is True, 'Allow keeps it on this device (hubFast)')
    ok(pg.evaluate("TRACK.el().playbackRate") == 1.5 and pg.locator('#hubSpd.capped').count() == 0, 'the track now plays at 1.5×, and the lock has gone')
    # the ⋯ switch turns it off again
    pg.click('#barR [data-a=trkMenu]'); until(pg, "U.sheet==='trkMenu'")
    sw = pg.locator('#layer [data-a=trkFastRow]')
    ok(sw.count() == 1 and 'Allow faster than 1.2×' in sw.inner_text(), 'the ⋯ has the Allow faster than 1.2× switch')
    sw.click(); pg.wait_for_timeout(250)
    ok(not pg.evaluate("TRACK.fast()") and pg.evaluate("TRACK.el().playbackRate") == 1.2, 'switching it off puts the lock back: 1.2×')
    pg.evaluate("U.sheet=null;rerender()")
    pg.close()


def sheet(b, t):
    ok = t.ok
    # 2a: Notes › Sheet opened second (Waveform first) still draws the print at the view's real width
    pg = fresh(t, b, w=375, h=812)
    ok(read_save(pg, 'score-lantern-walk.pdf'), 'a score PDF read onto the song')
    pg.evaluate("Object.assign(sgp(),{melView:'sheet'});saveSGP()")
    pg.evaluate("TRACK.open('g_1',{view:'wave'})"); on(pg, 'g_1', 'wave')
    pg.wait_for_timeout(400)
    pg.click('#app [data-a=hubView][data-v=notes]'); on(pg, 'g_1', 'notes')
    ok(until(pg, "MELPLAY.state().sheet.state==='ready'&&[...document.querySelectorAll('.mpsheet img')].length===2&&[...document.querySelectorAll('.mpsheet img')].every(i=>i.complete&&i.naturalWidth>0)", 20000), 'the lines are drawn')
    iw = pg.evaluate("Math.max(...[...document.querySelectorAll('.mpsheet img')].map(i=>i.naturalWidth))")
    cw = pg.evaluate("document.querySelector('#mpBody').clientWidth*devicePixelRatio")
    ok(cw > 300 and abs(iw - cw) <= 2, f'drawn at the view’s real width when Notes opens second ({iw} for {cw})')
    pg.close()


# the mixed-input check, all in the page: a seeded random run of writes from every source
GUARD = r"""async([id,n,seed])=>{
 let s=seed;const R=()=>((s=(s*16807)%2147483647)/2147483647);const pick=a=>a[Math.floor(R()*a.length)];
 const sg=()=>songById(id),raw=()=>JSON.parse(JSON.stringify(ckModel(sg()).raw)),srcs=()=>CLOCK.srcs(id),tl=()=>JSON.stringify(sg().timing||null);
 const out={steps:0,bad:[],thrown:[],refused:0,written:0,hand:0,undo:0,kept:0};const len=60;
 const okNow=(why)=>{const c=CLOCK.guardCheck(id);if(c)out.bad.push(why+': '+c)};
 for(let k=0;k<n;k++){
  const B=raw(),S=srcs(),T0=JSON.parse(JSON.stringify(ckModel(sg()).T)),before=tl(),N=B.length;
  const hand=new Map();S.forEach((x,i)=>{if(x==='hand')hand.set(i,JSON.stringify(B[i]))});
  const op=pick(['hand','hand','marker','est','est','garbage','undo','play','view']);let touched=null,res=null;
  try{
   if(op==='hand'||op==='marker'){
    const i=Math.floor(R()*N),T=T0.map(r=>r.slice());
    const lo=i?(T[i-1][0]==null?0:T[i-1][0])+0.15:0,hi=i+1<N&&T[i+1][0]!=null?T[i+1][0]-0.15:len-1;
    const a=lo+(hi-lo)*R();T[i]=[Math.round(a*10)/10,R()<.5?null:Math.round((a+0.12+R()*2)*10)/10];
    res=CLOCK.write(id,T,{source:op,lines:[i],quiet:true});touched=op==='hand'?i:null;
   }else if(op==='est'){
    const T=[];let a=R()*3;for(let i=0;i<N;i++){a+=0.2+R()*5;T.push([Math.round(a*10)/10,null])}
    res=CLOCK.write(id,T,{source:'est',quiet:true});
   }else if(op==='garbage'){
    const T=T0.map(r=>r.slice()),i=Math.floor(R()*N),g=pick([NaN,-3,len+40,Infinity,'x']);
    T[i]=pick([[g,null],[T[i][0],g],[5,4],[null,7]]);if(R()<.3)T.reverse();
    res=CLOCK.write(id,T,{source:pick(['hand','marker','est']),lines:[i],quiet:true});
    // a lower source's garbage on a higher line is simply kept out (who wins); the check after the step covers the rest
   }else if(op==='undo'){ckUndo(id);out.undo++;res='undo'}
   else if(op==='play'){TRACK.state().playing?TRACK.pause():TRACK.play()}
   else{TRACK.open(id,{view:pick(['wave','notes'])})}
  }catch(e){out.thrown.push(op+': '+e.message)}
  await new Promise(r=>setTimeout(r,R()<.1?30:0));
  if(U.sheet==='ckPrev'){U.sheet=null;U.sd={};CK.pending=null;rerender()}
  out.steps++;
  if(res===false){out.refused++;if(tl()!==before)out.bad.push('a refused '+op+' changed the timing at step '+k)}
  else if(res===true||res==='ask')out.written++;
  okNow(op+' at step '+k);
  if(op!=='undo'){const A=raw();hand.forEach((v,i)=>{if(i===touched)return;if(JSON.stringify(A[i])!==v)out.bad.push('hand line '+i+' changed by '+op+' at step '+k+': '+v+' → '+JSON.stringify(A[i]));else out.kept++})}
  if(op==='hand'&&res===true){out.hand++;if(srcs()[touched]!=='hand')out.bad.push('line '+touched+' written by hand is '+srcs()[touched])}
  if(out.bad.length>5)break;
 }
 TRACK.pause();return out}"""


def guard(b, t):
    ok = t.ok
    pg = t.page(b, touch=False)
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    sid = lyric_song(pg)
    with_track(pg, sid, 60)
    for seed in (7, 1234, 98765):
        o = pg.evaluate(GUARD, [sid, 160, seed])
        ok(not o['bad'] and not o['thrown'], f'seed {seed}: {o["steps"]} random steps from every input, the timing passed the check after each one ({o["bad"][:3]}, {o["thrown"][:3]})')
        ok(o['written'] > 20 and o['refused'] > 2 and o['hand'] > 5 and o['kept'] > 20,
           f'seed {seed}: writes went through ({o["written"]}), garbage was refused ({o["refused"]}), and hand lines stayed put {o["kept"]} times')
    ok(not errs, f'nothing thrown on the page ({errs[:2]})')
    # the preview (VS-114): an estimate over many lines asks first
    pg.evaluate("id=>{const sg=songById(id);delete sg.timing;save()}", sid)
    pg.evaluate("id=>TRACK.open(id,{view:'wave'})", sid)
    pg.evaluate("id=>{const N=ckModel(songById(id)).L.length,T=[];for(let i=0;i<N;i++)T.push([2+i*3,null]);return CLOCK.write(id,T,{source:'est',preview:true})}", sid)
    ok(until(pg, "U.sheet==='ckPrev'") and 'lines get times' in pg.inner_text('#layer') and not pg.evaluate(TL, sid), 'a change to many lines shows the preview first, and nothing is written yet (VS-114)')
    pg.click('.pk-alert-btn[data-a="no"]'); until(pg, "!U.sheet")
    ok(not pg.evaluate(TL, sid) and not pg.evaluate("CLOCK.guard().pending"), 'Cancel writes nothing')
    pg.evaluate("id=>{const N=ckModel(songById(id)).L.length,T=[];for(let i=0;i<N;i++)T.push([2+i*3,null]);return CLOCK.write(id,T,{source:'est',preview:true})}", sid)
    until(pg, "U.sheet==='ckPrev'"); pg.click('.pk-alert-btn[data-a="yes"]'); until(pg, "!U.sheet")
    ok((pg.evaluate(TL, sid) or {}).get('slots') and set(pg.evaluate("id=>CLOCK.srcs(id)", sid)) == {'est'}, 'Apply writes it, each line marked as an estimate')
    # a hand line stays when a new estimate comes
    pg.evaluate("id=>{const T=ckModel(songById(id)).T.map(r=>r.slice());T[1]=[4.4,null];return CLOCK.write(id,T,{source:'hand',lines:[1]})}", sid)
    r = pg.evaluate("id=>{const N=ckModel(songById(id)).L.length,T=[];for(let i=0;i<N;i++)T.push([1+i*2.5,null]);return CLOCK.write(id,T,{source:'est',preview:true})}", sid)
    ok(r == 'ask' and 'of yours stay' in pg.inner_text('#layer'), 'the preview says how many of yours stay as they are')
    pg.click('.pk-alert-btn[data-a="yes"]'); until(pg, "!U.sheet")
    ok(abs(pg.evaluate("id=>ckModel(songById(id)).T[1][0]", sid) - 4.4) < 0.01 and pg.evaluate("id=>CLOCK.srcs(id)[1]", sid) == 'hand', 'and the line you set by hand is still at 0:04.4')
    # one input at a time
    pg.evaluate("ckInput('punch')")
    pg.evaluate("window.__t=[];const o=window.toast;window.toast=function(x){window.__t.push(x);return o.apply(this,arguments)}")
    r = pg.evaluate("id=>{const T=ckModel(songById(id)).T.map(r=>r.slice());T[2]=[T[2][0]+0.1,null];return CLOCK.write(id,T,{source:'hand',lines:[2]})}", sid)
    ok(r is False and 'Finish tapping first' in pg.evaluate("window.__t"), 'while another input runs, a write says Finish tapping first and changes nothing')
    pg.evaluate("ckInput(null)")
    # Undo is kept on the device, not in backups
    n = pg.evaluate("id=>CLOCK.undos(id)", sid)
    ok(n >= 2 and n <= 10, f'Undo keeps the last steps, at most 10 ({n})')
    pg.reload(); ready(pg)
    ok(pg.evaluate("id=>CLOCK.undos(id)", sid) == n and 'vocalTimingUndo' in pg.evaluate("Object.keys(localStorage)"), 'after a relaunch, Undo still has them (vocalTimingUndo)')
    ok('vocalTimingUndo' not in pg.evaluate("JSON.stringify(Object.keys(backupData?backupData():{}))") if pg.evaluate("typeof backupData==='function'") else True, 'and they’re not in backups')
    pg.close()


# only the door writes sg.timing: every other line that sets it is one of these, by the function it's in
WRITERS = {
    'ckStore': 'the door’s own store',
    'ckPref': '(a comment describing the timing’s shape)',
    'ckUndo': 'Undo puts back a timing the door wrote',
    'ckSetLen': 'the song’s length (no line times)',
    'cleanSong': 'loading and restoring: checks and copies what was saved',
    'sgRelink': 'the length linked to the track (no line times)',
    'sgSaveDraft': 'a new or edited song’s length (no line times)',
    'sgLenUnlinkYes': 'unlinking the length (no line times)',
    'sgSugBr': 'Undo of a breath mark puts back the timing as it was',
    'linkLen': 'the length linked to the track (no line times)',
    'remove': 'removing a track unlinks the length (no line times)',
}


def writers(b, t):
    ok = t.ok
    W = re.compile(r"\.timing\s*=[^=]|\.timing\.[a-zA-Z]+\s*=[^=]|slots\[[^\]]+\]\.lines\[[^\]]+\]\s*=[^=]|delete [a-zA-Z0-9_.]*\.timing\b|Object\.assign\([a-zA-Z0-9_.]*\.timing\b")
    F = re.compile(r"^\s*(?:async\s+)?function\s+(\w+)|^\s*(\w+)\s*(?:\([^)]*\)\s*\{|:\s*(?:async\s*)?(?:function|\([^)]*\)\s*=>))")
    KW = {'if', 'for', 'while', 'switch', 'catch', 'return', 'else'}
    bad, seen = [], set()
    for f in sorted(glob.glob(os.path.join(ROOT, 'js', '*.js'))):
        fn = None
        for i, line in enumerate(open(f, encoding='utf-8'), 1):
            m = F.match(line)
            if m and (m.group(1) or m.group(2)) not in KW: fn = m.group(1) or m.group(2)
            code = line.split('//')[0]
            if line.strip().startswith('*') or not W.search(code): continue
            seen.add(fn)
            if fn not in WRITERS: bad.append(f'{os.path.basename(f)}:{i} in {fn}')
    ok(not bad, f'only the timing door (ckWrite → ckStore) writes a song’s timing; the others are named with a reason ({bad})')
    ok('ckStore' in seen, 'and the door itself was found')
    src = open(os.path.join(ROOT, 'js', 'clock.js'), encoding='utf-8').read()
    calls = re.findall(r"\bckStore\(", src)
    ok(len(calls) >= 2, 'ckStore is called (from ckWrite and Undo)')


def keys(b, t):
    ok = t.ok
    pg = fresh(t, b)
    pg.evaluate(SCORE)
    pg.evaluate("TRACK.open('g_1',{view:'wave'})"); on(pg, 'g_1', 'wave')
    with pg.expect_file_chooser() as fc: pg.click('#app [data-a=trkAdd]')
    fc.value.set_files(track()); loaded(pg)
    pg.evaluate("document.activeElement&&document.activeElement.blur();TRACK.seek(10)")
    # L forward, again faster; K stops and the speed goes back
    pg.keyboard.press('l')
    ok(until(pg, "TRACK.state().playing") and pg.evaluate("TRACK.el().playbackRate") == 1, 'L plays forward at your speed')
    pg.keyboard.press('l')
    ok(pg.evaluate("TRACK.el().playbackRate") == 1.1, 'L again: one stop faster (1.1×)')
    pg.keyboard.press('l'); pg.keyboard.press('l'); pg.keyboard.press('l')
    ok(pg.evaluate("TRACK.el().playbackRate") == 1.2, 'never past the lock unless allowed (1.2×)')
    ok(pg.evaluate("TRACK.hubSpeed()") == 1, 'and never saved')
    pg.keyboard.press('k')
    ok(until(pg, "!TRACK.state().playing") and pg.evaluate("TRACK.el().playbackRate") == 1 and pg.evaluate("TRACK.state().shuttle") is None, 'K stops, and the speed goes back to yours')
    # J backward: a silent glide
    at = pg.evaluate("TRACK.now()")
    pg.keyboard.press('j'); pg.wait_for_timeout(500)
    ok(pg.evaluate("TRACK.now()") < at - 0.2 and not pg.evaluate("TRACK.state().playing"), 'J glides backward, silently')
    pg.keyboard.press('k'); pg.wait_for_timeout(100)
    # K held, tap L: a fine step
    at = pg.evaluate("TRACK.now()")
    pg.keyboard.down('k'); pg.keyboard.down('l'); pg.wait_for_timeout(60); pg.keyboard.up('l'); pg.wait_for_timeout(200); pg.keyboard.up('k')
    pg.wait_for_timeout(150)
    ok(abs(pg.evaluate("TRACK.now()") - (at + 0.1)) < 0.03 and not pg.evaluate("TRACK.state().playing"), f'K held + tap L: a 0.1 s step with a short blip ({at} → {pg.evaluate("TRACK.now()")})')
    # K held + L held: slow, at half speed, until let go
    pg.keyboard.down('k'); pg.keyboard.down('l'); pg.wait_for_timeout(450)
    ok(pg.evaluate("TRACK.state().playing") and pg.evaluate("TRACK.el().playbackRate") == 0.5, 'K held + L held past a moment: slow forward at half speed')
    pg.keyboard.up('l'); pg.wait_for_timeout(150)
    ok(not pg.evaluate("TRACK.state().playing"), 'letting go stops it')
    ok(pg.evaluate("KEYS.isHeld('k')"), '(K is still held)')
    pg.evaluate("window.dispatchEvent(new Event('blur'))")
    ok(not pg.evaluate("KEYS.isHeld('k')"), 'leaving the window clears held keys')
    pg.keyboard.up('k')
    # Space, I and O; Option+X clears the loop
    pg.evaluate("TRACK.seek(4)"); pg.keyboard.press('i'); pg.evaluate("TRACK.seek(7)"); pg.keyboard.press('o')
    L = pg.evaluate("songById('g_1').loop")
    ok(L and abs(L['start'] - 4) < 0.05 and abs(L['end'] - 7) < 0.05, f'I and O set the loop ({L})')
    pg.keyboard.press('Alt+x'); pg.wait_for_timeout(100)
    ok(not (pg.evaluate("songById('g_1').loop") or {}).get('on'), 'Option+X clears it')
    # nothing while typing
    pg.evaluate("const i=document.createElement('input');i.id='kt';document.body.appendChild(i);i.focus()")
    pg.keyboard.press('l'); pg.wait_for_timeout(150)
    ok(not pg.evaluate("TRACK.state().playing") and not pg.evaluate("KEYS.isHeld('l')"), 'nothing while typing in a field')
    pg.evaluate("document.getElementById('kt').remove()")
    # Notes: L plays the guide, ← → by bars, K stops
    pg.click('#app [data-a=hubView][data-v=notes]'); on(pg, 'g_1', 'notes')
    pg.evaluate("document.activeElement&&document.activeElement.blur()")
    pg.keyboard.press('l')
    ok(until(pg, "MELPLAY.state().on") and not pg.evaluate("TRACK.state().playing"), 'on Notes, L plays the guide (the track stays still)')
    pg.keyboard.press('k')
    ok(until(pg, "!MELPLAY.state().on"), 'K stops the guide')
    t0 = pg.evaluate("MELPLAY.state().pos.g_1||0")
    pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(100)
    t1 = pg.evaluate("MELPLAY.state().pos.g_1||0")
    ok(t1 % 1920 == 0 and 0 < t1 - t0 <= 1920, f'→ moves to the next bar on Notes ({t0} → {t1})')
    # the shortcuts sheet (VS-112)
    pg.click('#barR [data-a=trkMenu]'); until(pg, "U.sheet==='trkMenu'")
    pg.click('#layer [data-a=sheet][data-v=trkKeys]')
    ok(until(pg, "U.sheet==='trkKeys'") and pg.locator('#layer kbd').count() >= 8, 'the ⋯ has Keyboard shortcuts, a table of the keys (VS-112)')
    pg.close()


def run(b, t):
    for name in ('doors', 'speed', 'sheet', 'guard', 'writers', 'keys'):
        if name in PARTS: globals()[name](b, t)
