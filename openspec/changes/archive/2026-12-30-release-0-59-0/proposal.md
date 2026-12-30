## Why

Four Changes have landed on `dev` since v0.58.0, at `f61d495f`:

- `supply-upgrade` (12-30, open on `dev`): `uv.lock` refreshed to latest admitted releases
  (annotated-types 0.8.0 → 0.9.0, httpcore2 and httpx2 2.18.2 → 2.18.4, regex 2026.12.23 →
  2026.12.31, typer 0.29.5 → 0.30.3), Vale 3.33.1 → 3.33.2, and the released record regenerated
  on the refreshed locks.
- `report-the-picture-words-an-edit-leaves` (12-30): `filmkit edit` adds `picture_words` to the
  entry of each segment whose text it changed, naming the quoted phrases of the film's `picture/`
  modules the old text said and the new text no longer says.
- `compare-a-retake-on-the-soundtrack` (12-30): a film declares `[sound.previous]` (a path per
  edition) and optionally `previous_margin_db`; the sound gate record states each thought's
  selected take digest and `check-sound` refuses a changed take whose clarity reads lower than
  the previous edition's beyond the margin.
- `write-the-threshold-sources` (12-30): `docs/research/threshold-sources.md` names the sources
  of the pace line, the row floor, the thought level tolerance and the English reading rate.

A film pins a release tag, so it does not reach a film until a tagged release carries it.

## What Changes

- Release 0.59.0: the `Unreleased` entry of `CHANGELOG.md` becomes the section of 0.59.0, dated
  2026-12-30, with its compare link; `VERSION` reads 0.59.0, and the tag `docs/install.md` names
  is v0.59.0.
- No source, supply or check change in this release beyond what `dev` holds.

Out of scope: adopting the release in a film, which each film does in its own Change, and the
supply Change's own archive, which stays its own.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. A release names the version of behavior already specified; no requirement changes.

## Impact

`CHANGELOG.md` (`## [0.59.0] - 2026-12-30` and its compare link), `VERSION`, `docs/install.md`,
and `openspec/changes/release-0-59-0/`.
