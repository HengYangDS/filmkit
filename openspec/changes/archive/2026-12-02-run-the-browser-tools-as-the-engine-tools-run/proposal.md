## Why

Since 0.34.0 a command's exit status tells a refusal from a failure to finish: 1 where the film or a gate said no, 2 where the command could not finish, and a node's failure never counts as its refusal (design decision 19 of `build-a-film-by-its-verbs`) [S1]. The engine's tools of `tools.TOOLS` follow it; two programs that drive pictures and pages do not yet. The renderer ends every error of its own with 1, and a render reads a crash, an end by a signal and its deadline as a refusal; the delivery's players' check reads a browser that does not launch, a read past its deadline and a browser that ends during the read as failed pages. The engine's specification and 0.34.0's Changelog name both as not yet held to the rule [S2].

The browser that three nodes drive, `check-picture`, `geometry-check` and `player-check-cover`, is stated by no record, so another browser build leaves their verdicts fresh and none of them may declare that its refusal stands until what it reads changes. Design decision 3 of `build-a-film-by-its-verbs` reopens that question once the browser build is a pin of the nodes that drive it, as the encoders are [S1]. Queue row 8b carries both tasks, which the old draft of `key-outputs-by-their-inputs` held as its tasks 8.1 and 8.2 [S3].

## What Changes

- **The renderer starts and ends as the tools do.** It starts after `unfinished.mjs`, from the one statement of how an engine Node process starts, and so do its span processes. It refuses with 1 only what it refuses in its own words: a stage that breaks its contract, a composition that fails as it draws, named with its time, and a spans' folder that holds what no render wrote. Every other error ends it with 2, an encoder's failure among them. The mass audit, which opens a stage with the renderer's own function, refuses those stages alike.
- **A render reads its renderer's end as the tools' run reads a tool's.** After its receipt is written, a renderer past its deadline, ended by a signal or ended with a status other than 0 or 1 is a failure to finish: the node's outcome `error`, and status 2 for `filmkit build`, `filmkit preview` and `python -m filmkit.picture.repair`. A renderer's 1, a changed page and a report without drawn frames stay refusals.
- **The players' check fails where it could not finish.** It writes its receipt as now, which states whether the check finished, and ends with 2 where its browser did not launch, its read met its deadline or its browser ended during the read; a page that fails its read stays its finding, 1. `filmkit deliver` and `filmkit review prepare` then exit 2 and deliver nothing.
- **A node that drives the browser pins the build it drives.** Its run record states the browser beside the encoders: the product and version where the executable's bytes are the build the engine pins, else the executable's SHA-256. Another build, the one `FILM_CHROMIUM_PATH` names among them, makes the three nodes stale and names both builds.
- **No browser node declares `judges`.** `check-picture` and `player-check-cover` read pixels drawn with the host's text stack, and `geometry-check` reads text measures that the browser takes from the host's font back end; no record states either. Whether the host's operating system becomes a pin, which would let them declare it, is the design's open question.
- **Tests first** for each slice, failing on the base and passing after.
- **Breaking:** these outcomes change from what the engine at `792be194` gives:
  - `filmkit build` records a render node (`render-picture`, `render-picture-uncaptioned` in its native way, `render-draft`, `qualify-renderer`) as `error` and exits 2, where it records `refuse` and exits 1, when its renderer passes its deadline, a signal ends it, it exits with a status other than 0 or 1, or it meets an error that is no refusal of its own: an encoder that fails or takes fewer frames than its span, a join that fails, spans that ran two canvases, a count of frames that differs, a report it cannot write, a span that a signal ends. `filmkit preview` and `python -m filmkit.picture.repair` exit 2 on such a render, where they exit 1.
  - `filmkit deliver` and `filmkit review prepare` exit 2, where they refuse with 1, when the players' check's browser does not launch, its read meets its deadline or its browser ends during the read.
  - `check-picture` refuses with 1 a stage that holds a font no face of its record registers, and a stage whose face the font metrics read but the canvas does not register, where its mass audit ends with 2 and the node is recorded `error`.
  - Another browser build makes `check-picture`, `geometry-check` and `player-check-cover` stale, where they stay fresh: `filmkit plan` names both builds, and `filmkit build` runs the three again. `check-picture`'s gate record names each report in its run's key folder, so its new key changes the record that `render-picture` reads, and `render-picture-uncaptioned` in its native way: both renders and every node after them run again, a film with no draws included. `filmkit verify`, `filmkit deliver`, `filmkit review prepare` and `filmkit release`, which each ask the same check that every node is fresh, refuse until all of them have run. So a film keeps one browser build from its build through its release, or overrides none: `FILM_CHROMIUM_PATH` set at any one step that checks freshness (`filmkit verify`, `filmkit deliver`, `filmkit review prepare`, `filmkit release`, `filmkit verify --release`) makes that step refuse.

No film's output bytes change. A film's run records of the three browser nodes gain one pin; the players' check's receipt gains one field.

Out of scope: the host's operating system as a pin of the nodes that read text through it; the picture gate's refusal of an input that changed while it ran; the delivery's players' check as a node of the table.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `film-engine`: the renderer and the players' check held to the exit rule, with the scenarios that show it.
- `native-picture`: a stage the renderer refuses and a draw that the composition fails are refusals; an encoder that fails is a failure to finish.
- `run-records`: a node that drives the browser binds its build.

## Impact

- **Engine:** `child_processes.py`, `tools.py`, `picture/renderer.py`, `picture/rendering.py`, `picture/native-canvas.mjs`, `picture/mass-audit.mjs`, `picture/repair.py`, `delivery/player-check.mjs` (slice 1); `graph/runs.py`, `graph/chain.py` (slice 2). Sizes by slice in the design's decision 9.
- **Tests:** `tests/test_tools.py`, `tests/picture/test_renderer.py`, `tests/picture/test_rendering.py`, `tests/picture/test_draft.py`, `tests/picture/native-canvas.test.mjs`, `tests/picture/mass-audit.test.mjs`, `tests/picture/test_native_render.py`, `tests/picture/test_renderer_end.py`, `tests/picture/test_repair.py`, `tests/delivery/player-receipt.test.mjs`, `tests/delivery/test_folder.py` (slice 1); `tests/graph/test_run_records.py` (slice 2).
- **Films:** no output byte; one more pin in the run records of `check-picture`, `geometry-check` and `player-check-cover`, which every engine release runs again in any case; the outcomes the **Breaking:** statement names.
- **Documentation:** `CHANGELOG.md`, its entry marked **Breaking:**.
- **Release:** filmkit 0.42.0, beside `key-outputs-by-their-inputs`; where the two meet, the design's decision 8.

Owner of the Change: the engine's maintainer.

## Sources

Numbered as in the design.
