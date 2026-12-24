## Why

One Change landed on `dev` after v0.52.0 was tagged at `5496ba72`: `repair-no-encoder-draw`, whose
fix keeps a draw without an encoder from copying the whole picture on every frame until the process
is killed. The `ethos-film` session met that fault on 0.52.0 in `qualify-renderer:zh` (SIGKILL at
about 165 s, reported on 24 December 2026), and a film pins a release tag, so the fix reaches a film
only through a tagged release.

## What Changes

- Release 0.52.1: the `Unreleased` entry of `CHANGELOG.md` becomes the section of 0.52.1, dated
  2026-12-24, with its compare link; `VERSION` reads 0.52.1, and the tag `docs/install.md` names is
  v0.52.1.
- No source, supply or check change in this release: it carries the Change as it landed on `dev`.

Out of scope: adopting the release in a film, which each film does in its own Change.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. A release names the version of behavior already specified; no requirement changes.

## Impact

`CHANGELOG.md`, `VERSION` and `docs/install.md`. A film pinned to v0.52.0 moves its tag to v0.52.1;
no output byte changes and no receipt's fields change.
