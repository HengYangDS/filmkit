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

- **The group is the unit; up to `SPANS` processes draw its shares.** The group is
  `KEYFRAME_SECONDS * FPS` frames, the encoder's keyframe grid. The groups a draw must draw are
  shared among up to `SPANS` processes at once, each group encoded to its own file, so a whole
  redraw still draws in `SPANS` processes. The engine owns the plan and the keys; the renderer
  draws the groups the plan marks.
- **The engine owns the key.** `filmkit.picture.renderer` computes each group's key from the
  engine version, the `released.json` digest and the render node's pins (the FFmpeg version among
  them), the renderer's build, the encoder's settings, the stage's fixed inputs, the frame count
  and the group's frames, and the timeline part (decision in the spec `incremental-build`). The
  uncaptioned picture is keyed by the timeline without captions, as its stage draws it. `native-canvas.mjs` receives the groups in order with their keys and
  the ones to draw, and writes each drawn group to the store by its key.
- **The store is a store of the render nodes.** The store stands below the edition's evidence
  folder at `renderer.STORE_FOLDER` as flat `<key>.mp4`, `<key>.digests` and `<key>.json` files,
  apart from any run's key folder; `chain.GROUP_NODES` names the two render nodes. After a whole
  build, `keep.trim_groups` reads the standing receipts these nodes' records state and removes
  every entry neither picture names; a picture with no standing record leaves the store whole.
- **The receipt is the picture's content.** `renderer.record_render` writes the receipt without
  times, without the command, and without any path of the checkout — no digests path, no output
  path, no loaded library path — so its SHA-256 stands in any checkout; the seam's run record
  already holds a node's times and command.
- **Whole draws are explicit.** `--plan` names the groups to draw and the store; a draw without
  the store (the second draw of `qualify-renderer`, a reproduction) marks every group to draw and
  names no store, so no stored group is compared with itself.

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
