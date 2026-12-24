## Context

`drawSpan` draws each frame and writes the frame's digest. With an encoder it writes the frame's
pixels to FFmpeg's stdin and awaits `drain` whenever the pipe is full, which for a whole picture is
every frame; the await yields to the event loop, and the copy is collected. With no encoder, the
loop draws 51,960 frames synchronously, and each `canvas.data()` copy stays live until the loop
ends. Measured on 24 December 2026 on the `ethos-film` UHD captioned stage: 300 frames, 10.3 GB
peak; with `setImmediate` after each frame, 569 MB.

## Goals / Non-Goals

**Goals:** a draw without an encoder finishes within the memory the rest of the engine uses, and
states the same digests.

**Non-Goals:** removing the copy `canvas.data()` makes, or changing the encoded path.

## Decisions

**Yield after each frame.** `await new Promise((resolve) => setImmediate(resolve))` at the end of
the no-encoder loop. A timer or `setImmediate` per frame costs microseconds against a frame's
drawing time (about 7 ms at 1080p, about 29 ms at UHD). Measured after the change: 400 frames of
the 1080p sample peak under 1.5 GB, asserted by a test.

## Risks / Trade-offs

A test that measures peak resident memory could vary with V8's collector schedule; the margin
between 569 MB and 9.8 GB keeps the 1.5 GB line clear of that.
