#!/usr/bin/env python3
"""notes_md.py – combined speaker-notes Markdown for a speaker view, in deck order.

    python3 notes_md.py <deck-dir> -o <out.md> [--order deck_order.py] [--title "Deck title"] [--notes-dir DIR]

Reads the deck order from deck_order.py (ORDER, or LECTURE + EXERCISE + APPENDIX); without --order all
<deck-dir>/*.html sorted by name. For each stem it reads <deck-dir>/notes/<stem>.md (or --notes-dir/<stem>.md) and writes
one `## <stem>` section: the notes' first line «# … – speaker notes» is dropped, sub-headings become bold lines (a speaker
view shows them as text). Prints the number of slides and the stems without notes. Read-only towards slides."""
import argparse, importlib.util, pathlib, re, sys


def load_order(path):
    spec = importlib.util.spec_from_file_location('deck_order', path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    order = getattr(mod, 'ORDER', None) or sum((getattr(mod, k) for k in ('LECTURE', 'EXERCISE', 'APPENDIX') if hasattr(mod, k)), [])
    return [pathlib.Path(str(s)).stem for s in order]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0], epilog=__doc__.split('\n', 2)[2],
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('deck', help='deck folder with <stem>.html and notes/<stem>.md')
    ap.add_argument('-o', '--out', required=True, help='output Markdown file')
    ap.add_argument('--order', help='deck_order.py of the deck')
    ap.add_argument('--title', help='heading of the file (default: the deck folder name)')
    ap.add_argument('--notes-dir', help='notes folder (default: <deck>/notes)')
    a = ap.parse_args(argv)
    deck = pathlib.Path(a.deck)
    stems = load_order(a.order) if a.order else sorted(p.stem for p in deck.glob('*.html'))
    notes_dir = pathlib.Path(a.notes_dir) if a.notes_dir else deck / 'notes'
    parts, missing = [f'# {a.title or deck.name} – speaker notes', ''], []
    for stem in stems:
        f = notes_dir / f'{stem}.md'
        if not f.exists():
            missing.append(stem); continue
        lines = f.read_text(encoding='utf-8').strip().splitlines()
        if lines and lines[0].startswith('# '):
            lines = lines[1:]
        body = '\n'.join(re.sub(r'^#{2,6}\s+(.*)$', r'**\1**', ln) for ln in lines).strip()
        parts += [f'## {stem}', body, '']
    pathlib.Path(a.out).write_text('\n'.join(parts), encoding='utf-8')
    print(a.out, len(stems), 'slides', 'missing notes:', missing)
    return 0


if __name__ == '__main__':
    sys.exit(main())
