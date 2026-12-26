## Why

Delivering the DDWG film v2.1.0 on filmkit 0.53.0 exposed two defects. `filmkit release --json` and
`--dry-run --json` fail while writing their result document: the result's `manifest` is a `Path`, which
`surface.document` cannot serialize, so the delivery had to use the text output. And 0.53.0 added each
glyph's ink and the em square to the text table, but `metrics.current_table()` judges a stored table
fresh by comparing only the stylesheet's and the fonts' digests. A table written by 0.52.1 has the same
digests without the ink fields, so the audits read it, the headless stand-in fell back to the estimate
and the caption band was wrong. The peer film `ethos-film` met this (band 956–987 instead of 1912–1974)
and moved its stale table aside.

## What Changes

- `src/filmkit/delivery/release.py`: the release result states the manifest's path as a string, so
  `filmkit release --json` writes one JSON document on success as on refusal.
- `src/filmkit/picture/metrics.py`: the text table records the version of the engine that wrote it
  beside the stylesheet's and fonts' digests, and the engine measures the faces again when a stored
  table was written by another engine version.
- Spec deltas: `picture-gates` states that the headless audits read only a table the running engine
  wrote for the current stylesheet and fonts; `screen-surface` states that a verb's success under
  `--json` is one document.
- Tests: `filmkit release --dry-run --json` writes one parseable document; a table of another engine
  is measured again, and the running engine's table is kept.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `picture-gates`: the headless audits keep a stored text table only when the running engine wrote it
  for the film's current stylesheet and fonts.
- `screen-surface`: a verb's successful run under `--json` writes one document.

## Impact

- **Code:** `src/filmkit/delivery/release.py`, `src/filmkit/picture/metrics.py`.
- **Tests:** `tests/delivery/test_release.py`, `tests/picture/test_metrics.py`.
- **Text:** `CHANGELOG.md` under `[Unreleased]`.
- **Unchanged:** the table's faces and metrics, the stand-in's estimate for a table without vertical
  metrics, the JS reader, and every other verb's document.
