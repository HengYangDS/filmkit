## Why

`dev` holds the Changes that landed after the newest tag, v0.48.0: the reference voice's
qualification (`qualify-a-reference-voice`), the release documents and a film's adoption of a release
(`fill-the-release-documents`, `adopt-an-engine-release`, `publish-the-release-assets`,
`publish-uploads-in-parallel`, `check-documented-versions`, `refuse-stale-review-citations`), the
picture composed from its modules (`draw-both-pictures`, `compose-the-picture`), the bootstrap that
composes the sample film's picture (`bootstrap-composes-the-sample-picture`), and the fixes of the
18 December source reviews. A film pins a release tag; the films' next editions need these Changes in
a tagged release before they can adopt them.

## What Changes

- Release 0.49.0: the `Unreleased` entries of `CHANGELOG.md` become the section of 0.49.0, dated
  2026-12-20, with its compare link; `VERSION` reads 0.49.0, and the tag `docs/install.md` names is
  v0.49.0.
- **Breaking:** a film's next edition on this release changes in three ways, each stated **Breaking**
  in the `CHANGELOG.md` entry: the `reference` edit binds only a qualified recording, the engine
  composes each film's picture from its modules, and an edition's uncaptioned picture is always drawn
  from its own stage.
- No source, supply or check change in this release: the release carries the Changes as they landed
  on `dev`.

Out of scope: adopting the release in a film, which each film does in its own Change.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. A release names the version of behavior already specified; no requirement changes.

## Impact

`CHANGELOG.md`, `VERSION` and `docs/install.md`. A film that adopts v0.49.0 qualifies a reference
recording before its cast binds it, moves its picture modules to the engine's library, and rebuilds
its uncaptioned pictures from their own stages.

Queue: `maintenance`.
