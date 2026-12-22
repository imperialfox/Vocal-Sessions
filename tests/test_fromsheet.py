"""Q75 · Songs: Song Hub Phase 2b. Time from the sheet, its section names, and Sheet music differs.

Made-up songs and prints only (the tests' own lyrics, tones and the Paper Boats score), no real music.
Parts (VS_FROMSHEET=labels,match,flow,differs,names,looks):
- labels: the label words both readers of lyrics share: "Verse 1-1" with or without brackets, Break, Solo, Guitar
  solo, Fade out, Pre-verse; a Capo line is never a section; a lyric line that starts with one of those words stays
- match: the matcher on its own (no times): every line on its own words; a chorus missing from the print or from the
  lyrics; a repeated chorus; ad-libs, contractions, syllables printed apart; a weak line is left alone; no words at
  all: by section names
- flow: the whole way through on a lined-up song: the row before and after lining up, in ⋯ and on Check timing; the
  preview's counts are what gets written; Cancel, Apply, one Undo; your own lines and a marker's never move
- differs: lines of yours more than half a second from the sheet: Keep mine (until the line-up changes), Use sheet,
  and one that can't pass another line
- names: the print's section names on the waveform's bar lane (Line and Song) and above the bars in Notes
- looks: 390 and 375, light and dark: nothing runs off the side; pictures in tests/output"""
import os, re
from harness import until, settle
from test_track import loaded
from test_waveform import ADD, LYR, OPEN, SETMK, LAUNCH_ARGS, level, no_side  # noqa: F401 (LAUNCH_ARGS: autoplay)
from test_melody import fresh, read_save
from test_hub import click_track, on

PARTS = set((os.environ.get('VS_FROMSHEET') or 'labels,match,flow,differs,names,looks').split(','))

# ---------- labels ----------
LABEL = "x=>{const r=readLabel(x);return r?[r.label,!!r.guess]:null}"


def labels(b, t):
    ok = t.ok
    pg = fresh(t, b)
    for x, want in [('Verse 1-1', 'Verse'), ('[Verse 1-1]', 'Verse'), ('Chorus 2-2', 'Chorus'), ('Break', 'Interlude'), ('Solo', 'Interlude'),
                    ('Guitar Solo', 'Interlude'), ('Fade Out', 'Outro'), ('Pre-Verse', 'Pre-chorus'), ('Pre-Chorus', 'Pre-chorus'), ('Bridge', 'Bridge')]:
        got = pg.evaluate("x=>{const r=readLabel(x);return r&&(r.label||r.kind)}", x)
        ok(got == want, f'“{x}” is read as {want} ({got})')
    ok(pg.evaluate("[readLabel('Capo 1'),readLabel('[Capo 1]')].every(r=>!r)"), 'Capo is never a label')
    B = pg.evaluate("x=>splitBlocks(x).map(b=>[b.label,b.lines||b.text])", "Capo 1\n\nVerse 1-1\nBreak the ice before the morning\nSolo flights across the bay\n\nBreak\n\nChorus\nHold on to the sound")
    flat = str(B)
    ok('Capo' not in flat and 'Break the ice before the morning' in flat and 'Solo flights across the bay' in flat,
       f'pasted lyrics: a Capo line is dropped, and a line that only starts with Break or Solo is still sung ({flat})')
    pg.close()


# ---------- the matcher ----------
# a print from text: one note a beat, "wa- ter" sings two notes; a line "[Name]" is a printed section name on a new bar
PUT = """async([id,text,names])=>{const n=[],secs=[],firsts=[];let k=0;
for(const l of text.split('\\n')){const m=l.match(/^\\[(.*)\\]$/);k=Math.ceil(k/4)*4;
 if(m){secs.push({bar:k/4,tick:k*480,name:m[1],kind:readLabel(m[1]).label});continue}
 if(!l.trim())continue;firsts.push(k*480);for(const w of l.trim().split(/\\s+/))n.push({tick:480*k++,len:400,midi:60+k%5,...(w==='_'?{}:{syl:w})})}
const N=Math.ceil(k/4)+1,bars=[];for(let b=0;b<N;b++)bars.push({tick:b*1920,len:1920,n:b+1});
await MELODY._put(id,{v:1,rev:1,at:Date.now(),tempo:120,time:[4,4],key:0,octave:0,shift:0,bars,notes:n,rests:[],anchors:[],loop:null,tempos:[{tick:0,bpm:120}],sections:names===false?undefined:secs,ug:{id:'78'}},0);
const sg=songById(id);sg.ext=Object.assign({},sg.ext,{melody:{ug:'78',at:5}});save();await MELODY._reloadAll();rerender();return firsts}"""
AT = "id=>{const r=SHEETTIME.match(songById(id));return [r.mode,r.at.map(x=>x&&x.tick)]}"
PRINT = """[Verse 1]
Morn- ing light on the har- bour wall
Count- ing boats as the tide comes in
[Chorus]
Hold on hold on to the sound
Car- ry me home when the lights go down
[Verse 2]
Pa- per maps and a bor- rowed coat
Some- bod- y's song on the ra- di- o
[Chorus]
Hold on hold on to the sound
Car- ry me home when the lights go down"""


def match(b, t):
    ok = t.ok
    pg = fresh(t, b)

    def go(lyr, pr, names=True):
        sid = pg.evaluate(ADD, ['Song', 'The Pretend Harbour', lyr]); settle(pg)
        f = pg.evaluate(PUT, [sid, pr, names])
        mode, at = pg.evaluate(AT, sid)
        # each lyric line's place as the number of the printed line it landed on ('?' when it's not the start of one)
        return mode, [None if x is None else f.index(x) if x in f else '?' for x in at]

    ALL = list(range(8))
    ok(go(LYR, PRINT) == ('words', ALL), 'every line lands on its own printed line')
    ok(go(LYR, PRINT, False) == ('words', ALL), 'and with no section names on the print')
    P = PRINT.split('\n')
    no1 = '\n'.join(P[:3] + P[6:])  # the print without the first chorus
    r = go(LYR, no1)
    ok(r == ('words', [0, 1, None, None, 2, 3, 4, 5]), f'a chorus missing from the print: its lines are left alone and the rest are right ({r})')
    L = LYR.split('\n\n')
    r = go('\n\n'.join([L[0], L[2], L[3]]), PRINT)
    ok(r == ('words', [0, 1, 4, 5, 6, 7]), f'a chorus missing from the lyrics: the last one takes its own place on the print ({r})')
    r = go('\n\n'.join(L[:3]), PRINT)
    ok(r == ('words', [0, 1, 2, 3, 4, 5]), f'the last chorus missing from the lyrics: nothing moves on ({r})')
    r = go('\n\n'.join(L + [L[1]]), PRINT + '\n' + '\n'.join(P[3:6]))
    ok(r == ('words', ALL + [8, 9]), f'a chorus sung three times: each in its own place ({r})')
    # ad-libs on the print, between lines and at the end of one
    r = go(LYR, PRINT.replace('Hold on hold on to the sound', 'oh oh yeah\nHold on hold on to the sound oh oh'))
    ok(r == ('words', [0, 1, 3, 4, 5, 6, 8, 9]), f'ad-libs only the print has don’t pull a line early ({r})')
    # contractions and spellings
    r = go("[Verse]\nI'll be walking down to the shore\nCannot find the harbour light\nGonna sail away tonight",
           "[Verse]\nI will be walk- in' down to the shore\nCan not find the har- bor light\nGoing to sail a- way to- night")
    ok(r == ('words', [0, 1, 2]), f'contractions, “walkin’” and other spellings still match ({r})')
    # syllables printed apart with no dash, as real prints do
    r = go(LYR, PRINT.replace('- ', ' '))
    ok(r == ('words', ALL), f'syllables printed apart with no dash are put back together ({r})')
    # a line the print sings with other words is left to be estimated
    r = go(LYR.replace('Counting boats as the tide comes in', 'Nobody knows where winter went'), PRINT)
    ok(r[1][1] is None and [x for i, x in enumerate(r[1]) if i != 1] == [0] + ALL[2:], f'a line that doesn’t match is left alone ({r})')
    # another song's lyrics altogether
    r = go("[Verse]\nSilver engines hum at dawn\nTwenty miles of empty road", PRINT)
    ok(r[1] == [None, None], f'a different song’s words match nothing ({r})')
    # no words: section names, in running order
    bare = re.sub(r'^(?!\[).*$', '_ _ _ _', PRINT, flags=re.M)
    r = go(LYR, bare)
    ok(r == ('names', [0, None, 2, None, 4, None, 6, None]), f'no words on the print: each section starts at its name’s first note ({r})')
    r = go(LYR, bare, False)
    ok(r == ('none', [None] * 8), 'no words and no names: nothing to time from')
    pg.close()


# ---------- a whole song, lined up ----------
BOATS = """[Verse 1]
Paper boats go down
The river home now

[Chorus]
I will wait by the waterside

[Verse 2]
Winter lights glow
Soft on the bay

[Chorus]
I will wait by the waterside
Still here I will wait"""
TICKS = [1920, 4320, 7680, 13440, 15360, 19200, 23040]  # each line's first note on the print
ANCH = "async([id,A])=>{const m=TRACK.meta(id);await MELODY.edit(id,{anchors:A.map(a=>Object.assign({dur:m.dur,size:m.size},a))});MELPLAY.mapChanged()}"
OFF = 0.5  # the track's first bar line


def sec(tick): return OFF + (tick / 480 * 60 / 92 if tick <= 19200 else 40 * 60 / 92 + (tick - 19200) / 480 * 60 / 84)


WANT = [round(sec(x), 3) for x in TICKS]
RAW = "id=>ckModel(songById(id)).raw.map(r=>r[0])"
SRC = "id=>{const sg=songById(id);return ckLines(sg).map(l=>ckSrc(sg,l))}"
TIMING = "id=>JSON.stringify(songById(id).timing||null)"
CHECK = "id=>go(()=>{U.tab='songs';U.view='ckCheck';U.songId=id;U.sheet=null;U.sd={}})"


def near(a, w, d=0.02): return a is not None and abs(a - w) <= d


def song(t, b, line_up=True, **kw):
    pg = fresh(t, b, **kw)
    sid = pg.evaluate(ADD, ['Paper Boats', 'The Pretend Harbour', BOATS]); settle(pg)
    pg.evaluate(OPEN, sid)
    pg.evaluate("id=>TRACK.expect(id)", sid)
    pg.set_input_files('#trackIn', click_track()); loaded(pg, sid)
    assert read_save(pg, 'score-paper-boats.pdf', sid)
    if line_up: pg.evaluate(ANCH, [sid, [{'tick': 0, 't': sec(0)}, {'tick': 19200, 't': sec(19200)}]])
    pg.evaluate(OPEN, sid); settle(pg)
    return pg, sid


def menu(pg, sid, view='notes'):
    """The song player's ⋯ menu, on the view that has the sheet's rows."""
    pg.evaluate("([id,v])=>TRACK.open(id,{view:v})", [sid, view]); on(pg, sid, view); settle(pg)
    pg.click('#barR [data-a=trkMenu]'); settle(pg)


def preview(pg): return until(pg, "U.sheet==='ckPrev'")


def apply(pg):
    pg.click('.pk-alert-btn[data-a="yes"]'); until(pg, "U.sheet!=='ckPrev'"); settle(pg)


def flow(b, t):
    ok = t.ok
    pg, sid = song(t, b, line_up=False)
    # before lining up: the row is a door to Line up, on both screens
    menu(pg, sid)
    ok(pg.locator('#layer [data-a=fsLineUp]').count() == 1 and pg.locator('[data-a=fsTime]').count() == 0, '⋯: before lining up, Time from the sheet leads to Line up')
    pg.click('#layer [data-a=fsLineUp]')
    ok(until(pg, "document.querySelector('[data-screen=\"VS-116\"]')"), 'it opens Line up with the track')
    pg.evaluate("closeSheet&&closeSheet()"); settle(pg)
    pg.evaluate(CHECK, sid); settle(pg)
    ok(pg.locator('#app [data-a=fsLineUp]').count() == 1, 'Check timing has the same door')
    pg.evaluate(ANCH, [sid, [{'tick': 0, 't': sec(0)}, {'tick': 19200, 't': sec(19200)}]])
    pg.evaluate(CHECK, sid); settle(pg)
    ok(pg.locator('#app [data-a=fsTime]').count() == 1, 'lined up: Check timing offers it')

    # an untimed song: preview first, and it says what gets written
    before = pg.evaluate(TIMING, sid)
    pg.click('#app [data-a=fsTime]')
    ok(preview(pg) and '4 sections and 7 lines get times from the sheet.' in pg.inner_text('#layer') and pg.evaluate(TIMING, sid) == before,
       f'the preview says how many, and nothing is written yet ({pg.inner_text("#layer")!r})')
    t.shot(pg, 'preview')
    pg.click('.pk-alert-btn[data-a="no"]'); until(pg, "!U.sheet")
    ok(pg.evaluate(TIMING, sid) == before, 'Cancel writes nothing')
    pg.click('#app [data-a=fsTime]'); preview(pg); apply(pg)
    R = pg.evaluate(RAW, sid)
    ok(all(near(r, w) for r, w in zip(R, WANT)), f'every line starts at its first sung word, through the line-up and the tempo change ({R} for {WANT})')
    ok(pg.evaluate(SRC, sid) == ['sheet'] * 7 and pg.evaluate("id=>ckModel(songById(id)).anch", sid) == [True] * 4, 'they’re kept as the sheet’s, with four section starts')
    ok(pg.evaluate("id=>CLOCK.undos(id)", sid) == 1, 'one Undo step')
    ok(pg.locator('#app .fsrow').count() == 0, 'nothing differs: the sheet’s own lines aren’t yours')
    n = pg.evaluate("window.__toasts.length")
    pg.click('#app [data-a=fsTime]'); settle(pg)
    ok(pg.evaluate("window.__toasts.slice(-1)[0]") == 'These lines already have the sheet’s times' and pg.evaluate("U.sheet") is None, 'again: nothing to change, so it only says so')
    pg.evaluate("id=>ckUndo(id)", sid); settle(pg)
    ok(pg.evaluate(TIMING, sid) == before, 'one Undo puts everything back')

    # lines of your own, and a marker's: they stay to the millisecond
    HAND = "([id,W])=>{const sg=songById(id),M=ckModel(sg),T=M.raw.map(r=>r.slice(0,2)),fix=T.map(()=>false);for(const [i,t] of W){T[i]=[t,null];fix[i]=true}return ckWrite(sg,{T,anch:M.anch,marks:M.marks,fix,flags:{est:false}},{source:'hand',lines:W.map(w=>w[0])})}"
    ok(pg.evaluate(HAND, [sid, [[1, 6.6], [4, 21.234]]]), '(two lines set by hand)')
    H = pg.evaluate(SRC, sid)
    ok(H[1] == 'hand' and H[4] == 'hand', f'they count as yours ({H})')
    b1 = pg.evaluate(TIMING, sid)
    menu(pg, sid); pg.click('#layer [data-a=fsTime]'); preview(pg)
    say = pg.inner_text('#layer')
    ok('5 lines get times from the sheet.' in say and '2 of yours stay as they are.' in say, f'⋯ › Time from the sheet: the preview counts yours apart ({say!r})')
    apply(pg)
    R, S = pg.evaluate(RAW, sid), pg.evaluate(SRC, sid)
    ok(R[1] == 6.6 and R[4] == 21.234 and S == ['sheet', 'hand', 'sheet', 'sheet', 'hand', 'sheet', 'sheet'], f'yours didn’t move, the other five are the sheet’s ({R} {S})')
    ok(all(near(R[i], WANT[i]) for i in (0, 2, 3, 5, 6)), 'and right')
    pg.evaluate("id=>ckUndo(id)", sid)
    ok(pg.evaluate(TIMING, sid) == b1, 'one Undo again')
    # a line of yours far out of place: the sheet's lines it leaves no room for are left out, never squeezed past it
    ok(pg.evaluate(HAND, [sid, [[1, 6.6], [4, 38.5]]]), '(line 5 set late by hand)')
    pg.evaluate("id=>SHEETTIME.time(id)", sid); preview(pg)
    say = pg.inner_text('#layer'); apply(pg)
    R, S = pg.evaluate(RAW, sid), pg.evaluate(SRC, sid)
    ok(R[4] == 38.5 and 'sheet' not in S[5:] and '2 lines didn’t match and stay estimated.' in say and '3 lines' in say,
       f'lines the sheet has before one of yours that comes first in the lyrics stay estimated ({S} {say!r})')
    F = pg.evaluate("id=>ckModel(songById(id)).T.map(r=>r[0])", sid)
    ok(all(a < c for a, c in zip(F, F[1:])), 'and every line is still in order')
    # a recording is going: not now
    pg.evaluate("rec={fake:1}"); pg.evaluate("id=>void SHEETTIME.time(id)", sid)
    ok(pg.evaluate("window.__toasts.slice(-1)[0]") == 'Finish the take first', 'not while a take is recording')
    pg.evaluate("rec=null")
    pg.close()

    # where it isn't offered
    pg = fresh(t, b)
    read_save(pg, 'score-paper-boats.pdf')
    ok(pg.evaluate("SHEETTIME.state('g_1')") == '', 'no track: nothing is offered')
    pg.close()


def differs(b, t):
    ok = t.ok
    pg, sid = song(t, b)
    HAND = "([id,W])=>{const sg=songById(id),M=ckModel(sg),T=M.raw.map(r=>r.slice(0,2)),fix=T.map(()=>false);for(const [i,t] of W){T[i]=[t,null];fix[i]=true}return ckWrite(sg,{T,anch:M.anch,marks:M.marks,fix,flags:{est:false}},{source:'hand',lines:W.map(w=>w[0])})}"
    W = [round(x, 2) for x in WANT]
    W[0] += 0.3; W[2] += 1.2; W[4] -= 0.9; W[5] = W[5] - 2.0
    pg.evaluate(HAND, [sid, [[i, w] for i, w in enumerate(W)]])
    pg.evaluate(CHECK, sid); settle(pg)
    rows = pg.evaluate("[...document.querySelectorAll('#app .fsrow')].map(r=>+r.dataset.i)")
    ok(rows == [2, 4, 5], f'Sheet music differs lists the lines more than half a second out ({rows})')
    txt = pg.inner_text('#app .fsrow[data-i="2"]')
    ok('I will wait by the waterside' in txt and 'Yours 0:12.1 · Sheet 0:10.9' in txt, f'with both times ({txt!r})')
    pg.locator('#app .fsrow').first.scroll_into_view_if_needed(); t.shot(pg, 'differs')
    was = pg.evaluate(RAW, sid)
    pg.click('#app [data-a=fsKeep][data-v="2"]'); settle(pg)
    R = pg.evaluate(RAW, sid)
    ok(pg.locator('#app .fsrow[data-i="2"]').count() == 0 and near(R[2], W[2], .001), 'Keep mine: the row goes and the time stays')
    ok(pg.evaluate(SRC, sid)[2] == 'hand', 'still yours')
    pg.reload(); until(pg, "typeof SHEETTIME!=='undefined'"); loadedOnce = until(pg, "id=>LINEUP.ready(id)", arg=sid)
    pg.evaluate(CHECK, sid); settle(pg)
    ok(loadedOnce and pg.locator('#app .fsrow').count() == 2, 'remembered after a reload')
    pg.click('#app [data-a=fsUse][data-v="4"]'); settle(pg)
    R, S = pg.evaluate(RAW, sid), pg.evaluate(SRC, sid)
    ok(near(R[4], WANT[4]) and S[4] == 'sheet' and pg.locator('#app .fsrow').count() == 1, f'Use sheet: the line takes the print’s time ({R[4]}, {S[4]})')
    ok(all(r == x for i, (r, x) in enumerate(zip(R, was)) if i != 4), 'and no other line moves')
    pg.evaluate("id=>ckUndo(id)", sid); settle(pg)
    ok(near(pg.evaluate(RAW, sid)[4], W[4], .001) and pg.locator('#app .fsrow').count() == 2, 'Undo puts yours back, and its row')
    # the line-up changes: the question is asked again
    pg.evaluate(ANCH, [sid, [{'tick': 0, 't': sec(0) + .05}, {'tick': 19200, 't': sec(19200) + .05}]])
    pg.evaluate(CHECK, sid); settle(pg)
    ok(pg.locator('#app .fsrow[data-i="2"]').count() == 1, 'after the line-up changes, a line you kept is asked about again')
    # one that would pass another of yours
    pg.evaluate(ANCH, [sid, [{'tick': 0, 't': sec(0) + 4}, {'tick': 19200, 't': sec(19200) + 4}]])
    pg.evaluate(CHECK, sid); settle(pg)
    b1 = pg.evaluate(TIMING, sid); pg.evaluate("(()=>{window.__toasts=[];const o=window.toast;window.toast=function(x){window.__toasts.push(x);return o.apply(this,arguments)}})()")
    pg.click('#app [data-a=fsUse][data-v="0"]'); settle(pg)
    msg = pg.evaluate("window.__toasts.slice(-1)[0]")
    ok(pg.evaluate(TIMING, sid) == b1 and str(msg).startswith('That would pass “The river'), f'a time past another line of yours is refused, and says which line ({msg!r})')
    pg.close()


TEXTS = """(()=>{window.__txt=[];const o=CanvasRenderingContext2D.prototype.fillText;CanvasRenderingContext2D.prototype.fillText=function(s,x,y){if(this.canvas.isConnected||1)window.__txt.push(String(s));return o.apply(this,arguments)}})()"""
KINDS = ['Intro', 'Verse 1-1', 'Chorus', 'Break', 'Verse 2', 'Pre-Verse', 'Guitar Solo', 'Chorus', 'Fade Out']


def names(b, t):
    ok = t.ok
    pg, sid = song(t, b)
    ok(pg.evaluate("id=>MELODY.sections(id).map(s=>s.name)", sid) == KINDS, 'the song keeps the print’s nine section names')
    pg.evaluate("id=>TRACK.open(id,{view:'notes'})", sid); on(pg, sid, 'notes'); settle(pg)
    for v in ('dots', 'sheet'):
        if pg.locator(f'#app [data-a=mpView][data-v={v}]').count(): pg.click(f'#app [data-a=mpView][data-v={v}]'); settle(pg)
        ok(until(pg, "document.querySelectorAll('#app .mpsec').length===9"), f'{v}: nine names above the bars')
        got = pg.evaluate("[...document.querySelectorAll('#app .mpsec')].map(e=>e.textContent)")
        ok(got == KINDS, f'{v}: in order ({got})')
        cut = pg.evaluate("[...document.querySelectorAll('#app .mpsec')].filter(e=>{const r=e.getBoundingClientRect();return r.right>innerWidth||r.left<0}).length")
        ok(cut == 0, f'{v}: none runs off the screen')
        t.shot(pg, 'notes-' + v)
    pg.evaluate(TEXTS)
    pg.evaluate("id=>TRACK.open(id,{view:'wave',level:1})", sid); on(pg, sid, 'wave'); settle(pg)
    for i, name, has in ((1, 'Line', True), (2, 'Song', True), (0, 'Phrase', False)):
        # it opens on Line, and the strip keeps its layer: that first drawing counts
        if i != 1: pg.evaluate("window.__txt=[]"); level(pg, i)
        pg.wait_for_timeout(300)
        T = ' '.join(pg.evaluate("window.__txt"))
        ok(('Verse 1-1' in T or 'Intro' in T) == has, f'{name}: the bar lane {"has" if has else "keeps to numbers, without"} the names')
        t.shot(pg, 'wave-' + name.lower())
    pg.close()


def looks(b, t):
    ok = t.ok
    for w, sc in ((390, 'light'), (390, 'dark'), (375, 'light'), (375, 'dark')):
        pg, sid = song(t, b, w=w, sc=sc)
        W = [round(x + (1.2 if i in (2, 5) else 0), 2) for i, x in enumerate(WANT)]
        pg.evaluate("([id,W])=>{const sg=songById(id),M=ckModel(sg);ckWrite(sg,{T:W.map(t=>[t,null]),anch:M.anch,marks:M.marks,fix:W.map(()=>true),flags:{est:false}},{source:'hand',lines:W.map((w,i)=>i)})}", [sid, W])
        pg.evaluate(CHECK, sid); settle(pg)
        box = pg.evaluate("[...document.querySelectorAll('#app .fsrow button')].map(e=>{const r=e.getBoundingClientRect();return [r.left,r.right]})")
        ok(no_side(pg) and len(box) == 4 and all(l >= 0 and r <= w for l, r in box), f'{w} {sc}: Check timing fits')
        t.shot(pg, f'check-{w}-{sc}', full_page=True)
        menu(pg, sid); ok(no_side(pg), f'{w} {sc}: ⋯ fits'); t.shot(pg, f'menu-{w}-{sc}')
        pg.evaluate("closeSheet()"); settle(pg); t.shot(pg, f'dots-{w}-{sc}')
        pg.evaluate("id=>TRACK.open(id,{view:'wave'})", sid); on(pg, sid, 'wave'); settle(pg)
        ok(no_side(pg), f'{w} {sc}: the song player fits')
        level(pg, 2); t.shot(pg, f'song-{w}-{sc}'); level(pg, 1); t.shot(pg, f'line-{w}-{sc}')
        pg.close()


def run(b, t):
    for name, fn in (('labels', labels), ('match', match), ('flow', flow), ('differs', differs), ('names', names), ('looks', looks)):
        if name in PARTS: fn(b, t)
