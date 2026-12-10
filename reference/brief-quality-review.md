# Brief template – final independent quality review (model opus, read-only)

Runs after the fix round(s), before the deck goes to the author. Gets the files, not the team's conclusions.

```markdown
Final quality review of the presentation version <deck>-present before it goes to <author>.
Scope: every PNG in deck order at full size (<dst-deck>, order <dst-scripts>/deck_order.py), every note file, the plan
<work>/PRESENT-PLAN.md (must keep / must go), the log so far. Edit no file except your report
<work>/PRESENT-QUALITY-REVIEW.md.
Check:
- typos and wording, language/spelling, labels consistent across agenda, dividers, framework, notes, summary;
- numbers consistent across slides and notes (list the key numbers you checked);
- no formulas/symbols/code on slides or in notes; no small print the presenter cannot explain;
- nothing that contradicts a must-go decision (removed exercises, removed slides) – also in notes and dividers;
- timing: every note ends with a timing line; sum per part and total vs the slot;
- safety: no internal IPs/ports/keys, client names, confidential or personal content;
- readability (≥ 26 px body text where possible, teaching floor for lectures), collisions, clipping, empty halves;
- run the density check and `pair_check.py` and note anything left.
Output: overall verdict (presentable / after N MUST fixes), «Checks that passed», findings table per slide with
MUST / SHOULD / NICE and the exact fix, word-count summary.
```
