## Why

Three Changes have landed on `dev` since v0.54.0 was tagged at `9eccd98b`:
`run-the-proof-static-gates-in-the-check`, `rebind-ethos-0-3-0-beta-3` and
`give-each-edition-its-picture-words`, the last giving the shared drawing library each edition's
picture words by id and no language branch. A film pins a release tag, so
these reach a film only through a tagged release. With 0.55.0 a film adopts the per-edition picture
words, the check that runs the proof's static gates and the ETHOS 0.3.0-beta.3 pin. The owner asked
for the rest of E1 to be finished on 28 December 2026 (「继续，把剩下的做完」).

## What Changes

- Release 0.55.0: the `Unreleased` entry of `CHANGELOG.md` becomes the section of 0.55.0, dated
  2026-12-28, with its compare link; `VERSION` reads 0.55.0, and the tag `docs/install.md` names is
  v0.55.0.
- No source, supply or check change in this release: it carries the Changes as they landed on `dev`.

Out of scope: adopting the release in a film, which each film does in its own Change, including
giving its editions `content/<code>/picture.json` and reading its picture words by id.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. A release names the version of behavior already specified; no requirement changes.

## Impact

`CHANGELOG.md`, `VERSION` and `docs/install.md`. A film pinned to v0.54.0 moves its tag to v0.55.0
and gives every edition a `content/<code>/picture.json` of its picture words and caption size, reads
its picture words by id through `filmkit/timeline.js`'s `word(id)`, and runs `mise run check` with the
proof's readiness tier first.
