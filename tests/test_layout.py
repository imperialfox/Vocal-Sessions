"""Every screen at every size: iPhone (two sizes, portrait and landscape), iPad both ways and Mac, light and dark.
Also pull to refresh and the keyboard shortcuts. Screenshots of each go to tests/output/."""
import os
from harness import with_song_practice

SIZES = [('iphone', 390, 844, True), ('iphone-small', 375, 667, True), ('iphone-se', 320, 568, True), ('landscape', 852, 393, True),
         ('ipad', 820, 1180, True), ('ipad-landscape', 1180, 820, True), ('mac', 1440, 900, False)]

# VS_LAYOUT_SIZES=iphone,mac checks only those sizes (the runner uses this to check sizes side by side)
_only = [x for x in os.environ.get('VS_LAYOUT_SIZES', '').split(',') if x]
if _only: SIZES = [x for x in SIZES if x[0] in _only]

FITS = "document.documentElement.scrollWidth<=innerWidth"
BAR_IN = "(()=>{const b=document.querySelector('.tabbar,.toptabs,.side .sbi');if(!b)return true;const r=b.getBoundingClientRect();return r.left>=0&&r.right<=innerWidth+0.5})()"

SONG = """(()=>{const l='[Verse 1]\\nPaper boats along the gutter racing rain down Elmwood Lane past the bakery\\nRacing rain\\n\\n[Chorus]\\nCarry me, carry me over\\nLet the river know my name\\n\\n[Chorus]\\nCarry me, carry me over\\nLet the river know my name';
 U.sDraft={step:1,title:'River song',artist:'Example band',text:l};U.sDraft.blocks=splitBlocks(l);U.sDraft.step=2;sgSaveDraft();
 const s=songById(U.songId),sid=s.order[1].sid;s.sections[sid].ann['0:2']={br:1,v:'ah'};s.sections[sid].ann['1:1']={nt:'Lift here'};MARKS.fromAnn(s.sections[sid]);s.sections[sid].cue='Open, full voice';save();rerender();})()"""

INSIDE = "sel=>{const e=document.querySelector(sel);if(!e)return false;const r=e.getBoundingClientRect();return r.left>=0&&r.right<=innerWidth+0.5&&r.top>=0&&r.bottom<=innerHeight+0.5}"
# three takes from the chorus (one starred), and that section selected
TAKES = """(async()=>{const s=songById(U.songId),o=s.order[1].o,b=new Blob([new Uint8Array(3000)],{type:'audio/mp4'});
 for(const [id,ago,star] of [['lt1',4,true],['lt2',2,false],['lt3',0,false]])
  await putTake({id,songId:s.id,o,created:Date.now()-ago*864e5-60000,len:16+ago,size:3000,type:'audio/mp4',blob:b,star,note:id==='lt1'?{w:['Breathy'],t:''}:undefined});
 await refreshTakes();U.sSec=o;render();})()"""

TOUCH = """(a)=>{const [type,y]=a;const t=new Touch({identifier:1,target:document.body,clientX:200,clientY:y});
  const e=new TouchEvent(type,{touches:type==='touchend'?[]:[t],changedTouches:[t],bubbles:true,cancelable:true});document.body.dispatchEvent(e);return e.defaultPrevented}"""

# Q45 Today's header (the parts kit's part 3): where the title and the date are; Q62 the calendar button's size and colour
HEAD = """()=>{const h=document.querySelector('#app h1'),o={top:h.getBoundingClientRect().top+scrollY};
  const d=document.querySelector('#app .dateline');if(d){const r=d.getBoundingClientRect(),s=getComputedStyle(d);o.dTop=r.top+scrollY;o.dBottom=r.bottom+scrollY;o.dSize=s.fontSize;o.dWeight=s.fontWeight;o.dLeft=r.left;o.hLeft=h.getBoundingClientRect().left}
  const w=document.querySelector('#app .tbtn'),c=document.querySelector('#app .calbtn'),v=c&&c.querySelector('svg');
  if(v){const r=v.getBoundingClientRect(),hr=h.getBoundingClientRect();o.chevW=r.width;o.gap=r.left-w.getBoundingClientRect().right;o.chevMid=(r.top+r.bottom)/2-(hr.top+hr.bottom)/2;
   const cr=c.getBoundingClientRect();o.btnW=cr.width;o.btnH=cr.height;
   o.chevColor=getComputedStyle(c).color;const p=document.createElement('i');p.style.color='var(--fg2)';document.body.appendChild(p);o.fg2=getComputedStyle(p).color;p.remove()}
  const s=getComputedStyle(h);o.size=s.fontSize;o.weight=s.fontWeight;o.lh=parseFloat(s.lineHeight)/parseFloat(s.fontSize);return o}"""


def titles(t, pg, name):
    ok = t.ok
    pg.evaluate("scrollTo(0,0)")
    td = pg.evaluate(HEAD)
    for tab, label in [('history', 'Progress'), ('songs', 'Songs'), ('exercises', 'Exercises')]:
        pg.evaluate(f"U.tab='{tab}';U.view=null;U.songId=null;render()"); pg.wait_for_timeout(150)
        o = pg.evaluate(HEAD)
        # every tab's title is level with Today's: on the bar's line on iPhone, below the tabs on iPad and Mac
        reg = pg.evaluate("document.body.classList.contains('reg')")
        ok(td['top'] <= o['top'] if reg else abs(td['top'] - o['top']) < 1, f'{name}: {label}’s title is level with Today’s ({td["top"]:.1f} vs {o["top"]:.1f})')
        ok(pg.evaluate("(()=>{const h=document.querySelector('#app h1'),g=document.createRange();g.selectNodeContents(h);const a=g.getBoundingClientRect();return [...document.querySelectorAll('#barL>*,#barR>*')].every(e=>{const r=e.getBoundingClientRect();return r.left>=a.right||r.right<=a.left||r.top>=a.bottom||r.bottom<=a.top})})()"),
           f'{name}: {label}’s title is clear of the top bar’s buttons')
    ok(td['size'] == '34px' and td['weight'] == '800' and abs(td['lh'] - 1.2) < 0.01, f'{name}: “Today” is the kit’s large title, 34 pt, heavy on the red stage, line height 1.2 ({td})')
    ok(td['dTop'] >= td['top'] + 34 and td['dSize'] == '16px' and td['dWeight'] == '400' and abs(td['dLeft'] - td['hLeft']) < 1,
       f'{name}: the date is on its own line below the title, 16 pt regular, lined up with it ({td})')
    ok(abs(td['chevW'] - 24) < 0.5 and td['btnW'] >= 44 and td['btnH'] >= 44 and abs(td['chevMid']) <= 1.5 and td['chevColor'] == 'rgb(255, 255, 255)',
       f'{name}: Q62 the calendar button is 44 pt, its 24 pt icon white on the stage and centred on the title line ({td})')
    pg.evaluate("U.tab='today';U.view=null;render()"); pg.wait_for_timeout(150)


def run(b, t):
    ok = t.ok
    data = with_song_practice()
    for name, w, h, touch in SIZES:
        for sc in ['light', 'dark']:
            pg = t.page(b, w, h, sc, touch=touch, data=data, **({'ua': None} if name == 'mac' else {}))
            tag = f'{name}-{sc}'
            bad = []
            def check(screen):
                if not pg.evaluate(FITS): bad.append(screen + ' scrolls sideways')
                if not pg.evaluate(BAR_IN): bad.append(screen + ' tabs off screen')
                t.shot(pg, f'{tag}-{screen}')
            check('today')
            if sc == 'light': titles(t, pg, name)
            for tab in ['history', 'exercises', 'settings', 'songs']:
                pg.evaluate(f"U.tab='{tab}';U.view=null;render()"); pg.wait_for_timeout(250); check(tab)
            for k in ['backup', 'storage', 'recall', 'coach', 'access']:  # 3.21 the Settings pages
                pg.evaluate(f"U.tab='settings';U.view='set';U.setPg='{k}';render()"); pg.wait_for_timeout(200); check('settings-' + k)
            for k in ['home', 'how', 'chain', 'register']:  # Q04 the Marks guide's pages
                pg.evaluate(f"U.tab='settings';U.view='guide';U.gPg='{k}';render()"); pg.wait_for_timeout(200); check('guide-' + k)
            pg.evaluate("U.view=null;U.gPg=null;render()")
            pg.evaluate(SONG); pg.wait_for_timeout(300); check('song')
            # a selected section, recording it (without a microphone: the screen as it looks), and its takes
            pg.evaluate(TAKES); pg.wait_for_timeout(300); check('song-selected')
            if pg.locator('.sgsec.sel [data-a=sgRec]').count() != 1: bad.append('selected section has no Record pill')
            pg.evaluate("(()=>{const s=songById(U.songId);rec={o:s.order[1].o,songId:s.id,t:16,stopping:true};render()})()"); pg.wait_for_timeout(300)
            if not pg.evaluate(INSIDE, '.recbar'): bad.append('recording bar off screen')
            if not pg.evaluate("(()=>{const r=document.querySelector('.rechead');return !!r&&r.getBoundingClientRect().width>20&&r.scrollWidth<=r.clientWidth+1})()"): bad.append('recording label missing or cut off')
            check('song-recording')
            pg.evaluate("rec=null;const s=songById(U.songId);TAKE.open(s.id,s.order[1].o,'lt3',{fresh:'lt3'})"); pg.wait_for_timeout(500)
            if not pg.evaluate("(()=>{const r=document.querySelector('#app .tkwave').getBoundingClientRect();return r.left>=0&&r.right<=innerWidth+0.5})()") or pg.locator('#app .tkwave').count() != 1: bad.append('take page off screen')
            check('song-take')
            pg.evaluate("SG_ACT.tkBack()"); pg.wait_for_timeout(300)
            if pg.locator('#app .tkr').count() < 1: bad.append('Takes page has no takes')
            check('song-takes')
            pg.evaluate("go(()=>{U.view='lyr'});U.sSec=null;render()"); pg.wait_for_timeout(300)
            # Recall, with the hint level menu open
            pg.evaluate("U.sMode='recall';U.sHint=2;SG.hMenu=true;render()"); pg.wait_for_timeout(400)
            if not pg.evaluate(INSIDE, '.hcap'): bad.append('hint capsule off screen')
            if not pg.evaluate(INSIDE, '#hmenu'): bad.append('hint menu off screen')
            if not pg.evaluate(INSIDE, '#sgrbtn'): bad.append('Recall options button off screen')
            check('song-recall')
            pg.evaluate("SG.hMenu=false;SG.rMenu=true;render()"); pg.wait_for_timeout(300)
            if not pg.evaluate(INSIDE, '#rmenu'): bad.append('recall options off screen')
            pg.evaluate("SG.rMenu=false;U.sMode='practise';U.sHint=0;render()"); pg.wait_for_timeout(300)
            pg.evaluate("SG_ACT.sgEdit()"); pg.wait_for_timeout(250)
            pg.click('.sgsec >> nth=1 >> .w >> nth=3'); pg.wait_for_timeout(250)
            if not pg.evaluate(INSIDE, '#mksheet'): bad.append('marks sheet off screen')
            check('song-edit')
            pg.evaluate("MKG.showPeek('breath')"); pg.wait_for_timeout(150)  # Q04 the peek card
            if not pg.evaluate(INSIDE, '#mkpeek'): bad.append('peek card off screen')
            check('song-peek')
            pg.evaluate("MKG.hidePeek();U.sheet='sgKey';U.sd={};render()"); pg.wait_for_timeout(300); check('song-key')
            pg.evaluate("U.sheet=null;render()"); pg.wait_for_timeout(200)
            pg.evaluate("SG_ACT.sgEditMode(document.querySelector('[data-a=sgEditMode][data-v=lyrics]'),'lyrics')"); pg.wait_for_timeout(400); check('song-lyrics')
            pg.evaluate("sgEndEdit(true);U.view=null;U.tab='songs';render();SG_ACT.sgNew()"); pg.wait_for_timeout(500); check('new-song')
            pg.evaluate("U.sheet=null;U.tab='songs';render();startSearch()"); pg.wait_for_timeout(300); check('songs-search')
            pg.evaluate("endSearch();U.view=null;U.tab='today';render()"); pg.wait_for_timeout(200)
            pg.evaluate("U.tab='history';render()"); pg.click('[data-a=openAll][data-v=sessions]'); pg.wait_for_timeout(250); check('all-sessions')
            pg.evaluate("U.view=null;U.tab='settings';render()"); pg.click('.row[data-a=openLog]'); pg.wait_for_function("LOG_STATE==='ready'", timeout=8000); pg.wait_for_timeout(1200); check('changelog')
            pg.evaluate("U.view=null;U.tab='today';render()"); pg.click('[data-a=openCal]'); pg.wait_for_timeout(600); check('calendar')
            pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
            pg.click('[data-a=start]'); pg.wait_for_timeout(300); check('foundation')
            pg.click('#timer'); pg.wait_for_timeout(700); check('clock'); pg.click('.sck .circ[data-a=clockClose]'); pg.wait_for_timeout(400)
            pg.evaluate("U.view='rot';render()"); pg.wait_for_timeout(250); check('rotation')
            pg.evaluate("U.view='app';render()"); pg.wait_for_timeout(250); check('application')
            pg.evaluate("U.view='found';render()"); pg.click('[data-a=exit]'); pg.wait_for_timeout(200)
            # Q21 the Session saved screen (for the newest session)
            pg.evaluate("U.tab='today';U.view='saved';U.saved={k:D.sessions[D.sessions.length-1].id};render()"); pg.wait_for_timeout(200)
            if name != 'landscape' and not pg.evaluate(INSIDE, '#app .svd-done'): bad.append('Session saved: Done off screen')  # landscape scrolls
            check('saved')
            pg.evaluate("U.view=null;U.saved=null;render()"); pg.wait_for_timeout(150)
            ok(not bad, f'{tag}: every screen fits' + (' — ' + '; '.join(bad) if bad else ''))
            if sc == 'light' and name in ('ipad', 'ipad-landscape', 'mac'):
                pg.evaluate("U.tab='history';render()"); pg.click('[data-a=openAll][data-v=sessions]'); pg.wait_for_timeout(300)
                ok(pg.locator('.pane .ph').count() == 1, f'{name}: All sessions has a detail pane')
                pg.click('[data-v=session] >> nth=1'); pg.wait_for_timeout(300)
                ok(pg.evaluate("U.sheet") is None and pg.locator('.row.sel').count() == 1, f'{name}: tapping a session fills the pane')
                pg.evaluate("U.view=null;U.tab='exercises';render()"); pg.wait_for_timeout(200)
                pg.click('[data-a=openEx][data-k=rung]'); pg.wait_for_timeout(300)
                ok('Singing on the rung' in pg.inner_text('.pane'), f'{name}: an exercise opens in the pane')
            if name == 'mac' and sc == 'light':
                pg.keyboard.press('Control+2'); pg.wait_for_timeout(200); ok(pg.evaluate("U.tab") == 'history', 'Mac: Cmd/Ctrl+2 opens Progress')
            pg.context.close()

    # pull to refresh on iPhone (once, with the iPhone size)
    if not any(x[0] == 'iphone' for x in SIZES): return
    pg = t.page(b, touch=True)
    def drag(y0, y1, steps=10):
        pg.evaluate(TOUCH, ['touchstart', y0])
        for i in range(1, steps + 1): pg.evaluate(TOUCH, ['touchmove', y0 + (y1 - y0) * i / steps])
    drag(200, 330)
    ok(pg.evaluate("parseFloat(document.getElementById('app').style.transform.replace(/[^0-9.]/g,''))") > 0, 'pull to refresh: the page follows your finger')
    pg.evaluate(TOUCH, ['touchend', 330]); pg.wait_for_timeout(500)
    ok(not pg.evaluate("PTR.busy") and pg.evaluate("document.getElementById('app').style.transform") == '', 'a short pull springs back')
    pg.evaluate("D.sessions.push({id:'zz',date:new Date().toISOString(),mins:5,f:{},rot:{},takes:[]});localStorage.setItem('vocalTracker',JSON.stringify(D));D.sessions.pop()")
    drag(200, 520); pg.evaluate(TOUCH, ['touchend', 520]); pg.wait_for_timeout(300); ok(pg.evaluate("PTR.busy"), 'a long pull refreshes')
    pg.wait_for_timeout(1300); ok(not pg.evaluate("PTR.busy") and pg.evaluate("D.sessions.some(s=>s.id==='zz')"), 'refreshing re-reads saved data')
    pg.click('[data-a=tab][data-v=exercises]'); drag(200, 520); pg.evaluate(TOUCH, ['touchend', 520]); pg.wait_for_timeout(200)
    ok(not pg.evaluate("PTR.busy"), 'no pull to refresh on Exercises')
