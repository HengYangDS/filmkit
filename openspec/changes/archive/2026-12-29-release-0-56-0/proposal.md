## Why

The Change `hold-the-chapter-card-readable` landed on `dev` at `e17e7550`. It gives films a
declared `[picture] chapter_hold` and makes the engine hold the chapter card at full opacity for
that time, with the first scene 0.1 s after the card starts to leave and `filmkit check` refusing
a designed chapter pause under `chapter_hold + 1.35` s. `ddwg-film`'s round-1 Chinese review of
v2.2.0 asked for the fix (finding M01) and waits for a release to adopt it. A film pins a release
tag, so the fix reaches a film only through a tagged release.

## What Changes

- Release 0.56.0: the `Unreleased` entry of `CHANGELOG.md` becomes the section of 0.56.0, dated
  2026-12-29, with its compare link; `VERSION` reads 0.56.0, and the tag `docs/install.md` names
  is v0.56.0.
- No source, supply or check change in this release: it carries the Change as it landed on `dev`.

Out of scope: adopting the release in a film, which each film does in its own Change.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. A release names the version of behavior already specified; no requirement changes.

## Impact

`VERSION`, `CHANGELOG.md`, `docs/install.md` and this Change only.
