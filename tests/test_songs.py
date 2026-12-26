"""Songs: pasting lyrics, labels and links, marks that follow their words, editing, pins, search, the Today card,
older songs, damaged songs and backups."""
import json, os
from harness import sample, with_song_practice, ready, OUT, url, APP_PATH

LYR = """River Song Lyrics
[Verse 1]
Paper boats along the gutter
Racing rain down Elmwood Lane
PRECHORUS
[Hold your breath, it’s coming](https://example.com/annotation)
[Chorus: Sam]
Carry me, carry me over
Let the river know my name

Verse 2:
Every window holds a candle
Every doorway holds a frame
You might also like
[Pre Chorus]
Hold your breath, it's coming
[Chorus]
Carry me, carry me over
Let the river know my name

I was never made for standing still
Never one to stay the same

[Refrain]
Carry me, carry me over
Let the river know my name
Carry me, carry me over
Let the river know my name12Embed"""

ADD = """([t,a,l])=>{U.sDraft={step:1,title:t,artist:a,text:l};U.sDraft.blocks=splitBlocks(l);U.sDraft.step=2;sgSaveDraft();return U.songId}"""


U_TAB = lambda pg: pg.evaluate('U.tab')

def run(b, t):
    ok = t.ok
    pg = t.page(b, touch=True, data=with_song_practice())

    # Q65 a song's length rounds to whole seconds first: 59.6 is 1:00, not 0:00
    got = pg.evaluate("[59.6,59.4,0,61,119.5,3599.7].map(fmtLen)")
    ok(got == ['1:00', '0:59', '0:00', '1:01', '2:00', '60:00'], f'Q65 lengths round to whole seconds first: {got}')

    # reading a messy paste
    bl = pg.evaluate("l=>splitBlocks(l).map(x=>({l:x.label,g:!!x.guessed,m:x.match,k:x.linked,d:!!x.doubled,t:x.text}))", LYR)
    labels = [x['l'] for x in bl]
    ok(labels == ['Verse', 'Pre-chorus', 'Chorus', 'Verse', 'Pre-chorus', 'Chorus', 'Verse', 'Chorus', 'Chorus'],
       'labels are found in brackets, with a colon, in capitals and with singer names: ' + ', '.join(labels))
    ok(not any('Lyrics' in x['t'] or 'Embed' in x['t'] or 'might also' in x['t'] or 'http' in x['t'] for x in bl),
       'website clutter, links and the "Lyrics" title line are removed')
    ok("it's coming" in bl[1]['t'], 'curly apostrophes become straight ones')
    ok(bl[6]['g'] and bl[6]['l'] == 'Verse' and bl[6]['m'] is None and bl[7]['m'] == 2, 'an unlabelled block is guessed (and flagged), and a [Refrain] links to the chorus')
    ok(bl[8]['d'] and bl[7]['t'] == bl[8]['t'], 'a chorus that repeats itself is split in two')
    ok(bl[5]['m'] == 2 and bl[5]['k'] and bl[4]['m'] == 1, 'exact repeats are linked to the first one')
    # Q87: a bare [Chorus] sings the last one again; a line that only starts with a label word stays a lyric
    SB = "l=>splitBlocks(l).map(x=>[x.label,x.text,x.match])"
    ok(pg.evaluate(SB, '[Verse 1]\nOne line here\n\n[Chorus]\nSing it out\n\n[Verse 2]\nTwo line here\n\n[Chorus]\n\n[Bridge]\nBridge words\n\n[Chorus: Sam]')
       == [['Verse', 'One line here', None], ['Chorus', 'Sing it out', None], ['Verse', 'Two line here', None], ['Chorus', 'Sing it out', 1], ['Bridge', 'Bridge words', None], ['Chorus', 'Sing it out', 1]],
       'Q87 a bare [Chorus] is a linked repeat of the one before, at the end too')
    ok(pg.evaluate("l=>buildLyrics(splitBlocks(l)).order.map(x=>x.sid).filter((s,i,a)=>a.indexOf(s)!==i).length", '[Chorus]\nSing it out\n\n[Verse]\nWords\n\n[Chorus 2]') == 1,
       'Q87 …and shares its section when saved, a [Chorus 2] too')
    ok([x[0] for x in pg.evaluate(SB, '[Verse 1]\nOne line here\n\n[Verse 2]\n\n[Chorus]\n\n[Bridge]\nBridge words')] == ['Verse', 'Bridge'],
       'Q87 a bare label with no earlier match is left out, and a bare [Verse 2] isn’t Verse 1')
    ok([x[1] for x in pg.evaluate(SB, '[Chorus]\nSing it out\n\n[Chorus]\n[Sam]\nNew words here')] == ['Sing it out', 'New words here'],
       'Q87 two headings for one section don’t add a repeat')
    lines = ['Walking home', '(Hook me up)', '(Introducing me)', 'HOOKED ON A FEELING', 'TAG ALONG NOW', 'BREAK IT DOWN', 'last line']
    ok(pg.evaluate(SB, '[Verse 1]\n' + '\n'.join(lines)) == [['Verse', '\n'.join(lines), None]], 'Q87 lines that only start with a label word stay in the song')
    heads = ['Chorus: Sam', 'Verse 2:', 'CHORUS (X2)', 'VERSE ONE', 'Pre-Chorus', '(Chorus)', 'Chorus (Sam):', 'INSTRUMENTAL BREAK', 'Chorus x2', '[Hook 1: Sam]']
    ok(pg.evaluate("a=>a.map(x=>(readLabel(x)||{}).label)", heads[1:]) == ['Verse', 'Chorus', 'Verse', 'Pre-chorus', 'Chorus', 'Chorus', 'Interlude', 'Chorus', 'Hook'],
       'Q87 and whole-line headings still count')
    ok(pg.evaluate("splitBlocks('').length") == 0 and pg.evaluate("splitBlocks('\\n\\n  \\n').length") == 0, 'an empty paste makes no sections')
    ok(pg.evaluate("titleCase('the long and winding road')") == 'The Long And Winding Road' and pg.evaluate("titleCase('OPM iPhone songs')") == 'OPM iPhone Songs',
       'titles are capitalised, words with capitals already are left alone')

    # the Songs tab, a new song through the sheet
    pg.click('[data-a=tab][data-v=songs]'); pg.wait_for_timeout(250)
    ok(pg.evaluate("U.tab") == 'songs' and 'Versace on the Floor' in pg.inner_text('main'), 'Songs is a tab, and songs from song practice are in it')
    ok('No lyrics' in pg.inner_text('main'), 'a song without lyrics says so')
    pg.click('#barR [data-a=sgNew]'); pg.wait_for_timeout(400)
    pg.click('.sheet [data-a=sgAddMode][data-v=manual]'); pg.wait_for_timeout(250)  # 3.20: Add media is the default
    pg.fill('#sgTitle', 'river song'); pg.fill('#sgArtist', 'example band')
    pg.click('[data-a=sgSplit]'); pg.wait_for_timeout(250)
    ok('Paste some lyrics first' in pg.inner_text('.sheet'), 'Next with no lyrics asks for them')
    pg.fill('#sgLyr', LYR); pg.click('[data-a=sgSplit]'); pg.wait_for_timeout(300)
    ok(pg.locator('.sheet .blk').count() == 9 and 'Guessed' in pg.inner_text('.sheet'), 'Label sections shows each block, with guesses marked')
    pg.click('.sheet [data-a=sgBlockLabel][data-k="6"]'); pg.wait_for_timeout(300)
    pg.click('.sheet [data-a=sgPick][data-v=Bridge]'); pg.wait_for_timeout(300)
    ok(pg.evaluate("U.sheet") == 'sgNew' and pg.evaluate("U.sDraft.blocks[6].label") == 'Bridge' and not pg.evaluate("U.sDraft.blocks[6].guessed"),
       'changing a label returns to the list with the guess cleared')
    t.shot(pg, 'label-sections', full_page=True)
    pg.click('.shead [data-a=sgSave]'); pg.wait_for_timeout(400)
    sg = pg.evaluate("songById(U.songId)")
    ok(sg['name'] == 'River Song' and sg['artist'] == 'Example Band', 'the tick saves it, with the title and artist capitalised')
    ok(sg['original'] == LYR, 'the original paste is kept exactly as it was')
    ok(len(sg['order']) == 9 and len(sg['sections']) == 5, 'repeats share one section: 9 in the running order, 5 written once')
    ok(pg.evaluate("U.view") == 'lyr' and pg.locator('.sgsec').count() == 9, 'the new song opens')
    ok(pg.evaluate("[...document.querySelectorAll('.sglab')].map(x=>x.textContent)")[:3] == ['Verse 1', 'Pre-chorus 1', 'Chorus 1'],
       'repeated labels are numbered')
    t.shot(pg, 'song', full_page=True)

    # Practise shows the chosen layer and Notes; Perform shows what Marks while playing allows (Q03)
    pg.evaluate("const s=songById(U.songId);const sid=s.order[0].sid;s.sections[sid].ann['0:1']={br:1,nt:'Soft'};MARKS.fromAnn(s.sections[sid]);s.sections[sid].cue='Gentle';save();rerender()")
    ok(pg.locator('.m.br').count() == 1 and pg.locator('.sgnote').count() == 1, 'Practise shows marks and notes')
    pg.click('[data-a=sgMode][data-v=perform]'); pg.wait_for_timeout(400)
    ok(pg.locator('.m.br').first.is_visible() and pg.locator('.m.nt').count() == 0 and pg.locator('.sgnote').count() == 0 and pg.locator('.perform .sgcue').first.is_visible(),
       'Perform shows breaths (Marks while playing: Breaths only), hides Notes and keeps cues')
    pg.click('[data-a=sgMode][data-v=practise]'); pg.wait_for_timeout(300)
    pg.click('.ckrow [data-a=ckTile][data-v=key]'); pg.wait_for_timeout(300); ok('Key for this song' in pg.inner_text('.sheet') and 'phrasing' in pg.inner_text('.sheet').lower(), 'Key (pinned beside the artist since 3.18) lists the song’s marks, by layer (Q04)'); pg.keyboard.press('Escape'); pg.wait_for_timeout(300)

    # Marks: marks on linked sections, echo and undo
    pg.click('#barR [data-a=ckPencil]'); pg.wait_for_timeout(250)
    ok(pg.locator('#ckTitle').count() == 1 and pg.locator('[data-a=ckHeadMarks]').count() == 1, 'the pencil opens the song details in place (3.18)')
    pg.click('[data-a=ckHeadMarks]'); pg.wait_for_timeout(250)
    ok(pg.evaluate("U.sEdit") == 'annotate' and pg.locator('#app .sgedseg').count() == 1 and pg.inner_text('#app .sgedseg button.on') == 'Marks', 'Marks opens Marks | Lyrics under the title (Q78)')
    ch = pg.evaluate("songById(U.songId).order[2].o")
    pg.click(f'.sgsec[data-o="{ch}"] .w >> nth=4'); pg.wait_for_timeout(250)
    ok(pg.locator('#mksheet').count() == 1, 'tapping a word opens the marks sheet')
    pg.click('#mksheet [data-a=mkPick][data-v=breath]'); pg.wait_for_timeout(250)
    pg.click('#mksheet [data-a=mkOpt][data-v=Quick]'); pg.wait_for_timeout(250)
    sid = pg.evaluate("songById(U.songId).order[2].sid")
    mk = lambda: pg.evaluate(f"songById(U.songId).sections['{sid}'].marks")
    ok(any(m['type'] == 'breath' and m['opt'] == 'Quick' and m['line'] == 0 and m['w1'] == 4 for m in mk()), 'Breath marks the word')
    ok(pg.evaluate(f"songById(U.songId).sections['{sid}'].ann['0:4'].br") == 1, 'and the older copy (for 3.26) has it too')
    ok(pg.locator('.w.echo').count() >= 1, 'the same word in linked sections is highlighted too')
    pg.click('[data-a=mkLayer][data-v=notes]'); pg.wait_for_timeout(250)
    pg.click('#mksheet [data-a=mkPick][data-v=pitch]'); pg.click('#mksheet [data-a=mkOpt][data-v=Up]'); pg.wait_for_timeout(200)
    pg.click('#mksheet [data-a=mkPick][data-v=pitch]'); pg.click('#mksheet [data-a=mkOpt][data-v=Down]'); pg.wait_for_timeout(200)
    p = [m for m in mk() if m['type'] == 'pitch']
    ok(len(p) == 1 and p[0]['opt'] == 'Down', 'Up and Down replace each other')
    pg.click('[data-a=mkLayer][data-v=words]'); pg.wait_for_timeout(250)
    pg.click('#mksheet [data-a=mkPick][data-v=vowel]'); pg.click('#mksheet [data-a=mkOpt][data-v="Sing as…"]'); pg.wait_for_timeout(300)
    pg.fill('#mkIn', 'ah'); pg.click('[data-a=mkText]'); pg.wait_for_timeout(300)
    ok(any(m['type'] == 'vowel' and m['text'] == 'ah' for m in mk()) and pg.locator('.w .v').count() >= 1, 'Sing as shows above the word')
    pg.click('[data-a=sgUndo]'); pg.wait_for_timeout(250)
    ok(not any(m['type'] == 'vowel' for m in mk()), 'Undo takes the last change back')
    pg.click('[data-a=mkLayer][data-v=phrasing]'); pg.wait_for_timeout(250)
    pg.click(f'.sgsec[data-o="{ch}"] [data-a=sgCue]'); pg.wait_for_timeout(300); pg.fill('#sgCueIn', 'Open, full voice'); pg.click('[data-a=sgSaveCue]'); pg.wait_for_timeout(300)
    ok(pg.evaluate(f"songById(U.songId).sections['{sid}'].cue") == 'Open, full voice', 'a cue is added to the section')

    # Lyrics: marks follow their words, a changed word is flagged, a removed one waits
    pg.click('[data-a=sgEditMode][data-v=lyrics]'); pg.wait_for_timeout(400)
    ok(pg.locator('.lyred').count() == 5 and pg.locator('.lyred .mk').count() >= 1, 'Lyrics shows each section once, with marked words highlighted')
    pg.evaluate(f"""()=>{{const e=document.querySelector('.lyred[data-k="{sid}"]');e.innerText='Oh carry me, carry me further\\nLet the river know my name';}}""")
    pg.click('[data-a=sgEditMode][data-v=annotate]'); pg.wait_for_timeout(400)
    br = [m for m in mk() if m['type'] == 'breath']
    ok(len(br) == 1 and br[0]['w1'] == 5 and br[0].get('check') == 1 and br[0].get('was') == 'over', f'a mark on a changed word moves with it and is flagged to check ({br})')
    ok(pg.locator('.sgbadge').count() == 0 and pg.locator('.w.chk').count() >= 1, 'flagged words are outlined while editing')
    pg.click(f'.sgsec[data-o="{ch}"] .w.chk >> nth=0'); pg.wait_for_timeout(250)
    ok('was “over”' in pg.inner_text('#mksheet'), 'the sheet says what the word was')
    ok(pg.locator('#mksheet [data-a=mkKeep]').count() == 2, 'each flagged mark on the word (from any layer) has its own Keep')
    while pg.locator('#mksheet [data-a=mkKeep]').count(): pg.click('#mksheet [data-a=mkKeep] >> nth=0'); pg.wait_for_timeout(250)
    ok(not any(m.get('check') for m in mk()), f'Keep clears the flag ({mk()})')
    v1 = pg.evaluate("songById(U.songId).order[0].sid")
    pg.click('[data-a=sgEditMode][data-v=lyrics]'); pg.wait_for_timeout(400)
    pg.evaluate(f"""()=>{{const e=document.querySelector('.lyred[data-k="{v1}"]');e.innerText='Paper along the gutter\\nRacing rain down Elmwood Lane';}}""")
    pg.click('[data-a=sgDone]'); pg.wait_for_timeout(400)
    s1 = pg.evaluate(f"songById(U.songId).sections['{v1}']")
    held = s1['held']
    ok(len(held) == 2 and all(h['was'] == 'boats' for h in held) and any(h['type'] == 'note' and h['text'] == 'Soft' for h in held)
       and s1['orphans'][0]['was'] == 'boats', 'marks whose word was removed are kept to move or remove (and in the older copy)')
    ok(pg.locator('.sgbadge').inner_text() == '2', f'the pencil shows how many marks to check ({pg.locator(".sgbadge").inner_text()})')
    pg.click('#barR [data-a=ckPencil]'); pg.wait_for_timeout(250); pg.click('[data-a=ckHeadMarks]'); pg.wait_for_timeout(250)
    ok('was on “boats”, which was removed' in pg.inner_text('main'), 'the removed word is explained at the top of its section')
    pg.click('[data-a=sgOMove] >> nth=0'); pg.wait_for_timeout(250)
    pg.click(f'.sgsec[data-o="{pg.evaluate("songById(U.songId).order[0].o")}"] .w >> nth=2'); pg.wait_for_timeout(250)
    pg.click('[data-a=sgOMove] >> nth=0'); pg.wait_for_timeout(250)
    pg.click(f'.sgsec[data-o="{pg.evaluate("songById(U.songId).order[0].o")}"] .w >> nth=2'); pg.wait_for_timeout(250)
    s1 = pg.evaluate(f"songById(U.songId).sections['{v1}']")
    ok(any(m['type'] == 'note' and m['text'] == 'Soft' and m['line'] == 0 and m['w1'] == 2 for m in s1['marks']) and not s1['held'],
       'Move puts the mark on the word you tap')
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)

    # Unlink, reorder
    p2 = pg.evaluate("songById(U.songId).order[4].o")
    pg.click(f'.sgsec[data-o="{p2}"] [data-a=sgUnlink]'); pg.wait_for_timeout(300)
    ok('can’t be linked back' in pg.inner_text('.sheet'), 'Unlink asks first')
    pg.click('[data-a=sgDoUnlink]'); pg.wait_for_timeout(300)
    s = pg.evaluate("songById(U.songId)")
    ok(s['order'][4]['sid'] != s['order'][1]['sid'] and len(s['sections']) == 6, 'Unlink gives that section its own copy')
    before = [x['o'] for x in s['order']]
    pg.evaluate("window.scrollTo(0,0)")
    box = pg.locator('.sgsec >> nth=0').bounding_box()
    pg.mouse.move(box['x'] + 30, box['y'] + 12); pg.mouse.down(); pg.wait_for_timeout(650)
    ok(pg.locator('.crow').count() == 9, 'holding a section shows compact rows to drag')
    r2 = pg.locator('.crow >> nth=2').bounding_box()
    for i in range(1, 11): pg.mouse.move(box['x'] + 30, r2['y'] + r2['height'] / 2 * i / 10 + 20 + i * 2)
    pg.mouse.up(); pg.wait_for_timeout(400)
    after = [x['o'] for x in pg.evaluate("songById(U.songId).order")]
    ok(after != before and sorted(after) == sorted(before), 'dragging reorders the sections')
    pg.click('[data-a=sgUndo]'); pg.wait_for_timeout(250)
    ok([x['o'] for x in pg.evaluate("songById(U.songId).order")] == before, 'and Undo puts them back')
    pg.click('[data-a=sgDone]'); pg.wait_for_timeout(300)
    ok(pg.evaluate("U.sEdit") is None, 'Done leaves editing')
    saved = json.loads(pg.evaluate("localStorage.getItem('vocalTracker')"))
    ok(any(x.get('sections') for x in saved['songs']), 'lyrics and marks are saved')

    # a song with no lyrics gets them added, keeping its recordings
    pg.evaluate("putTake({id:'tz',songId:'g_1',created:Date.now()-3600e3,len:9,size:10,type:'audio/mp4',star:false,blob:new Blob([new Uint8Array(10)])}).then(refreshTakes).then(rerender)")
    pg.wait_for_timeout(300)
    pg.click('[data-a=sgBack]'); pg.wait_for_timeout(250)
    pg.click('.rowc[data-k=g_1]'); pg.wait_for_timeout(300)
    ok('No lyrics yet' in pg.inner_text('main'), 'a song without lyrics offers to add them')
    pg.click('[data-a=sgAddLyrics]'); pg.wait_for_timeout(350)
    ok(pg.input_value('#sgTitle') == 'Versace on the Floor · bridge', 'its title is filled in')
    pg.fill('#sgLyr', '[Bridge]\nLet me unzip this dress\nLet me give you a song'); pg.click('[data-a=sgSplit]'); pg.wait_for_timeout(300)
    pg.click('.sheet .cta[data-a=sgSave]'); pg.wait_for_timeout(400)
    g = pg.evaluate("songById('g_1')")
    ok(g and len(g['order']) == 1 and pg.evaluate("TAKES.some(t=>t.songId==='g_1')") and len(pg.evaluate("D.songs")) == 2, 'the lyrics join the same song, which keeps its takes')

    # song practice from a song
    pg.click('[data-a=sgPractise]'); pg.wait_for_timeout(300)
    ok(pg.evaluate("U.view") == 'song' and pg.evaluate("X.song") == 'g_1', 'Song practice opens with this song picked')
    # 3.10.1: nothing is timed before the first take, so leaving drops it quietly (there's nothing to discard)
    ok(pg.locator('[data-a=sheet][data-v=discard]').count() == 0, 'there’s nothing to discard before the first take')
    pg.click('#bar [data-a=exit]'); pg.wait_for_timeout(300)
    ok(pg.evaluate("X") is None, 'leaving before a take drops the song practice')

    # the list: pins (up to 3), sorting, swipe, press and hold, select
    for n in ['Kitchen radio', 'paper lanterns', 'Morning light']:
        pg.evaluate(ADD, [n, '', '[Verse]\nA line for ' + n + '\n\n[Chorus]\nSing it out for ' + n])
    pg.evaluate("U.tab='songs';U.view=null;render()"); pg.wait_for_timeout(250)
    ok(pg.locator('#app .srow:has-text("Not practised yet")').count() >= 3, '3.20: songs never practised say Not practised yet')
    for i in range(4):
        pg.evaluate(f"togglePin(sortedSongs(D.songs.filter(s=>!s.pinned))[0].id)")
    pg.wait_for_timeout(300)
    ok(pg.evaluate("D.songs.filter(s=>s.pinned).length") == 3 and pg.evaluate("U.sheet") == 'sgPinFull', 'a fourth pin asks which song to unpin')
    pg.click('.sheet [data-a=sgSwapPin] >> nth=0'); pg.wait_for_timeout(300)
    ok(pg.evaluate("D.songs.filter(s=>s.pinned).length") == 3 and pg.evaluate("U.sheet") is None, 'and swaps them')
    ok(pg.inner_text('#app .sech >> nth=0').strip() == 'Pinned', 'pinned songs are at the top')
    pg.click('#hdrsort'); pg.wait_for_timeout(250); pg.click('#sortmenu [data-v=az]'); pg.wait_for_timeout(250)
    rest = pg.evaluate("[...document.querySelectorAll('.grp:last-of-type .rowc b')].map(x=>x.textContent)")
    ok(rest == sorted(rest, key=str.lower) and pg.evaluate("JSON.parse(localStorage.getItem('vocalSongPrefs')).sort") == 'az', 'the sort menu sorts, and is remembered')
    # swipe right to pin, left to delete
    rid = pg.evaluate(ADD, ['Spare song', '', 'Just one line'])
    ren = pg.evaluate(ADD, ['Old name', '', 'Another line'])
    pg.evaluate("U.tab='songs';U.view=null;render()"); pg.wait_for_timeout(250)
    row = pg.locator(f'.rowc[data-k="{rid}"]'); row.evaluate("e=>e.scrollIntoView({block:'center'})"); pg.wait_for_timeout(200); rb = row.bounding_box()
    pg.mouse.move(rb['x'] + 40, rb['y'] + 20); pg.mouse.down()
    for i in range(1, 9): pg.mouse.move(rb['x'] + 40 - i * 15, rb['y'] + 22)
    pg.mouse.up(); pg.wait_for_timeout(450)
    ok(pg.locator(f'.rowc[data-k="{rid}"]').evaluate("e=>+e.dataset.x") == -88, 'swiping left shows Delete')
    t.shot(pg, 'swipe')
    pg.click(f'.srow:has(.rowc[data-k="{rid}"]) .act.del'); pg.wait_for_timeout(350)
    ok(pg.evaluate("U.sheet") == 'sgDel' and 'can’t be undone' in pg.inner_text('.sheet'), 'delete asks first')
    pg.click('[data-a=sgDoDel]'); pg.wait_for_timeout(400)
    ok(not pg.evaluate(f"!!songById('{rid}')"), 'and deletes the song')
    # press and hold
    row = pg.locator(f'.rowc[data-k="{ren}"]'); row.evaluate("e=>e.scrollIntoView({block:'center'})"); pg.wait_for_timeout(200); rb = row.bounding_box()
    pg.mouse.move(rb['x'] + 60, rb['y'] + 20); pg.mouse.down(); pg.wait_for_timeout(450)
    ok(pg.locator('#ctxmenu').count() == 0 and pg.locator(f'.rowc[data-k="{ren}"].pk-lifting').count() == 1, 'Q41 the row lifts from 200 ms, before its menu (700 ms)')
    pg.wait_for_timeout(400); pg.mouse.up(); pg.wait_for_timeout(300)
    ok(pg.locator('#ctxmenu.pk-menu').count() == 1 and pg.locator('#ctxmenu .pk-menu-item').count() == 3 and pg.evaluate("U.view") is None,
       'press and hold opens Pin, Rename, Delete (the parts kit\'s menu) without opening the song')
    t.shot(pg, 'hold-menu')
    pg.click('[data-a=sgCtxRename]'); pg.wait_for_timeout(350); pg.fill('#sgRenIn', 'renamed song'); pg.click('[data-a=sgSaveRename]'); pg.wait_for_timeout(300)
    ok(pg.evaluate("D.songs.some(s=>s.name==='Renamed Song')"), 'Rename capitalises too')
    # select
    pg.click('#barR [data-a=sgListEdit]'); pg.wait_for_timeout(250)
    ok(pg.locator('.selc').count() == len(pg.evaluate("D.songs")) and pg.locator('.etool').count() == 1, 'Edit shows select circles and a Pin / Delete toolbar')
    ok(pg.locator('#app h1').is_hidden() and pg.inner_text('#barT') == 'Select songs', '(Q91) while choosing, the title is in the bar only')
    pg.click('#barL [data-a=sgSelAll]'); pg.wait_for_timeout(200)
    ok('selected' in pg.inner_text('#barT'), 'Select all selects every song')
    pg.click('#barL [data-a=sgSelAll]'); pg.click('#barR [data-a=sgListDone]'); pg.wait_for_timeout(200)

    # search (once the last message has gone: with no status bar here it lies over the field)
    pg.wait_for_function("[...document.querySelectorAll('.pk-toast')].every(e=>!e.getClientRects().length)")
    pg.click('#sgqi'); pg.wait_for_timeout(250)
    ok(pg.evaluate("document.activeElement.id") == 'sgqi' and pg.evaluate("U.sFocus") and pg.locator('#dock .pk-tabbar').is_visible()
       and pg.locator('#app .sgqrow .scancel').is_visible() and U_TAB(pg) == 'songs', '(Q77) search types in the list\'s own field, with Cancel beside it and the tab bar in reach, still on Songs')
    for q, want in [('carry further', 'River Song'), ('KITCHEN', 'Kitchen Radio'), ('elmwood', 'River Song'), ('candls', 'River Song'),
                    ('carry dress', None), ('lanterns sing', 'Paper Lanterns'), ('example', 'River Song')]:
        pg.fill('#sgqi', q); pg.wait_for_timeout(150)
        got = pg.evaluate("[...document.querySelectorAll('#slist .rowc b')].map(x=>x.textContent)")
        ok((want in got) if want else not got, f'search "{q}" finds {want or "nothing"} ({got})')
    pg.fill('#sgqi', 'elmwood'); pg.keyboard.press('Enter'); pg.wait_for_timeout(200)
    ok(pg.locator('.hitline mark').count() >= 1, 'a lyric match shows the line with the words highlighted')
    pg.click('#slist .rowc >> nth=0'); pg.wait_for_timeout(300); pg.click('[data-a=sgBack]'); pg.wait_for_timeout(300)
    ok(pg.evaluate("U.sFocus") and pg.input_value('#sgqi') == 'elmwood',
       'back from a result returns to the results, still in the field')
    pg.click('#app [data-a=sgQClear]'); pg.wait_for_timeout(200)
    ok('elmwood' in pg.inner_text('main'), 'recent searches are listed')
    pg.mouse.click(200, 500); pg.wait_for_timeout(250)
    ok(not pg.evaluate("U.sFocus") and pg.locator('#dock .pk-tabbar').count() == 1, 'tapping empty space ends an empty search')
    # Q77 Cancel closes the Songs search: the whole list comes back
    pg.click('#sgqi'); pg.wait_for_timeout(250); pg.fill('#sgqi', 'kitchen'); pg.wait_for_timeout(150)
    few = pg.locator('#slist [data-a=sgOpen]').count()
    pg.click('#app [data-a=sgSearchEnd]'); pg.wait_for_timeout(300)
    cl = pg.evaluate("({v:document.querySelector('#sgqi').value,q:U.sq,f:U.sFocus,tab:U.tab})")
    ok(not cl['v'] and not cl['q'] and not cl['f'] and cl['tab'] == 'songs' and pg.locator('#slist [data-a=sgOpen]').count() > few,
       f'(Q77) Cancel ends the search and the whole list shows again ({cl})')

    # Today's pinned songs
    pg.click('[data-a=tab][data-v=today]'); pg.wait_for_timeout(250)
    ok('pinned songs' in pg.inner_text('main').lower() and pg.locator('main [data-a=sgOpen][data-v=today]').count() == 3, 'Today lists pinned songs')
    pg.click('main [data-a=sgOpen][data-v=today] >> nth=0'); pg.wait_for_timeout(300)
    ok(pg.evaluate("U.view") == 'lyr', 'a pinned song opens from Today')
    pg.click('[data-a=sgBack]'); pg.wait_for_timeout(250)
    ok(pg.evaluate("U.tab") == 'today', 'and Back returns to Today')
    pg.click('[data-a=sgAll]'); pg.wait_for_timeout(250); ok(pg.evaluate("U.tab") == 'songs', 'Show all songs opens Songs')

    # Settings is the gear on Today
    pg.click('[data-a=tab][data-v=today]'); pg.wait_for_timeout(200)
    pg.click('#barR [data-a=openSettings]'); pg.wait_for_timeout(250)
    ok(pg.evaluate("U.tab") == 'settings' and pg.locator('#dock .pk-tab.on').get_attribute('data-v') == 'today', 'the gear opens Settings, under Today')
    pg.click('[data-a=setBack]'); pg.wait_for_timeout(250); ok(pg.evaluate("U.tab") == 'today', 'Back returns to Today')
    ok(pg.locator('#dock .pk-tabbar [data-a=tab]').count() == 5 and pg.locator('#dock .pk-tabbar [data-v=settings]').count() == 0, 'the tab bar has five tabs and no Settings')
    ok(pg.evaluate("[...document.querySelectorAll('#dock .pk-tabbar [data-a=tab]')].map(b=>b.dataset.v)") == ['today', 'history', 'songs', 'exercises', 'find'],
       'the tab bar is Today, Progress, Songs, Exercises, Search (3.17; Q77, D24)')

    # backup round trip
    pg.evaluate("U.tab='settings';U.view='set';U.setPg='backup';render()")
    with pg.expect_download() as dl:
        pg.click('[data-a=exportPrep]'); pg.wait_for_function("U.sheet==='exportReady'", timeout=8000); pg.click('[data-a=exportSave]')
    path = os.path.join(OUT, 'songs-backup.json'); dl.value.save_as(path)
    bk = json.load(open(path, encoding='utf-8'))
    ok(any(s.get('sections') and s.get('original') for s in bk['data']['songs']), 'a backup holds the songs with their lyrics, marks and original paste')
    before = pg.evaluate("JSON.stringify(D.songs)")
    pg.evaluate("D.songs=[];save()")
    with pg.expect_file_chooser() as fc: pg.click('[data-a=importPick]')
    fc.value.set_files(path); pg.wait_for_function("U.sheet==='bkReport'", timeout=8000)
    pg.click('[data-a=importYes]')
    # wait for the restore itself, not a fixed time (GitHub's runner can take longer than 1.2 s)
    pg.wait_for_function("n=>D.songs.length===n&&!U.sheet", arg=len(json.loads(before)), timeout=15000); pg.wait_for_timeout(300)
    after = json.loads(pg.evaluate("JSON.stringify(D.songs)")); was = json.loads(before)
    ok(after == was, 'restoring it brings every song back exactly' + ('' if after == was else f' — {[(a, b) for a, b in zip(after, was) if a != b][:1]}'))
    pg.context.close()

    # older songs, damaged songs and future fields
    d = sample()
    good = {"id": "g_2", "name": "Good", "artist": "A", "pinned": True, "added": 1700000000000, "future": {"x": 1},
            "sections": {"x1": {"label": "Chorus", "cue": "", "lines": [["la", "la"]], "ann": {"0:1": {"br": 1, "later": 2}, "5:5": {"br": 1}}, "orphans": [], "colour": "red"}},
            "order": [{"o": "o1", "sid": "x1"}, {"o": "o2", "sid": "missing"}]}
    broken = {"id": "g_3", "name": "Broken", "sections": "oops", "order": [], "original": "[Verse]\nOne two\n\n[Chorus]\nThree four"}
    junk = [None, 5, {"id": "g_4"}, {"name": "no id"}, {"id": "g_5", "name": "Bad bits", "artist": 7, "pinned": "yes", "added": "never", "sections": {}, "order": "x"}]
    d['songs'] = d['songs'] + [good, broken] + junk
    pg = t.page(b, data=d)
    S = pg.evaluate("D.songs")
    ids = [s['id'] for s in S]
    ok(ids == ['g_1', 'g_2', 'g_3', 'g_5'], f'each song is checked on its own: damaged ones are dropped, the rest kept ({ids})')
    g2 = next(s for s in S if s['id'] == 'g_2')
    ok(g2['future'] == {'x': 1} and g2['sections']['x1']['colour'] == 'red', 'fields from a newer version are kept')
    gm = g2['sections']['x1']['marks']
    ok(any(m['type'] == 'note' and m['text'] == 'later: 2' and m['w1'] == 1 for m in gm) and any(m['type'] == 'breath' for m in gm),
       f'an older mark with something unknown on it keeps it as a Note (Q03: nothing dropped) ({gm})')
    ok(all(m['line'] == 0 for m in gm) and '5:5' not in g2['sections']['x1']['ann'] and len(g2['order']) == 1, 'marks on missing words and missing sections are dropped')
    g3 = next(s for s in S if s['id'] == 'g_3')
    ok(len(g3.get('order', [])) == 2 and g3['sections'][g3['order'][1]['sid']]['label'] == 'Chorus', 'damaged lyrics are rebuilt from the original paste')
    g5 = next(s for s in S if s['id'] == 'g_5')
    ok(g5['artist'] == '' and g5['pinned'] is False and g5['added'] > 0 and 'sections' not in g5, 'bad values are replaced with defaults')
    g1 = next(s for s in S if s['id'] == 'g_1')
    ok(g1['name'] == 'Versace on the Floor · bridge' and g1['artist'] == '' and g1['pinned'] is False and g1['added'] > 0, 'a song from before 3.8 is upgraded')
    pg.evaluate("U.tab='songs';render()"); pg.wait_for_timeout(200)
    ok(pg.locator('#app [data-a=sgOpen]').count() == 4, 'every kept song shows in Songs')
    pg.click('#app [data-a=sgOpen][data-k=g_3]'); pg.wait_for_timeout(300)
    ok(pg.locator('.sgsec').count() == 2, 'the rebuilt song opens')
    pg.context.close()

    # an empty app
    pg = t.page(b, data=None)
    pg.click('[data-a=tab][data-v=songs]'); pg.wait_for_timeout(250)
    ok('Add your first song' in pg.inner_text('main') and pg.locator('[data-a=sgSearch]').count() == 0, 'with no songs, Songs invites you to add one')
    t.shot(pg, 'empty')
    pg.context.close()

    # iPad and Mac: covers across the page, a song on its own page (Q78), keyboard shortcuts
    for name, w, h in [('ipad', 820, 1180), ('mac', 1440, 900)]:
        pg = t.page(b, w, h, data=with_song_practice(), **({'ua': None} if name == 'mac' else {}))
        M = 'Control' if name == 'mac' else 'Meta'  # Q13: Cmd only on Apple devices (the 'mac' window here runs Linux)
        pg.evaluate(ADD, ['River song', 'Example band', LYR]); pg.evaluate(ADD, ['Kitchen radio', '', '[Verse]\nCoffee on the counter\n\n[Chorus]\nTurn it up'])
        pg.evaluate("U.tab='songs';U.view=null;render()"); pg.wait_for_timeout(300)
        ok(pg.locator('#app .rowc').count() == 3 and pg.locator('#app .sgsec').count() == 0, f'{name}: the songs across the page')
        pg.click('#app .rowc[data-k] >> text=River Song'); pg.wait_for_timeout(300)
        ok('River Song' in pg.inner_text('#app h1') and pg.evaluate("U.view") == 'lyr', f'{name}: tapping a song opens its page')
        pg.keyboard.press(M + '+e'); pg.wait_for_timeout(250)
        ok(pg.evaluate("U.sEdit") == 'annotate' and pg.locator('#app .sgedseg').count() == 1, f'{name}: Cmd+E edits the song')
        pg.click('#app .sgsec >> nth=0 >> .w >> nth=0'); pg.wait_for_timeout(250)
        ok(pg.locator('#mksheet').count() == 1, f'{name}: the marks sheet opens')
        t.shot(pg, name + '-edit')
        pg.keyboard.press('Escape'); pg.wait_for_timeout(200); ok(pg.locator('#mksheet').count() == 0, f'{name}: Escape closes it')
        pg.keyboard.press(M + '+e'); pg.wait_for_timeout(250); ok(pg.evaluate("U.sEdit") is None, f'{name}: Cmd+E again is Done')
        # 3.22: Cmd+F opens Search; the Songs list keeps its own filter field
        pg.keyboard.press(M + '+f'); pg.wait_for_timeout(250)
        ok(pg.evaluate("document.activeElement.id") == 'fq' and pg.evaluate("U.tab") == 'find', f'{name}: Cmd+F opens Search (3.22)')
        pg.keyboard.type('turn'); pg.wait_for_timeout(200)
        ok('Kitchen Radio' in pg.inner_text('#flist') and pg.evaluate("document.activeElement.id") == 'fq',
           f'{name}: Search updates as you type, keeping the keyboard')
        pg.keyboard.press('Escape'); pg.wait_for_timeout(150)
        # Q13: no tab switch while typing, so the second Escape puts the (now empty) field away first
        pg.keyboard.press(M + '+3'); pg.wait_for_timeout(200)
        ok(pg.evaluate("U.tab") == 'find', f'{name}: Cmd+3 doesn’t switch tabs while typing in Search (Q13)')
        pg.keyboard.press('Escape'); pg.wait_for_timeout(150)
        pg.keyboard.press(M + '+3'); pg.wait_for_timeout(300)
        pg.click('#sgqi'); pg.keyboard.type('turn'); pg.wait_for_timeout(200)
        ok(pg.evaluate("[...document.querySelectorAll('#slist .rowc b')].map(x=>x.textContent)") == ['Kitchen Radio'] and pg.evaluate("document.activeElement.id") == 'sgqi',
           f'{name}: the Songs list still filters in place as you type, keeping the keyboard')
        pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
        pg.evaluate("document.activeElement&&document.activeElement.blur();openSong(D.songs.find(s=>s.name.toLowerCase()==='river song').id)"); pg.wait_for_timeout(200)
        cur = pg.evaluate("U.songId"); pg.keyboard.press('ArrowDown'); pg.wait_for_timeout(250)
        ok(pg.evaluate("U.songId") != cur, f'{name}: arrow keys move between songs')
        pg.keyboard.press(M + '+4'); pg.wait_for_timeout(200); ok(pg.evaluate("U.tab") == 'exercises', f'{name}: Cmd+4 opens Exercises (3.17 tab order)')
        pg.keyboard.press(M + '+3'); pg.wait_for_timeout(200); ok(pg.evaluate("U.tab") == 'songs', f'{name}: Cmd+3 opens Songs')
        pg.keyboard.press(M + '+,'); pg.wait_for_timeout(200); ok(pg.evaluate("U.tab") == 'settings', f'{name}: Cmd+, opens Settings')
        pg.context.close()

    # rotating an iPad while a song is open keeps it open
    pg = t.page(b, 700, 1000, touch=True, data=with_song_practice())
    pg.set_viewport_size({'width': 600, 'height': 1000}); pg.wait_for_timeout(200)
    sid = pg.evaluate(ADD, ['River song', '', LYR]); pg.wait_for_timeout(200)
    ok(pg.evaluate("U.view") == 'lyr', 'narrow: the song opens on its own screen')
    pg.set_viewport_size({'width': 900, 'height': 1000}); pg.wait_for_timeout(300)
    ok(pg.evaluate("U.view") == 'lyr' and pg.evaluate("U.tab") == 'songs' and pg.evaluate("U.songId") == sid and pg.locator('#app .sgsec').count() > 0,
       'wider: the same song stays open')
    pg.context.close()
