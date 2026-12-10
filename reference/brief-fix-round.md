# Template – fix list for a fix round (orchestrator → builders, model opus)

The orchestrator merges both reviews and its own look at all PNGs into ONE list;
its decisions are binding; «(R)» marks adopted reviewer suggestions. Reviewer suggestions that conflict with the
must-keep list or a teaching rule are listed as «not adopted» with the reason.

```markdown
# <Deck> presentation version – fix round <n> (<orchestrator>, <date>)
Sources: pair fact check, presentability review, orchestrator's look at all PNGs.

## A. Rules for ALL slides you own (MUST)
1. Notes per reference/notes-template.md (restructure notes > 250 words).
2. No references to removed slides or content: <list of removed stems/concepts>.
3. Visible note/source lines without jargon or parameter counts the presenter cannot explain (detail stays in
   `sources=[…]` and the notes background); keep «illustrative», «own demo – not evidence», «unpublished».
4. Never change a number; keep all sources; back up to _alt/<version>/<file>.r<n>.py before editing (do not overwrite
   earlier backups); re-render; look at every PNG; density check no SPLIT; pair_check 0 ERROR.

## B. Spoken activities without slides (if the plan adds any)
## C. Per slide (grouped by package)
### <WP> – <stems>
- <stem>: <exact change>
## Not adopted
- <suggestion> – <reason>
```
