## Why

Two Changes have landed on `dev` since v0.60.0, at `0d58f44c`:

- `state-the-hosts-memory-in-run-records` (12-31): a run record states the host's memory at both
  ends under `host_memory` (swap in use in MB and the memory pressure level, the two readings host
  rule 9 takes), null where the host states none or one only, and the convergence record keeps it
  beside the load; a record of an earlier engine reads as before.
- `write-down-archive-checks-and-library-homes` (12-31): `CONTRIBUTING.md` names the checks to run
  before a Change is archived and the three places a drawing-library module is entered.

The draft `decide-before-heavy-work` closed and `supply-upgrade` was archived with no behavior
change. A film pins a release tag, so none of this reaches a film until a tagged release carries
it.

## What Changes

- Release 0.61.0: the `Unreleased` entries of `CHANGELOG.md` become the section of 0.61.0, dated
  2026-12-31, with its compare link; `VERSION` reads 0.61.0, and the tag `docs/install.md` names is
  v0.61.0.
- No source, supply or check change in this release beyond what `dev` holds.

Out of scope: adopting the release in a film, which each film does in its own Change.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. A release names the version of behavior already specified; no requirement changes.

## Impact

`CHANGELOG.md` (`## [0.61.0] - 2026-12-31` and its compare link), `VERSION`, `docs/install.md`, and
`openspec/changes/release-0-61-0/`.
