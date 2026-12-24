## Why

Decision 3 of the draft `faster-films-less-by-hand` was approved by the owner on 24 December 2026.
At `v0.51.0` a film's picture checks decode the rendered pictures frame by frame: `qualify-renderer`
draws the captioned stage a second time, encodes it and compares the two decodes; `compare-pictures`
decodes both pictures at sampled frames, scans every frame for one-frame faults and edge slivers, and
`repair-pictures` renders a faulted picture again. In the last whole build of the DDWG film (0.49.1,
20 December 2026) these took 3,898 of 7,017 s, 56 %. Since pictures are drawn on a native canvas,
the 35 distinct comparison records on this host all pass and no scan counts a fault frame.

## What Changes

- **Every draw states two digests of every frame**: one of the rows inside the caption band and one
  of the rows outside it, where the band is scaled from the composition's proof for the picture's
  height. A draw can run without an encoder, drawing and digesting only.
- **The composition's proof runs before any render**: `prove-captions` proves the compositions
  differ only by their caption paints, writes the record with the band, and each render's receipt
  names the band rows it drew with.
- **The renderer is qualified by frame digests**: `qualify-renderer` draws the captioned stage
  again without an encoder in another count of spans and requires the second draw's digests to
  equal the first's.
- **The two pictures are compared by their drawn digests**: `compare-pictures` requires the outside
  digests of both pictures to be equal at every frame, and refuses a frame inside the band that
  differs from both its neighbours while they are equal, in each picture. Nothing decodes a
  picture to compare it.
- **The encoder states every frame's luma PSNR**, held to the floor of 45 dB at every frame in
  place of the sampled frames.
- **Removed**: the decoded comparison and its tile and PSNR measures, the one-frame fault scan, the
  edge sliver measure, and `repair-pictures` with the module `filmkit.picture.repair`. A refusal
  names the command that draws the picture again.
- **Breaking:** a picture's render receipt and the renderer's report state digests in place of
  `drawn_sha256`; pictures rendered by an earlier engine are rendered again.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `caption-equivalence`: the proof runs before any render; the pictures are compared by their drawn
  digests; the fault scan, sliver measure and repair leave.
- `native-picture`: the per-frame digests inside and outside the band, the draw without an encoder,
  and the encoder's per-frame luma PSNR.
- `sample-film`: the sample's qualification requires the second draw's digests to equal the first's.
- `run-records`: the redo example is the convergence's selection, as the repair leaves.
- `review-rounds`: a round follows a picture rendered again.

## Impact

- `src/filmkit/picture/native-canvas.mjs`, `renderer.py`, `encoding.py`, `equivalence.py`,
  `qualification.py`, `rendering.py`, `composition.py`; `production.py`, `delivery/verification.py`,
  `graph/chain.py`, `graph/bindings.py`; removed: `picture/faults.py`, `picture/slivers.py`,
  `picture/repair.py`.
- `docs/verbs.md`, `CHANGELOG.md`, the tests of the picture's comparison and renderer, alignment and
  run records tests. No output byte of any delivered film changes: both pictures are drawn and
  encoded as before, with the pictures' same encoding options.
- Out of scope: the encoder's small-part error that does not move a frame's PSNR, which no known
  cause produces; the choice of layouts and declared scenes.
