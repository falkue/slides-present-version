# Brief template – orchestrator (model opus)

Fill the <…>; keep every block.

```markdown
# <Deck> presentation version – «less text, graphics only» (<author>, <date>)

Author's words (verbatim): «…»
Occasion: <lecture/talk/workshop>, <date>, <audience and size>, slot <min> (teaching time <min>). Presenter: <who>; they
talk about <what>, never about <what they cannot answer, e.g. maths>.

## Where things are
- Reading deck (UNTOUCHED reference): scripts <src-scripts>, slides <src-deck> (PNG/HTML/notes), order
  <src-scripts>/deck_order.py, HTML presentation <if any>.
- Working copy (set up with slides-present-version/scripts/derive_set.sh): <dst-scripts>, OUT = <dst-deck>, deck name
  <deck>-present. Render ONLY there.

## Must keep / must go (author)
- Keep: <structure, motto, architecture pictures with logos, real inputs, activities, cover/agenda/goals/summary/hand-over>
- Go: <formulas, exercises, …> – also no mention in notes.

## Rules
1. Design and budgets: slides-present-version SKILL.md §3 (read it; one visual, labels at the object, no side boxes or
   takeaway bands, no formulas/symbols/code, title ≤ 12 words, ≥ 26 px body text). Measure with
   `scripts/density_present.py words <dst-deck>` and
   `scripts/wordcount.py <src-deck> <dst-deck> --order <dst order>`.
2. Process rules: slides-present-version SKILL.md §6 (facts unchanged, all sources kept, speakable notes per
   reference/notes-template.md, no references to removed slides/concepts, structure-slide patterns, timing re-plan).
3. Lecture decks: your teaching rules still govern architecture, activities and readability floor.
4. Research order for any new fact: own literature library and evidence archive → web; record the source and cite it.
5. General: <language/spelling>, shared palette/helpers, no internal IPs/ports/keys/client names, no confidential content,
   licence list for copyrighted images, never delete files (backups to <dst-scripts>/_alt/<version>/), never touch the
   reading deck, no PDFs unless asked. A local or smaller model may do text pre-work; you check everything.

## Steps
1. Look at every reading-deck PNG; baseline (words, present profile, timing).
2. Write the plan <work>/PRESENT-PLAN.md (slides-present-version reference/plan-template.md).
3. Cut 4–6 disjoint work packages; write <work>/PRESENT-BUILDER-RULES.md from reference/brief-builder.md; dispatch
   builders (opus) and the divider agent (sonnet), each with its plan rows. Builders never edit deck_order.py or shared
   helpers.
4. Integrate: new deck_order.py, density check, pair_check.py (0 ERROR), title check, look at every PNG.
5. Reviews in parallel: pair fact check (sonnet, reference/brief-pair-fact-check.md) and
   presentability (sonnet, reference/brief-presentability.md). Write one binding fix list
   <work>/PRESENT-FIX-R1.md (reference/brief-fix-round.md); fix round by the builders (opus).
6. Final independent quality review (opus, reference/brief-quality-review.md); apply MUST/SHOULD; re-run checks.
7. Close: timing pass, final deck order, notes Markdown (scripts/notes_md.py), HTML presentation if asked, contact sheet.

## Output
<work>/PRESENT-LOG.md: old → new order (kept/simplified/merged/dropped/appendix), words before/after, timing per part,
reviewer findings and fixes, open points (review status restarts at zero → review needed). Report ≤ 25 lines with paths.
```
