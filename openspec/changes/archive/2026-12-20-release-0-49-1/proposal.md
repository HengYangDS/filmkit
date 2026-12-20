## Why

v0.49.0 was tagged at `07107585`, before the fix `resolve-the-staged-member-source` landed on `dev` at
`17d0ab75`. In v0.49.0 the stage's check reads the composed script at the place of today, which a
build no longer writes, so `filmkit build check-picture` refuses a built film's edition with "Staged
member differs from its record or source: film.js". A film pins a release tag, and the film adopting
v0.49.0 stays blocked until a tagged release carries the fix.

## What Changes

- Release 0.49.1: the `Unreleased` entry of `CHANGELOG.md` becomes the section of 0.49.1, dated
  2026-12-20, with its compare link; `VERSION` reads 0.49.1, and the tag `docs/install.md` names is
  v0.49.1.
- No source, supply or check change in this release: the release carries the Change as it landed on
  `dev`.

Out of scope: adopting the release in a film, which each film does in its own Change.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. A release names the version of behavior already specified; no requirement changes.

## Impact

`CHANGELOG.md`, `VERSION` and `docs/install.md`. A film pinned to v0.49.0 moves its tag to v0.49.1
and rebuilds its records under the new engine version.
