## Why

The DDWG film's trial declares chapter `boundaries` once and places it with either of the engine's two
placers, Yoga and the constraint solver, on the same declaration and drawing (the film Change
`declare-the-boundaries-chapter`). Its `picture/film/declared/placer.js` reads `window.__placer` when the page
sets it and otherwise returns `"yoga"`. The engine's audits and renderer build the composition's window with
only `FILM`, so every gate and every drawn frame runs under Yoga, and the film cannot run its own picture
gates under the other placer without editing them.

## What Changes

- `src/filmkit/picture/headless-composition.mjs`, `src/filmkit/picture/native-canvas.mjs` and
  `src/filmkit/picture/geometry-check.mjs`: when `FILMKIT_PLACER` names a placer, the composition's window
  carries it as `__placer`; unset or empty leaves the window as it is. The frame, motion, detail and mass
  audits, the renderer and the geometry check then run the same composition under the named placer.
- Spec delta: `scene-layout` states that the audits and the renderer take the placer from `FILMKIT_PLACER`.
- Tests: the headless composition's window carries `__placer` from the variable and none without it; the
  native canvas's window does the same.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `scene-layout`: the audits and the renderer take the placer from `FILMKIT_PLACER`, so one declaration is
  audited and drawn under either placer.

## Impact

- **Code:** `src/filmkit/picture/headless-composition.mjs`, `src/filmkit/picture/native-canvas.mjs`,
  `src/filmkit/picture/geometry-check.mjs`.
- **Tests:** `tests/picture/headless-composition.test.mjs`, `tests/picture/native-canvas.test.mjs`.
- **Text:** `CHANGELOG.md` under `[Unreleased]`.
- **Unchanged:** every gate's judgement, the composition's source, and a run without the variable (Yoga).
