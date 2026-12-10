# Plan template – presentation version (`<work>/PRESENT-PLAN.md`)

Written by the orchestrator after looking at EVERY slide image of the reading deck in order (contact sheets help).

```markdown
# <Deck> presentation version – slide-by-slide plan (<orchestrator>, <date>)

Basis: reading deck <src-deck> (<n> slides, mean <w> words, timing <t> min; baseline from wordcount.py and
the density profile «present»). Reading deck stays untouched; the presentation version renders only into <dst-deck>.

**Must keep (author, verbatim):** «…» – structure …, motto …, architecture pictures with logos …, real inputs …, activities …
**Must go (author):** «…» (e.g. formulas, exercises) – also no mention in the notes.

**Stems:** each slide keeps the stem of its reading slide (pair check compares by stem). A merged slide keeps the stem of
the FIRST slide and absorbs the others (listed as «+ …»). D slides are not rendered (reading deck only).

**Target:** <n> main-part slides + <k> appendix; ≈ <minutes> min; budgets by slide type (SKILL.md §3).

Legend: K keep (small cuts) · S simplify (one visual, no maths, short title) · M merge · D reading deck only ·
AP appendix · WP work package.

## <Part> (WP<n>) · ≈ <min> min
| # | stem (reading deck) | Act | message (≤ 12 words) / one visual | min |
|---|---|---|---|---|
| 1 | 00-title | K | title slide unchanged | ½ |
| 2 | E0b-image-diffusion **+ E0e** | M | «…»: <the one picture> | 3 |
| – | E0d-model-comparison | D | → one sentence in the notes of E0a | – |
| AP | 02g-glossary | AP | appendix reference | 0 |

## Work packages (disjoint files; shared helpers read-only)
| WP | Agent · model | Slides |
|---|---|---|
| WP1 intro + close | builder · opus | … |
| WP7 dividers | builder · sonnet | … |

Estimated timing per part: … = ≈ <sum> min (reading deck <t> min; expect about −30 %).
```

Rules for the plan
- One message per slide; the message line is the future title (≤ 12 words, plain language).
- Name the ONE visual (diagram, architecture with logos, real image, simple chart, or 2–4 bullets).
- Every D/M row says where the content goes (notes of which slide, or reading deck only).
- Activities are planned explicitly (keep / trim / drop – ask the author).
- Updates from the author during the run go into an «UPDATE <date>» block at the top, then into every open brief.
