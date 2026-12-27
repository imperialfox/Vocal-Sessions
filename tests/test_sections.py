"""Recording a section of a song with a fake microphone: selecting a section, the screen locked while recording,
takes saved to their place in the song, the Takes page (Q70), stars and keeping every take (3.20), unlinking and
reordering, leaving mid-take, and backups made with Exclude recordings."""
import json
from harness import with_song_practice, song_mode

LAUNCH_ARGS = ['--use-fake-device-for-media-stream', '--use-fake-ui-for-media-stream']

LYR = ("[Verse]\nPaper boats along the gutter\nRacing rain down Elmwood Lane\nPast the bakery and the station\n\n[Chorus]\nCarry me over\nLet the river know\n\n"
       "[Verse]\nEvery window holds a candle\nEvery doorway holds a frame\nEvery stranger knows the chorus\n\n[Chorus]\nCarry me over\nLet the river know\n\n"
       "[Bridge]\nI was never made for standing still\nNever one to stay the same\nHold your breath, it's coming\n\n[Outro]\nLet the river know my name")
ADD = """l=>{U.sDraft={step:1,title:'river song',artist:'',text:l};U.sDraft.blocks=splitBlocks(l);U.sDraft.step=2;sgSaveDraft();
  const s=songById(U.songId);return {id:s.id,o:s.order.map(x=>x.o),sid:s.order.map(x=>x.sid)}}"""
# watch what the app asks the microphone and the recorder for
SPY = """()=>{const M=window.MediaRecorder;window.MediaRecorder=class extends M{constructor(s,o){super(s,o);window._recOpts=o||{};
  const tr=s.getAudioTracks()[0];window._recSet=tr&&tr.getSettings?tr.getSettings():{}}};
  window.MediaRecorder.isTypeSupported=M.isTypeSupported.bind(M);
  const g=navigator.mediaDevices.getUserMedia.bind(navigator.mediaDevices);
  navigator.mediaDevices.getUserMedia=c=>{window._recAsk=c;return g(c)}}"""


def run(b, t):
    ok = t.ok
    pg = t.page(b, touch=True, data=with_song_practice(), ctx_args={'permissions': ['microphone']})
    pg.evaluate("U.tab='songs';render()")
    S = pg.evaluate(ADD, LYR); pg.wait_for_timeout(300)
    o1, o2, o3, o4 = S['o'][:4]
    ok(S['sid'][1] == S['sid'][3], 'the repeated chorus is linked')
    sec = lambda o: f'.sgsec[data-o="{o}"]'
    def select(o):
        if pg.evaluate("U.sSec") != o: pg.click(sec(o) + ' .sglab'); pg.wait_for_timeout(150)

    # tap a section to select it
    ok('Tap a section to record it' in pg.inner_text('main'), 'the song says sections can be recorded')
    pg.click(sec(o4) + ' .sgl >> nth=0'); pg.wait_for_timeout(200)
    ok(pg.evaluate("U.sSec") == o4 and pg.locator(sec(o4) + '.sel').count() == 1, 'tapping a section selects it, with a soft patch')
    ok(pg.locator(f'[data-a=sgRec][data-k=\"{o4}\"]').count() == 1 and pg.locator(sec(o4) + ' [data-a=sgTakes]').count() == 0,
       'a selected section offers Record, and no takes pill before there are takes')
    ok('Tap a section' not in pg.inner_text('main'), 'the hint goes once a section is selected')
    pg.click(sec(o4) + ' .sgl >> nth=0'); pg.wait_for_timeout(200)
    ok(pg.evaluate("U.sSec") is None and pg.locator('.sgsec.sel').count() == 0, 'tapping it again deselects it')
    pg.click(sec(o2) + ' .sglab'); pg.wait_for_timeout(150); pg.click(sec(o4) + ' .sglab'); pg.wait_for_timeout(150)
    ok(pg.evaluate("U.sSec") == o4 and pg.locator('.sgsec.sel').count() == 1, 'tapping another section moves the selection')
    song_mode(pg, 'perform'); pg.wait_for_timeout(400)
    pg.click(sec(o4) + ' .sglab'); pg.wait_for_timeout(200)
    ok(pg.locator(f'[data-a=sgRec][data-k=\"{o4}\"]').count() == 1, 'sections can be selected in Perform too')
    song_mode(pg, 'practise'); pg.wait_for_timeout(400)
    pg.evaluate("SG_ACT.sgEdit()"); pg.wait_for_timeout(200)
    ok(pg.locator('[data-a=sgSec]').count() == 0 and pg.locator('[data-a=sgRec]').count() == 0, 'sections can’t be selected while editing')
    pg.evaluate("sgEndEdit(true);rerender()"); pg.wait_for_timeout(200)

    # record from a section
    pg.evaluate(SPY)
    pg.click(sec(o4) + ' .sglab'); pg.wait_for_timeout(150)
    pg.click(f'[data-a=sgRec][data-k=\"{o4}\"]'); pg.wait_for_function("!!rec", timeout=5000); pg.wait_for_timeout(1300)
    ok(pg.evaluate("rec.o") == o4 and pg.evaluate("rec.songId") == S['id'], 'Record starts straight away, for that place in the song')
    ok(pg.inner_text('#spcond b').strip() == 'Recording Chorus 2', 'the small head says what’s recording: ' + pg.inner_text('#spcond b').strip())
    ok(pg.locator('.spmenus.locked').count() == 1 and pg.locator('[data-a=sgSec]').count() == 0, 'the menus dim and sections can’t be tapped')
    ok(pg.locator('#barL [data-a=sgBack]').count() == 0 and pg.locator('[data-a=sgEdit],[data-a=ckGrid]').count() == 0, 'no back or edit while recording')
    ok(pg.locator('#dock .recbar').count() == 1 and pg.locator('#dock .pk-tabbar').count() == 0 and pg.locator('#recMeter i').count() == 14,
       'the recording bar, with the timer and a level meter, takes the place of the tab bar')
    ok(pg.locator(sec(o4) + '.recording').count() == 1 and pg.locator('[data-a=sgRec]').count() == 0, 'the section being recorded is marked, without its pills')
    ok(pg.evaluate("rec.lv.length") > 0, 'the level meter is listening')
    # Q16: one shared audio service for the meter and the mono mix, and the meter on the one frame clock
    a = pg.evaluate("[AUDIO.state(),!!rec.mic&&rec.mic.ctx===AUDIO.ctx(),AUDIO.state().frames]")
    ok(a[0]['made'] == 1 and a[0]['users'] == 1 and a[1], f'Q16: the meter and the mono mix listen through one shared audio context ({a[0]})')
    ok(a[2] >= 1, 'Q16: the meter draws on the shared frame clock')
    pg.evaluate("window.__qs=0;const q=document.querySelectorAll.bind(document);document.querySelectorAll=s=>{if(String(s).includes('recMeter'))window.__qs++;return q(s)};window.__at=rec.lvAt")
    pg.wait_for_function("rec&&rec.lv.length>=14&&rec.lvAt>window.__at+600", timeout=5000)
    ok(pg.evaluate("window.__qs") == 0, f'Q16: the meter keeps moving without looking up its bars each time ({pg.evaluate("window.__qs")} look-ups)')
    pg.evaluate("rerender()"); pg.wait_for_timeout(400)
    ok(pg.evaluate("window.__qs") == 1 and pg.evaluate("[...document.querySelectorAll('#recMeter i')].every(i=>!!i.style.height)"),
       'Q16: after a redraw it finds its new bars once, and draws them')
    ok(pg.evaluate("scrollY") > 100 and pg.evaluate("(()=>{const r=document.querySelector('.sgsec.recording').getBoundingClientRect(),b=document.querySelector('.recbar').getBoundingClientRect();return (r.top<260||scrollY>=document.documentElement.scrollHeight-innerHeight-1)&&r.top>=SPAGE.floor()&&r.bottom<b.top})()"),
       'the page scrolls to the section (as far as its end), clear of the recording bar')
    ok(pg.evaluate("/\\d:\\d\\d/.test(document.getElementById('recT').textContent)"), 'the timer runs')
    pg.click(sec(o2) + ' .sglab', force=True); pg.wait_for_timeout(150)
    ok(pg.evaluate("rec&&rec.o") == o4 and pg.evaluate("U.sSec") == o4, 'tapping another section does nothing while recording')
    ask = pg.evaluate("window._recAsk.audio"); opts = pg.evaluate("window._recOpts")
    ok(ask.get('echoCancellation') is False and ask.get('noiseSuppression') is False and ask.get('autoGainControl') is False and ask.get('channelCount') == 1,
       'voice processing is off, mono')
    ok(opts.get('audioBitsPerSecond') == 96000, 'about 96 kbps')
    ok(pg.evaluate("pickMime()") != '' , 'a recording format is picked: ' + pg.evaluate("pickMime()"))
    t.shot(pg, 'recording')
    pg.click('[data-a=sgStop]'); pg.wait_for_function("!rec&&TAKES.length===1&&!!document.querySelector('.pk-toast')", timeout=5000); pg.wait_for_timeout(300)
    tk = pg.evaluate("TAKES.map(t=>({id:t.id,o:t.o,s:t.songId,star:t.star}))")
    ok(len(tk) == 1 and tk[0]['o'] == o4 and tk[0]['s'] == S['id'], 'stopping saves the take with its place in the song')
    ok(pg.evaluate("Date.now()-songById(U.songId).practised") < 10000, 'recording a take marks the song as practised')
    ok(pg.evaluate("U.view") == 'lyr' and pg.evaluate("U.sheet") is None and pg.locator('#app .sgsong').count() == 1,
       'Q70: you stay on the lyrics after a take')
    ok('Take 1 saved · Chorus 2' in pg.inner_text('.pk-toast') and pg.inner_text('.pk-toast .pk-toast-undo').strip() == 'Listen',
       'Q70: the toast says the take is saved, with Listen: ' + pg.inner_text('.pk-toast'))
    ok(pg.locator(sec(o4) + ' [data-a=sgTakes]').inner_text().strip() == '1 take', 'Q70: the section’s pill counts the new take')
    ok(pg.evaluate("isSong()&&X.song===U.songId&&X.start>0&&X.takes.length===1"), '3.20: a take on the song page starts song practice for that song, timed from it')
    pg.click('.pk-toast .pk-toast-undo'); pg.wait_for_function("U.view==='sgtake'", timeout=5000); pg.wait_for_timeout(300)
    txt = pg.text_content('#app')
    ok('Take 1 · Chorus 2' in txt and 'Listen again tomorrow' in txt and pg.evaluate("TAKE.state().open") == tk[0]['id'],
       'Q78: Listen opens the new take’s own page')
    ok(pg.evaluate("playingId") is None, 'not playing yet')
    ok(pg.locator('#dock [data-a=tkAgain]').inner_text().strip() == 'Record again', 'with Record again in the dock')
    t.shot(pg, 'takes-page')

    pg.click('#app #tkPP'); pg.wait_for_timeout(900)
    ok(pg.evaluate("playingId") == tk[0]['id'], 'the new take plays')
    ok(pg.evaluate(f"TAKE.now('{tk[0]['id']}')") > 0, 'with its progress showing')
    pg.click('#app #tkPP'); pg.wait_for_timeout(150)
    pg.click('#app .tkstb'); pg.wait_for_timeout(400)
    ok(pg.evaluate("TAKES[0].star") is True and pg.locator('#app .tkstb.on').count() == 1, 'starring the new take')

    pg.click('#dock [data-a=tkAgain]'); pg.wait_for_function("!!rec", timeout=5000); pg.wait_for_timeout(1200)
    ok(pg.evaluate("U.view") == 'lyr' and pg.evaluate("U.sSec") == o4 and pg.evaluate("rec.o") == o4,
       'Q70: Record again goes back to the song page, that section selected, and records there')
    pg.click('[data-a=sgStop]'); pg.wait_for_function("!rec&&TAKES.length===2", timeout=5000); pg.wait_for_timeout(200)
    a = pg.evaluate("AUDIO.state()")
    ok(a['made'] == 1 and a['users'] == 0 and a['frames'] == 0, f'Q16: the second take reused the same audio context, let go of when it stopped ({a})')
    ok(pg.locator(sec(o4) + ' [data-a=sgTakes]').inner_text().strip() == '2 takes', 'the selected section shows "2 takes"')
    pg.click(sec(o4) + ' [data-a=sgTakes]'); pg.wait_for_function("U.view==='sgtakes'", timeout=5000); pg.wait_for_timeout(300)
    ok(pg.locator('#app .tkr').count() == 2 and pg.locator('#app .tkr .tkstar').count() == 1,
       'Q70: the takes pill pushes the Takes page on this section, the starred take under the new one')
    pg.click('#barL [data-a=tkBack]'); pg.wait_for_timeout(300)
    ok(pg.evaluate("U.view") == 'lyr' and pg.evaluate("U.sSec") == o4, 'Q70: Back returns to the song page')
    pg.click(sec(o4) + ' .sglab'); pg.wait_for_timeout(200)
    ok('2 takes' in pg.inner_text(sec(o4) + ' .sghead') and pg.locator(sec(o2) + ' .shared').count() == 0,
       'deselected, its header says "2 takes"; the linked Chorus 1 keeps its own (none)')

    # 3.20: every take is kept, across sections
    for _ in range(3):
        select(o1)
        pg.click(f'[data-a=sgRec][data-k=\"{o1}\"]'); pg.wait_for_function("!!rec", timeout=5000); pg.wait_for_timeout(1100)
        n = pg.evaluate("TAKES.length")
        pg.click('[data-a=sgStop]'); pg.wait_for_function(f"!rec&&TAKES.length==={n + 1}", timeout=5000); pg.wait_for_timeout(150)
    loose = pg.evaluate(f"TAKES.filter(t=>t.songId==='{S['id']}'&&!t.star).map(t=>t.o)")
    ok(len(loose) == 4 and loose.count(o1) == 3, 'every take is kept: nothing is removed automatically')
    ok(pg.evaluate("TAKES.filter(t=>t.star).length") == 1 and pg.evaluate(f"TAKES.find(t=>t.star).o") == o4, 'the starred take is kept')
    select(o1); pg.click(sec(o1) + ' [data-a=sgTakes]'); pg.wait_for_timeout(300)
    txt = pg.text_content('#app')
    ok('Verse 1 · 3' in txt and 'All takes · 5' in txt and pg.locator('#app .tkr').count() == 3,
       'the page switches between this section’s takes and all of them: ' + txt.replace('\n', ' | ')[:120])
    pg.click('#app [data-a=tkTab][data-v=all]'); pg.wait_for_timeout(250)
    heads = pg.evaluate("[...document.querySelectorAll('#app .tkgh')].map(h=>h.textContent)")
    ok(pg.locator('#app .tkr').count() == 5 and heads == ['Verse 1 · 3 takes', 'Chorus 2 · 2 takes'],
       f'Q70: All takes lists every take under its section’s header, in song order ({heads})')
    pg.click('#barL [data-a=tkBack]'); pg.wait_for_timeout(200)

    # older takes without a place belong to the whole song, and still show in song practice
    pg.evaluate(f"""(async()=>{{const b=new Blob([new Uint8Array(3000)],{{type:'audio/mp4'}});
      await putTake({{id:'old1',songId:'{S['id']}',created:Date.now()-5*864e5,len:9,size:3000,type:'audio/mp4',blob:b,star:true}});await refreshTakes();rerender();}})()""")
    pg.wait_for_timeout(300)
    ok(pg.evaluate("TAKES.length") == 6 and pg.evaluate(f"takesAt('{S['id']}','{o1}').length===3&&takesAt('{S['id']}','{o4}').length===2"),
       'a take without a place isn’t counted on any section')
    pg.evaluate("U.sSec=null;rerender()"); pg.wait_for_timeout(100)  # Q96 with no section tapped, Record opens Song practice
    pg.click('[data-a=sgPractise]'); pg.wait_for_timeout(400)
    rows = pg.evaluate("[...document.querySelectorAll('.tk')].map(x=>x.textContent)")
    ok(len(rows) == 6 and sum('· Verse 1' in r for r in rows) == 3 and sum('· Chorus 2' in r for r in rows) == 2,  # Q20: "Take 3 · Verse 1"
       'song practice lists every take, saying which section each came from')
    ok(pg.evaluate("X.takes.length") == 5, 'the section takes belong to this song practice')
    pg.click('#bar [data-a=exit]'); pg.wait_for_timeout(300)
    pg.evaluate("X=null;saveDraft();rerender()")
    pg.evaluate(f"openSong('{S['id']}')"); pg.wait_for_timeout(300)

    # unlinking and reordering keep takes in place
    pg.evaluate("SG_ACT.sgEdit()"); pg.wait_for_timeout(150)
    pg.evaluate(f"U.sheet='sgUnlink';U.sd={{k:'{o4}'}};SG_ACT.sgDoUnlink()"); pg.wait_for_timeout(150)
    pg.evaluate("SG.drag={el:true,from:3,to:0};sgEndDrag()"); pg.wait_for_timeout(150)
    pg.evaluate("sgEndEdit(true);rerender()"); pg.wait_for_timeout(250)
    first = pg.evaluate("songById(U.songId).order[0]")
    ok(first['o'] == o4 and first['sid'] != S['sid'][1], 'the chorus was unlinked and moved to the top')
    ok(pg.evaluate(f"TAKES.filter(t=>t.o==='{o4}').length") == 2 and '2 takes' in pg.inner_text('.sgsec >> nth=0'),
       'its takes moved with it')
    select(o4); pg.click(sec(o4) + ' [data-a=sgTakes]'); pg.wait_for_timeout(300)
    ok('Chorus' in pg.inner_text('#app .tkseg') and pg.locator('#app .tkr').count() == 2, 'and its Takes page still lists them')
    pg.click('#barL [data-a=tkBack]'); pg.wait_for_timeout(200)

    # leaving the app mid-take saves it, and you're still on the lyrics on return
    select(o3); pg.click(f'[data-a=sgRec][data-k=\"{o3}\"]'); pg.wait_for_function("!!rec", timeout=5000); pg.wait_for_timeout(1200)
    pg.evaluate("Object.defineProperty(document,'hidden',{configurable:true,get:()=>true});document.dispatchEvent(new Event('visibilitychange'))"); pg.wait_for_timeout(1000)
    pg.evaluate("Object.defineProperty(document,'hidden',{configurable:true,get:()=>false});document.dispatchEvent(new Event('visibilitychange'))"); pg.wait_for_timeout(800)
    ok(pg.evaluate("!rec") and pg.evaluate(f"TAKES.some(t=>t.o==='{o3}')") and pg.evaluate("U.view") == 'lyr'
       and 'saved when you left' in pg.inner_text('.pk-toast'), 'leaving the app stops and saves the take, on the lyrics')

    # recording stops at the time limit, and when leaving the song
    pg.click(f'[data-a=sgRec][data-k=\"{o3}\"]'); pg.wait_for_function("!!rec", timeout=5000); pg.wait_for_timeout(1100)
    pg.evaluate("rec.started=Date.now()-(MAX_TAKE+1)*1000"); pg.wait_for_function("!rec", timeout=4000); pg.wait_for_timeout(500)
    ok(pg.evaluate("U.view") == 'lyr' and 'saved' in pg.inner_text('.pk-toast'), 'recording stops by itself at the time limit')
    pg.click(f'[data-a=sgRec][data-k=\"{o3}\"]'); pg.wait_for_function("!!rec", timeout=5000); pg.wait_for_timeout(1100)
    ids = pg.evaluate("TAKES.map(t=>t.id)")
    pg.evaluate("go(()=>{U.view=null;U.tab='today'})"); pg.wait_for_function("!rec", timeout=4000); pg.wait_for_timeout(400)
    ok(pg.evaluate("ids=>TAKES.some(t=>!ids.includes(t.id))", ids) and pg.evaluate("U.sheet") is None and 'stopped and saved' in pg.inner_text('.pk-toast'),
       'leaving the song stops and saves the take')
    pg.evaluate("sgp().sort='recent';U.tab='songs';U.view=null;render()"); pg.wait_for_timeout(300)
    first_row = pg.inner_text('#slist .rowc >> nth=0')
    ok('River Song' in first_row and 'Practised today' in first_row, 'the list shows it practised today, first under Recently practised')
    pg.context.close()

    # backups: Exclude recordings
    pg = t.page(b, data=with_song_practice())
    pg.evaluate("""(async()=>{const b=new Blob([new Uint8Array(3000).map((_,i)=>i%251)],{type:'audio/mp4'});
      for(const [id,o] of [['k1','oA'],['k2',null]])await putTake(Object.assign({id,songId:'g_1',created:Date.now()-864e5,len:12,size:b.size,type:'audio/mp4',blob:b,star:false},o?{o}:{}));
      await refreshTakes();U.tab='settings';U.view='set';U.setPg='backup';render();})()"""); pg.wait_for_timeout(300)
    pg.click('[data-a=exportPrep]'); pg.wait_for_function("U.sheet==='exportReady'", timeout=10000)
    ok(pg.locator('[data-a=exportNoRec][aria-checked=false]').count() == 1, 'backups include recordings unless you exclude them')
    with pg.expect_download(timeout=5000) as dl: pg.click('[data-a=exportSave]')
    full = json.load(open(dl.value.path(), encoding='utf-8'))
    ok(len(full['takes']) == 2 and any(x.get('o') == 'oA' for x in full['takes']) and 'recordingsExcluded' not in full,
       'a normal backup carries the recordings, with their place in the song')
    pg.click('[data-a=exportPrep]'); pg.wait_for_function("U.sheet==='exportReady'", timeout=10000)
    pg.click('[data-a=exportNoRec]'); pg.wait_for_function("pendingExport&&pendingExport.noRec&&!pendingExport.busy", timeout=10000); pg.wait_for_timeout(200)
    ok(pg.evaluate("U.sheet") == 'exportReady' and 'Not included' in pg.text_content('.sheet') and pg.locator('[data-a=exportNoRec][aria-checked=true]').count() == 1,
       'Exclude recordings remakes the file on the same sheet')
    t.shot(pg, 'export-no-recordings')
    with pg.expect_download(timeout=5000) as dl: pg.click('[data-a=exportSave]')
    path = dl.value.path(); nr = json.load(open(path, encoding='utf-8'))
    ok(nr['takes'] == [] and nr['recordingsExcluded'] is True and nr['summary']['recordings'] == 0, 'the file has no recordings and says so')
    ok(pg.evaluate("p=>checkCode(p)", nr) == nr['checkCode'], 'its check code covers the file as written')
    ok('left out' in ' '.join(nr['README']), 'its read-me says the recordings were left out')
    pg.wait_for_timeout(300)
    ok(pg.evaluate("loadLog()[0].noRec") is True, 'the backup history notes it')

    with pg.expect_file_chooser() as fc: pg.click('[data-a=checkPick]')
    fc.value.set_files(path); pg.wait_for_function("U.sheet==='bkReport'", timeout=10000)
    txt = pg.text_content('.sheet')
    ok('This backup is complete' in txt and 'Recordings not included' in txt, 'Check a backup: complete, recordings not included')
    pg.click('.sheet .xbtn'); pg.wait_for_timeout(200)

    pg.evaluate("D.sessions.pop();save();render()")
    with pg.expect_file_chooser() as fc: pg.click('[data-a=importPick]')
    fc.value.set_files(path); pg.wait_for_function("U.sheet==='bkReport'", timeout=10000)
    txt = pg.text_content('.sheet')
    ok('Recordings not included' in txt and 'keeps the 2 recordings' in txt and 'Restoring removes' not in txt,
       'Import says recordings aren’t included and this device’s are kept')
    t.shot(pg, 'import-no-recordings', full_page=True)
    pg.click('[data-a=importYes]'); pg.wait_for_function("U.sheet===null", timeout=10000); pg.wait_for_timeout(300)
    ok(pg.evaluate("TAKES.length") == 2 and pg.evaluate("TAKES.every(t=>t.blob&&t.blob.size>0)") and pg.evaluate("D.sessions.length") == 3,
       'restoring it keeps this device’s recordings')
    ok('recordings were kept' in pg.inner_text('.pk-toast'), 'and says so')
    pg.evaluate("U.tab='settings';U.view='set';U.setPg='backup';render()"); pg.click('[data-a=sheet][data-v=undoRestore]'); pg.wait_for_timeout(300)
    ok('didn’t include recordings' in pg.text_content('.sheet'), 'the undo sheet says the recordings were kept')
    pg.click('[data-a=undoYes]'); pg.wait_for_function("U.sheet===null", timeout=10000); pg.wait_for_timeout(300)
    ok(pg.evaluate("TAKES.length") == 2 and pg.evaluate("D.sessions.length") == 2, 'undoing it leaves the recordings alone')
