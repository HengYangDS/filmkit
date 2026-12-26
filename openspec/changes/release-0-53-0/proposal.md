## Why

Six Changes have landed on `dev` since v0.52.1 was tagged at `e0bad296`: `measure-texts-by-their-faces`,
`measure-a-text-by-its-glyphs`, `repair-the-scene-layout-review`, `declare-scenes-and-place-them`,
`choose-the-placer-in-the-audits` and `keep-the-constraint-solver`. They carry the caption band and the text box
measured by a text's own glyphs, the declared scene form with its one placer, and the removal of Yoga. A film pins a
release tag, so these reach a film only through a tagged release. The owner decided on 25 December 2026 (D-268) that
the caption-band fix ships with the declared scene layout as this release, after the D3 trial; the trial passed its
gates under the constraint solver and the owner chose that placer (D-269).

## What Changes

- Release 0.53.0: the `Unreleased` entry of `CHANGELOG.md` becomes the section of 0.53.0, dated 2026-12-26, with its
  compare link; `VERSION` reads 0.53.0, and the tag `docs/install.md` names is v0.53.0.
- No source, supply or check change in this release: it carries the Changes as they landed on `dev`.

Out of scope: adopting the release in a film, which each film does in its own Change.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. A release names the version of behavior already specified; no requirement changes.

## Impact

`CHANGELOG.md`, `VERSION` and `docs/install.md`. A film pinned to v0.52.1 moves its tag to v0.53.0; its hand-written
scenes draw the same bytes, and a film that declares a scene places with the constraint solver.
