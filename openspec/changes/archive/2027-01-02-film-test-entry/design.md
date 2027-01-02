# Design: Give a film's tests the whole kit through the engine's test entry

## Context

The engine's test entry already opens a film's composition and unbundled modules on a derived
timeline. The films add, each in its own copy, two assertions over a rendered picture
(`scenesThatPaint`, `emptySpeech`), the resolve hooks a test uses to import a film module directly,
the library's path, and a default entry and edition opener. See `proposal.md` for the survey.

## Goals / Non-Goals

**Goals:**

- One implementation of the shared picture assertions and hooks, in the engine's test entry.
- A film's Python imports need only `filmkit.api`.

**Non-Goals:**

- Moving a film's own assertions, scenes or drawing into the engine.
- A Node package resolution of the engine: a film still finds the entry through
  `filmkit.api.TEST_ENTRY`, as the spec states.

## Decisions

### 1. The entry exports the shared kit

`testing.mjs` exports:

- `derivedTimeline(code)` and `openComposition(code, timeline)` and `openModules(code, timeline, entry)` as before;
- `openEdition(code)`, which opens the film's modules from `PLAYBACK` on the derived timeline;
- `registerFilmHooks(root)`, the `filmkit/` and `film/` resolve hooks, used by `openModules` and by a test that imports a film module directly;
- `scenesThatPaint(composition, film)`, the scenes that paint a word while each segment's voice runs, sampled at 0.15, 0.5, 0.85 and 1 of the voice window, refusing a text whose bounds are not finite;
- `emptySpeech(composition, film)`, each run of speech longer than 0.5 s over a frame with no firm mark or word of a scene, as `<segment>@<start>`;
- `LIBRARY` (the library directory's path) and `PLAYBACK` (`picture/film/playback.js`).

### 2. `filmkit.api` adds `listening_plan`

`filmkit.api.listening_plan(out)` is the function `filmkit.review.listening_plan` gives; it is the
one engine name `ddwg-film`'s tests reach for outside `api`.

## Risks / Trade-offs

- Exporting `LIBRARY` and `PLAYBACK` fixes names films may now rely on -> the release note names
  them and the spec scenarios hold them.
- `scenesThatPaint` raises where a text has non-finite bounds -> the error carries the segment and
  text, as the films' own copies did.
