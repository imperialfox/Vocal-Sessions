"""Q96 the Song page (VS-009) on an iPhone held upright: the head that condenses, the two menus, the dock in each mode,
a tapped section, a take, Timing with Done, Song controls as a list, songs with no lyrics, no track or no timing, and
iPad, Mac and an iPhone on its side keeping the page they had. Set VS_SONGPAGE=head,settle,menus,dock,controls,take,plain,
others,gradient,looks to run only those."""
import os
from harness import until, settle, iso, now
from test_batch12 import wav_take, lyric_song, add_track, stop_take
from test_track import F

LAUNCH_ARGS = ['--use-fake-ui-for-media-stream', '--use-fake-device-for-media-stream', '--autoplay-policy=no-user-gesture-required']
_only = [x for x in os.environ.get('VS_SONGPAGE', '').split(',') if x]
SAT = "document.documentElement.style.setProperty('--sat','59px');document.documentElement.style.setProperty('--sab','34px');0"
MOTION_ON = "try{localStorage.removeItem('vocalMotion')}catch(e){}"
TIMED = "id=>{const sg=songById(id),M=ckModel(sg),n=M.L.length;ckStore(sg,M.L,M.L.map((_,i)=>[i*2+1,i*2+2.8]),sg.order.map(()=>true),M.marks);save();rerender()}"
LONG = "id=>{const sg=songById(id);Object.values(sg.sections).forEach(s=>{s.lines=s.lines.concat(s.lines,s.lines)});save();rerender()}"
END = "Math.round(document.querySelector('.spmenus').previousElementSibling.getBoundingClientRect().bottom+scrollY-parseFloat(getComputedStyle(document.querySelector('.spmenus')).top))"
BOXES = """()=>Object.fromEntries(Object.entries({cond:'#spcond',menus:'.spmenus',dock:'#dock .spdock',h1:'#app h1'}).map(([k,s])=>{const e=document.querySelector(s);if(!e)return [k,null];const r=e.getBoundingClientRect();return [k,[r.top,r.bottom,r.left,r.right]]}))"""


def full(b, t, track=True, w=390, h=844, sc='light', init=None, touch=True, **kw):
    """River's page: long lyrics, its track and timing, three takes (two on the first chorus)."""
    pg = t.page(b, w, h, sc=sc, touch=touch, init=init, **kw)
    pg.evaluate(SAT)
    sid = lyric_song(pg); pg.evaluate(LONG, sid)
    o = pg.evaluate("id=>songById(id).order.map(x=>x.o)", sid)
    for i, at in enumerate((None, o[1], o[1])): pg.evaluate(wav_take(1), [f'p{i}', sid, at, 9 + i])
    if track:
        add_track(pg, sid, F('Songpage.wav', 20)); pg.evaluate(TIMED, sid)
    pg.evaluate("id=>openSong(id)", sid); settle(pg)
    pg.evaluate("toastT&&toastT.close();0"); settle(pg)
    return pg, sid, o


def wheel(pg, y):
    pg.mouse.move(195, 400); pg.mouse.wheel(0, y)


def head(b, t):
    ok = t.ok
    pg, sid, o = full(b, t)
    x = pg.evaluate(BOXES)
    ok(pg.locator('#app .sphead voice-ribbon[place=songPage]').count() == 1 and pg.locator('.dockrow').count() == 0, 'the page opens on its big head, with no tab bar')
    ok('Harbour Lights' in pg.inner_text('.sphead .ckart') and pg.locator('.sphead .cklen').count() == 1 and 'Key not set' in pg.inner_text('.sphead .ckart'), 'which has the artist, the length and the key')
    ok(pg.locator('.sphead .cklen .lnk.on').count() == 1, 'and the length’s link to the track')
    ok(not pg.evaluate("['col','rib','tit'].some(c=>document.getElementById('spcond').classList.contains(c))"), 'the small head isn’t there yet')
    ok(x['menus'][0] >= x['h1'][1], 'the menus are under it')
    top0 = pg.evaluate("document.querySelector('.sgl').getBoundingClientRect().top")
    pg.evaluate(f"scrollTo(0,{END}+300)"); settle(pg)
    x = pg.evaluate(BOXES)
    ok(pg.evaluate("['col','rib','tit'].every(c=>document.getElementById('spcond').classList.contains(c))"), 'scrolled, the small head has its colour, its ribbon and the name')
    ok('Harbour Lights' in pg.inner_text('#spcond') and '0:20' in pg.inner_text('#spcond'), 'with the artist and the length')
    ok(abs(x['menus'][0] - x['cond'][1]) < 1.5 and x['cond'][0] < 1, f'the menus stay right under it ({x["menus"][0]:.0f}, {x["cond"][1]:.0f})')
    ok(pg.evaluate("document.querySelector('#spcond .sprib').offsetHeight") == 28 and pg.locator('#spcond voice-ribbon svg, #spcond voice-ribbon canvas').count() == 1, 'its ribbon has the 28 pt the reference needs')
    hit = pg.evaluate("[['sgBack','#barL button'],['ckGrid','#barR button']].every(([a,s])=>{const r=document.querySelector(s).getBoundingClientRect(),e=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2);return e&&e.closest('[data-a]')&&e.closest('[data-a]').dataset.a===a})")
    ok(hit, 'Back and … are over it, and take their taps')
    ok(pg.evaluate("document.documentElement.scrollWidth<=innerWidth"), 'no sideways scroll')
    # the window keeps clear of the menus
    ok(pg.evaluate("fwBounds().t>=document.querySelector('.spmenus').getBoundingClientRect().bottom&&fwBounds().b<=document.querySelector('#dock .spdock').getBoundingClientRect().top"), 'the floating window keeps between the menus and the dock')
    pg.evaluate("scrollTo(0,1e6)"); settle(pg)
    ok(pg.evaluate("[...document.querySelectorAll('.sgl')].pop().getBoundingClientRect().bottom<=document.querySelector('#dock .spdock').getBoundingClientRect().top"), 'the last line scrolls clear of the dock')
    # leaving puts the bar back
    pg.click('#barL [data-a=sgBack]'); settle(pg)
    ok(pg.locator('#spcond').count() == 0 and not pg.evaluate("document.getElementById('bar').classList.contains('sp')") and pg.locator('.dockrow').count() == 1, 'Back takes the small head away and the tab bar returns')
    ok(top0 < 844 * 0.62, f'the words start in the top part of the page ({top0:.0f})')
    pg.context.close()


def settling(b, t):
    ok = t.ok
    pg, sid, o = full(b, t, init=MOTION_ON)
    end = pg.evaluate(END)
    wheel(pg, 60)
    ok(until(pg, f"scrollY==={end}&&!SPAGE.settling()"), 'let go a little way down, the page carries on to the small head')
    wheel(pg, -40)
    ok(until(pg, "scrollY===0&&!SPAGE.settling()"), 'and a little way back up, it carries on to the top')
    wheel(pg, 8); pg.wait_for_timeout(200)
    ok(until(pg, "scrollY===0"), 'a nudge goes back')
    wheel(pg, end + 200); pg.wait_for_timeout(500); y = pg.evaluate("scrollY")
    ok(y == end + 200, f'past the head, the page stays where you leave it ({y})')
    # a finger landing stops it
    pg.evaluate("scrollTo(0,0)"); pg.wait_for_timeout(200); wheel(pg, 60)
    ok(until(pg, "SPAGE.settling()"), 'it sets off')
    y1 = pg.evaluate("(()=>{const t=new Touch({identifier:1,target:document.querySelector('.sgsong'),clientX:200,clientY:500});document.querySelector('.sgsong').dispatchEvent(new TouchEvent('touchstart',{bubbles:true,touches:[t],changedTouches:[t]}));return scrollY})()")
    pg.wait_for_timeout(400)
    ok(not pg.evaluate("SPAGE.settling()") and abs(pg.evaluate("scrollY") - y1) <= 1, 'and stops as soon as a finger lands')
    pg.evaluate("document.querySelector('.sgsong').dispatchEvent(new TouchEvent('touchend',{bubbles:true,touches:[],changedTouches:[]}))")
    # a scroll the app makes is left alone
    pg.evaluate("scrollTo(0,0)"); pg.wait_for_timeout(300); pg.evaluate("scrollTo(0,50)"); pg.wait_for_timeout(500)
    ok(pg.evaluate("scrollY") == 50, 'a scroll the app makes itself is left alone')
    # Reduce Motion: there at once
    pg.evaluate("Parts.motion.setReduced(true);scrollTo(0,0);window.__y=new Set();addEventListener('scroll',()=>__y.add(scrollY));0"); pg.wait_for_timeout(200)
    wheel(pg, 60); until(pg, f"scrollY==={end}"); seen = pg.evaluate("[...__y]")
    ok(pg.evaluate("scrollY") == end and len([v for v in seen if 60 < v < end]) == 0, f'with Reduce Motion it goes there without moving ({seen})')
    pg.context.close()


def menus(b, t):
    ok = t.ok
    pg, sid, o = full(b, t)
    ok(pg.inner_text('#spmode').strip() == 'Practise' and pg.inner_text('#splayer').strip() == 'Phrasing' and pg.locator('.sgmodes, .mkchips').count() == 0, 'two menus: the mode and the marks layer')
    pg.click('#splayer'); settle(pg)
    ok(pg.locator('#splayermenu [data-a=mkLayer]').count() == 4 and pg.locator('#splayermenu [aria-checked=true]').inner_text().strip() == 'Phrasing', 'Marks lists the four layers')
    pg.click('#splayermenu [data-v=notes]'); settle(pg)
    ok(pg.inner_text('#splayer').strip() == 'Notes' and pg.evaluate("MARKS.layer()") == 'notes' and pg.locator('#splayermenu').count() == 0, 'picking one shows it')
    pg.click('#splayer'); settle(pg); pg.click('#splayermenu [data-v=notes]'); settle(pg)
    pg.click('#splayer'); settle(pg); ok(pg.locator('#splayermenu').count() == 1, 'picking the same one closes the menu, and it opens again'); pg.keyboard.press('Escape'); settle(pg)
    pg.click('#splayer'); settle(pg); ok(pg.locator('#splayermenu').count() == 1, 'and after Escape too'); pg.click('#splayermenu [data-v=phrasing]'); settle(pg)
    pg.click('#spmode'); settle(pg); pg.click('#spmodemenu [data-v=perform]'); settle(pg)
    ok(pg.inner_text('.spnote') == 'Breaths and cues only.' and pg.locator('.sgbanner').count() == 0, 'Perform has a plain line where the layer was')
    pg.evaluate("ckPref('marksPlaying','off');rerender()"); ok(pg.inner_text('.spnote') == 'Marks hidden. Cues only.', 'which follows Marks while playing')
    pg.click('#spmode'); settle(pg); pg.click('#spmodemenu [data-v=recall]'); settle(pg)
    ok(pg.inner_text('#sgrbtn').strip() == 'From the start' and pg.locator('#dock .sptop .hcap').count() == 1 and pg.locator('#dock [data-a=tkOpenAll], #dock [data-a=trkOpen], #dock [data-a=keyChange]').count() == 0, 'Recall: its order, and its level in the dock’s top row')
    pg.click('#sgrbtn'); settle(pg); pg.click('#rmenu [data-v=end]'); settle(pg)
    ok(pg.inner_text('#sgrbtn').strip() == 'From the end' and pg.evaluate("[...document.querySelectorAll('.sgsec')].map(s=>s.dataset.o).join()") == ','.join(reversed(o)), 'From the end turns the sections round')
    pg.click('#dock [data-a=sgHint][data-v="1"]'); settle(pg); ok(pg.evaluate("U.sHint") == 1 and pg.locator('.sgl.rl').count() > 0, 'Hide more, from the dock')
    pg.click('#sghname'); settle(pg); pg.click('#hmenu [data-v="0"]'); settle(pg); ok(pg.evaluate("U.sHint") == 0, 'and its level’s menu')
    pg.click('#sgrbtn'); settle(pg); pg.click('#rmenu [data-a=sgAnywhere]'); settle(pg)
    ok(until(pg, "(()=>{const s=document.querySelector('.sgsec.flash');if(!s)return true;const m=document.querySelector('.spmenus').getBoundingClientRect(),r=s.getBoundingClientRect();return r.bottom>m.bottom})()"), 'Start anywhere brings its section into view')
    pg.context.close()


def dock(b, t):
    ok = t.ok
    pg, sid, o = full(b, t)
    ok([x.strip() for x in pg.locator('#dock .ppill').all_inner_texts()] == ['Takes · 3', 'Track', 'Key'], 'Takes, Track and Key')
    ok('With the track · 0:20' in pg.inner_text('#dock .sptime') and pg.inner_text('#dock .sprec').strip() == 'Record', 'over Timing and Record')
    small = pg.evaluate("[...document.querySelectorAll('#dock button, .spmenus button')].filter(b=>{const r=b.getBoundingClientRect();return r.height<44||r.width<44}).length")
    ok(small == 0, 'every button is at least 44 pt')
    # a tapped section
    pg.click(f'.sgsec[data-o="{o[1]}"] .sglab'); settle(pg)
    ok(pg.inner_text('#dock .sprec').strip() == 'Record Chorus 1' and pg.get_attribute('#dock .sprec', 'data-a') == 'sgRec', 'a tapped section: Record names it')
    r = pg.evaluate("(()=>{const r=document.querySelector('#dock .sptime').getBoundingClientRect();return [r.width,r.height]})()")
    ok(r == [64, 64] and 'With the track' in pg.get_attribute('#dock .sptime', 'aria-label'), f'Timing is its play circle, still named for VoiceOver ({r})')
    ok(pg.locator('.sgrecp [data-a=sgRec]').count() == 0 and pg.locator('.sgrecp [data-a=sgTakes]').count() == 1 and pg.locator('.sgrecp [data-a=sgMarks]').count() == 1, 'the section keeps its takes and Marks, with no second Record')
    ok(pg.get_attribute('#dock .sprec', 'data-name') == 'record-section-button', 'and the new button has its part name')
    pg.click(f'.sgsec[data-o="{o[1]}"] .sglab'); settle(pg)
    ok(pg.inner_text('#dock .sprec').strip() == 'Record' and pg.locator('#dock .sptt').is_visible(), 'tapped again, both go back')
    # where each goes
    for sel, js, what in (('[data-a=tkOpenAll]', "U.view==='sgtakes'", 'Takes'), ('[data-a=trkOpen]', "U.view==='trk'", 'Track'), ('.sprec', "U.view==='song'&&X&&X.song===U.songId", 'Record, with nothing tapped, opens Song practice')):
        pg.click('#dock ' + sel); settle(pg); ok(until(pg, js, 4000), f'{what}')
        pg.evaluate("id=>{X=null;openSong(id)}", sid); settle(pg)
    pg.click('#dock [data-a=keyChange]'); settle(pg); ok('key' in pg.inner_text('.sheet').lower() and pg.locator('#dock .spdock').count() == 0, 'Key opens its sheet'); pg.keyboard.press('Escape'); settle(pg)
    # Timing, and Done
    pg.evaluate("TRACK.along=async()=>true;0")
    pg.click('#dock .sptime'); settle(pg)
    ok(pg.evaluate("CK.on") and pg.inner_text('#barR').strip() == 'Done' and pg.locator('#dock .cktr').count() == 1, 'Timing: its transport in the dock, and … becomes Done')
    x = pg.evaluate("[...document.querySelectorAll('#barL button, #barR button')].map(e=>e.getBoundingClientRect().bottom).concat(document.querySelector('#app h1').getBoundingClientRect().top)")
    ok(max(x[:-1]) <= x[-1] and not pg.evaluate("document.getElementById('spcond').classList.contains('tit')"), f'the top bar stays at the top, above the name ({x})')
    pg.click('#ckpa .ckl >> nth=0'); settle(pg); pg.click('#dock [data-a=ckPP]'); settle(pg)
    ok(pg.evaluate("CK.on&&!CK.pc.run") and pg.inner_text('#barR').strip() == 'Done', 'paused, Done is still there')
    pg.click(f'.sgsec[data-o="{o[1]}"] .sglab'); settle(pg)
    ok(pg.locator(f'.sgsec[data-o="{o[1]}"] [data-a=sgRec]').count() == 1, 'and a section tapped then has its own Record, as the dock has none')
    pg.click(f'.sgsec[data-o="{o[1]}"] .sglab'); settle(pg)
    pg.click('#barR [data-a=spOff]'); settle(pg)
    ok(not pg.evaluate("CK.on") and pg.locator('#dock .spdock').count() == 1 and pg.locator('#barR [data-a=ckGrid]').count() == 1, 'Done stops it, and the dock and … come back')
    pg.context.close()


def controls(b, t):
    ok = t.ok
    pg, sid, o = full(b, t)
    def open_(): pg.click('#barR [data-a=ckGrid]'); settle(pg)
    open_()
    rows = pg.evaluate("[...document.querySelectorAll('.sheet .row .lbl')].map(l=>l.firstChild.textContent)")
    ok(rows == ['Edit', 'Lyrics', 'Marks', 'Check timing', 'Marks while playing', 'Blur ahead', 'Snapping', 'Stay awake', 'Marks guide'], f'Song controls is a list ({rows})')
    ok(pg.locator('.sheet [data-a=ckGridEdit], .sheet .cktile').count() == 0, 'with no tiles and nothing to pin')
    was = pg.evaluate("JSON.stringify(ckPrefs().pins)")
    for k in ('blurAhead', 'snapping', 'stayAwake'):
        v = pg.evaluate("k=>ckPrefs()[k]", k); pg.click(f'.sheet [data-a=spSwitch][data-v={k}]'); settle(pg)
        ok(pg.evaluate("k=>ckPrefs()[k]", k) is (not v) and pg.get_attribute(f'.sheet [data-a=spSwitch][data-v={k}]', 'aria-checked') == str(not v).lower(), f'{k} turns over in place')
    pg.click('#spplaying'); settle(pg); pg.click('#spplayingmenu [data-v=active]'); settle(pg)
    ok('Active layer' in pg.inner_text('#spplaying') and pg.evaluate("ckPrefs().marksPlaying") == 'active' and pg.evaluate("U.sheet") == 'ckGrid', 'Marks while playing is a menu, over the sheet')
    ok(pg.evaluate("JSON.stringify(ckPrefs().pins)") == was, 'the saved pins are left as they were')
    pg.click('.sheet [data-a=spDo][data-v=edit]'); settle(pg)
    ok(pg.locator('#ckTitle').count() == 1 and pg.locator('.cksw').count() == 0 and pg.locator('#dock > *').count() == 0 and pg.evaluate("!document.getElementById('spcond')"), 'Edit: the title, artist and length, on the plain bar')
    pg.fill('#ckTitle', 'Harbour Two'); pg.click('[data-a=ckHeadDone]'); settle(pg)
    ok(pg.inner_text('#app h1') == 'Harbour Two' and pg.locator('#dock .spdock').count() == 1, 'Done keeps them')
    for v, js in (('lyrics', "U.sEdit==='lyrics'"), ('marks', "U.sEdit==='annotate'")):
        open_(); pg.click(f'.sheet [data-a=spDo][data-v={v}]'); settle(pg)
        ok(pg.evaluate(js) and not pg.evaluate("U.sheet") and pg.locator('.spmenus, #spcond').count() == 0, f'{v} opens its editor, which looks as it did')
        pg.click('#barR [data-a=sgDone]'); settle(pg)
    open_(); pg.click('.sheet [data-a=spDo][data-v=check]'); settle(pg); ok(pg.evaluate("U.view") == 'ckCheck', 'Check timing'); pg.click('#barL button'); settle(pg)
    open_(); pg.click('.sheet [data-a=gdOpen]'); settle(pg); ok(pg.evaluate("U.view") == 'guide', 'the Marks guide'); pg.click('#barL button'); settle(pg)
    pg.evaluate("id=>openSong(id)", sid); settle(pg)
    # a mark to check: counted on … and on Marks
    pg.evaluate("()=>{const s=Object.values(songById(U.songId).sections)[0];const r=MARKS.add(s,{li:0,w0:0,w1:0},'breath','','');r.m.check=true;save();rerender()}")
    ok(pg.inner_text('#barR .sgbadge') == '1' and '1 mark to check' in pg.get_attribute('#barR [data-a=ckGrid]', 'aria-label'), 'a mark to check is counted on …')
    open_(); ok(pg.inner_text('.sheet [data-v=marks] .sgbadge') == '1', 'and on Marks'); pg.keyboard.press('Escape'); settle(pg)
    # Recall: Takes, Track and Key are here
    pg.evaluate("SG_ACT.sgMode(null,'recall')"); settle(pg); open_()
    rows = pg.evaluate("[...document.querySelectorAll('.sheet .grp')][0].innerText.replace(/\\s+/g,' ')")
    ok('Takes 3 saved' in rows and 'Track' in rows and 'Key Not set' in rows, f'in Recall, Takes, Track and Key are at the top of it ({rows})')
    pg.click('.sheet [data-a=spDo][data-v=takes]'); settle(pg); ok(until(pg, "U.view==='sgtakes'&&!U.sheet", 4000), 'and Takes opens')
    pg.click('#barL button'); settle(pg)
    for v, js in (('key', "U.sheet&&U.sheet!=='ckGrid'"), ('track', "U.view==='trk'")):
        open_(); pg.click(f'.sheet [data-a=spDo][data-v={v}]'); settle(pg); ok(until(pg, js, 4000), f'{v} opens too')
        if v == 'key': pg.keyboard.press('Escape'); settle(pg)
    pg.context.close()


def take(b, t):
    ok = t.ok
    pg, sid, o = full(b, t, ctx_args={'permissions': ['microphone']})
    pg.click(f'.sgsec[data-o="{o[1]}"] .sglab'); settle(pg)
    pg.click('#dock .sprec'); until(pg, "rec&&rec.t>=1", 6000)
    ok('Recording Chorus 1' in pg.inner_text('#spcond') and pg.evaluate("document.getElementById('spcond').classList.contains('tit')"), 'a take: the small head says what is recording')
    d = lambda: pg.evaluate("o=>document.querySelector('.sgsec[data-o=\"'+o+'\"]').getBoundingClientRect().top-document.querySelector('.spmenus').getBoundingClientRect().bottom", o[1])
    ok(until(pg, "o=>{const y=document.querySelector('.sgsec[data-o=\"'+o+'\"]').getBoundingClientRect().top-document.querySelector('.spmenus').getBoundingClientRect().bottom;return y>=0&&y<20}", 4000, o[1]), f'and its section is just under the menus ({d():.0f})')
    ok(pg.locator('#dock .recbar').count() == 1 and pg.get_attribute('.spmenus', 'aria-disabled') == 'true' and pg.locator('#barR button, #barL button').count() == 0, 'the recording bar is in the dock, and the menus wait')
    pg.evaluate("SG_ACT.spMenu(null,'mode')"); settle(pg); ok(pg.locator('.pk-menu').count() == 0, 'no menu opens over a take')
    stop_take(pg); settle(pg)
    ok(pg.evaluate("TAKES.length") == 4 and pg.inner_text('#dock .sprec').strip() == 'Record Chorus 1' and 'Takes · 4' in pg.inner_text('#dock'), 'stopped: saved, counted, and ready for another')
    pg.context.close()


def plain(b, t):
    ok = t.ok
    # no lyrics
    pg = t.page(b, touch=True); pg.evaluate("openSong('g_1')"); settle(pg)
    ok(pg.locator('#app [data-a=sgAddLyrics]').count() == 1 and pg.locator('.spmenus, .sptime, #barR button').count() == 0 and pg.inner_text('#dock .sprec').strip() == 'Record', 'a song with no lyrics: Add lyrics, and Record on its own')
    b_ = pg.evaluate("[document.querySelector('[data-a=sgAddLyrics]').getBoundingClientRect().bottom,document.querySelector('#dock .spdock').getBoundingClientRect().top]")
    ok(b_[0] < b_[1], 'Add lyrics is clear of the dock')
    pg.click('#dock .sprec'); settle(pg); ok(pg.evaluate("U.view") == 'song', 'which opens Song practice')
    pg.context.close()
    # lyrics and no track, then a track and no timing
    pg, sid, o = full(b, t, track=False)
    ok('Needs the song’s track' in pg.inner_text('#dock .sptime'), 'with no track, Timing says so')
    with pg.expect_file_chooser() as fc: pg.click('#dock .sptime')
    fc.value.set_files(F('Songpage.wav', 20)); pg.wait_for_function("id=>TRACK.has(id)&&!TRACK.busy()", arg=sid, timeout=15000); settle(pg)
    pg.evaluate("id=>openSong(id)", sid); settle(pg)
    ok('Not set up yet' in pg.inner_text('#dock .sptime'), 'with a track and no timing, it says that')
    pg.click('#dock .sptime'); settle(pg); ok(pg.evaluate("U.view") == 'trk', 'and opens the track to set it up')
    pg.context.close()


def others(b, t):
    """iPad, Mac and an iPhone on its side keep today's page, and turning the phone goes from one to the other."""
    ok = t.ok
    for nm, w, h in (('iPad', 820, 1180), ('Mac', 1440, 900), ('iPhone on its side', 844, 390)):
        pg, sid, o = full(b, t, w=w, h=h)
        n = lambda s: pg.locator(s).count()
        ok(n('.spmenus, #spcond, .spdock, .sphead') == 0 and n('.ckrow .ckpi') == 3 and n('.sgmodes [data-a=sgMode]') == 3 and n('.mkchip') == 4 and n('#app .grp [data-a=sgPractise]') == 1 and n('#barR [data-a=ckPencil]') == 1, f'{nm} keeps its page')
        pg.click('.ckrow [data-a=ckGrid]'); settle(pg); ok(n('.sheet .cktile') == 9 and n('.sheet [data-a=ckGridEdit]') == 1, f'{nm}: Song controls keeps its tiles and pins')
        pg.context.close()
    pg, sid, o = full(b, t)
    pg.click('#spmode'); settle(pg)
    pg.set_viewport_size({'width': 844, 'height': 390}); until(pg, "document.body.classList.contains('land')"); settle(pg)
    ok(pg.locator('.sgmodes').count() == 1 and pg.locator('#spcond, .pk-menu').count() == 0 and pg.evaluate("document.documentElement.scrollWidth<=innerWidth"), 'turned on its side, the page changes over and an open menu closes')
    pg.set_viewport_size({'width': 390, 'height': 844}); until(pg, "document.body.classList.contains('phone')"); settle(pg)
    ok(pg.locator('.spmenus').count() == 1 and pg.locator('#spcond').count() == 1 and pg.locator('.pk-menu').count() == 0, 'and back')
    pg.context.close()


def looks(b, t):
    ok = t.ok
    for w, h, sc in ((375, 667, 'light'), (375, 667, 'dark'), (402, 874, 'light'), (402, 874, 'dark')):
        pg, sid, o = full(b, t, w=w, h=h, sc=sc); tag = f'{w}-{sc}'
        def shot(n): settle(pg); pg.wait_for_timeout(250); t.shot(pg, f'{n}-{tag}'); ok(pg.evaluate("document.documentElement.scrollWidth<=innerWidth&&!/undefined|NaN|null/.test(document.body.innerText)&&[...document.querySelectorAll('#dock button, .spmenus button')].every(b=>{const r=b.getBoundingClientRect();return r.left>=0&&r.right<=innerWidth+.5})"), f'{n} fits at {tag}')
        shot('top'); pg.evaluate(f"scrollTo(0,{END})"); shot('scrolled')
        pg.evaluate("scrollTo(0,0)"); pg.click(f'.sgsec[data-o="{o[1]}"] .sglab'); pg.evaluate("o=>scrollToSec(o)", o[1]); pg.wait_for_timeout(500); shot('section'); pg.evaluate("U.sSec=null;scrollTo(0,0);rerender()")
        pg.click('#spmode'); shot('menu'); pg.keyboard.press('Escape'); settle(pg)
        pg.evaluate("SG_ACT.sgMode(null,'recall');SG_ACT.sgHint(null,1)"); shot('recall'); pg.evaluate("SG_ACT.sgMode(null,'perform')"); shot('perform'); pg.evaluate("SG_ACT.sgMode(null,'practise')")
        pg.click('#barR [data-a=ckGrid]'); shot('controls'); pg.keyboard.press('Escape'); settle(pg)
        pg.evaluate("TRACK.along=async()=>true;0"); pg.click('#dock .sptime'); shot('timing'); pg.evaluate("ckPlay(1)"); pg.wait_for_timeout(200); pg.evaluate("ckPause()"); shot('paused')
        pg.context.close()


GRAD = "GRADIENT.state()"
# the head's picture, as a few samples across and down it: [r, g, b, a] each
PICTURE = """()=>{const c=document.querySelector('#app .spgrad');if(!c)return null;const k=document.createElement('canvas');k.width=c.width;k.height=c.height;
  const g=k.getContext('2d');g.drawImage(c,0,0);const top=140*c.height/c.offsetHeight;
  return [.45,.6,.98].flatMap(y=>[.1,.35,.6,.9].map(x=>[...g.getImageData(c.width*x|0,Math.min(c.height-1,(y<.9?top+(c.height-top)*(y-.3):c.height*y))|0,1,1).data]))}"""


def ratio(a, b):
    lum = lambda c: sum(k * (x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4) for k, x in zip((.2126, .7152, .0722), c))
    x, y = sorted((lum(a), lum(b)), reverse=True)
    return (x + .05) / (y + .05)


def gradient(b, t):
    """Q98 the big head's moving gradient: when it moves and when it's still, its colours, and the copies that slide."""
    ok = t.ok
    # still, with motion off: one picture, and nothing running
    pg, sid, o = full(b, t)
    s = pg.evaluate(GRAD); pic = pg.evaluate(PICTURE)
    ok(pg.locator('#app .sphead .spgrad').count() == 1 and s['frames'] >= 1 and not s['running'], f'with motion off the head has one still picture ({s})')
    ok(len({tuple(x[:3]) for x in pic[:8]}) > 4 and all(x[3] == 255 for x in pic[:4]), f'which has folds of several colours ({pic[:8]})')
    ok(all(x[3] == 0 for x in pic[8:]), 'and is clear at the bottom, where the still blend shows')
    box = pg.evaluate("(()=>{const c=document.querySelector('.spgrad').getBoundingClientRect(),h=document.querySelector('.sphead').getBoundingClientRect();return [c.top+scrollY,c.left,c.right-innerWidth,c.bottom-h.bottom]})()")
    ok(all(abs(x - y) < 1 for x, y in zip(box, (-140, 0, 0, 0))), f'it reaches the edges, and 140 px past the top for a pull down ({box})')
    before = pg.evaluate("window.__c=document.querySelector('.spgrad');GRADIENT.state().frames"); pg.evaluate("rerender()"); settle(pg)
    ok(pg.evaluate("__c===document.querySelector('.spgrad')") and pg.evaluate(GRAD)['frames'] == before, 'a redraw keeps the same picture')
    # melting: the small head comes in as the folds go
    pg.evaluate("scrollTo(0,30)"); settle(pg)
    half = pg.evaluate("[+document.querySelector('.spgrad').style.opacity,+getComputedStyle(document.getElementById('spcond'),'::before').opacity]")
    pg.evaluate("scrollTo(0,60)"); settle(pg)
    whole = pg.evaluate("[+document.querySelector('.spgrad').style.opacity,+getComputedStyle(document.getElementById('spcond'),'::before').opacity]")
    ok(half == [.5, .5] and whole == [0, 1], f'it melts into the small head over 60 px ({half}, {whole})')
    same = pg.evaluate("getComputedStyle(document.getElementById('spcond'),'::before').backgroundImage===getComputedStyle(document.querySelector('.sphead'),'::before').backgroundImage")
    ok(same, 'and both have the same blend behind them')
    # navy words on the blend, and the name where the folds end, in all five colours
    for c in ('sky', 'marigold', 'pink', 'lilac', 'teal'):
        v = pg.evaluate("""c=>{const e=document.createElement('i');e.className='c-'+c;document.body.append(e);const out=['--ink','--c','--c-deep','--c-pale','--c-by','--c-by2'].map(n=>{
          const h=getComputedStyle(e).getPropertyValue(n).trim().slice(1);return [0,2,4].map(i=>parseInt(h.slice(i,i+2),16)/255)});e.remove();return out}""", c)
        ink, own, deep, pale, by, by2 = v
        mix = lambda a, k: [k * x + (1 - k) * y for x, y in zip(a, own)]
        low = min(ratio(ink, x) for x in (own, mix(by, .55), mix(by2, .5)))
        ok(low >= 4.5 and min(ratio(ink, x) for x in (deep, pale, by, by2)) >= 3, f'{c}: words on the blend are at least 4.5:1, and the big name 3:1 on any fold ({low:.2f})')
    pg.context.close()
    # moving
    pg, sid, o = full(b, t, init=MOTION_ON)
    ok(until(pg, "GRADIENT.state().v>.9", 6000), 'with motion on it gets going')
    a = pg.evaluate(GRAD); ok(until(pg, f"GRADIENT.state().frames>{a['frames']}&&GRADIENT.state().t>{a['t']}"), 'and keeps moving')
    rest = "(()=>{const s=GRADIENT.state();return !s.running&&s.v===0})()"
    pg.evaluate("scrollTo(0,200)"); ok(until(pg, rest, 5000), 'it stops once the head is the small bar')
    pg.evaluate("scrollTo(0,0)"); ok(until(pg, "GRADIENT.state().v>.5", 5000), 'and starts again back at the top')
    pg.click('#barR [data-a=ckGrid]'); ok(until(pg, rest, 5000), 'it stops under Song controls')
    pg.keyboard.press('Escape'); ok(until(pg, "GRADIENT.state().v>.5", 5000), 'and goes on once they close')
    pg.evaluate("Parts.motion.setReduced(true)"); ok(until(pg, rest, 5000), 'Reduce Motion stops it')
    pg.evaluate("Parts.motion.setReduced(false);rerender()"); ok(until(pg, "GRADIENT.state().v>.5", 5000), 'and turning that off starts it')
    pg.evaluate("o=>{U.sSec=o;rerender();SG_ACT.sgRec(null,'',o)}", o[0]); ok(until(pg, "!!rec", 8000), 'a take starts')
    pg.evaluate("scrollTo(0,0)"); ok(until(pg, rest, 5000) and pg.evaluate("scrollY") < 60, 'and it stays still through it, even with the big head showing')
    stop_take(pg); settle(pg); pg.evaluate("U.sSec=null;scrollTo(0,0);rerender()"); ok(until(pg, "GRADIENT.state().v>.5", 6000), 'then goes on')
    pg.click('#barL [data-a=sgBack]'); until(pg, "!document.querySelector('.zm')"); settle(pg)
    pg.click('.srow [data-a=sgOpen] >> nth=0'); ok(until(pg, "GRADIENT.state().v>.5", 8000), 'opened from its row, it starts once the page has arrived')
    # the still copy that slides away on Back keeps the colour and the folds
    own = pg.evaluate("getComputedStyle(document.querySelector('#app .sphead'),'::before').backgroundColor")
    got = pg.evaluate("""()=>{const seen=[],m=new MutationObserver(l=>l.forEach(r=>r.addedNodes.forEach(n=>{const h=n.querySelector&&n.querySelector('.zm-shot .sphead');
      if(h){const c=h.querySelector('.spgrad');seen.push([getComputedStyle(h,'::before').backgroundColor,!!c&&c.getContext('2d').getImageData(c.width/2|0,c.height*.6|0,1,1).data[3]])}})));
      m.observe(document.body,{childList:true,subtree:true});document.querySelector('#barL [data-a=sgBack]').click();return new Promise(r=>setTimeout(()=>{m.disconnect();r(seen)},60))}""")
    ok(len(got) >= 1 and all(c == own and a == 255 for c, a in got), f'Back: the page slides away with its colour and its folds ({got}, {own})')
    ok(until(pg, "!GRADIENT.state().running&&!document.querySelector('#app .spgrad')", 5000), 'and nothing runs once it has gone')
    pg.context.close()
    # the older page has none
    pg, sid, o = full(b, t, w=1180, h=820)
    ok(pg.locator('.spgrad').count() == 0 and pg.locator('.flood').count() == 1, 'iPad keeps its plain colour')
    pg.context.close()
    # no WebGL: the still blend alone
    pg, sid, o = full(b, t, init="const g0=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(k,...a){return /webgl/.test(k)?null:g0.call(this,k,...a)}")
    ok(pg.evaluate(GRAD)['none'] and pg.locator('.spgrad').count() == 0 and 'gradient' in pg.evaluate("getComputedStyle(document.querySelector('.sphead'),'::before').backgroundImage"), 'with no WebGL the still blend is there on its own')
    pg.context.close()


PARTS = {'head': head, 'settle': settling, 'menus': menus, 'dock': dock, 'controls': controls, 'take': take, 'plain': plain, 'others': others, 'gradient': gradient, 'looks': looks}


def run(b, t):
    for k, f in PARTS.items():
        if not _only or k in _only: f(b, t)
