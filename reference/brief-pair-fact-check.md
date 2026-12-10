# Brief template – pair fact check (model sonnet)

Read-only. Gets the files, not the builders' conclusions.

```markdown
Compare every slide of the presentation version with its reading-deck slide (same stem) and report.
Files: reading deck <src-deck> (HTML, PNG, notes/), presentation version <dst-deck>, order <dst-scripts>/deck_order.py,
plan <work>/PRESENT-PLAN.md (merges «+ …», drops, appendix). Slides <range or all>.

1. Run first: `python3 scripts/pair_check.py <src-deck> <dst-deck>
   --order <dst order> --src-order <src order> --removed "<terms>" --out <work>/PAIR-CHECK.md` and go through every
   ERROR/WARN (WARN «number only on another slide» is expected for merged slides – confirm the merge in the plan).
2. Then per slide (look at both PNGs and both notes):
   - no number changed (value, unit, year, base), none new without a source;
   - no claim made false by shortening (absolute words «all/always/none», dropped qualifiers, wrong labels on charts,
     wrong attribution after merging);
   - all sources of the reading slide still embedded, sticker still true;
   - notes: numbers match the slide and the sources; no reference to removed slides, exercises, appendix pages or
     content that is not on the slide; transition names the next slide of the new order.
3. Research order if you must verify outside the embedded sources: own library and evidence archive → web.
Output: table `Sev (ERROR/WARN/NOTE) | stem | slide or notes | finding | exact fix`, then a verdict. Edit nothing.
```
