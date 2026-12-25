"""Backups: export, check, restore, undo, and compatibility with backups from earlier versions.

The sample backups in tests/fixtures were made by the real 3.5 and 3.6 apps. Every future version must
restore them exactly, and a backup made now must still restore in 3.6 (tests/fixtures/app-3.6.html).
"""
import os, json, re
from harness import now, fix, ADD_TAKE, OUT, SEED, ready, UA_IPHONE, url

# Sessions store exercises by these names, so they must never change.
EXERCISE_IDS = {'found': ['slides', 'humming', 'lip', 'straw'],
                'rot': ['falsetto', 'upperlower', 'rung', 'hinge', 'half', 'vertical', 'nasal', 'flex']}

F = os.path.join(OUT, 'backup-files'); os.makedirs(F, exist_ok=True)

def pick(pg, act, path):
    with pg.expect_file_chooser() as fc: pg.click(f'[data-a={act}]')
    fc.value.set_files(path); pg.wait_for_function("U.sheet==='bkReport'", timeout=10000); pg.wait_for_timeout(200)

def close(pg):
    pg.click('.xbtn'); pg.wait_for_timeout(350)

def write(name, obj=None, raw=None):
    p = os.path.join(F, name); open(p, 'w', encoding='utf-8').write(raw if raw is not None else json.dumps(obj)); return p

def same(a, b): return json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)
# songs from before 3.8 gain an artist, a pin and the date added when upgraded; nothing else about them changes
SONG_ADDED = ('artist', 'pinned', 'added')
def same_songs(now, was):
    return len(now) == len(was) and all(same({k: v for k, v in a.items() if k not in SONG_ADDED}, b) and a['artist'] == '' and a['pinned'] is False and a['added'] > 0
                                        for a, b in zip(now, was))

def run(b, t):
    ok = t.ok
    pg = t.page(b, data=None)
    ok(pg.evaluate("FOUND.map(e=>e.id)") == EXERCISE_IDS['found'] and pg.evaluate("ROT.map(e=>e.id)") == EXERCISE_IDS['rot'],
       'exercise ids are unchanged, so past sessions keep their exercises')
    ok(pg.evaluate("isSecureContext&&!!crypto.subtle"), 'check codes can be calculated')

    # ---- sample backups from earlier versions restore exactly
    for v, status in [('3.5', 'old'), ('3.6', 'good')]:
        src = json.load(open(fix(f'backup-{v}.json'), encoding='utf-8'))
        pg.evaluate("U.tab='settings';U.view='set';U.setPg='backup';render()")
        pick(pg, 'importPick', fix(f'backup-{v}.json'))
        ok(pg.evaluate("pendingImport.status") == status, f'{v} backup checks as "{status}"')
        pg.click('[data-a=importYes]'); pg.wait_for_function("U.sheet===null", timeout=10000); pg.wait_for_timeout(300)
        D = pg.evaluate("D")
        ok(all(same(D[k], src['data'][k]) for k in ['sessions', 'songSessions', 'custom', 'months', 'words']) and same_songs(D['songs'], src['data']['songs']),
           f'{v} backup: sessions, song practice, songs, exercises, minutes and words restored exactly')
        tk = pg.evaluate("TAKES.map(t=>({id:t.id,size:t.blob.size,note:t.note,type:t.blob.type}))")
        ok(tk == [{'id': 't1', 'size': 3000, 'note': {'w': ['Breathy'], 't': 'Ran out of air'}, 'type': 'audio/mp4'}], f'{v} backup: the recording and its note restored')
        pg.click('[data-a=tab][data-v=history]'); pg.wait_for_timeout(300)
        ok(pg.locator('#pchart').count() == 1 and pg.locator('[data-v=session]').count() >= 1, f'{v} backup: Progress shows the restored sessions')
        pg.click('[data-a=tab][data-v=today]'); pg.wait_for_timeout(200)

    # ---- a backup made now restores in 3.6
    pg.evaluate("U.tab='settings';U.view='set';U.setPg='backup';render()"); pg.click('[data-a=exportPrep]'); pg.wait_for_function("U.sheet==='exportReady'", timeout=10000)
    now_txt = pg.evaluate("pendingExport.file.text()"); close(pg)
    nowp = write('made-now.json', raw=now_txt)
    old = b.new_context(user_agent=UA_IPHONE, accept_downloads=True).new_page()
    old.goto(url(fix('app-3.6.html'))); old.evaluate(SEED, None); old.reload(); ready(old)
    old.evaluate("U.tab='settings';render()")
    pick(old, 'importPick', nowp)
    ok(old.evaluate("pendingImport.status") == 'good', 'version 3.6 accepts a backup made by this version')
    old.click('[data-a=importYes]'); old.wait_for_function("U.sheet===null", timeout=10000); old.wait_for_timeout(300)
    nd = json.loads(now_txt)['data']
    ok(same(old.evaluate("D.sessions"), nd['sessions']) and old.evaluate("TAKES.length") == 1, 'and restores it completely')
    old.context.close(); pg.context.close()

    # ---- export, check, restore, undo
    pg = t.page(b); pg.evaluate(ADD_TAKE, 't1')
    ok(pg.evaluate("deviceName()") == 'iPhone', 'the device is named iPhone')
    pg.evaluate("U.tab='settings';U.view='set';U.setPg='backup';U.sheet=null;render()"); pg.wait_for_timeout(300)
    pg.click('[data-a=exportPrep]'); pg.wait_for_function("U.sheet==='exportReady'", timeout=10000)
    ok(pg.evaluate("pendingExport.verified"), 'the backup is read back and verified before saving')
    ok(pg.locator('[data-a=bkGuideFrom]').count() == 1, 'the first backup offers the folder guide')
    t.shot(pg, 'export-ready')
    pg.click('[data-a=bkGuideFrom]'); pg.wait_for_timeout(400); ok(pg.evaluate("U.sheet") == 'bkGuide', 'the guide opens'); t.shot(pg, 'guide')
    close(pg); ok(pg.evaluate("U.sheet") == 'exportReady', 'closing the guide returns to Backup ready')
    with pg.expect_download() as dl: pg.click('[data-a=exportSave]')
    d = dl.value; name = d.suggested_filename; bk = os.path.join(F, 'good.json'); d.save_as(bk); pg.wait_for_timeout(300)
    ok(name == f'Vocal Sessions backup · {now.strftime("%Y-%m")} · iPhone.json', 'the file is named by month and device: ' + name)
    txt = open(bk, encoding='utf-8').read(); P = json.loads(txt)
    ok(txt.startswith('{\n  "README": [\n    "This is a backup from Vocal Sessions'), 'the file opens with a plain-English note')
    ok(re.fullmatch('[0-9a-f]{64}', P.get('checkCode') or '') is not None and P['format'] == 2 and P['device'] == 'iPhone', 'check code, format and device are saved')
    ok(P['summary']['sessions'] == 3 and P['summary']['recordings'] == 1, 'the summary counts are right')
    log = pg.evaluate("loadLog()"); ok(len(log) == 1 and log[0]['verified'] and log[0]['name'] == name, 'Backup history records it')
    ok(pg.evaluate("D.lastBackup") == P['exportedAt'], 'the last backup time is updated')
    pg.click('[data-a=exportPrep] >> nth=0'); pg.wait_for_function("U.sheet==='exportReady'", timeout=10000)
    ok(pg.locator('[data-a=bkGuideFrom]').count() == 0, 'the folder guide link only shows on the first backup'); close(pg)

    pick(pg, 'checkPick', bk)
    ok(pg.evaluate("pendingImport.status") == 'good' and 'Nothing has been changed' in pg.inner_text('.sheet'), 'Check a backup: a good backup is complete')
    t.shot(pg, 'check-good')
    pg.click('[data-a=bkToImport]'); pg.wait_for_timeout(300)
    ok(pg.evaluate("U.sd.mode") == 'import' and 'COMPARED WITH THIS IPHONE' in pg.inner_text('.sheet').upper(), 'Restore from this backup switches to the comparison')
    ok('Everything on this iPhone is also in this backup' in pg.inner_text('.sheet'), 'nothing would be lost'); close(pg)

    tam = json.loads(txt); tam['data']['sessions'][0]['mins'] = 99; tamp = write('tampered.json', tam)
    pick(pg, 'checkPick', tamp); ok(pg.evaluate("pendingImport.status") == 'changed', 'an edited backup is flagged as changed'); close(pg)
    pick(pg, 'importPick', tamp); ok(pg.locator('[data-a=importYes]').inner_text() == 'Restore anyway', 'a changed backup asks to Restore anyway'); close(pg)
    cut = write('cut.json', raw=txt[:len(txt) // 2]); pick(pg, 'checkPick', cut)
    ok(pg.evaluate("pendingImport.status") == 'broken' and 'cut short' in pg.inner_text('.sheet'), 'a half-copied file is reported as cut short'); close(pg)
    pick(pg, 'importPick', cut); ok(pg.locator('[data-a=importYes]').count() == 0, 'a broken file cannot be restored'); close(pg)
    pick(pg, 'checkPick', write('other.json', {'hello': 1})); ok('isn’t a Vocal Sessions backup' in pg.inner_text('.sheet'), 'other files are not mistaken for backups'); close(pg)
    pick(pg, 'checkPick', write('junk.json', raw='\x00\x01 not json')); ok(pg.evaluate("pendingImport.status") == 'broken', 'binary junk is handled'); close(pg)
    pt = json.loads(txt); pt['takes'][0]['data'] = 'data:audio/mp4;base64,@@@'; del pt['checkCode']
    pick(pg, 'checkPick', write('partial.json', pt))
    ok(pg.evaluate("pendingImport.status") == 'partial' and pg.evaluate("pendingImport.p.takes.length") == 0, 'a damaged recording is flagged and left out'); close(pg)

    # Q84: songs and your own exercises that aren't in the backup are named, with or without sessions
    pg.evaluate("D.songs.push({id:'g_new',name:'Blue Moon',added:Date.now()});rerender()")
    pick(pg, 'importPick', bk); sh = pg.inner_text('.sheet')
    ok('1 song (Blue Moon) on this iPhone isn’t in this backup. Restoring removes it.' in sh and 'Everything on' not in sh, 'Q84: a song missing from the backup is named'); t.shot(pg, 'restore-song'); close(pg)
    pg.evaluate("D.songs.push({id:'g_n2',name:'Fields',added:1},{id:'g_n3',name:'Gold',added:1},{id:'g_n4',name:'Home',added:1});D.custom.push({id:'c_n',name:'Mine',focus:'custom'});rerender()")
    pick(pg, 'importPick', bk)
    ok('4 songs and 1 exercise of your own on this iPhone aren’t in this backup. Restoring removes them.' in pg.inner_text('.sheet'), 'Q84: more than three songs are counted'); close(pg)
    pg.evaluate("D.songs.splice(-4);D.custom.pop();rerender()")

    # restore comparison and undo
    pg.evaluate("D.sessions.push({id:'snew',date:new Date().toISOString(),mins:22,f:{},rot:{},xn:{},rate:{},takes:[],how:[],howNote:''});save();rerender()")
    pick(pg, 'importPick', bk); sh = pg.inner_text('.sheet')
    ok('1 session on this iPhone isn’t in this backup' in sh and 'older than this iPhone' in sh, 'restoring warns that a newer session would be removed')
    ok(pg.locator('.sheet [data-a=exportPrep]').count() == 1, 'and offers to back up first'); t.shot(pg, 'restore-compare')
    pg.click('[data-a=importYes]'); pg.wait_for_function("U.sheet===null", timeout=10000); pg.wait_for_timeout(300)
    ok(pg.evaluate("D.sessions.length") == 3 and not pg.evaluate("D.sessions.some(s=>s.id==='snew')"), 'restore replaces the data')
    ok(pg.evaluate("!!UNDO&&UNDO.takes.length===1"), 'an undo copy is kept, with recordings')
    # Q84: songs, your own exercises and recordings made since count too, also with an undo copy from before Q84
    since = "()=>{const s=sinceRestore(UNDO);return [s.n,s.text]}"
    ok(pg.evaluate(since) == [0, ''], 'Q84: straight after a restore, nothing has been added since')
    pg.evaluate("async()=>{D.songs.push({id:'g_s',name:'Since <b>',added:Date.now()});D.custom.push({id:'c_s',name:'Mine',focus:'custom'});"
                "await putTake({id:'t_s',songId:'g_s',created:Date.now(),len:3,size:9,type:'audio/mp4',blob:new Blob(['123456789']),star:false});await refreshTakes()}")
    ok(pg.evaluate(since) == [3, '1 song (Since <b>), 1 exercise of your own and 1 recording'], 'Q84: what’s been added since a restore is named')
    ok(pg.evaluate("()=>{const u=Object.assign({},UNDO);delete u.restoredSongs;delete u.restoredTakes;delete u.restoredCustom;return sinceRestore(u).text}") == '1 song (Since <b>) and 1 recording',
       'Q84: an older undo copy goes by their dates')
    ok(pg.evaluate("sinceRestore(Object.assign({},UNDO,{keptTakes:true})).text") == '1 song (Since <b>) and 1 exercise of your own', 'Q84: recordings aren’t counted when Undo leaves them')
    pg.evaluate("U.sheet='undoRestore';U.sd={};rerender()"); sh = pg.inner_text('.sheet')
    ok('1 song (Since <b>), 1 exercise of your own and 1 recording since then' in sh and pg.locator('.sheet [data-a=exportPrep]').count() == 1, 'Q84: Undo last restore warns, and offers to back up first')
    t.shot(pg, 'undo-since')
    pg.evaluate("async()=>{D.songs.pop();D.custom.pop();save();await delTake('t_s');await refreshTakes();U.sheet=null;rerender()}")
    pg.evaluate("U.tab='settings';U.view='set';U.setPg='backup';U.sheet=null;render()"); pg.wait_for_timeout(300); ok(pg.locator('[data-v=undoRestore]').count() == 1, 'Settings › Backup shows Undo last restore')
    pg.evaluate("D.sessions.push({id:'safter',date:new Date().toISOString(),mins:10,f:{},rot:{},xn:{},rate:{},takes:[],how:[],howNote:''});save();rerender()")
    pg.click('[data-v=undoRestore]'); pg.wait_for_timeout(400); ok('1 session since then' in pg.inner_text('.sheet'), 'undo warns about sessions logged since')
    pg.click('[data-a=undoYes]'); pg.wait_for_function("U.sheet===null", timeout=10000); pg.wait_for_timeout(300)
    ok(pg.evaluate("D.sessions.some(s=>s.id==='snew')") and not pg.evaluate("D.sessions.some(s=>s.id==='safter')") and pg.evaluate("TAKES.length") == 1,
       'undo brings back the earlier data and recordings')
    ok(pg.evaluate("UNDO") is None and pg.evaluate("U.tab+'/'+U.view+'/'+U.setPg") == 'settings/set/backup', 'undo is used up and you stay on Settings › Backup')
    pick(pg, 'importPick', bk); pg.click('[data-a=importYes]'); pg.wait_for_function("U.sheet===null", timeout=10000); pg.reload(); ready(pg)
    ok(pg.evaluate("!!UNDO"), 'the undo copy survives reopening the app')
    pg.evaluate("(async()=>{const u=await getUndo();u.at=Date.now()-31*864e5;await putUndo(u);})()"); pg.wait_for_timeout(300); pg.reload(); ready(pg)
    ok(pg.evaluate("UNDO") is None, 'the undo copy is removed after 30 days')

    pg.evaluate("U.tab='settings';U.view='set';U.setPg='backup';U.sheet=null;render()"); pg.wait_for_timeout(300); pg.click('[data-v=bkLog]'); pg.wait_for_timeout(400)
    ok(pg.locator('.sheet .row').count() >= 1, 'Backup history lists backups'); close(pg)
    with pg.expect_download() as dl: pg.click('main [data-a=saveReadme]')
    rp = os.path.join(F, dl.value.suggested_filename); dl.value.save_as(rp); rt = open(rp, encoding='utf-8').read()
    ok(dl.value.suggested_filename == 'READ ME – Vocal Sessions backups.txt' and 'HOW TO RESTORE' in rt, 'the read-me file is saved')

    pick(pg, 'importPick', bk); pg.click('[data-a=importYes]'); pg.wait_for_function("U.sheet===null", timeout=10000)
    pg.evaluate("U.tab='settings';U.view=null;U.sheet=null;render()"); pg.wait_for_timeout(200)
    pg.click('[data-v=resetAll]'); pg.wait_for_timeout(300); pg.click('.pk-alert-btn.pk-red'); pg.wait_for_timeout(800)
    ok(pg.evaluate("UNDO") is None and pg.evaluate("loadLog().length") == 0, 'Reset all data clears the undo copy and Backup history')
    pg.evaluate("U.tab='settings';U.view='set';U.setPg='backup';U.sheet=null;render()"); pg.wait_for_timeout(300)
    pick(pg, 'importPick', bk); ok('has no practice saved yet' in pg.inner_text('.sheet'), 'an empty device says so')
    pg.click('[data-a=importYes]'); pg.wait_for_function("U.sheet===null", timeout=10000); ok(pg.evaluate("D.sessions.length") == 3, 'restoring into an empty app works')

    # recordings survive the database upgrade from 3.5
    r = pg.evaluate("""async()=>{await TAKES_DB.close();await new Promise(r=>{const q=indexedDB.deleteDatabase('vocalTakes');q.onsuccess=q.onerror=q.onblocked=()=>r();});
      await new Promise((res,rej)=>{const q=indexedDB.open('vocalTakes',1);q.onupgradeneeded=()=>q.result.createObjectStore('takes',{keyPath:'id'});q.onsuccess=()=>{const d=q.result;const t=d.transaction('takes','readwrite');t.objectStore('takes').put({id:'old1',songId:'g_1',created:1,len:3,size:3,type:'audio/mp4',blob:new Blob(['abc'])});t.oncomplete=()=>{d.close();res();};};q.onerror=rej;});
      await refreshTakes();const d=await db();return [TAKES.map(t=>t.id),[...d.objectStoreNames]];}""")
    ok(r[0] == ['old1'] and 'undo' in r[1], 'upgrading from 3.5 keeps recordings and adds the undo store')
    pg.context.close()

    # ---- Q65 Backup ready closed without saving lets go of its file
    pg = t.page(b)
    pg.evaluate("U.tab='settings';U.view='set';U.setPg='backup';U.sheet=null;render()"); pg.wait_for_timeout(300)
    pg.click('[data-a=exportPrep]'); pg.wait_for_function("U.sheet==='exportReady'", timeout=10000)
    pg.click('[data-a=bkGuideFrom]'); pg.wait_for_timeout(300); close(pg)
    ok(pg.evaluate("U.sheet") == 'exportReady' and pg.evaluate("!!pendingExport"), 'Q65 the folder guide’s Close keeps Backup ready’s file')
    close(pg)
    ok(pg.evaluate("U.sheet") is None and pg.evaluate("pendingExport") is None, 'closing Backup ready without saving lets go of the file')
    pg.context.close()

    # ---- Q65 record IDs from a backup that aren't 1 to 64 letters, digits, _ or - get new safe IDs, with every
    # reference following them, and nothing extra appears on the page
    src = json.load(open(fix('backup-3.6.json'), encoding='utf-8'))
    BAD = '"><img src=x onerror="window.__xss=1">'
    d = src['data']
    d['songs'][0]['id'] = 'g' + BAD; d['songs'][0]['takeNotes'] = {'t' + BAD: {'name': 'Keeper'}}
    d['songs'][0]['markers'] = [{'id': 'm' + BAD, 't': 2}]; d['songs'][0]['track'] = {'name': 'a.m4a', 'dur': 30}
    d['songs'][0]['loop'] = {'start': 1, 'end': 5, 'mk': 'm' + BAD}
    d['songSessions'][0].update(id='sp' + BAD, songId='g' + BAD, takes=['t' + BAD])
    d['sessions'][0]['id'] = 's' + BAD
    d['custom'][0]['id'] = 'c' + BAD; d['sessions'][1]['rot'] = {'c' + BAD: 2}; d['sessions'][1]['rotNames'] = {'c' + BAD: 'Siren'}
    d['ex']['c' + BAD] = {'n': 1, 'last': None}
    d['sessions'][2]['id'] = 'x' * 65  # too long
    src['takes'][0].update(id='t' + BAD, songId='g' + BAD)
    del src['checkCode']
    bad = write('unsafe-ids.json', src)
    pg = t.page(b, data=None)
    pg.evaluate("U.tab='settings';U.view='set';U.setPg='backup';render()")
    pick(pg, 'importPick', bad)
    ok(pg.evaluate("pendingImport.status") in ('old', 'good') and pg.locator('[data-a=importYes]').count() == 1, 'Q65 a backup with unsafe record IDs can be restored')
    pg.click('[data-a=importYes]'); pg.wait_for_function("U.sheet===null", timeout=10000); pg.wait_for_timeout(300)
    r = pg.evaluate("""()=>{const ok=x=>typeof x==='string'&&/^[A-Za-z0-9_-]{1,64}$/.test(x),sg=D.songs[0],sp=D.songSessions[0],tk=TAKES[0];
      return {ids:[sg.id,sp.id,D.sessions[0].id,D.sessions[2].id,D.custom[0].id,tk.id,sg.markers[0].id].every(ok),
        song:sp.songId===sg.id&&tk.songId===sg.id,take:sp.takes[0]===tk.id&&Object.keys(sg.takeNotes)[0]===tk.id,
        mark:sg.loop&&sg.loop.mk===sg.markers[0].id,ex:Object.keys(D.sessions[1].rot)[0]===D.custom[0].id&&!!D.ex[D.custom[0].id]&&D.sessions[1].rotNames[D.custom[0].id]==='Siren',
        names:sg.name==='Versace on the Floor · bridge'&&D.custom[0].name==='Siren'}}""")
    ok(r['ids'], 'every record ID is renamed to a safe one (songs, song practice, sessions, a 65-letter ID, custom exercises, takes, markers)')
    ok(r['song'] and r['take'] and r['mark'] and r['ex'] and r['names'], f'and everything that points at them follows: {r}')
    imgs = "document.querySelectorAll('img[src=x],img[onerror]').length"
    seen = []
    for js in ("go(()=>{U.tab='history';U.view=null})", "go(()=>{U.tab='songs';U.view=null})", "openSong(D.songs[0].id)",
               "TAKE.open(D.songs[0].id)", "U.sheet=null;rerender();FIND.open()"):
        pg.evaluate(js); pg.wait_for_timeout(350)
        if js.startswith('U.sheet=null'): pg.fill('#fq', 'keeper'); pg.wait_for_timeout(200)
        seen.append(pg.evaluate(imgs))
    ok(seen == [0] * len(seen) and pg.evaluate("window.__xss") is None, f'nothing extra appears on Progress, Songs, the song, its takes or Search ({seen})')
    pg.context.close()

    # a large backup stays quick: 30 recordings, about 20 MB
    pg = t.page(b, data=None)
    pg.evaluate("""async()=>{for(let i=0;i<30;i++){const a=new Uint8Array(500000);crypto.getRandomValues(a.subarray(0,65536));for(let j=65536;j<a.length;j+=65536)a.set(a.subarray(0,Math.min(65536,a.length-j)),j);
      const b=new Blob([a],{type:'audio/mp4'});await putTake({id:'t'+i,songId:'g',created:Date.now()-i*1000,len:60,size:b.size,type:'audio/mp4',blob:b,star:false,note:{w:[],t:''}});}await refreshTakes();}""")
    ms = pg.evaluate("(async()=>{const s=performance.now();await prepareExport();return performance.now()-s})()")
    ok(pg.evaluate("U.sheet") == 'exportReady' and ms < 20000, f'a 20 MB backup is prepared and verified ({ms / 1000:.1f}s)')
    pg.context.close()

    # ---- Q67 restore safety: no restore without an Undo copy, recordings replaced in one go, and a round trip
    # that keeps everything, takes included. FULL makes the database stop (abort) a save, as a full phone does:
    # window.__full = {db, store, after}: the `after`-th put into that store aborts its transaction
    FULL = """(()=>{const P=IDBObjectStore.prototype.put;IDBObjectStore.prototype.put=function(v,k){const r=P.call(this,v,k),f=window.__full;
      if(f&&this.name===f.store&&this.transaction.db.name===f.db&&++f.n>=f.after){window.__full=null;this.transaction.abort()}return r}})()"""
    SNAP = """(async()=>{const h=async b=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',await b.arrayBuffer())),x=>x.toString(16).padStart(2,'0')).join('');
      await refreshTakes();const db=await allTakes();const tk=[];for(const t of db.sort((a,b)=>a.id<b.id?-1:1))tk.push([t.id,t.blob.size,t.blob.type,await h(t.blob),t.note&&t.note.t]);
      return {s:D.sessions.map(x=>x.id),sp:D.songSessions.map(x=>x.id),songs:D.songs.map(x=>x.id),tk}})()"""
    TOAST = "(document.querySelector('.pk-toast')||{}).textContent||''"
    def full(db, store, after=1): pg.evaluate(f"window.__full={{db:'{db}',store:'{store}',after:{after},n:0}};0")
    def restore(path):
        pg.evaluate("U.tab='settings';U.view='set';U.setPg='backup';U.sheet=null;render()"); pg.wait_for_timeout(200)
        pick(pg, 'importPick', path); pg.click('[data-a=importYes]'); pg.wait_for_function("U.sheet===null", timeout=15000); pg.wait_for_timeout(300)
    def undo():
        pg.evaluate("U.tab='settings';U.view='set';U.setPg='backup';U.sheet=null;render()"); pg.wait_for_timeout(200)
        pg.click('[data-v=undoRestore]'); pg.wait_for_timeout(300); pg.click('[data-a=undoYes]'); pg.wait_for_function("U.sheet===null", timeout=15000); pg.wait_for_timeout(300)
    pg = t.page(b, init=FULL)
    pg.evaluate("""async()=>{for(let i=1;i<=3;i++){const b=new Blob([new Uint8Array(4000*i).map((_,j)=>(j*i+7)%251)],{type:'audio/mp4'});
      await putTake({id:'t'+i,songId:'g_1',created:Date.now()-i*864e5,len:12,size:b.size,type:'audio/mp4',blob:b,star:i===2,note:{w:[],t:'take '+i}});}await refreshTakes();0}""")
    O = pg.evaluate(SNAP)
    pg.evaluate("U.tab='settings';U.view='set';U.setPg='backup';U.sheet=null;render()"); pg.click('[data-a=exportPrep]'); pg.wait_for_function("U.sheet==='exportReady'", timeout=10000)
    ok(pg.evaluate("pendingExport.verified"), 'Q67 a backup built from pieces is read back and verified')
    q67 = write('q67.json', raw=pg.evaluate("pendingExport.file.text()")); close(pg)
    P = json.load(open(q67, encoding='utf-8'))
    ok([k for k in P] == ['README', 'app', 'format', 'appVersion', 'exportedAt', 'device', 'summary', 'data', 'draft', 'takes', 'checkCode', 'melodies', 'melodiesCode']
       and P['format'] == 2 and [x['id'] for x in P['takes']] == ['t1', 't2', 't3'] and all(list(x)[-1] == 'data' for x in P['takes']),
       'the file keeps format 2, its fields in order, and each recording with its sound last')
    ok(pg.evaluate("p=>checkCode(p)", P) == P['checkCode'], 'its check code is the one worked out from the file as written')
    # the device changes after the backup: a session added, a take deleted and one recorded
    pg.evaluate("""async()=>{D.sessions.push({id:'snew',date:new Date().toISOString(),mins:22,f:{},rot:{},xn:{},rate:{},takes:[],how:[],howNote:''});save();
      await delTake('t2');const b=new Blob([new Uint8Array(5000).map((_,j)=>j%13)],{type:'audio/mp4'});
      await putTake({id:'t4',songId:'g_1',created:Date.now(),len:5,size:b.size,type:'audio/mp4',blob:b,star:false,note:{w:[],t:'take 4'}});await refreshTakes();0}""")
    A = pg.evaluate(SNAP)
    full('vocalTakes', 'undo'); restore(q67)
    ok(pg.evaluate(TOAST) == 'Couldn’t keep a copy to undo with. Nothing was changed.', 'Q67 an Undo copy that can’t be saved stops the restore, and says so')
    ok(pg.evaluate(SNAP) == A and pg.evaluate("UNDO") is None, 'nothing was changed: sessions, songs and every recording as they were')
    pg.reload(); ready(pg); ok(pg.evaluate(SNAP) == A, 'and still so after reopening the app')

    restore(q67)
    ok(pg.evaluate(SNAP) == O and pg.evaluate("TAKES.length") == 3, 'a restore brings back the backup exactly, recordings byte for byte')
    at = pg.evaluate("UNDO&&UNDO.at")
    pg.evaluate("D.sessions.push({id:'safter',date:new Date().toISOString(),mins:10,f:{},rot:{},xn:{},rate:{},takes:[],how:[],howNote:''});save();0")
    B = pg.evaluate(SNAP)
    full('vocalTakes', 'undo'); restore(q67)
    ok(pg.evaluate(SNAP) == B and pg.evaluate("UNDO&&UNDO.at") == at, 'a stopped restore leaves the earlier restore’s Undo copy as it was')
    full('vocalMelodies', 'undo'); restore(q67)
    ok('Nothing was changed' in pg.evaluate(TOAST) and pg.evaluate(SNAP) == B and pg.evaluate("UNDO") is None,
       'the sheet music part of the copy failing stops it too, and the half copy isn’t kept')
    full('vocalTakes', 'takes', 2); restore(q67)
    ok(pg.evaluate(TOAST) == 'Couldn’t restore that backup' and pg.evaluate(SNAP) == B,
       'recordings that can’t all be written leave every old one in place (one transaction)')
    ok(pg.evaluate("UNDO") is None, 'and no Undo is offered for a restore that didn’t happen')

    restore(q67); ok(pg.evaluate(SNAP) == O, 'restoring again works once there’s room')
    full('vocalTakes', 'takes', 2); undo()
    ok(pg.evaluate(TOAST) == 'Couldn’t undo the restore' and pg.evaluate(SNAP) == O and pg.evaluate("!!UNDO"),
       'Undo restore that can’t write every recording changes nothing and can be tried again')
    undo()
    ok(pg.evaluate(SNAP) == B and pg.evaluate("UNDO") is None, 'Undo restore puts back everything, takes included')
    pg.context.close()
