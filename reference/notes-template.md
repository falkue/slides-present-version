# Notes template – presentation version

Speaker notes live in `<deck>/notes/<stem>.md`; if the slide script writes them, edit them in the script, never in the
.md (re-rendering overwrites). Notes must be sayable by the presenter – who may not be the specialist for every detail
(first run: «I can't talk about formulas at all»).

```markdown
# <stem> – speaker notes (<N> min)

<Spoken block, 120–180 words, 2–4 short paragraphs: what the slide shows, one concrete example, why it matters for this
audience. Plain spoken language; numbers as on the slide.>

Next: <topic of the NEXT slide in the presentation order – check deck_order.py>.

**If asked (background)**
- <depth removed from the slide, in short plain sentences: further numbers, vendor lists, law references, how it works>
- <numbers here also need their source in the slide's sources=[…]>

Timing: <N> min · <Part>
```

Rules
- Transition «Next: …» is the last spoken sentence; it names the next slide of the NEW order (not a removed one).
- No formulas, symbols or code (≈ → «about»; no Greek letters, no «=» between letters, no inline code); explain
  mechanisms in words («the model compares its guess with the real next word and nudges its weights»).
- No slide numbers; refer to slides by topic. No references to removed slides, exercises or appendix pages that are gone.
- Notes > 250 words: move the rest into «If asked» or drop it.
- Last line = timing line (`Timing: <N> min · <Part>`; appendix `Timing: 0 min · Appendix`).
- Spoken activities without a slide (show of hands, prediction) go into the first spoken lines and add ½–1 min.
