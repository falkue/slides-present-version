# Brief template – presentability review (model sonnet)

Read-only; independent of the builders.

```markdown
Review whether the presentation version can be presented by <presenter> to <audience>.
Files: <dst-deck> (PNG, HTML, notes/), order <dst-scripts>/deck_order.py, plan <work>/PRESENT-PLAN.md (must keep/go).
Run: `python3 scripts/density_present.py words <dst-deck>` and
`python3 scripts/wordcount.py <src-deck> <dst-deck> --order <dst order>`.
Check:
1. Title test: each title one plain-language claim
   ≤ 12 words, no unexplained abbreviation (spell out RAG, MCP …); read the title chain aloud – does it tell the story?
2. Density: budgets by slide type (SKILL.md §3); one visual per slide; labels at the object; no side
   boxes, legends, takeaway bands repeating the title; no formulas, symbols or code on slides – also small print/source
   notes with jargon the presenter cannot explain.
3. Flow: transitions, part structure as on agenda/dividers/framework, activities still where the plan has them, nothing
   that points to removed content.
4. Notes speakable (reference/notes-template.md): spoken block 120–180 words, «Next: …» last
   spoken sentence, «If asked (background)», timing line; no formulas; no slide numbers.
5. Respect the must-keep list: do not propose cutting what the author asked to keep.
Output: per finding `severity (MUST/SHOULD/COULD) | stem | issue | exact fix`; then counts and verdict. Edit nothing.
```
