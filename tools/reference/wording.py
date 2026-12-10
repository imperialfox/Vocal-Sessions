"""Vocal Sessions · the wording sheet (Q60): every piece of text the app shows, in one list, read from the code.

    python3 tools/reference/wording.py           write reference/wording.md
    python3 tools/reference/wording.py --check   exit 1 if reference/wording.md is out of date

Scans js/ (no browser, so it takes about a second) for six kinds of words: toasts (toast(), toastBtn()), alerts and
action sheets (confirmSheet(), choiceSheet()), empty states (class="empty"), button labels (<button>…</button>), screen
reader labels (aria-label) and the fixed word lists in js/content.js (HOW_WORDS, TAKE_WORDS, EX_WORDS, EX_WHY …).
Text built from values shows a slot named after the value: 'Deleted ' + s.name gives `Deleted {name}`. Text that is
only a value (toast(msg)) can't be read, so it goes in the Couldn't read section rather than being guessed. Each row
has the words, the files they're in and, where the code says, the screen (VS ID): a sheet's branch (s === 'delEx')
or a screen's own drawing function (SCREEN_FUNCS below). Not read: the parts kit's own words (js/parts-kit.js), the
libraries (js/vendor, tonal, musictheory, pitchy) and the register. test_screens.py › wording fails when the sheet is
out of date. See MAINTAINING › Screen IDs › The wording sheet.
"""
import html
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
JS = os.path.join(ROOT, 'js')
OUT = os.path.join(ROOT, 'reference', 'wording.md')
SKIP = {'parts-kit.js', 'register.js', 'tonal.js', 'musictheory.js', 'pitchy.js'}
# a screen's own drawing function, and the screen (register key) it draws
SCREEN_FUNCS = {
    'scrToday': 'tab:today', 'scrTakes': 'view:takes', 'scrHistory': 'tab:history', 'scrAll': 'view:all',
    'scrExercises': 'tab:exercises', 'scrEx': 'view:ex', 'scrSong': 'view:song', 'scrSongs': 'tab:songs',
    'scrSongView': 'view:lyr', 'scrSettings': 'tab:settings', 'scrLog': 'view:log', 'ckCheckPage': 'view:ckCheck',
    'tdDaySheet': 'sheet:tdDay', 'calendarSheet': 'sheet:calendar',
}
# calls that only pass their text through, so the slot is named after what's inside
WRAP = {'esc', 'String', 'Number', 'escA', 'attr', 'encodeURIComponent', 'trim', 'Math', 'round'}
# values that are pictures, not words: they add nothing to the text
ICONS = {'ICON', 'GLYPH', 'FACT_ICON', 'icon', 'ic', 'svgIcon', 'IC'}
KEYWORDS = {'return', 'typeof', 'case', 'do', 'else', 'in', 'of', 'new', 'delete', 'void', 'throw', 'instanceof', 'yield', 'await'}
KINDS = [('toast', 'Toasts', 'Short messages at the bottom of the screen (toast(), toastBtn(); a button is shown in brackets).'),
         ('alert', 'Alerts and action sheets', 'confirmSheet() (the kit\'s alert) and choiceSheet() (the kit\'s action sheet): the title, the message, each button.'),
         ('empty', 'Empty states', 'What a list says when it has nothing in it (class="empty").'),
         ('button', 'Button labels', 'The words on a button (<button>…</button>), icons left out.'),
         ('aria', 'Screen reader labels', 'What VoiceOver reads for a part (aria-label).'),
         ('list', 'Fixed word lists', 'The quick words in js/content.js.')]
CAP = 8
RANK = {'Title': 0, 'Action sheet': 0, 'Message': 1, 'Button': 2, 'Option': 2, 'Cancel': 3}
WORD_LISTS = re.compile(r'^(HOW_WORDS|TAKE_WORDS|EX_WORDS(_DEFAULT)?|EX_WHY(_DEFAULT|_ALL)?)$')


# ---------------------------------------------------------------- a small JavaScript lexer
class Tok:
    __slots__ = ('k', 'v', 'a', 'b', 'parts', 'i')

    def __init__(self, k, v, a, b, parts=None):
        self.k, self.v, self.a, self.b, self.parts = k, v, a, b, parts  # k: str tpl id num p re


PUNCT = ['>>>=', '...', '===', '!==', '**=', '<<=', '>>=', '>>>', '&&=', '||=', '??=', '=>', '==', '!=', '<=', '>=', '&&', '||',
         '??', '?.', '++', '--', '+=', '-=', '*=', '/=', '%=', '&=', '|=', '^=', '**', '<<', '>>']
ESC = {'n': '\n', 't': '\t', 'r': '', 'b': '', 'f': '', 'v': '', '0': ''}


def unescape(s):
    out, i = [], 0
    while i < len(s):
        c = s[i]
        if c != '\\': out.append(c); i += 1; continue
        n = s[i + 1] if i + 1 < len(s) else ''
        if n == 'u':
            if s[i + 2:i + 3] == '{':
                j = s.index('}', i); out.append(chr(int(s[i + 3:j], 16))); i = j + 1
            else: out.append(chr(int(s[i + 2:i + 6], 16))); i += 6
        elif n == 'x': out.append(chr(int(s[i + 2:i + 4], 16))); i += 4
        elif n == '\n': i += 2
        else: out.append(ESC.get(n, n)); i += 2
    return ''.join(out)


def lex(src, i=0, stop=None):
    """Tokens from src[i:], until an unmatched '}' when stop is '}' (a template's ${…}). Returns (tokens, end)."""
    toks, depth, n = [], 0, len(src)

    def regex_ok():
        if not toks: return True
        t = toks[-1]
        if t.k in ('str', 'tpl', 'num', 're'): return False
        if t.k == 'id': return t.v in KEYWORDS
        return t.v not in (')', ']', '}')
    while i < n:
        c = src[i]
        if c in ' \t\r\n': i += 1; continue
        if src.startswith('//', i): j = src.find('\n', i); i = n if j < 0 else j; continue
        if src.startswith('/*', i): i = src.index('*/', i + 2) + 2; continue
        if c in '\'"':
            j = i + 1
            while src[j] != c: j += 2 if src[j] == '\\' else 1
            toks.append(Tok('str', unescape(src[i + 1:j]), i, j + 1)); i = j + 1; continue
        if c == '`':
            parts, j, buf = [], i + 1, []
            while src[j] != '`':
                if src[j] == '\\': buf.append(src[j:j + 2]); j += 2
                elif src.startswith('${', j):
                    parts.append(('s', unescape(''.join(buf)))); buf = []
                    sub, j = lex(src, j + 2, '}'); parts.append(('e', sub)); j += 1
                else: buf.append(src[j]); j += 1
            parts.append(('s', unescape(''.join(buf))))
            toks.append(Tok('tpl', None, i, j + 1, parts)); i = j + 1; continue
        if c.isalpha() or c in '_$':
            m = re.compile(r'[\w$]+').match(src, i); toks.append(Tok('id', m.group(), i, m.end())); i = m.end(); continue
        if c.isdigit() or (c == '.' and i + 1 < n and src[i + 1].isdigit()):
            m = re.compile(r'(0[xXbBoO][\da-fA-F_]+|[\d_]*\.?[\d_]+(e[+-]?\d+)?)n?').match(src, i)
            toks.append(Tok('num', m.group(), i, m.end())); i = m.end(); continue
        if c == '/' and regex_ok():
            j, cls = i + 1, False
            while True:
                d = src[j]
                if d == '\\': j += 2; continue
                if d == '[': cls = True
                elif d == ']': cls = False
                elif d == '/' and not cls: break
                j += 1
            j += 1
            while j < n and src[j].isalpha(): j += 1
            toks.append(Tok('re', src[i:j], i, j)); i = j; continue
        if stop and c == '}' and depth == 0: return toks, i
        p = next((q for q in PUNCT if src.startswith(q, i)), c)
        if p == '?.' and i + 2 < n and src[i + 2].isdigit(): p = '?'
        if p in ('(', '[', '{'): depth += 1
        elif p in (')', ']', '}'): depth -= 1
        toks.append(Tok('p', p, i, i + len(p))); i += len(p)
    return toks, i


OPEN, CLOSE = {'(': ')', '[': ']', '{': '}'}, {')', ']', '}'}


def match(toks, i):
    """Index of the bracket closing the one at i."""
    d = 0
    for j in range(i, len(toks)):
        if toks[j].k == 'p' and toks[j].v in OPEN: d += 1
        elif toks[j].k == 'p' and toks[j].v in CLOSE:
            d -= 1
            if d == 0: return j
    return len(toks) - 1


def split_top(toks, seps):
    out, cur, d = [], [], 0
    for t in toks:
        if t.k == 'p' and t.v in OPEN: d += 1
        elif t.k == 'p' and t.v in CLOSE: d -= 1
        if d == 0 and t.k == 'p' and t.v in seps: out.append(cur); cur = []
        else: cur.append(t)
    out.append(cur)
    return out


def strip_parens(toks):
    while len(toks) >= 2 and toks[0].v == '(' and toks[0].k == 'p' and match(toks, 0) == len(toks) - 1: toks = toks[1:-1]
    return toks


def has_text(toks):
    return any(t.k == 'str' or t.k == 'tpl' for t in toks)


# ---------------------------------------------------------------- an expression's text, with slots for values
def product(ops):
    """Every way the operands' variants join; past CAP, each operand's variants once over the first of the rest."""
    total = 1
    for o in ops: total *= len(o)
    if total <= CAP:
        out = ['']
        for o in ops: out = [a + b for a in out for b in o]
        return out
    base = [o[0] for o in ops]
    out = [''.join(base)]
    for k, o in enumerate(ops):
        for v in o[1:]: out.append(''.join(base[:k] + [v] + base[k + 1:]))
    return out


def slot(toks):
    toks = strip_parens(toks)
    if not toks: return ''
    if toks[0].k == 'id' and (toks[0].v in ICONS or re.search(r'(ICON|Icon|HTML|Html|SVG|Svg)', toks[0].v)): return None
    if toks[0].k == 'num' and len(toks) == 1: return toks[0].v
    if toks[0].k == 'id' and len(toks) > 1 and toks[1].v == '(' and toks[0].v in WRAP and match(toks, 1) == len(toks) - 1:
        return slot(split_top(toks[2:-1], {','})[0])
    # a chain a.b.c(…): the last name before a call, or the last name
    ids, j = [], 0
    while j < len(toks):
        t = toks[j]
        if t.k == 'id' and t.v not in WRAP and t.v not in KEYWORDS and t.v not in ('this', 'length', 'join', 'map', 'filter', 'toFixed', 'slice'):
            ids.append(t.v)
        if t.k == 'p' and t.v in OPEN and ids: break  # the call's own name, not its arguments
        j += 1
    if not ids: ids = [t.v for t in toks if t.k == 'id' and t.v not in WRAP and t.v not in KEYWORDS]
    return ids[-1] if ids else '…'


def render(toks, used=None):
    """The text variants of an expression: string pieces as they are, values as {slot}, a choice (a ? 'x' : 'y') as
    one variant each. used collects the string tokens read, so they aren't read again on their own."""
    toks = strip_parens(toks)
    if not toks: return ['']
    # a choice
    d, q = 0, None
    for j, t in enumerate(toks):
        if t.k == 'p' and t.v in OPEN: d += 1
        elif t.k == 'p' and t.v in CLOSE: d -= 1
        elif d == 0 and t.k == 'p' and t.v == '?': q = j; break
    if q is not None:
        d, nest = 0, 0
        for j in range(q + 1, len(toks)):
            t = toks[j]
            if t.k == 'p' and t.v in OPEN: d += 1
            elif t.k == 'p' and t.v in CLOSE: d -= 1
            elif d == 0 and t.k == 'p' and t.v == '?': nest += 1
            elif d == 0 and t.k == 'p' and t.v == ':':
                if nest: nest -= 1
                else:
                    a, b = render(toks[q + 1:j], used), render(toks[j + 1:], used)
                    return list(dict.fromkeys(a + b))
    for sep in ('||', '??'):
        parts = split_top(toks, {sep})
        if len(parts) > 1 and any(has_text(p) for p in parts):
            out = []
            for p in parts: out += render(p, used) if has_text(p) else ['{%s}' % (slot(p) or '')]
            return list(dict.fromkeys(out))
    parts = split_top(toks, {'&&'})
    if len(parts) > 1: return render(parts[-1], used) if has_text(parts[-1]) else ['{%s}' % (slot(parts[-1]) or '')]
    ops = []
    for o in split_top(toks, {'+'}):
        o2 = strip_parens(o)
        if len(o2) == 1 and o2[0].k == 'str':
            if used is not None: used.add(id(o2[0]))
            ops.append([o2[0].v])
        elif len(o2) == 1 and o2[0].k == 'tpl':
            if used is not None: used.add(id(o2[0]))
            ops.append(tpl(o2[0], used))
        elif len(o2) < len(o) and has_text(o2):
            ops.append(render(o2, used))
        elif not o2: continue
        else:
            s = slot(o2)
            ops.append([''] if s is None else ['{%s}' % s])
    return product(ops) if ops else ['']


def tpl(t, used):
    ops = []
    for kind, v in t.parts:
        if kind == 's': ops.append([v])
        else:
            if has_text(v): ops.append(render(v, used))
            else:
                s = slot(v)
                ops.append([''] if s is None else ['{%s}' % s])
    return product(ops)


def chain_end(toks, i):
    """Where the + chain starting at the string token i ends."""
    j = i
    while True:
        j = operand_end(toks, j)
        if j < len(toks) and toks[j].k == 'p' and toks[j].v == '+': j += 1
        else: return j


def operand_end(toks, j):
    while j < len(toks) and toks[j].k == 'p' and toks[j].v in ('!', '-', '~'): j += 1
    if j < len(toks) and toks[j].k == 'id' and toks[j].v in ('typeof', 'new', 'void'): j += 1
    if j >= len(toks): return j
    if toks[j].k == 'p' and toks[j].v in OPEN: j = match(toks, j) + 1
    else: j += 1
    while j < len(toks):
        t = toks[j]
        if t.k == 'p' and t.v in ('.', '?.') and j + 1 < len(toks): j += 2 if toks[j + 1].k == 'id' else 1
        elif t.k == 'p' and t.v in ('(', '['): j = match(toks, j) + 1
        elif t.k == 'tpl': j += 1
        else: break
    return j


def all_toks(toks):
    """Every token, and the tokens inside each template's ${…}, as separate lists to scan."""
    yield toks
    for t in toks:
        if t.k == 'tpl':
            for kind, v in t.parts:
                if kind == 'e': yield from all_toks(v)


# ---------------------------------------------------------------- where: files and screens
def register():
    src = open(os.path.join(JS, 'register.js'), encoding='utf-8').read()
    out = {}
    for m in re.finditer(r"id: '(VS-\d+)',\s*name: '((?:[^'\\]|\\.)*)',[^}]*?key: '([^']+)'", src, re.S):
        out[m.group(3)] = (m.group(1), m.group(2).replace('\\', ''))
    return out


def screen_marks(toks, reg):
    """(start, end, screen ID): a screen's own drawing function (SCREEN_FUNCS) and each sheet's branch in the code
    that draws sheets (if (s === 'delEx') …, which === 'sgTakeDel'), innermost last."""
    marks = []
    for i, t in enumerate(toks):
        if t.k == 'id' and t.v == 'function' and i + 2 < len(toks) and toks[i + 1].v in SCREEN_FUNCS:
            k = SCREEN_FUNCS[toks[i + 1].v]
            j = next((j for j in range(i, len(toks)) if toks[j].v == '{'), None)
            if j is not None and k in reg: marks.append((t.a, toks[match(toks, j)].b, reg[k][0]))
        if t.k == 'id' and t.v == 'if' and i + 4 < len(toks) and toks[i + 1].v == '(' and toks[i + 2].v in ('s', 'which') \
                and toks[i + 3].v == '===' and toks[i + 4].k == 'str' and 'sheet:' + toks[i + 4].v in reg:
            c = match(toks, i + 1) + 1
            if c >= len(toks): continue
            if toks[c].v == '{': e = match(toks, c)
            else:
                e, d = c, 0
                while e < len(toks):
                    v = toks[e].v if toks[e].k == 'p' else None
                    if v in OPEN: d += 1
                    elif v in CLOSE:
                        d -= 1
                        if d < 0: e -= 1; break
                    elif v == ';' and d == 0: break
                    elif d == 0 and toks[e].k == 'id' and toks[e].v == 'else': e -= 1; break
                    e += 1
            marks.append((t.a, toks[min(e, len(toks) - 1)].b, reg['sheet:' + toks[i + 4].v][0]))
    return marks


def where(marks, off):
    s = None
    for a, b, sid in marks:
        if a <= off < b: s = sid
    return s


# ---------------------------------------------------------------- reading the words
def clean(s, html_text=True):
    s = re.sub(r'<[^>]*>', ' ', s) if html_text else s
    s = html.unescape(s) if html_text else s
    return re.sub(r'\s+', ' ', s).strip()


def parts_text(s):
    """A button's words: the pieces between its tags joined with ' · ' (bold and italic stay in their piece)."""
    s = re.sub(r'<small\b.*?</small>', '', s, flags=re.S)
    s = re.sub(r'</?(b|i|em|strong|u)\b[^>]*>', '', s)
    return ' · '.join(p for p in (clean(x) for x in re.split(r'<[^>]*>', s)) if p)


def words_ok(s):
    return bool(re.search(r'[A-Za-z]', re.sub(r'\{[^}]*\}', '', s)))


def sources():
    return {f: open(os.path.join(JS, f), encoding='utf-8').read() for f in sorted(os.listdir(JS)) if f.endswith('.js') and f not in SKIP}


def read(srcs=None, reg=None):
    """rows: {kind: {(part, words): {'files', 'screens', 'at'}}}, and the Couldn't read list."""
    srcs = srcs if srcs is not None else sources()
    reg = reg or register()
    rows = {k[0]: {} for k in KINDS}
    cant = []

    def add(kind, part, text, f, off, marks, order):
        if not words_ok(text): return
        r = rows[kind].setdefault((part, text), {'files': set(), 'screens': set(), 'at': order})
        r['files'].add(f)
        sid = where(marks, off)
        if sid: r['screens'].add(sid)
    for fi, (f, src) in enumerate(srcs.items()):
        toks, _ = lex(src)
        marks = screen_marks(toks, reg)
        order = lambda off: (fi, off)
        if f == 'content.js': lists(toks, f, add, marks)
        # calls: toasts, alerts, action sheets
        for ts in all_toks(toks):
            for i, t in enumerate(ts):
                if t.k != 'id' or i + 1 >= len(ts) or ts[i + 1].v != '(' or (i and ts[i - 1].v in ('.', 'function', '?.')): continue
                if t.v not in ('toast', 'toastBtn', 'confirmSheet', 'choiceSheet'): continue
                args = split_top(ts[i + 2:match(ts, i + 1)], {','})
                if not args or not args[0]: continue
                expr = src[args[0][0].a:args[0][-1].b]

                def txt(a, html_text=False):
                    return [clean(v, html_text) for v in render(a)]
                if t.v in ('toast', 'toastBtn'):
                    vs = [v for v in txt(args[0]) if words_ok(v)]
                    if not vs: cant.append((f, t.v, re.sub(r'\s+', ' ', expr), where(marks, t.a))); continue
                    btn = ' [%s]' % ' / '.join(txt(args[1])) if t.v == 'toastBtn' and len(args) > 1 else ''
                    for v in vs: add('toast', 'Toast', v + btn, f, t.a, marks, order(t.a))
                elif t.v == 'confirmSheet':
                    names = ['Title', 'Message', 'Button', None, None, 'Cancel']
                    for k, a in enumerate(args[:6]):
                        if not names[k] or not a: continue
                        vs = [v for v in txt(a, True) if words_ok(v)]
                        if not vs and k < 3: cant.append((f, 'confirmSheet › ' + names[k].lower(), re.sub(r'\s+', ' ', src[a[0].a:a[-1].b]), where(marks, t.a)))
                        for v in vs: add('alert', names[k], v, f, t.a, marks, order(t.a))
                else:
                    for v in txt(args[0], True): add('alert', 'Action sheet', v, f, t.a, marks, order(t.a))
                    if len(args) > 1:
                        for body in render(args[1]):
                            for m in re.finditer(r'<button\b[^>]*>(.*?)</button>', body, re.S):
                                add('alert', 'Option', parts_text(m.group(1)), f, t.a, marks, order(t.a))
        # chains of text: buttons, screen reader labels, empty states
        for ts in all_toks(toks):
            used = set()
            for i, t in enumerate(ts):
                if t.k not in ('str', 'tpl') or id(t) in used: continue
                end = chain_end(ts, i)
                for v in render(ts[i:end], used):
                    html_chain(v, f, t.a, marks, add, order(t.a))
            # aria-label set from code
            for i, t in enumerate(ts):
                if t.k == 'id' and t.v == 'setAttribute' and i + 2 < len(ts) and ts[i + 2].k == 'str' and ts[i + 2].v == 'aria-label':
                    args = split_top(ts[i + 2:match(ts, i + 1)], {','})
                    if len(args) > 1:
                        for v in render(args[1]): add('aria', 'Label', clean(v), f, t.a, marks, order(t.a))
    return rows, cant


def html_chain(v, f, off, marks, add, order):
    if '<' not in v and 'aria-label' not in v: return
    for m in re.finditer(r'aria-label="([^"]*)"', v): add('aria', 'Label', clean(m.group(1)), f, off, marks, order)
    for m in re.finditer(r'<button\b[^>]*>(.*?)</button>', v, re.S):
        add('button', 'Button', parts_text(m.group(1)), f, off, marks, order)
    for m in re.finditer(r'class="empty[^"]*"[^>]*>(.*?)</div>', v, re.S): add('empty', 'Empty', clean(m.group(1)), f, off, marks, order)


def lists(toks, f, add, marks):
    for i, t in enumerate(toks):
        if not (t.k == 'id' and t.v == 'const' and i + 3 < len(toks) and WORD_LISTS.match(toks[i + 1].v) and toks[i + 2].v == '='): continue
        name, o = toks[i + 1].v, i + 3
        body = toks[o + 1:match(toks, o)]
        if toks[o].v == '[':
            add('list', name, ' · '.join(x.v for x in body if x.k == 'str'), f, t.a, marks, (99, t.a))
        else:
            j = 0
            while j < len(body):
                if body[j].k in ('id', 'str') and j + 2 < len(body) and body[j + 1].v == ':' and body[j + 2].v == '[':
                    e = match(body, j + 2)
                    add('list', '%s › %s' % (name, body[j].v), ' · '.join(x.v for x in body[j + 3:e] if x.k == 'str'), f, t.a, marks, (99, body[j].a))
                    j = e
                j += 1


# ---------------------------------------------------------------- the sheet
def build(srcs=None, reg=None):
    reg = reg or register()
    rows, cant = read(srcs, reg)
    names = {v[0]: v[1] for v in reg.values()}
    esc = lambda s: s.replace('|', '\\|').replace('<', '&lt;').replace('`', 'ʼ')
    total = sum(len(r) for r in rows.values())
    L = ['# Wording sheet · Vocal Sessions', '',
         'Every piece of text the app shows, read from the code: toasts, alerts and action sheets, empty states, button labels, '
         'screen reader labels and the fixed word lists. Written by `tools/reference/wording.py` from `js/` (no browser); '
         '**built, don\'t edit**: change the words in the code, then run the script. A value inside the text shows as a slot '
         'named after it (`Deleted {name}`); a choice in the code (`a ? \'On\' : \'Off\'`) gives a row for each. Screen is the '
         'VS ID where the code says (a sheet\'s branch, or a screen\'s own drawing function); blank when it\'s shown from more '
         'than one place. Not read: the parts kit\'s own words (`js/parts-kit.js`) and the libraries. '
         'See [MAINTAINING › Screen IDs › The wording sheet](../MAINTAINING.md#the-wording-sheet).', '',
         '**%d rows: %s. %d couldn\'t be read.**' % (total, ', '.join('%d %s' % (len(rows[k]), t.lower()) for k, t, _ in KINDS), len(cant)), '']
    for k, title, note in KINDS:
        L += ['## ' + title, '', note, '', '| Words | Part | Files | Screen | Status |', '|---|---|---|---|---|']
        for (part, text), r in sorted(rows[k].items(), key=lambda kv: (kv[1]['at'], RANK.get(kv[0][0], 9), kv[0])):
            scr = ', '.join(sorted(r['screens']))
            L.append('| %s | %s | %s | %s | In use |' % (esc(text), part, ', '.join('`%s`' % x for x in sorted(r['files'])), scr))
        L.append('')
    L += ['## Couldn\'t read', '', 'Text the code builds entirely from a value, so the scan can\'t say what it is. Each is listed with '
          'what the code passes; the words are wherever that value is made.', '', '| Call | Passes | File | Screen |', '|---|---|---|---|']
    for f, call, expr, sid in sorted(set(cant)):
        L.append('| `%s` | `%s` | `%s` | %s |' % (call, esc(expr[:90]).replace('`', 'ʼ'), f, sid or ''))
    L += ['', 'Screens: ' + ', '.join('%s · %s' % (i, names[i]) for i in sorted({s for r in rows.values() for v in r.values() for s in v['screens']}))]
    return '\n'.join(L).rstrip() + '\n'


if __name__ == '__main__':
    text = build()
    if '--check' in sys.argv:
        same = os.path.exists(OUT) and open(OUT, encoding='utf-8').read() == text
        print('reference/wording.md is ' + ('up to date' if same else 'out of date: run python3 tools/reference/wording.py'))
        sys.exit(0 if same else 1)
    open(OUT, 'w', encoding='utf-8').write(text)
    print('wrote reference/wording.md')
