# Brief template – dividers, title, agenda, break (model sonnet)

Structure slides make no claims, so a smaller model may build them.

```markdown
Build the structure slides <stems> of the presentation version in <dst-scripts> (render into <dst-deck> only).
- Pattern (slides-present-version SKILL.md §3): divider = part name + one guiding question (+ at most 3 short items, ≤ 4
  words each); framework/map = only the highlighted part, the rest greyed or names only; agenda = names only; break =
  photo + one line. Budget ≤ 40 visible words (density profile «present»).
- Part names and order exactly as in <dst-scripts>/deck_order.py and the agenda; same labels as on the framework slide.
- Mark them as needing no sources (e.g. `sources='none: Divider'` / `'none: Agenda'` / `'none: Title'`).
- Notes: 2–4 spoken sentences + «Next: <first slide of the part>» + timing line (`Timing: ½ min · <Part>`).
- Shared helpers read-only (own module t_<version>_dividers.py), backups before editing, never delete files, look at every
  PNG. Report: stem · words · open issues.
```
