## Why

Two Changes have landed on `dev` since v0.53.1 was tagged at `df2e7f6d`: `rebind-ethos-0-3-0-beta-2`
and `address-picture-groups-by-content`. They move the repository's ETHOS pin to 0.3.0-beta.2 and add
the incremental picture build: a render draws again only the groups of frames whose inputs changed,
keeps the drawn groups in a content-keyed store trimmed by the standing render receipts, and records
a receipt with no time and no absolute path. A film pins a release tag, so these reach a film only
through a tagged release. The owner asked for a release of D4 on 28 December 2026.

## What Changes

- Release 0.54.0: the `Unreleased` entry of `CHANGELOG.md` becomes the section of 0.54.0, dated
  2026-12-28, with its compare link; `VERSION` reads 0.54.0, and the tag `docs/install.md` names is
  v0.54.0.
- No source, supply or check change in this release: it carries the Changes as they landed on `dev`.

Out of scope: adopting the release in a film, which each film does in its own Change.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. A release names the version of behavior already specified; no requirement changes.

## Impact

`CHANGELOG.md`, `VERSION` and `docs/install.md`. A film pinned to v0.53.1 moves its tag to v0.54.0
and gains the incremental picture build and the ETHOS 0.3.0-beta.2 pin; its first picture build after
adopting draws every group once into the edition's `render-groups/` store, and a later build draws
only the groups whose inputs changed.
