"""Score a sheet music read against its answer key (Q88). Used by test_readbench.py; the tunes, their keys and the PDFs
come from tools/make_reader_bench.py and live in tests/fixtures/reader-bench/.

    from reader_bench import score
    score(key, notes)   key: an answer key's notes [[start, length, midi, syllable or null], ...]
                        notes: what the reader gave [{tick, len, midi, syl?}, ...]

Each number is how many of the key's notes (`of`) came back:
- pitch: the right pitches, in order (so one slip doesn't hide the rest)
- length: pitch and length right, in order
- time: pitch, length and start right
- words: syllables on the right note, out of `sung` (only where the tune has words; the hyphen isn't compared)
- extra: notes read that match no note in the key, by pitch in order (lower is better)
- stray: syllables read that aren't a word on its right note, such as a triplet's "3" taken for one (lower is better)

Lined up by the longest run of matches in order (a note may be left out on either side), as the Recon's evalseq.mjs did.
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
FOLDER = os.path.join(HERE, 'fixtures', 'reader-bench')
BENCH = os.path.join(FOLDER, 'bench.json')
MORE, LESS = ('pitch', 'length', 'time', 'words'), ('extra', 'stray')  # what must not drop, what must not grow


def best(a, b, worth):
    """the most that pairing a's notes with b's in order can be worth (0: not a pair)"""
    row = [0] * (len(b) + 1)
    for x in a:
        prev, row = row, [0]
        for j, y in enumerate(b):
            w = worth(x, y)
            row.append(max(prev[j + 1], row[j], prev[j] + w if w else 0))
    return row[-1]


def word(s): return (s or '').rstrip('-')


def score(key, notes):
    got = [(n['tick'], n['len'], n['midi'], n.get('syl')) for n in notes]
    pitch = best(key, got, lambda k, g: k[2] == g[2])
    out = {'of': len(key), 'pitch': pitch,
           'length': best(key, got, lambda k, g: k[1:3] == list(g[1:3])),
           'time': best(key, got, lambda k, g: k[:3] == list(g[:3])),
           'extra': len(got) - pitch, 'stray': sum(1 for g in got if g[3])}
    sung = sum(1 for k in key if k[3])
    if sung:
        # words are worth less than any pitch, so they only choose between line-ups that have the most pitches right
        w = len(key) + 1
        out['sung'] = sung
        out['words'] = best(key, got, lambda k, g: (k[2] == g[2]) * (w + (1 if k[3] and word(k[3]) == word(g[3]) else 0))) - w * pitch
        out['stray'] -= out['words']
    return out


def percent(r):
    """{'pitch': 98.0, ...}, the way MAINTAINING's table shows them"""
    out = {m: round(100 * r[m] / r['of'], 1) for m in ('pitch', 'length', 'time')}
    if 'words' in r: out['words'] = round(100 * r['words'] / r['sung'], 1)
    return out


def compare(now, was):
    """(worse, better): what moved from the recorded result, in words"""
    if 'refused' in now: return ([] if 'refused' in was else ['it read before and is now refused (%s)' % now['refused']]), []
    if 'refused' in was: return [], ['it was refused (%s) and now reads' % was['refused']]
    worse, better = [], []
    for m in MORE + LESS:
        if m not in was and m not in now: continue
        a, b = was.get(m, 0), now.get(m, 0)
        if a != b: (better if (b > a) == (m in MORE) else worse).append('%s %d, was %d' % (m, b, a))
    return worse, better


def line(name, r):
    if 'refused' in r: return '%-20s refused (%s)' % (name, r['refused'])
    p = percent(r)
    return '%-20s pitch %5.1f%%  + length %5.1f%%  + start %5.1f%%  words %s  extra %d  stray words %d  (%d notes)' % (
        name, p['pitch'], p['length'], p['time'], '%5.1f%%' % p['words'] if 'words' in p else '   -  ', r['extra'], r['stray'], r['of'])


def load():
    return json.load(open(BENCH, encoding='utf-8')) if os.path.exists(BENCH) else {}


def save(results):
    with open(BENCH, 'w', encoding='utf-8') as f:
        f.write('{\n' + ',\n'.join('%s: %s' % (json.dumps(n), json.dumps(r)) for n, r in results.items()) + '\n}\n')
