## Why

Decision 7 of the draft `faster-films-less-by-hand` was approved by the owner on 27 December 2026
(「照这个设计做」). Today `render-picture` writes its picture in its node's key folder, whose key
names the whole stage's inputs: a change to one thought's words, one caption or one face draws
every frame of the edition again. And the render receipt holds its run's times and its command's
absolute paths, while a comparison record binds the receipt by SHA-256, so a re-draw to the same
bytes leaves the comparison stale (the whole-edition trial's finding 19). The encoder already
forces a keyframe at every 2-second group and the renderer joins spans by stream copy, so the
drawn frames can be addressed a group at a time by the content of their inputs.

## What Changes

- **Groups addressed by content**: a render keys each group of `KEYFRAME_SECONDS * FPS` frames by
  the digest of what its frames read — the composed script, the stage's fixed inputs, the
  renderer's build and the part of the timeline its window reads — and draws again only the groups
  whose key moved.
- **The timeline part and its declaration**: a film declares `reading_lead` and `timeline_read`
  (`window` or `whole`) in `[picture]`. Without `timeline_read = "window"`, a group is keyed by the
  whole timeline, as today's node key is.
- **The store**: drawn groups stand in a store below the edition's evidence folder; a successful
  build's cleanup keeps the entries its standing records name and removes the rest.
- **The receipt holds no time**: the render receipt becomes the picture's record, without times
  and without absolute paths; the run's times stay in the node's run record.
- **Whole draws for the checks**: `qualify-renderer`'s second draw draws every group without the
  store and stores nothing.

Out of scope: each film declaring its own lead and read (the film's Change), and drawing outside
the picture render nodes.

## Capabilities

### New Capabilities

- `incremental-build`: the group key, the timeline part and the film's declaration, the group
  store, the receipt without times, and what the checks draw whole.

### Modified Capabilities

- `native-picture`: the spans become runs of groups over the store, and the receipt names its
  groups and holds no time.

## Impact

`src/filmkit/picture/renderer.py`, `src/filmkit/picture/native-canvas.mjs`,
`src/filmkit/picture/native-plan.mjs`, `src/filmkit/picture/rendering.py`,
`src/filmkit/picture/qualification.py`, `src/filmkit/graph/chain.py`, `src/filmkit/graph/keep.py`,
`src/filmkit/film_picture.py`, `CHANGELOG.md`, and the picture tests. A picture drawn by this
engine keeps its frames; a film that declares nothing draws as it does today.
