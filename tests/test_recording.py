"""Recording takes with a fake microphone: saving, leaving mid-take, keeping every take (3.20), playback, and backing up audio."""
import json
from harness import ready, SP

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
    ok(pg.evaluate("TAKES.length") == 2 and pg.locator('.pk-toast').count() == 1, 'leaving the app mid-take saves it and says so')

    pg.click('[data-a=rec]'); pg.wait_for_timeout(1200); pg.click('[data-a=exit]'); pg.wait_for_timeout(1500)
    ok(not pg.evaluate("!!rec"), 'leaving the screen stops the recording')
    pg.wait_for_timeout(500)

    pg.evaluate(SP); pg.wait_for_timeout(200)
    # Q16: the microphone blocked: nothing records, and the shared audio context (woken by the tap) rests again
    pg.evaluate("window.__gum=navigator.mediaDevices.getUserMedia;navigator.mediaDevices.getUserMedia=()=>Promise.reject(new Error('NotAllowedError'));"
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
