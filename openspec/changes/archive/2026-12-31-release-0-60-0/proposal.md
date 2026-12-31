## Why

One Change has landed on `dev` since v0.59.0, at `1758a938`:

- `judge-a-flow-at-every-phase` (12-31): the shared drawing library holds the flow primitive
  (`flowClock`, `flowAlong`, `FLOW_PACE`, `FLOW_EVERY`, `FLOW_SOONEST`, `FLOW_EDGE`) and publishes each
  flow in `layout.flows`; the headless handle gains `flowPhase`; the motion audit sweeps a flow whose
  way moves over every phase of its clock and records each window's worst phase over the pace line as
  a pace finding, counted by the picture review.

A film pins a release tag, so it does not reach a film until a tagged release carries it. The film
that publishes `flows` is the ETHOS film's Change, which adopts this release.

## What Changes

- Release 0.60.0: the `Unreleased` entry of `CHANGELOG.md` becomes the section of 0.60.0, dated
  2026-12-31, with its compare link; `VERSION` reads 0.60.0, and the tag `docs/install.md` names is
  v0.60.0.
- No source, supply or check change in this release beyond what `dev` holds.

Out of scope: adopting the release in a film, which each film does in its own Change, and the
supply Change's own archive, which stays its own.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. A release names the version of behavior already specified; no requirement changes.

## Impact

`CHANGELOG.md` (`## [0.60.0] - 2026-12-31` and its compare link), `VERSION`, `docs/install.md`, and
`openspec/changes/release-0-60-0/`.
