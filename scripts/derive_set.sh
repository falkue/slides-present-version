#!/bin/bash
# derive_set.sh – set up the working copy for a presentation version (skill slides-present-version, path A, step 3).
#
# usage: derive_set.sh [--dry-run] [--no-archive] [--deck-name NAME] [--src-deck REL] \
#          <project-dir> <src-scripts-dir> <dst-scripts-dir> <dst-deck-dir> "<set title>"
#
#   1. copies the slide scripts <src-scripts-dir> → <dst-scripts-dir> (without __pycache__, _alt, *.pyc, *.bak*);
#   2. rewrites, in every copied *.py, the paths that follow the common.py/build_deck.py pattern:
#      - the scripts folder (absolute and project-relative, e.g. sys.path.insert(0, '…/scripts/deck'))
#      - the source deck folder (from `OUT = ROOT / '<rel>'` in common.py, or --src-deck) → <dst-deck-dir>, also in
#        notes/timing helpers (`decks/<src>/notes`) – only whole path segments (decks/x is not changed inside decks/x-y)
#      - the deck name in a deck-registration call `fundus_deck(seq, '<name>', title='…')` → <name>-present (or
#        --deck-name) and the title → "<set title>"; a PDF name `….pdf` in the same script → `…-present.pdf`
#   3. optional: if SLIDE_ARCHIVE_CMD is set, runs it with two arguments, "<set title>" and the project-relative dst deck
#      folder (e.g. to register the new slide set in your slide archive)
#   4. writes <dst-scripts-dir>/DERIVED-FROM.txt (source paths, date, rewrites) and prints a summary.
# Never overwrites: stops if <dst-scripts-dir> or <dst-deck-dir> exists and is not empty. Never touches the source.
# --dry-run: prints what it would copy, rewrite and register; writes nothing. --no-archive: skip step 3.
# Afterwards: check the rewrites (grep the old deck name), then render only into <dst-deck-dir>.
set -euo pipefail
# portable realpath (GNU realpath -m is not on macOS)
abspath() { python3 -c 'import os,sys; print(os.path.realpath(sys.argv[1]))' "$1"; }
relpath() { python3 -c 'import os,sys; print(os.path.relpath(os.path.realpath(sys.argv[1]), os.path.realpath(sys.argv[2])))' "$1" "$2"; }
DRY=0; NOARCHIVE=0; DECKNAME=""; SRCDECK=""
while [ $# -gt 0 ]; do
  case "$1" in
    -h|--help) sed -n '2,20p' "$0" | sed 's/^# \{0,1\}//'; exit 0;;
    --dry-run) DRY=1; shift;;
    --no-archive) NOARCHIVE=1; shift;;
    --deck-name) DECKNAME="$2"; shift 2;;
    --src-deck) SRCDECK="$2"; shift 2;;
    --) shift; break;;
    -*) echo "unknown option $1" >&2; exit 2;;
    *) break;;
  esac
done
[ $# -eq 5 ] || { echo "usage: derive_set.sh [--dry-run] [--no-archive] [--deck-name N] [--src-deck REL] <project-dir> <src-scripts-dir> <dst-scripts-dir> <dst-deck-dir> \"<set title>\"" >&2; exit 2; }
PROJ=$(abspath "$1"); SRC=$(abspath "$2"); DST=$(abspath "$3"); DECK=$(abspath "$4"); TITLE="$5"
[ -d "$SRC" ] || { echo "source scripts folder not found: $SRC" >&2; exit 2; }
case "$DST" in "$PROJ"/*) ;; *) echo "dst scripts folder must lie inside the project: $DST" >&2; exit 2;; esac
case "$DECK" in "$PROJ"/*) ;; *) echo "dst deck folder must lie inside the project: $DECK" >&2; exit 2;; esac
[ "$SRC" != "$DST" ] || { echo "src and dst scripts folder are the same" >&2; exit 2; }
for d in "$DST" "$DECK"; do
  if [ -e "$d" ] && [ -n "$(ls -A "$d" 2>/dev/null)" ]; then echo "refusing to overwrite: $d exists and is not empty" >&2; exit 3; fi
done

python3 - "$PROJ" "$SRC" "$DST" "$DECK" "$TITLE" "$DRY" "$DECKNAME" "$SRCDECK" <<'PY'
import datetime, pathlib, re, shutil, sys
proj, src, dst, deck, title, dry, deckname, srcdeck = sys.argv[1:]
proj, src, dst, deck, dry = pathlib.Path(proj), pathlib.Path(src), pathlib.Path(dst), pathlib.Path(deck), dry == '1'
SKIP_DIRS = {'__pycache__', '_alt', '.git'}
files = [p for p in src.rglob('*') if p.is_file() and not (set(p.relative_to(src).parts[:-1]) & SKIP_DIRS)
         and p.suffix != '.pyc' and '.bak' not in p.name]
py = [p for p in files if p.suffix == '.py']
# source deck folder: OUT = ROOT / '<rel>' in common.py (or any script), else --src-deck
if not srcdeck:
    for p in sorted(py, key=lambda p: p.name != 'common.py'):
        m = re.search(r"""^OUT\s*=\s*ROOT\s*/\s*['"]([^'"]+)['"]""", p.read_text(errors='replace'), re.M)
        if m:
            srcdeck = m.group(1).rstrip('/'); break
if not srcdeck:
    sys.exit('could not find the source deck folder (no OUT = ROOT / "…" in common.py) – pass --src-deck <rel>')
rel = lambda p: str(p.relative_to(proj))
src_rel, dst_rel, deck_rel = rel(src), rel(dst), rel(deck)
src_deck_abs = str(proj / srcdeck)
seg = lambda s: re.compile(re.escape(s) + r"(?=['\"/\s)]|$)")        # whole path segment only
subs = [(seg(str(src)), str(dst)), (seg(src_deck_abs), str(deck)), (seg(src_rel), dst_rel), (seg(srcdeck), deck_rel)]
deck_rx = re.compile(r"""(fundus_deck\(\s*\w+\s*,\s*)(['"])([^'"]+)\2""")
title_rx = re.compile(r"""(fundus_deck\([^\n]*?title\s*=\s*)(['"])([^'"]*)\2""")
pdf_rx = re.compile(r"""([\w.-]+?)(\.pdf)(['"])""")
log, renamed = [], []
for p in files:
    out = dst / p.relative_to(src)
    if p.suffix != '.py':
        log.append(f'copy  {p.relative_to(src)}')
        if not dry:
            out.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(p, out)
        continue
    s0 = s = p.read_text(errors='replace')
    n = 0
    for rx, rep in subs:
        s, k = rx.subn(rep, s); n += k
    if 'fundus_deck(' in s:
        m = deck_rx.search(s)
        if m:
            new = deckname or (m.group(3) if m.group(3).endswith('-present') else m.group(3) + '-present')
            s = s[:m.start(3)] + new + s[m.end(3):]; renamed.append(f'{p.name}: deck {m.group(3)} → {new}'); n += 1
        s, k = title_rx.subn(lambda m: m.group(1) + m.group(2) + title.replace(m.group(2), '') + m.group(2), s); n += k
        s, k = pdf_rx.subn(lambda m: m.group(0) if m.group(1).endswith('-present') else m.group(1) + '-present' + m.group(2) + m.group(3), s); n += k
    log.append(f'{"edit " if s != s0 else "copy "} {p.relative_to(src)}' + (f'  ({n} rewrites)' if n else ''))
    if not dry:
        out.parent.mkdir(parents=True, exist_ok=True); out.write_text(s); shutil.copystat(p, out)
left = []
if not dry:
    for p in dst.rglob('*.py'):
        t = p.read_text(errors='replace')
        if seg(srcdeck).search(t) or seg(src_rel).search(t):
            left.append(p.name)
summary = [f'derived {datetime.date.today()} by slides-present-version/scripts/derive_set.sh',
           f'project      {proj}', f'src scripts  {src_rel}', f'src deck     {srcdeck}', f'dst scripts  {dst_rel}',
           f'dst deck     {deck_rel}', f'set title    "{title}"'] + renamed
print(('DRY RUN – nothing written\n' if dry else '') + '\n'.join(summary))
print(f'{len(files)} files ({len(py)} scripts); edited: {sum(1 for l in log if l.startswith("edit"))}')
for l in log:
    if l.startswith('edit'):
        print('  ' + l)
if not renamed:
    print('NOTE: no deck-registration call found – name the new deck <deck>-present yourself in the build script')
if left:
    print('CHECK: old paths still present in: ' + ', '.join(sorted(left)))
if not dry:
    deck.mkdir(parents=True, exist_ok=True)
    (dst / 'DERIVED-FROM.txt').write_text('\n'.join(summary + [''] + log) + '\n')
PY
REL_DECK=$(relpath "$DECK" "$PROJ")
if [ "$NOARCHIVE" = 1 ] || [ -z "${SLIDE_ARCHIVE_CMD:-}" ]; then echo "Slide archive: skipped"; exit 0; fi
if [ "$DRY" = 1 ]; then echo "Slide archive (dry run): $SLIDE_ARCHIVE_CMD \"$TITLE\" $REL_DECK"; exit 0; fi
( cd "$PROJ" && $SLIDE_ARCHIVE_CMD "$TITLE" "$REL_DECK" ) && echo "Slide archive: set registered (review status of new slides starts at zero)" \
  || { echo "Slide archive registration failed – run by hand: $SLIDE_ARCHIVE_CMD \"$TITLE\" $REL_DECK" >&2; exit 4; }
