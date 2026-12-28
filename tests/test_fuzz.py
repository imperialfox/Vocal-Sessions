"""Random-tap tester: taps, types, scrolls, resizes and reloads at random, checking after every step that nothing is broken.
Each seed is a repeatable run. More steps:  VS_FUZZ_STEPS=2000 python tests/run.py fuzz"""
import os, json, random, collections
from harness import with_song_practice, OUT, ready, now, iso, url, APP_PATH, fix

STEPS = int(os.environ.get('VS_FUZZ_STEPS', '200'))
# 3.19: a short synthetic track (tones with gaps), written once
TONES = os.path.join(OUT, 'fuzz-tones.wav')
if not os.path.exists(TONES):
    import wave, struct, math
    with wave.open(TONES, 'wb') as _w:
        _w.setnchannels(1); _w.setsampwidth(2); _w.setframerate(8000)
        _w.writeframes(b''.join(struct.pack('<h', int(6000 * math.sin(i / 4)) if (i // 4000) % 2 == 0 else 0) for i in range(8000 * 12)))
SEEDS = [int(s) for s in os.environ.get('VS_FUZZ_SEEDS', '11,12,13,14').split(',')]
SIZES=[(390,844,True),(375,667,True),(852,393,True),(820,1180,True),(1180,820,True),(1440,900,False),(320,568,True)]
TEXTS=['','x','  ','<b>bold</b> & "quotes" \'single\'','😀🎤 emoji','A'*300,'-5','0','999999','12.7','#tag','Line\nbreak']
INV=r"""(()=>{const p=[];const L=document.getElementById('layer');
 if(document.documentElement.scrollWidth>innerWidth+1)p.push('sideways scroll '+document.documentElement.scrollWidth+'>'+innerWidth);
 if(U.sheet&&!L.querySelector(':is(.sheet,.pk-alert,.pk-actions):not(.pk-leaving)'))p.push('sheet state "'+U.sheet+'" but nothing shown');
 if(!U.sheet&&L.querySelector(':is(.sheet,.pk-alert,.pk-actions):not(.pk-leaving)'))p.push('sheet shown without state');
 if(isFlow(U.view)&&!X)p.push('in a session view with no session');
 if(document.querySelector('[data-screen="VS-???"]'))p.push('a screen with no ID in the register (js/register.js): '+SCR.viewKey()+(U.sheet?' · sheet:'+U.sheet:''));
 if(!U.sheet&&!U.view&&!U.sList&&!document.querySelector('[data-a=tab]'))p.push('no way to switch tabs');
 if(U.view==='lyr'&&!songById(U.songId))p.push('song screen with no song');
 D.songs.forEach(s=>{if(s.order&&s.order.some(x=>!s.sections[x.sid]))p.push('song '+s.id+' points at a missing section');});
 if(isFlow(U.view)&&!U.sheet&&!document.querySelector('#dock [data-a=cta]'))p.push('session view without its action button');
 for(const k in D.months){const v=D.months[k];if(!(v>=0)||!isFinite(v))p.push('bad month '+k+'='+v);}
 D.sessions.concat(D.songSessions).forEach(s=>{if(!(s.mins>0)||!isFinite(s.mins))p.push('bad mins '+s.id+'='+s.mins);if(isNaN(new Date(s.date)))p.push('bad date '+s.id);});
 for(const k in D.ex){const e=D.ex[k];if(!(e.n>=0))p.push('bad ex count '+k+'='+e.n);if(e.last&&isNaN(new Date(e.last)))p.push('bad last '+k);}
 const txt=(document.getElementById('app').innerText+' '+L.innerText+' '+document.getElementById('bar').innerText);
 if(/\bundefined\b|\bNaN\b|\[object Object\]|\bnull\b/.test(txt))p.push('bad text: '+(txt.match(/.{0,40}(undefined|NaN|\[object Object\]|\bnull\b).{0,30}/)||[''])[0]);
 if(X&&X.paused&&!X.pausedAt)p.push('paused without time');
 if(!rec&&(document.querySelector('.sgmodes.locked,.spmenus.locked,.recbar')))p.push('song locked or recording bar shown without recording');
 if(!!document.querySelector('#dock .hcap')!==(recallOn()&&!U.sheet&&!rec))p.push('hint capsule shown when it shouldn\'t be, or missing in Recall');
 if(document.querySelector('.hx:not(.zm .hx)')&&!recallOn())p.push('hidden letters outside Recall'); // a zoom's still copy of a Recall page doesn't count
 // Q96 the small head and the page's own dock are on the Song page on iPhone, and nowhere else
 if(!!document.getElementById('spcond')!==(!!SPAGE.here()&&!CLOCK.editingHead()))p.push('the small head is on the wrong page, or missing');
 if(SPAGE.settling()&&!SPAGE.here())p.push('a page still settling after the Song page');
 const fw=document.getElementById('fw'),ae=document.activeElement,typing=KEYS.typing();  // Q63: the app's own check, so the lyrics editor counts
 if(FW.shown){if(U.sheet||Parts.open||L.querySelector('#lyc > *'))p.push('floating window over a sheet');if(rec&&FW.shown!=='rectrack')p.push('floating window while recording');
   if(FW.shown==='session'&&isFlow(U.view))p.push('session window on its own screen');
   const r=fw.getBoundingClientRect();if(!FW.drag&&!FW.stopSpring&&!FW.swap&&!FW.tuck&&!fw.getAnimations().length&&(r.left<-1||r.right>innerWidth+1||r.top<-1||r.bottom>innerHeight+1))p.push('floating window off screen');}
 else if(X&&X.start&&!LAUNCH.busy()&&!FW.shut&&!FW_KINDS.find(k=>k.id==='session').own()&&!U.sheet&&!U.clock&&!Parts.open&&!L.querySelector('#lyc > *')&&!rec&&!U.sFocus&&!typing)p.push('session running but no floating window');
 // Q26: tucked at the edge, its tab is always there to bring it back, and never without a window
 {const tb=document.getElementById('fwtab'),tab=!!tb&&!tb.hidden;if(FW.shown&&FW.tuck&&!tab)p.push('a tucked window with no tab');if(tab&&!(FW.shown&&FW.tuck))p.push('a tab with no tucked window');
  if(tab){const q=tb.getBoundingClientRect();if(q.left<-1||q.right>innerWidth+1||q.top<-1||q.bottom>innerHeight+1)p.push('the tab off screen')}}
 // Q63: the window on screen is the one fwPick() gives now; reported only once it has been out of step for 500 ms
 {const k=fwPick(),want=k?k.id:null,have=FW.shown||null,o=window.__fwOut;
  if(want===have)window.__fwOut=null;else if(!o)window.__fwOut={at:Date.now()};else if(Date.now()-o.at>=500)p.push('floating window out of step with the app');}
 if(FW.ctl&&FW.shown!=='video')p.push('picture-in-picture controls on another kind');
 if(FW.shown&&FW.shown!=='session'&&FW.shown!=='coachpill'&&FW.dis[FW.shown])p.push('a closed sound’s window came back without a play');
 if(FW.shown&&FW.shown!=='session'&&FW.shown!=='coachpill'&&FW.shown!=='rectrack'&&!document.querySelector('#fw [data-a=fwX]'))p.push('a sound’s window without its ✕');
 // Q19 the one-page session: the Coach pill only there, never with the video's window; nothing jumped ahead
 if(FW.shown==='coachpill'&&!COACH.sessWant())p.push('the Coach pill away from the session’s page');
 if(isFlow(U.view)&&U.view!=='song'&&X&&!X.fEnd&&U.view!=='found'&&!U.sheet)p.push('a later step open before Foundation was logged');
 if(document.querySelector('#app .osec.preview [data-a]:focus'))p.push('the faded next step took focus');
 if(OP.state().pull&&!isFlow(U.view))p.push('a pull left on outside the session');
 const cv=document.getElementById('cv'),cvs=document.querySelector('#app .cv-slot');
 if(document.querySelectorAll('video').length>1)p.push('more than one video element');
 if(cv&&cvs&&!cvs.contains(cv))p.push('coach video not in its slot');
 if(FW.shown==='video'&&(cvs||U.view==='coach'))p.push('video window on its own screen');
 if(FW.shown==='video'&&cv&&!fw.contains(cv))p.push('video window without the video');
 if(LAUNCH.busy()){window.__lb=window.__lb||performance.now();if(performance.now()-window.__lb>8000)p.push('launch ripple stuck')}else window.__lb=0;
 // stuck is one zoom busy for 5 s: between two checks (seconds apart on a slow machine) a zoom can end and another start
 if(!window.__zi)window.__zi=setInterval(()=>{if(!ZOOM.busy())window.__zb=0},30);
 if(ZOOM.busy()){window.__zb=window.__zb||performance.now();if(performance.now()-window.__zb>5000)p.push('card zoom stuck')}else{window.__zb=0;
   if(document.querySelector('.zm'))p.push('a zoom layer left behind');if(document.querySelector('.zm-src'))p.push('a card left hidden after a zoom');}
 const ck=CLOCK.state();
 if(ck.wake&&!(ck.run&&songShown()&&songShown().id===ck.songId))p.push('wake lock held while not timing');
 if(FW.shown==='clock'&&FW_KINDS.find(k=>k.id==='clock').own())p.push('play-along window on its own screen');
 if(ck.on&&!TRACK.has(ck.songId))p.push('play-along without the song’s track on this device (Q05)');
 if(ck.punch&&!ck.run)p.push('a punch-in left on while not playing along');
 if(CLOCK.lineMenu()&&!document.getElementById('lmenu'))p.push('a line’s hold menu open with no menu');
 if(document.getElementById('lmenu')&&!document.querySelector('#layer .pk-lift-clone'))p.push('a hold menu without its lifted line');
 if(Parts.open===0&&document.querySelector('#layer .pk-dim.pk-on'))p.push('the page left dimmed with nothing open (Q41)');
 if(!document.getElementById('ckpa').hidden&&!(ck.on&&songShown()&&!U.sEdit))p.push('play-along view shown without play-along');
 if(document.documentElement.classList.contains('ckplay')&&document.getElementById('ckpa').hidden)p.push('page scrolling locked without play-along');
 const tk=TRACK.state();
 if(FW.shown==='track'&&U.view==='trk'&&U.songId===tk.id)p.push('track window on its own screen');
 if(tk.playing&&!tk.along&&!FW.shown&&!FW.shut&&!(U.view==='trk'&&U.songId===tk.id)&&!LAUNCH.busy()&&!U.sheet&&!U.clock&&!Parts.open&&!L.querySelector('#lyc > *')&&!rec&&!U.sFocus&&!typing)p.push('track playing with no way back to it');
 if(tk.playing&&((COACH.el()&&!COACH.el().paused)||(typeof player!=='undefined'&&player&&!player.paused)||(ck.run&&!tk.along)))p.push('two sounds at once');
 if(tk.along&&!ck.run)p.push('the track playing along without play-along (Q02)');
 if(COACH.el()&&!COACH.el().paused&&((typeof player!=='undefined'&&player&&!player.paused)||ck.run))p.push('two sounds at once (video)');
 if(typeof player!=='undefined'&&player&&!player.paused&&ck.run)p.push('two sounds at once (take and play-along)');
 if(tk.loaded&&!songById(tk.id))p.push('a deleted song’s track still loaded');
 if(U.view==='trk'&&TRACK.view()!=='notes'&&!U.sheet&&TRACK.has(U.songId)&&tk.loaded&&tk.id===U.songId&&!document.querySelector('#dock .trktr, #dock .trkmd'))p.push('track player without its transport');
 // Q64 the song player: the guide is one more sound, it floats when you leave, and the page shows the view it says
 const gd=MELPLAY.state();
 if(gd.on&&(tk.playing||(COACH.el()&&!COACH.el().paused)||(typeof player!=='undefined'&&player&&!player.paused)||ck.run))p.push('two sounds at once (the guide)');
 if(gd.on&&!FW.shown&&!FW.shut&&!(U.view==='trk'&&TRACK.view()==='notes')&&!LAUNCH.busy()&&!U.sheet&&!U.clock&&!Parts.open&&!L.querySelector('#lyc > *')&&!rec&&!U.sFocus&&!typing)p.push('guide playing with no way back to it');
 const hb=document.querySelector('#app .hub');
 if(U.view==='trk'&&hb&&hb.dataset.view!==TRACK.view())p.push('the song player shows the other view');
 if(document.querySelector('#dock .pk-tabbar')&&!document.querySelector('#dock .pk-tab[data-v=find]'))p.push('tab bar without Search');
 if(U.tab==='find'&&!U.view&&!document.getElementById('fq'))p.push('Search without its field');
 if(U.tab==='find'&&!U.view&&!document.querySelector('.on[data-a=tab][data-v=find]')&&document.querySelector('[data-a=tab][data-v=find]'))p.push('Search open but its tab not picked');
 if(document.querySelector('#dock .pk-dock.pk-searching')&&!(U.tab==='find'&&!U.view))p.push('the search field open off Search');
 {const c=document.querySelector('#dock .findrow.pk-searching .pk-search-field');if(FW.shown&&c&&!FW.drag&&!FW.stopSpring&&!FW.swap&&!fw.getAnimations().length&&!c.getAnimations().length){const a=fw.getBoundingClientRect(),q=c.getBoundingClientRect();if(!(a.right<=q.left||q.right<=a.left||a.bottom<=q.top||q.bottom<=a.top))p.push('floating window over the search field')}}
 if(document.querySelector('#dock .pk-folded'))p.push('the tab bar folded (it never should: D01)');
 if(document.querySelector('.zm.push')&&!ZOOM.busy())p.push('a push layer left behind');
 // Q03 marks: no marks sheet without a selection, no selection outside the Marks side, and every song's marks valid
 if(document.getElementById('mksheet')&&!(SG.sel&&U.sEdit==='annotate'))p.push('marks sheet without a selection');
 if(document.querySelector('#app .w.on')&&U.sEdit!=='annotate')p.push('selected words outside the Marks side');
 // Q04 the peek card: never without its marks sheet (and its button), never two
 if(document.getElementById('mkpeek')&&!document.querySelector('#mksheet .mkb[data-v="'+MKG.state().peek+'"]'))p.push('a peek card left on screen without its marks sheet');
 if(document.querySelectorAll('.mkpeek').length>1)p.push('two peek cards');
 if(U.view==='guide'&&!document.querySelector('#barL [data-a=gdBack]'))p.push('a guide page without Back');
 for(const s of D.songs)for(const k in s.sections||{}){const c=s.sections[k];if(!Array.isArray(c.marks))p.push('a section without marks');else if(JSON.stringify(mkCleanList(c.marks,c.lines).map(m=>m.id))!==JSON.stringify(c.marks.map(m=>m.id)))p.push('a mark that isn’t valid: '+JSON.stringify(c.marks).slice(0,80));}
 try{JSON.parse(localStorage.getItem('vocalTracker'))}catch(e){p.push('saved data unreadable')}
 const sumOk=Object.keys(D.months).length>=0;
 return p;})()"""
# Q63: the window's state, printed when a window check fails: what's shown and what the app would pick now and why
FW_STATE=r"""(()=>{const f=document.getElementById('fw'),L=document.getElementById('layer'),k=fwPick(),r=f?f.getBoundingClientRect():null,B=(()=>{try{return fwBounds()}catch(e){return String(e)}})();
 const kinds={};for(const x of FW_KINDS){let a,o;try{a=!!x.active()}catch(e){a='error'}try{o=!!x.own()}catch(e){o='error'}kinds[x.id]={active:a,own:o,closed:!!FW.dis[x.id]}}
 return {shown:FW.shown,hidden:f?f.hidden:null,kindOnEl:f?f.dataset.kind||null:null,pick:k?k.id:null,
  why:{sheet:U.sheet||null,parts:!!Parts.open,lyrics:!!(L&&L.querySelector('#lyc > *')),clock:!!U.clock,overlay:overlayOpen(),search:!!U.sFocus,typing:KEYS.typing(),recording:!!rec,launch:LAUNCH.busy(),shut:!!FW.shut,noData:!D},
  kinds,view:U.view||null,tab:U.tab,corner:FW.corner,pos:FW.pos,rect:r&&{l:Math.round(r.left),t:Math.round(r.top),w:Math.round(r.width),h:Math.round(r.height)},room:B,screen:[innerWidth,innerHeight],
  dragging:!!FW.drag,springing:!!FW.stopSpring,swapping:!!FW.swap,tucked:FW.tuck||null,hiding:!!FW.hideAnim,anims:f?f.getAnimations().length:0,now:NOW.kind()}})()"""
WINDOW_CHECKS = ('session running but no floating window', 'a closed sound’s window came back without a play', 'floating window off screen',
                 'floating window over a sheet', 'floating window over the search field', 'floating window out of step with the app')
# with a sheet open, only the sheet is in reach, and the length picker when it pops over the sheet (it lives on <body>)
# Q59: old tags are cleared first, so a number points at one button only (the page's own buttons kept theirs
# behind the length picker, and the tap went to the page's button under the picker's dim)
VIS=r"""(()=>{document.querySelectorAll('[data-fz]').forEach(e=>e.removeAttribute('data-fz'));const L=document.getElementById('layer');const pk=document.getElementById('ckpk');const root=pk||(L.querySelector('.pk-layer>:not(.pk-dim):not(.pk-toast):not(.pk-leaving),.clock')?L:document);
 const els=[...root.querySelectorAll('[data-a],input:not([type=file]),textarea')].filter(e=>{const r=e.getBoundingClientRect();if(r.width<2||r.height<2)return false;if(r.bottom<0||r.top>innerHeight||r.right<0||r.left>innerWidth)return false;
   const cx=Math.min(innerWidth-1,Math.max(0,r.left+r.width/2)),cy=Math.min(innerHeight-1,Math.max(0,r.top+r.height/2));const t=document.elementFromPoint(cx,cy);return t&&(t===e||e.contains(t)||t.closest('[data-a]')===e);});
 return els.map((e,i)=>{e.setAttribute('data-fz',i);return {i,a:e.dataset.a||e.tagName.toLowerCase(),v:e.dataset.v||'',k:e.dataset.k||'',id:e.id||'',type:e.type||''};});})()"""
# no microphone here: Record shows on a selected section, but recording itself is covered by test_recording and test_sections
SKIP = {'importPick', 'checkPick', 'exportSave', 'saveReadme', 'rec', 'sgRec', 'apSing', 'coachAdd', 'coachFS', 'trkAdd', 'trkReplace', 'sgAddPick', 'ckAddTrack',
        'melAdd', 'sgAddPdf', 'melReplaceAsk',  # Q42: the sheet music file pickers, like the track's
        'setTheme',  # Q76: opens Classic, another page (test_theme covers it)
        'tkAgain'}  # Q70: the Takes page's Record again records, as sgRec does
HEAVY = ('sgOpen','sgSec','sgTakes','playTake','star','sgMode','sgHint','sgHMenu','sgSetHint','sgRMenu','sgOrder','sgAnywhere','sgEdit','sgWord','sgEditMode','mkLayer','mkPick','mkOpt','mkText','mkRm','mkKeep','mkClear','sgOMove','sgORemove','sgNew','sgSplit','sgSave','sgSearchEnd','sgListEdit','sgToggle','sgCue','sgUnlink','start','songStart','resume','cta','ring','rcue','rown','flowOpen','flowDone','rSort','rSortPick','finHere','wTog','saveHow','skipHow','editSess','saveEdit','exNote','takeNote','addWord','saveWord',
         'longOk','pauseToggle','fwOpen','fwToggle','clock','sheet','calDay','calSession','eflv','input','textarea',
         # 3.18 Song Clock
         'ckGrid','ckTile','ckLine','ckPP','ckNudge','ckCheckDone','ckLen','ckPickSet','ckPencil','ckHeadDone',
         # Q96 the Song page on iPhone: its menus, Timing and Done, and Song controls as a list
         'spMenu','spMenuClose','spPlaying','spSwitch','spTime','spOff','spDo',
         # Q05 Song Clock: Tap Re-Anchor (Retime, Flag, the hold menu, suggested breaths, the line lane's row)
         'ckRetime','ckRetimeNow','ckFlag','ckLmClose','ckLmRetime','ckLmPlay','ckLmMark','sgSugBr','trkLnStart','trkLnEnd','trkLnX',
         # 3.19 the track player
         'trkOpen','trkPP','trkLoop','trkSet','trkLevel','trkRow','trkToStart','trkMenu','trkBack',
         # 3.20 songs, takes and markers
         'sgRowPlay','fwX','fwVTap','fwSkip','fwLv','fwTab','tkOpenAll','tkTab','tkTap','tkPlay','tkSkip','tkStar','tkMenu','tkRename','tkNameDone','tkPost','tkStamp','tkNudge','tkCJump','tkDel','tkReview','tkBack',
         'sgAddMode','sgAddLen','sgLenUnlinkYes','sgLenRelinkYes','ckRelink','trkMkAdd','trkChip','trkChipLoop','trkEndHere','trkMkMove','trkMkDel',
         # 3.22 Search
         'findKind','findTrack','findMore','findLyr','findTake','findRecent','findRmRecent','findClear','findCancel',
         # Q04 the Marks guide
         'gdOpen','gdBack','gdKey','gdKeyRow','gdPeekClose','gdPeekMore')

def run(b, t):
    found = collections.OrderedDict()
    state = {}  # Q63: the window's state when a window check first failed
    def note(key, trace):
        if key not in found: found[key] = list(trace)[-12:]
    for seed in SEEDS:
        R = random.Random(seed); w, h, touch = R.choice(SIZES)
        ctx = b.new_context(viewport={'width': w, 'height': h}, has_touch=touch, color_scheme=R.choice(['light', 'dark']), accept_downloads=True,
                            timezone_id='Europe/London', locale='en-GB')
        pg = ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append('JavaScript error: ' + str(e).split('\n')[0]))
        pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
        pg.on('dialog', lambda d: d.dismiss())
        pg.goto(url(APP_PATH))
        data = with_song_practice(); data['songSessions'][0]['takes'] = ['tA']
        pg.evaluate("o=>{localStorage.clear();localStorage.setItem('vocalTracker',JSON.stringify(o))}", data); pg.reload(); ready(pg)
        pg.evaluate("l=>{U.sDraft={step:1,title:'river song',artist:'',text:l};U.sDraft.blocks=splitBlocks(l);U.sDraft.step=2;sgSaveDraft();U.view=null;U.tab='today';render()}",
                    "[Verse]\nPaper boats along the gutter\n\n[Chorus]\nCarry me over\nLet the river know\n\n[Chorus]\nCarry me over\nLet the river know")
        pg.evaluate("putTake({id:'tA',songId:'g_1',created:Date.now()-864e5,len:30,size:5000,type:'audio/mp4',star:false,blob:new Blob([new Uint8Array(5000)],{type:'audio/mp4'})}).then(refreshTakes).then(rerender)")
        # 3.18: the river song is timed, so play-along and Check timing are in reach of the random taps (Q05: with its track, below)
        pg.evaluate("(()=>{const s=D.songs.find(x=>x.name==='River Song'),L=ckLines(s);ckStore(s,L,ckSpread(s,L,[0,10,20]),[true,true,true],L.map(()=>false),{est:true})})()")
        # a take from the river song's first chorus, so a section has takes and its sheet can open
        pg.evaluate("(()=>{const s=D.songs.find(x=>x.name==='River Song');return putTake({id:'tB',songId:s.id,o:s.order[1].o,created:Date.now()-2*864e5,len:14,size:5000,type:'audio/mp4',star:true,blob:new Blob([new Uint8Array(5000)],{type:'audio/mp4'})}).then(refreshTakes).then(rerender)})()")
        # 3.20: a playable take on the river song with a name and a comment, so the takes sheet's player is in reach too
        pg.evaluate("(()=>{const s=D.songs.find(x=>x.name==='River Song'),n=8000*3,b=new ArrayBuffer(44+n*2),v=new DataView(b),w=(o,t)=>[...t].forEach((c,i)=>v.setUint8(o+i,c.charCodeAt(0)));w(0,'RIFF');v.setUint32(4,36+n*2,true);w(8,'WAVE');w(12,'fmt ');v.setUint32(16,16,true);v.setUint16(20,1,true);v.setUint16(22,1,true);v.setUint32(24,8000,true);v.setUint32(28,16000,true);v.setUint16(32,2,true);v.setUint16(34,16,true);w(36,'data');v.setUint32(40,n*2,true);for(let i=0;i<n;i++)v.setInt16(44+i*2,Math.round(Math.sin(i/9)*3000),true);const bl=new Blob([b],{type:'audio/wav'});s.takeNotes={tC:{name:'Keeper',comments:[{t:1,text:'Breathe'}]}};save();return putTake({id:'tC',songId:s.id,o:s.order[0].o,created:Date.now()-3600e3,len:3,size:bl.size,type:'audio/wav',star:false,blob:bl}).then(refreshTakes).then(rerender)})()")
        # 3.16: the coach video added, so its player, doors and window are in the random taps too
        pg.set_input_files('#coachIn', fix('coach-chapters.webm'))
        pg.wait_for_function("COACH.has()&&!COACH.busy()", timeout=15000)
        pg.wait_for_timeout(200)
        # 3.19: a short track on the first song, so the player, its doors and its window are in the random taps too
        pg.evaluate("TRACK.expect('g_1')"); pg.set_input_files('#trackIn', TONES)
        pg.wait_for_function("TRACK.has('g_1')&&!TRACK.busy()", timeout=15000)
        # Q05: play-along needs the song's track, so the river song has one too (its line lane and play-along in reach)
        rid = pg.evaluate("D.songs.find(x=>x.name==='River Song').id")
        pg.evaluate("id=>TRACK.expect(id)", rid); pg.set_input_files('#trackIn', TONES)
        pg.wait_for_function("id=>TRACK.has(id)&&!TRACK.busy()", arg=rid, timeout=15000)
        pg.evaluate("(()=>{const s=songById('g_1');s.loop={start:2,end:4,on:true};s.markers=[{id:'m1',t:1},{id:'m2',t:2,end:4}];save();go(()=>{U.view=null;U.tab='today'})})()"); pg.wait_for_timeout(200)
        trace = collections.deque(maxlen=20); trace.append(f'seed {seed}, {w}x{h}')
        for step in range(STEPS):
            r = R.random()
            try:
                if r < 0.03:
                    w, h, _ = R.choice(SIZES); pg.set_viewport_size({'width': w, 'height': h}); trace.append(f'resize {w}x{h}'); pg.wait_for_timeout(120)
                elif r < 0.05:
                    pg.reload(); trace.append('reload'); ready(pg)
                elif r < 0.07:
                    pg.keyboard.press('Escape'); trace.append('escape')
                elif r < 0.09:
                    pg.mouse.wheel(0, R.choice([-800, 400, 1500])); trace.append('scroll'); pg.wait_for_timeout(120)
                elif r < 0.10:
                    pg.evaluate("X&&(X.start=Date.now()-" + str(R.choice([60, 3600, 7200, 100000])) + "*1000, saveDraft())"); trace.append('age session')
                elif r < 0.12 and pg.locator('#mksheet .mkb').count():
                    # Q04: hold a mark button (its peek card), then carry on tapping
                    m = pg.locator('#mksheet .mkb').nth(R.randrange(pg.locator('#mksheet .mkb').count())); bx = m.bounding_box()
                    if bx:
                        pg.mouse.move(bx['x'] + bx['width'] / 2, bx['y'] + bx['height'] / 2); pg.mouse.down(); pg.wait_for_timeout(560); pg.mouse.up()
                        trace.append('hold ' + (m.get_attribute('data-v') or ''))
                else:
                    els = [e for e in pg.evaluate(VIS) if e['a'] not in SKIP]
                    if not els:
                        # Q42: a dim still fading out (the parts kit's, 350 ms) or a button still on its way in covers
                        # everything for a moment; look again before calling the screen stuck
                        pg.wait_for_timeout(600)
                        els = [e for e in pg.evaluate(VIS) if e['a'] not in SKIP]
                    if not els:
                        # or the only buttons are further down a page that scrolls (Session saved on a short screen)
                        pg.evaluate("window.scrollBy(0,innerHeight*0.8)"); pg.wait_for_timeout(200)
                        els = [e for e in pg.evaluate(VIS) if e['a'] not in SKIP]
                    if not els:
                        note('nothing tappable on screen', trace); trace.append('nothing tappable'); pg.keyboard.press('Escape'); continue
                    wts = [0.15 if x['a'] in ('tab', 'exTab', 'histTab') else (3 if x['a'] in HEAVY else 1) for x in els]
                    e = R.choices(els, weights=wts)[0]; sel = f'[data-fz="{e["i"]}"]'
                    if e['a'] in ('input', 'textarea'):
                        val = R.choice(TEXTS)
                        if e['type'] == 'date': val = R.choice(['2026-01-01', '2025-12-31', '2030-05-05', iso(now)[:10]])
                        if e['type'] == 'number': val = R.choice(['0', '-3', '45', '99999', '', '7.5'])
                        try: pg.fill(sel, val, timeout=1500)
                        except Exception: pass
                        trace.append(f'type {e["id"] or e["a"]} = {val[:20]!r}')
                    else:
                        trace.append(f'tap {e["a"]} v={e["v"][:20]} k={e["k"][:14]}')
                        pg.click(sel, timeout=1500, no_wait_after=True)
                    # the mode switch redraws 180 ms after the tap on purpose (the knob slides first), so check after that
                    pg.wait_for_timeout(max(R.choice([30, 80, 250]), 260 if e['a'] == 'sgMode' else 0))
                for x in errs: note(x, trace)
                errs.clear()
                for prob in pg.evaluate(INV):
                    if prob.endswith('but nothing shown'):
                        # it comes and goes on a busy machine (4.4, 4.17), so say how long it lasted: a moment, or stuck
                        pg.screenshot(path=os.path.join(OUT, 'fuzz-nothing-shown.png'))
                        for ms in range(0, 1000, 100):
                            if prob not in pg.evaluate(INV): break
                            pg.wait_for_timeout(100)
                        else: ms = 1000
                        prob += f' (gone after about {ms} ms)' if ms < 1000 else ' (still so after 1 s)'
                    if prob not in found:
                        pg.screenshot(path=os.path.join(OUT, f'fuzz-{len(found)}.png'))
                        if prob in WINDOW_CHECKS: state[prob] = pg.evaluate(FW_STATE)
                    note(prob, trace)
            except Exception as ex:
                msg = str(ex).split('\n')[0][:120]
                if 'Timeout' in msg: trace.append('tap timed out'); continue
                note('test driver: ' + msg, trace)
        ctx.close()
    if not found:
        t.ok(True, f'{len(SEEDS) * STEPS} random steps over {len(SEEDS)} runs found no problems')
    for k, tr in found.items():
        t.ok(False, 'random taps found: ' + k)
        for x in tr: print('        ' + x)
        if k in state:
            print('        the window (MAINTAINING › Known test issues › The window’s printed state):')
            for key, v in state[k].items(): print(f'          {key}: {json.dumps(v, ensure_ascii=False)}')
