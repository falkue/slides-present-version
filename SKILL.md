---
name: slides-present-version
description: Derives a presentation version from a detailed reading deck (path A) or builds a deck present-first (path B) for HTML slides built with a Python slide library. Covers the A/B decision, the author's «must keep» list, a slide-by-slide plan (keep/simplify/merge/drop/appendix, stems kept), a team with model choice (Opus orchestrator and builders, Sonnet dividers and reviews, final Opus review), speakable notes (spoken block, «If asked», timing line), the timing re-plan, and the scripts derive_set.sh, pair_check.py, wordcount.py, notes_md.py and density_present.py. Use when the user wants slides to talk over with far less text, e.g. «make a presentation version», «slides to present», «less text, graphics only», «no formulas on the slides», «reading deck and talk deck», «mach eine Präsentationsfassung», «viel weniger Text, nur Grafiken». Not for shortening a deck in place.
---

# Presentation version of a deck

Two kinds of deck with different jobs (Duarte, *Slidedocs*; Reynolds, *Presentation Zen*; Alley, assertion–evidence;
consulting «pre-read» vs «presentation deck»):

| | Reading deck (detailed) | Presentation version |
|---|---|---|
| Carries the message | the slide alone | the speaker; the slide shows |
| On the slide | full argument, numbers, sources (formulas if needed) | one visual or 2–4 short bullets, no formulas |
| Depth | on the slide | in the speaker notes («If asked») and in the reading deck |
| Used for | handout, pre-read, reference, exam preparation | talk, lecture, workshop |

Assumptions: one HTML file per slide (`<deck>/<stem>.html`), rendered by a script per slide; speaker notes in
`<deck>/notes/<stem>.md`; deck order in a `deck_order.py` (`ORDER = [...]` or `LECTURE`/`EXERCISE`/`APPENDIX` lists).
Sources may be embedded in each slide as JSON (`<script type="application/json" id="fundus-sources">`); `pair_check.py`
reads them if present. Adapt the scripts if your slide library differs.

## 1. Path A or B
- **Path A – derive (default for content-rich decks):** build and check the reading deck first (research, sources, review),
  then distil. Result is a **pair**: reading deck as handout/reference, presentation deck for the talk. Lectures,
  consulting decks (client gets the reading deck, the short one is presented), research talks.
- **Path B – present-first:** the content is already clear and checked (keynote, impulse talk, workshop opener). The
  presentation rules apply from the start; depth goes into the notes from the start. No reading deck unless asked later.
- **Rule of thumb:** whoever must read the deck *without the speaker* (students before the exam, client, board) needs the
  reading deck. Whoever only listens needs only the presentation version.

## 2. «Must keep» first
Before planning, write down with the author (their words, verbatim where possible) what must survive the reduction:
structure (parts, use cases), motto, architecture pictures with logos, real inputs (photos, data pictures), activities,
cover/agenda/goals/summary/hand-over, any figure they want to talk about. Put the list at the top of the plan and of every
brief. It stops reviewers from «simplifying» what the author explicitly wants. Ask about activities/exercises explicitly:
a late «take the exercises out» caused two errors in the first run.

## 3. Design rules for presentation slides
- **One large visual** per slide (diagram, architecture picture with logos, real photo/input, simple chart) or 2–4 short
  bullets (≤ ~8 words). **Labels at the object**, not in a legend or side box.
- **Divider** = part name + one guiding question (+ at most 3 short items); **framework** = only the highlighted part,
  the rest greyed or reduced to names; summary = 1–2 bullets per box.
- **No** side boxes, «also» panels, symbol legends, takeaway bands or «in plain words» lines that repeat the title.
- **No formulas, symbols or code** – a plain picture and a plain sentence instead; one memorable number may stay.
- Title: one plain-language claim, ≤ 12 words. Body text ≥ 26 px effective (on a 1920×1080 slide).
- Word budgets (visible words = title + body, without eyebrow, source line, copyright, logo, sticker): content ≤ 35 ·
  architecture/logo diagram ≤ 50 · structure (divider, agenda, framework, summary, goals, hand-over) ≤ 40 ·
  title/break/section none. Check with `scripts/density_present.py` (§8).

## 4. Workflow, path A
1. **Baseline** of the reading deck: `scripts/wordcount.py <src-deck> --order <src deck_order.py>`,
   `scripts/density_present.py words <src-deck>` (expect most slides far over budget), timing sum from the notes. Look at
   every slide image.
2. **Working copy:** `scripts/derive_set.sh [--dry-run] <project> <src-scripts> <dst-scripts> <dst-deck>
   "<title> – presentation"` – copies the scripts, rewrites output/sys.path/notes paths and the deck name
   `<deck>-present`. The reading deck stays untouched; render only into `<dst-deck>`.
3. **Plan** slide by slide (`reference/plan-template.md`): action K keep · S simplify · M merge · D reading deck only ·
   AP appendix; message, one visual, minutes, work package. **Stems stay**; a merged slide keeps the stem of the first
   slide («+ …» in the plan). Expect about −20 to −25 % slides.
4. **Briefs and team** (§5); disjoint file sets per builder; shared helpers read-only; backups `_alt/<version>/` before the
   first edit; never delete files.
5. **Build** (builders render, look at every image, run the density check on their slides).
6. **Checks:** density check (no SPLIT on main-part slides; CHECK on structure/activity slides is reported),
   `scripts/pair_check.py <src-deck> <dst-deck> --order <dst deck_order.py> --src-order <src deck_order.py>
   --removed "<terms the author removed>" --out <work>/PAIR-CHECK.md` (0 ERROR), title check.
7. **Reviews in parallel:** pair fact check (Sonnet) and presentability review (Sonnet); orchestrator writes one fix list
   with binding decisions; fix round by the Opus builders (`reference/brief-fix-round.md`).
8. **Final independent quality review** (Opus, `reference/brief-quality-review.md`); apply MUST/SHOULD, re-run step 6.
9. **Close:** timing pass, final deck order, notes Markdown (`scripts/notes_md.py <dst-deck> --order … -o …`), log
   (`<work>/PRESENT-LOG.md`: old → new order, words before/after, timing per part, review findings, open points).

**Path B:** skip 1–2 (set up a normal deck folder), write the plan directly with presentation visuals, build with the same
briefs and checks except `pair_check.py` (no source deck): the pair fact check becomes a normal fact check against the
embedded sources.

For a single slide the team is overkill: build it yourself with the same rules, run the density check and
`pair_check.py`, and write its notes.

## 5. Team and models (state the model in every agent call)
| Role | Model | Brief |
|---|---|---|
| Orchestrator: plan, packages, decisions, integration, deck order; builds no content slides | opus | `reference/brief-orchestrator.md` |
| Content-slide builders (4–6 parallel packages) | opus | `reference/brief-builder.md` |
| Dividers, title, agenda, break | sonnet | `reference/brief-dividers.md` |
| Pair fact check reading ↔ presentation | sonnet | `reference/brief-pair-fact-check.md` |
| Presentability (titles, words, formulas, flow, speakable notes) | sonnet | `reference/brief-presentability.md` |
| Fix rounds | opus (the builders) | `reference/brief-fix-round.md` |
| Final independent quality review | opus (read-only) | `reference/brief-quality-review.md` |
Content slides (anything with a claim or a number) only with the strongest model. Every brief carries the must-keep list
and the research order for any new fact (your own literature library and evidence archive first, then the web; record
new facts with their source). First run in numbers: `reference/first-run.md`.

## 6. Rules owned here
- **Facts do not change.** Every number on a presentation slide is on its reading slide (or in its notes/sources) with the
  same value; a shortened claim must not become false («always», «all», dropped qualifiers). New numbers only with the
  research order and a source. Keep ALL embedded sources, also when the number moved to the notes.
- **Notes are the home of the depth, and speakable** (`reference/notes-template.md`): spoken block 120–180 words (what the
  slide shows, one example, why it matters) with the transition «Next: …» naming the next slide of the NEW order as the
  last spoken sentence → `**If asked (background)**` → timing line last. No formulas or symbols in the notes either.
- **No references to removed slides or removed concepts** in slides or notes (exercise, self-check, appendix pages,
  tables that moved to the reading deck). `pair_check.py` finds the obvious ones; reviewers check the rest.
- **Structure slides need presentation patterns** (§3). In the first run they were the main word-budget outliers.
- **Timing re-plan:** presentation versions run faster (first run: 186 → 129 min, about −30 %). Re-plan from the new
  notes; do not refill freed time with slides unless the author asks – it is buffer or discussion time.
- **Verification restarts.** The presentation slides are new renders; if you track a review status per slide, it starts
  at zero even though the facts come from checked reading slides. Say so and offer a review.

## 7. Scripts (`scripts/`, all with `--help`, read-only towards slides unless stated)
| Script | What it does |
|---|---|
| `derive_set.sh` | working copy of the slide scripts with rewritten paths and deck name; `--dry-run`; never overwrites; optional hook to register the new set in a slide archive (`SLIDE_ARCHIVE_CMD`) |
| `pair_check.py` | per stem: new/changed numbers (ERROR), numbers only on other slides (WARN, merges), removed terms, notes that mention removed slides, formula scan on slides and notes, missing sources, timing line, word table; Markdown report; exit 1 on ERROR |
| `wordcount.py` | visible words per slide for one deck or src ↔ dst |
| `notes_md.py` | combined `## <stem>` notes Markdown for a speaker view, in deck order |
| `density_present.py` | the density profile «present»: word counter, slide-type budgets, formula scan (`words` sub-command needs no browser) |

## 8. Lessons from the first run
- Distilling instead of rebuilding kept every number right; same stems made the pair check possible.
- Only 16 of 57 slides met a flat 35-word target: budgets by slide type instead of one number.
- Two errors came from notes pointing to removed slides and one exercise survived «exercises out» → `--removed` and the
  removed-slide scan in `pair_check.py`, and the must-keep/must-go list in every brief.
