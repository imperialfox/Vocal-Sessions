"""Data version upgrades, backups from newer versions, storage protection and working offline."""
import json, os
from harness import sample, ready, fix, OUT, url, APP_PATH, offline, online

PERSIST = {'granted': "navigator.storage.persisted=async()=>false;navigator.storage.persist=async()=>true",
           'refused': "navigator.storage.persisted=async()=>false;navigator.storage.persist=async()=>false",
           'missing': "Object.defineProperty(navigator,'storage',{value:undefined})"}

PRE = "SAFE.get('vocalBeforeUpgrade')"


def run(b, t):
    ok = t.ok
    # data saved before 3.7 has no version number: it's upgraded, and a copy is kept first
    pg = t.page(b)
    S = pg.evaluate("SCHEMA")
    ok(pg.evaluate("D.schema") == S, f'older data is upgraded to data version {S}')
    saved = json.loads(pg.evaluate("localStorage.getItem('vocalTracker')"))
    ok(saved.get('schema') == S, 'the upgraded data is saved')
    # Q11: the copy is kept in IndexedDB (SAFE), not beside the data in localStorage
    pre = pg.evaluate(PRE)
    ok(pg.evaluate("localStorage.getItem('vocalBeforeUpgrade')") is None, 'the copy is no longer kept in localStorage (Q11)')
    ok(pre and pre['from'] == 0 and pre['to'] == S and 'schema' not in pre['data'] and [x['id'] for x in pre['data']['sessions']] == [x['id'] for x in sample()['sessions']],
       'a copy of the data as it was is kept before upgrading')
    ok(pre and saved['sessions'] == pre['data']['sessions'] and saved['months'] == pre['data']['months'] and {k: v for k, v in saved.items() if k not in ('schema', 'songs')} == {k: v for k, v in pre['data'].items() if k != 'songs'},
       'upgrading changes nothing else')
    # step 2 (3.8): songs get an artist, a pin and the date they were added, and keep everything they had
    ok(len(saved['songs']) == len(pre['data']['songs']) and all(
        {k: v for k, v in x.items() if k not in ('artist', 'pinned', 'added')} == y and x['artist'] == '' and x['pinned'] is False and x['added'] > 0
        for x, y in zip(saved['songs'], pre['data']['songs'])), 'step 2: songs keep their id and name, and gain an artist, a pin and a date added')
    pg.context.close()
    from harness import with_song_practice
    d = with_song_practice(); first = d['songSessions'][0]['date']
    pg = t.page(b, data=d)
    import datetime as _dt
    added = pg.evaluate("D.songs[0].added")
    ok(abs(added - _dt.datetime.fromisoformat(first.replace('Z', '+00:00')).timestamp() * 1000) < 1000, 'step 2: a song is dated by its first song practice')
    ok(pg.evaluate("D.schema") == S, 'and the data reaches the current version')
    # once upgraded, reopening doesn't upgrade again
    pg.evaluate("SAFE.del('vocalBeforeUpgrade')"); pg.reload(); ready(pg)
    ok(pg.evaluate(PRE) is None, 'reopening up-to-date data makes no new copy')
    # the copy is removed after 30 days
    pg.evaluate("SAFE.put('vocalBeforeUpgrade',{from:0,to:1,at:Date.now()-31*864e5,data:{}})"); pg.reload(); ready(pg)
    ok(pg.evaluate(PRE) is None, 'the copy is removed after 30 days')
    # Q11: a copy left in localStorage by 3.28 moves into IndexedDB once, and is cleared from localStorage
    pg.evaluate("localStorage.setItem('vocalBeforeUpgrade',JSON.stringify({from:3,to:4,at:Date.now()-2*864e5,data:{sessions:[{id:'old'}]}}))"); pg.reload(); ready(pg)
    moved = pg.evaluate(PRE)
    ok(moved and moved['from'] == 3 and moved['data']['sessions'][0]['id'] == 'old' and pg.evaluate("localStorage.getItem('vocalBeforeUpgrade')") is None,
       'an older copy in localStorage moves to IndexedDB, then is cleared (Q11)')
    ok(pg.evaluate("SET.sizes().find(x=>x.k==='app').b") >= len(json.dumps(moved['data'])) - 5, 'Storage counts the kept copy with Sessions and songs (Q11)')
    pg.evaluate("localStorage.setItem('vocalBeforeUpgrade',JSON.stringify({from:3,to:4,at:Date.now()-40*864e5,data:{sessions:[{id:'older'}]}}))"); pg.reload(); ready(pg)
    ok(pg.evaluate("localStorage.getItem('vocalBeforeUpgrade')") is None and pg.evaluate(PRE)['data']['sessions'][0]['id'] == 'old',
       'an expired one in localStorage is just cleared, and never replaces a newer copy (Q11)')
    pg.context.close()

    # an empty app needs no copy
    pg = t.page(b, data=None)
    ok(pg.evaluate("D.schema") == S and pg.evaluate(PRE) is None, 'a new, empty app starts on the current data version')
    # a backup from a newer version says so
    src = json.load(open(fix('backup-3.6.json'), encoding='utf-8'))
    src['data']['schema'] = S + 1; src['appVersion'] = '9.9'; del src['checkCode']
    p = os.path.join(OUT, 'from-the-future.json'); json.dump(src, open(p, 'w', encoding='utf-8'))
    pg.evaluate("U.tab='settings';U.view='set';U.setPg='backup';render()")
    with pg.expect_file_chooser() as fc: pg.click('[data-a=importPick]')
    fc.value.set_files(p); pg.wait_for_function("U.sheet==='bkReport'", timeout=8000)
    ok('Made by a newer version' in pg.inner_text('.sheet') and '9.9' in pg.inner_text('.sheet'), 'a backup from a newer version warns before restoring')
    t.shot(pg, 'newer-backup')
    pg.context.close()

    # storage protection
    for case, init in PERSIST.items():
        pg = t.page(b, init=init); pg.evaluate("U.tab='settings';U.view='set';U.setPg='storage';render()"); pg.wait_for_timeout(300)
        row = pg.locator('[data-v=persist]').inner_text()
        want = {'granted': 'On', 'refused': 'Off', 'missing': 'Not available'}[case]
        ok(want in [x.strip() for x in row.split('\n')], f'Storage protection shows "{want}" when the browser {case} it')
        pg.click('[data-v=persist]'); pg.wait_for_timeout(400); t.shot(pg, 'persist-' + case)
        ok(pg.locator('[data-a=persistAsk]').count() == (1 if case == 'refused' else 0), f'Ask again {"is" if case == "refused" else "isn’t"} offered when {case}')
        pg.context.close()

    # offline: the app, and the changelog, open with no connection
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, timezone_id='Europe/London')
    pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(url(APP_PATH)); ready(pg)
    pg.evaluate("navigator.serviceWorker.ready"); pg.reload(); ready(pg)
    ok(pg.evaluate("!!navigator.serviceWorker.controller"), 'the offline helper is running')
    pg.evaluate("U.tab='settings';render()"); pg.click('.row[data-a=openLog]'); pg.wait_for_function("LOG_STATE==='ready'", timeout=8000)
    offline(APP_PATH)
    pg.reload(); ready(pg)
    ok(pg.locator('[data-a=tab]').count() > 0, 'with no connection, the app still opens')
    pg.evaluate("U.tab='settings';render()"); pg.click('.row[data-a=openLog]'); pg.wait_for_function("LOG_STATE!=='loading'", timeout=8000); pg.wait_for_timeout(300)
    ok(pg.locator('.tl-item').count() > 5, 'and the Changelog opens from the saved copy')
    online(APP_PATH)
    for e in errs: t.errors.append('offline: ' + e)
    ctx.close()

    # an update that can't fully download never replaces the working offline copy
    import shutil, re as _re
    from harness import ROOT
    site = os.path.join(OUT, 'update-site'); shutil.rmtree(site, ignore_errors=True)
    os.makedirs(site)
    for f in ['index.html', 'sw.js', 'CHANGELOG.md', 'icon.png']: shutil.copy(os.path.join(ROOT, f), os.path.join(site, f))
    for d in ['js', 'css', 'splash']: shutil.copytree(os.path.join(ROOT, d), os.path.join(site, d))
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, timezone_id='Europe/London'); pg = ctx.new_page()
    pg.goto(url(os.path.join(site, 'index.html'))); ready(pg); pg.evaluate("navigator.serviceWorker.ready"); pg.reload(); ready(pg)
    pg.wait_for_function("caches.open('vocal-sessions-v4').then(c=>c.match('./')).then(r=>!!r)", timeout=10000)
    v_old = pg.evaluate("APP_VERSION")
    html = open(os.path.join(site, 'index.html'), encoding='utf-8').read()
    broken = _re.sub(r'\?v=[\d.]+"', '?v=99.0"', html).replace("const APP_VERSION='" + v_old, "const APP_VERSION='99.0").replace('js/boot.js?v=99.0', 'js/not-there.js?v=99.0')
    open(os.path.join(site, 'index.html'), 'w', encoding='utf-8').write(broken)
    pg.reload(); ready(pg)  # the new page arrives, but one of its files is missing
    ok(pg.evaluate("APP_VERSION") == v_old and pg.locator('[data-a=tab]').count() > 0, 'Q84: an update with a missing file isn’t shown: the saved version opens')
    ok(pg.evaluate("fetch(location.href,{cache:'reload'}).then(r=>r.text()).then(t=>t.includes(\"APP_VERSION='" + v_old + "'\"))"), 'Q84: nor does pull to refresh hear of it')
    ok(pg.evaluate("caches.open('vocal-sessions-v4').then(c=>c.match('./')).then(r=>r.text()).then(t=>t.includes(\"APP_VERSION='" + v_old + "'\"))"),
       'an update with a missing file is not saved for offline use')
    site_page = os.path.join(site, 'index.html')
    offline(site_page); pg.reload(); ready(pg)
    ok(pg.evaluate("APP_VERSION") == v_old and pg.locator('[data-a=tab]').count() > 0, f'offline, the complete {v_old} still opens')
    online(site_page)
    open(os.path.join(site, 'index.html'), 'w', encoding='utf-8').write(html.replace("const APP_VERSION='" + v_old, "const APP_VERSION='99.1").replace('?v=' + v_old + '"', '?v=99.1"'))
    # Q84: pull to refresh waits for the files, then says there's a new version, so its reload opens the whole of it
    ok(pg.evaluate("fetch(location.href,{cache:'reload'}).then(r=>r.text()).then(t=>t.includes(\"APP_VERSION='99.1'\"))"), 'Q84: pull to refresh finds a complete update once its files are here')
    ok(pg.evaluate("caches.open('vocal-sessions-v4').then(c=>c.keys()).then(k=>k.filter(r=>r.url.includes('?v=" + v_old + "')).length)") > 40, 'Q84: and the version still open keeps its files')
    pg.reload(); ready(pg); pg.wait_for_timeout(1500)
    ok(pg.evaluate("APP_VERSION") == '99.1', 'Q84: the next launch is the new version')
    ok(pg.evaluate("caches.open('vocal-sessions-v4').then(c=>c.match('./')).then(r=>r.text()).then(t=>t.includes(\"APP_VERSION='99.1'\"))"),
       'a complete update is saved for offline use')
    offline(site_page); pg.reload(); ready(pg)
    ok(pg.evaluate("APP_VERSION") == '99.1' and pg.locator('[data-a=tab]').count() > 0, 'and opens offline')
    ok(pg.evaluate("caches.open('vocal-sessions-v4').then(c=>c.keys()).then(k=>k.filter(r=>/\\/js\\//.test(r.url)&&!r.url.includes('v=99.1')).length)") == 0,
       'files from older versions are cleared from the offline copy')
    online(site_page)
    # Q84: another page of the site (the reference page) is shown as it is, and never saved as the app
    os.makedirs(os.path.join(site, 'reference')); open(os.path.join(site, 'reference', 'index.html'), 'w').write('<p>reference</p>')
    ok('reference' in pg.evaluate("fetch('reference/index.html').then(r=>r.text())") and pg.evaluate("caches.open('vocal-sessions-v4').then(c=>c.match('./')).then(r=>r.text()).then(t=>t.includes('APP_VERSION'))"),
       'Q84: the reference page isn’t saved in place of the app')
    ctx.close()
