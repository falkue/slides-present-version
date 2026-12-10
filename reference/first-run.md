# First run in numbers

The procedure was first used on an 81-slide university lecture deck (reading deck → presentation version), before it
became this skill. Briefs, plan template, notes template and scripts were generalised from that run.

- Slides: 81 → 62 (57 main part + 5 appendix).
- Mean visible words per slide: 150 → 44.
- Timing: 186 → 129 min; the freed 49–51 min were kept as buffer, not refilled.
- Formulas on main-part slides: 0. Density profile «present» on the main part: 32 OK · 24 CHECK · 1 SPLIT
  (reading deck: 2 OK · 1 CHECK · 69 SPLIT).
- Team: 6 Opus builders, 1 Sonnet divider agent, 2 Sonnet fact checks, 1 Sonnet presentability review, an Opus fix round
  and an Opus final review.
- `pair_check.py` on the final pair: no number ERROR (matches the two manual fact checks). Its ERRORs were intended code
  blocks on two appendix how-to slides; WARNs were chart axis ticks found only on other slides, notes that summarise a
  dropped slide in one sentence (deliberate, check by eye), one missing source and two formula hits in notes.
- Synthetic test: changing «435 MB» to «436 MB» on a slide → ERROR «number 436 not found»; adding «Next: the exercise,
  then the self-check» to a note → ERROR removed term + WARN «mentions removed slide»; «Loss = −log p» in a note → WARN
  formula. These are exactly the error types the human reviewers had found.
