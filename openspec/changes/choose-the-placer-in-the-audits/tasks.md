# Tasks: choose the placer in the audits

## 1. The placer variable

- [ ] 1.1 `src/filmkit/picture/headless-composition.mjs`: the composition's window carries `__placer` from `FILMKIT_PLACER` when set, none otherwise. Done when `tests/picture/headless-composition.test.mjs` reads `window.__placer` from a composition opened with the variable and sees none without it.
- [ ] 1.2 `src/filmkit/picture/native-canvas.mjs`: `openPicture`'s window carries `__placer` from `FILMKIT_PLACER` when set. Done when `tests/picture/native-canvas.test.mjs` reads it from an opened stage.
- [ ] 1.3 `src/filmkit/picture/geometry-check.mjs`: the page carries `__placer` from `FILMKIT_PLACER` before its scripts load. Done when the geometry-check tests pass and the page's instrument is read with the variable set.

## 2. Record and acceptance

- [ ] 2.1 Spec delta for `scene-layout`; `CHANGELOG.md` under `[Unreleased]` records the variable.
- [ ] 2.2 `openspec validate choose-the-placer-in-the-audits --strict` and the Markdown check pass.
- [ ] 2.3 A full proof passes under one host ticket at the Change's head; its record is kept under `build/evidence/choose-the-placer-in-the-audits/`.
