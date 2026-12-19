## Context

See `proposal.md` for why. This design fixes the ownership, the places and the entry points the proposal's capabilities state.

Today the composition is one tracked file per film, `picture/film.js`, made by the film's own `picture/bundle.mjs` (esbuild 0.28.2, entry `picture/film/playback.js`, every import relative), and a film test holds the tracked bytes to the bundler's output. The engine's `picture/rendering.py` names it `COMPOSITION_SCRIPT`: `template.py` inlines its text into the renderer document, `rendering.staged_members` copies it into each stage, and `graph/bindings.py` binds it as an input of the staging. Its SHA-256 is recorded as `composition_sha256` by the stage record and the gates (`picture/gates.py`), the comparison's list (`picture/equivalence.py`), the reviews (`review/round.py`, `review/motion.py`) and the packaging (`delivery/packaging.py`, with `composition_owner`), and read back by `delivery/verification.py`; `picture/subsets.py` reads the characters the file holds; `picture/anchor_reads.py` requires it beside the anchors; `picture/testing.mjs` opens it through `headless-composition.mjs` (`COMPOSITION = "picture/film.js"`).

At the lane's base (D1a, `52841f44`) no node has two ways, and the way mechanism still stands in `graph/nodes.py` (`Node.ways`, `default_way`, `way`), `graph/runs.py`, `graph/plan.py`, `graph/places.py`, `graph/build.py` and `graph/opens.py`. D1a's design handed its removal to the Change that next changes the graph; this one does, by adding `compose-picture`.

The two films' libraries, and what agrees in law, were read on 2026-12-19 at `ethos-film` `0d4e561` and `ddwg-film` `e7827a4` (`build/evidence/engine-owns-drawing-library/`: `inventory.md`, `shared-functions-2026-12-19.md`, `diverged-laws-2026-12-19.md`, `design-notes.md`). Both film heads still stand at those commits.

## Goals / Non-Goals

**Goals:**

- One owner for the composition: the engine composes the film's modules with its own library into a node output below `build/`.
- One place for the library, imported as `filmkit/<path>`; the film's own values reach the library only through `film/palette.js`.
- The test entry composes and resolves the film's modules the way the build does.
- One way per node: the way mechanism is gone.

**Non-Goals:**

- The diverged laws (the proposal's third slice, D1c).
- The scenes' own code, the renderer's qualification, the gates' laws.
- A film's edit of its own modules, which the films session makes after the release.

## Decisions

1. **esbuild, pinned at 0.28.2, bundles in `src/filmkit/picture/compose.mjs`, owned by `src/filmkit/picture/composition.py`.**
   - **Rests on:** the dependency decision of 2026-12-19 (`design-notes.md`, 14:40, dependency-guard): esbuild 0.28.2, MIT, exact version both films already install, 0 advisories, a lockfile-only resolution adds one direct and 26 optional platform entries, `engines.node >=18` against host Node 26.15.1, a `postinstall` that checks the platform binary — the pattern the engine's `package.json` already installs `@napi-rs/canvas` with; `renderer.require_renderer` is the engine's precedent for holding an installed npm package to its pinned version.
   - **Considered:** (a) a hand-written resolver; (b) esbuild called with a namespace plugin; (c) another bundler.
   - **Chosen because:** (b) bundles in one call, gives the namespace control decision 2 needs, and is the bundler today's film bytes came from; (a) reimplements module resolution for no gain; (c) is not installed and departs furthest from today's output.
   - **Applies to:** `package.json`, `package-lock.json`, `src/filmkit/picture/compose.mjs`, `src/filmkit/picture/composition.py`.
2. **Library modules resolve into their own namespace `filmkit:<path>`; the film's modules keep relative names.**
   - **Rests on:** the esbuild 0.28.2 probe of 2026-12-19 14:37 (`design-notes.md`): a plugin that resolves `filmkit/<path>` in a `filmkit` namespace, loading from the engine's library, writes `// filmkit:<path>` before each library module and leaves the film's own modules as paths relative to the working folder, so the bundle's bytes depend neither on where the engine is installed nor on the checkout's location.
   - **Considered:** (a) copy the library and the film's modules below the stage and bundle there (the earlier note); (b) the namespace plugin with `filmkit/` mapped to the library and `film/` to the film's `picture/film/`.
   - **Chosen because:** (b) writes no copy and embeds no working-folder path for the library; (a) puts the stage's path into each library module's comment.
   - **Applies to:** the plugin in `compose.mjs`; `film/palette.js` resolves to the film's `picture/film/palette.js`.
3. **The composition is the output of the film-wide node `compose-picture`, at `build/runtime/work/composition/film.js`, and every consumer computes it from that one place.**
   - **Rests on:** the engine's contract (the tracked tree holds sources; generated output belongs under `build/`); nodes bind their inputs and outputs by places (`graph/places.py`, `graph/bindings.py`, `graph/chain.py`); every consumer listed in Context names `rendering.COMPOSITION_SCRIPT` today.
   - **Considered:** (a) keep the place at `picture/film.js`, ignored by Git; (b) a film-wide node whose output is `build/runtime/work/composition/film.js`, with one function in `composition.py` that gives the place for the film root, and `rendering.py` — `COMPOSITION_SCRIPT`, `staged_members`, `template.text` — and each consumer naming that function's place.
   - **Chosen because:** (b) gives the composition an owning node and one computed place; (a) leaves a generated file in the film's tracked layout.
   - **The node:** `per=FILM` (the composition is the film's, both editions share it; each edition's timeline is inlined at staging), expected class light, no host tool. Its inputs are the film's `picture/film/**` and its `package.json` and `package-lock.json` (the pinned esbuild); the engine's library is engine source, and the run's record pins the engine it ran under as every run's does. Its output is `film.js`, keyed by the run's inputs like every node's output (`graph/places.py`), and `composition.place()` resolves it by the place rule for the composer's write and for every reader: the template, the stage's copy, the records' digests, the subsets, the anchors, the reviews and the packaging. A tool that opens the composition headlessly is named its resolved place in `FILMKIT_COMPOSITION`. A film with no `picture/film/playback.js` is refused naming the entry.
   - **Applies to:** `graph/chain.py`, `graph/bindings.py`, `picture/rendering.py`, `picture/template.py`, `picture/gates.py`, `picture/equivalence.py`, `picture/still_scan.py`, `picture/subsets.py`, `picture/anchor_reads.py`, `review/round.py`, `review/motion.py`, `review/citations.py`, `delivery/packaging.py`, `delivery/verification.py`, `api.py`.
4. **The recorded `composition_sha256` is the composed file's digest, under the same field names.**
   - **Rests on:** the stage record, the gates, the comparison, the reviews, the packaging and the verification bind the picture to the composition's SHA-256 today; the bundle is deterministic from the film's modules and the engine's pinned esbuild, so the digest still names the exact script that drew the picture.
   - **Considered:** (a) record a digest of the film's module tree; (b) the composed file's SHA-256 under `composition_sha256`, with the packaging's `composition_owner` naming the composed place.
   - **Chosen because:** (b) keeps every record's field and the verification's equality check; (a) gives no byte identity of the script that ran and changes every reader.
   - **Applies to:** `picture/gates.py`, `picture/equivalence.py`, `review/round.py`, `delivery/packaging.py`, `delivery/verification.py`.
5. **The node table loses its ways.**
   - **Rests on:** D1a's design decision 4: with one way per node the mechanism has no user and no test, and the next Change that adds a node removes it.
   - **Considered:** (a) leave the mechanism; (b) remove it.
   - **Chosen because:** (b) leaves `Node` with one `inputs` function; `Node.ways`, `default_way`, `Node.way`, `Node.inputs(way=…)` and the `way` key of a run's settings and record go, and `NodeRun` no longer branches on a node of several ways.
   - **Applies to:** `graph/nodes.py`, `graph/runs.py`, `graph/plan.py`, `graph/places.py`, `graph/build.py`, `graph/opens.py`, `graph/chain.py`, `picture/gates.py`.
6. **The library's first functions are those whose two copies agree in law; the film's values move into its palette.**
   - **Rests on:** `shared-functions-2026-12-19.md` and `diverged-laws-2026-12-19.md`: each function listed below has one law in both films; the laws that differ (links' end point and flow; symbols' second stroke and `ring`'s start; lists' levels; names' wrapping, terms and refused names; the glide and draw pacing) and the modules one film alone holds stay out of the library until D1c.
   - **The library's modules** under `src/filmkit/picture/library/`, imported as `filmkit/<path>`:

     | Module                 | Functions the library holds                                                                                              | The film's values it reads from `film/palette.js` |
     | ---------------------- | ------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------- |
     | `canvas.js`            | `ctx`, `layout`, `sceneFade`, `wordFade`, `measuring`, `setDrawing`                                                      | —                                                 |
     | `timeline.js`          | the module as both films hold it                                                                                         | —                                                 |
     | `scenes/registry.js`   | the module as both films hold it                                                                                         | —                                                 |
     | `timing/easing.js`     | `clamp`, `mix`, `ease`, `ramp`, `soon`, `standard`                                                                       | —                                                 |
     | `timing/stages.js`     | `STAGE_CUT`, `stageCuts`, `stageOut`, `stageIn`                                                                          | —                                                 |
     | `timing/pauses.js`     | `thoughtJoins`, `pauseHold`, `thoughtEnd`, `voiceTime`, `HOLD`                                                           | —                                                 |
     | `drawing/colour.js`    | `contrastOf`, `blend`                                                                                                    | `P`                                               |
     | `drawing/strokes.js`   | `font`, `labelSize`, `measure`, `text`, `stroke`, `fill`, `line`, `dashed`, `box`, `dot`, `lengthOf`, `along`, `typeset` | `P`, `LABEL`, `TYPE`, `FRAME_WIDTH`, `FACES`      |
     | `drawing/links.js`     | `rounded`, `along`                                                                                                       | —                                                 |
     | `framing/camera.js`    | `cameraOf`, `push`                                                                                                       | `CAMERA`                                          |
     | `framing/chapters.js`  | `opensChapter`, `opening`, `chapterCard`, `illustrative`, `runningHead`                                                  | `P`, `TYPE`, `HEAD_INK`, `FRAME_WIDTH`            |
     | `framing/measuring.js` | `measuringContext`                                                                                                       | `MEASURING_FONT`                                  |
     | `naming/lists.js`      | `named`, `listIn`, `speaking`                                                                                            | —                                                 |
     | `naming/names.js`      | `NAME_GAP`, `NOTE`, `TERM_STACK`, `hangOf`                                                                               | `LABEL`                                           |

     A film's copy of any other function stays the film's. The sample film's modules take the same modules where its laws agree.

     `film/palette.js` exports `P` (ground, row, line, ink, muted, evidence, authority, unknown),
     `LABEL`, `TYPE`, `FRAME_WIDTH`, `FACES` (`latin`, `latinBold`, `cjk`, `cjkBold`), `CAMERA`
     (`push`, `reveal`, `drift`), `HEAD_INK` and `MEASURING_FONT`. Each film's own laws arrive as
     arguments: `listIn(t, ats, i, until, listLevel)`, `speaking(t, ats, i, phraseEnd)` and
     `illustrative(alpha, pill)`. `font` sits in `strokes.js` so `chapters.js` chooses a face through
     the same palette faces.

   - **Chosen because:** one law per shared function is D-257; a function whose laws differ cannot enter the library without changing one film's frames, which is D1c's decision.
   - **Applies to:** `src/filmkit/picture/library/`, and each film's `picture/film/palette.js` (after the release, films session).
7. **The engine's test entry composes and resolves the film's modules as the build does.**
   - **Rests on:** `picture/testing.mjs` (design decision 16 of `build-a-film-by-its-verbs`; films' tests import it through `filmkit.api.TEST_ENTRY`): `openComposition` opens `picture/film.js` through `headless-composition.mjs`, and `openModules` imports the film's entry with plain relative imports. Node 26.15.1 on this host has `module.registerHooks` (synchronous resolve hook, stability 1.2).
   - **Considered:** (a) open the last composed bundle in `build/runtime/work/composition/`; (b) compose the film's current modules when `openComposition` is called and register the resolve hook in `openModules`.
   - **Chosen because:** (b): a film test sees the film's current modules, not a stale build output; `openComposition` runs `compose.mjs` on the film's modules and opens its output in memory; `openModules` maps `filmkit/` to the engine's library and `film/` to the film's `picture/film/` with `module.registerHooks`. The render path never uses the hook.
   - **Applies to:** `picture/testing.mjs`, `picture/headless-composition.mjs`, `picture/compose.mjs`.
8. **The sample film's picture becomes modules over the library.**
   - **Rests on:** the sample's `picture/film.js` (392 lines, hand-written, no `picture/film/` modules, no bundler); the tests that measure it.
   - **Chosen:** `examples/sample-film/picture/film/` holds `palette.js`, `playback.js` and its scenes' modules, importing the library's functions where its laws agree and keeping its own elsewhere; its hand-written `picture/film.js`, `film.css` stays where the engine reads the style; the tests that measure the sample follow the sample's changed picture.
   - **Applies to:** `examples/sample-film/picture/`, `tests/picture/`, `tests/narration/test_anchors.py`, `tests/graph/test_opens.py`, `tests/test_check.py`, `tests/test_api.py`.

## Risks / Trade-offs

- Every film's composition bytes change (`filmkit:<path>` comments, the engine's banner, esbuild's output), so every run key changes and no receipt of an earlier engine is reused. → An engine release changes keys anyway; the acceptance task compares drawn-frame digests on a copy of each production film.
- "No frame of either film changes" is a reading, not a measurement. → The acceptance task renders frame digests on a copy of each production film and records the comparison; a difference is answered before archive.
- A film importing a `filmkit/` module the library does not hold is refused at composition. → The refusal names the import and the library place; the film keeps its own copy of functions not yet in the library.
- `module.registerHooks` is stability 1.2 and tests only. → Only `openModules` uses it; `tests/picture/testing.test.mjs` loads a module importing both namespaces through it.
- esbuild's `postinstall` fetches the platform binary at install, so an offline install must hold it. → The engine installs esbuild as it installs `@napi-rs/canvas` today; `composition.py` requires the installed version to be the pinned 0.28.2, as `renderer.require_renderer` requires the canvas's.
- A film's tracked `picture/film.js` and `picture/bundle.mjs` stay in its tree until the film adopts the release; the engine no longer reads them. → The migration plan names the film's edits; the films session makes them after the release.
- A motion finding whose mark the library drew names the composition's line and the library module as `filmkit:<path>`, not the line of the library's module: the composition carries no source map. → The finding names the composed line and the module to read in; mapping composed lines to the library's own lines is the audits' later work.
- A film whose composition does not stand yet, as on a fresh clone, fails the check's `subsets` question with a line naming the composed place and `filmkit build compose-picture`; `anchor_reads` names it not asked.

## Migration Plan

The engine's release note states the break: the engine composes the composition from the film's `picture/film/` modules and its own library; a film adopting the release removes `picture/film.js`, `picture/bundle.mjs` and its `compose` script, moves its own values into `picture/film/palette.js`, imports the library as `filmkit/<path>` and `film/palette.js`, and deletes its copies of the functions the library holds. The films session edits both film repositories after the release. Rollback: one engine release; pinning the previous engine restores the earlier composition and keys.

## Open Questions

None.
