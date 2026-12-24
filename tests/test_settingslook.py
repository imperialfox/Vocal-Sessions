"""Q80 Settings, the Marks guide, the Changelog and the small sheets in the new look: Recall's line to try, Storage's
bar in the song colours, each mark in its layer's colour, the changelog's red line with blue links, alerts whose red
means deleting and whose buttons stay on one line, and text at 4.5:1 on all of them, light and dark."""
from harness import until
from test_sessionlook import BG, TOKEN
from test_songslook import LOW

PAGE = "k=>go(()=>{U.tab='settings';U.view='set';U.setPg=k})"
GUIDE = "k=>go(()=>{U.tab='settings';U.view='guide';U.gPg=k})"
# every alert that opens from a plain state: its sheet, what it's about, and whether its button deletes something
ALERTS = [('delEx', 'x_own', True), ('delSong', 'g_1', True), ('coachDel', '', True), ('clearRec', '', True), ('resetMonth', '', True),
          ('sgLenUnlink', 'g_1', False), ('melBig', '', False), ('melReplace', '', True), ('melPrintsDel', '', True)]


def pages(b, t):
    ok = t.ok
    pg = t.page(b)
    pg.evaluate(PAGE, 'recall'); pg.wait_for_timeout(150)
    ink = "getComputedStyle(document.querySelector('.trypeek span')).color"
    ok(pg.evaluate(ink) == 'rgba(0, 0, 0, 0)', 'Recall has a hidden line to try')
    pg.click('#app [data-a=peekLen][data-v="1"]'); pg.click('#app [data-a=peekTry]')
    ok(until(pg, f"{ink}!=='rgba(0, 0, 0, 0)'"), 'a tap shows it')
    ok(until(pg, f"{ink}==='rgba(0, 0, 0, 0)'", 4000), 'and it hides again after the length picked')
    pg.evaluate(PAGE, 'storage'); pg.wait_for_timeout(150)
    ok(pg.evaluate("SET.sizes().map(s=>s.c).join()") == 'var(--marigold),var(--sky),var(--teal),var(--lilac),var(--pink)', 'Storage’s bar is in the song colours')
    pg.evaluate(GUIDE, 'home'); pg.wait_for_timeout(150)
    bad = pg.evaluate("()=>[...document.querySelectorAll('#app .gdrow[data-v]')].filter(r=>r.dataset.v!=='how'&&!r.querySelector('.gdg').classList.contains(mkCol(r.dataset.v))).map(r=>r.dataset.v)")
    ok(not bad and pg.locator('#app .gdg.c-sky').count() > 3, f'each mark’s tile is in its layer’s colour ({bad})')
    pg.evaluate("go(()=>{U.tab='settings';U.view='log'})"); pg.evaluate("void fetchChangelog()"); until(pg, "document.querySelectorAll('#app .tl-item').length>5", 10000)
    ok(pg.evaluate(BG, '#app .tl-badge') == pg.evaluate(TOKEN, 'today'), 'the changelog’s line and dots are red')
    ok(pg.evaluate("getComputedStyle(document.querySelector('#app .tl-more')).color") == pg.evaluate(TOKEN, 'accent'), 'and its links stay blue')
    pg.context.close()


def alerts(b, t):
    ok = t.ok
    for w, sc in ((320, 'light'), (390, 'dark')):
        pg = t.page(b, w=w, h=700, sc=sc)
        pri, red = pg.evaluate(TOKEN, 'pri'), pg.evaluate(TOKEN, 'danger')
        bad = []
        for s, k, deletes in ALERTS:
            pg.evaluate("([s,k])=>{U.songId='g_1';U.sd={k};U.sheet=s;U.sheetK=k;renderSheet()}", [s, k])
            if not until(pg, "!!document.querySelector('.pk-alert.pk-on')", 3000): bad.append(s + ' didn’t open'); continue
            got = pg.evaluate("""()=>{const a=[...document.querySelectorAll('.pk-alert.pk-on')].pop();return [...a.querySelectorAll('.pk-alert-btn')].map(x=>{
              const r=document.createRange();r.selectNodeContents(x);const q=r.getBoundingClientRect(),e=x.getBoundingClientRect();
              return {t:x.textContent,c:getComputedStyle(x).backgroundColor,lines:Math.round(q.height/20),pad:Math.min(q.left-e.left,e.right-q.right)}})}""")
            main = got[-1]
            if main['c'] != (red if deletes else pri): bad.append(f"{s}: {main['t']} is {main['c']}")
            bad += [f"{s}: {x['t']} {x['lines']} lines, {x['pad']:.0f} from its edge" for x in got if x['lines'] > 1 or x['pad'] < 8]
            pg.evaluate("closeSheet()"); until(pg, "!document.querySelector('.pk-alert')", 3000)
        ok(not bad, f'{w} {sc}: red deletes, navy doesn’t, and every button’s words fit on one line ({bad})')
        pg.context.close()


def contrast(b, t):
    ok = t.ok
    for sc in ('light', 'dark'):
        pg = t.page(b, sc=sc); low, seen = [], 0
        def read(sel='#app'):
            nonlocal seen
            pg.wait_for_timeout(120); r = pg.evaluate(LOW, sel); seen += r[0]; low.extend(r[1])
        pg.evaluate("go(()=>{U.tab='settings';U.view=null})"); read()
        for k in ('backup', 'storage', 'recall', 'coach', 'voice', 'player', 'appear', 'access'): pg.evaluate(PAGE, k); read()
        low[:] = [x for x in low if 'Let the river' not in x]  # Recall's line to try is hidden on purpose
        for k in ('home', 'how', 'pitch', 'breath', 'vowel', 'vibrato', 'note'): pg.evaluate(GUIDE, k); read()
        pg.evaluate("go(()=>{U.tab='settings';U.view='log'})"); pg.evaluate("void fetchChangelog()"); until(pg, "document.querySelectorAll('#app .tl-item').length>5", 10000); read()
        ok(seen > 300 and not low, f'{sc}: every word in Settings, the guide and the changelog is at least 4.5:1 ({seen} read; {sorted(set(low))[:14]})')
        pg.context.close()


def run(b, t):
    pages(b, t)
    alerts(b, t)
    contrast(b, t)
