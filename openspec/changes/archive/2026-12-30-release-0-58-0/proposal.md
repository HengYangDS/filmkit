## Why

One Change landed on `dev` since v0.57.0, at `3c33ef58`:

- `text-review-before-narration` (12-30 10:56): a film declares `[text_review] required = true`
  and its narration is refused before any model loads unless `content/review/text-review.json`
  holds a passing entry for the edition's current script digest; a dry run and the reference
  qualification are not refused, and a film that does not declare the table behaves as before.

A film pins a release tag, so it does not reach a film until a tagged release carries it.

## What Changes

- Release 0.58.0: the `Unreleased` entry of `CHANGELOG.md` becomes the section of 0.58.0, dated
  2026-12-30, with its compare link; `VERSION` reads 0.58.0, and the tag `docs/install.md` names
  is v0.58.0.
- No source, supply or check change in this release: it carries the one Change as it landed on
  `dev`.

Out of scope: adopting the release in a film, which each film does in its own Change.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. A release names the version of behavior already specified; no requirement changes.

## Impact

`VERSION`, `CHANGELOG.md`, `docs/install.md` and this Change only.
