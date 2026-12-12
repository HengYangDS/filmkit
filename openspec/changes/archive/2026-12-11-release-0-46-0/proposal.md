## Why

Packaging one edition of a film twice now writes identical bytes: its creation time comes from the `release.date` the
film declares, so a film can reuse what it packaged instead of rebuilding it for a checksum. `dev` holds that Change,
`make-packaging-digest-stable`, and the newest tag, v0.45.0, holds none of it. A film pins a release tag.

## What Changes

- Release 0.46.0: the `Unreleased` entries of `CHANGELOG.md` become the section of 0.46.0, dated the day of the
  release, with its compare link; `VERSION` reads 0.46.0, and the tag a film pins in `docs/install.md` is v0.46.0.
- **Breaking:** a film must declare `release.date` before it is packaged again. A film packaged by this release differs
  from an earlier package of the same edition in its two creation-time tags alone.
- No source, supply, check or output changes: the release carries `make-packaging-digest-stable` as it landed.

Out of scope: adopting the release in a film, which each film does in its own Change.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. A release names the version of behavior already specified; no requirement changes.

## Impact

`CHANGELOG.md`, `VERSION` and `docs/install.md`. A film that adopts v0.46.0 declares its release date before its next
package, and from then on the same edition packaged twice is the same bytes.

Queue: `maintenance`.
