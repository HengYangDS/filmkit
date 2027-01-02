# Design: Sink the films' common mechanisms into filmkit

## Context

Two films pin filmkit: `ddwg-film` (engine 0.60.0 at its last read) and `ethos-film`. Their repositories
each hold the film's sources, its picture program and a copy of the repository scaffolding that a
film needs. The survey in the proposal names every mechanism that both films carry; the copies have
already drifted. filmkit's own contract already says a film's tests import only `filmkit.api` and
`filmkit.api.TEST_ENTRY` (`docs/film-tests.md`), and `filmkit check` already asks the lock and
runtime questions those tests repeat.

The owner allows fully breaking changes for this work: the film-facing surface may be rebuilt
without compatibility shims, and both films adopt the new release in their own Changes.

## Goals / Non-Goals

**Goals:**

- Each common mechanism has one owner: the engine, the film's declaration, or ETHOS governance.
- A film repository holds its content and its picture scenes, and nothing the engine already owns.
- The engine derives or checks what it already knows, rather than leaving films to keep a copy.

**Non-Goals:**

- Moving any film content (scripts, voices, readings, concepts, review records) or picture scenes
  and drawing into the engine.
- Taking over ETHOS governance files (format policy, CI runners, release peer, provider names).
- Changing a film's rendered output: an engine change keeps every existing film's output bytes.

## Decisions

### 1. The ownership rule

A mechanism belongs to filmkit exactly when the engine's own contract fixes it and every film that
pins the engine would have the same one; its values stay in the film's declaration; repository
rules ETHOS governs stay with ETHOS, and filmkit supplies only the gate entries that name its own
verbs (`filmkit check`, `filmkit verify`, `filmkit release`). A fact the engine already holds
(runtime versions in `released.json`, the test entry, library shapes) is never maintained beside
it by a film: the film derives it or `filmkit check` names the difference.

### 2. The film test kit is the engine's Node test entry

`filmkit.api.TEST_ENTRY` already exports `derivedTimeline`, `openComposition` and `openModules`.
It also exports the common picture assertions both films wrote (`scenesThatPaint`, `emptySpeech`),
the resolve hooks for `filmkit/*` and `film/*`, the library location and `openEdition(code)` with
the default entry `picture/film/playback.js`. A film's tests import the engine package directly,
so no film carries `tests/engine.mjs` to find the installed engine.

### 3. Generic declaration checks are `filmkit check` questions; `filmkit.api` is the one Python surface

Checks that depend only on the engine contract become questions of `filmkit check`: the edition
folder holds exactly its declared places; the `[release] sources` picture modules are exactly the
modules reachable from the picture entry by relative imports; each edition's summary reads in its
edition's language. The engine-pin and runtime questions already asked by `python_lock` and
`npm_packages` stay there, and the films' duplicate tests go. `filmkit.api` gains the names
`ddwg-film` still reaches for among engine internals (`listening_plan` and any other public helper
it needs); a film imports only `filmkit.api` in Python.

### 4. The picture frame and palette contract are the engine's; their values are the film's

The library exports the frame constants (`FRAME_WIDTH`, `FRAME_HEIGHT`, `FRAME_AXIS`, `FRAME_CY`),
the label scale defaults and the palette role contract; the film declares only its own colours,
faces, camera and ink. The engine generates the picture page and its resolution from the film's
declaration (title, faces, fonts, duration), so a film carries no `picture/index.html` or
`picture/film/canvas.js` copy. Values the composition and the engine both read live in the film
declaration (`content/film.toml` and `picture.json`) and reach the page as `film.picture`.

### 5. The engine ships the film repository parts it owns

`pyproject.toml`'s `[tool.uv]` constraint pins are generated from `released.json`; the film gate
entries (`film-checks`, `film-media`, `film-reproduction`, `film-sources`) and proof sets ship as
the engine's film gate template; the npm scripts that run the film's tests and format its Markdown
come from the same template. `.config/checks/*`, `.config/ci/*`, `.config/npm/npmrc`,
`.ethos/release.toml`, `openspec/config.yaml` and root governance stay with ETHOS.

### 6. Breaking changes are taken once, in stages

The four pillars land as four filmkit Changes in dependency order, each proven, released and then
adopted by both films at their next engine pin (R-68). No compatibility shims are kept: the film
Changes delete the copies in the same step.

## Risks / Trade-offs

- A palette value moving from `palette.js` to the film declaration changes the inputs the render
  group key hashes -> the picture-frame Change states the key change and compares rendered frames
  before and after; existing films' delivered bytes stay the same.
- Provider names and ETHOS-owned files are not filmkit's to rewrite -> the repository-template
  Change coordinates with ETHOS and leaves governance files untouched.
- A film adopting a release that breaks its imports must change in one Change -> each film's
  adoption Change pins the new release, deletes the duplicates and rebuilds to compare output.

## Delivery

0. This planning draft records the design; it declares no specs and no tasks.
1. `film-test-entry`: the Node test entry and the Python public surface.
2. `film-check-questions`: the generic questions in `filmkit check`.
3. `film-picture-frame`: the frame and palette contract, page bootstrap and declaration values.
4. `film-repository-template`: the engine-owned film repository parts.
5. `ddwg-film` and `ethos-film` each adopt the release and delete their copies.
