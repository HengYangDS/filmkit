## Why

Two Changes landed on `dev` since v0.56.0, at `c48a5352`:

- `state-the-repository-conventions` (12-29 18:08): the repository declares its Ruff settings in
  `.config/checks/ruff/ruff.toml`, `mise run fix` applies them, `mise run check` runs the
  convention tests before the suites, and `CONTRIBUTING.md` states the release flags and the
  workflow follow-up rule.
- `declare-a-language-in-its-film` (12-29 21:20): a film declares a language the engine does not
  hold at `languages/<code>.toml`, admitted into the language table when the film is read; the
  sample film proves a third language on a temporary copy without engine code.

A film pins a release tag, so neither reaches a film until a tagged release carries them.

## What Changes

- Release 0.57.0: the `Unreleased` entry of `CHANGELOG.md` becomes the section of 0.57.0, dated
  2026-12-29, with its compare link; `VERSION` reads 0.57.0, and the tag `docs/install.md` names
  is v0.57.0.
- No source, supply or check change in this release: it carries the two Changes as they landed on
  `dev`.

Out of scope: adopting the release in a film, which each film does in its own Change.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. A release names the version of behavior already specified; no requirement changes.

## Impact

`VERSION`, `CHANGELOG.md`, `docs/install.md` and this Change only.
