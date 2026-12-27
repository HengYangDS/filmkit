## Why

Two Changes have landed on `dev` since v0.53.0 was tagged at `df2e7f6d`:
`rebind-ethos-0-3-0-beta-1` and `repair-release-json-and-the-text-table`. They carry the repository's
ETHOS pin and supply move, and two 0.53.0 defects: `filmkit release --json` failing on a `Path` in its
result document, and the headless audits reusing a text table written by an earlier engine. A film pins
a release tag, so these reach a film only through a tagged release. The owner asked for 0.53.1 on
27 December 2026.

## What Changes

- Release 0.53.1: the `Unreleased` entry of `CHANGELOG.md` becomes the section of 0.53.1, dated
  2026-12-27, with its compare link; `VERSION` reads 0.53.1, and the tag `docs/install.md` names is
  v0.53.1.
- No source, supply or check change in this release: it carries the Changes as they landed on `dev`.

Out of scope: adopting the release in a film, which each film does in its own Change.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. A release names the version of behavior already specified; no requirement changes.

## Impact

`CHANGELOG.md`, `VERSION` and `docs/install.md`. A film pinned to v0.53.0 moves its tag to v0.53.1 and
gains the `release --json` document fix and the text-table engine binding; a film whose stored table an
earlier engine wrote measures its faces again once at its first audit.
