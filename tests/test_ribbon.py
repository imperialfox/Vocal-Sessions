"""Q77 · The ribbon and the sound wave. js/ribbon.js is a pinned copy of the ribbon reference (like the parts kit), never
edited here; screens only write <voice-ribbon place of>, and js/ribbon.data.js answers with the data: a song's top phrase
from its sheet music, else its first take, else flat; a take's loudness; the week's minutes. The song's shape is kept with
the song and only worked out again when its source changes.
VS_RIBBON=source,song,take,colours runs only those parts."""
import os, re, glob, hashlib
from harness import ROOT, sample, with_song_practice, until, ready
from test_batch12 import wav_take

LAUNCH_ARGS = ['--autoplay-policy=no-user-gesture-required']
_only = [x for x in os.environ.get('VS_RIBBON', '').split(',') if x]
VERSION, SUM = '1.0', '2c41cb4185413608e5d122d7e430017467fd87decaa96995a27191f0de25bc61'
# files that still draw a wave of their own, each with the item that moves it to the ribbon. This list only shrinks
OWN_WAVES = {
    'js/application.js': "Application's small take waveforms (Q79)",
    'js/takes.js': "the Takes page's own waveform (Q78); it also reads every take's loudness",
}
KEPT = "id=>{const s=JSON.parse(localStorage.getItem('vocalTracker')).songs.find(x=>x.id===id);return (s.ext||{}).ribbon||null}"
# a made-up score: a climb to one long high note, and a far-away low verse
SCORE = """async([id,at,top])=>{const T=MELODY.TPB,n=[];for(let i=0;i<40;i++)n.push({tick:i*T,len:T,midi:52+i%3});
  [60,62,64].forEach((m,i)=>n.push({tick:(40+i)*T,len:T,midi:m}));n.push({tick:43*T,len:4*T,midi:top});n.push({tick:47*T,len:T,midi:62});
  const bars=[];for(let i=0;i<12;i++)bars.push({tick:i*4*T,len:4*T,n:i+1});
  await MELODY._put(id,{v:1,rev:((MELODY.raw(id)||{}).rev||0)+1,at,tempo:90,time:[4,4],key:0,bars,notes:n},(MELODY.raw(id)||{}).rev||0);const s=songById(id);s.ext={...(s.ext||{}),melody:{ug:null,at}};save()}"""


def read(p):
    return open(os.path.join(ROOT, p), encoding='utf-8').read()


def code(p):
    s = re.sub(r'/\*.*?\*/', '', read(p), flags=re.S)
    return re.sub(r'(^|[^:\'"])//[^\n]*', r'\1', s)


def source(b, t):
    ok = t.ok
    raw = open(os.path.join(ROOT, 'js/ribbon.js'), 'rb').read()
    ok(hashlib.sha256(raw).hexdigest() == SUM, f'js/ribbon.js is ribbon reference {VERSION}, exactly as published (change the reference, then copy it here)')
    page = read('index.html')
    ok(0 < page.index('js/ribbon.js') < page.index('js/ribbon.data.js') < page.index('js/screens.js'), 'the page loads it, then its data, before the screens')
    places = set(re.findall(r'^    (\w+): +\{ name:', raw.decode('utf-8'), re.M))
    bad = []
    for f in sorted(glob.glob(os.path.join(ROOT, 'js', '*.js'))):
        n = 'js/' + os.path.basename(f)
        if n in ('js/ribbon.js', 'js/parts-kit.js'): continue
        s = code(n)
        for tag in re.findall(r'<voice-ribbon[^>]*', s):
            if 'style=' in tag or 'class=' in tag or re.search(r'place="(\w+)"', tag).group(1) not in places: bad.append(f'{n}: {tag}')
        if n != 'js/ribbon.data.js' and re.search(r'\bRIBBON\.', s): bad.append(f'{n} uses RIBBON itself')
        if n != 'js/ribbon.data.js' and re.search(r'TAKE\.peaks\(|class="tkwv|id="tkC"', s) and n not in OWN_WAVES: bad.append(f'{n} draws a wave itself')
    ok(not bad, f'a screen only names a place from the reference and whose ribbon it is; none draws one itself ({bad})')
    left = [n for n in OWN_WAVES if not re.search(r'TAKE\.peaks\(|class="tkwv|id="tkC"', code(n))]
    ok(not left, f'the files still on the list do still draw their own (take one off when it moves: {left})')
    css = re.sub(r'/\*.*?\*/', '', read('css/app.css'), flags=re.S)
    rules = [(s.strip(), d) for s, d in re.findall(r'([^{}]*voice-ribbon[^{}]*)\{([^}]*)\}', css)]
    own = [s for s, d in rules if re.search(r'(^|;|\s)(height|fill|stroke|--rb-[\w-]+|color)\s*:', d)]
    ok(rules and not own and '.rb-' not in css, f'the stylesheet only places ribbons: no height, colour or drawing of its own ({own})')


def song(b, t):
    ok = t.ok
    pg = t.page(b, data=with_song_practice())
    until(pg, 'TAKES_READ&&MELODY.loaded()')
    pic = "document.querySelector('#app .tdsongs voice-ribbon').innerHTML"
    flat = pg.evaluate(pic)
    ok(pg.evaluate(KEPT, 'g_1') is None and '<svg' in flat, 'no sheet music and no take: nothing is kept, and the ribbon is a flat line')
    # its first take
    pg.evaluate(wav_take(6), ['ta', 'g_1', None, 60])
    ok(until(pg, "!!(songById('g_1').ext||{}).ribbon", 10000), 'its first take gives it a shape once it has been read')
    k = pg.evaluate(KEPT, 'g_1')
    ok(k['key'] == 'take:ta' and len(k['peaks']) == 64 and k['secs'] == 6 and max(k['peaks']) > 100, f'kept with the song: 64 steps of loudness and its length ({k["key"]}, {len(k["peaks"])}, {k["secs"]})')
    ok(pg.evaluate(pic) != flat, 'and the card on Today is drawn again')
    pg.evaluate(wav_take(3), ['tb', 'g_1', None, 5]); until(pg, "!!TAKE.peaks('tb')", 10000)
    ok(pg.evaluate(KEPT, 'g_1') == k, 'a later take leaves it alone')
    # its sheet music wins
    pg.evaluate(SCORE, ['g_1', 111, 71]); pg.evaluate("RIBBONS.sync()")
    s = pg.evaluate(KEPT, 'g_1'); T = pg.evaluate('MELODY.TPB')
    ok(s['key'] == 'sheet:111' and max(n[2] for n in s['notes']) == 71 and min(n[0] for n in s['notes']) > 0 and len(s['notes']) < 45,
       f'sheet music takes over: the phrase round its longest high note, not the whole score ({len(s["notes"])} of 45 notes)')
    ok(pg.evaluate("""()=>{const of=songById('g_1'),all={notes:MELODY.raw('g_1').notes.map(n=>({tick:n.tick,len:n.len,midi:n.midi}))},few={notes:of.ext.ribbon.notes.map(([tick,len,midi])=>({tick,len,midi}))};
      return ['songCard','songIcon','songHit','songPage'].every(p=>RIBBON.picture(p,all,360,120)===RIBBON.picture(p,few,360,120))}"""), 'and it draws exactly what the whole score would')
    # worked out again only when its source changes
    pg.evaluate("window.__n=0;(()=>{const r=MELODY.raw;MELODY.raw=function(id){__n++;return r.call(this,id)}})()")
    pg.evaluate("for(let i=0;i<5;i++){RIBBONS.sync();rerender()}")
    n0 = pg.evaluate('__n')
    pg.evaluate(SCORE, ['g_1', 222, 74]); pg.evaluate("__n=0;RIBBONS.sync();rerender();RIBBONS.sync()")
    ok(n0 == 0 and pg.evaluate('__n') == 1 and pg.evaluate(KEPT, 'g_1')['key'] == 'sheet:222', f'drawing pages never reads the score again; new sheet music reads it once ({n0})')
    # damaged
    for bad in ("{key:'x',notes:[[1,2]]}", "{notes:[]}", "[1]", "'x'", "{key:'x',peaks:['a']}", "{key:'x',peaks:null}"):
        pg.evaluate(f"(()=>{{const e={{keep:1,ribbon:{bad}}};RIBBONS.clean(e);window.__e=e}})()")
        ok(pg.evaluate("!('ribbon' in __e)&&__e.keep===1"), f'a damaged shape is dropped, the rest kept ({bad})')
    pg.evaluate("(()=>{const d=JSON.parse(localStorage.getItem('vocalTracker'));d.songs.find(x=>x.id==='g_1').ext.ribbon={key:'sheet:222',notes:'no'};localStorage.setItem('vocalTracker',JSON.stringify(d))})()")
    pg.reload(); ready(pg)
    ok(until(pg, "((songById('g_1').ext||{}).ribbon||{}).key==='sheet:222'", 10000) and len(pg.evaluate(KEPT, 'g_1')['notes']) == len(s['notes']), 'at the next open it is worked out again')
    # the source goes
    ok(pg.evaluate("(()=>{const e=JSON.parse(JSON.stringify(songById('g_1').ext));return !!e.melody&&!!e.ribbon})()"), 'beside the song’s other extras')
    pg.context.close()


def take(b, t):
    ok = t.ok
    pg = t.page(b, data=with_song_practice())
    until(pg, 'TAKES_READ')
    pg.evaluate(wav_take(4), ['loud', 'g_1', None, 5]); ok(until(pg, "!!TAKE.peaks('loud')", 10000), 'a take is read')
    H = "id=>{const p=[...document.querySelectorAll('#pg-'+id+' .rb-off path, #pg-'+id+' .rb-off rect')].map(e=>e.getBBox().height);return Math.max(...p)}"
    until(pg, '(' + H + ")('loud')>10")  # it's drawn a moment after it's read
    loud = pg.evaluate(H, 'loud')
    top = pg.evaluate("TAKE.top('loud')")
    ok(0.15 < top < 0.22, f'its true loudest level is kept ({top:.2f} of full scale)')
    # silence: recorded with the microphone off (the noise floor is not blown up into a wave)
    pg.evaluate(wav_take(4).replace('*6000)', '*40)'), ['hush', 'g_1', None, 1]); until(pg, "TAKE.top('hush')!=null", 10000)
    pg.evaluate('rerender()'); until(pg, "!!document.querySelector('#pg-hush .rb-off')")
    hush = pg.evaluate(H, 'hush')
    ok(pg.evaluate("TAKE.top('hush')") < 0.02 and hush < loud / 3, f'a nearly silent take draws flat ({hush:.0f} against {loud:.0f} px)')
    # 3.88.1 a ribbon worked out while a backup is being made mustn't spoil it (the file failed its own check)
    r = pg.evaluate("""async()=>{let n=0,busy=true;const sg=songById('g_1'),was=codeOf;
      codeOf=async(...a)=>{const c=await was(...a);if(busy){n++;sg.ext={...(sg.ext||{}),ribbon:{key:'take:x'+n,peaks:[n],secs:1}};save()}return c};
      await prepareExport(false);busy=false;codeOf=was;const f=pendingExport&&pendingExport.file;const t=f?await f.text():'';
      U.sheet=null;RIBBONS.sync();rerender();return [n,!!f&&!!pendingExport.verified,t.includes('"hush"')]}""")
    ok(r[0] > 0 and r[1:] == [True, True], f'a song’s ribbon changing while a backup is made doesn’t spoil it ({r})')
    # an old record, read before the level was kept, is read again
    pg.evaluate("""()=>new Promise((res,rej)=>{const q=indexedDB.databases().then(async l=>{for(const d of l){await new Promise(r=>{const o=indexedDB.open(d.name);o.onsuccess=()=>{const db=o.result;
      if(!db.objectStoreNames.contains('peaks')){db.close();return r()}const x=db.transaction('peaks','readwrite'),s=x.objectStore('peaks'),g=s.get('loud');g.onsuccess=()=>{if(g.result){delete g.result.top;s.put(g.result,'loud')}};x.oncomplete=()=>{db.close();r()}}})}res()}).catch(rej)})""")
    pg.reload(); ready(pg)
    ok(until(pg, "TAKE.top('loud')!=null", 10000), 'a take read by an older version is read again for its level')
    # playing fills the wave
    pg.evaluate("go(()=>{U.tab='today';U.view='takes'})"); until(pg, "!!document.querySelector('#pg-loud .rb-now')")
    pg.click('#app .tkrow[data-tk=loud] .tkplay'); pg.wait_for_function("!!player&&player.currentTime>0.6", timeout=8000)
    p = pg.evaluate("parseFloat(document.getElementById('pg-loud').style.getPropertyValue('--p'))")
    ok(5 < p <= 100, f'the wave fills as the take plays ({p:.0f}%)')
    pg.click('#app .tkrow[data-tk=loud] .tkplay'); pg.wait_for_timeout(150)
    ok(not pg.evaluate("document.getElementById('pg-loud').style.getPropertyValue('--p')"), 'and empties when it stops')
    pg.context.close()


def colours(b, t):
    ok = t.ok
    pg = t.page(b)
    c = pg.evaluate("(()=>{const o={};for(let i=0;i<400;i++){const k=songCol('g_'+i.toString(36));o[k]=(o[k]||0)+1}return o})()")
    ok(sorted(c) == ['c-lilac', 'c-marigold', 'c-pink', 'c-sky', 'c-teal'] and min(c.values()) > 40, f'a song’s colour comes from its id, spread over the five ({c})')
    ok(pg.evaluate("songCol('g_1')===songCol('g_1')&&!('col' in D.songs[0])"), 'always the same one, with nothing saved for it')
    pg.context.close()


def run(b, t):
    for f in (source, song, take, colours):
        if not _only or f.__name__ in _only: f(b, t)
