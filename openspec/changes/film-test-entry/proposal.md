# Proposal: Give a film's tests the whole kit through the engine's test entry

## Why

`ddwg-film` and `ethos-film` each carry their own `tests/picture/page.mjs` and `tests/engine.mjs`:
both implement the same `scenesThatPaint` and `emptySpeech` assertions, the same resolve hooks, and
each finds the installed engine in its own way. `ddwg-film` also still imports engine internals
(`filmkit.film`, `filmkit.repository`, `filmkit.production`, `filmkit.review.listening_plan`)
because `filmkit.api` does not expose `listening_plan`. The copies have already drifted; the
engine's spec says a film's tests import only `filmkit.api` and `filmkit.api.TEST_ENTRY`.

## What Changes

- The engine's Node test entry `filmkit/picture/testing.mjs` exports the whole shared kit:
  `derivedTimeline`, `openComposition`, `openModules`, `openEdition`, `registerFilmHooks`,
  `scenesThatPaint`, `emptySpeech`, `LIBRARY` and `PLAYBACK`.
- `filmkit.api` exports `listening_plan`.
- `docs/film-tests.md` names the exported kit.
- **BREAKING**: the two films delete their harness copies and use the entry; a release note says
  what a film changes.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `film-engine`: the requirement "A film's tests reach the engine through one interface" names the
  whole exported test kit and `filmkit.api.listening_plan`.

## Impact

`src/filmkit/picture/testing.mjs`, `src/filmkit/api.py`, `docs/film-tests.md`, tests and the two
films when they adopt the release.
