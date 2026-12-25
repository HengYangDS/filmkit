## Why

The DDWG film's picture gates, run on the trial engine at `607d9aca`, refused 37 findings in the Chinese
edition and 30 in the English, across chapters 01 to 29. The engine Change `measure-texts-by-their-faces`
gave every text in a declared face the face's widest ink: for Noto Sans CJK 1.323 em above and 0.549 em
below the baseline, about 54 px tall at the 29 px label size, where the old estimate was 30 px. A label's
own glyphs reach about 0.84 em above and 0.08 em below, inside the estimate; the caption band needed the
ink only because a caption can hold `|`, which reaches 0.659 em below a middle baseline. The face's widest
ink made every label box nearly twice as tall and the audits see overlaps, collisions and offsets that no
text paints.

## What Changes

- `src/filmkit/picture/metrics.py`: each face's table entry holds the ink of each mapped character, its
  glyph's ascent and descent in em, in place of the face's widest ink.
- `src/filmkit/picture/headless-composition.mjs`: the box of a text in a declared face is the estimate
  widened by the ink of its own mapped glyphs, placed by the face's em square for its baseline.
- Spec delta for `picture-gates`: the audits' text box is the estimate widened by the text's glyphs' ink.
- Tests: the table holds each character's ink; the stand-in gives a text its own glyphs' ink over the
  estimate; the caption band covers a caption whose glyphs reach below the estimate.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `picture-gates`: the headless audits give a text in a declared face the estimate widened by the ink of
  the glyphs it draws.

## Impact

- **Code:** `src/filmkit/picture/metrics.py`, `src/filmkit/picture/headless-composition.mjs`.
- **Tests:** `tests/picture/test_metrics.py`, `tests/picture/text-metrics.test.mjs`,
  `tests/picture/caption-equivalence.test.mjs`.
- **Text:** `CHANGELOG.md` under `[Unreleased]`.
- **Unchanged:** the caption band's rule, every gate's judgement, and the box of a text whose ink is
  inside the estimate.
