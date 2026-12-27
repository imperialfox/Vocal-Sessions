"""Q76 Theme: Classic (the 3.x app kept whole in classic/) and the new look, on the same saved data.

Classic's files against their checksums, which look opens (nothing of the other drawn or run), switching both ways, data
both ways (recordings, tracks and scores included), each look offline after a switch, a reload and an update, the
helpers keeping to their own saved copies, no switch while recording or with no signal, the choice staying out of
backups, and no on-device database's version going up while Classic exists.

    python tests/test_theme.py --checksums    write tests/classic.json again, after an agreed fix to Classic
"""
import os, re, sys, json, glob, base64, shutil, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness
from harness import ROOT, OUT, UA_IPHONE, url, ready, until, offline, online, sample, seed_script, ADD_TAKE
from test_track import tones

CLASSIC = os.path.join(ROOT, 'classic')
SOUND = os.path.join(OUT, 'theme-tones.wav')
SUMS = os.path.join(ROOT, 'tests', 'classic.json')
# the only files that differ from 3.86's own, and why
EDITED = {'index.html': 'the launch pictures’ addresses (they stay in the main splash/)', 'sw.js': 'its own saved copy',
          'js/boot.js': 'registers the main page’s offline helper too', 'js/settings.js': 'the Theme rows'}


def sums():
    out = {}
    for d, _, fs in os.walk(CLASSIC):
        for f in fs:
            p = os.path.join(d, f)
            out[os.path.relpath(p, CLASSIC).replace(os.sep, '/')] = hashlib.sha256(open(p, 'rb').read()).hexdigest()
    return dict(sorted(out.items()))


def databases(folder):
    """Every on-device database the code opens: {name: version}."""
    out = {}
    for p in glob.glob(os.path.join(folder, 'js', '*.js')):
        for n, v in re.findall(r"IDB\.define\('([^']+)', (\d+)", open(p, encoding='utf-8').read()): out[n] = int(v)
    return out


def the_site(name):
    """A copy of the whole app, served as GitHub Pages serves it (the new look is the default since 4.0)."""
    site = os.path.join(OUT, name); shutil.rmtree(site, ignore_errors=True); os.makedirs(site)
    for f in ('index.html', 'sw.js', 'CHANGELOG.md', 'icon.png'): shutil.copy(os.path.join(ROOT, f), site)
    for d in ('js', 'css', 'splash', 'audio', 'classic'): shutil.copytree(os.path.join(ROOT, d), os.path.join(site, d))
    return os.path.join(site, 'index.html')


THEME = "JSON.parse(localStorage.getItem('vocalLook')||'{}').theme"
APPEAR = "go(()=>{U.tab='settings';U.view='set';U.setPg='appear'})"
ROW = '#app [data-a=setTheme][data-v={}]'
SAVED = "caches.open('{}').then(c=>c.match('{}')).then(r=>!!r)"
MAIN, OLD = 'vocal-sessions-v4', 'vocal-classic-v1'
NEW_LOOK = "!location.pathname.includes('/classic/')"
# every take, with its sound
TAKES = """(async()=>{const l=await allTakes();return JSON.stringify(await Promise.all(l.map(async t=>[t.id,t.songId,t.len,t.note,
  Array.from(new Uint8Array(await t.blob.arrayBuffer())).reduce((a,x)=>(a*31+x)>>>0,7)])))})()"""


def soon(pg, js, secs=20):
    """until() for a promise: wait_for_function takes a promise itself as true, so this asks for its answer instead."""
    for _ in range(secs * 5):
        if pg.evaluate(js): return True
        pg.wait_for_timeout(200)
    return False


def switch(pg, to):
    """Settings › Appearance › Theme, by its real rows; waits for the other look to open."""
    pg.evaluate(APPEAR); pg.wait_for_selector(ROW.format(to))
    with pg.expect_navigation(): pg.click(ROW.format(to))
    ready(pg)


def run(b, t):
    ok = t.ok
    # ----- Classic is unchanged
    want, got = json.load(open(SUMS, encoding='utf-8')), sums()
    diff = sorted(k for k in set(want) | set(got) if want.get(k) != got.get(k))
    ok(not diff and len(got) > 60, f'Classic’s {len(got)} files are exactly as kept ({diff[:5]})')
    src = open(os.path.join(CLASSIC, 'index.html'), encoding='utf-8').read()
    miss = [f for f in re.findall(r'(?:src|href)="([^":?]+)', src) if f != 'data' and not os.path.exists(os.path.join(CLASSIC, f))]
    ok(not miss, f'and every file its page lists is there ({miss[:5]})')

    # ----- data rules while Classic exists
    new, old = databases(ROOT), databases(CLASSIC)
    ok(len(old) >= 5 and all(new.get(k) == v for k, v in old.items()), f'no on-device database’s version has gone up, so Classic can open them all ({new})')
    schema = lambda d: re.search(r'\bSCHEMA = (\d+)', ''.join(open(p, encoding='utf-8').read() for p in glob.glob(os.path.join(d, 'js', '*.js')))).group(1)
    ok(schema(ROOT) == schema(CLASSIC), 'and saved data keeps its meaning (SCHEMA)')

    page = the_site('theme-site'); home = url(page).replace('index.html', '')
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, user_agent=UA_IPHONE, timezone_id='Europe/London', locale='en-GB')
    ctx.add_init_script("try{localStorage.setItem('vocalMotion','0')}catch(e){}")
    pg = ctx.new_page(); seen = []; pg.set_default_timeout(15000)
    pg.on('pageerror', lambda e: t.errors.append('theme: ' + str(e).splitlines()[0]))
    pg.on('request', lambda r: seen.append(r.url.replace(home, '/')) if r.is_navigation_request() else None)
    pg.add_init_script(seed_script(sample()))
    # what each page got as far as: its scripts running, and anything of it shown
    pg.add_init_script("""(()=>{const k='__ran',on=location.pathname;const put=x=>{const l=JSON.parse(sessionStorage.getItem(k)||'[]');l.push(on+' '+x);sessionStorage.setItem(k,JSON.stringify(l))};
      addEventListener('DOMContentLoaded',()=>{put(typeof APP_VERSION==='undefined'?'no app':'app');put(document.getElementById('splash')?'launch screen':'nothing drawn')})})()""")

    # ----- opening
    pg.goto(home); ready(pg)
    ok(seen == ['/'] and pg.evaluate(NEW_LOOK) and pg.evaluate(THEME) is None, f'with nothing picked, the new look opens ({seen})')
    pg.evaluate(APPEAR); pg.wait_for_selector(ROW.format('new'))
    ok(pg.locator('#app [data-a=setTheme]').all_inner_texts() == ['New look', 'Classic'], 'its Theme rows are New look and Classic')
    switch(pg, 'classic'); seen.clear(); pg.evaluate("sessionStorage.removeItem('__ran')")
    pg.goto(home); pg.wait_for_url('**/classic/'); ready(pg)
    ran = pg.evaluate("JSON.parse(sessionStorage.getItem('__ran'))")
    ok(seen == ['/', '/classic/'] and pg.evaluate('APP_VERSION') == '3.86' and pg.evaluate(THEME) == 'classic', f'with Classic picked, Classic opens ({seen})')
    ok('/ app' not in ran and '/ launch screen' not in ran and ran[-2:] == ['/classic/ app', '/classic/ launch screen'], f'and nothing of the new look runs or is drawn first ({ran})')
    pg.evaluate("navigator.serviceWorker.ready")
    ok(soon(pg, SAVED.format(OLD, '/classic/')) and soon(pg, SAVED.format(MAIN, '/')), 'from Classic, both looks are saved for offline')

    # ----- the rows
    pg.evaluate(APPEAR); pg.wait_for_selector(ROW.format('new'))
    ok(pg.locator('#app [data-a=setTheme]').all_inner_texts() == ['New look (in progress)', 'Classic'] and pg.locator('#app .hdr').first.inner_text().lower() == 'theme', 'Appearance opens with Theme: New look (in progress) and Classic')
    ok(pg.locator('#app [data-a=setTheme][aria-checked=true]').get_attribute('data-v') == 'classic' and pg.locator(ROW.format('classic') + ' svg').count() == 1, 'in Classic, Classic is ticked')
    t.shot(pg, 'classic')
    pg.click(ROW.format('classic'))
    ok(pg.evaluate(THEME) == 'classic' and '/classic/' in pg.url, 'tapping the ticked one keeps it as your own pick, with no reload')

    # ----- not while recording, nor with a take waiting to be saved
    for js, off, words in (('recBusy=true', 'recBusy=false', 'recording has finished'), ("UNSAVED.push({t:{id:'x'}})", 'UNSAVED.length=0', 'waiting has been saved')):
        pg.evaluate(f'(()=>{{{js};rerender()}})()'); pg.click(ROW.format('new'), force=True); pg.wait_for_timeout(300)
        ok('/classic/' in pg.url and pg.evaluate(THEME) == 'classic' and pg.locator('#app [data-a=setTheme][aria-disabled=true]').count() == 2 and words in pg.inner_text('#app'), f'Theme can’t be switched while it would lose something, and says why ({words})')
        pg.evaluate(f'(()=>{{{off};rerender()}})()')

    # ----- data both ways
    pg.evaluate("SET.setGrad(false)"); pg.evaluate(ADD_TAKE, 'fromClassic')
    pg.evaluate("(()=>{D.songs.push({id:'g_c',name:'Made in Classic'});save()})()")
    was = pg.evaluate(TAKES)
    seen.clear(); switch(pg, 'new')
    ok(seen == ['/'] and pg.evaluate(NEW_LOOK) and pg.evaluate(THEME) == 'new', f'New look opens the new look ({seen})')
    ok(pg.evaluate("JSON.parse(localStorage.getItem('vocalLook')).grad") is False, 'the other look settings are shared and kept')
    pg.wait_for_function('TAKES_READ')
    ok(pg.evaluate(TAKES) == was and pg.evaluate("D.songs.some(s=>s.id==='g_c')&&D.sessions.length") == 3, 'a song and a recording made in Classic are there, sound and all')
    # a mark on timed lyrics, a session in progress, a take, a track and its waveform, and a score, all made in the new look
    pg.evaluate("""(async()=>{const s=D.songs.find(x=>x.id==='g_c');s.ext={...s.ext,later:[1,2,3]};s.name='Renamed in the new look';
      D.sessions.push({...D.sessions[0],id:'s_new'});save();X={start:Date.now()-6e4,f:{slides:2}};normX();saveDraft();
      })()""")
    tones(SOUND, 3); pg.evaluate("TRACK.expect('g_c')"); pg.set_input_files('#trackIn', SOUND)
    ok(until(pg, "TRACK.has('g_c')&&!TRACK.busy()", 15000), 'a track is added in the new look')
    pdf = base64.b64encode(open(harness.fix('melody/paper-lanterns.pdf'), 'rb').read()).decode()
    pg.evaluate("async a=>{await MELODY.start(new File([Uint8Array.from(atob(a),c=>c.charCodeAt(0))],'p.pdf',{type:'application/pdf'}),{id:'g_c'},null,false)}", pdf)
    until(pg, "['melRead','melTitle'].includes(U.sheet)", 20000)
    if pg.evaluate("U.sheet") == 'melTitle': pg.evaluate("SG_ACT.melTitleHere()"); until(pg, "U.sheet==='melRead'", 20000)
    pg.evaluate("SG_ACT.melSave()"); ok(until(pg, "MELODY.has('g_c')", 8000), 'and sheet music')
    pg.evaluate("U.sheet=null;U.sd={};rerender()"); score = pg.evaluate("JSON.stringify(MELODY.get('g_c'))")
    pg.evaluate(ADD_TAKE, 'fromNew'); was = pg.evaluate(TAKES)
    # Q78 the new look's own sort order, and a take named and commented on its own page
    pg.evaluate("SG_ACT.sgSetSort(null,'artist');D.songs.find(s=>s.id==='g_c').takeNotes={fromNew:{name:'Keeper',comments:[{t:1,text:'Open here'}]}};save()")
    pg.evaluate(APPEAR); pg.wait_for_selector(ROW.format('new'))
    ok(pg.locator('#app [data-a=setTheme][aria-checked=true]').get_attribute('data-v') == 'new', 'in the new look, New look is ticked')
    t.shot(pg, 'new')
    seen.clear(); switch(pg, 'classic')
    ok(seen == ['/classic/'] and pg.evaluate(THEME) == 'classic', 'Classic opens Classic')
    pg.wait_for_function('TAKES_READ')
    ok(pg.evaluate(TAKES) == was and json.loads(was)[0][4] and len(json.loads(was)) == 2, 'both recordings open in Classic, sound and all')
    got = pg.evaluate("(()=>{const s=D.songs.find(x=>x.id==='g_c');return [s.name,s.ext&&s.ext.later,D.sessions.some(x=>x.id==='s_new'),!!(X&&X.start)]})()")
    ok(got == ['Renamed in the new look', [1, 2, 3], True, True], f'and the song, a field Classic doesn’t know, the session and the one in progress ({got})')
    got = pg.evaluate("JSON.stringify((D.songs.find(s=>s.id==='g_c').takeNotes||{}).fromNew||null)"); ok(got == '{"name":"Keeper","comments":[{"t":1,"text":"Open here"}]}', f'and a take’s name and comments ({got})')
    pg.evaluate("go(()=>{U.tab='songs';U.view=null})"); pg.wait_for_timeout(200)
    ok(pg.locator('#app .rowc').count() + pg.locator('#app .covtile').count() == pg.evaluate("D.songs.length"), 'By artist, which Classic doesn’t have, still lists every song there (Q78)')
    ok(until(pg, "MELODY.loaded()&&TRACK.has('g_c')") and pg.evaluate("JSON.stringify(MELODY.get('g_c'))") == score, 'and its track and sheet music')
    pg.evaluate("save()"); ok(pg.evaluate("JSON.parse(localStorage.getItem('vocalTracker')).songs.find(x=>x.id==='g_c').ext.later.length") == 3, 'Classic saves without dropping it')
    ok(pg.evaluate("(()=>{const r=JSON.parse(localStorage.getItem('vocalTracker')).songs.find(x=>x.id==='g_c').ext.ribbon;return !!r&&r.key.startsWith('sheet:')&&r.notes.length>1})()"), 'nor the ribbon the new look drew from its sheet music (Q77)')

    # ----- never in a backup
    pg.evaluate("U.sheet=null;go(()=>{U.tab='settings';U.view='set';U.setPg='backup'})"); pg.evaluate("void prepareExport()")
    pg.wait_for_function('!!pendingExport', timeout=15000)
    txt = pg.evaluate("(pendingExport.blob||pendingExport.file||pendingExport).text()")
    ok(len(txt) > 1000 and '"theme"' not in txt and 'vocalLook' not in txt, 'the choice is never in a backup')
    pg.evaluate("closeSheet()")

    # ----- offline: each look after a switch and a reload
    offline(page)
    pg.goto(home); pg.wait_for_url('**/classic/'); ready(pg)
    ok(pg.locator('[data-a=tab]').count() > 0, 'with no connection, the Home Screen’s address opens Classic')
    pg.reload(); ready(pg); ok('/classic/' in pg.url and pg.locator('[data-a=tab]').count() > 0, 'and again after a reload')
    switch(pg, 'new'); ok(pg.evaluate(NEW_LOOK) and pg.locator('[data-a=tab]').count() > 0, 'switching works offline once both are saved')
    pg.goto(home); ready(pg); ok(pg.evaluate(NEW_LOOK), 'and the new look opens again offline')
    switch(pg, 'classic'); ok('/classic/' in pg.url, 'and back')
    online(page)

    # ----- the two helpers keep to their own copies
    pg.reload(); ready(pg)
    k = pg.evaluate("""(async()=>{const o={};for(const k of await caches.keys())o[k]=(await (await caches.open(k)).keys()).map(r=>new URL(r.url).pathname);return o})()""")
    ok(sorted(k) == [OLD, MAIN] and all(p.startswith('/classic/') for p in k[OLD]) and not any(p.startswith('/classic/') for p in k[MAIN]), f'each saved copy holds only its own look ({ {a: len(v) for a, v in k.items()} })')

    # ----- an update to the app, made while Classic is what opens: a new helper, an older copy to clear
    pg.evaluate("""(async()=>{const c=await caches.open('vocal-sessions-v3');await c.put('/audio/piano/C4.mp3',new Response('sound'));await c.put('/js/ui.js?v=3.85',new Response('old'));await (await caches.open('another-app')).put('/x',new Response('x'))})()""")
    site = os.path.dirname(page); v = re.search(r"APP_VERSION='([\d.]+)'", open(page, encoding='utf-8').read()).group(1)
    s = open(page, encoding='utf-8').read().replace(f"APP_VERSION='{v}'", "APP_VERSION='99.1'").replace(f'?v={v}"', '?v=99.1"'); open(page, 'w', encoding='utf-8').write(s)
    sw = os.path.join(site, 'sw.js'); open(sw, 'a').write('\n// an update\n')
    pg.goto(home); pg.wait_for_url('**/classic/'); ready(pg)
    pg.evaluate("navigator.serviceWorker.getRegistrations().then(l=>Promise.all(l.map(r=>r.update())))")
    ok(soon(pg, "caches.keys().then(k=>!k.includes('vocal-sessions-v3'))"), 'the updated helper clears its own older copy')
    k = sorted(pg.evaluate('caches.keys()')); ok(k == ['another-app', OLD, MAIN], f'and nobody else’s: Classic’s and another app’s stay ({k})')
    ok(pg.evaluate(f"caches.open('{MAIN}').then(c=>c.match('/audio/piano/C4.mp3')).then(r=>r?r.text():null)") == 'sound', 'the sounds already fetched move to the new copy')
    ok(soon(pg, f"caches.open('{MAIN}').then(c=>c.match('/')).then(r=>r.text()).then(x=>x.includes(\"APP_VERSION='99.1'\"))"), 'the update is saved for offline from Classic too')
    offline(page)
    pg.goto(home); pg.wait_for_url('**/classic/'); ready(pg); ok(pg.evaluate('APP_VERSION') == '3.86', 'after the update, Classic opens offline')
    switch(pg, 'new'); ok(pg.evaluate('APP_VERSION') == '99.1' and pg.locator('[data-a=tab]').count() > 0, 'and so does the updated new look')
    online(page); ctx.close()

    # ----- the other look was never opened here and there's no signal: no switch, rather than an error page
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, timezone_id='Europe/London', locale='en-GB', service_workers='block')
    ctx.add_init_script("try{localStorage.setItem('vocalMotion','0');if(!sessionStorage.a){sessionStorage.a=1;localStorage.setItem('vocalLook','{\"theme\":\"new\"}')}}catch(e){}")
    pg = ctx.new_page(); pg.goto(home + '?a=1#b'); ready(pg)
    ok(pg.evaluate(NEW_LOOK), 'a look picked by hand opens straight away')
    offline(page); pg.evaluate(APPEAR); pg.click(ROW.format('classic')); until(pg, "document.body.innerText.includes('needs a connection')")
    ok('needs a connection' in pg.inner_text('body') and pg.evaluate(NEW_LOOK) and pg.evaluate(THEME) == 'new', 'with no signal and Classic never saved here, it stays put and says so')
    online(page)
    for bad in ('{"theme":"purple"}', '[]', 'not json', 'null'):
        pg.evaluate("v=>localStorage.setItem('vocalLook',v)", bad); pg.goto('about:blank'); pg.goto(home + '?a=1#b'); ready(pg)
        ok(pg.evaluate(NEW_LOOK) and pg.url.endswith('/?a=1#b'), f'a damaged choice opens the new look ({bad})')
    pg.evaluate("localStorage.setItem('vocalLook','{\"theme\":\"classic\"}')"); pg.goto('about:blank'); pg.goto(home + '?a=1#b'); pg.wait_for_url('**/classic/?a=1#b'); ready(pg)
    ok(True, 'and Classic opens with the address’s ? and # carried over')

    # ----- the way back: DEFAULT in index.html, one line (MAINTAINING › Theme and Classic)
    s = open(page, encoding='utf-8').read(); ok(s.count("DEFAULT = 'new'") == 1, 'the default look is one line in index.html')
    open(page, 'w', encoding='utf-8').write(s.replace("DEFAULT = 'new'", "DEFAULT = 'classic'"))
    pg.evaluate("localStorage.removeItem('vocalLook')"); pg.goto(home); pg.wait_for_url('**/classic/'); ready(pg)
    ok(pg.evaluate(THEME) is None, 'changing it opens Classic for anyone who hasn’t picked')
    ctx.close()


if __name__ == '__main__' and '--checksums' in sys.argv:
    json.dump(sums(), open(SUMS, 'w', encoding='utf-8'), indent=1); print(f'wrote {SUMS}')
