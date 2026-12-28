## Why

The Change `hand-picture-values-to-headless-tools` landed on `dev` at `22df1ba2` after v0.55.0 was
tagged at `d0de51dc`. A film pins a release tag, so the fix reaches a film only through a tagged
release. With 0.55.1 a film adopts the per-edition picture words, the check that runs the proof's
static gates and the ETHOS 0.3.0-beta.3 pin, and its rebuild passes `prove-captions` and
`check-picture`. The owner asked for E3 to be finished on 28 December 2026 (「继续，把 E3 做完」), and
`ethos-film`'s adoption of 0.55.0 stopped at `prove-captions:zh` on the defect this Change releases.

## What Changes

- Release 0.55.1: the `Unreleased` entry of `CHANGELOG.md` becomes the section of 0.55.1, dated
  2026-12-29, with its compare link; `VERSION` reads 0.55.1, and the tag `docs/install.md` names is
  v0.55.1.
- No source, supply or check change in this release: it carries the Change as it landed on `dev`.

Out of scope: adopting the release in a film, which each film does in its own Change.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. A release names the version of behavior already specified; no requirement changes.

## Impact

`CHANGELOG.md`, `VERSION` and `docs/install.md`. A film pinned to v0.55.0 moves its tag to v0.55.1;
its sources and drawn picture need no change, and its caption proof and picture gate record are
written again with the new `picture_values_sha256` binding.
