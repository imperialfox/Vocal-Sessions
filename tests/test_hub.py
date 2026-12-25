"""Q64 · Songs: Song Hub Phase 1. The song player (VS-010): Waveform · Notes, one speed, the timing guard, J/K/L.

Made-up songs and tunes only (the tests' own lyrics, tones and score), no real music.
Parts (VS_HUB=doors,speed,sheet,guard,writers,keys,together):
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
  for a fine step, K held + L for slow, held keys cleared on blur, nothing while typing; the shortcuts sheet (VS-112)
- together (Q71 · Song Hub Phase 2a): a made-up click track and a matching score with a tempo change, lined up from two
  anchors: the map (MAP) both ways, one anchor and the held rate outside; the anchors' load check and the backup round
  trip; the guide within 50 ms of the track at 0.5×, 0.8×, 1× and 1.2× across the tempo change (each planned note's
  time against the track's time at that moment); one sound, one window; pause, a jump, a loop wrap, a view switch, J,
  the window, the lock screen's buttons, hiding the page and a recording leave both playing or both stopped; a track of
  another length marks Check line-up; Line up with the track (VS-116) sets and saves points; the bar lane and its cache
  key; loops across the views; the guide's level; random taps across both views while together"""
import os, re, glob
from harness import ready, until, settle
from test_track import track, loaded
from test_waveform import lyric_song, with_track, TL, LAUNCH_ARGS  # noqa: F401 (LAUNCH_ARGS: autoplay)
from test_melpage import SCORE
from test_melody import fresh, read_save

PARTS = set((os.environ.get('VS_HUB') or 'doors,speed,sheet,guard,writers,keys,together').split(','))
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SONG = "id=>go(()=>{U.tab='songs';U.view='lyr';U.songId=id;U.sheet=null;U.sd={}})"
HUB = "([id,v])=>U.view==='trk'&&U.songId===id&&TRACK.view()===v&&document.querySelector('#app .hub')&&document.querySelector('#app .hub').dataset.view===v"
TWO = "(()=>{const t=TRACK.state(),g=MELPLAY.state();return t.playing&&g.on})()"


def hold_toasts(pg):
    """Q75: toasts stay a minute on this page. Theirs is 4.5 s, and on a busy machine a check can come later than that."""
    pg.evaluate("(()=>{const o=Parts.toast;Parts.toast=(t,x)=>o(t,Object.assign({},x,{ms:60000}))})()")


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
    # (Notes also offers Line up, once per song, 0.4 s after it opens: landing after Play, it took this toast's place)
    pg.evaluate("sgp().luOffered={g_1:1};saveSGP()")
    pg.click('#app [data-a=hubView][data-v=notes]'); on(pg, 'g_1', 'notes')
    pg.evaluate("TRACK.setSpeed(1.5)")
    ok(pg.evaluate("MELPLAY.state().speed") == 1.5 and pg.inner_text('#hubSpd') == '1.5×', 'on Notes 1.5× is just the speed: the guide plays at it')
    pg.click('#app [data-a=hubView][data-v=wave]'); on(pg, 'g_1', 'wave')
    ok(pg.locator('#hubSpd.capped').count() == 1 and '1.2×' in pg.get_attribute('#hubSpd', 'aria-label'), 'on Waveform the pill shows the lock and says the track plays at 1.2×')
    hold_toasts(pg)
    pg.evaluate("window.__toasts=[]"); pg.click('#trkPP'); until(pg, "TRACK.state().playing")
    ok(pg.evaluate("TRACK.el().playbackRate") == 1.2 and pg.evaluate("TRACK.el().preservesPitch") is not False, 'the track plays at 1.2×, pitch kept')
    ok(until(pg, "document.querySelector('.pk-toast')&&document.querySelector('.pk-toast').textContent.includes('1.2× at most')"), 'a toast: Track plays at 1.2× at most')
    ok(until(pg, "[...document.querySelectorAll('.pk-toast:not(.pk-leaving)')].some(t=>t.textContent.includes('Allow faster'))"), 'with Allow faster')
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


# ----- Q71 playing together -----
BAR = 1920
OFF, STRETCH = 2.0, 1.02  # the click track: the first note 2 s in, and played 2% slower than the print's tempo marks


def sheet_sec(tick):  # the print: 8 bars at 120, then 8 at 90
    return tick / 480 * 0.5 if tick <= 8 * BAR else 16 + (tick - 8 * BAR) / 480 * (60 / 90)


def true_t(tick): return OFF + sheet_sec(tick) * STRETCH


def click_track():
    import wave, struct, math
    from harness import OUT
    p = os.path.join(OUT, 'Click Lines.wav')
    if os.path.exists(p): return p
    rate, secs = 8000, 42
    on = set()
    for k in range(64):
        a = int(true_t(k * 480) * rate)
        on.update(range(a, a + int(0.03 * rate)))
    fr = bytearray()
    for i in range(rate * secs):
        fr += struct.pack('<h', int(12000 * math.sin(2 * math.pi * 1000 * i / rate)) if i in on else 0)
    tmp = p + '.' + str(os.getpid())  # moved in whole: test_fromsheet uses it too, side by side
    with wave.open(tmp, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes(bytes(fr))
    os.replace(tmp, p)
    return p


TOG_SCORE = """async(A)=>{const n=[];for(let k=0;k<64;k++)n.push({tick:k*480,len:400,midi:60+(k%5)});
const bars=[];for(let b=0;b<16;b++)bars.push({tick:b*1920,len:1920,n:b+1});
await MELODY._put('g_1',{v:1,rev:1,at:5,tempo:120,time:[4,4],key:0,octave:0,shift:0,bars,notes:n,rests:[],anchors:A||[],loop:null,
  tempos:[{tick:0,bpm:120},{tick:8*1920,bpm:90}],ug:{id:'78'}},0);
const sg=songById('g_1');sg.ext=Object.assign({},sg.ext,{melody:{ug:'78',at:5}});save();await MELODY._reloadAll();rerender()}"""
LINE_UP = """async A=>{const m=TRACK.meta('g_1');await MELODY.edit('g_1',{anchors:A.map(a=>Object.assign({dur:m.dur,size:m.size},a))});MELPLAY.mapChanged()}"""
TWO_A = [{'tick': 0, 't': OFF}, {'tick': 12 * BAR, 't': round(true_t(12 * BAR), 4)}]
SAMPLE = """async(ms)=>{const S=[];const t0=performance.now();while(performance.now()-t0<ms){const el=TRACK.el(),ac=PAT.guide.ctx();
  if(ac&&el&&!el.paused)S.push([ac.currentTime,el.currentTime]);await new Promise(r=>setTimeout(r,4))}
  const log=MELPLAY.togLog();return {S,log,map:log.map(x=>MAP.toTrack('g_1',x.tick)),st:MELPLAY.state()}}"""


def gaps(r):
    """Each planned note's time against the track's time at that moment (a line fitted to the samples around it), in
    real seconds. Returns the list of gaps and the ticks they cover."""
    S, out, ticks = r['S'], [], []
    for x, mt in zip(r['log'], r['map']):
        W = [s for s in S if abs(s[0] - x['at']) < 0.25]
        if len(W) < 5 or x['at'] > S[-1][0]: continue
        n = len(W); mx = sum(s[0] for s in W) / n; my = sum(s[1] for s in W) / n
        vx = sum((s[0] - mx) ** 2 for s in W) or 1e-9
        k = sum((s[0] - mx) * (s[1] - my) for s in W) / vx
        if abs(k - x['rate']) > 0.2: continue  # a jump inside the window: not a steady stretch
        out.append((my + k * (x['at'] - mx) - mt) / x['rate']); ticks.append(x['tick'])
    return out, ticks


def tog_page(t, b, anchors=TWO_A):
    pg = fresh(t, b)
    pg.evaluate(TOG_SCORE, [])
    pg.evaluate("TRACK.open('g_1',{view:'wave'})"); on(pg, 'g_1', 'wave')
    with pg.expect_file_chooser() as fc: pg.click('#app [data-a=trkAdd]')
    fc.value.set_files(click_track()); loaded(pg)
    if anchors: pg.evaluate(LINE_UP, anchors)
    return pg


def together(b, t):
    ok = t.ok
    pg = tog_page(t, b, None)
    # the offer, once, on Notes of a song with both and no line-up
    pg.click('#app [data-a=hubView][data-v=notes]'); on(pg, 'g_1', 'notes')
    ok(until(pg, "(window.__toasts||[]).some(x=>/Line them up/.test(x))||/Line them up/.test(document.body.innerText)", 3000), 'Notes offers Line up once, on a song with both and no line-up')
    pg.evaluate("TRACK.open('g_1',{view:'wave'})"); on(pg, 'g_1', 'wave')
    ok(not pg.evaluate("LINEUP.ready('g_1')") and not pg.evaluate("MAP.count('g_1')"), 'not lined up yet: it plays as in 3.77')
    pg.evaluate("TRACK.play()"); until(pg, "TRACK.state().playing")
    ok(not pg.evaluate("MELPLAY.state().on"), 'not lined up: Play on Waveform plays the track alone')
    pg.evaluate("TRACK.pause()")
    # VS-116 · Line up with the track, from the ⋯
    pg.click('#barR [data-a=trkMenu]'); until(pg, "U.sheet==='trkMenu'")
    ok(pg.locator('#layer [data-name="guide-level-option"]').count() == 3, 'the ⋯ has the guide’s level: Off · Quiet · Full')
    pg.click('#layer [data-a=luOpen]')
    ok(until(pg, "U.sheet==='luSheet'&&document.querySelector('#layer .sheet').dataset.screen==='VS-116'"), 'Line up with the track opens (VS-116)')
    st = pg.evaluate("LINEUP.state()")
    ok(st['list'][0]['tick'] == 0 and 'first sung note' in pg.inner_text('#luStep'), 'step 1 is the first sung note')
    pg.click('#layer [data-a=luPlay]'); until(pg, "TRACK.state().playing")
    pg.wait_for_function("TRACK.now()>1.2"); pg.click('#layer [data-a=luNow]')
    t1 = pg.evaluate("LINEUP.state().list[0].t")
    ok(1.0 < t1 < 2.5, f'Now takes the track’s time ({t1:.2f} s)')
    pg.click('#layer [data-a=luPlay]'); until(pg, "!TRACK.state().playing")
    pg.evaluate("LINEUP._setT(1.95)")
    pg.click('#layer [data-a=luNudge][data-v="50"]')
    ok(abs(pg.evaluate("LINEUP.state().list[0].t") - 2.0) < 1e-6, 'a nudge moves it by 50 ms')
    # drag the strip: dragging left moves the point later
    box = pg.locator('#luStrip').bounding_box()
    pg.mouse.move(box['x'] + box['width'] / 2, box['y'] + 20); pg.mouse.down(); pg.mouse.move(box['x'] + box['width'] / 2 - box['width'] / 6, box['y'] + 20, steps=4); pg.mouse.up()
    t2 = pg.evaluate("LINEUP.state().list[0].t")
    ok(abs(t2 - 3.0) < 0.05, f'dragging the waveform moves the point (a sixth of the strip: 1 s, {t2:.2f})')
    pg.evaluate("LINEUP._setT(2.0)")
    pg.click('#layer [data-a=luAdd]')
    st = pg.evaluate("LINEUP.state()")
    late = pg.evaluate("LINEUP.lateBar('g_1')")
    ok(len(st['list']) == 2 and st['at'] == 1 and st['list'][1]['tick'] == late * BAR and 'starts' in pg.inner_text('#luStep'), f'Next: a late bar, about 80% in (bar {late + 1}): "Tap when this bar starts"')
    pg.click('#layer [data-a=luBar][data-v="-1"]')
    ok(pg.evaluate("LINEUP.state().list[1].tick") == (late - 1) * BAR, '‹ picks the bar before')
    pg.evaluate("n=>{for(let i=0;i<n;i++)document.querySelector('#layer [data-a=luBar][data-v=\"-1\"]').click()}", late - 1 - 12)
    until(pg, "LINEUP.state().list[1].tick===12*1920")
    pg.evaluate("t=>LINEUP._setT(t)", TWO_A[1]['t'])
    # Hear it: both together from 2 bars before, on the sheet's working points
    pg.click('#layer [data-a=luHear]')
    ok(until(pg, "MELPLAY.state().on&&MELPLAY.state().tryout&&TRACK.state().playing&&TRACK.state().along==='g_1'"), 'Hear it plays the track and the guide together')
    tk = pg.evaluate("MELPLAY.state().tick")
    ok(abs(tk - 10 * BAR) < BAR * 1.2, f'from 2 bars before the point ({tk})')
    pg.click('#layer [data-a=luHear]'); until(pg, "!MELPLAY.state().on")
    ok(not pg.evaluate("TRACK.state().playing"), 'Hear it again stops both')
    pg.click('#layer [data-a=luDone]'); until(pg, "!U.sheet&&MELODY.get('g_1').anchors.length===2")
    A = pg.evaluate("MELODY.get('g_1').anchors")
    ok(len(A) == 2 and A[0]['tick'] == 0 and abs(A[0]['t'] - 2) < 1e-6 and A[1]['tick'] == 12 * BAR and A[0]['dur'] == pg.evaluate("TRACK.meta('g_1').dur"),
       'Done saves the points in score.anchors, with the track’s length')
    ok(pg.evaluate("LINEUP.ready('g_1')"), 'the song is lined up')
    # the map
    m = pg.evaluate("[0,8*1920,12*1920,16*1920].map(k=>MAP.toTrack('g_1',k))")
    ok(all(abs(a - true_t(k)) < 0.002 for a, k in zip(m, [0, 8 * BAR, 12 * BAR, 16 * BAR])), f'MAP.toTrack follows both tempo marks and the stretch ({[round(x, 3) for x in m]})')
    back = pg.evaluate("[5,18.32,29.2,40].map(t=>MAP.toTrack('g_1',MAP.toTick('g_1',t)))")
    ok(all(abs(a - x) < 1e-6 for a, x in zip(back, [5, 18.32, 29.2, 40])), 'MAP.toTick is its inverse')
    one = pg.evaluate("MAP.try('g_1',[{tick:1920,t:5}]);const r=[MAP.toTrack('g_1',1920),MAP.toTrack('g_1',3840)];MAP.try(null);r")
    ok(abs(one[0] - 5) < 1e-6 and abs(one[1] - 7) < 1e-6, 'one anchor shifts')
    out = pg.evaluate("MAP.try('g_1',[{tick:0,t:0},{tick:1920,t:3}]);const r=MAP.toTrack('g_1',3840);MAP.try(null);r")
    ok(abs(out - (3 + 2 * 1.1)) < 1e-6, f'outside the anchors it carries on at the nearest stretch’s rate, held at 1.1 ({out:.2f})')
    # the bar lane: in the strip's cache key, redrawn when the anchors change
    k1 = pg.evaluate("MAP.key('g_1')")
    ok(len(pg.evaluate("MAP.bars('g_1')")) == 16, 'the bar lane has a line for every bar')
    pg.evaluate("TRACK.open('g_1',{view:'wave'})"); on(pg, 'g_1', 'wave')
    # sync at each speed, across the tempo change (bar 8 → 9)
    pg.click('#app [data-a=hubView][data-v=notes]'); on(pg, 'g_1', 'notes')
    for sp, ms in ((1, 4500), (0.5, 6000), (0.8, 5000), (1.2, 4500)):
        pg.evaluate("s=>TRACK.setSpeed(s,true)", sp)
        pg.evaluate("MELPLAY.place('g_1',7*1920)")
        pg.click('#mpPP')
        r = pg.evaluate(SAMPLE, ms)
        pg.click('#mpPP'); until(pg, "!MELPLAY.state().on")
        g, ticks = gaps(r)
        worst = max(map(abs, g)) * 1000 if g else 999
        cross = any(k >= 8 * BAR for k in ticks) and any(k < 8 * BAR for k in ticks)
        ok(len(g) >= 4 and worst < 50 and cross, f'at {sp}× the guide stays within 50 ms of the track across the tempo change ({len(g)} notes, worst {worst:.1f} ms)')
    pg.evaluate("TRACK.setSpeed(1,true)")
    # one transport: Play in Notes plays both, one sound, the guide's
    pg.evaluate("MELPLAY.place('g_1',2*1920)")
    pg.click('#mpPP')
    ok(until(pg, "MELPLAY.state().on&&MELPLAY.state().started&&TRACK.state().playing&&NOW.kind()==='melody'&&TRACK.following()==='g_1'"), 'Play in Notes plays the guide with the track under it, one sound in NOW')
    # the view switch keeps both playing, at the same place
    tk = pg.evaluate("MELPLAY.state().tick")
    pg.click('#app [data-a=hubView][data-v=wave]'); on(pg, 'g_1', 'wave')
    ok(pg.evaluate(TWO) and abs(pg.evaluate("MAP.toTick('g_1',TRACK.now())") - tk) < 1920, 'switching to Waveform keeps both playing at the same place')
    # pause on Waveform stops both
    pg.click('#trkPP')
    ok(until(pg, "!MELPLAY.state().on&&!TRACK.state().playing"), 'Pause on Waveform stops both')
    # Play on Waveform plays both
    pg.click('#trkPP')
    ok(until(pg, "MELPLAY.state().on&&MELPLAY.state().together&&TRACK.state().playing"), 'Play on Waveform plays the track with the guide under it')
    # leaving: one window, the guide's
    pg.evaluate(SONG, 'g_1')
    ok(until(pg, "FW.shown==='melody'") and pg.locator('#fw').count() == 1 and pg.evaluate("FW_KINDS.filter(k=>k.active()&&!k.own()).map(k=>k.id).join()") == 'melody', 'leaving: one window, the guide’s')
    pg.evaluate("fwPick().toggle()")
    ok(until(pg, "!MELPLAY.state().on&&!TRACK.state().playing"), 'its pause stops both')
    pg.evaluate("fwPick().toggle()")
    ok(until(pg, "MELPLAY.state().on&&TRACK.state().playing"), 'its play starts both')
    # the lock screen's buttons
    pg.evaluate("window.__ms={};const o=navigator.mediaSession.setActionHandler.bind(navigator.mediaSession);navigator.mediaSession.setActionHandler=(a,f)=>{window.__ms[a]=f;o(a,f)};0")
    pg.evaluate("fwPick().toggle()"); until(pg, "!MELPLAY.state().on"); pg.evaluate("fwPick().toggle()"); until(pg, "MELPLAY.state().on&&MELPLAY.state().started")
    pg.evaluate("__ms.pause()")
    ok(until(pg, "!MELPLAY.state().on&&!TRACK.state().playing"), 'the lock screen’s pause stops both')
    pg.evaluate("__ms.play()")
    ok(until(pg, "MELPLAY.state().on&&TRACK.state().playing&&MELPLAY.state().together"), 'its play starts both again')
    until(pg, "MELPLAY.state().started")
    pg.evaluate("__ms.seekto({seekTime:20})")
    ok(until(pg, "MELPLAY.state().started&&!MELPLAY.state().waiting&&Math.abs(MAP.toTrack('g_1',MELPLAY.state().tick)-TRACK.now())<0.1&&TRACK.now()>19.9&&TRACK.now()<22"), 'a seek moves the track and the guide follows')
    # hiding the page (locking the phone) pauses both
    pg.evaluate("Object.defineProperty(document,'hidden',{configurable:true,get:()=>true});document.dispatchEvent(new Event('visibilitychange'))")
    ok(until(pg, "!MELPLAY.state().on&&!TRACK.state().playing"), 'hiding the page (locking the phone) pauses both')
    pg.evaluate("Object.defineProperty(document,'hidden',{configurable:true,get:()=>false});document.dispatchEvent(new Event('visibilitychange'))")
    # another sound stops both: never one alone
    pg.evaluate("fwPick().toggle()"); until(pg, "MELPLAY.state().on&&TRACK.state().playing")
    pg.evaluate("PAT.tone(60)"); pg.wait_for_timeout(100)
    pg.evaluate("TRACK.playSong&&TRACK.playSong('g_1')"); until(pg, "TRACK.state().playing&&!MELPLAY.state().on", 5000)
    ok(not pg.evaluate("MELPLAY.state().on") and pg.evaluate("NOW.kind()") == 'track' and pg.evaluate("TRACK.state().along") is None, 'the track alone from a song row stops the guide and plays alone (one sound)')
    pg.evaluate("TRACK.pause()")
    # a jump, a loop wrap
    pg.evaluate("TRACK.open('g_1',{view:'notes'})"); on(pg, 'g_1', 'notes')
    pg.evaluate("MELODY.edit('g_1',{loop:{from:2*1920,to:3*1920,on:true}})"); pg.wait_for_timeout(200)
    pg.evaluate("MELPLAY.place('g_1',2*1920)"); pg.click('#mpPP')
    ok(until(pg, "MELPLAY.state().wraps>=2&&!MELPLAY.state().waiting", 8000), 'a Notes loop wraps the track, and the guide waits for it to land')
    r = pg.evaluate(SAMPLE, 2500)
    g, ticks = gaps(r)
    ok(len(g) >= 3 and max(map(abs, g)) < 0.05 and all(2 * BAR <= k < 3 * BAR for k in ticks), f'and stays with it inside the loop ({len(g)} notes, worst {max(map(abs, g or [9])) * 1000:.1f} ms)')
    ok(abs(pg.evaluate("TRACK.now()") - (true_t(2 * BAR) + true_t(3 * BAR)) / 2) < 1.2, 'the track plays the same bars')
    pg.evaluate("MELODY.edit('g_1',{loop:null})"); pg.wait_for_timeout(200)
    pg.locator('#app .mpbarbg[data-v="10"]').dispatch_event('click')
    ok(until(pg, "!MELPLAY.state().waiting&&Math.abs(TRACK.now()-MAP.toTrack('g_1',10*1920))<0.6&&MELPLAY.state().on"), 'tapping a bar while playing moves both there')
    # J while together: both stop and the guide runs back alone; L starts both from there
    pg.evaluate("document.activeElement&&document.activeElement.blur()")
    pg.keyboard.press('j'); pg.wait_for_timeout(400)
    ok(not pg.evaluate("TRACK.state().playing") and not pg.evaluate("MELPLAY.state().on"), 'J pauses the track; the guide runs back alone')
    pg.keyboard.press('l')
    ok(until(pg, "MELPLAY.state().on&&MELPLAY.state().together&&TRACK.state().playing"), 'L starts both again from there')
    pg.keyboard.press('k'); until(pg, "!MELPLAY.state().on")
    ok(not pg.evaluate("TRACK.state().playing"), 'K stops both')
    # a recording stops both cleanly
    pg.click('#mpPP'); until(pg, "MELPLAY.state().on&&TRACK.state().playing")
    pg.evaluate("NOW.start('rec','x',()=>{})"); pg.wait_for_timeout(200)
    ok(not pg.evaluate("MELPLAY.state().on") and not pg.evaluate("TRACK.state().playing"), 'a recording started while both play stops both')
    pg.evaluate("NOW.ended('rec')")
    # loops across the views
    pg.evaluate("MELODY.edit('g_1',{loop:{from:4*1920,to:6*1920,on:true}})"); pg.wait_for_timeout(200); pg.evaluate("rerender()")
    pg.click('#app [data-a=mpUseTrack]'); pg.wait_for_timeout(200)
    L = pg.evaluate("songById('g_1').loop")
    ok(L and abs(L['start'] - true_t(4 * BAR)) < 0.02 and abs(L['end'] - true_t(6 * BAR)) < 0.02 and L['on'], f'Use on the track copies the Notes loop across through the map ({L})')
    ok(pg.locator('#app .mptrkloop').count() >= 1, 'Notes shows the track’s loop, faintly')
    pg.evaluate("TRACK.open('g_1',{view:'wave'})"); on(pg, 'g_1', 'wave')
    pg.evaluate("TRACK.loopTo('g_1',MAP.toTrack('g_1',9*1920+200),MAP.toTrack('g_1',11*1920-200))"); pg.evaluate("rerender()")
    pg.click('#app [data-a=trkUseSheet]'); pg.wait_for_timeout(300)
    SL = pg.evaluate("MELODY.get('g_1').loop")
    ok(SL['from'] == 9 * BAR and SL['to'] == 11 * BAR and SL['on'], f'Use on the sheet copies the track’s loop to the bars it covers ({SL})')
    pg.click('#trkPP')
    ok(until(pg, "MELPLAY.state().wraps>=1&&!MELPLAY.state().waiting", 12000) and pg.evaluate(TWO), 'on Waveform the track’s own loop wraps both')
    pg.click('#trkPP'); until(pg, "!MELPLAY.state().on")
    # the guide's level
    pg.click('#barR [data-a=trkMenu]'); until(pg, "U.sheet==='trkMenu'")
    pg.click('#layer [data-a=luLevel][data-v=off]')
    ok(pg.evaluate("JSON.parse(localStorage.getItem('vocalSongPrefs')).guideLevel") == 'off' and pg.evaluate("LINEUP.gain()") == 0, 'the level is kept on this device (Off)')
    pg.evaluate("U.sheet=null;rerender()")
    pg.click('#trkPP'); pg.wait_for_timeout(300)
    ok(pg.evaluate("TRACK.state().playing") and not pg.evaluate("MELPLAY.state().on"), 'guide Off: Play on Waveform plays the track alone')
    pg.evaluate("TRACK.pause();LINEUP.setLevel('quiet')")
    ok(pg.evaluate("LINEUP.gain()") == 0.35, 'Quiet plays the guide more softly')
    pg.evaluate("LINEUP.setLevel('full')")
    # the bar lane redraws when the anchors change
    pg.evaluate("TRACK.setLevel(0)"); pg.wait_for_timeout(200)
    pg.evaluate("MAP.try('g_1',[{tick:0,t:2.5}])")
    k2 = pg.evaluate("MAP.key('g_1')"); pg.evaluate("MAP.try(null)")
    ok(k1 != k2, 'the bar lane’s cache key changes with the anchors (G8)')
    # the track replaced with another length: Check line-up, and playing together is off until Done
    pg.evaluate("(()=>{const o=Parts.toast;Parts.toast=(t,x)=>{if(/^Check line-up/.test(t))window.__ckMsg=1;return o(t,x)}})()")
    pg.evaluate("TRACK.expect('g_1')"); pg.set_input_files('#trackIn', track()); loaded(pg)
    ok(pg.evaluate("LINEUP.check('g_1')") and not pg.evaluate("LINEUP.ready('g_1')") and len(pg.evaluate("MELODY.get('g_1').anchors")) == 2, 'a track of another length keeps the line-up, marked Check line-up')
    pg.click('#trkPP'); pg.wait_for_timeout(300)
    ok(pg.evaluate("TRACK.state().playing") and not pg.evaluate("MELPLAY.state().on"), 'and the track plays alone until it’s checked')
    pg.evaluate("TRACK.pause()")
    pg.click('#barR [data-a=trkMenu]'); until(pg, "U.sheet==='trkMenu'")
    ok('Check line-up' in pg.inner_text('#layer'), 'the ⋯ says Check line-up')
    pg.click('#layer [data-a=luOpen]'); until(pg, "U.sheet==='luSheet'")
    pg.click('#layer [data-a=luDone]'); until(pg, "!U.sheet")
    ok(until(pg, "LINEUP.ready('g_1')&&!LINEUP.check('g_1')"), 'Done there plays them together again')
    # Clear line-up, with Undo. The replaced track's own message comes 1.8 s after it, and would take Undo's place
    until(pg, "window.__ckMsg", 4000)
    hold_toasts(pg)
    pg.click('#barR [data-a=trkMenu]'); until(pg, "U.sheet==='trkMenu'")
    pg.click('#layer [data-a=luClear]')
    ok(until(pg, "!LINEUP.ready('g_1')&&MELODY.get('g_1').anchors.length===0"), 'Clear line-up removes the points')
    until(pg, "[...document.querySelectorAll('.pk-toast')].some(e=>/Line-up cleared/.test(e.textContent))"); settle(pg)  # its own toast, not the last one leaving
    pg.click('.pk-toast:not(.pk-leaving) .pk-toast-undo')
    ok(until(pg, "MELODY.get('g_1').anchors.length===2"), 'and Undo puts them back')
    pg.close()
    # the anchors' load check and the backup round trip
    from test_melody import export, importing
    pg = tog_page(t, b, None)
    bad = [{'tick': 0, 't': 2}, {'tick': 960, 't': 1}, {'tick': -5, 't': 3}, {'tick': 1920, 't': float('nan')}, 'x', None,
           {'tick': 3840, 't': 9, 'dur': 'long'}, {'tick': 3840, 't': 10}, {'tick': 5760, 't': 12, 'dur': 42, 'size': 5, 'ext': 'kept'}]
    pg.evaluate("async A=>{A[3].t=NaN;await MELODY._put('g_1',Object.assign(MELODY.get('g_1'),{anchors:A,rev:2}),1);await MELODY._reloadAll()}", bad)
    got = pg.evaluate("MELODY.get('g_1').anchors")
    ok([(a['tick'], a['t']) for a in got] == [(0, 2), (3840, 9), (5760, 12)] and 'dur' not in got[1] and got[2].get('ext') == 'kept',
       f'loading drops bad anchors, one by one (not rising, negative, not numbers), and keeps fields it doesn’t know ({got})')
    pg.evaluate(LINE_UP, TWO_A)
    txt = export(pg)
    import json
    p = json.loads(txt)
    ok([(a['tick'], a['t']) for a in p['melodies'][0].get('anchors', [])] == [(x['tick'], x['t']) for x in TWO_A], 'a backup carries the anchors')
    pg.evaluate("async()=>{await MELODY._put('g_1',Object.assign(MELODY.get('g_1'),{anchors:[],rev:99}),MELODY.get('g_1').rev);await MELODY._reloadAll()}")
    good = os.path.join(os.path.dirname(click_track()), 'with-lineup.json'); open(good, 'w').write(txt)
    importing(pg, good); pg.click('[data-a=importYes]'); until(pg, "U.sheet===null", 10000)
    ok(until(pg, "MELODY.has('g_1')&&MELODY.get('g_1').anchors.length===2&&LINEUP.ready('g_1')"), 'restoring it brings the line-up back')
    pg.close()
    # Q86 together: an octave change is heard at once, and a held note sounds its rest from a jump, once
    pg = tog_page(t, b)
    pg.evaluate("TRACK.open('g_1',{view:'notes'})"); on(pg, 'g_1', 'notes')
    pg.evaluate("(()=>{window.__n=[];const g=PAT.guide,o=g.note;g.note=function(m,at,d){window.__n.push({m,d});return o.apply(this,arguments)}})()")
    pg.evaluate("MELPLAY.play(0)"); until(pg, "MELPLAY.state().started&&__n.length>=2")
    n = pg.evaluate("MELODY.edit('g_1',{octave:-1}).then(()=>__n.length)")
    ok(until(pg, "n=>__n.length>=n+3", 6000, n) and pg.evaluate("n=>__n.slice(n).every(x=>x.m<60)", n) and pg.evaluate(TWO), 'Lower while both play: every note after it is an octave down, and both carry on')
    pg.evaluate("MELPLAY.stop()")
    pg.evaluate("""async()=>{const s=MELODY.get('g_1');await MELODY._put('g_1',Object.assign({},s,{rev:s.rev+1,octave:0,notes:[{tick:960,len:6720,midi:67},{tick:7680,len:960,midi:64}]}),s.rev);MELPLAY.mapChanged()}""")
    pg.evaluate("__n.length=0;MELPLAY.play(1920)")
    until(pg, "MELPLAY.state().started&&MELPLAY.state().tick>4800", 9000)
    r = pg.evaluate("[__n.map(x=>x.m),MELPLAY.state().replans]")
    ok(len(r[0]) >= 1 and set(r[0]) == {67} and len(r[0]) == r[1], f'started inside a held note, its rest sounds with the track; the small corrections never sound it again ({r})')
    pg.evaluate("MELPLAY.stop()"); pg.close()
    # random taps across both views while together: never one sound alone, never two windows
    pg = tog_page(t, b)
    import random
    rnd = random.Random(71)
    pg.evaluate("TRACK.open('g_1',{view:'notes'})"); on(pg, 'g_1', 'notes')
    bad_steps = []
    for i in range(70):
        act = rnd.choice(['play', 'play', 'view', 'view', 'bar', 'leave', 'win', 'back', 'seek', 'level', 'speed'])
        if act == 'play':
            sel = '#mpPP' if pg.locator('#mpPP').count() else '#trkPP'
            if pg.locator(sel).count(): pg.click(sel)
        elif act == 'view':
            v = rnd.choice(['wave', 'notes'])
            if pg.locator(f'#app [data-a=hubView][data-v={v}]').count(): pg.click(f'#app [data-a=hubView][data-v={v}]')
        elif act == 'bar':
            n = pg.locator('#app .mpbarbg').count()
            if n: pg.locator('#app .mpbarbg').nth(rnd.randrange(n)).dispatch_event('click')
        elif act == 'leave': pg.evaluate(SONG, 'g_1')
        elif act == 'win': pg.evaluate("fwPick()&&fwPick().toggle()")
        elif act == 'back': pg.evaluate("TRACK.open('g_1',{view:TRACK.view('g_1')})")
        elif act == 'seek': pg.evaluate("t=>TRACK.state().along&&TRACK.seek(t)", rnd.uniform(0, 38))
        elif act == 'level': pg.evaluate("v=>LINEUP.setLevel(v)", rnd.choice(['off', 'quiet', 'full']))
        elif act == 'speed': pg.evaluate("v=>TRACK.setSpeed(v,true)", rnd.choice([0.5, 0.8, 1, 1.2]))
        pg.wait_for_timeout(rnd.choice([30, 120, 400]))
        st = pg.evaluate("(()=>{const g=MELPLAY.state(),tr=TRACK.state();return {g:g.on,tog:g.together,tr:tr.playing,al:tr.along,fw:[...document.querySelectorAll('#fw')].filter(e=>e.offsetParent!==null||getComputedStyle(e).display!=='none').length}})()")
        if st['g'] and st['tog'] and not st['tr'] and pg.evaluate("MELPLAY.state().started"):
            pg.wait_for_timeout(300)
            if pg.evaluate("MELPLAY.state().on&&MELPLAY.state().started&&!TRACK.state().playing"): bad_steps.append((i, act, 'guide alone'))
        if st['tr'] and st['al'] and not st['g']: bad_steps.append((i, act, 'track owned by a stopped guide'))
        if st['fw'] > 1: bad_steps.append((i, act, 'two windows'))
    ok(not bad_steps, f'70 random taps across both views while together: never the guide alone or a stopped owner, never two windows ({bad_steps[:4]})')
    pg.close()


def run(b, t):
    for name in ('doors', 'speed', 'sheet', 'guard', 'writers', 'keys', 'together'):
        if name in PARTS: globals()[name](b, t)
