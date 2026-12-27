## Context

Decision 7 of the draft `faster-films-less-by-hand` states the design this Change builds: see its
「The unit」, 「The key」, 「The timeline part」, 「The contract and the lead」, 「The store」,
「The receipt holds no time」, 「What the checks see」 and 「What it should save」. This file names
the owners of each fact and the boundaries; the draft holds the argument and its sources.

## Goals / Non-Goals

**Goals:**

- A render draws only the groups of frames whose inputs changed since a stored draw.
- A film drawn from stored groups equals the film drawn whole.
- The render receipt is a record another record may bind: it holds no time and no path.

**Non-Goals:**

- Declaring a film's `reading_lead` and `timeline_read` (each film's Change).
- Addressing narration, assembly, packaging or audits by content; narration already reuses its
  takes from its stores.

## Decisions

- **The group is the unit; a run is the work.** The group is `KEYFRAME_SECONDS * FPS` frames, the
  encoder's keyframe grid; a run is a maximal stretch of consecutive groups that must be drawn.
  The renderer draws each run in one process and one encoder, up to `SPANS` runs at once. The
  renderer plans the runs from the groups the engine says miss; the engine owns the keys.
- **The engine owns the key.** `filmkit.picture.renderer` computes each group's key from the
  engine version and `released.json` digest, the renderer pins, the encoder's settings, the stage's
  fixed inputs, the frame count and the group's frames, and the timeline part (decision in the
  spec `incremental-build`). `native-canvas.mjs` receives the groups in order with their keys and
  the ones to draw, and writes each drawn group to the store by its key.
- **The store is a store of the render nodes.** The store stands below the edition's evidence
  folder, as the narration's stores stand below it; the node table names it in `stores`, so the
  record check leaves it and the cleanup leaves it until the standing records no longer name it.
- **The receipt is the picture's content.** `renderer.record_render` writes the receipt without
  `started_at`, `elapsed_seconds`, `deadline_seconds` or the command paths; the seam's run record
  already holds a node's times.
- **Whole draws are explicit.** `--groups` names what to draw; a draw without the store (the
  second draw of `qualify-renderer`, a reproduction) names every group and no store, so no stored
  group is compared with itself.

## Risks / Trade-offs

- A film may declare `window` while one of its scenes reads another segment's words. → The
  declaration defaults to `whole`; a reproduction draws every group without the store and
  compares the joined picture's digests with the whole draw.
- The store holds one file set per group key. → A successful build removes what its standing
  records do not name.

## Migration Plan

A film that declares nothing draws as today, in runs of whole groups and with no reused group
until the stage's groups are stored. A film declares `reading_lead` and `timeline_read` in its own
Change. No collection, timeline or picture byte changes.
