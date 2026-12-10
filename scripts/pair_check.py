#!/usr/bin/env python3
"""pair_check.py – compare a presentation version (dst) with its detailed reading deck (src), slide by slide via the stem.

Read-only: it reads the rendered HTML and the speaker notes (<deck>/notes/<stem>.md) of both decks and writes a Markdown
report (stdout or --out). It never renders and never edits slides.

    python3 pair_check.py <src-deck-dir> <dst-deck-dir> [--order dst/deck_order.py] [--src-order src/deck_order.py]
                          [--removed "Übung,exercise,group drawing"] [--min-number 10] [--out PAIR-CHECK.md]

Checks per dst slide (in dst order; without --order all dst *.html):
  ERROR  number in the visible dst text (title + body) that is neither on the src slide with the same stem (visible text,
         source line, embedded sources) nor in its src notes, nor anywhere else in the src deck
  WARN   number found only on ANOTHER src slide or in its notes (typical for merged slides – name the merge in the plan)
  ERROR  a removed term (--removed, case-insensitive) on a dst slide or in its notes
  WARN   dst notes mention a slide that is not in the dst order (stem, or its slug words such as «self-check»)
  ERROR  formula / symbol / code on a dst slide (same scan as the density profile «present»)
  WARN   formula / symbol / code in the dst notes (notes must be speakable, too)
  WARN   a source of the src slide is missing in the dst slide's embedded sources (keep ALL sources)
  WARN   dst notes missing, or the last non-empty line is not a timing line («Timing: …»)
  NOTE   dst stem without src slide (new slide: numbers cannot be paired – needs a normal fact check)
Plus a word table: visible words src vs dst per stem (same counter as density_present.py words).

Numbers: integers below --min-number without % are ignored (step numbers, list digits); thousands separators (, ' ’ thin
space) are removed, a decimal comma becomes a point, «%» is ignored for the match. Exit code 1 if any ERROR, else 0.
"""
import argparse, html as _html, importlib.util, json, os, pathlib, re, sys

HERE = pathlib.Path(__file__).resolve().parent
# density_present.py: a copy ships next to this script; MCK_EXHIBIT_DIR may point to another copy (single source there)
sys.path.insert(0, os.environ.get('MCK_EXHIBIT_DIR') or str(HERE))
import density_present as dp  # noqa: E402  (single source of the word counter and the formula scan)

NUM = re.compile(r"(?<![\w.])(\d{1,3}(?:[,'’  ]\d{3})+(?:[.,]\d+)?|\d+(?:[.,]\d+)?)(\s?%)?")


def norm_numbers(text, min_number=10):
    out = set()
    for m in NUM.finditer(text or ''):
        raw, pct = m.group(1), m.group(2)
        s = re.sub(r"[,'’  ](?=\d{3}\b)", '', raw)
        s = s.replace(',', '.')
        try:
            v = float(s)
        except ValueError:
            continue
        if not pct and v == int(v) and v < min_number and '.' not in s:
            continue
        out.add(('%g' % v))
    return out


def load_order(path):
    spec = importlib.util.spec_from_file_location('deck_order', path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    order = getattr(mod, 'ORDER', None) or sum((getattr(mod, k) for k in ('LECTURE', 'EXERCISE', 'APPENDIX') if hasattr(mod, k)), [])
    return list(order)


def all_text(src):
    """Whole text of the slide HTML incl. source line and the embedded sources JSON (for the number search in src)."""
    s = re.sub(r'<style[^>]*>.*?</style>', ' ', src, flags=re.S)
    j = ' '.join(re.findall(r'<script type="application/json" id="fundus-sources">(.*?)</script>', s, re.S))
    s = re.sub(r'<script[^>]*>.*?</script>', ' ', s, flags=re.S)
    s = re.sub(r'base64,[A-Za-z0-9+/=]+', ' ', s)
    return _html.unescape(re.sub(r'<[^>]+>', ' ', s)) + ' ' + j


def sources_of(src):
    m = re.search(r'<script type="application/json" id="fundus-sources">(.*?)</script>', src, re.S)
    if not m:
        return []
    try:
        data = json.loads(_html.unescape(m.group(1)))
    except Exception:
        return []
    out = []
    for d in data if isinstance(data, list) else []:
        if isinstance(d, dict):
            out.append((d.get('url') or d.get('title') or '').strip())
        elif isinstance(d, str):
            out.append(d.strip())
    return [x for x in out if x]


def read(p):
    try:
        return pathlib.Path(p).read_text(encoding='utf-8', errors='replace')
    except OSError:
        return ''


def slug_words(stem):
    toks = dp._stem_tokens(stem)
    return ' '.join(toks) if len(toks) >= 2 else ''


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0], epilog=__doc__.split('\n', 2)[2],
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('src', help='detailed (reading) deck folder: <stem>.html + notes/<stem>.md')
    ap.add_argument('dst', help='presentation deck folder')
    ap.add_argument('--order', help='dst deck_order.py (ORDER or LECTURE+APPENDIX); default: all dst *.html')
    ap.add_argument('--src-order', help='src deck_order.py (to name removed slides); default: all src *.html')
    ap.add_argument('--removed', default='', help='comma-separated terms that must not appear any more (e.g. "Übung,exercise")')
    ap.add_argument('--min-number', type=int, default=10, help='ignore plain integers below this (default 10)')
    ap.add_argument('--out', help='write the Markdown report here (default stdout)')
    a = ap.parse_args(argv)
    S, D = pathlib.Path(a.src), pathlib.Path(a.dst)
    dst_order = load_order(a.order) if a.order else sorted(p.stem for p in D.glob('*.html'))
    src_stems = load_order(a.src_order) if a.src_order else sorted(p.stem for p in S.glob('*.html'))
    removed_stems = [s for s in src_stems if s not in dst_order]
    terms = [t.strip() for t in a.removed.split(',') if t.strip()]

    src_html = {s: read(S / f'{s}.html') for s in src_stems}
    src_notes = {s: read(S / 'notes' / f'{s}.md') for s in src_stems}
    src_nums = {s: norm_numbers(all_text(src_html[s]) + ' ' + src_notes[s], 0) for s in src_stems}
    deck_nums = set().union(*src_nums.values()) if src_nums else set()

    findings, words = [], []   # (severity, stem, where, text)
    for stem in dst_order:
        h = read(D / f'{stem}.html')
        if not h:
            findings.append(('WARN', stem, 'slide', 'dst HTML missing (not rendered yet?)')); continue
        notes = read(D / 'notes' / f'{stem}.md')
        v = dp.visible(h)
        vis = ' '.join(v.text)
        dd = dp.analyse(D / f'{stem}.html')
        has_src = stem in src_html and src_html[stem]
        sd = dp.analyse(S / f'{stem}.html') if has_src else None
        words.append((stem, sd['words'] if sd else None, dd['words'], dd['type']))
        # numbers
        nums = norm_numbers(vis, a.min_number)
        if not has_src:
            findings.append(('NOTE', stem, 'slide', 'no src slide with this stem – new slide, numbers not paired'
                             + (f' ({", ".join(sorted(nums))})' if nums else '')))
        else:
            for n in sorted(nums, key=lambda x: float(x)):
                if n in src_nums[stem]:
                    continue
                others = [s for s in src_stems if s != stem and n in src_nums[s]]
                if others:
                    findings.append(('WARN', stem, 'slide', f'number {n} not on src {stem} but on {", ".join(others[:3])}'
                                     + (' …' if len(others) > 3 else '') + ' (merged slide?)'))
                else:
                    findings.append(('ERROR', stem, 'slide', f'number {n} not found in the src slide, its notes or the src deck'))
            miss = [x for x in sources_of(src_html[stem]) if x not in sources_of(h)]
            if miss:
                findings.append(('WARN', stem, 'sources', f'{len(miss)} src source(s) missing in dst: ' + '; '.join(m[:70] for m in miss[:3])))
        # removed terms
        for t in terms:
            rx = re.compile(r'(?<!\w)' + re.escape(t), re.I)
            if rx.search(vis):
                findings.append(('ERROR', stem, 'slide', f'removed term «{t}» on the slide'))
            for ln in notes.splitlines():
                if rx.search(ln):
                    findings.append(('ERROR', stem, 'notes', f'removed term «{t}»: {ln.strip()[:110]}'))
        # references to slides not in the dst order
        for r in removed_stems:
            keys = [r] + ([slug_words(r)] if slug_words(r) else []) + ([r.split('-', 1)[1]] if '-' in r and len(r.split('-', 1)[1]) > 6 else [])
            for ln in notes.splitlines():
                if any(re.search(r'(?<![\w-])' + re.escape(k) + r'(?![\w-])', ln, re.I) for k in keys):
                    findings.append(('WARN', stem, 'notes', f'mentions removed slide {r}: {ln.strip()[:110]}')); break
        # formulas
        for kind, snip in dd['formula']:
            findings.append(('ERROR', stem, 'slide', f'{kind}: «{snip}»'))
        if notes:
            for kind, snip in dp.notes_formula_hits(notes):
                findings.append(('WARN', stem, 'notes', f'{kind}: «{snip}»'))
            last = [ln for ln in notes.splitlines() if ln.strip()][-1:] or ['']
            if not re.match(r'\s*Timing\b', last[0]):
                findings.append(('WARN', stem, 'notes', 'last line is not a timing line («Timing: N min · Part»)'))
        else:
            findings.append(('WARN', stem, 'notes', 'no speaker notes'))

    sev = {'ERROR': 0, 'WARN': 1, 'NOTE': 2}
    n = {k: sum(1 for f in findings if f[0] == k) for k in sev}
    out = [f'# Pair check: {D} vs {S}', '',
           f'{len(dst_order)} dst slides · {len(removed_stems)} src slides not in dst · removed terms: {", ".join(terms) or "–"}',
           f'**{n["ERROR"]} ERROR · {n["WARN"]} WARN · {n["NOTE"]} NOTE**', '']
    if findings:
        out += ['| Sev | Stem | Where | Finding |', '|---|---|---|---|']
        for f in sorted(findings, key=lambda f: (sev[f[0]], dst_order.index(f[1]) if f[1] in dst_order else 0)):
            out.append(f'| {f[0]} | {f[1]} | {f[2]} | {f[3].replace("|", "/")} |')
    else:
        out.append('No findings.')
    sw = [w[1] for w in words if w[1] is not None]
    dw = [w[2] for w in words]
    out += ['', '## Words (visible title + body; counter of density_present.py)', '',
            f'src (same stems): mean {sum(sw) / len(sw):.1f}' if sw else 'src: –',
            f'dst: mean {sum(dw) / len(dw):.1f}, median {sorted(dw)[len(dw) // 2]}' if dw else 'dst: –', '',
            '| Stem | Type | src | dst | budget |', '|---|---|---|---|---|']
    for stem, s, d, t in words:
        b = dp.BUDGET.get(t)
        flag = ' >' if b is not None and d > b else ''
        out.append(f'| {stem} | {t} | {"–" if s is None else s} | {d}{flag} | {"–" if b is None else b} |')
    if removed_stems:
        out += ['', '## Src slides not in the dst order', '', ', '.join(removed_stems)]
    txt = '\n'.join(out) + '\n'
    if a.out:
        pathlib.Path(a.out).write_text(txt)
        print(f'{a.out}: {n["ERROR"]} ERROR, {n["WARN"]} WARN, {n["NOTE"]} NOTE')
    else:
        print(txt)
    return 1 if n['ERROR'] else 0


if __name__ == '__main__':
    sys.exit(main())
