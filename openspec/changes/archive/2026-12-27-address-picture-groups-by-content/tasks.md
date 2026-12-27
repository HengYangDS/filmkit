## 1. The group key and the timeline part

- [x] 1.1 The timeline part and the group key (`picture/renderer.py` or `picture/groups.py`): a pure function states a group's timeline part from the timeline, the group's frames, the fps, the film's `timeline_read` and `reading_lead`, and the key from it and the stage's fixed inputs, the renderer's build and the encoder's settings. `tests/picture/test_groups.py` covers: a film that declares nothing keys every group by the whole timeline; a caption's change moves only the groups whose windows hold it; a lead widens the window; a script or face change moves every key.
- [x] 1.2 The film's `reading_lead` and `timeline_read` in `[picture]` (`film_picture.Picture`): `timeline_read` is `window` or `whole` (default `whole`), `reading_lead` a number of seconds at least 0; any other value is refused in the field's name. The declaration tests cover the two reads, a negative lead and another read.

## 2. The store and the renderer

- [x] 2.1 `native-canvas.mjs` renders by groups: `render` takes a plan of the groups in frame order, each with its key and whether to draw it, and a store folder; a drawn group is encoded to the store by its key with its digests and report, every group's file is joined by stream copy in frame order, and the report states each group's key and that it was drawn or reused; `tests/picture/native-plan.test.mjs` covers a plan of groups, a draw with one group missing, and a reused group's digests equal to a whole draw's; `tests/picture/native-canvas.test.mjs` covers the whole draw.
- [x] 2.2 The engine plans the draw (`picture/renderer.py`, `picture/rendering.py`): each group's key is computed from the current stage and timeline, a stored group is reused only where its record and files stand as stated, the groups marked to draw are shared among up to `SPANS` processes at once, and the store stands below the edition's evidence folder as flat `<key>.mp4`, `<key>.digests` and `<key>.json` files. `tests/picture/test_groups.py`, `tests/picture/test_renderer.py` and `tests/picture/native-plan.test.mjs` cover the key, the reuse, the missing file, a changed caption, the runs, and a second render of one stage reusing every group.
- [x] 2.3 The render receipt holds no time and no absolute path and names each group's key and whether it was drawn or reused (`picture/renderer.py`, `picture/rendering.py`): its binding to the stage, the picture and the digests is unchanged, and `tests/picture/test_rendering.py` and `tests/picture/test_renderer.py` cover a receipt drawn twice with equal digests and group keys.

## 3. The checks and the cleanup

- [x] 3.1 `qualify-renderer`'s second draw draws every group without the store and stores nothing (`picture/qualification.py`); `tests/picture/test_qualification.py` covers it.
- [x] 3.2 The store is a store of the render nodes and a successful build trims it: `chain.GROUP_NODES` names the render nodes, the store stands apart from any key folder, and the cleanup removes entries that no standing receipt of the render nodes names across both pictures; `tests/graph/test_keep.py` covers the kept entries of both pictures and the removed entry.
- [x] 3.3 A drain of the disclosure: run the sample film's build twice through the sample tests; evidence of the reuse and the equal frame digests is kept under `build/evidence/address-picture-groups-by-content/` (`task-3.3-evidence.md`, `native-draw-tests.out`: the sample stage drawn whole and by plan, 22 Node tests pass, reused group digests equal).

## 4. Record and process

- [x] 4.1 `CHANGELOG.md` records this Change under `[Unreleased]`.
- [x] 4.2 `CONTRIBUTING.md` states that `ethos land --release` takes `--release-head <main head>`, and `openspec/config.yaml` states that a full proof of the archive head is a Workflow follow-up, not a task, and that the independent review runs before the proof.

## 5. Acceptance

- [x] 5.1 `openspec validate address-picture-groups-by-content --strict` passes, the Markdown check passes, and the picture tests and graph tests pass (graph 359, picture 494; `tests-graph.out`, `tests-picture.out`).

Workflow follow-up, not tasks: the independent review of the whole change; archive; one full proof of the archive head under one host ticket; landing; closeout; publication; the lane's retirement.
