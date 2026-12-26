## Why

The declared scene form places a scene's tree of marks with a placer. The trial engine holds two: one by Yoga and one by the constraint solver `@lume/kiwi`. Decision 6 of `faster-films-less-by-hand` says that after the trial the chosen placer stays in the library and the other goes. The owner chose the constraint solver on 26 December 2026 (D-269), and the film trial `declare-the-boundaries-chapter` passes its picture gates unaided under it on the same declaration. Yoga is now an unchosen path: a second npm package with a Wasm runtime compiled synchronously inside the composed script, a second placement implementation that every layout test must keep in agreement, and a default that is no longer the chosen placer.

## What Changes

- `src/filmkit/picture/library/layout/yoga.js` is deleted. `place.js` holds one placer, the constraint solver, and places with it when no placer is named; an unknown name is still refused.
- `src/filmkit/picture/library/layout/declared.js`: a declared scene places with the constraint solver when neither the scene nor the palette names a placer.
- `src/filmkit/picture/compose.mjs` and `src/filmkit/picture/testing.mjs`: the Yoga package's resolve and Wasm-loader hooks go; the constraint solver's resolve stays.
- `package.json` and `package-lock.json` drop `yoga-layout`; `src/filmkit/released.json` drops it from the npm record.
- Spec delta for `scene-layout`: the layout contract has one placer, the constraint solver, and its precision is the divisor's own; the margin slack stays 0.01 px.
- Tests: the layout tests place with the constraint solver alone; the library table drops `layout/yoga.js`; the released record's npm set drops `yoga-layout`; the composed film's declared-scene test names the constraint solver.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `scene-layout`: the layout contract holds one placer, the constraint solver, and places with it by default.

## Impact

- **Code:** `src/filmkit/picture/library/layout/place.js`, `declared.js`, `yoga.js` (deleted), `src/filmkit/picture/compose.mjs`, `testing.mjs`, `package.json`, `package-lock.json`, `src/filmkit/released.json`.
- **Tests:** `tests/picture/layout.test.mjs`, `tests/picture/test_library.py`, `tests/test_released.py`.
- **Text:** `CHANGELOG.md` under `[Unreleased]`.
- **Unchanged:** the layout contract's function, the default when no placer is named in behaviour (the constraint solver already agreed with Yoga within 0.01 px), `FILMKIT_PLACER`, every gate, and every film's own composition.
- **Packages:** a film's `package.json` may still list `yoga-layout`; the engine no longer reads it.
