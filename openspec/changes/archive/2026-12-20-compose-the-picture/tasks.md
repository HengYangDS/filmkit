## 1. esbuild and the composer

- [x] 1.1 Red: in `tests/picture/test_compose.py`, composing a film's `picture/film/` with a `filmkit/<path>` import and a `film/palette.js` import makes one file whose module comments name `filmkit:<path>` for the library and the film's relative path for the film's own; the same modules composed from two working folders give equal bytes; a `filmkit/` import the library lacks is refused in one message naming the import; esbuild installed at a version other than 0.28.2 is refused naming both versions.
- [x] 1.2 `package.json` and `package-lock.json` add esbuild 0.28.2 exactly; `src/filmkit/picture/compose.mjs` is the esbuild call with the namespace plugin of design decision 2; `src/filmkit/picture/composition.py` owns the place, the pinned version check, the entry and the inputs; 1.1 passes.

## 2. The library's first modules

- [x] 2.1 Red: in `tests/picture/test_library.py`, each module under `src/filmkit/picture/library/` exists with the functions the table in design decision 6 names and no other export, and every library module imports the film's values only as `film/palette.js`; a library module that reads a film-specific value any other way fails.
- [x] 2.2 The library modules stand under `src/filmkit/picture/library/`, with the film's values read from `film/palette.js`; 2.1 passes.

## 3. The composition node, the place, and the ways removed

- [x] 3.1 Red: in `tests/graph/test_nodes.py`, `compose-picture` is a film-wide node whose output is `build/runtime/work/composition/film.js` and whose inputs are the film's `picture/film/**`, `package.json` and `package-lock.json`; stage, render, validation, gate, comparison, review, packaging and verification nodes bind that output and no tracked `picture/film.js`; no node states a way and a record that states one is read without it.
- [x] 3.2 `graph/nodes.py`, `runs.py`, `plan.py`, `places.py`, `build.py` and `opens.py` lose the way mechanism; `graph/chain.py` adds `compose-picture` and binds its output to every consumer named in design decision 3; `rendering.py` and those consumers read the composed place; 3.1 passes with `tests/graph`.

## 4. Records, packaging and verification

- [x] 4.1 Red: in `tests/delivery/test_package_sources.py`, an edition of the sample builds with no tracked `picture/film.js`, stages the composed script, records its SHA-256 as `composition_sha256`, and a release verification reads that digest from the composed file and refuses a release whose composed script differs.
- [x] 4.2 The packaging, verification, comparison, gate, review and subset readers named in Context bind the composed place; 4.1 passes with `tests/delivery`, `tests/picture` and `tests/review`.

## 5. The engine's test entry and the sample film

- [x] 5.1 Red: in `tests/picture/testing.test.mjs`, `openComposition` opens the film's current `picture/film/` modules (a module edited in a copy changes what it draws), and `openModules` loads an entry importing both `filmkit/<path>` and `film/palette.js`.
- [x] 5.2 `picture/testing.mjs` and `picture/headless-composition.mjs` compose through `compose.mjs` and resolve both namespaces through `module.registerHooks`; 5.1 passes.
- [x] 5.3 Red: in `tests/picture/test_subsets.py`, `tests/narration/test_anchors.py` and `tests/graph/test_opens.py`, the subset, anchor and open checks read the composed file, and the sample's picture builds from modules with no `picture/film.js` in its tree.
- [x] 5.4 `examples/sample-film/picture/film/` holds the sample's palette, playback and scenes over the library; its hand-written `picture/film.js` is removed; the tests that measure the sample follow its changed picture; 5.3 passes.

## 6. Documents and acceptance

- [x] 6.1 `docs/film-layout.md` states a film's `picture/film/` sources and the composed place; `CHANGELOG.md` records the break under `[Unreleased]` with a film's migration; no docstring or comment of `src/` names a tracked `picture/film.js` as the composition.
- [x] 6.2 On a copy of each production film (`ethos-film` 0d4e561, `ddwg-film` e7827a4), the frames drawn through the engine's library equal the frames the film's tracked `picture/film.js` draws for every function the library holds; the comparison is recorded in `build/evidence/compose-the-picture/frames-2026-12-19.md`.
- [x] 6.3 An independent review of the whole Change, by a session that has not seen it, is answered in code or in this Change's design (`build/evidence/compose-the-picture/review.md`).
- [x] 6.4 The full proof passes on the archived head.
