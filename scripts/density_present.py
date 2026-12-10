#!/usr/bin/env python3
"""Density profile «present» for HTML slides that a speaker presents (presentation version of a deck).

A reading deck asks: can the slide carry the message on its own? This profile judges slides the speaker talks over: one
visual, few words, no formulas, large type.
    python3 density_present.py words <dir> [--order deck_order.py] [--csv out.csv]   word table only (no browser)
The font metric needs a DOM measurement after rendering (the slide library writes it into the page); without it the
word, formula and title metrics still apply. Built for the HTML structure of the mck-exhibit slide library (title h1,
meta line, body, source footer); adapt the selectors in analyse() for other libraries.

Metrics (calibrated on a first run, reading deck vs presentation version of an 81-slide lecture):
  words     visible words = title + meta + body, tokens with a letter; NOT eyebrow, source/footer, copyright, logo,
            sticker, position icon (pure numbers are reported separately). Budget by slide type:
            content ≤ 35 · architecture/logo diagram ≤ 50 · structure (divider, agenda, framework, summary, goals, hand-over) ≤ 40 ·
            title / break / section: no budget (always OK)
  formula   symbols and maths in title + body: Σ √ ∇ ∂ ∫ Greek letters, ᵀ/² after a variable, ≈ ≤ ≥ ≠ = between
            variables, ×/· between symbols without spaces, <sub>, <sup> with letters, LaTeX (\\frac, ^{…}, _{…}),
            function calls (softmax(…), log(…)), <code>/<pre>/monospace text
  font      median effective body text (DOM measurement × fit) < 26 px
  title     more than 12 words in the action title
Verdict: SPLIT if words > 2 × budget, body text < 20 px, or two or more metrics over; CHECK if exactly one; OK otherwise.

Slide type: <meta name="mck-slide-type" content="content|architecture|structure|title|break|section"> wins (page(…,
slide_type='architecture') writes it); else heuristics: no page()/h1 → section · sources='none: Titel/Title/Cover' or a
stem like 00-title → title · stem «…-break»/«pause» → break · sources='none: Agenda/Trennblatt/Divider/…' or a stem with
divider/agenda/framework/summary/map/overview/goals/handover/recap → structure · ≥ 4 logo images (or ≥ 2 with a schematic/conceptual sticker)
→ architecture · else content.
"""
import argparse, html as _html, importlib.util, pathlib, re, sys
from html.parser import HTMLParser

BUDGET = {'content': 35, 'architecture': 50, 'structure': 40, 'title': None, 'break': None, 'section': None}
T = dict(font=26.0, font_hard=20.0, title_words=12, hard_factor=2.0)

SKIP_CLASSES = {'src', 'srck', 'srcm', 'sd', 'copy', 'eyebrow', 'pos-icon', 'mck-logo', 'mck-sticker'}
SKIP_TAGS = {'script', 'style', 'head', 'title', 'noscript'}
VOID = {'br', 'img', 'hr', 'meta', 'link', 'input', 'source', 'wbr', 'area', 'base', 'col', 'embed', 'param', 'track',
        'path', 'circle', 'rect', 'line', 'polyline', 'polygon', 'ellipse', 'use', 'stop', 'image'}
WORD = re.compile(r"[A-Za-zÀ-ÿ0-9][\w'’%.,\-–/]*")
CODE_TAGS = {'code', 'pre', 'kbd', 'samp'}


class _Parser(HTMLParser):
    """Collects visible text (title, body) outside the skipped classes, the code text and sub/sup contents."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack, self.skip, self.text, self.title, self.code, self.sub, self.sup = [], 0, [], [], [], [], []
        self.in_h1 = self.in_code = self.in_sub = self.in_sup = 0

    def handle_starttag(self, tag, attrs):
        if tag in VOID:
            return
        a = dict(attrs)
        cls = set((a.get('class') or '').split())
        s = tag in SKIP_TAGS or bool(cls & SKIP_CLASSES)
        code = tag in CODE_TAGS or 'monospace' in (a.get('style') or '').lower()
        self.stack.append((tag, s, code))
        self.skip += s
        self.in_code += code
        self.in_h1 += tag == 'h1'
        self.in_sub += tag == 'sub'
        self.in_sup += tag == 'sup'

    def handle_startendtag(self, tag, attrs):
        pass

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        while self.stack:
            t, s, code = self.stack.pop()
            self.skip -= s
            self.in_code -= code
            self.in_h1 -= t == 'h1'
            self.in_sub -= t == 'sub'
            self.in_sup -= t == 'sup'
            if t == tag:
                break

    def handle_data(self, d):
        if self.skip:
            return
        self.text.append(d)
        if self.in_h1:
            self.title.append(d)
        if self.in_code and d.strip():
            self.code.append(d.strip())
        if self.in_sub and d.strip():
            self.sub.append(d.strip())
        if self.in_sup and d.strip():
            self.sup.append(d.strip())


def visible(src):
    p = _Parser()
    p.feed(src)
    return p


def words_of(text):
    toks = WORD.findall(text)
    return sum(1 for w in toks if any(ch.isalpha() for ch in w)), len(toks)


# ---- formula / symbol / code scan (also used by slides-present-version/scripts/pair_check.py on notes) ----
VAR = r"(?:\b[A-Za-z](?:_?\w)?\b|\b[A-Z]{1,3}\b|\))"          # x, d, QK, N, r_1, closing bracket
FORMULA = [
    ('math symbol', re.compile(r'[Σ∑√∇∂∫∏∞∝∈∉⊂⊗⊕∀∃ᵀ]')),
    ('Greek letter', re.compile(r'[α-ωΑ-Ω](?![a-zα-ω]{3})')),   # θ, λ, ᾱ – not Greek words
    ('super/subscript', re.compile(r'(?<![A-Za-z])[A-Za-z][²³⁴-⁹ⁿⁱ]|\)[²³ⁿ]|[₀-₉ₐ-ₜ]')),   # P², d², not footnote¹
    ('relation between variables', re.compile(VAR + r'\s*[≈≤≥≠≡]\s*[\w(]|[\w)]\s*[≈≤≥≠≡]\s*' + VAR)),
    ('equals between letters', re.compile(r'(?<![=<>!])\b[A-Za-z][\w)]{0,6}\s*=\s*[\w(−-]')),
    ('product of symbols', re.compile(r'[A-Za-z0-9)]×[A-Za-z(]|[A-Za-z)]×[0-9]|\b[A-Za-z]\s+×\s+[A-Za-z]\b|[A-Za-z0-9)]·[A-Za-z(]')),
    ('LaTeX', re.compile(r'\\(?:frac|sum|sqrt|cdot|times|alpha|beta|theta|lambda|sigma|mathbf|mathrm|log|exp|top)\b|[\^_]\{')),
    ('function call', re.compile(r'\b(?:softmax|argmax|argmin|sqrt|log|ln|exp|sin|cos|tanh|sigmoid|relu|max|min)\s*\(', re.I)),
    ('fraction of symbols', re.compile(r'\b[A-Za-z]{1,2}/[A-Za-z]{1,2}²|\b[A-Za-z]/√')),
]


def formula_hits(text, code=(), sub=(), sup=()):
    """List of (kind, snippet) for symbols, maths and code in a text (visible slide text or speaker notes)."""
    hits = []
    for kind, rx in FORMULA:
        for m in rx.finditer(text or ''):
            a, b = max(0, m.start() - 12), min(len(text), m.end() + 12)
            hits.append((kind, text[a:b].replace('\n', ' ').strip()))
    hits += [('code', c[:40]) for c in code]
    hits += [('subscript', s[:20]) for s in sub]
    hits += [('superscript', s[:20]) for s in sup if re.search(r'[A-Za-z+\-−]', s)]
    seen, out = set(), []
    for h in hits:
        if h not in seen:
            seen.add(h); out.append(h)
    return out


def notes_formula_hits(md):
    """Formula scan for a speaker-notes markdown file: inline code `…` and fenced blocks count as code."""
    code = re.findall(r'```.*?```|`[^`\n]+`', md, re.S)
    plain = re.sub(r'```.*?```|`[^`\n]+`', ' ', md, flags=re.S)
    return formula_hits(plain, code=[c.strip('`').strip()[:40] for c in code])


# ---- slide type ----
TYPES = tuple(BUDGET)
NONE_TITLE = re.compile(r'none:\s*(titel|title|cover|deckblatt)', re.I)
NONE_BREAK = re.compile(r'none:\s*(pause|break)', re.I)
NONE_STRUCT = re.compile(r'none:\s*(agenda|trennblatt|divider|section|ablauf|schedule|overview|übersicht|framework|map|summary)', re.I)
STEM_STRUCT = re.compile(r'(^|[-_])(divider|agenda|framework|summary|map|overview|toc|contents|uebersicht|zusammenfassung|'
                         r'goals|handover|recap)([-_]|$)', re.I)


def _stem_tokens(stem):
    toks = [t for t in re.split(r'[-_]', stem) if t]
    if toks and len(toks[0]) <= 4 and re.search(r'[A-Z0-9]', toks[0]):   # leading code like BR, 00, P0, E5
        toks = toks[1:]
    return [t.lower() for t in toks]


def logo_count(src):
    """Small images that are logos: <img … object-fit:contain …> up to 60 px high, or an img/class named logo inside the body."""
    b = src.split('class="body"', 1)[-1]
    n = 0
    for tag in re.findall(r'<img\b[^>]*>', b):
        st = re.sub(r'base64,[A-Za-z0-9+/=]+', '', tag)
        h = re.search(r'height:\s*([\d.]+)px', st)
        if ('object-fit:contain' in st.replace(' ', '') or 'logo' in st.lower()) and (not h or float(h.group(1)) <= 60):
            n += 1
    return n


def slide_type(src, stem=''):
    """(type, reason)."""
    m = re.search(r'<meta name="mck-slide-type" content="([a-z]+)"', src)
    if m and m.group(1) in TYPES:
        return m.group(1), 'meta'
    none = (re.search(r'<meta name="fundus-sources" content="([^"]*)"', src) or [None, ''])[1] or ''
    toks = _stem_tokens(stem)
    if 'class="page"' not in src or not re.search(r'<h1\b', src):
        if NONE_TITLE.search(none) or toks in (['title'], ['cover']):
            return 'title', 'no page()/h1, title'
        if NONE_BREAK.search(none) or 'break' in toks or 'pause' in toks:
            return 'break', 'no page()/h1, break'
        return 'section', 'no page()/h1'
    if NONE_TITLE.search(none) or toks in (['title'], ['cover']):
        return 'title', 'sources none / stem'
    if NONE_BREAK.search(none) or toks in (['break'], ['pause'], ['coffee', 'break'], ['lunch']):
        return 'break', 'sources none / stem'
    if NONE_STRUCT.search(none) or STEM_STRUCT.search(stem):
        return 'structure', 'sources none / stem'
    logos = logo_count(src)
    sticker = (re.search(r'data-mck-sticker="([a-z]+)"', src) or [None, ''])[1]
    if logos >= 4 or (logos >= 2 and sticker in ('schematic', 'conceptual')):
        return 'architecture', f'{logos} logos'
    return 'content', 'default'


# ---- measurement and verdict ----
def analyse(path, dom=None):
    """Static analysis of one slide HTML (+ optional DOM measurement dict from density.measure for the font)."""
    p = pathlib.Path(path)
    src = p.read_text(encoding='utf-8', errors='replace')
    typ, why = slide_type(src, p.stem)
    v = visible(src)
    text = ' '.join(v.text)
    title = re.sub(r'\s+', ' ', ' '.join(v.title)).strip()
    w, wall = words_of(text)
    tw = len([t for t in title.split() if re.search(r'\w', t)])
    d = dict(file=str(p), stem=p.stem, type=typ, type_reason=why, budget=BUDGET[typ], words=w, tokens=wall,
             title=title, title_words=tw,
             formula=formula_hits(text, v.code, v.sub, v.sup),
             fmed=(dom or {}).get('fmed'), fit=(dom or {}).get('fit'))
    return d


def verdict(d):
    if d.get('budget') is None:
        return 'OK', [f'{d["type"]} slide: no word budget'], ''
    over, reasons = [], []
    b = d['budget']
    if d['words'] > b:
        over.append('words'); reasons.append(f'{d["words"]} words (> {b}, {d["type"]})')
    if d['formula']:
        over.append('formula')
        reasons.append(f'{len(d["formula"])} formula/symbol/code hit(s): ' + '; '.join(f'{k} «{s}»' for k, s in d['formula'][:3]))
    if d.get('fmed') and d['fmed'] < T['font']:
        over.append('font'); reasons.append(f'body text {d["fmed"]:.1f} px (< {T["font"]:g})')
    if d['title_words'] > T['title_words']:
        over.append('title'); reasons.append(f'title {d["title_words"]} words (> {T["title_words"]})')
    hard = d['words'] > T['hard_factor'] * b or (d.get('fmed') and d['fmed'] < T['font_hard'])
    level = 'SPLIT' if (hard or len(over) >= 2) else 'CHECK' if over else 'OK'
    tip = ''
    if level != 'OK':
        t = []
        if 'words' in over:
            t.append('cut to one visual + 2–4 short labels; move depth to the speaker notes («If asked»)'
                     + ('; or split into two slides' if d['words'] > T['hard_factor'] * b else ''))
        if 'formula' in over:
            t.append('replace maths by a plain picture and a plain sentence (also in the notes)')
        if 'font' in over:
            t.append('fewer elements, larger type – never shrink type')
        if 'title' in over:
            t.append('one plain-language claim ≤ 12 words')
        tip = '; '.join(t)
    return level, reasons, tip


def line(d):
    level, reasons, tip = verdict(d)
    s = f'density[present]: {level} – ' + ', '.join(reasons) if reasons else f'density[present]: {level}'
    if level == 'OK' and d.get('budget') is not None:
        s += f'  [{d["type"]}, {d["words"]}/{d["budget"]} words' + (f', {d["fmed"]:.1f} px' if d.get('fmed') else '') + ']'
    return s + (f' → {tip}' if tip else '')


def report(paths, doms):
    rows = [analyse(p, dm) for p, dm in zip(paths, doms)]
    print(f'{"slide":40s} {"type":12s} {"words":>5s} {"bud":>4s} {"px":>5s} {"tw":>3s} {"fx":>3s}  verdict   (profile present)')
    flagged = []
    for d in rows:
        level, reasons, tip = verdict(d)
        px = f'{d["fmed"]:5.1f}' if d.get('fmed') else '    -'
        bud = str(d['budget']) if d['budget'] is not None else '-'
        print(f'{d["stem"][:40]:40s} {d["type"]:12s} {d["words"]:5d} {bud:>4s} {px} {d["title_words"]:3d} {len(d["formula"]):3d}  {level}')
        if level != 'OK':
            flagged.append((level, d['stem'], reasons, tip))
    print()
    for level, name, reasons, tip in sorted(flagged, key=lambda x: (x[0] != 'SPLIT', x[1])):
        print(f'{level:5s} {name}: ' + ', '.join(reasons) + (f'\n      → {tip}' if tip else ''))
    n_split = sum(1 for f in flagged if f[0] == 'SPLIT')
    print(f'\n{len(rows)} slides (profile present): {n_split} SPLIT, {len(flagged) - n_split} CHECK, '
          f'{len(rows) - len(flagged)} OK')
    return rows


def order_stems(order_file):
    spec = importlib.util.spec_from_file_location('deck_order', order_file)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    order = getattr(mod, 'ORDER', None) or sum((getattr(mod, k) for k in ('LECTURE', 'EXERCISE', 'APPENDIX') if hasattr(mod, k)), [])
    lecture = set(getattr(mod, 'LECTURE', order))
    return list(order), lecture


def words_cli(argv):
    ap = argparse.ArgumentParser(prog='density_present.py words',
                                 description='Visible words per slide (title + body, profile present), no browser needed.')
    ap.add_argument('deck', help='deck folder with <stem>.html')
    ap.add_argument('--order', help='deck_order.py (ORDER, LECTURE, APPENDIX); default: all *.html sorted')
    ap.add_argument('--csv', help='write pos,slide,type,words,budget,part to this CSV')
    a = ap.parse_args(argv)
    deck = pathlib.Path(a.deck)
    if a.order:
        stems, lecture = order_stems(a.order)
    else:
        stems = sorted(p.stem for p in deck.glob('*.html')); lecture = set(stems)
    rows = []
    print(f'  #  {"slide":38s} {"type":12s} words  bud  part')
    for i, s in enumerate(stems, 1):
        f = deck / f'{s}.html'
        part = 'lecture' if s in lecture else 'appendix'
        if not f.exists():
            print(f'{i:3d}  {s:38s} {"":12s} missing'); rows.append((i, s, '', '', '', part)); continue
        d = analyse(f)
        flag = '  >' if d['budget'] is not None and d['words'] > d['budget'] and part == 'lecture' else ''
        print(f'{i:3d}  {s:38s} {d["type"]:12s} {d["words"]:5d}  {d["budget"] if d["budget"] is not None else "-":>3}  {part}{flag}')
        rows.append((i, s, d['type'], d['words'], d['budget'] if d['budget'] is not None else '', part))
    lw = [r[3] for r in rows if r[3] != '' and r[5] == 'lecture']
    if lw:
        over = sum(1 for r in rows if r[3] != '' and r[4] != '' and r[3] > r[4] and r[5] == 'lecture')
        print(f'\nlecture slides: {len(lw)} · mean {sum(lw) / len(lw):.1f} · median {sorted(lw)[len(lw) // 2]} · over budget: {over}')
    if a.csv:
        pathlib.Path(a.csv).write_text('pos,slide,type,words,budget,part\n' + '\n'.join(','.join(map(str, r)) for r in rows) + '\n')
    return 0


if __name__ == '__main__':
    if len(sys.argv) >= 2 and sys.argv[1] == 'words':
        sys.exit(words_cli(sys.argv[2:]))
    print(__doc__)
    sys.exit(2)
