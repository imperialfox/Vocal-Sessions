"""Q70 · the Takes page (VS-115) and, since Q78, one take's own page (VS-117). Both doors on a song page push the page on iPhone (zoom on iPad and Mac), Back and
swipe back (below and past the threshold) return to the song page, a take row's own swipe isn't a swipe back and shows
Star and Delete, hold opens the take menu, a section take ends on the lyrics with a Listen toast that pushes the page
with that take open, Record again in a section's dock, and the Search door. Every fixture is a tone written by the test."""
from harness import with_song_practice, ready, until, HIDE
from test_batch12 import wav_take, lyric_song, held, let_go
from test_sclock import drag

LAUNCH_ARGS = ['--autoplay-policy=no-user-gesture-required', '--use-fake-device-for-media-stream', '--use-fake-ui-for-media-stream']
ON = "try{localStorage.setItem('vocalMotion','4')}catch(e){}"
QUIET = "!document.getAnimations().some(a=>(a.playState==='running'||a.playState==='pending')&&a.effect.getTiming().iterations!==Infinity)&&!ZOOM.busy()"
CLEAN = "!document.querySelector('.zm')&&!document.querySelector('.zm-src')&&!ZOOM.busy()"
WHERE = "U.tab+'|'+(U.view||'')"
PUSH = """(()=>{const l=document.querySelector('.zm.push');if(!l)return null;const m=e=>new DOMMatrix(getComputedStyle(e).transform).m41;
  return {page:m(l.querySelector('.zm-page')),under:m(l.querySelector('.zm-under')),ghost:!!document.querySelector('.zm .zm-ghost'),n:document.querySelectorAll('.zm').length}})()"""
SONG = "id=>go(()=>{U.tab='songs';U.view='lyr';U.songId=id})"


def quiet(pg, ms=30000):
    pg.wait_for_function(QUIET, timeout=ms)
    pg.wait_for_timeout(60)


def setup(pg):
    sid = lyric_song(pg)
    o = pg.evaluate("id=>songById(id).order.map(x=>x.o)", sid)
    for i, (oo, m) in enumerate([(o[0], 50), (o[1], 40), (o[1], 30), (None, 20)]):
        pg.evaluate(wav_take(4), ['k%d' % i, sid, oo, m])
    pg.evaluate(SONG, sid)
    return sid, o


def doors(b, t):
    """Both doors push (motion on), Back and swipe back return to the song page, a row's swipe and hold stay on the page."""
    ok = t.ok
    pg = t.page(b, touch=True, data=with_song_practice(), init=ON)
    sid, o = setup(pg); quiet(pg)
    door = pg.locator('#dock [data-a=tkOpenAll]')
    ok(door.get_attribute('data-zk') == 'tk:' + sid and door.get_attribute('data-push') is not None, 'the Takes button in the dock is a push door (Q96)')
    door.click(); pg.wait_for_timeout(320)
    p = pg.evaluate(PUSH)
    ok(p and not p['ghost'] and p['n'] == 1 and 1 < p['page'] < 389 and p['under'] < -8, f'Takes · n pushes the page in from the right ({p})')
    quiet(pg)
    ok(pg.evaluate(WHERE) == 'songs|sgtakes' and pg.evaluate(CLEAN) and pg.evaluate("U.sheet") is None, 'and lands on the Takes page, not a sheet')
    ok(pg.inner_text('#barT').strip() == 'Takes' and pg.locator('#app h1.pk-large-title').inner_text().strip() == 'Takes'
       and pg.inner_text('#app .tksub').strip().endswith('· 4 takes'), 'a large title, and the song and its count under it')
    ok(pg.locator('#app .tkseg').count() == 0 and pg.locator('#app .tkgh').count() == 3, 'All takes, a header per section')
    ok(pg.locator('#dock .tkagain').count() == 0, 'no Record again on All takes')
    pg.click('#barL [data-a=tkBack]'); quiet(pg)
    ok(pg.evaluate(WHERE) == 'songs|lyr' and pg.evaluate("U.songId") == sid and pg.evaluate(CLEAN), 'Back returns to the song page')

    # the section door
    pg.evaluate("o=>{U.sSec=o;rerender()}", o[1]); quiet(pg)
    sd = pg.locator(f'.sgsec[data-o="{o[1]}"] [data-a=sgTakes]')
    ok(sd.get_attribute('data-zk') == 'tk:' + o[1] and sd.get_attribute('data-push') is not None, 'a section’s takes pill is a push door')
    sd.click(); pg.wait_for_timeout(320)
    p = pg.evaluate(PUSH)
    ok(p and not p['ghost'] and 1 < p['page'] < 389, f'it pushes too ({p})')
    quiet(pg)
    ok(pg.evaluate("U.tkp.o") == o[1] and pg.locator('#app .tkseg').count() == 1 and pg.locator('#app .tkr').count() == 2,
       'on that section, with the switch to All takes')
    ok(pg.locator('#dock .tkagain').count() == 1 and 'Record again' in pg.inner_text('#dock .tkagain'), 'Record again sits in the dock')

    # swipe back: below the threshold springs back, past it goes back
    y = pg.evaluate("(()=>{const r=document.querySelector('#app h1').getBoundingClientRect();return r.top+r.height/2})()")
    drag(pg, 60, y, 110, y + 2, steps=6, ms=16); quiet(pg)
    ok(pg.evaluate(WHERE) == 'songs|sgtakes' and pg.evaluate(CLEAN), 'a short swipe back springs back and stays')
    drag(pg, 60, y, 300, y + 4, steps=12, ms=16); quiet(pg)
    ok(pg.evaluate(WHERE) == 'songs|lyr' and pg.evaluate(CLEAN), 'past the threshold it goes back to the song page')

    # a take row's own swipe isn't a swipe back
    pg.click('[data-a=tkOpenAll]'); quiet(pg)
    r = pg.locator('#app .tkr[data-tk=k3] .pk-swipe-front').bounding_box()
    ok(pg.get_attribute('#app .tkr[data-tk=k3]', 'data-own-gesture') is not None, 'take rows own their gesture')
    drag(pg, r['x'] + r['width'] - 30, r['y'] + 20, r['x'] + r['width'] - 160, r['y'] + 22, steps=8, ms=16); quiet(pg)
    ok(pg.evaluate(WHERE) == 'songs|sgtakes' and pg.evaluate("document.querySelector('#app .tkr[data-tk=k3]').classList.contains('pk-show')"),
       'a swipe left on a take shows its actions and stays on the page')
    drag(pg, r['x'] + 30, r['y'] + 20, r['x'] + 260, r['y'] + 22, steps=8, ms=16); quiet(pg)
    ok(pg.evaluate(WHERE) == 'songs|sgtakes', 'a swipe right that starts on a take isn’t a swipe back')

    # hold opens the take menu
    pg.evaluate("rerender()"); quiet(pg)
    r = pg.locator('#app .tkr[data-tk=k0] .pk-hold').bounding_box()
    pg.mouse.move(r['x'] + 60, r['y'] + 20); pg.mouse.down(); held(pg); let_go(pg)
    ok(pg.evaluate("U.sheet") == 'sgTakeMenu' and pg.evaluate("U.sd.t") == 'k0', 'holding a take opens its menu (VS-055)')
    pg.evaluate("closeSheet()"); quiet(pg)
    ok(pg.evaluate(WHERE) == 'songs|sgtakes', 'closing it leaves the page')

    # Q78 a take's row pushes its own page (VS-117), in the song's colour; its round button plays it where it is
    pg.click('#app .tkr[data-tk=k2] .tkplay'); pg.wait_for_function("playingId==='k2'&&!!player&&!player.paused", timeout=5000)
    ok(pg.evaluate(WHERE) == 'songs|sgtakes' and pg.get_attribute('#app .tkr[data-tk=k2] .tkplay', 'aria-label').startswith('Pause'),
       'Q78: a take’s round button plays it on the list')
    pg.evaluate("stopPlayback()"); quiet(pg)
    pg.click('#app .tkr[data-tk=k2] .tkhead'); pg.wait_for_timeout(320)
    p = pg.evaluate(PUSH)
    ok(p and not p['ghost'] and 1 < p['page'] < 389, f'Q78: tapping the take pushes its page ({p})')
    quiet(pg)
    ok(pg.evaluate(WHERE) == 'songs|sgtake' and pg.evaluate(CLEAN) and pg.get_attribute('#app', 'data-screen') == 'VS-117'
       and pg.inner_text('#barT').strip() == 'Take' and pg.evaluate("playingId") is None, 'and lands on VS-117 · Take, not playing')
    ok(pg.evaluate("getComputedStyle(document.querySelector('.tkpage')).backgroundColor===getComputedStyle(document.querySelector('#app')).getPropertyValue('--c').trim()"
                   "||[...document.body.classList].some(c=>c==='c-'+songCol(U.songId).slice(2))"), 'in the song’s colour')
    ok(pg.locator('#app [data-a=tkStar], #app [data-a=takeNote], #app [data-a=shareTake]').count() >= 3 and pg.locator('#app #tkCIn').count() == 1,
       'with Star, How it went, Share and its comments')
    ok(pg.locator('#app .tklist .tkr').get_attribute('data-tk') == 'k1', 'and the take before it from the same section, to compare with')
    pg.click('#barR [data-a=tkMenu]'); quiet(pg)
    ok(pg.evaluate("[U.sheet,U.sd.t].join()") == 'sgTakeMenu,k2', 'its ⋯ opens the same menu (VS-055)')
    pg.evaluate("closeSheet()"); quiet(pg)
    pg.click('#barL [data-a=tkBack]'); quiet(pg)
    ok(pg.evaluate(WHERE) == 'songs|sgtakes' and pg.evaluate(CLEAN), 'Back returns to the list')
    pg.click('#app .tkr[data-tk=k2] .tkhead'); quiet(pg)
    y = pg.evaluate("(()=>{const r=document.querySelector('#app .tkabout').getBoundingClientRect();return r.top+r.height/2})()")
    drag(pg, 60, y, 300, y + 4, steps=12, ms=16); quiet(pg)
    ok(pg.evaluate(WHERE) == 'songs|sgtakes' and pg.evaluate(CLEAN), 'and so does a swipe back')
    pg.context.close()


def listen(b, t):
    """A section take stays on the lyrics with a Listen toast; Listen pushes the page with it open; Record again records."""
    ok = t.ok
    pg = t.page(b, touch=True, data=with_song_practice(), ctx_args={'permissions': ['microphone']})
    sid = lyric_song(pg)
    o = pg.evaluate("id=>songById(id).order.map(x=>x.o)", sid)
    pg.evaluate(SONG, sid); pg.wait_for_timeout(300)
    sec = f'.sgsec[data-o="{o[0]}"]'
    pg.click(sec + ' .sglab'); pg.wait_for_timeout(150)
    pg.click('[data-a=sgRec]'); pg.wait_for_function("!!rec", timeout=5000); pg.wait_for_timeout(1500)
    pg.click('[data-a=sgStop]')
    pg.wait_for_function("!rec&&TAKES.length===1&&!!document.querySelector('.pk-toast-undo')", timeout=5000); pg.wait_for_timeout(200)
    ok(pg.evaluate(WHERE) == 'songs|lyr' and pg.evaluate("U.sheet") is None, 'after a section take you stay on the lyrics')
    txt = pg.inner_text('.pk-toast')
    ok('Take 1 saved · Verse 1' in txt and pg.inner_text('.pk-toast .pk-toast-undo').strip() == 'Listen', f'a toast says it was saved, with Listen ({txt!r})')
    tid = pg.evaluate("TAKES[0].id")
    pg.click('.pk-toast .pk-toast-undo'); pg.wait_for_function("U.view==='sgtake'", timeout=3000); pg.wait_for_timeout(400)
    ok(pg.evaluate("U.tkp.o") == o[0] and pg.evaluate("TAKE.state().open") == tid and pg.locator('#app #tkWave').count() == 1,
       'Listen opens that take’s page')
    pg.click('#dock .tkagain'); pg.wait_for_function("!!rec", timeout=5000)
    ok(pg.evaluate(WHERE) == 'songs|lyr' and pg.evaluate("rec.o") == o[0] and pg.evaluate("U.sSec") == o[0],
       'Record again goes back to the lyrics and records that section')
    pg.wait_for_timeout(1200)
    pg.click('[data-a=sgStop]'); pg.wait_for_function("!rec&&TAKES.length===2", timeout=5000)
    ok(pg.evaluate("TAKES.filter(t=>t.o===%r).length" % o[0]) == 2, 'and the new take is saved to it')

    # the Search door: the page on All takes, that take open, no push from Search
    pg.evaluate("go(()=>{U.tab='find';U.view=null})"); pg.wait_for_timeout(200)
    pg.evaluate("id=>TAKE.openAt(id,null,'find')", tid); pg.wait_for_timeout(400)
    ok(pg.evaluate(WHERE) == 'songs|sgtake' and pg.evaluate("TAKE.state().open") == tid, 'Search opens the take’s page')
    pg.click('#barL [data-a=tkBack]'); pg.wait_for_timeout(300)
    ok(pg.evaluate(WHERE) == 'songs|sgtakes' and pg.evaluate("TAKE.state().tab") == 'all', 'Back goes to all the song’s takes')
    pg.click('#barL [data-a=tkBack]'); pg.wait_for_timeout(300)
    ok(pg.evaluate(WHERE) == 'songs|lyr', 'and Back again to the song page')
    pg.context.close()


def ipad(b, t):
    """iPad keeps the zoom from the Takes button."""
    ok = t.ok
    pg = t.page(b, 820, 1180, data=with_song_practice(), init=ON)
    sid, o = setup(pg); quiet(pg)
    pg.click('#app [data-a=tkOpenAll]'); pg.wait_for_timeout(60)
    ok(pg.locator('.zm.push').count() == 0, 'iPad: the Takes button zooms, no push')
    quiet(pg)
    ok(pg.evaluate("U.view") == 'sgtakes' and pg.evaluate(CLEAN), 'and lands on the Takes page')
    pg.context.close()


def typing(b, t):
    """Q85: what's typed about a take is kept when it ends, when the app is hidden, and when Delete take is cancelled."""
    ok = t.ok
    pg = t.page(b, touch=True, data=with_song_practice())
    sid, o = setup(pg)
    note = "id=>allTakes().then(a=>{const n=(a.find(x=>x.id===id)||{}).note;return n?[n.w,n.t]:null})"
    saved = "(([id,w,x])=>allTakes().then(a=>{const n=(a.find(t=>t.id===id)||{}).note;return !!n&&n.t===x&&n.w.join()===w}))"

    def one(k):
        pg.evaluate("([s,k])=>TAKE.open(s,null,k)", [sid, k]); until(pg, "!!document.getElementById('tkPP')")

    def end_it():
        pg.evaluate("player.onended()")
        return pg.evaluate("[player===null,document.activeElement.id]")

    # a comment, then a name, with the take ending in the middle of a word
    one('k3'); pg.click('#tkPP'); until(pg, "takePlaying('k3')")
    pg.click('#tkCIn'); pg.keyboard.type('breathe be')
    ok(end_it() == [True, 'tkCIn'], 'the take ending leaves the comment’s field alone')
    pg.keyboard.type('fore')
    ok(pg.input_value('#tkCIn') == 'breathe before' and pg.get_attribute('#tkPP', 'aria-label').startswith('Play'),
       'typing carries on, and the play button is back to Play')
    pg.click('#tkPP'); until(pg, "takePlaying('k3')")
    pg.click('#app [data-a=tkRename]'); pg.keyboard.type('Best one ye')
    ok(end_it() == [True, 'tkNameIn'], 'nor the name’s')
    pg.keyboard.type('t'); pg.evaluate("rerender()")
    ok(pg.input_value('#tkNameIn') == 'Best one yet', 'and a redraw keeps the name typed so far')
    pg.evaluate(HIDE, True)
    ok(pg.evaluate("TAKE.state().renaming") == 'k3' and pg.locator('#tkNameIn').count() == 1, 'leaving the app doesn’t close the field')
    pg.reload(); ready(pg)
    ok(pg.evaluate("TAKE.nameOf('k3')") == 'Best one yet', 'a name typed just before leaving is there after a reload')

    # its note: a word chip and words, saved while typing, when hidden, and over Delete take
    def sheet(k):
        pg.evaluate("k=>{U.sheet='takeNote';U.sd={k};U.noteOpen='tnText';rerender()}", k)
        until(pg, "!!document.querySelector('#layer [data-a=wTog]')")
        if not pg.locator('#tnText').count(): pg.click('#layer [data-a=noteOpen]')
        until(pg, "!!document.getElementById('tnText')")

    one('k2'); sheet('k2')
    w = pg.get_attribute('#layer [data-a=wTog] >> nth=0', 'data-v'); pg.click('#layer [data-a=wTog] >> nth=0')
    pg.fill('#tnText', 'Kept the jaw loose ')
    ok(until(pg, saved + f"(['k2',{w!r},'Kept the jaw loose'])"), 'a note is saved a moment after typing, with its words')
    ok(pg.input_value('#tnText') == 'Kept the jaw loose ', 'and the field keeps the space just typed')
    pg.evaluate("v=>{const e=document.getElementById('tnText');e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}));(%s)(true)}" % HIDE, 'Best yet')
    pg.wait_for_timeout(100); pg.reload(); ready(pg)
    ok(pg.evaluate("TAKES.find(x=>x.id==='k2').note.t") == 'Best yet', 'typed just before leaving, it’s there after a reload')
    one('k2'); sheet('k2'); pg.fill('#tnText', 'Second thoughts')
    pg.click('#layer [data-a=sheet][data-v=delTake]')
    until(pg, "[...document.querySelectorAll('#layer .pk-alert button')].some(b=>/Cancel/.test(b.textContent))")
    pg.evaluate("[...document.querySelectorAll('#layer .pk-alert button')].find(b=>/Cancel/.test(b.textContent)).click()")
    pg.wait_for_timeout(100); pg.reload(); ready(pg)
    ok(pg.evaluate("TAKES.find(x=>x.id==='k2').note.t") == 'Second thoughts', 'and Delete take, then Cancel, keeps it')
    # a deleted take stays deleted
    one('k1'); sheet('k1'); pg.fill('#tnText', 'Not this one')
    pg.evaluate("TAKE.del('k1')"); pg.wait_for_timeout(900)
    ok(pg.evaluate(note, 'k1') is None and pg.evaluate("allTakes().then(a=>a.some(x=>x.id==='k1'))") is False, 'a note still to be saved never brings a deleted take back')
    pg.context.close()


def run(b, t):
    typing(b, t)
    doors(b, t)
    listen(b, t)
    ipad(b, t)
