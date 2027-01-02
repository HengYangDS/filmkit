---
subject: filmkit:film-tests
role: reference
state: canonical
relations:
  projects:
    - ../openspec/specs/film-engine/spec.md
    - ../openspec/specs/sample-film/spec.md
---

# A film's tests and the sample film

A film's tests import only `filmkit.api` and one Node module, `filmkit.api.TEST_ENTRY` (`filmkit/picture/testing.mjs`), which opens the composition and the film's own modules headlessly and exports the picture test kit a film's tests share: `derivedTimeline`, `openComposition`, `openModules`, `openEdition`, `registerFilmHooks`, `scenesThatPaint`, `emptySpeech`, `LIBRARY` and `PLAYBACK`. `filmkit.api` exports the film's declaration and editions, the derived timeline and anchors, the typesetter, the composition path, the release record and its changed sources, the listening plan and `TEST_ENTRY`.

## The sample film

`examples/sample-film` is a film of two editions whose text is written for the engine's tests. Its tasks run the verbs in its folder: `mise run sample:supply`, `sample:supply-for-checks`, `sample:compose-for-checks`, `sample:check`, `sample:narrate`, `sample:build` and `sample:verify`. `sample:supply-for-checks` places the sample's pinned source, the pinned CMUdict and the voice's pinned tokenizer, and `sample:compose-for-checks` composes the sample's picture into `build/runtime/work/composition/film.js`; the bootstrap runs both once its dependency check passes, so every bootstrapped checkout and every hosted run holds the three and the composed picture before its full proof, whose gate `sample-sources` runs `filmkit check --read-only` in the sample and whose Python suite reads the CMUdict and the tokenizer.
