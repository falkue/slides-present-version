#!/usr/bin/env python3
"""wordcount.py – visible words per slide (title + body) for one deck or a reading/presentation pair.

    python3 wordcount.py <deck-dir> [--order deck_order.py] [--csv out.csv]
    python3 wordcount.py <src-deck-dir> <dst-deck-dir> [--order dst/deck_order.py] [--csv out.csv]

Counts like the density profile «present» (single source: density_present.py next to this script):
tokens with a letter in title + meta + body, NOT eyebrow, source/footer line, copyright, logo, sticker, position icon;
budget by slide type (content 35, architecture 50, structure 40, title/break/section none). No browser needed.
With two decks it prints src and dst words per stem (same stem = same slide) and the means."""
import argparse, os, pathlib, sys

HERE = pathlib.Path(__file__).resolve().parent
# density_present.py: a copy ships next to this script; MCK_EXHIBIT_DIR may point to another copy (single source there)
sys.path.insert(0, os.environ.get('MCK_EXHIBIT_DIR') or str(HERE))
import density_present as dp  # noqa: E402


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0], epilog=__doc__.split('\n', 2)[2],
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('decks', nargs='+', help='one deck folder, or src and dst deck folders')
    ap.add_argument('--order', help='deck_order.py of the (dst) deck')
    ap.add_argument('--csv', help='write the table as CSV')
    a = ap.parse_args(argv)
    if len(a.decks) == 1:
        return dp.words_cli([a.decks[0]] + (['--order', a.order] if a.order else []) + (['--csv', a.csv] if a.csv else []))
    S, D = map(pathlib.Path, a.decks[:2])
    if a.order:
        stems, lecture = dp.order_stems(a.order)
    else:
        stems = sorted(p.stem for p in D.glob('*.html')); lecture = set(stems)
    rows = []
    print(f'{"slide":40s} {"type":12s} {"src":>5s} {"dst":>5s} {"bud":>4s}  part')
    for s in stems:
        if not (D / f'{s}.html').exists():
            print(f'{s:40s} missing in dst'); continue
        d = dp.analyse(D / f'{s}.html')
        sw = dp.analyse(S / f'{s}.html')['words'] if (S / f'{s}.html').exists() else ''
        part = 'lecture' if s in lecture else 'appendix'
        b = d['budget'] if d['budget'] is not None else ''
        print(f'{s[:40]:40s} {d["type"]:12s} {sw!s:>5s} {d["words"]:5d} {b!s:>4s}  {part}')
        rows.append((s, d['type'], sw, d['words'], b, part))
    lr = [r for r in rows if r[5] == 'lecture']
    sv = [r[2] for r in lr if r[2] != '']
    if lr:
        print(f'\nmain part: {len(lr)} slides · dst mean {sum(r[3] for r in lr) / len(lr):.1f}'
              + (f' · src mean (same stems) {sum(sv) / len(sv):.1f}' if sv else '')
              + f' · over budget {sum(1 for r in lr if r[4] != "" and r[3] > r[4])}')
    if a.csv:
        pathlib.Path(a.csv).write_text('slide,type,src_words,dst_words,budget,part\n'
                                       + '\n'.join(','.join(map(str, r)) for r in rows) + '\n')
    return 0


if __name__ == '__main__':
    sys.exit(main())
