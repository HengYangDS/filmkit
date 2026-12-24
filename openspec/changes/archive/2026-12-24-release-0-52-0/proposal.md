## Why

One Change landed on `dev` after v0.51.0 was tagged at `11a3fdba`: `judge-pictures-by-drawn-digests`,
with the draft notes of `faster-films-less-by-hand` and `let-narration-converge`. A film pins a
release tag, so it cannot judge its pictures by drawn digests, hold every frame's luma PSNR to the
floor, or drop the fault scan, sliver measure and repair until a tagged release carries the Change.
The owner asked for this release on 24 December 2026.

## What Changes

- Release 0.52.0: the `Unreleased` entries of `CHANGELOG.md` become the section of 0.52.0, dated
  2026-12-24, with its compare link; `VERSION` reads 0.52.0, and the tag `docs/install.md` names is
  v0.52.0.
- No source, supply or check change in this release: it carries the Change as it landed on `dev`.

Out of scope: adopting the release in a film, and keeping a film's first recordings, which each film
does in its own Change.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. A release names the version of behavior already specified; no requirement changes.

## Impact

`CHANGELOG.md`, `VERSION` and `docs/install.md`. A film pinned to v0.51.0 moves its tag to v0.52.0;
render receipts change (`digests_sha256`, `band_rows` and the lowest PSNR in place of
`drawn_sha256`), pictures rendered by an earlier engine are rendered again, and `repair-pictures`
leaves. No output byte of a delivered film changes.
