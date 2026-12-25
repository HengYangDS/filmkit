# Tasks: measure a text by its glyphs

## 1. The ink of each glyph

- [ ] 1.1 `src/filmkit/picture/metrics.py`: `face_metrics` records each mapped character's ink, its glyph's ascent and descent in em, in place of the face's widest ink. Done when `tests/picture/test_metrics.py` checks characters' ink against their glyph outlines.
- [ ] 1.2 `src/filmkit/picture/headless-composition.mjs`: the box of a text is the estimate widened by the ink of its own mapped glyphs placed by the em square for the baseline. Done when `tests/picture/text-metrics.test.mjs` checks a text whose glyph reaches below the estimate and a text whose glyphs are inside it.
- [ ] 1.3 `tests/picture/caption-equivalence.test.mjs`: a caption whose glyph reaches below the estimate states a band that covers it. Done when the test reads the band from the glyph's ink.

## 2. Record and acceptance

- [ ] 2.1 Spec delta for `picture-gates`; `CHANGELOG.md` under `[Unreleased]` records the change.
- [ ] 2.2 `openspec validate measure-a-text-by-its-glyphs --strict` and the Markdown check pass.
- [ ] 2.3 A full proof passes under one host ticket at the Change's head; its record is kept under `build/evidence/measure-a-text-by-its-glyphs/`.
