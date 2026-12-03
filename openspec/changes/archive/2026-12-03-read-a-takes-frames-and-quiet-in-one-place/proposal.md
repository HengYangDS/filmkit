## Why

A take's sound is judged against heard quiet in 10 ms frames, and the engine reads a frame's or a window's level in eight places outside the soundtrack's own module, at `34817587`: `take_edges._heard_quiet`, through the private `_frame_dbfs` of `soundtrack/quiet.py` (`narration/take_edges.py:15`, `:122-136`); `take_edges.decay`'s frames and last 10 ms, framed by hand with a literal -55 (`:182-203`); `take_edges.opening`'s first 10 ms (`:272-274`); `take_edges.ending`'s frames (`:216-218`); `run_on.run_on_cut`, in its own loop (`narration/run_on.py:96-112`); the review's own `frame_levels` (`review/measurement.py:115-120`); and its `dbfs`, the level of the 5 ms and the 1 ms beside each run of digital zero (`:98-102`). The review writes the line and the frame by hand in two method texts, counts its frames at a literal 100 a second and restates the decay's lead (`review/endings.py:29-47`, `:57`; `review/measurement.py:58-59`, `:183-185`, `:388`). One fact has eight readers, each framing or reading it by hand and one through a private name, so a change of the line, the frame or the level's arithmetic must be made in each of them to hold. The engine's queue holds the case as row 6ai [S1], from the answers to the review of `refuse-a-take-with-a-sound-after-its-last-word` [S2].

## What Changes

The end state: one public reading of a window's level, of 10 ms frame levels and of their runs of heard quiet, in `soundtrack/quiet.py`, which every reader of the level of a window read alone or of whole 10 ms frames, as 20·log10 of the RMS of the channel mean plus 1e-12, or of heard quiet, reads, with each reader's answer on a seeded set of synthetic and real takes unchanged, and no film's output changed.

- **`frame_levels`, `level_dbfs` and `heard_quiet_frame_runs`.** `soundtrack/quiet.py` reads the levels of the whole 10 ms frames of a take or a soundtrack from a first sample to a last, the level of any window, and each run of frames at or under `HEARD_QUIET_DBFS`; each reader keeps its own least run.
- **The readers read them.** `phrase_ends` and `sound_after` in place of `_heard_quiet`, which is removed; `decay` for its speech median, its drop window and its last 10 ms; `opening` for its first 10 ms; `run_on_cut` for its frames; `heard_quiet_run` and `heard_before`; the review's audio structure, whose own `frame_levels` is removed; and its quiet edges, whose own `dbfs` is removed. `ending`, the review's method texts, its count of frames a second and its decay's lead read the frame's length, and the texts the line, from the soundtrack's constants.
- **The answers held.** On 2,000 synthetic takes and 400 real ones, seeded, each of eight readers gives through the new reading exactly the answer it gives at the base [S3], and so do the review's window levels and quiet edges [S7]; a test keeps that, and another that no module outside `soundtrack/quiet.py` imports a private name of it.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `narration-endings`: a frame's level and heard quiet are read through one public reading of the soundtrack's, with each reader's answer unchanged.

## Impact

- **Engine:** `soundtrack/quiet.py` (`frame_levels`, `level_dbfs`, `heard_quiet_frame_runs`; `heard_quiet_run`, `heard_before` and `clip_start` read them, and one private finder gives the runs of a mask); `narration/take_edges.py` (`_heard_quiet` removed; `phrase_ends`, `sound_after`, `decay`, `opening` and `ending` read the new reading or the frame's length); `narration/run_on.py` (`run_on_cut`); `review/measurement.py` (its `frame_levels` and `dbfs` removed; `audio_structure` and `quiet_edges` read the soundtrack's, its frames counted at `FRAMES_PER_SECOND` and its method text written from `FRAME_SECONDS`); `review/endings.py` (the method text and the decay's lead from the constants).
- **Tests:** `tests/soundtrack/test_quiet.py` (the new reading, a window past the samples' end, one reading and one run finder inside the module, and no private import of it elsewhere); `tests/narration/test_frame_readers.py`, new (each reader's answers on a seeded set, and an empty take's opening); `tests/review/test_measurement.py` (the review's count of frames, and its one copy of the soundtrack in double precision at a time); `tests/narration/test_take_edges.py` and `tests/narration/test_run_on.py`, run unchanged; `tests/soundtrack/test_pauses.py`, its one call of `quiet_edges`.
- **Documentation:** `CHANGELOG.md` under `Unreleased`, `Changed`.
- **Films** (design decision 2): no output byte, record or verdict of any film changes.
- **Release:** in 0.44.0, first of the drafts placed there (design decision 3); not breaking.

Owner: the engine's maintainer.

## Sources

Numbered as in the design.
