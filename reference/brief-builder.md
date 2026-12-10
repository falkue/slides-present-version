# Brief template – content builders (model opus)

The orchestrator writes `<work>/PRESENT-BUILDER-RULES.md` from this template and gives each builder its plan rows and
file list.

```markdown
# <Deck> presentation version – rules for every builder (<orchestrator>, <date>)

UPDATES from the author during the run go here first (e.g. «exercises out: no slide or note may mention them»).
Author's words: «…». Presenter: <who, what they can and cannot talk about>. Audience: <…>.

## Files
- Project <project>. Working copy (edit here): <dst-scripts>/<stem_with_underscores>.py, one script per slide.
  OUT = <dst-deck>. Render only there.
- Reading deck (READ ONLY): <src-scripts>, <src-deck> incl. notes/.
- Plan with your rows: <work>/PRESENT-PLAN.md.
- Shared helpers (common.py, t_*.py) are read-only; own helpers go into <dst-scripts>/t_<version>_<wp>.py.
  Never edit deck_order.py.
- Back up each script before the first change to <dst-scripts>/_alt/<version>/<file>.py; never delete files. Merged-away
  slides: leave their script untouched and do not render it into <dst-deck>.

## Must keep / must go
<list from the plan>

## Rules
1. Design: slides-present-version SKILL.md §3 – one visual large (fit ≥ 0.85, aim ≈ 1), labels at the object,
   no side boxes/legends/takeaway bands repeating the title, no formulas/symbols/code, title ≤ 12 words in plain
   language, body text ≥ 26 px, never shrink type – cut words. Budgets by slide type; check with
   the density profile «present» (scripts/density_present.py; no SPLIT).
2. Facts unchanged (slides-present-version §6): every number must be on the reading slide or in its notes/sources with the
   same value; no qualifier dropped that makes a claim false. Keep ALL embedded sources and any sticker where
   true (schematic / exemplary / conceptual). New numbers only with the research order (own library and evidence archive →
   web) and a recorded source.
3. Notes: reference/notes-template.md of slides-present-version (spoken block 120–180 words → «Next: …» → «If asked
   (background)» → timing line; no formulas; no references to removed slides). Edit notes in the script.
4. Keep what the author wants (must-keep list), architecture pictures with brand names AND small logos, real inputs.
5. Follow the plan (K/S/M/D/AP); deviate only if it clearly serves one-message-one-visual, and report it. Minutes as in
   the plan ± ½ min with a reason.
6. Lecture decks: keep your teaching rules (readability floor, activities, palette, language). General: no internal IPs/ports/keys/client names, licence entries for copyrighted images.
7. A local or smaller model may draft plain-language notes; you check every sentence.
8. Look at EVERY PNG you render; fix collisions, clipping, orphans; check that the title is one plain claim.

## Report back (≤ 30 lines)
Per slide: stem · final title · words · minutes · what was cut/merged · any number changed or new source (should be
none) · open issues. Plus backups made, helpers created.
```
