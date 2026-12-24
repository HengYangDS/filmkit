# Tasks: measure texts by their faces

## 1. The face's vertical metrics

- [x] 1.1 `src/filmkit/picture/metrics.py`: each face in the table carries `ascent` and `descent` (the ink over its mapped glyphs, in em) and `em_ascent` and `em_descent` (its em square, from `OS/2`). Done when `tests/picture/test_metrics.py` checks them against the font's glyph outlines and tables for the sample film's faces.
- [x] 1.2 `src/filmkit/picture/headless-composition.mjs`: `readTextMetrics` carries the vertical metrics; `textMetrics` places the face's box by the em square for `top`, `middle`, `alphabetic` and `bottom`; a family without them keeps the estimate. Done when `tests/picture/headless-composition.test.mjs` checks the box for each baseline and the estimate without metrics.
- [x] 1.3 `tests/picture/caption-equivalence.test.mjs`: a caption in a declared face states a band that covers the face's ink rows below the middle-baseline estimate. Done when the test reads the band bottom from the face's metrics.

## 2. Record and acceptance

- [x] 2.1 Spec delta for `picture-gates` and `caption-equivalence`; `CHANGELOG.md` under `[Unreleased]` records the fix.
- [ ] 2.2 `openspec validate measure-texts-by-their-faces --strict` and the Markdown check pass.
- [ ] 2.3 A full proof passes under one host ticket at the Change's head; its record is kept under `build/evidence/measure-texts-by-their-faces/`.
