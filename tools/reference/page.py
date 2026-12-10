"""Vocal Sessions · the reference page (Q60): the three reference sheets on one page, to search and filter.

    python3 tools/reference/page.py           write reference/index.html and reference/sheets.js
    python3 tools/reference/page.py --check   exit 1 if either is out of date with the sheets

Reads the sheets themselves (reference/elements.md, reference/saved-data.md, reference/wording.md), so the page can't
say anything the sheets don't. reference/sheets.js holds their rows; reference/index.html is the page, in the app's own
look (grouped lists, light and dark): tabs for Elements, Saved data and Wording, one search across all three, filters
by screen (VS ID) and kind, and Retired rows hidden until Show retired is on. A kit part links to its entry in the
Parts gallery (no live copy of the part). Opened from the repo's Pages address (…/reference/); not linked from the app.
Run it after any of the three sheets changes (elements.py and wording.py don't run it for you).
test_screens.py › page fails when the page is out of date, and opens it once to check every tab fills.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
REF = os.path.join(ROOT, 'reference')
OUT_HTML = os.path.join(REF, 'index.html')
OUT_JS = os.path.join(REF, 'sheets.js')
GALLERY = 'https://imperialfox.github.io/parts-kit/demo/'  # the Parts gallery; each part is #p<number>
sys.path.insert(0, HERE)
import wording as WD  # noqa: E402  (the register's screen names)


def cells(line):
    """A markdown table row's cells, with \\| kept as |."""
    return [c.strip().replace('\\|', '|').replace('&lt;', '<') for c in re.split(r'(?<!\\)\|', line.strip())[1:-1]]


def tables(path):
    """(h2, h3, header, row) for every table row in a sheet."""
    h2 = h3 = ''
    head = None
    for line in open(path, encoding='utf-8').read().splitlines():
        if line.startswith('## '): h2, h3, head = line[3:].strip(), '', None
        elif line.startswith('### '): h3, head = line[4:].strip(), None
        elif line.startswith('|'):
            c = cells(line)
            if head is None: head = c
            elif not all(set(x) <= set('-: ') for x in c): yield h2, h3, head, c
        else: head = None


def retired(st):
    return st.startswith('Retired')


def elements():
    rows = []
    for h2, h3, head, c in tables(os.path.join(REF, 'elements.md')):
        if head[:2] != ['Name', 'Found by']: continue
        d = dict(zip(head, c))
        if h2 == 'Shared': scr, grp = [], 'Shared'
        elif h2 == 'By action': scr, grp = [], 'By action · ' + h3
        else: scr, grp = [h3.split(' · ')[0]], h3
        kit = d.get('Kit part', '')
        rows.append({'k': 'Kit part' if kit else "App's own part", 's': scr, 'g': grp, 'st': d.get('Status', ''),
                     'c': [d['Name'], kit, d.get('Press', ''), d.get('Corner', ''), d.get('Motion', ''), d.get('Reason', ''),
                           d['Found by'], d.get('Was', '')]})
    return {'title': 'Elements', 'cols': ['Name', 'Kit part', 'Press', 'Corner', 'Motion', 'Reason', 'Found by', 'Was'], 'rows': rows}


def saved():
    rows = []
    for h2, h3, head, c in tables(os.path.join(REF, 'saved-data.md')):
        d = dict(zip(head, c))
        if 'Key' in d:
            kind = d['Where'].split(' ')[0] if not d['Where'].startswith('`') else 'IndexedDB'
            rows.append({'k': kind, 's': [], 'g': h2, 'st': d['Status'],
                         'c': [d['Key'], d['Holds'], d['Where'], d['Since'], d['Backed up']]})
        elif 'Field' in d:
            rows.append({'k': h2.replace('fields', 'field').replace('`', ''), 's': [], 'g': h2, 'st': d['Status'],
                         'c': [d['Field'], d['Holds'], h2.replace(' fields', ''), d['Since'], '']})
    return {'title': 'Saved data', 'cols': ['Key', 'Holds', 'Where', 'Since', 'Backed up'], 'rows': rows}


def wording():
    rows = []
    for h2, h3, head, c in tables(os.path.join(REF, 'wording.md')):
        d = dict(zip(head, c))
        if 'Words' in d:
            rows.append({'k': h2, 's': [x for x in d['Screen'].split(', ') if x], 'g': h2, 'st': d['Status'],
                         'c': [d['Words'], d['Part'], d['Files'], d['Screen']]})
        elif 'Call' in d:
            rows.append({'k': h2, 's': [x for x in d['Screen'].split(', ') if x], 'g': h2, 'st': 'Couldn\'t read',
                         'c': [d['Passes'], d['Call'], d['File'], d['Screen']]})
    return {'title': 'Wording', 'cols': ['Words', 'Part', 'Files', 'Screen'], 'rows': rows}


def data():
    reg = WD.register()
    tabs = {'elements': elements(), 'saved': saved(), 'wording': wording()}
    used = sorted({s for t in tabs.values() for r in t['rows'] for s in r['s']})
    names = {v[0]: v[1] for v in reg.values()}
    return {'gallery': GALLERY, 'screens': [[s, names.get(s, '')] for s in used], 'tabs': tabs}


def build():
    d = data()
    L = ['// Built by tools/reference/page.py from the three sheets in this folder; don\'t edit by hand.',
         'window.SHEETS = {', '  "gallery": %s,' % json.dumps(d['gallery']),
         '  "screens": %s,' % json.dumps(d['screens'], ensure_ascii=False), '  "tabs": {']
    for i, (k, t) in enumerate(d['tabs'].items()):
        L.append('    %s: {"title": %s, "cols": %s, "rows": [' % (json.dumps(k), json.dumps(t['title']), json.dumps(t['cols'], ensure_ascii=False)))
        L += ['      %s%s' % (json.dumps(r, ensure_ascii=False), ',' if j < len(t['rows']) - 1 else '') for j, r in enumerate(t['rows'])]
        L.append('    ]}' + (',' if i < len(d['tabs']) - 1 else ''))
    L += ['  }', '};', '']
    return PAGE, '\n'.join(L)


PAGE = r'''<!DOCTYPE html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="color-scheme" content="light dark">
<meta name="robots" content="noindex">
<title>Reference · Vocal Sessions</title>
<!-- Built by tools/reference/page.py (Q60); don't edit by hand. Its rows are in sheets.js. -->
<style>
:root { --bg: #f2f2f7; --card: #fff; --text: #000; --text2: rgba(60,60,67,.6); --sep: rgba(60,60,67,.18); --fill: rgba(118,118,128,.12);
  --accent: #007aff; --red: #ff3b30; --seg: #fff; --r-card: 12px; --font: -apple-system, BlinkMacSystemFont, 'SF Pro Text', system-ui, sans-serif; }
@media (prefers-color-scheme: dark) { :root { --bg: #000; --card: #1c1c1e; --text: #fff; --text2: rgba(235,235,245,.6); --sep: rgba(84,84,88,.6);
  --fill: rgba(118,118,128,.24); --accent: #0a84ff; --red: #ff453a; --seg: #636366; } }
* { box-sizing: border-box; }
html { -webkit-text-size-adjust: 100%; }
body { margin: 0; background: var(--bg); color: var(--text); font: 17px/1.35 var(--font); }
.wrap { max-width: 760px; margin: 0 auto; padding: calc(env(safe-area-inset-top) + 12px) 16px calc(env(safe-area-inset-bottom) + 40px); }
h1 { font-size: 34px; font-weight: 700; letter-spacing: .01em; margin: 8px 4px 2px; }
.sub { color: var(--text2); font-size: 15px; margin: 0 4px 14px; }
.sub a, .row a { color: var(--accent); text-decoration: none; }
.top { position: sticky; top: 0; z-index: 2; background: var(--bg); padding: 8px 0 10px; }
.seg { display: flex; background: var(--fill); border-radius: 9px; padding: 2px; gap: 2px; }
.seg button { flex: 1; border: 0; background: none; color: var(--text); font: 500 13px var(--font); padding: 6px 4px; border-radius: 7px; cursor: pointer; }
.seg button[aria-selected="true"] { background: var(--seg); box-shadow: 0 3px 8px rgba(0,0,0,.12), 0 3px 1px rgba(0,0,0,.04); font-weight: 600; }
.seg small { color: var(--text2); font-weight: 400; }
.search { display: flex; align-items: center; gap: 6px; background: var(--fill); border-radius: 10px; padding: 0 8px; margin-top: 10px; height: 36px; }
.search svg { flex: none; opacity: .6; }
.search input { flex: 1; min-width: 0; border: 0; background: none; color: var(--text); font: 17px var(--font); outline: none; }
.filters { display: flex; gap: 8px; margin-top: 10px; align-items: center; flex-wrap: wrap; }
.filters select { flex: 1 1 130px; min-width: 0; appearance: none; -webkit-appearance: none; border: 0; border-radius: 10px; background: var(--card); color: var(--accent);
  font: 15px var(--font); padding: 8px 10px; }
.switch { display: flex; align-items: center; gap: 8px; font-size: 15px; white-space: nowrap; cursor: pointer; }
.switch input { appearance: none; -webkit-appearance: none; width: 51px; height: 31px; border-radius: 16px; background: var(--fill); position: relative; margin: 0; cursor: pointer;
  transition: background .2s; }
.switch input::after { content: ''; position: absolute; top: 2px; left: 2px; width: 27px; height: 27px; border-radius: 50%; background: #fff;
  box-shadow: 0 3px 8px rgba(0,0,0,.15), 0 3px 1px rgba(0,0,0,.06); transition: transform .2s; }
.switch input:checked { background: #34c759; }
.switch input:checked::after { transform: translateX(20px); }
.count { color: var(--text2); font-size: 13px; text-transform: uppercase; margin: 14px 16px 6px; }
.grp { background: var(--card); border-radius: var(--r-card); overflow: hidden; }
.gh { color: var(--text2); font-size: 13px; text-transform: uppercase; margin: 22px 16px 6px; }
.row { padding: 11px 16px; position: relative; }
.row + .row::before { content: ''; position: absolute; top: 0; left: 16px; right: 0; border-top: .5px solid var(--sep); }
.row .t { font-size: 17px; overflow-wrap: anywhere; }
.row .m { color: var(--text2); font-size: 14px; margin-top: 3px; overflow-wrap: anywhere; }
.row .m b { color: var(--text); font-weight: 500; }
.tag { display: inline-block; font-size: 12px; padding: 1px 7px; border-radius: 8px; background: var(--fill); color: var(--text2); margin: 4px 4px 0 0; }
.tag.ret { color: var(--red); }
code { font: 14px ui-monospace, 'SF Mono', Menlo, monospace; overflow-wrap: anywhere; }
.empty { color: var(--text2); text-align: center; padding: 22px 16px; }
mark { background: rgba(255,204,0,.35); color: inherit; border-radius: 3px; }
</style>
</head>
<body>
<div class="wrap">
  <h1>Reference</h1>
  <p class="sub">Vocal Sessions' three reference sheets: <a href="elements.md">elements</a>, <a href="saved-data.md">saved data</a> and <a href="wording.md">wording</a>. Built from the sheets, so it says only what they say.</p>
  <div class="top">
    <div class="seg" role="tablist" id="tabs"></div>
    <label class="search"><svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true"><circle cx="7" cy="7" r="5.2" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M11 11l3.6 3.6" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>
      <input id="q" type="search" placeholder="Search all three" aria-label="Search all three sheets" autocomplete="off" autocapitalize="off" spellcheck="false"></label>
    <div class="filters">
      <select id="scr" aria-label="Screen"></select>
      <select id="kind" aria-label="Kind"></select>
      <label class="switch"><input type="checkbox" id="ret" role="switch" aria-label="Show retired"> Show retired</label>
    </div>
  </div>
  <div class="count" id="count"></div>
  <div id="list"></div>
</div>
<script src="sheets.js"></script>
<script>
(() => {
  const S = window.SHEETS, $ = (id) => document.getElementById(id);
  const st = { tab: 'elements', q: '', scr: '', kind: '', ret: false };
  const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  // the sheets' own markdown: `code`, **bold** and [links](…)
  const md = (s) => esc(s).replace(/`([^`]+)`/g, '<code>$1</code>').replace(/\*\*([^*]+)\*\*/g, '<b>$1</b>')
    .replace(/\[([^\]]+)\]\(([^)\s]+)\)/g, (m, t, u) => '<a href="' + u + '">' + t + '</a>');
  const kit = (s) => esc(s).replace(/(^|, )(\d+) ([^,]+)/g, (m, a, n, l) => a + '<a href="' + S.gallery + '#p' + n + '" target="_blank" rel="noopener">' + n + ' ' + l + '</a>');
  const INLINE = ['Kit part', 'Press', 'Corner', 'Motion', 'Part', 'Where', 'Since', 'Backed up'];
  const isRet = (r) => /^Retired/.test(r.st);
  const words = (s) => s.toLowerCase().split(/\s+/).filter(Boolean);
  function match(r) {
    if (!st.ret && isRet(r)) return false;
    if (st.scr && !r.s.includes(st.scr)) return false;
    const hay = (r.c.join(' ') + ' ' + r.g + ' ' + r.k + ' ' + r.s.join(' ')).toLowerCase();
    return words(st.q).every((w) => hay.includes(w));
  }
  const rowsOf = (k) => S.tabs[k].rows.filter(match);
  function tabs() {
    $('tabs').innerHTML = Object.entries(S.tabs).map(([k, t]) => '<button role="tab" data-t="' + k + '" aria-selected="' + (k === st.tab) + '">' + esc(t.title) +
      ' <small>' + rowsOf(k).length + '</small></button>').join('');
  }
  function options() {
    const kinds = [...new Set(S.tabs[st.tab].rows.map((r) => r.k))];
    if (!kinds.includes(st.kind)) st.kind = '';
    $('kind').innerHTML = '<option value="">Every kind</option>' + kinds.map((k) => '<option' + (k === st.kind ? ' selected' : '') + ' value="' + esc(k) + '">' + esc(k) + '</option>').join('');
    $('scr').innerHTML = '<option value="">Every screen</option>' + S.screens.map(([id, n]) => '<option value="' + id + '"' + (id === st.scr ? ' selected' : '') + '>' + id + ' · ' + esc(n) + '</option>').join('');
  }
  function row(t, r) {
    const c = t.cols, main = st.tab === 'elements' || st.tab === 'saved' ? md('`' + r.c[0].replace(/`/g, '') + '`') : md(r.c[0]);
    const cell = ([h, v]) => '<b>' + esc(h) + '</b> ' + (h === 'Kit part' ? kit(v) : md(v));
    const all = c.slice(1).map((h, i) => [h, r.c[i + 1]]).filter(([h, v]) => v && v !== '—' && !(st.tab === 'wording' && h === 'Screen'));
    // short values next to each other share one line: Kit part · Press · Corner · Motion, Where · Since · Backed up
    const lines = [];
    all.forEach((x, i) => (i && INLINE.includes(x[0]) && INLINE.includes(all[i - 1][0]) ? lines[lines.length - 1].push(x) : lines.push([x])));
    const meta = lines.map((l) => '<div class="m">' + l.map(cell).join(' · ') + '</div>').join('');
    const tags = r.s.map((s) => '<span class="tag">' + s + '</span>').join('') + (isRet(r) ? '<span class="tag ret">' + esc(r.st) + '</span>' : '');
    return '<div class="row"><div class="t">' + main + '</div>' + meta + (tags ? '<div>' + tags + '</div>' : '') + '</div>';
  }
  function draw() {
    tabs();
    const t = S.tabs[st.tab], rows = rowsOf(st.tab).filter((r) => !st.kind || r.k === st.kind);
    const hidden = st.ret ? 0 : t.rows.filter(isRet).length;
    $('count').textContent = rows.length + ' of ' + t.rows.length + (hidden ? ' · ' + hidden + ' retired hidden' : '');
    let h = '', g = null, open = false;
    for (const r of rows) {
      if (r.g !== g) { if (open) h += '</div>'; g = r.g; h += '<div class="gh">' + md(g) + '</div><div class="grp">'; open = true; }
      h += row(t, r);
    }
    if (open) h += '</div>';
    $('list').innerHTML = h || '<div class="grp"><div class="empty">Nothing here' + (st.q || st.scr || st.kind ? ' for this search' : '') + '.</div></div>';
  }
  $('tabs').addEventListener('click', (e) => { const b = e.target.closest('button'); if (b) { st.tab = b.dataset.t; options(); draw(); } });
  $('q').addEventListener('input', (e) => { st.q = e.target.value; draw(); });
  $('scr').addEventListener('change', (e) => { st.scr = e.target.value; draw(); });
  $('kind').addEventListener('change', (e) => { st.kind = e.target.value; draw(); });
  $('ret').addEventListener('change', (e) => { st.ret = e.target.checked; draw(); });
  options();
  draw();
})();
</script>
</body>
</html>
'''


if __name__ == '__main__':
    page, js = build()
    if '--check' in sys.argv:
        same = all(os.path.exists(p) and open(p, encoding='utf-8').read() == t for p, t in ((OUT_HTML, page), (OUT_JS, js)))
        print('reference/index.html and sheets.js are ' + ('up to date' if same else 'out of date: run python3 tools/reference/page.py'))
        sys.exit(0 if same else 1)
    open(OUT_HTML, 'w', encoding='utf-8').write(page)
    open(OUT_JS, 'w', encoding='utf-8').write(js)
    print('wrote reference/index.html and reference/sheets.js')
