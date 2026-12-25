"""Recording takes with a fake microphone: saving, leaving mid-take, keeping every take (3.20), playback, and backing up audio."""
import json
from harness import ready, until, SP

SAID = "[...document.querySelectorAll('.pk-toast')].some(e=>e.textContent==='Your take was saved when you left the app')"

LAUNCH_ARGS = ['--use-fake-device-for-media-stream', '--use-fake-ui-for-media-stream']

def run(b, t):
    ok = t.ok
    pg = t.page(b, ctx_args={'permissions': ['microphone']})
    pg.evaluate(SP); pg.click('[data-a=song][data-k=g_1]')
    pg.click('[data-a=rec]'); pg.wait_for_timeout(2500); pg.click('[data-a=rec]'); pg.wait_for_timeout(1200)
    ok(pg.evaluate("TAKES.length") == 1, 'recording and stopping saves a take')
    ok(pg.evaluate("X.takes.length") == 1, 'the take belongs to this song practice')

    pg.click('[data-a=rec]'); pg.wait_for_timeout(1500)
    pg.evaluate("Object.defineProperty(document,'hidden',{configurable:true,get:()=>true});document.dispatchEvent(new Event('visibilitychange'))"); pg.wait_for_timeout(1200)
    pg.evaluate("Object.defineProperty(document,'hidden',{configurable:true,get:()=>false});document.dispatchEvent(new Event('visibilitychange'))"); pg.wait_for_timeout(900)
    ok(pg.evaluate("TAKES.length") == 2 and until(pg, SAID, 3000), 'leaving the app mid-take saves it and says so')

    pg.click('[data-a=rec]'); pg.wait_for_timeout(1200); pg.click('[data-a=exit]'); pg.wait_for_timeout(1500)
    ok(not pg.evaluate("!!rec"), 'leaving the screen stops the recording')
    pg.wait_for_timeout(500)

    pg.evaluate(SP); pg.wait_for_timeout(200)
    # Q16: the microphone blocked: nothing records, and the shared audio context (woken by the tap) rests again
    pg.evaluate("window.__gum=navigator.mediaDevices.getUserMedia;navigator.mediaDevices.getUserMedia=()=>Promise.reject(new DOMException('refused','NotAllowedError'));"
                "const c=AUDIO.ctx(),r=c.resume.bind(c);window.__res=c.resume;c.resume=()=>new Promise(ok=>setTimeout(()=>r().then(ok),300));0")
    # (the context is slow to wake, as on a quick machine where the refusal comes first: it still rests once awake)
    pg.click('[data-a=rec]')
    pg.wait_for_function("[...document.querySelectorAll('.pk-toast')].some(e=>e.textContent.includes('Microphone access was blocked'))", timeout=5000)
    pg.wait_for_function("!AUDIO.state().waking&&AUDIO.state().ctx==='suspended'", timeout=5000)
    ok(not pg.evaluate("!!rec") and pg.evaluate("AUDIO.state().users") == 0 and pg.evaluate("AUDIO.state().made") == 1,
       'Q16: with the microphone blocked, nothing records and the one shared audio context rests again')
    pg.evaluate("navigator.mediaDevices.getUserMedia=window.__gum;delete AUDIO.ctx().resume;0")
    for _ in range(3):
        pg.click('[data-a=rec]'); pg.wait_for_timeout(1100); pg.click('[data-a=rec]'); pg.wait_for_timeout(900)
    ok(pg.evaluate("TAKES.filter(t=>t.songId==='g_1'&&!t.star).length") == 6, '3.20: every take is kept (no keep-last-3 rule)')
    pg.click('[data-a=playTake] >> nth=0'); pg.wait_for_timeout(400); ok(pg.evaluate("!!playingId"), 'a take plays')
    pg.click('[data-a=playTake] >> nth=0'); pg.wait_for_timeout(200)
    pg.click('[data-a=cta]'); pg.wait_for_timeout(500); pg.click('[data-a=saveHow]'); pg.wait_for_timeout(500)
    ss = pg.evaluate("D.songSessions[0]"); ok(bool(ss) and len(ss['takes']) >= 1, 'song practice is saved with its takes')
    pg.click('.xbtn[data-a=close]'); pg.wait_for_timeout(300)

    pg.evaluate("scrollTo(0,0);U.tab='settings';U.view='set';U.setPg='backup';render()"); pg.wait_for_timeout(300)
    pg.click('[data-a=exportPrep]'); pg.wait_for_function("U.sheet==='exportReady'", timeout=10000)
    with pg.expect_download(timeout=5000) as dl: pg.click('[data-a=exportSave]')
    path = dl.value.path(); data = json.load(open(path, encoding='utf-8'))
    ok(len(data['takes']) >= 3, 'the backup includes the recordings')
    pg.evaluate("(async()=>{await clearTakes();D={v2:true};migrate();save();await refreshTakes();render();})()"); pg.wait_for_timeout(300)
    pg.evaluate("U.tab='settings';U.view='set';U.setPg='backup';render()")
    with pg.expect_file_chooser() as fc: pg.click('[data-a=importPick]')
    fc.value.set_files(path); pg.wait_for_function("U.sheet==='bkReport'", timeout=10000)
    pg.click('[data-a=importYes]'); pg.wait_for_function("U.sheet===null", timeout=10000); pg.wait_for_timeout(300)
    ok(pg.evaluate("D.songSessions.length") == 1 and pg.evaluate("TAKES.length") >= 3, 'importing the file restores song practice and recordings')
    ok(pg.evaluate("TAKES.every(t=>t.blob&&t.blob.size>0)"), 'restored recordings have their audio')
    safety(b, t)
    session_type(b, t)
    unsaved(b, t)


# Q66: the microphone's tracks, kept before the take ends, so the test can see whether they were let go of
GRAB = "window.__tr=rec.stream.getTracks();0"
MIC_FREE = "!rec&&window.__tr.every(t=>t.readyState==='ended')&&AUDIO.state().users===0"


def safety(b, t):
    """Q66: stopRec() in order (the microphone let go of only after the recorder has handed over its last audio, with a
    fallback), and a recording that ends cleanly when the recorder fails or the microphone goes."""
    ok = t.ok
    pg = t.page(b, ctx_args={'permissions': ['microphone']})
    pg.evaluate(SP); pg.click('[data-a=song][data-k=g_1]')
    n0 = pg.evaluate("TAKES.length")

    def take(setup, end, what, wait=2200):
        nonlocal n0
        pg.click('[data-a=rec]'); pg.wait_for_function("!!rec&&!!rec.mr", timeout=5000); pg.wait_for_timeout(wait)
        pg.evaluate(GRAB)
        if setup: pg.evaluate(setup + ';0')  # ;0: an expression ending in a function would be called by Playwright
        pg.evaluate(end + ';0')
        got = pg.wait_for_function(f"n=>TAKES.length>n&&({MIC_FREE})", arg=n0, timeout=6000) and True
        n1 = pg.evaluate("TAKES.length")
        ok(got and n1 == n0 + 1, f'Q66: {what}: the take is saved and the microphone let go of')
        n0 = n1
        pg.evaluate("U.sheet=null;U.sd={};render()"); pg.wait_for_timeout(200)

    # in order: when the recorder is asked to stop, the microphone is still open (it closes once onstop has come)
    take("const r=rec,s=r.mr.stop.bind(r.mr);r.mr.stop=()=>{s();window.__live=r.stream.getTracks().every(t=>t.readyState==='live')}",
         "stopRec()", 'stopping normally')
    ok(pg.evaluate("window.__live") is True, 'Q66: the microphone is let go of only after the recorder has stopped')
    ok(pg.evaluate("TAKES[0].size") > 1000, 'Q66: and the take has its audio')
    # mr.stop() throwing: the take is still saved, and the microphone still let go of (it used to read rec after saving)
    take("rec.mr.stop=()=>{throw new Error('broken')}", "stopRec()", 'the recorder’s stop() throwing')
    # the recorder never says it has stopped: saved from what arrived, about 1.5 s later
    take("rec.mr.stop=()=>{}", "stopRec()", 'no stop event from the recorder (the 1.5 s fallback)')
    # the recorder fails
    take(None, "rec.mr.onerror(new Event('error'))", 'the recorder failing (onerror)')
    # the microphone goes (unplugged, or taken by a call): its track ends
    take(None, "rec.stream.getAudioTracks()[0].dispatchEvent(new Event('ended'))", 'the microphone going')
    ok(not pg.evaluate("NOW.kind()"), 'Q66: after each, nothing is left recording in one sound at a time')


# Q84: Safari's rule, as WebKit's MediaDevices.cpp has it: the microphone is refused unless the page's audio session is
# 'auto' or 'play-and-record'. Chromium has no navigator.audioSession, so this stands in for it
SAFARI = """(()=>{const l=window.__as={type:'auto'};
  Object.defineProperty(navigator,'audioSession',{value:{get type(){return l.type},set type(v){l.type=v}}});
  const g=navigator.mediaDevices.getUserMedia.bind(navigator.mediaDevices);window.__fail=null;
  navigator.mediaDevices.getUserMedia=async c=>{if(window.__fail)throw new DOMException('test',window.__fail);
    if(l.type!=='auto'&&l.type!=='play-and-record')throw new DOMException('AudioSession category is not compatible with audio capture.','InvalidStateError');
    return g(c)}})()"""
AS = "window.__as.type"
SAYS = "s=>[...document.querySelectorAll('.pk-toast')].some(e=>e.textContent.includes(s))"


def session_type(b, t):
    """Q84: a take records after a pattern, a guide note and Find your bridge, and the audio session is given back."""
    ok = t.ok
    pg = t.page(b, ctx_args={'permissions': ['microphone']}, init=SAFARI)

    def take(what, back):
        n = pg.evaluate("TAKES.length")
        pg.evaluate("U.sheet=null;rerender();startRec({songId:'g_1'});0")
        on = until(pg, "!!rec&&!!rec.mr", 5000)
        ok(on and pg.evaluate(AS) == 'play-and-record', f'Q84: {what}: a take records, with the audio session open for the microphone')
        pg.wait_for_timeout(1300); pg.evaluate("stopRec();0")
        ok(until(pg, f"!rec&&TAKES.length==={n + 1}", 6000) and pg.evaluate(AS) == back, f'Q84: {what}: it saves, and the audio session goes back to {back}')

    take('before any sound', 'auto')
    pg.evaluate("go(()=>{U.tab='exercises';U.view='ex';U.exId='humming';U.exTab='summary';U.exLv={id:'humming',lv:1};U.prevTab='exercises'})")
    pg.wait_for_selector('#pPlay'); pg.click('#pPlay'); until(pg, "PAT.state().playing")
    ok(pg.evaluate(AS) == 'playback', 'Q84: a pattern plays as playback')
    pg.click('#pPlay'); until(pg, "!PAT.state().playing")
    take('after a pattern', 'playback')
    # recording while the pattern still plays stops it first
    pg.click('#pPlay'); until(pg, "PAT.state().playing"); take('straight from a playing pattern', 'playback')
    # a guide note, through the same engine
    pg.evaluate("PAT.tone(60);0"); ok(pg.evaluate(AS) == 'playback' and pg.evaluate("!!NOW.kind()"), 'Q84: a guide note sounds')
    take('after a guide note', 'playback')
    # Find your bridge listens, then lets go
    pg.evaluate("U.sheet='bridge';U.sd={};rerender()"); pg.click('#layer [data-a=bfStart]')
    until(pg, "AUDIO.state().users===1", 5000)
    ok(pg.evaluate(AS) == 'play-and-record', 'Q84: Find your bridge listens as play-and-record')
    pg.click('#layer .xbtn'); until(pg, "U.sheet===null&&AUDIO.state().users===0", 5000)
    ok(pg.evaluate(AS) == 'playback', 'Q84: and gives it back when it closes')
    take('after Find your bridge', 'playback')
    # what's said when the microphone doesn't open, and the session given back
    for name, says in (('NotAllowedError', 'Microphone access was blocked'), ('NotReadableError', 'The microphone couldn’t start'), ('InvalidStateError', 'The microphone couldn’t start')):
        pg.evaluate("n=>{window.__fail=n;startRec({songId:'g_1'})}", name)
        ok(until(pg, SAYS, 5000, says) and pg.evaluate(AS) == 'playback' and not pg.evaluate("rec||recBusy"), f'Q84: {name}: “{says}”, and the audio session is given back')
    pg.evaluate("window.__fail=null;window.__MR=MediaRecorder;window.MediaRecorder=function(){throw new Error('none')};window.MediaRecorder.isTypeSupported=()=>false;startRec({songId:'g_1'});0")
    ok(until(pg, "!recBusy&&AUDIO.state().users===0&&window.__as.type==='playback'", 5000) and until(pg, SAYS, 3000, 'The microphone couldn’t start'),
       'Q84: a recorder that can’t be made lets go of everything')
    pg.evaluate("window.MediaRecorder=window.__MR;0"); take('and recording works again', 'playback')
    pg.context.close()


FULL = """(()=>{const P=IDBObjectStore.prototype.put;IDBObjectStore.prototype.put=function(v,k){
  if(window.__full&&this.name==='takes')throw new DOMException('full','QuotaExceededError');return P.apply(this,arguments)}})()"""
HIDE = "h=>{Object.defineProperty(document,'hidden',{configurable:true,get:()=>h});document.dispatchEvent(new Event('visibilitychange'))}"
NEWER = """v=>{const F=window.__F=window.__F||window.fetch;window.fetch=(u,o)=>o&&o.cache==='reload'?Promise.resolve(new Response("const APP_VERSION='"+v+"'")):F(u,o)}"""


def unsaved(b, t):
    """Q84: a take that couldn't be saved is never called saved, never lost to an update, and tried again after a delete."""
    ok = t.ok
    pg = t.page(b, ctx_args={'permissions': ['microphone']}, init=FULL)
    pg.evaluate("window.__said=[];const _t=toast;toast=(...a)=>{__said.push(a[0]);return _t(...a)};0")
    pg.evaluate(SP); pg.click('[data-a=song][data-k=g_1]')
    pg.click('[data-a=rec]'); pg.wait_for_timeout(1500); pg.click('[data-a=rec]'); until(pg, "TAKES.length===1")
    pg.click('[data-a=rec]'); pg.wait_for_timeout(1500)
    pg.evaluate("window.__full=true;0"); pg.evaluate(HIDE, True); until(pg, "UNSAVED.length===1"); pg.evaluate(HIDE, False)
    ok(until(pg, SAYS, 4000, 'couldn’t save the take'), 'Q84: a take that couldn’t be saved on leaving the app says so on return')
    pg.wait_for_timeout(700)
    ok(not pg.evaluate("__said.some(s=>/was saved/.test(s))"), 'Q84: and is never called saved')
    # an update: the page isn't reloaded while the take is only in memory
    pg.evaluate("window.__same=1;go(()=>{U.tab='today';U.view=null})"); pg.evaluate(NEWER, '999.0')
    r = pg.evaluate("refreshApp()"); pg.wait_for_timeout(1000)
    ok(r == 'ok' and pg.evaluate("window.__same===1&&UNSAVED.length===1") and until(pg, SAYS, 3000, 'Still couldn’t save the take'),
       'Q84: an update waits while a take isn’t saved, and Retry shows')
    # deleting a take makes room
    pg.evaluate("window.__full=false;TAKE.del(TAKES[0].id);0")
    ok(until(pg, "UNSAVED.length===0&&TAKES.length===1", 5000) and until(pg, SAYS, 3000, 'Take saved'), 'Q84: deleting a take tries the waiting one again')
    pg.evaluate("refreshApp();0")
    ok(until(pg, "window.__same===undefined&&typeof TAKES!=='undefined'&&TAKES.length===1", 10000), 'Q84: then the update reloads, with the take kept')
    ready(pg); pg.context.close()
