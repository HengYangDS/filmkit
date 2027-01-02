# Proposal: Sink the films' common mechanisms into filmkit

## Why

`ddwg-film` and `ethos-film` are two films that pin filmkit. A survey of both on 2 January 2027 found
the same mechanisms written twice in both repositories, and the copies are already drifting:

- `tests/engine.mjs` finds the installed engine in two ways (one builds a path from the package
  directory, one reads `filmkit.api.TEST_ENTRY`).
- `tests/picture/page.mjs` repeats `scenesThatPaint` and `emptySpeech` in both films.
- `tests/picture/modules.{en,zh}.test.mjs` repeat in both films, almost verbatim.
- `tests/test_film.py` repeats the engine-pin, declaration and edition checks; `ddwg-film` still
  imports engine internals (`filmkit.film`, `filmkit.repository`, `filmkit.production`,
  `filmkit.review.listening_plan`) while `ethos-film` uses `filmkit.api`.
- `tests/delivery/test_release.py` repeats the release-sources checks in two different ways.
- `system/gates.toml` repeats the film gates and has drifted: `ethos-film` has `film-sources` and
  `ddwg-film` does not; their ETHOS provider names also differ.
- `pyproject.toml` `[tool.uv] constraint-dependencies` is a hand-kept copy of filmkit's runtime pins
  that differs between the two films; filmkit's `released.json` is the source and `filmkit check`
  already checks it.
- `picture/film/palette.js` exports the same names in both films, and `LABEL`, `TYPE` and
  `FRAME_WIDTH` have the same values; `picture/index.html` differs only in declaration values.
- `.config/checks/*`, `.config/ci/runners.toml`, `.config/npm/npmrc`, `.editorconfig`, `.gitignore`,
  `openspec/config.yaml` and `.ethos/release.toml` are byte-identical in both films.

## What Changes

- A film's Node test kit becomes the engine's test entry: the common picture assertions, resolve
  hooks, library location and edition helpers move into `filmkit` and the films' harness files go.
- Generic declaration checks move into `filmkit check` and `filmkit.api` becomes the one Python
  surface a film imports.
- The picture frame and palette contract, and the page bootstrap, become engine-owned; film values
  live in the film declaration.
- The engine-owned parts of a film repository (film gate entries, runtime constraint pins, npm
  scripts) ship from filmkit; ETHOS keeps repository governance.
- `ddwg-film` and `ethos-film` delete their copies and adopt the new engine release.

**BREAKING**: the film-facing API may change without compatibility shims; the two films adopt the
new release in their own Changes.

## Capabilities

### New Capabilities

None. This mechanism belongs to the engine and its films; `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

`filmkit.api`, the Node test entry, the picture library and staging, `filmkit check`, docs; and the
`ddwg-film` and `ethos-film` repositories.
