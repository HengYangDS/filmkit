## Why

Each production film carries its own copy of the drawing library under `picture/film/` and its own bundler, `picture/bundle.mjs`, and tracks the bundle it makes, `picture/film.js`, which the engine stages and records by its SHA-256. The engine's contract is that the tracked tree holds sources only, and the owner chose on 19 December 2026 that the engine owns the whole drawing library, one law for each function, each film keeping only its own content (D-257). The two copies were cut from ddwg-film 1.0.0 on 31 October and have grown apart since: by reading both films at their heads, most library functions are the same or differ only in a value that belongs to the film, and five groups hold different laws (`build/evidence/engine-owns-drawing-library/`).

This is the second slice of D1. It moves the composition into the engine and gives the engine the library's functions whose two copies agree in law, so that no frame of either film changes by it. The third slice chooses one law for each of the diverged functions, and its changed frames go to the owner.

## What Changes

- **BREAKING: the engine composes each film's picture.** The engine bundles the film's modules under `picture/film/`, from the entry `picture/film/playback.js`, with its own library into the composition `build/runtime/work/composition/film.js`, with esbuild, which the engine now pins. A new film-wide node, `compose-picture`, makes it; the stage, the records, the reviews and the packages bind that file where they bound `picture/film.js`. A film tracks no `picture/film.js`, no `picture/bundle.mjs` and no `compose` script.
- **The engine holds a drawing library.** Its modules stand under `src/filmkit/picture/library/`, and a film's modules import them as `filmkit/<path>`; the library reads what belongs to the film from the film's `picture/film/palette.js`, imported as `film/palette.js`. The bundle names each library module `filmkit:<path>`, so its bytes do not depend on where the engine is installed.
- **The library's first functions** are those whose two copies agree in law, with each film's own values moved into its palette (the table in the design). A film's copy of a function that the library does not hold yet stays the film's.
- **A film's tests reach both through the engine's one entry.** `openComposition` composes the film's current modules before it opens them, and `openModules` resolves `filmkit/` and `film/` as the bundle does.
- **The sample film's picture becomes modules** over the library: its hand-written `picture/film.js` is replaced by `picture/film/` with its palette, its scenes and its entry. Its picture changes, and the engine's tests that measure it follow.
- **The node table loses its ways.** No node has had two ways since `draw-both-pictures`; each node states its inputs as one function of an edition, and a run's key and record state no way.

## Capabilities

### New Capabilities

- `drawing-library`: the engine's library of drawing functions, how a film imports it, what the library reads from the film, and how the engine composes and binds the picture.

### Modified Capabilities

- `film-engine`: a film's picture sources and its test entry.
- `native-picture`: the stage copies the composition the engine made.
- `run-records`: the composition is a node's output; nodes have no ways.
- `font-subsets`, `narration-anchors`, `picture-gates`, `picture-motion`, `review-rounds`: they name the composition where they named `picture/film.js`.
- `sample-film`: its picture is modules over the library.

## Impact

- New: `src/filmkit/picture/compose.mjs`, `src/filmkit/picture/composition.py`, `src/filmkit/picture/library/`. Changed: `package.json` and its lock (esbuild 0.28.2), `picture/rendering.py`, `picture/testing.mjs`, `picture/headless-composition.mjs` and the audits that open the composition, `graph/nodes.py`, `graph/runs.py`, `graph/plan.py`, `graph/build.py`, `graph/opens.py`, `graph/places.py`, `graph/chain.py`, `graph/bindings.py`, the sample's `picture/`, `docs/film-layout.md`, and the tests that name them.
- Every run key changes, as with any engine release. The composition's bytes change for every film: its library modules are named `filmkit:<path>` and its banner is the engine's. By reading, no frame of either production film changes; the proof on a copy of each production film compares the drawn-frame digests.
- A film adopting this release removes `picture/film.js`, `picture/bundle.mjs` and its `compose` script, moves its own values into its palette, imports the library's functions from `filmkit/` and removes its copies of them. The films session makes these edits in the film repositories after the release.
- Out of scope: the diverged laws (the third slice of D1), the scenes' own code, the renderer and the gates.
