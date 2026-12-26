"""Make the reader's answer keys (Q88): short made-up tunes with known right notes, engraved as PDFs by real notation
programs, so every change to the score reader can prove it helped and nothing got worse.

    python3 tools/make_reader_bench.py           writes each tune's MusicXML (and LilyPond source) and its answer key
    python3 tools/make_reader_bench.py --pdf     the same, then engraves every PDF again
    python3 tools/make_reader_bench.py --pdf triplet fingering     engraves only those files

Everything goes to tests/fixtures/reader-bench/ and is committed, so the tests need none of the programs below. Every
tune, word and title here is made up: no real music.

Engraving needs (only on the machine that remakes the PDFs):
- MuseScore 3.6.2, for its Leland, Bravura and Petaluma: the AppImage from github.com/musescore/MuseScore/releases/tag/v3.6.2
- MuseScore Studio 4.5.2, for the files ending -ms4: the AppImage from the same place, tag v4.5.2
- LilyPond 2.24: apt install lilypond
Unpack an AppImage with `./<file>.AppImage --appimage-extract` and point MSCORE3 and MSCORE4 at its
squashfs-root/AppRun; LILYPOND defaults to `lilypond`. With no screen (DISPLAY not set), MuseScore is run under
`xvfb-run`. A PDF made by another version can read differently: look at bench.json's numbers before committing one.
After remaking a PDF, run `python3 tests/run.py readbench`.

An answer key (<name>.key.json) is worked out here from the tune itself, never from a reader:
    {"title", "ticks": 480 to a beat, "notes": [[start, length, midi, syllable or null], ...]}
A tied note is one note; the pitch is the one that sounds; in a chord it's the top note. A syllable ends in "-" when the
word carries on, as the app keeps it.

How a tune is written: a list of bars, each a string of notes "pitch:length", or (options, string).
- length: w h q e s (whole to 16th), "." for dotted, "t" after it for a triplet's note
- "r:q" a rest; "A4:q~" tied to the next note; "C5+A4:q" a chord, the tune first; "G4:e^3" a fingering number
- options: key (sharps positive), time (n, d), pickup, br (a new line starts here)
- "clef:F" or "clef:G" before a note: the clef changes there (Q89)
Words: one per struck note, "-" at the end when the word carries on, "_" for a note that holds the syllable before.
"""
import json, os, re, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), 'tests', 'fixtures', 'reader-bench')
DIV = 12   # MusicXML divisions to a quarter note
TPB = 480  # the app's ticks to a beat
STEP = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)
LEN = {'w': (48, 'whole', '1'), 'h': (24, 'half', '2'), 'q': (12, 'quarter', '4'), 'e': (6, 'eighth', '8'), 's': (3, '16th', '16')}

PLAIN = [
    dict(key=1, time=(4, 4)), 'D4:q G4:q A4:q B4:q', 'C5:h A4:h', 'B4:q. A4:e G4:q E4:q', 'D4:h. r:q',
    dict(br=1), 'E4:e F#4:e G4:q A4:h', 'B4:e A4:e G4:e F#4:e E4:q G4:q', 'A4:h D5:h', 'B4:w', 'G4:q C5:q B4:q. A4:e',
    dict(br=1), 'F#4:h r:h', 'G4:e A4:e B4:e C5:e D5:q C#5:q', 'D5:q. E5:e D5:q B4:q', 'A4:q F#4:q D4:q r:q', 'G4:w',
]
PLAIN_WORDS = ('low lamps are lit on har- bour walls we go down slow- ly by the sil- ver sea turn- ing home the bells '
               'ring out and all the boats come in o- ver the qui- et wa- ter now').split()
TRIPLET = [
    dict(key=-1, time=(4, 4)), 'F4:q A4:q C5:h', 'A4:et Bb4:et C5:et D5:q C5:q A4:q', 'G4:q Bb4:q A4:h', 'F4:q G4:et A4:et Bb4:et A4:q G4:q',
    dict(br=1), 'F4:h. r:q', 'C5:et Bb4:et A4:et G4:q A4:et G4:et F4:et E4:q', 'F4:q A4:q G4:q E4:q', 'D4:h G4:q r:q',
    dict(br=1), 'E4:q F4:q G4:et A4:et Bb4:et C5:q', 'D5:q C5:q A4:q. G4:e', 'F4:w',
]
KEYS = [
    dict(key=-2, time=(4, 4)), 'Bb4:q D5:q C5:q A4:q', 'G4:h Eb5:h', dict(key=2), 'D5:q C#5:q B4:q F#4:q', 'G4:h F#4:q r:q',
    dict(br=1), 'E4:q F#4:q G4:q A4:q', 'C#5:h D5:h', dict(key=-3), 'C5:q Bb4:q Ab4:q G4:q', 'Eb5:h Bb4:h', 'Ab4:q F4:q Eb4:h',
    dict(br=1), 'G4:q Ab4:q Bb4:q Eb4:q', dict(key=3), 'C#5:q B4:q A4:q G#4:q', 'F#4:h E4:h', 'A4:w',
]
TIES = [
    dict(key=0, time=(4, 4)), 'E4:q G4:q A4:h', 'G4:q E4:q D4:h~', 'D4:q E4:q C4:h', 'G4:q A4:q C5:h~',
    dict(br=1), 'C5:h B4:q A4:q', 'G4:h. E4:q', 'A4:e B4:e C5:q D5:h', 'E5:w~',
    dict(br=1), 'E5:q D5:q C5:q A4:q', 'G4:h E4:q~ E4:e D4:e', 'E4:q G4:q D4:q. B3:e', 'C4:w',
]
CHORDS = [
    dict(key=1, time=(4, 4)), 'D4:q G4:q B4+G4:q D5+B4:q', 'C5+A4:h A4:h', 'B4+G4:q. A4:e G4:q E4:q', 'D4:h. r:q',
    dict(br=1), 'E4:e F#4:e G4:q A4+F#4:h', 'B4:e A4:e G4:e F#4:e E4:q G4:q', 'A4:h D5+B4+G4:h', 'B4+G4:w',
    dict(br=1), 'G4:q C5+E4:q B4:q. A4:e', 'F#4:h r:h', 'G4:e A4:e B4+G4:e C5+A4:e D5+B4:q B4:q', 'A4:q F#4:q D4:q r:q', 'G4:w',
]
METER = [
    dict(key=2, time=(4, 4), pickup=1), 'A4:q', 'D5:q. C#5:e B4:q A4:q', 'F#4:h G4:h', 'A4:h. r:q',
    dict(time=(3, 4)), 'B4:q A4:q G4:q', 'F#4:h E4:q',
    dict(br=1), 'D4:q F#4:q A4:q', 'G4:h.', dict(time=(2, 4)), 'E4:q F#4:q', dict(time=(4, 4)), 'G4:q B4:q A4:q C#5:q', 'D5:h B4:h',
    dict(br=1), 'A4:q G4:e F#4:e E4:q F#4:q', dict(time=(3, 4)), 'G4:q E4:q C#4:q', 'D4:h.',
]
HELD = [
    dict(key=-1, time=(4, 4)), 'C4:q F4:q G4:q A4:q', 'Bb4:h A4:q G4:q', 'A4:q. G4:e F4:h', 'G4:e A4:e Bb4:q C5:h',
    dict(br=1), 'D5:q C5:e Bb4:e A4:h', 'G4:q A4:q F4:q r:q', 'C5:h~ C5:q Bb4:q', 'A4:q G4:q F4:h',
    dict(br=1), 'E4:q F4:q G4:e A4:e G4:q', 'A4:q Bb4:q C5:q D5:q', 'C5:h G4:h', 'F4:w',
]
HELD_WORDS = ('un- der the lan- tern _ _ light _ we wan- _ der- ing sing- _ _ _ a- long _ stay _ till the morn- _ ing '
              'o- pens the win- dow _ _ to _ day').split()
FINGERS = [
    dict(key=0, time=(4, 4)), 'C4:q^1 E4:q^3 G4:q^5 E4:q', 'r:e D4:e^2 E4:e^3 F4:e^4 G4:h', 'A4:q^4 G4:q^3 F4:q^2 D4:q', 'r:e E4:e F4:e^3 G4:e A4:q^5 G4:q',
    dict(br=1), 'C5:h^5 A4:h^3', 'r:e B4:e A4:e^3 G4:e F4:q E4:q', 'D4:q^2 F4:q^3 A4:q^5 F4:q^3', 'G4:h. r:q',
    dict(br=1), 'E4:e^3 F4:e G4:e A4:e^3 G4:q E4:q', 'r:e A4:e G4:e^3 F4:e E4:h', 'D4:q^2 G4:q^5 F4:q D4:q^3', 'C4:w^1',
]
# Q89 clefs that change in the middle of a bar, at a bar line and over a line break; a key taken away in the middle of a
# line (naturals only) and one that changes at a line break (printed at the end of the line before)
CLEFS = [
    dict(key=2, time=(4, 4)), 'D4:q F#4:q A4:q F#4:q', 'E4:q C#4:q clef:F A3:q F#3:q', 'G3:h E3:h', 'clef:G D4:q E4:q F#4:h',
    dict(br=1), 'G4:q F#4:q E4:q C#4:q', dict(key=0), 'F4:q G4:q A4:q C5:q', 'B4:h F4:h', 'E4:q clef:F C4:q B3:q F3:q',
    dict(br=1, key=-2), 'Bb3:q A3:q G3:q Eb3:q', 'F3:h clef:G D4:h', 'Eb4:q F4:q Bb4:h', 'Bb4:w',
]
# the Recon's tune (25 Dec 2026): a pickup, a triplet, accidentals, ties and a key and time change mid-line in one, its
# lines broken by MuseScore itself (which puts no tie over a break: tie-over-line is the tune for that)
FULL = [
    dict(key=-3, time=(4, 4), pickup=1), 'Bb3:q', 'Eb4:q. F4:e G4:q Ab4:q', 'Bb4:h G4:q r:q', 'C5:e Bb4:e Ab4:e G4:e F4:q F#4:q', 'G4:w',
    'Eb4:et F4:et G4:et Ab4:q A4:q Ab4:q', 'C5:h~ C5:e D5:e Eb5:q', 'D5:q B4:q B4:e Bb4:e Ab4:s G4:s F4:e', 'G4:h. r:q', 'F4:h Bb4:h~',
    'Bb4:q r:e G4:e Eb4:h', dict(key=3, time=(3, 4)), 'A4:q C#5:q E5:q', 'F#5:h G#5:q', 'A5:h.~', 'A5:q r:q r:q', 'A3:q C#4:q B3:q', 'C#6:h.',
]
FULL_WORDS = 'sun day lan tern riv er o pen win dow gar den sil ver mor ning'.split() * 3
G, G8, F = ('G', 2, 0), ('G', 2, -1), ('F', 4, 0)

# name: title, tune, and how it's engraved. shift: the tune moved by whole octaves; staves: two accompaniment staves under it
TUNES = {
    'plain': dict(title='Harbour Walls', tune=PLAIN, words=PLAIN_WORDS, tempo=92),
    'triplet': dict(title='Three Small Bells', tune=TRIPLET, tempo=88),
    'key-change': dict(title='Window to Window', tune=KEYS, tempo=100),
    'tie-over-line': dict(title='Long Way Over', tune=TIES, tempo=84),
    'bass-clef': dict(title='Harbour Walls Low', tune=PLAIN, words=PLAIN_WORDS, tempo=92, shift=-1, clef=F),
    'treble-8vb': dict(title='Harbour Walls Tenor', tune=PLAIN, words=PLAIN_WORDS, tempo=92, shift=-1, clef=G8),
    'chords': dict(title='Two Lamps', tune=CHORDS, tempo=92),
    'time-change': dict(title='Uneven Stairs', tune=METER, tempo=104),
    'held-syllable': dict(title='Under the Lantern', tune=HELD, words=HELD_WORDS, tempo=80),
    'fingering': dict(title='Five Fingers', tune=FINGERS, tempo=96),
    'clef-change': dict(title='Two Ladders', tune=CLEFS, tempo=90),
    'full': dict(title='Lantern Test', tune=FULL, words=FULL_WORDS, tempo=96),
    'plain-bravura': dict(like='plain', font='Bravura'),
    'plain-petaluma': dict(like='plain', font='Petaluma'),
    'plain-three-staves': dict(like='plain', staves=True),
    'plain-lilypond': dict(like='plain', by='lilypond'),
    'plain-ms4': dict(like='plain', by='mscore4'),
    'triplet-ms4': dict(like='triplet', by='mscore4'),
}


def tune(name):
    o = TUNES[name]
    return dict(TUNES[o['like']], **o) if 'like' in o else dict(o)


def bars(song):
    """[(options, [(names, divisions, type, dots, triplet part, tied on, finger)])], each bar checked against its time"""
    out, opt, time = [], {}, None
    for x in song:
        if isinstance(x, dict):
            opt = dict(opt, **x); continue
        time = opt.get('time', time); evs = []
        for w in x.split():
            if w.startswith('clef:'):
                opt = dict(opt, clefs=dict(opt.get('clefs', {}), **{str(len(evs)): {'F': F, 'G': G}[w[5:]]})); continue
            m = re.fullmatch(r'([A-Gr#b0-9+]+):([whqes])(\.?)(t?)(~?)(?:\^(\d))?', w)
            assert m, w
            d = LEN[m[2]][0]; d = d * 3 // 2 if m[3] else d * 2 // 3 if m[4] else d
            evs.append([m[1].split('+'), d, m[2], m[3], m[4], bool(m[5]), m[6]])
        k = [i for i, e in enumerate(evs) if e[4]]  # triplets: every three in a row are one group
        assert len(k) % 3 == 0, x
        for j, i in enumerate(k): evs[i][4] = 'start mid stop'.split()[j % 3]
        assert opt.get('pickup') or sum(e[1] for e in evs) == time[0] * 48 // time[1], x
        out.append((opt, evs)); opt = {}
    return out


def pitch(n, shift=0):
    """(midi, letter, alter, octave)"""
    alter, octave = n.count('#') - n[1:].count('b'), int(n[-1]) + shift
    return 12 * (octave + 1) + STEP[n[0]] + alter, n[0], alter, octave


def key(o):
    """the answer key: what the tune says, with no reader involved"""
    notes, tick, tied, words = [], 0, False, iter(o.get('words') or [])
    for _, evs in bars(o['tune']):
        for names, d, _, _, _, tie, _ in evs:
            n = d * TPB // DIV
            if names != ['r']:
                m = max(pitch(x, o.get('shift', 0))[0] for x in names)
                assert m == pitch(names[0], o.get('shift', 0))[0], 'the tune is the chord\'s first and top note: %s' % names
                if tied:
                    assert notes[-1][2] == m; notes[-1][1] += n
                else:
                    w = next(words, None); notes.append([tick, n, m, None if w == '_' else w])
                tied = tie
            tick += n
    return dict(title=o['title'], ticks=TPB, notes=notes)


def stack(n):
    """a triad under a note, for the accompaniment staff"""
    i = 'CDEFGAB'.index(n[0]); o = int(n[-1])
    return ['CDEFGAB'[(i + d) % 7] + str(o - 1 + (i + d) // 7) for d in (0, 2, 4)]


def part(pid, o, shift=0, clef=G, chords=False, voice=True):
    x = ['<part id="%s">' % pid]; tied = False; words = iter((o.get('words') or []) if voice else [])
    before = ''
    for i, (at, evs) in enumerate(bars(o['tune'])):
        x.append('<measure number="%d"%s>' % (i + (0 if bars(o['tune'])[0][0].get('pickup') else 1), ' implicit="yes"' if at.get('pickup') else ''))
        if at.get('br'): x.append('<print new-system="yes"/>')
        a = '<divisions>%d</divisions>' % DIV if i == 0 else ''
        if 'key' in at: a += '<key><fifths>%d</fifths></key>' % at['key']
        if 'time' in at: a += '<time><beats>%d</beats><beat-type>%d</beat-type></time>' % at['time']
        if i == 0: a += '<clef><sign>%s</sign><line>%d</line>%s</clef>' % (clef[0], clef[1], '<clef-octave-change>%d</clef-octave-change>' % clef[2] if clef[2] else '')
        if a: x.append('<attributes>%s</attributes>' % a)
        if i == 0 and voice:
            x.append('<direction placement="above"><direction-type><metronome><beat-unit>quarter</beat-unit><per-minute>%d</per-minute></metronome></direction-type><sound tempo="%d"/></direction>' % (o['tempo'], o['tempo']))
        for j, (names, d, ln, dot, tup, tie, finger) in enumerate(evs):
            if str(j) in at.get('clefs', {}): x.append('<attributes><clef><sign>%s</sign><line>%d</line></clef></attributes>' % at['clefs'][str(j)][:2])
            for c, n in enumerate(stack(names[0]) if chords and names != ['r'] else names):
                s = '<note>' + ('<chord/>' if c else ''); note = n != 'r'
                if note:
                    _, step, alter, octave = pitch(n, shift)
                    s += '<pitch><step>%s</step>%s<octave>%d</octave></pitch>' % (step, '<alter>%d</alter>' % alter if alter else '', octave)
                else: s += '<rest/>'
                s += '<duration>%d</duration>' % d
                if note and tied: s += '<tie type="stop"/>'
                if note and tie: s += '<tie type="start"/>'
                s += '<voice>1</voice><type>%s</type>%s' % (LEN[ln][1], '<dot/>' if dot else '')
                if tup: s += '<time-modification><actual-notes>3</actual-notes><normal-notes>2</normal-notes></time-modification>'
                nt = '<tied type="stop"/>' if note and tied else ''
                if note and tie: nt += '<tied type="start"/>'
                if not c and tup == 'start': nt += '<tuplet type="start" bracket="no"/>'
                if not c and tup == 'stop': nt += '<tuplet type="stop"/>'
                if not c and finger and voice: nt += '<technical><fingering>%s</fingering></technical>' % finger
                if nt: s += '<notations>%s</notations>' % nt
                if note and not tied and not c:
                    w = next(words, None)
                    if w and w != '_':
                        on = w.endswith('-'); syl = ('middle' if on else 'end') if before else ('begin' if on else 'single')
                        s += '<lyric number="1"><syllabic>%s</syllabic><text>%s</text></lyric>' % (syl, w.rstrip('-')); before = on
                x.append(s + '</note>')
            if names != ['r']: tied = tie
        x.append('</measure>')
    return '\n'.join(x + ['</part>'])


def musicxml(o):
    ps = [('P1', 'Voice', part('P1', o, o.get('shift', 0), o.get('clef', G)))]
    if o.get('staves'):
        ps += [('P2', 'Right hand', part('P2', o, chords=True, voice=False)), ('P3', 'Left hand', part('P3', o, -2, F, voice=False))]
    names = ''.join('<score-part id="%s"><part-name>%s</part-name></score-part>' % p[:2] for p in ps)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<score-partwise version="3.1"><work><work-title>%s</work-title></work><part-list>%s</part-list>\n%s\n</score-partwise>\n'
            % (o['title'], names, '\n'.join(p[2] for p in ps)))


def lilypond(o):
    """one voice and its words, in LilyPond's own language (no triplets or fingering: only the plain tune needs it)"""
    majors = {-3: 'ees', -2: 'bes', -1: 'f', 0: 'c', 1: 'g', 2: 'd', 3: 'a'}
    m = []
    for at, evs in bars(o['tune']):
        assert not any(e[4] or e[6] or len(e[0]) > 1 for e in evs)
        s = '\\break ' if at.get('br') else ''
        if 'key' in at: s += '\\key %s \\major ' % majors[at['key']]
        if 'time' in at: s += '\\time %d/%d ' % at['time']
        for names, d, ln, dot, _, tie, _ in evs:
            if names == ['r']: p = 'r'
            else:
                _, step, alter, octave = pitch(names[0], o.get('shift', 0))
                p = step.lower() + ('is' * alter if alter > 0 else 'es' * -alter) + ("'" * (octave - 3) if octave > 3 else ',' * (3 - octave))
            s += p + LEN[ln][2] + dot + ('~' if tie else '') + ' '
        m.append('  ' + s + '|')
    words = ' '.join(w[:-1] + ' --' if w.endswith('-') else w for w in o['words'])
    return ('\\version "2.24.0"\n\\header { title = "%s" tagline = ##f }\nmelody = \\absolute {\n  \\clef treble \\tempo 4 = %d\n%s\n}\nwords = \\lyricmode { %s }\n'
            '\\score { << \\new Voice = "v" \\melody \\new Lyrics \\lyricsto "v" \\words >> \\layout { } }\n' % (o['title'], o['tempo'], '\n'.join(m), words))


def files():
    """every file made here from the tunes alone: {file name: text}"""
    out = {}
    for name in TUNES:
        o = tune(name)
        out[name + '.key.json'] = json.dumps(key(o), ensure_ascii=False, separators=(',', ':')).replace('"notes":[', '"notes":[\n').replace('],[', '],\n[') + '\n'
        if o.get('by') == 'lilypond': out[name + '.ly'] = lilypond(o)
        else: out[name + '.musicxml'] = musicxml(o)
    return out


def run(cmd, screen=False):
    if screen and not os.environ.get('DISPLAY'): cmd = ['xvfb-run', '-a'] + cmd
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
    if r.returncode: raise SystemExit('%s failed:\n%s' % (cmd, (r.stdout + r.stderr)[-1500:]))


def engrave(name):
    o = tune(name); by = o.get('by', 'mscore3'); src = os.path.join(OUT, name); pdf = src + '.pdf'
    with tempfile.TemporaryDirectory() as tmp:
        made = os.path.join(tmp, 'made.pdf')
        if by == 'lilypond':
            run([os.environ.get('LILYPOND', 'lilypond'), '-s', '-dno-point-and-click', '-o', made[:-4], src + '.ly'])
        else:
            var = {'mscore3': 'MSCORE3', 'mscore4': 'MSCORE4'}[by]
            if var not in os.environ: raise SystemExit('Set %s to that MuseScore (see the top of this file) to make %s.pdf' % (var, name))
            app, score = os.environ[var], src + '.musicxml'
            if o.get('font'):
                # the music font: a style file given with -S didn't take in 3.6.2, so it goes in the score's own style
                mid = os.path.join(tmp, 'score.mscx'); run([app, '-o', mid, score], True)
                text = open(mid, encoding='utf-8').read(); assert '<Style>' in text
                text = re.sub(r'\s*<musicalSymbolFont>[^<]*</musicalSymbolFont>', '', text)
                open(mid, 'w', encoding='utf-8').write(text.replace('<Style>', '<Style><musicalSymbolFont>%s</musicalSymbolFont>' % o['font'], 1)); score = mid
            run([app, '-o', made, score], True)
        shutil.copyfile(made, pdf)
    print('engraved', name, os.path.getsize(pdf) // 1024, 'KB')


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if a != '--pdf']
    unknown = [a for a in args if a not in TUNES]
    if unknown: raise SystemExit('Unknown: %s. Choose from: %s' % (', '.join(unknown), ', '.join(TUNES)))
    os.makedirs(OUT, exist_ok=True)
    for f, text in files().items(): open(os.path.join(OUT, f), 'w', encoding='utf-8').write(text)
    print('wrote', len(TUNES), 'tunes and answer keys')
    if '--pdf' in sys.argv:
        for name in args or TUNES: engrave(name)
