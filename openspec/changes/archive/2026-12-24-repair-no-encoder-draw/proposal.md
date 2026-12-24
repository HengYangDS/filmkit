## Why

`judge-pictures-by-drawn-digests` (filmkit 0.52.0) let the renderer draw and digest a stage with no
encoder. That path calls `canvas.data()`, which copies the whole picture — 33 MB at UHD — on every
frame, in a loop with no `await`, so the collector never runs between copies. `ethos-film` lane
`work/20261224-adopt-filmkit-0-52-0` ran `filmkit build qualify-renderer:zh` (51,960 UHD frames, one
span, no encoder) on 24 December 2026 and the renderer was ended by SIGKILL after 163 s and again
after 170 s. A probe of the same stage under 0.52.0 held 10.3 GB at 300 frames (33 MB a frame);
yielding to the event loop after each frame held 569 MB at 300 frames. The encoded path awaits the
encoder's backpressure every frame, so it never showed the growth.

## What Changes

- `drawSpan` in `native-canvas.mjs` awaits `setImmediate` after each frame when drawing without an
  encoder, so the frame's pixel copy is collected while the draw runs.
- `tests/picture/native-canvas.test.mjs` draws 400 frames of the 1080p sample without an encoder in
  one span and refuses a run whose peak resident memory reaches 1.5 GB.
- The `native-picture` specification states that a draw without an encoder yields between frames.
- `CHANGELOG.md` records this Change under `[Unreleased]`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `native-picture`: a draw without an encoder yields between frames so that its pixel copies are
  reclaimed while it draws.

## Impact

`src/filmkit/picture/native-canvas.mjs`, `tests/picture/native-canvas.test.mjs`,
`openspec/specs/native-picture/spec.md`. No command, option, digest or picture byte changes. Ships
as 0.52.1.
