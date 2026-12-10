# slides-present-version

A Claude Code skill that turns a detailed **reading deck** into a **presentation version**: slides a speaker talks over,
with one visual per slide, few words, no formulas, and the depth moved into speakable notes. It can also build a deck
present-first.

What it gives Claude:
- a decision between deriving from a reading deck (path A) and present-first (path B);
- a «must keep» list agreed with the author before anything is cut;
- a slide-by-slide plan (keep / simplify / merge / reading deck only / appendix) that keeps each slide's stem, so the
  pair can be checked automatically;
- design rules and word budgets by slide type;
- brief templates for a small agent team (orchestrator, builders, divider builder, fact check, presentability review,
  fix round, final review) with a model choice per role;
- a notes template (spoken block, «If asked» background, timing line) and a timing re-plan.

## Scripts (Python 3, standard library only)
| Script | Purpose |
|---|---|
| `scripts/pair_check.py` | compares presentation and reading deck per stem: changed or new numbers, removed terms, notes that point to removed slides, formulas, missing sources, timing lines; Markdown report |
| `scripts/wordcount.py` | visible words per slide, one deck or a pair |
| `scripts/density_present.py` | density profile «present»: word budgets by slide type, formula scan, title length |
| `scripts/notes_md.py` | one Markdown file with all speaker notes in deck order |
| `scripts/derive_set.sh` | copies the slide scripts of a reading deck into a working copy and rewrites output paths and the deck name |

## Assumptions
The scripts expect one HTML file per slide (`<deck>/<stem>.html`), speaker notes in `<deck>/notes/<stem>.md` and the
deck order in a `deck_order.py` (`ORDER = [...]`, or `LECTURE` / `EXERCISE` / `APPENDIX` lists). The HTML parsing in
`density_present.py` follows a particular Python slide library (title `h1`, meta line, body, source footer; sources
embedded as JSON); adapt `analyse()` for other libraries. The font-size metric needs a value measured in the browser
after rendering; without it, the word, formula and title checks still work.

## Install
Copy the folder to `~/.claude/skills/slides-present-version/` (or into a project's `.claude/skills/`). Claude Code picks
it up when you ask for a presentation version, slides to present, or less text on the slides.

Optional: `SLIDE_ARCHIVE_CMD` lets `derive_set.sh` register the new slide set in your own slide archive;
`MCK_EXHIBIT_DIR` points the scripts to another copy of `density_present.py`.
