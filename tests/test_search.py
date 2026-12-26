"""3.22 Search (Q01): Search, the tab bar's fifth tab (Q77, D24; before it, a circle beside the bar; iPad: the last tab of
the top capsule; Mac: a row at the top of the sidebar), and the search page: recent searches and pinned songs before
typing, then the best match, the kinds as chips, and Songs, Lyrics, Exercises, Sessions and Takes, grouped, with "Show
all", updated in place as you type, and every result opening the right place (and Back returning to the results)."""
import os, datetime as dt
from harness import with_song_practice, iso, now, until
from test_songs import LYR, ADD
from test_batch12 import wav_take

LAUNCH_ARGS = ['--autoplay-policy=no-user-gesture-required']
TODAY = "go(()=>{U.tab='today';U.view=null})"
OPEN = "FIND.open()"
GROUPS = "[...document.querySelectorAll('#flist [data-fg]')].map(g=>g.dataset.fg)"
ROWS = "g=>[...document.querySelectorAll('#flist [data-fg=\"'+g+'\"] .frow')].map(r=>r.innerText.replace(/\\s+/g,' ').trim())"
# what's on screen overlapping: two rectangles
# a stand-in for the iPhone keyboard (as the parts kit's own check does): the visible area ends at h
KB_FAKE = """window.__kb=(h)=>{Object.defineProperty(window,'visualViewport',{configurable:true,value:{width:innerWidth,height:h,offsetTop:0,offsetLeft:0,scale:1,addEventListener(){},removeEventListener(){}}});dispatchEvent(new Event('resize'))}"""
HIT = """([a,b])=>{const x=document.querySelector(a),y=document.querySelector(b);if(!x||!y)return null;const r=x.getBoundingClientRect(),s=y.getBoundingClientRect();
 return !(r.right<=s.left||s.right<=r.left||r.bottom<=s.top||s.bottom<=r.top)}"""


def data():
    d = with_song_practice()
    d['songSessions'][0]['how'] = ['Warm', 'Free']
    d['sessions'][1]['howNote'] = 'breath felt shorter than usual'
    d['sessions'][2]['xn'] = {'rung': {'w': ['Jaw open'], 't': 'jaw tight at the top'}}
    return d


def seed(pg):
    """Two songs with lyrics (River Song pinned), and two takes on River Song: one renamed, one with a comment."""
    pg.evaluate(ADD, ['River Song', 'Sam Example', LYR]); pg.wait_for_timeout(200)
    pg.evaluate(ADD, ['Kitchen Radio', '', 'Verse\nTurn the dial and sing along\nHumming on the counter top']); pg.wait_for_timeout(200)
    rid = pg.evaluate("D.songs.find(s=>s.name==='River Song').id")
    pg.evaluate("id=>{songById(id).pinned=true;save()}", rid)
    pg.evaluate(wav_take(6), ['ka', rid, None, 30])
    pg.evaluate(wav_take(6), ['kb', rid, None, 10])
    pg.evaluate("id=>{songById(id).takeNotes={ka:{name:'Harbour runs'},kb:{comments:[{t:2.5,text:'pitchy on the bridge'}]}};save()}", rid)
    pg.evaluate(TODAY); pg.wait_for_timeout(200)
    return rid


def typed(pg, q):
    pg.fill('#fq', q); pg.wait_for_timeout(120)


FTAB = '#dock .pk-tab[data-v=find]'
# where the field sits against the tab bar, and what the dock shows
DOCK = """(()=>{const d=document.getElementById('dock'),f=d.querySelector('.findrow'),l=f.querySelector('.pk-search-field').getBoundingClientRect(),b=d.querySelector('.pk-tabbar').getBoundingClientRect();
 return {open:f.classList.contains('pk-searching'),inert:f.inert,op:+getComputedStyle(f.querySelector('.pk-search-field')).opacity,gap:b.top-l.bottom,l:l.left-b.left,r:b.right-l.right,bar:b.bottom,barIn:d.querySelector('.pk-tabbar').inert}})()"""


def tab(b, t):
    """Q77 (D24): Search is the tab bar's fifth tab, and its field sits just above the bar."""
    ok = t.ok
    pg = t.page(b, w=390, h=844, data=data())
    seed(pg)
    for v in ('today', 'history', 'songs', 'exercises', 'settings'):
        pg.evaluate("v=>go(()=>{U.tab=v;U.view=null})", v); pg.wait_for_timeout(150)
        c = pg.locator(FTAB)
        ok(c.count() == 1 and c.inner_text().strip() == 'Search' and pg.locator('#dock .scirc').count() == 0, f'{v}: Search is a tab, and there is no circle')
        lay = pg.evaluate("[...document.querySelectorAll('#dock .pk-tab')].map(x=>{const r=x.getBoundingClientRect();return [Math.round(r.width),r.height]})")
        ok(len(lay) == 5 and max(w for w, h in lay) - min(w for w, h in lay) <= 1 and min(h for w, h in lay) >= 44, f'{v}: five equal tabs, 44 pt or taller ({lay})')
        ok(pg.evaluate(DOCK)['inert'] and pg.evaluate(DOCK)['op'] == 0, f'{v}: its field is hidden and out of reach')
        ok(pg.evaluate("document.documentElement.scrollWidth<=innerWidth"), f'{v}: nothing scrolls sideways')
    # a pushed page keeps the tab bar, so it keeps Search too
    # (Q32: an exercise's Summary has the pattern player's dock instead, so its History tab is checked)
    pg.evaluate("go(()=>{U.tab='exercises';U.view='ex';U.exId='rung';U.exTab='history';U.prevTab='exercises'})"); pg.wait_for_timeout(150)
    ok(pg.locator(FTAB).count() == 1, 'an exercise page keeps the Search tab')
    pg.evaluate("scrollTo(0,0)"); pg.wait_for_timeout(200)
    pg.evaluate(TODAY); pg.wait_for_timeout(150)
    # opening it
    rest = pg.evaluate(DOCK)['bar']
    pg.evaluate("window.__bar=document.querySelector('#dock .pk-tabbar')")
    pg.click(FTAB)
    ok(until(pg, "U.tab==='find'&&!U.view"), 'tapping the tab opens Search')
    ok(until(pg, "document.activeElement&&document.activeElement.id==='fq'"), 'with its field focused')
    ok(until(pg, f"{DOCK}.op===1"), 'the field appears')
    until(pg, f"Math.abs({DOCK}.l)<1.5")  # the pressed bar is a little bigger until it settles
    st = pg.evaluate(DOCK)
    ok(st['open'] and not st['inert'] and not st['barIn'] and 6 <= st['gap'] <= 16 and abs(st['l']) < 1.5 and abs(st['r']) < 1.5 and abs(st['bar'] - rest) < 0.6,
       f'just above the tab bar, as wide as it; the bar stays where it was and in reach ({st})')
    ok(pg.evaluate("window.__bar===document.querySelector('#dock .pk-tabbar')") and pg.locator(FTAB + '.on[aria-current=page]').count() == 1
       and pg.locator('#dock .pk-tab.on').count() == 1, 'the bar is the same one (its highlight travels), with Search picked')
    ok(pg.locator('#app #fq, #app [data-a=findCancel], #dock [data-a=findClose]').count() == 0, 'no second field at the top, no Cancel and no ✕')
    ok(pg.locator('#app h1').inner_text() == 'Search', 'the page above keeps its title')
    pg.evaluate("scrollTo(0,600)"); pg.wait_for_timeout(300)
    ok(pg.locator('#dock .pk-folded').count() == 0, 'on Search the tab bar never shrinks')
    pg.evaluate("scrollTo(0,0)")
    t.shot(pg, 'empty')
    # another tab leaves it, and Search keeps what was typed (as it does on iPad and Mac)
    typed(pg, 'river')
    ok('River Song' in pg.inner_text('#flist'), 'typing searches')
    pg.click('#dock .pk-tab[data-v=today]')
    ok(until(pg, "U.tab==='today'&&!U.view") and until(pg, f"{DOCK}.op===0"), 'another tab leaves Search, and the field goes')
    ok(pg.evaluate("document.activeElement.id") != 'fq' and pg.locator('#dock .pk-tab.on[data-v=today]').count() == 1 and pg.evaluate(DOCK)['inert'],
       'the keyboard is put away, the hidden field out of reach and Today marked')
    pg.click(FTAB); until(pg, "U.tab==='find'")
    ok(pg.input_value('#fq') == 'river' and 'River Song' in pg.inner_text('#flist'), 'coming back, the search is still there')
    # a page opened from the results keeps Search marked
    pg.evaluate("go(()=>{U.tab='find';U.view='ex';U.exId='rung';U.exTab='history'})"); pg.wait_for_timeout(200)
    ok(pg.locator(FTAB + '.on').count() == 1 and pg.evaluate(DOCK)['inert'], 'a page opened from Search keeps Search marked, without the field')
    # the keyboard (parts kit 1.2): the field rides right above it (Q93), and the results get room at their bottom
    pg.evaluate("go(()=>{U.tab='songs';U.view=null})"); pg.wait_for_timeout(150)
    pg.click(FTAB); until(pg, "document.activeElement&&document.activeElement.id==='fq'")
    typed(pg, 'e')
    rest = pg.evaluate("document.querySelector('#dock .findrow').getBoundingClientRect().bottom")
    pg.evaluate(KB_FAKE); pg.evaluate("__kb(innerHeight-336)"); pg.wait_for_timeout(150)
    k = pg.evaluate("""(()=>{const d=document.querySelector('#dock .findrow').getBoundingClientRect(),m=getComputedStyle(document.getElementById('app'));
      return {bot:d.bottom,kb:getComputedStyle(document.documentElement).getPropertyValue('--pk-kb').trim(),pad:parseFloat(m.paddingBottom),top:innerHeight-336}})()""")
    ok(abs(k['bot'] - k['top']) < 1 and k['kb'] not in ('', '0px') and k['pad'] > 118 + float(k['kb'][:-2]) - 1,
       f'with the keyboard up, the field sits right above it and the results get that much more room ({k})')
    pg.evaluate("scrollTo(0,document.body.scrollHeight)"); pg.wait_for_timeout(200)
    ok(pg.evaluate("(()=>{const r=[...document.querySelectorAll('#flist .frow,#flist .row')].pop();if(!r)return true;return r.getBoundingClientRect().bottom<=document.querySelector('#dock .pk-search-field').getBoundingClientRect().top+1})()"),
       'scrolled to the bottom, the last result clears the lifted field')
    pg.evaluate("__kb(innerHeight)"); pg.wait_for_timeout(150)
    ok(abs(pg.evaluate("document.querySelector('#dock .findrow').getBoundingClientRect().bottom") - rest) < 1 and pg.evaluate("U.tab") == 'find',
       'the keyboard going brings the field back down, with Search still open')
    pg.evaluate("delete window.visualViewport;dispatchEvent(new Event('resize'))")
    pg.evaluate("scrollTo(0,0)")
    # Cmd/Ctrl+F, and Cmd/Ctrl+5
    for key in ('Meta+f', 'Meta+5'):
        pg.evaluate(TODAY); pg.wait_for_timeout(200)
        pg.evaluate("document.activeElement&&document.activeElement.blur()"); pg.keyboard.press(key); pg.wait_for_timeout(250)
        ok(pg.evaluate("U.tab") == 'find' and pg.evaluate("document.activeElement.id") == 'fq', f'{key} opens Search')
    # the Songs list keeps its own filter, in its own field
    pg.evaluate("go(()=>{U.tab='songs';U.view=null})"); pg.wait_for_timeout(200)
    pg.click('#app #sgqi'); pg.wait_for_timeout(250)
    ok(pg.evaluate("U.sFocus") and pg.evaluate("document.activeElement.id") == 'sgqi' and pg.evaluate("U.tab") == 'songs'
       and pg.evaluate("document.querySelector('#sgqi').placeholder") == 'Search songs', 'the Songs list’s own field filters the list where it is (Q77)')
    fq0 = pg.evaluate("U.fq")
    pg.fill('#sgqi', 'zzzz'); pg.wait_for_timeout(150)
    ok(pg.evaluate("U.sq") == 'zzzz' and pg.evaluate("U.fq") == fq0, 'typing there filters Songs, not Search')
    pg.evaluate("endSearch()"); pg.wait_for_timeout(150)
    pg.context.close()


def kinds(b, t):
    """Q77: the best match first, and the kinds of result as chips."""
    ok = t.ok
    pg = t.page(b, w=390, h=844, data=data())
    rid = seed(pg)
    pg.evaluate(OPEN); pg.wait_for_timeout(250)
    CH = "[...document.querySelectorAll('#flist .fkinds button')].map(x=>x.innerText.trim()+(x.classList.contains('on')?'*':''))"
    typed(pg, 'river')
    ch = pg.evaluate(CH)
    ok(ch[0] == 'All*' and ch[1].startswith('Songs 1') and len(ch) >= 3, f'the kinds found, each with its count, All picked ({ch})')
    ok(pg.inner_text('#flist .fbest b') == 'River Song' and pg.locator('#flist .fbest voice-ribbon[place=songHit]').get_attribute('of') == rid,
       'the best match is a card with the song’s ribbon')
    btn = pg.evaluate("[...document.querySelectorAll('#flist .fbtns button')].map(x=>x.innerText.trim())")
    ok(btn == ['Open', 'Latest take'], f'with Open and Latest take, and no Player without a track ({btn})')
    k = pg.locator('#flist .fkinds button').last.get_attribute('data-v')
    pg.click(f'#flist .fkinds [data-v={k}]'); pg.wait_for_timeout(150)
    ok(pg.evaluate(GROUPS) == [k] and pg.locator('#flist .fbest').count() == 0 and pg.evaluate("U.tab") == 'find', f'a kind’s chip shows only that kind ({k})')
    ok(pg.locator(f'#flist [data-fg={k}] .frow').count() == pg.evaluate("k=>FIND.find('river')[k]", k), 'all of it')
    pg.click('#flist .fkinds [data-v=all]'); pg.wait_for_timeout(150)
    ok(len(pg.evaluate(GROUPS)) > 1 and pg.locator('#flist .fbest').count() == 1, 'All shows every kind again')
    pg.click(f'#flist .fkinds [data-v={k}]'); typed(pg, 'elmwood')
    ok(pg.evaluate(CH)[0] == 'All*', 'a new search starts at All')
    ok(pg.locator('#flist .fbest').count() == 0, 'a search with no song or exercise by that name has no best match')
    typed(pg, 'river'); pg.evaluate("document.activeElement.blur()")
    pg.click('#flist .fbtns [data-a=findTake]'); until(pg, "U.view==='sgtake'")
    ok(pg.evaluate("U.songId") == rid and pg.evaluate("TAKE.state().open") == 'kb', 'Latest take opens the song’s newest take')
    pg.evaluate(OPEN); pg.wait_for_timeout(250); typed(pg, 'river'); pg.evaluate("document.activeElement.blur()")
    pg.click('#flist .fbtns .main'); until(pg, "U.view==='lyr'")
    ok(pg.evaluate("U.songId") == rid, 'Open opens the song')
    pg.evaluate("TRACK.has=()=>true"); pg.evaluate(OPEN); pg.wait_for_timeout(250); typed(pg, 'river'); pg.evaluate("document.activeElement.blur()")
    ok(pg.locator('#flist .fbtns [data-a=findTrack]').count() == 1, 'with a track, Player is there too')
    pg.context.close()
    pg = t.page(b, w=390, h=844, data=data())
    seed(pg); pg.evaluate(OPEN); pg.wait_for_timeout(250); typed(pg, 'hinge'); pg.evaluate("document.activeElement.blur()")
    nm = pg.inner_text('#flist .fbest b')
    ok(nm == 'Squeaky hinge', f'an exercise by its name is the best match when no song is ({nm})')
    pg.click('#flist .fbtns .main')
    ok(until(pg, "U.view==='ex'&&U.exId==='hinge'"), 'and Open opens its page')
    pg.context.close()


def groups(b, t):
    ok = t.ok
    pg = t.page(b, w=390, h=844, data=data())
    seed(pg)
    pg.evaluate(OPEN); pg.wait_for_timeout(250)
    typed(pg, 'river')
    ok(pg.evaluate(GROUPS)[:1] == ['songs'] and any(r.startswith('River Song') for r in pg.evaluate(ROWS, 'songs')), 'Songs: by title')
    typed(pg, 'sam example')
    ok(any('River Song' in r and 'Sam Example' in r for r in pg.evaluate(ROWS, 'songs')), 'Songs: by artist')
    typed(pg, 'elmwood')
    ly = pg.evaluate(ROWS, 'lyrics')
    ok(ly and 'Racing rain down Elmwood Lane' in ly[0] and 'River Song · Verse 1' in ly[0], f'Lyrics: the line, then “Song · Section” ({ly})')
    ok(pg.locator('#flist [data-fg=lyrics] mark.sgmk').count() >= 1, 'with the match highlighted')
    typed(pg, 'elmwod')
    ok(any('Elmwood' in r for r in pg.evaluate(ROWS, 'lyrics')), 'a small typo still finds it (the Songs list’s forgiving matching)')
    typed(pg, 'ELMWOOD lane')
    ok(any('Elmwood' in r for r in pg.evaluate(ROWS, 'lyrics')), 'case and word order don’t matter')
    typed(pg, 'humming')
    g = pg.evaluate(GROUPS)
    ok(any(r.startswith('Humming') for r in pg.evaluate(ROWS, 'exercises')), 'Exercises: by name')
    ok('lyrics' in g and g.index('lyrics') < g.index('exercises'), f'groups keep their order: Songs, Lyrics, Exercises, Sessions, Takes ({g})')
    typed(pg, 'motorboat')
    ex = pg.evaluate(ROWS, 'exercises')
    ok(ex and ex[0].startswith('Lip bubbling') and 'About ·' in ex[0] and 'motorboat' in ex[0], f'Exercises: by their write-up, saying which part matched ({ex})')
    typed(pg, 'shorter than usual')
    se = pg.evaluate(ROWS, 'sessions')
    ok(len(se) == 1 and 'breath felt shorter' in se[0], f'Sessions: by their note ({se})')
    typed(pg, 'jaw tight')
    se = pg.evaluate(ROWS, 'sessions')
    ok(len(se) == 1 and 'Singing on the rung: Jaw open' in se[0], f'Sessions: by an exercise’s note, naming the exercise ({se})')
    typed(pg, 'free')
    se = pg.evaluate(ROWS, 'sessions')
    ok(len(se) == 1 and 'Song practice' in se[0], f'Sessions: by a feedback word, song practice included ({se})')
    typed(pg, 'harbour runs')
    tk = pg.evaluate(ROWS, 'takes')
    ok(len(tk) == 1 and tk[0].startswith('Harbour runs') and 'River Song · Take 1 · ' in tk[0], f'Takes: a renamed take, then “Song · Take n · when” ({tk})')
    typed(pg, 'pitchy')
    tk = pg.evaluate(ROWS, 'takes')
    ok(len(tk) == 1 and 'pitchy on the bridge' in tk[0] and '· 0:02' in tk[0], f'Takes: a comment, with its time ({tk})')
    typed(pg, 'zzqxv')
    ok('No results for “zzqxv”' in pg.inner_text('#flist'), 'no results says so')
    typed(pg, '   ')
    ok(pg.locator('#flist [data-fg]').count() == 0, 'spaces alone search nothing')
    # Show all expands in place
    typed(pg, 'the')
    rows = pg.evaluate("FIND.find('the')")
    n = rows['lyrics']
    ok(n > 4, f'“the” finds several lyric lines ({n})')
    ok(pg.locator('#flist [data-fg=lyrics] .frow').count() == 3 and f'Show all {n}' in pg.inner_text('#flist [data-fg=lyrics] .fmore'), 'a group shows its top three, then “Show all n”')
    pg.click('#flist [data-fg=lyrics] .fmore')
    until(pg, "!document.querySelector('#flist [data-fg=lyrics] .fmore')")  # Q22: waits for it, not a fixed 150 ms
    ok(pg.locator('#flist [data-fg=lyrics] .frow').count() == n and pg.locator('#flist [data-fg=lyrics] .fmore').count() == 0 and pg.evaluate("U.tab") == 'find',
       'Show all expands it in place')
    t.shot(pg, 'results')
    # typing keeps the same field (and keyboard), only the results redraw
    pg.fill('#fq', ''); pg.click('#fq')
    pg.evaluate("document.getElementById('fq').__keep=1")
    pg.keyboard.type('kitch', delay=30); pg.wait_for_timeout(100)
    ok(pg.evaluate("document.getElementById('fq').__keep===1&&document.activeElement.id==='fq'"), 'typing redraws only the results, so the keyboard stays up')
    ok(any(r.startswith('Kitchen Radio') for r in pg.evaluate(ROWS, 'songs')), 'and results follow each letter')
    ok(pg.locator('#flist [data-fg=lyrics] .fmore').count() == 0 and pg.evaluate("U.fAll") == [], 'a new search starts with its groups closed again')
    pg.context.close()


def recents(b, t):
    ok = t.ok
    pg = t.page(b, w=390, h=844, data=data())
    seed(pg)
    pg.evaluate(OPEN); pg.wait_for_timeout(250)
    ok('pinned songs' in pg.inner_text('#flist').lower() and pg.locator('#flist .frow[data-k]').count() == 1, 'before typing: pinned songs')
    typed(pg, 'elmwood'); pg.keyboard.press('Enter'); pg.wait_for_timeout(150)
    ok(pg.evaluate("document.activeElement.id") != 'fq', 'Enter puts the keyboard away')
    typed(pg, 'humming'); pg.click('#flist [data-fg=exercises] .frow >> nth=0'); pg.wait_for_timeout(300)
    pg.click('#barL [data-a=exBack]'); pg.wait_for_timeout(300)
    typed(pg, '')
    rc = pg.evaluate("[...document.querySelectorAll('#flist .recent .rtxt2')].map(r=>r.innerText.trim())")
    ok(rc == ['humming', 'elmwood'], f'Enter and tapping a result both save the search, newest first ({rc})')
    ok('findRecent' in pg.evaluate("localStorage.getItem('vocalSongPrefs')") and 'findRecent' not in pg.evaluate("localStorage.getItem('vocalTracker')"),
       'recent searches stay on this device (not in the saved data that backups carry)')
    pg.click('#flist [data-a=findRecent][data-v=elmwood]'); pg.wait_for_timeout(150)
    ok(pg.input_value('#fq') == 'elmwood' and any('Elmwood' in r for r in pg.evaluate(ROWS, 'lyrics')), 'tapping a recent search runs it')
    typed(pg, '')
    pg.click('#flist [data-a=findRmRecent][data-v=elmwood]'); pg.wait_for_timeout(150)
    ok(pg.evaluate("FIND.recents()") == ['humming'], 'the ✕ removes one')
    pg.click('#flist [data-a=findClearRecent]'); pg.wait_for_timeout(150)
    ok(pg.evaluate("FIND.recents()") == [] and pg.locator('#flist .recent').count() == 0, 'Clear removes them all')
    pg.evaluate("D.songs.forEach(s=>s.pinned=false);save();rerender()"); pg.wait_for_timeout(150)
    ok('Search your songs, lyrics, exercises and sessions.' in pg.inner_text('#flist'), 'with nothing to show yet, a line says what it searches')
    # the clear button and Escape (the field's above the tab bar, with no Cancel; iPad and Mac keep theirs, in wide)
    pg.click('#fq'); typed(pg, 'river')
    ok(pg.locator('#dock .pk-search-field .sclear').is_visible(), 'the clear button shows while there’s a search')
    pg.click('#dock .pk-search-field .sclear'); pg.wait_for_timeout(150)
    ok(pg.input_value('#fq') == '' and pg.evaluate("U.tab") == 'find', 'it clears the search, and Search stays open')
    pg.click('#fq'); typed(pg, 'river'); pg.keyboard.press('Escape'); pg.wait_for_timeout(100)
    ok(pg.input_value('#fq') == '', 'Escape clears it too')
    pg.reload(); from harness import ready; ready(pg)
    ok(pg.evaluate("FIND.recents()") == [], 'still cleared after a reload')
    pg.context.close()


def opening(b, t):
    ok = t.ok
    pg = t.page(b, w=390, h=844, touch=True, data=data())
    rid = seed(pg)
    pg.evaluate(OPEN); pg.wait_for_timeout(250)
    # a song zooms into its page; Back returns to the same results
    typed(pg, 'river')
    pg.evaluate("document.activeElement.blur()")
    pg.click('#flist [data-fg=songs] .frow >> nth=0'); pg.wait_for_timeout(350)
    ok(pg.evaluate("U.view") == 'lyr' and pg.evaluate("U.songId") == rid and pg.evaluate("U.sMode") == 'practise', 'a song opens its page')
    ok(pg.evaluate("ZOOM.stack().length") == 1 and pg.evaluate("ZOOM.stack()[0].key") == 'sg:' + rid, 'zooming from its row')
    pg.click('#barL [data-a=sgBack]'); pg.wait_for_timeout(350)
    ok(pg.evaluate("U.tab") == 'find' and pg.input_value('#fq') == 'river' and pg.evaluate("ZOOM.stack().length") == 0,
       'Back returns to the same results (shrinking into the row)')
    ok(pg.evaluate("document.activeElement.id") != 'fq', 'without opening the keyboard again')
    # a lyric: the song in Practise, scrolled to the section, with it focused
    typed(pg, 'never made for standing')
    pg.evaluate("document.activeElement.blur()")
    o = pg.evaluate("document.querySelector('#flist [data-fg=lyrics] .frow').dataset.o")
    sec = pg.evaluate(ROWS, 'lyrics')[0]
    pg.click('#flist [data-fg=lyrics] .frow >> nth=0'); pg.wait_for_timeout(400)
    ok(pg.evaluate("U.view") == 'lyr' and pg.evaluate("U.sSec") == o and pg.locator(f'.sgsec.sel[data-o="{o}"]').count() == 1,
       f'a lyric opens its song with its section focused ({sec})')
    pos = pg.evaluate("o=>{const s=document.querySelector('.sgsec[data-o=\"'+o+'\"]').getBoundingClientRect(),b=document.getElementById('bar').getBoundingClientRect();return {y:scrollY,top:s.top,bar:b.bottom,max:document.documentElement.scrollHeight-innerHeight}}", o)
    ok(pos['y'] > 100 and (pos['bar'] - 2 <= pos['top'] <= pos['bar'] + 40 or (pos['y'] >= pos['max'] - 2 and pos['top'] < 844 * 0.5)),
       f'scrolled to that section, just under the top bar (or as far as the page goes) ({pos})')
    t.shot(pg, 'lyric')
    pg.click('#barL [data-a=sgBack]'); pg.wait_for_timeout(350)
    ok(pg.evaluate("U.tab") == 'find', 'Back returns to Search')
    # an exercise zooms into its page
    typed(pg, 'motorboat'); pg.evaluate("document.activeElement.blur()")
    pg.click('#flist [data-fg=exercises] .frow >> nth=0'); pg.wait_for_timeout(350)
    ok(pg.evaluate("U.view") == 'ex' and pg.evaluate("U.exId") == 'lip' and pg.evaluate("ZOOM.stack()[0].key") == 'ex:lip', 'an exercise zooms into its page')
    pg.click('#barL [data-a=exBack]'); pg.wait_for_timeout(350)
    ok(pg.evaluate("U.tab") == 'find' and pg.input_value('#fq') == 'motorboat', 'Back returns to Search')
    # a session opens its details sheet over the results
    typed(pg, 'jaw tight'); pg.evaluate("document.activeElement.blur()")
    pg.click('#flist [data-fg=sessions] .frow >> nth=0'); pg.wait_for_timeout(350)
    ok(pg.evaluate("U.sheet") == 'session' and pg.evaluate("U.sd.k") == 's2' and pg.locator('#layer .sheet').count() == 1, 'a session opens its details sheet')
    pg.evaluate("closeSheet()"); pg.wait_for_timeout(300)
    ok(pg.evaluate("U.tab") == 'find' and pg.locator('#flist [data-fg=sessions] .frow').count() == 1, 'closing it leaves the results')
    typed(pg, 'free'); pg.evaluate("document.activeElement.blur()")
    pg.click('#flist [data-fg=sessions] .frow >> nth=0'); pg.wait_for_timeout(350)
    ok(pg.evaluate("U.sheet") == 'songSession', 'song practice opens its own sheet')
    pg.evaluate("closeSheet()"); pg.wait_for_timeout(300)
    # a take: its own page (Q78; not playing), and Back through its song's takes to the song
    typed(pg, 'harbour runs'); pg.evaluate("document.activeElement.blur()")
    pg.click('#flist [data-fg=takes] .frow >> nth=0'); pg.wait_for_timeout(450)
    st = pg.evaluate("TAKE.state()")
    ok(pg.evaluate("U.view") == 'sgtake' and pg.evaluate("U.songId") == rid and pg.evaluate("U.sheet") is None
       and st['open'] == 'ka' and st['tab'] == 'all', f'Q78: a take opens its own page ({st})')
    ok(pg.locator('#app #tkWave').count() == 1 and pg.evaluate("playingId") is None, 'not playing yet')
    pg.click('#barL [data-a=tkBack]'); pg.wait_for_timeout(300)
    ok(pg.evaluate("U.view") == 'sgtakes', 'Back goes to its song’s takes')
    pg.click('#barL [data-a=tkBack]'); pg.wait_for_timeout(300)
    ok(pg.evaluate("U.view") == 'lyr' and pg.evaluate("U.songId") == rid, 'and Back again to the song page')
    pg.click('#barL [data-a=sgBack]'); pg.wait_for_timeout(350)
    ok(pg.evaluate("U.tab") == 'find', 'and the song’s Back returns to Search')
    # a comment: also the playhead at its time, with the comment showing
    typed(pg, 'pitchy'); pg.evaluate("document.activeElement.blur()")
    pg.click('#flist [data-fg=takes] .frow >> nth=0'); pg.wait_for_timeout(450)
    st = pg.evaluate("TAKE.state()")
    ok(st['open'] == 'kb' and abs(pg.evaluate("TAKE.now('kb')") - 2.5) < 0.06, f'a comment opens its take with the playhead at its time ({pg.evaluate("TAKE.now(\'kb\')")})')
    ok('pitchy on the bridge' in st['pop'] and 'pitchy on the bridge' in pg.inner_text('#tkPop'), 'with the comment showing')
    t.shot(pg, 'comment')
    pg.click('#app #tkPP'); pg.wait_for_function("!!player&&!player.paused", timeout=5000); pg.wait_for_timeout(200)
    ok(pg.evaluate("playingId") == 'kb' and pg.evaluate("player.currentTime") >= 2.4, 'and Play starts from there')
    pg.evaluate("stopPlayback()")
    pg.context.close()


def wide(b, t):
    ok = t.ok
    for name, w, h in (('ipad', 820, 1180), ('mac', 1440, 900)):
        pg = t.page(b, w=w, h=h, ua=None, data=data())
        rid = seed(pg)
        if name == 'ipad':
            c = pg.locator('#barT .toptabs [data-v=find]')
            n = pg.evaluate("[...document.querySelectorAll('#barT .toptabs button')].map(x=>x.innerText.trim())")
            ok(c.count() == 1 and n == ['Today', 'Progress', 'Songs', 'Exercises', 'Search'], f'iPad: Search is the fifth tab of the top capsule ({n})')
        else:
            c = pg.locator('#side .sbi[data-v=find]')
            ok(c.count() == 1 and pg.evaluate("document.querySelector('#side .sbi')===document.querySelector('#side [data-v=find]')"),
               'Mac: a Search row at the top of the sidebar')
        c.click(); pg.wait_for_timeout(300)
        ok(pg.evaluate("U.tab") == 'find' and pg.evaluate("document.activeElement.id") == 'fq', f'{name}: it opens Search with the field focused')
        sel = '#barT .toptabs .on[data-v=find]' if name == 'ipad' else '#side .sbi.on[data-v=find]'
        ok(pg.locator(sel).count() == 1, f'{name}: shown as selected')
        ok(pg.locator('#app .fbar #fq').count() == 1 and pg.locator('#app .fbar [data-a=findCancel]').count() == 1
           and pg.locator('#dock .pk-search-field').count() == 0, f'{name}: the field and Cancel stay at the top (only the iPhone’s is above the tab bar)')
        typed(pg, 'river')
        pg.click('#flist [data-fg=songs] .frow >> nth=0'); pg.wait_for_timeout(350)
        ok(pg.evaluate("U.tab") == 'songs' and pg.evaluate("U.songId") == rid, f'{name}: a song opens on its page')
        pg.click('#side [data-v=find]' if name == 'mac' else '#barT .toptabs [data-v=find]'); pg.wait_for_timeout(300)
        ok(pg.input_value('#fq') == 'river', f'{name}: Search keeps what was typed')
        typed(pg, 'elmwood')
        pg.click('#flist [data-fg=lyrics] .frow >> nth=0')
        until(pg, "U.tab==='songs'&&U.sSec!=null&&!!document.querySelector('#app .sgsec.sel[data-o=\"'+U.sSec+'\"]')", 4000)  # waits, not a fixed time (GitHub's run of 3.60 missed it once)
        o = pg.evaluate("U.sSec")
        ok(pg.evaluate("U.tab") == 'songs' and o and pg.locator(f'#app .sgsec.sel[data-o="{o}"]').count() == 1, f'{name}: a lyric opens with its section focused')
        pg.context.close()


def window_clear(b, t):
    """The floating window (a session running) never covers the tab bar or Search's field, in any corner."""
    ok = t.ok
    for w, h in ((375, 667), (390, 844), (852, 393)):
        pg = t.page(b, w=w, h=h, touch=True, data=data())
        pg.evaluate("newSession();X.start=Date.now()-6e4;saveDraft();go(()=>{U.view=null;U.tab='history'})"); pg.wait_for_timeout(400)
        bad = []
        for tab in ('history', 'find'):  # Q62: no session window on Today
            pg.evaluate("v=>go(()=>{U.tab=v;U.view=null})", tab); pg.wait_for_timeout(300)
            pg.evaluate("document.activeElement&&document.activeElement.blur&&document.activeElement.blur()"); pg.wait_for_timeout(150)
            for c in ('br', 'bl', 'tr', 'tl'):
                pg.evaluate("c=>{FW.corner=c;fwUpdate();const p=fwCornerXY(c);FW.el.style.transform='translate('+p.x+'px,'+p.y+'px)'}", c); pg.wait_for_timeout(120)
                if not pg.evaluate("FW.shown"): bad.append(f'{tab} {c}: no window'); continue
                if pg.evaluate(HIT, ['#fw', '#dock .pk-tabbar']) or (tab == 'find' and pg.evaluate(HIT, ['#fw', '#dock .pk-search-field'])): bad.append(f'{tab} {c}')
        ok(not bad, f'{w}x{h}: the floating window never covers the tab bar or the field ({bad})')
        pg.context.close()


SIZES = [('375', 375, 667, True), ('390', 390, 844, True), ('land', 852, 393, True), ('ipad', 820, 1180, True), ('mac', 1440, 900, False)]


def sizes(b, t):
    ok = t.ok
    for name, w, h, touch in SIZES:
        for sc in ('light', 'dark'):
            pg = t.page(b, w=w, h=h, sc=sc, touch=touch, ua=None if name in ('ipad', 'mac') else __import__('harness').UA_IPHONE, data=data())
            seed(pg)
            pg.evaluate(OPEN); pg.wait_for_timeout(250)
            ok(pg.evaluate("document.documentElement.scrollWidth<=innerWidth"), f'{name} {sc}: the empty page fits')
            typed(pg, 'carry')
            pg.evaluate("document.activeElement.blur()"); pg.wait_for_timeout(150)
            ok(pg.evaluate("document.documentElement.scrollWidth<=innerWidth"), f'{name} {sc}: results fit, nothing sideways')
            ok(pg.evaluate("[...document.querySelectorAll('#flist .frow')].every(r=>r.getBoundingClientRect().right<=innerWidth+0.5)"), f'{name} {sc}: every row inside the screen')
            if name in ('375', '390', 'land'):
                ok(pg.evaluate("(()=>{const c=document.querySelector('#dock .pk-search-field').getBoundingClientRect(),x=document.querySelector('#dock .pk-tabbar').getBoundingClientRect();return c.left>=0&&c.right<=innerWidth&&c.bottom<=x.top&&x.bottom<=innerHeight})()"),
                   f'{name} {sc}: the field is on screen, above the tab bar')
                # scrolled to the bottom, the last result clears the field and the tab bar
                pg.evaluate("scrollTo(0,document.body.scrollHeight)"); pg.wait_for_timeout(250)
                ok(pg.evaluate("(()=>{const r=[...document.querySelectorAll('#flist .frow')].pop().getBoundingClientRect(),d=document.querySelector('#dock .pk-search-field').getBoundingClientRect();return r.bottom<=d.top+1})()"),
                   f'{name} {sc}: scrolled to the bottom, the last result clears the dock')
                pg.evaluate("scrollTo(0,0)"); pg.wait_for_timeout(150)
            t.shot(pg, f'{name}-{sc}')
            # Songs: the rows' play buttons never end up under the dock at the bottom of the list
            if name in ('375', '390'):
                for i in range(8):
                    pg.evaluate(ADD, [f'Song {i}', '', 'Verse\nLine one\nLine two'])
                pg.evaluate("go(()=>{U.tab='songs';U.view=null})"); pg.wait_for_timeout(250)
                pg.evaluate("scrollTo(0,document.body.scrollHeight)"); pg.wait_for_timeout(250)
                ok(pg.evaluate("(()=>{const p=[...document.querySelectorAll('#slist .sgplay')].pop().getBoundingClientRect(),d=document.querySelector('#dock').firstElementChild.getBoundingClientRect();return p.bottom<=d.top+1})()"),
                   f'{name} {sc}: on Songs, the last row’s play button clears the tab bar')
                t.shot(pg, f'songs-{name}-{sc}')
            pg.context.close()


def songs_field(b, t):
    """Q77 the Songs list filters in its own field under the title: recent searches and Cancel while you search, the keyboard
    kept as you type, and the tab bar in reach throughout (it borrowed the dock's field from Q51 to 3.87)."""
    ok = t.ok
    pg = t.page(b, w=390, h=844, data=data(), init="try{localStorage.setItem('vocalMotion','1')}catch(e){}")
    pg.evaluate("go(()=>{U.tab='songs';U.view=null})"); pg.wait_for_timeout(700)
    ok(not pg.locator('#app .sgqrow .scancel').is_visible(), 'Songs: no Cancel until you search')
    n = pg.locator('#slist [data-a=sgOpen]').count()
    pg.click('#app #sgqi')
    ok(until(pg, "U.sFocus&&document.activeElement.id==='sgqi'"), 'Songs: tapping the field starts the search (the keyboard comes up)')
    pg.evaluate("document.getElementById('sgqi').__keep=1"); pg.wait_for_timeout(400)
    lay = pg.evaluate("(()=>{const f=document.querySelector('.sgqrow .sfield').getBoundingClientRect(),c=document.querySelector('.sgqrow .scancel').getBoundingClientRect();return {gap:c.left-f.right,r:innerWidth-c.right,mid:Math.abs((f.top+f.bottom)/2-(c.top+c.bottom)/2),h:c.height}})()")
    ok(pg.locator('#app .sgqrow .scancel').is_visible() and lay['gap'] >= 0 and lay['r'] >= 0 and lay['mid'] < 1.5 and lay['h'] >= 44, f'Songs: Cancel beside it ({lay})')
    ok(pg.locator('#dock .pk-tabbar').is_visible() and not pg.evaluate("document.querySelector('#dock .pk-tabbar').inert") and pg.evaluate(DOCK)['inert'],
       'Songs: the tab bar stays, and Search’s own field stays away')
    pg.evaluate(KB_FAKE); pg.evaluate("__kb(innerHeight-336)"); pg.wait_for_timeout(200)
    pg.evaluate("scrollTo(0,document.body.scrollHeight)"); pg.wait_for_timeout(200)
    ok(pg.evaluate("(()=>{const r=[...document.querySelectorAll('#slist .row,#slist .rowc')].pop();return !r||r.getBoundingClientRect().bottom<=innerHeight-336+1})()"),
       'Songs: with the keyboard up, the last song scrolls clear of it')
    pg.evaluate("__kb(innerHeight)"); pg.evaluate("delete window.visualViewport;dispatchEvent(new Event('resize'))"); pg.evaluate("scrollTo(0,0)")
    pg.locator('#sgqi').press_sequentially('versace', delay=30); pg.wait_for_timeout(100)
    ok(pg.evaluate("U.sq") == 'versace' and pg.evaluate("document.activeElement.id==='sgqi'&&document.getElementById('sgqi').__keep===1"),
       'Songs: typing filters the list and keeps the field (and the keyboard)')
    pg.click('#app .sgqrow .scancel')
    ok(until(pg, "!U.sFocus&&!U.sq") and pg.evaluate("U.tab") == 'songs' and pg.input_value('#sgqi') == '' and pg.evaluate("document.activeElement.id") != 'sgqi'
       and pg.locator('#slist [data-a=sgOpen]').count() == n and not pg.locator('#app .sgqrow .scancel').is_visible(), 'Songs: Cancel shows the whole list again, still on Songs')
    # a tab chosen while searching ends the search
    pg.click('#app #sgqi'); pg.locator('#sgqi').press_sequentially('versace', delay=20)
    pg.click('#dock .pk-tab[data-v=exercises]'); until(pg, "U.tab==='exercises'")
    pg.click('#dock .pk-tab[data-v=songs]'); until(pg, "U.tab==='songs'")
    ok(not pg.evaluate("U.sFocus||U.sq") and pg.locator('#slist [data-a=sgOpen]').count() == n, 'Songs: another tab ends the search')
    pg.context.close()


PARTS = ['tab', 'kinds', 'groups', 'recents', 'opening', 'wide', 'window_clear', 'sizes', 'songs_field', 'held', 'shifted', 'putback', 'whole']

# a stand-in for the visible area that can also be shifted: __vv(height, shift), as Safari shifts the page to show a field
VV_FAKE = """(()=>{const e=new EventTarget();let s=null;const g=k=>()=>s?s[k]:k==='height'?innerHeight:0;
for(const k of ['height','offsetTop'])Object.defineProperty(e,k,{get:g(k)});Object.defineProperty(e,'pageTop',{get:()=>scrollY+e.offsetTop});e.scale=1;e.offsetLeft=0;Object.defineProperty(e,'width',{get:()=>innerWidth});
Object.defineProperty(window,'visualViewport',{configurable:true,value:e});
window.__vv=(h,p)=>{const r=h!==e.height;s={height:h,offsetTop:p};e.dispatchEvent(new Event(r?'resize':'scroll'))}})()"""
FOCUSES = """(()=>{const f=HTMLElement.prototype.focus;window.__f=[];HTMLElement.prototype.focus=function(o){if(this.id==='fq')__f.push(!!(o&&o.preventScroll));return f.call(this,o)}})()"""
# the field against the keyboard's top edge, and how much the tab bar shows above it
OVER = """(()=>{const f=document.querySelector('#dock .pk-search-field').getBoundingClientRect(),b=document.querySelector('#dock .pk-tabbar'),v=visualViewport,k=v.offsetTop+v.height;
 return {gap:+(k-f.bottom).toFixed(1),op:+getComputedStyle(b).opacity,inert:b.inert,tap:getComputedStyle(b).pointerEvents!=='none',bot:+f.bottom.toFixed(1)}})()"""


def shifted(b, t):
    """Q81: with the iPhone keyboard up only the kit's lift places the field, however far Safari has shifted the page, and
    the tab bar is out of the way until the keyboard goes."""
    ok = t.ok
    # 402 × 812 is Ivan's iPhone as a Home Screen app on a short page (iOS's bug, below), 402 × 874 the whole screen
    for w, h, kb in ((402, 812, 307), (402, 874, 369), (375, 667, 260), (844, 390, 200)):
        n = f'{w}×{h}'
        pg = t.page(b, w=w, h=h, touch=True, data=data(), init=VV_FAKE)
        seed(pg); pg.evaluate(FOCUSES)
        pg.tap(FTAB); until(pg, "document.activeElement&&document.activeElement.id==='fq'")
        pg.evaluate("document.activeElement.blur()"); pg.wait_for_timeout(50)
        rest = pg.evaluate(OVER)
        # every door into the field: its text, and the glass around it (its magnifying glass)
        for what, sel in (('its text', '#dock #fq'), ('its magnifying glass', '#dock .pk-search-field > svg')):
            pg.evaluate("document.activeElement.blur();__f=[]")
            pg.tap(sel)
            ok(until(pg, "document.activeElement.id==='fq'") and pg.evaluate("__f.length&&__f.every(Boolean)"), f'{n}: a tap on {what} focuses the field without shifting the page ({pg.evaluate("__f")})')
        st = pg.evaluate(OVER)
        ok(st['bot'] == rest['bot'] and st['op'] == 1 and not st['inert'], f'{n}: focused with no keyboard on screen (a hardware one), the field and the tabs stay where they are ({st})')
        for shift in (0, kb // 3, kb * 2 // 3, kb):
            pg.evaluate("([a,b])=>__vv(a,b)", [h - kb, shift]); pg.wait_for_timeout(60)
            st = pg.evaluate(OVER)
            ok(abs(st['gap']) < 1 and st['op'] == 0 and st['inert'] and not st['tap'],
               f'{n}: the page shifted {shift} pt, the field sits right above the keyboard (Q93), with no tab bar ({st})')
        # typing and clearing with it up
        typed(pg, 'river')
        ok('River Song' in pg.inner_text('#flist'), f'{n}: typing searches')
        pg.evaluate("__vv(innerHeight-%d,0);__f=[]" % kb)
        pg.tap('#dock .pk-search-field .sclear'); pg.wait_for_timeout(100)
        st = pg.evaluate(OVER)
        ok(pg.input_value('#fq') == '' and pg.evaluate("document.activeElement.id") == 'fq' and pg.evaluate("__f.every(Boolean)") and abs(st['gap']) < 1,
           f'{n}: the clear button clears it and the field stays put ({st})')
        # the keyboard goes: the field loses the focus first, then the visible area grows back
        pg.evaluate("document.activeElement.blur()"); pg.wait_for_timeout(100)
        st = pg.evaluate(OVER)
        ok(abs(st['gap']) < 1 and st['op'] == 1, f'{n}: as the keyboard starts to go the field is still right above it ({st})')
        pg.evaluate("__vv(innerHeight,0)"); pg.wait_for_timeout(100)
        st = pg.evaluate(OVER)
        ok(st['bot'] == rest['bot'] and st['op'] == 1 and not st['inert'] and st['tap'], f'{n}: with it gone, the tab bar and the field are back ({st})')
        # leaving with the keyboard up, and coming back
        pg.tap('#dock #fq'); pg.evaluate("__vv(innerHeight-%d,0)" % kb); pg.wait_for_timeout(60)
        pg.evaluate(TODAY); pg.wait_for_timeout(100)
        ok(pg.evaluate("!document.body.classList.contains('fqtyping')") and pg.evaluate(OVER)['op'] == 1 and not pg.evaluate(OVER)['inert'], f'{n}: leaving Search brings the tab bar back')
        pg.evaluate("__vv(innerHeight,0)"); pg.tap(FTAB)
        ok(until(pg, "U.tab==='find'&&document.activeElement.id==='fq'") and pg.evaluate(OVER)['bot'] == rest['bot'], f'{n}: and Search opens again as before')
        pg.context.close()


def putback(b, t):
    """Q93: a shift iOS makes as the keyboard opens is put back, so the results stay in view; a finger's is left alone."""
    ok = t.ok
    pg = t.page(b, w=402, h=812, touch=True, data=data(), init=VV_FAKE)
    seed(pg)
    # iOS puts the page back when asked to scroll to where it already is
    pg.evaluate("window.__st=[];window.__obey=true;(()=>{const o=window.scrollTo;window.scrollTo=function(...a){__st.push(a);if(__obey&&visualViewport.offsetTop)setTimeout(()=>__vv(505,0),0);return o.apply(window,a)}})();0")
    pg.tap(FTAB); until(pg, "document.activeElement&&document.activeElement.id==='fq'")
    pg.evaluate("__st=[];__vv(505,307)")
    ok(until(pg, "visualViewport.offsetTop===0", 2000) and pg.evaluate("__st") == [[0, 0]], f'a shift as the keyboard opens is put back, once ({pg.evaluate("__st")})')
    st = pg.evaluate(OVER)
    ok(abs(st['gap']) < 1 and st['op'] == 0, f'and the field is still right above the keyboard ({st})')
    pg.wait_for_timeout(950)
    pg.evaluate("__st=[];__vv(505,200)"); pg.wait_for_timeout(80)
    ok(pg.evaluate("__st") == [] and abs(pg.evaluate(OVER)['gap']) < 1, 'later on a shift is left alone (a finger scrolled there), and the field follows')
    # iOS not listening: a few tries, never a fight
    pg.evaluate("document.activeElement.blur()"); pg.wait_for_timeout(50); pg.evaluate("__vv(innerHeight,0);__obey=false")
    pg.tap('#dock #fq'); pg.evaluate("__st=[];for(let i=1;i<20;i++)__vv(505,i*10);0"); pg.wait_for_timeout(100)
    n = pg.evaluate("__st.length")
    ok(1 <= n <= 5 and abs(pg.evaluate(OVER)['gap']) < 1, f'if iOS keeps shifting it, it stops after 5 tries ({n}) and the field is still in place')
    pg.evaluate("document.activeElement.blur()"); pg.wait_for_timeout(50); pg.evaluate("__vv(innerHeight,0)")
    pg.tap('#dock #fq'); pg.evaluate("document.body.dispatchEvent(new TouchEvent('touchstart',{bubbles:true}));__st=[];__vv(505,150)"); pg.wait_for_timeout(80)
    ok(pg.evaluate("__st") == [], 'never with a finger down')
    pg.context.close()


def whole(b, t):
    """Q93: WebKit 301108 gives a Home Screen page shorter than the screen a viewport one status bar too short. Chromium
    hasn't the bug, so this checks the rule: only in the installed app, the page is as tall as the screen, and no page
    gains a scroll. Chromium can't pretend to be installed either, so the rule's own media query is opened by hand."""
    ok = t.ok
    pg = t.page(b, w=402, h=812, touch=True, data=data())
    H = "(()=>{const e=document.documentElement;return {html:Math.round(e.getBoundingClientRect().height),scroll:e.scrollHeight-e.clientHeight,min:getComputedStyle(e).minHeight,view:innerHeight,inset:getComputedStyle(document.body).paddingTop}})()"
    TABS = ('today', 'history', 'songs', 'exercises', 'find')
    def each():
        out = {}
        for v in TABS:
            pg.evaluate("v=>go(()=>{U.tab=v;U.view=null})", v); pg.wait_for_timeout(120); out[v] = pg.evaluate(H)
        return out
    a = each()
    ok(all(x['min'] in ('0px', 'auto') for x in a.values()) and a['find']['html'] < 812, f'in a browser tab nothing changes: Search is a short page ({a["find"]})')
    n = pg.evaluate("""(()=>{let n=0;for(const s of document.styleSheets)for(const r of s.cssRules)if(r.media&&/display-mode: standalone/.test(r.media.mediaText)&&[...r.cssRules].some(x=>x.selectorText==='html'&&x.style.minHeight)){r.media.mediaText='all';n++}return n})()""")
    ok(n == 1, 'one rule, for the installed app only')
    for inset in (0, 62):
        if inset:
            try: pg.context.new_cdp_session(pg).send('Emulation.setSafeAreaInsetsOverride', {'insets': {'top': inset, 'bottom': 34}})
            except Exception: break  # an older Chromium has no such setting
        c = each()
        ok(c['find']['html'] >= c['find']['view'], f'installed, inset {c["find"]["inset"]}: Search is as tall as the screen ({c["find"]})')
        ok(c['find']['scroll'] == 0 and (inset or all(c[v]['scroll'] == a[v]['scroll'] for v in TABS)), f'and it gains no scroll ({ {v: c[v]["scroll"] for v in TABS} })')
    pg.context.close()


def held(b, t):
    """Q65 a result clicked with the field still focused, held 150 ms as a real mouse or trackpad click is: the field's
    blur used to rebuild the results between the button going down and coming up, so any press of 30 ms or more was lost."""
    ok = t.ok
    for name, w, h in (('mac', 1280, 800), ('ipad', 1024, 1366), ('iphone', 390, 844)):
        pg = t.page(b, w=w, h=h, **({} if name == 'iphone' else {'ua': None}), data=data())
        rid = seed(pg)
        pg.evaluate(OPEN); pg.wait_for_timeout(250)
        pg.focus('#fq'); typed(pg, 'river')
        row = pg.locator('#flist [data-fg=songs] .frow').first
        r = row.bounding_box()
        before = pg.evaluate("document.activeElement.id")
        pg.mouse.move(r['x'] + r['width'] / 2, r['y'] + r['height'] / 2)
        pg.mouse.down(); pg.wait_for_timeout(150); pg.mouse.up()
        until(pg, "U.songId===" + repr(rid) + "&&U.tab!=='find'", 3000)
        ok(before == 'fq' and pg.evaluate("U.songId") == rid and pg.evaluate("U.tab") != 'find',
           f'{name} {w}×{h}: a result held for 150 ms with the field focused opens it')
        pg.context.close()


def run(b, t):
    import traceback
    only = os.environ.get('VS_SEARCH')
    for n in (only.split(',') if only else PARTS):
        try:
            globals()[n](b, t)
        except Exception as ex:
            tb = traceback.extract_tb(ex.__traceback__)
            line = next((f.lineno for f in reversed(tb) if f.filename.endswith('test_search.py')), '?')
            t.fails.append(f'{n} crashed at line {line}: ' + str(ex).split(chr(10))[0][:160])
            print(f'  FAIL  {n} crashed at line {line}: {ex}')
