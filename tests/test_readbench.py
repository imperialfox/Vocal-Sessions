"""Q88 · Tests: Reader Answer Keys. Made-up tunes with known right notes, engraved by MuseScore and LilyPond
(tools/make_reader_bench.py), read by the app's own reader in its Worker and scored against their answer keys
(reader_bench.py). MAINTAINING › Sheet music › How accurate is it.

- never worse: no file's numbers may drop below fixtures/reader-bench/bench.json, and a file that read may not be refused
- a better number passes, and says so: record it in the same push with
      VS_READBENCH=record python3 tests/run.py readbench
  which only ever raises bench.json (a number that dropped still fails and isn't written)
- the answer keys and MusicXML are what the tool makes today, every tune has its PDF and its line in bench.json, and
  the scorer itself counts right
"""
import json, os, sys
from harness import ROOT
import reader_bench as rb

sys.path.insert(0, os.path.join(ROOT, 'tools'))
import make_reader_bench as maker

# the app's Worker, as MELODY.start() uses it, giving the raw read or the reason it was refused
READ = """async(name)=>{
  const data=await (await fetch('tests/fixtures/reader-bench/'+name+'.pdf')).arrayBuffer();
  const w=new Worker(document.querySelector('link[href^="js/melodyread.js"]').getAttribute('href'));
  try{return await new Promise(res=>{
    const late=setTimeout(()=>res({fail:'no answer in 60 s'}),60000),end=o=>{clearTimeout(late);res(o)};
    w.onerror=e=>end({fail:'broken: '+e.message});
    w.onmessage=e=>{const m=e.data;if(!m||!m.mine)return;
      if(m.type==='done')end({fmt:m.r.fmt,notes:m.r.notes});
      else if(m.type==='fail')end({refused:m.code});
      else if(m.type==='nopdf')end({fail:'pdf.js did not load'})};
    w.postMessage({vs:1,type:'read',data},[data])})}
  finally{w.terminate()}}"""


def scorer(ok):
    key = [[0, 480, 60, 'la-'], [480, 480, 62, 'la'], [960, 960, 64, None], [1920, 480, 62, 'oh']]
    same = [dict(tick=k[0], len=k[1], midi=k[2], syl=k[3]) for k in key]
    ok(rb.score(key, same) == {'of': 4, 'pitch': 4, 'length': 4, 'time': 4, 'extra': 0, 'stray': 0, 'sung': 3, 'words': 3}, 'the scorer: a perfect read gets everything')
    ok(rb.score(key, []) == {'of': 4, 'pitch': 0, 'length': 0, 'time': 0, 'extra': 0, 'stray': 0, 'sung': 3, 'words': 0}, 'the scorer: no notes get nothing')
    late = [dict(n) for n in same]; late[0]['len'] = 240
    for n in late[1:]: n['tick'] -= 240
    late[3]['midi'] = 61; late.append(dict(tick=2400, len=480, midi=70))
    r = rb.score(key, late)
    ok([r[m] for m in ('pitch', 'length', 'time', 'words', 'extra', 'stray')] == [3, 2, 0, 2, 2, 1], 'the scorer: a short note moves the starts after it, a wrong pitch loses its word, and a made-up note is extra (%s)' % r)
    was = dict(r)
    ok(rb.compare(dict(r, time=1), was) == ([], ['time 1, was 0']) and rb.compare(dict(r, extra=3), was) == (['extra 3, was 2'], []), 'the scorer: more right is better, more made up is worse')
    ok(rb.compare({'refused': 'few'}, was)[0] and rb.compare(was, {'refused': 'few'})[1], 'the scorer: a read turning into a refusal is worse, the other way round is better')


def run(b, t):
    scorer(t.ok)
    made = maker.files()
    stale = [f for f, text in made.items() if not os.path.exists(os.path.join(rb.FOLDER, f)) or open(os.path.join(rb.FOLDER, f), encoding='utf-8').read() != text]
    t.ok(not stale, 'the answer keys and scores are what tools/make_reader_bench.py makes (%s)' % stale)
    bench, results, record = rb.load(), {}, os.environ.get('VS_READBENCH') == 'record'
    if not record: t.ok(sorted(bench) == sorted(maker.TUNES), 'bench.json has every tune, and nothing else')
    pg = t.page(b)
    for name in maker.TUNES:
        if not os.path.exists(os.path.join(rb.FOLDER, name + '.pdf')):
            t.ok(False, name + ': no PDF (make it with tools/make_reader_bench.py --pdf)'); continue
        got = pg.evaluate(READ, name)
        if 'fail' in got:
            t.ok(False, '%s: the reader broke (%s)' % (name, got['fail'])); continue
        now = {'refused': got['refused']} if 'refused' in got else rb.score(json.loads(made[name + '.key.json'])['notes'], got['notes'])
        was = bench.get(name)
        worse, better = rb.compare(now, was) if was else ([], ['new'])
        if was or not record: t.ok(was and not worse, 'never worse: %s%s' % (rb.line(name, now), ' · ' + ', '.join(worse) if worse else ''))
        if better: print('  note  %s is better than bench.json (%s)%s' % (name, ', '.join(better), '' if record else ': record it with VS_READBENCH=record'))
        results[name] = was if worse else now
    if record and len(results) == len(maker.TUNES):
        rb.save(results); print('  note  bench.json written')
    pg.close()
