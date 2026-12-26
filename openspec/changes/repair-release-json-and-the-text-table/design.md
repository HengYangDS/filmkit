## Context

`filmkit release` builds its result dict in `delivery/release.py` and, with `--json`, hands it to
`surface.document`. The dict's `manifest` is `delivery.reproduction.MANIFEST`, a `Path` to
`content/release.json`; every other field is already a string (`release.path` is `str(RELEASE)`), so
`json.dumps` raises `TypeError: Object of type PosixPath is not JSON serializable`. The existing tests
call `--json` only on refusals, which build a separate document.

`picture/metrics.current_table()` writes `build/runtime/work/picture-gates/text-metrics.json` when it
is missing or stale and otherwise reuses it. Its staleness test compares only `stylesheet_sha256` and
`fonts_sha256`, returned by `rendering.face_bindings()`. Release 0.53.0 (`62f50625`, `d4c11631`) added
per-glyph `ink` and `em_ascent`/`em_descent` to `face_metrics()`, the same digests. A table written by
0.52.1 therefore passed the test; `headless-composition.mjs` keeps the estimate for a face without
`ink`, so the caption band was measured from the estimate. The table is per film and survives engine
upgrades.

## Goals / Non-Goals

**Goals:** a successful `filmkit release --json` writes one valid JSON document; the headless audits
measure from a table the running engine wrote for the film's current stylesheet and fonts.

**Non-Goals:** the table's faces and metrics, the JS stand-in's fallback for a table without vertical
metrics, any gate's judgement, and other verbs' documents.

## Decisions

**The manifest path as a string.** The result dict states `"manifest": str(MANIFEST)`, as `path` does
for `RELEASE`. The dict is the document; its values are JSON data.

**The table binds the engine that wrote it.** `metrics.bindings()` returns
`{**rendering.face_bindings(), "engine_version": released.version()}`, the same shape as
`gates.current_bindings()`. `text_metrics()` writes those bindings beside the faces; `current_table()`
keeps a stored table only when every binding equals the running engine's. A release of the engine makes
every film's table stale once, and the film measures again at its next audit; a change to the film's
stylesheet or font bytes stays caught by the digests. A hand-bumped table format constant would depend
on remembering to bump it, and testing the fields the stand-in reads would make every supported
fallback look stale.

## Risks / Trade-offs

- Each engine upgrade re-measures every film's fonts once before its first audit. Measuring is a bounded
  pass over the declared fonts' character maps.
- `released.version()` is the installed distribution's version, so uncommitted edits of `metrics.py`
  under the same version keep a table that version wrote. This is the limit `gates.current_bindings()`
  already has; a developer measuring edited metrics moves the table aside.
- A table from another engine version is no longer reused even where its fields are unchanged; the
  guarantee bought is that the audits never read metrics code older than the running engine.

## Migration

None. A table written before this Change has no `engine_version` and is measured again on first use.
