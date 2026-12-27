"""3.11: the shared springs (js/motion.js) and the lyrics page. One continuous page with no section cards; tapping a
section gives it a soft patch with Record, Takes and Marks while everything else dims and blurs with distance (at most
1.5 px, labels never blurred); tapping away or the same section again clears it; Reduce Motion means dim only; Recall
focuses from the label; the focus fades ease because the page is updated in place, not redrawn."""
from harness import with_song_practice, ready, HIDE, song_mode
from test_sections import LYR, ADD

# every lyric row's place, focus state and look, in reading order
ROWS = """()=>[...document.querySelectorAll('.sgsong .sgsec')].flatMap(s=>[...s.querySelectorAll('.sghead,.sgcue,.sgl,.sgnote')].map(e=>{
  const c=getComputedStyle(e),m=/blur\\(([\\d.]+)px\\)/.exec(c.filter);return {o:s.dataset.o,sel:s.classList.contains('sel'),
  label:e.classList.contains('sghead'),op:+c.opacity,blur:m?+m[1]:0}}))"""
BG = "o=>getComputedStyle(document.querySelector(`.sgsec[data-o='${o}']`)).backgroundColor"
CLEAR = 'rgba(0, 0, 0, 0)'


def open_song(t, b, **kw):
    pg = t.page(b, touch=True, data=with_song_practice(), **kw)
    pg.evaluate("U.tab='songs';render()")
    S = pg.evaluate(ADD, LYR)
    pg.wait_for_timeout(300)
    return pg, S


def run(b, t):
    ok = t.ok
    pg, S = open_song(t, b)
    o = S['o']
    sec = lambda x: f'.sgsec[data-o="{x}"]'

    # the shared springs
    m = pg.evaluate("""()=>({names:Object.keys(MOTION.SPRINGS),ease:MOTION.ease('nav'),gentle:MOTION.curve(.82,1.9).ms,
      nav:MOTION.curve(.86,2.2).ms,cap:MOTION.BLUR_MAX,speed:MOTION.speed(),off:document.documentElement.classList.contains('motion-off'),
      dur:getComputedStyle(document.documentElement).getPropertyValue('--dur-gentle').trim(),stag:[MOTION.stagger(2,'word'),MOTION.stagger(2,'row')]})""")
    ok(m['names'][:5] == ['gentle', 'nav', 'ripple', 'press', 'release'] and 'sheet' in m['names'] and m['ease'].startswith('linear('),
       "the shared springs (Q33 adds press and release; Q41 they're the parts kit's, with its own), as linear() easings")
    ok(m['nav'] < m['gentle'], 'the navigation spring is a little quicker than the gentle one')
    ok(m['cap'] == 1.5, 'distance blur is capped at 1.5 px')
    ok(m['speed'] == 0 and m['off'] and m['dur'] == '0ms', 'tests run with motion off, so nothing waits on a spring')
    ok(m['stag'] == [60, 90], 'staggers are 30 ms a word and 45 ms a row (MOTION.animate applies the speed, 3.13)')
    pg.evaluate("MOTION.setSpeed(4)")
    m2 = pg.evaluate("[localStorage.getItem('vocalMotion'),MOTION.dur('gentle')===MOTION.curve(.82,1.9).ms*4,MOTION.stagger(1,'word')]")
    ok(m2 == ['4', True, 30], 'slow motion multiplies every spring (staggers through MOTION.animate), and is kept on this device')
    pg.evaluate("MOTION.setSpeed(0)")
    ok(pg.evaluate("MOTION.blur(0)===0&&MOTION.blur(1)<MOTION.blur(3)&&MOTION.blur(9)===1.5&&MOTION.dim(1)>MOTION.dim(4)&&MOTION.dim(20)===.3"),
       'blur grows and opacity falls with distance, within their limits')

    # one continuous page
    ok(pg.locator('.sgsong .sgsec').count() == len(o) and all(pg.evaluate(BG, x) == CLEAR for x in o),
       'no section cards: sections have no background of their own')
    ok(pg.locator('.sgsong .sglab').count() == len(o), 'every section keeps its label')
    ok(pg.evaluate("getComputedStyle(document.querySelector('.sgsong .sgl')).fontSize") == pg.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--t-title3').trim()"), 'lyrics are Title 3 size (Q78)')
    rows = pg.evaluate(ROWS)
    ok(all(r['op'] == 1 and r['blur'] == 0 for r in rows), 'with nothing focused, nothing is dimmed or blurred')
    t.shot(pg, 'page')

    # focus a section
    keep = pg.evaluate_handle(f"document.querySelector('{sec(o[2])} .sgl')")
    pg.click(sec(o[2]) + ' .sgl >> nth=1'); pg.wait_for_timeout(150)
    ok(pg.evaluate("U.sSec") == o[2] and pg.evaluate(BG, o[2]) != CLEAR, 'tapping a section gives it a soft patch')
    ok(pg.evaluate(f"document.querySelector('{sec(o[2])}').getBoundingClientRect().width") > 300, 'the patch spans the page')
    btns = pg.locator(sec(o[2]) + ' .sgrecp button').all_inner_texts()
    ok(btns[-1].strip() == 'Marks' and pg.inner_text('#dock [data-a=sgRec]').startswith('Record '), 'its controls are Takes when there are any, then Marks, and the dock’s Record names it (Q96)')
    ok(pg.evaluate("(e)=>e.isConnected", keep), 'focusing updates the page in place, so the lines stay put and can ease')
    rows = pg.evaluate(ROWS)
    own = [r for r in rows if r['sel']]
    far = [r for r in rows if not r['sel'] and not r['label']]
    labels = [r for r in rows if not r['sel'] and r['label']]
    ok(own and all(r['op'] == 1 and r['blur'] == 0 for r in own), 'the focused section stays sharp')
    ok(far and all(r['op'] < 1 and 0 < r['blur'] <= 1.5 for r in far), 'every other line is dimmed and blurred, never past 1.5 px')
    ok(labels and all(r['blur'] == 0 and r['op'] < 1 for r in labels), 'other labels dim but never blur')
    idx = [i for i, r in enumerate(rows) if r['sel']]
    after = [r for r in rows[idx[-1] + 1:] if not r['label']]
    ok(all(after[i]['blur'] <= after[i + 1]['blur'] for i in range(len(after) - 1)) and after[0]['blur'] < after[-1]['blur'],
       'the blur grows with distance from the focused section')
    ok(min(r['op'] for r in far) >= 0.3, 'nothing fades below 0.3, so far lyrics stay recognisable')
    t.shot(pg, 'focused')

    # move it, then clear it
    pg.click(sec(o[4]) + ' .sglab'); pg.wait_for_timeout(150)
    ok(pg.evaluate("U.sSec") == o[4] and pg.locator('.sgsec.sel').count() == 1 and pg.locator('.sgrecp').count() == 1,
       'tapping another section moves the focus and its controls')
    pg.click(sec(o[4]) + ' .sglab'); pg.wait_for_timeout(150)
    ok(pg.evaluate("U.sSec") is None and all(r['op'] == 1 and r['blur'] == 0 for r in pg.evaluate(ROWS)),
       'tapping the same section again lets it melt back')
    ok('Tap a section to record it' in pg.inner_text('main'), 'the hint comes back when nothing is focused')
    pg.click(sec(o[1]) + ' .sglab'); pg.wait_for_timeout(150)
    ok('Tap a section to record it' not in pg.inner_text('main'), 'the hint goes while a section is focused')
    pg.click('main h1'); pg.wait_for_timeout(150)
    ok(pg.evaluate("U.sSec") is None and pg.locator('.sgsong.focused').count() == 0, 'tapping away clears the focus')

    # focus survives a redraw, without easing again
    pg.click(sec(o[1]) + ' .sglab'); pg.wait_for_timeout(150)
    pg.evaluate("rerender()")
    rows = pg.evaluate(ROWS)
    ok(pg.locator('.sgsec.sel').count() == 1 and any(r['blur'] > 0 for r in rows), 'the focus is kept when the screen redraws')

    # Marks: Annotate, at that section
    pg.evaluate("scrollTo(0,0)")
    pg.click(sec(o[1]) + ' [data-a=sgMarks]'); pg.wait_for_timeout(900)
    top = pg.evaluate(f"document.querySelector('{sec(o[1])}').getBoundingClientRect().top")
    ok(pg.evaluate("U.sEdit") == 'annotate' and pg.evaluate("U.sSec") is None and 0 < top < 260,
       'Marks opens the Marks side, scrolled to that section')
    ok(pg.evaluate("[...document.querySelectorAll('.sgsong .sgsec')].every(s=>getComputedStyle(s).backgroundColor==='rgba(0, 0, 0, 0)')"),
       'Annotate is the continuous page too')
    pg.click('[data-a=sgEditMode][data-v=lyrics]'); pg.wait_for_timeout(300)
    ok(pg.evaluate("getComputedStyle(document.querySelector('.lyred')).backgroundColor") != CLEAR,
       'the lyrics editor keeps each section’s words in a box')
    pg.click('[data-a=sgDone]'); pg.wait_for_timeout(300)

    # Recall: lines peek, labels focus
    song_mode(pg, 'recall'); pg.wait_for_timeout(400)
    pg.click('[data-a=sgHint][data-v="1"]'); pg.wait_for_timeout(200)
    pg.click(sec(o[2]) + ' .sgl >> nth=0'); pg.wait_for_timeout(200)
    ok(pg.evaluate("U.sSec") is None and pg.locator(sec(o[2]) + ' .sgl.peeking').count() == 1, 'in Recall, tapping a line peeks')
    pg.click(sec(o[2]) + ' .sglab'); pg.wait_for_timeout(200)
    ok(pg.evaluate("U.sSec") == o[2] and any(r['blur'] > 0 for r in pg.evaluate(ROWS)), 'in Recall, tapping a label focuses the section')
    t.shot(pg, 'recall-focused')
    pg.context.close()

    # Reduce Motion: dim only, no blur, no easing
    pg, S = open_song(t, b, init="try{localStorage.setItem('vocalMotion','1')}catch(e){}", ctx_args={'reduced_motion': 'reduce'})
    pg.click(f'.sgsec[data-o="{S["o"][3]}"] .sglab'); pg.wait_for_timeout(100)
    rows = pg.evaluate(ROWS)
    ok(all(r['blur'] == 0 for r in rows) and any(r['op'] < 1 for r in rows), 'with Reduce Motion, other sections dim but never blur')
    # 3.14: Reduce Motion no longer switches transitions off; changes fade over about 0.2 s and nothing moves or blurs
    ok(pg.evaluate("(()=>{const c=getComputedStyle(document.querySelector('.sgsong .sgl'));const d=c.transitionDuration.split(',').map(parseFloat),p=c.transitionProperty.split(',').map(x=>x.trim());return d.every(x=>x>0&&x<=0.25)&&p.includes('opacity')&&!p.includes('filter')&&!p.includes('transform')})()"),
       'with Reduce Motion, the focus changes with a short fade, no blur or movement')
    pg.context.close()

    # motion on: the focus eases on the gentle spring
    pg, S = open_song(t, b, init="try{localStorage.setItem('vocalMotion','1')}catch(e){}")
    ok(pg.evaluate("MOTION.on()") and pg.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--dur-gentle').trim()") != '0ms',
       'motion is on for everyone else')
    pg.click(f'.sgsec[data-o="{S["o"][0]}"] .sglab'); pg.wait_for_timeout(60)
    mid = pg.evaluate(f"+getComputedStyle(document.querySelector('.sgsec[data-o=\"{S['o'][5]}\"] .sgl')).opacity")
    pg.wait_for_timeout(900)
    end = pg.evaluate(f"+getComputedStyle(document.querySelector('.sgsec[data-o=\"{S['o'][5]}\"] .sgl')).opacity")
    ok(end < mid < 1, 'with motion on, the far lines fade gradually rather than snapping')
    pg.context.close()

    # every size, light and dark, with a section focused
    for w, h, name in [(390, 844, 'iphone'), (375, 667, 'small'), (852, 393, 'landscape'), (820, 1180, 'ipad'), (1440, 900, 'mac')]:
        for sc in ('light', 'dark'):
            pg, S = open_song(t, b, w=w, h=h, sc=sc)
            pg.click(f'.sgsec[data-o="{S["o"][1]}"] .sglab'); pg.wait_for_timeout(150)
            ov = pg.evaluate("document.documentElement.scrollWidth>innerWidth+1")
            pat = pg.evaluate(f"(()=>{{const s=document.querySelector('.sgsec[data-o=\"{S['o'][1]}\"]').getBoundingClientRect();return s.left>=0&&s.right<=innerWidth}})()")
            ok(not ov and pat and pg.locator('[data-a=sgRec]').count() == 1, f'{name} {sc}: focused page fits, with its controls')
            t.shot(pg, f'{name}-{sc}')
            pg.context.close()

    singas(b, t)
    hidden(b, t)


# 3.17 sing-as labels: a labelled word is a little column, the label above it, so labels never overlap the lyrics,
# each other or the line above, and only lines with a label get taller (Ivan's When I Was Your Man screenshot)
SING_LYR = ("[Verse]\nSaid our song on the radio\nBut it don't sound the same\nWhen our friends talk about you\n\n"
            "[Chorus]\nToo young too dumb to realise that I should have bought you flowers and held your hand\n"
            "Should have gave you all my hours when I had the chance\nNow my baby's dancing")
SING_ANN = """()=>{const s=songById(U.songId),a=s.sections[s.order[0].sid].ann,c=s.sections[s.order[1].sid].ann;
  a['0:0']={v:'sss-heyyyym'};a['0:1']={v:'aaaw'};a['0:2']={v:'sooong',nt:'Soft on the vowel'};
  a['1:3']={v:'doooo-n'};a['1:4']={v:'saaa-wnd'};
  c['0:0']={v:'tuuuu'};c['0:1']={v:'yuh-ng'};c['0:13']={v:'bi-'};c['0:14']={v:'bigge'};c['0:15']={v:'naaa-w'};
  c['2:0']={v:'naaa-w'};c['2:1']={v:'mah'};
  MARKS.fromAnn(s.sections[s.order[0].sid]);MARKS.fromAnn(s.sections[s.order[1].sid]);MARKS.setLayer('words');
  save();rerender();return s.order.map(x=>x.o)}"""
# every label, every word's own text and every mark, then any two that overlap
CLASH = """()=>{const R=e=>{const r=e.getBoundingClientRect();return {l:r.left,r:r.right,t:r.top,b:r.bottom,w:r.width}};
  const labs=[...document.querySelectorAll('#app .sgl .w .v')].filter(e=>getComputedStyle(e).display!=='none').map(e=>({k:'label '+e.textContent,...R(e)}));
  const words=[...document.querySelectorAll('#app .sgl .w')].map(w=>({k:'word '+w.textContent,...R(w.querySelector('.wt')||w)}));
  const marks=[...document.querySelectorAll('#app .sgl .m')].map(e=>({k:'mark',...R(e)}));
  const hit=(a,b)=>a.w>0&&b.w>0&&a.l<b.r-.5&&b.l<a.r-.5&&a.t<b.b-.5&&b.t<a.b-.5,out=[];
  labs.forEach((a,i)=>labs.slice(i+1).concat(words,marks).forEach(b=>{if(hit(a,b))out.push(a.k+' × '+b.k)}));
  return {n:labs.length,out}}"""
LINES = """()=>[...document.querySelectorAll('#app .sgl')].map(l=>({v:l.classList.contains('hasv'),h:l.getBoundingClientRect().height,
  fs:getComputedStyle(l).fontSize,wrap:l.classList.contains('wrap')}))"""


def hidden(b, t):
    """Q85: open lyrics edits are saved when the app is hidden, as one Undo step, with the timing moved once."""
    ok = t.ok
    pg, S = open_song(t, b)
    pg.evaluate("id=>go(()=>{U.tab='songs';U.view='lyr';U.songId=id;U.sEdit='lyrics'})", S['id'])
    pg.wait_for_selector('.lyred')
    # every line timed, so a second move would show
    pg.evaluate("(()=>{const s=songShown();s.timing=s.timing||{};s.timing.slots={};let n=0;s.order.forEach(x=>s.timing.slots[x.o]={anch:true,marks:[],lines:s.sections[x.sid].lines.map(()=>[++n*3,n*3+2])});SG.undo=[]})()")
    times = "JSON.stringify(Object.values(songShown().timing.slots).map(s=>s.lines))"
    t0 = pg.evaluate(times)
    typed = "document.querySelector('.lyred').lastElementChild.append(' zzkept')"
    kept = "localStorage.getItem('vocalTracker').includes('zzkept')"
    pg.evaluate(typed)
    ok(not pg.evaluate(kept), 'typed, and not saved yet')
    pg.evaluate(HIDE, True)
    ok(pg.evaluate(kept) and pg.evaluate("U.sEdit") == 'lyrics', 'hiding the app saves the lyrics being typed, with the editor still open')
    t1 = pg.evaluate(times)
    pg.evaluate("window.dispatchEvent(new Event('pagehide'))"); pg.evaluate(HIDE, False)
    ok(pg.evaluate("SG.undo.length") == 1 and t1 != t0 and pg.evaluate(times) == t1, 'coming back adds no second Undo step and moves no timing again')
    ok('zzkept' in pg.inner_text('.lyred >> nth=0'), 'and the words are still in the editor')
    # a section emptied and left
    pg.evaluate("document.querySelector('.lyred').textContent=''"); pg.evaluate(HIDE, True); pg.evaluate(HIDE, False)
    ok(pg.evaluate("SG.undo.length") == 2, 'an emptied section is one Undo step too')
    pg.evaluate("SG_ACT.sgUndo();rerender()")
    ok('zzkept' in pg.inner_text('.lyred >> nth=0'), 'and Undo brings its words back')
    pg.reload(); ready(pg)
    ok(pg.evaluate(kept), 'after a reload the typed words are there')
    pg.context.close()


def singas(b, t):
    ok = t.ok
    for w, h, name in [(375, 667, '375'), (390, 844, '390'), (852, 393, 'landscape'), (820, 1180, 'ipad')]:
        pg = t.page(b, w=w, h=h, touch=True, data=with_song_practice())
        pg.evaluate("U.tab='songs';render()")
        pg.evaluate(ADD, SING_LYR); pg.wait_for_timeout(200)
        pg.evaluate(SING_ANN); pg.wait_for_timeout(250)
        c = pg.evaluate(CLASH)
        ok(c['n'] == 12 and not c['out'], f'sing-as {name}: Practise, no label overlaps a lyric, a mark or another label {c["out"][:3]}')
        ls = pg.evaluate(LINES)
        # compared within one text size: each section's long lines can shrink its text (sgFit), and how much depends on the font
        by = {}
        for x in ls:
            if not x['wrap']: by.setdefault(x['fs'], {'p': [], 'v': []})['v' if x['v'] else 'p'].append(x['h'])
        grp = [g for g in by.values() if g['p']]
        ok(grp and all(max(g['p']) - min(g['p']) < 1 and all(h > max(g['p']) + 8 for h in g['v']) for g in grp),
           f'sing-as {name}: only lines with a label get taller')
        if name == '375':
            ok(any(x['wrap'] and x['v'] for x in ls), 'sing-as 375: the long chorus line wraps, labels and all')
            # the word sits under its label, centred, and the line's other words keep their baseline
            al = pg.evaluate("""()=>{const l=document.querySelector('#app .sgl'),w=l.querySelector('.w.hv'),v=w.querySelector('.v').getBoundingClientRect(),
              x=w.querySelector('.wt').getBoundingClientRect(),p=[...l.querySelectorAll('.w:not(.hv)')].find(q=>{const b=q.getBoundingClientRect();return b.top<x.bottom&&b.bottom>x.top}),r=document.createRange();
              r.selectNodeContents(p);const y=r.getBoundingClientRect();
              return [Math.abs((v.left+v.right)/2-(x.left+x.right)/2),v.bottom<=x.top+.5,Math.abs(y.bottom-x.bottom)]}""")
            ok(al[0] < 1.5 and al[1] and al[2] < 1.5, 'sing-as 375: the label sits centred above its word, and the words share a baseline')
            # the note marker sits beside its word, never under a label
            nt = pg.evaluate("""()=>{const m=document.querySelector('#app .sgl .m.nt'),w=m.previousElementSibling.querySelector('.wt');
              const a=m.getBoundingClientRect(),b=w.getBoundingClientRect();return [a.left>=b.right-.5,a.top<b.bottom&&a.bottom>b.top]}""")
            ok(nt[0] and nt[1], 'sing-as 375: the note marker sits next to its word')
            t.shot(pg, 'singas-practise')
        # Recall (Q03): only Phrasing's brackets, chains, breaths and Notes, so no labels; nothing moves between levels
        pg.evaluate("U.sMode='recall';U.sHint=1;rerender()"); pg.wait_for_timeout(250)
        before = pg.evaluate(LINES)
        c = pg.evaluate(CLASH)
        ok(c['n'] == 0 and not c['out'], f'sing-as {name}: Recall level 1 shows no labels, no overlaps')
        pg.evaluate("U.sHint=4;rerender()"); pg.wait_for_timeout(250)
        c = pg.evaluate(CLASH)
        # (a long wrapped line can re-break by a fraction of a pixel when letters are hidden, so those are left out)
        ok([round(x['h']) for x in pg.evaluate(LINES) if not x['wrap']] == [round(x['h']) for x in before if not x['wrap']],
           f'sing-as {name}: Recall keeps every unwrapped line where it was, from level 1 to 4')
        ok(not c['out'], f'sing-as {name}: Recall level 4, no overlaps')
        if name == '375': t.shot(pg, 'singas-recall')
        # Perform: bigger text, no labels, no extra height
        pg.evaluate("U.sMode='perform';U.sHint=0;rerender()"); pg.wait_for_timeout(250)
        c = pg.evaluate(CLASH)
        ls = pg.evaluate(LINES)
        ok(c['n'] == 0 and not c['out'], f'sing-as {name}: Perform hides the labels')
        if name == '375':
            by = {}
            for x in ls:
                if not x['wrap']: by.setdefault(x['fs'], []).append(x['h'])
            ok(by and all(max(v) - min(v) < 1.5 for v in by.values()), 'sing-as 375: in Perform, labelled lines are no taller than the rest')
        pg.evaluate("U.sMode='practise';rerender()"); pg.wait_for_timeout(200)
        # tap to focus still works on the new words, and keeps them in place
        pg.click('#app .sgsec:nth-of-type(2) .sglab'); pg.wait_for_timeout(200)
        c = pg.evaluate(CLASH)
        ok(pg.locator('#app .sgsec.sel').count() == 1 and not c['out'], f'sing-as {name}: focusing a section keeps the labels clear')
        pg.context.close()
    # dark mode at 375
    pg = t.page(b, w=375, h=667, sc='dark', touch=True, data=with_song_practice())
    pg.evaluate("U.tab='songs';render()"); pg.evaluate(ADD, SING_LYR); pg.wait_for_timeout(200); pg.evaluate(SING_ANN); pg.wait_for_timeout(250)
    ok(not pg.evaluate(CLASH)['out'], 'sing-as 375 dark: no overlaps')
    t.shot(pg, 'singas-dark')
    pg.context.close()
