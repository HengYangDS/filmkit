# Tasks: keep the constraint solver

## 1. One placer

- [x] 1.1 `src/filmkit/picture/library/layout/yoga.js` is deleted; `place.js` imports only `kiwiPlace`, `placers` holds `kiwi` alone, and the default placer is `"kiwi"`. Done when `tests/picture/test_library.py` and `tests/picture/layout.test.mjs` pass without Yoga.
- [x] 1.2 `src/filmkit/picture/library/layout/declared.js` falls back to `"kiwi"` when neither the scene nor the palette names a placer. Done when a declared scene without a placer is placed by the constraint solver.
- [x] 1.3 `src/filmkit/picture/compose.mjs` and `src/filmkit/picture/testing.mjs` drop the Yoga resolve and Wasm-loader hooks. Done when a composed film's declared scene runs and the layout tests pass.

## 2. Packages and record

- [x] 2.1 `package.json` and `package-lock.json` drop `yoga-layout`; `src/filmkit/released.json` drops it from the npm record. Done when `tests/test_released.py` names the npm set without it.
- [x] 2.2 `tests/picture/layout.test.mjs` places with the constraint solver only; the composed-film test names it. Done when `npm test` passes.

## 3. Record and acceptance

- [x] 3.1 Spec delta for `scene-layout`; `CHANGELOG.md` under `[Unreleased]` records the removal.
- [x] 3.2 `openspec validate keep-the-constraint-solver --strict` and the Markdown check pass.
- [x] 3.3 A full proof passes under one host ticket at the Change's head; its record is kept under `build/evidence/keep-the-constraint-solver/`.
