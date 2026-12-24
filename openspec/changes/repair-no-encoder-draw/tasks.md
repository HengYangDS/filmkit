## 1. The draw without an encoder yields

- [x] 1.1 Red: the same 300-frame probe under 0.52.0 held 10.3 GB; a draw of 400 frames of the sample with no encoder and the fix removed holds 3.3 GB of copies.
- [x] 1.2 `drawSpan` awaits `setImmediate` after each frame where the encoder is null; `tests/picture/native-canvas.test.mjs` draws 400 frames of the sample without an encoder in one span and passes with peak RSS under 1.5 GB.
- [x] 1.3 The `native-picture` delta adds the scenario of yielding between frames, and `CHANGELOG.md` records this Change under `[Unreleased]`.

## 2. Acceptance

- [ ] 2.1 `openspec validate repair-no-encoder-draw --strict` passes and the Markdown and Python checks pass.
- [ ] 2.2 A full proof passes under one host ticket at the Change's head; its record is kept under `build/evidence/repair-no-encoder-draw/`.
