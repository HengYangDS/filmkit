## Context

A take's sound is judged against heard quiet in 10 ms frames: a frame is heard as quiet when the RMS of its channel mean is at most -55 dBFS, the production's line before the program gain. The soundtrack owns that line and that frame (`soundtrack/quiet.py`). Row 6ai of the engine's queue asks for one public reading that every reader reads, with each reader's verdict on a seeded set unchanged and no film's output changed [S1]. It came from the answers to the review of `refuse-a-take-with-a-sound-after-its-last-word`, which made `_heard_quiet` the narration's one home for the phrase ends and the sound after the last word [S2].

### What the engine does at `34817587`

Every line below is read at `34817587`, the head of 0.43.0's lane, where each file cited here stands as at 0.42.0's `c0586333` [S6].

- **The line and the frame.** `HEARD_QUIET_DBFS = -55.0` and `FRAME_SECONDS = 0.01` (`soundtrack/quiet.py:26`, `:28`). `_mono` takes the channel mean of 16-bit samples scaled to [-1, 1) (`:48-51`); `_frame_dbfs` reads the RMS level of samples over their last axis (`:54-56`); `longest_run` gives a mask's first longest run (`:74-81`).
- **The soundtrack's readers.** `heard_quiet_run` frames a window from its first sample and gives its longest run of frames at or under the line (`quiet.py:103-115`), read by the pauses and joins (`soundtrack/pauses.py:277`, `quiet.py:232`, `:483`). `heard_before` reads the 10 ms before a stop (`:59-62`), read by the assembly, the pauses and the sound gate (`soundtrack/assembly.py:282`, `pauses.py:372`, `:459`, `soundtrack/gates.py:222`). `clip_start` reads one frame at a time inside the module (`:118-134`).
- **The narration's readers, in `narration/take_edges.py`.**
  - `_heard_quiet` frames a take from its first sample, reads each frame through the private `_frame_dbfs`, imported from the soundtrack (`:15`), and gives the runs of frames at or under the line that last at least a given time (`:122-136`); `phrase_ends` (`:139-166`) and `sound_after` (`:237-259`) read it.
  - `decay` frames the take again by hand, at a literal 0.01 s, for its speech median (`:182-185`), reads the level of its 20 ms drop window (`:187-188`) and of its last 10 ms (`:197-198`) by hand, and compares the last with a literal -55 (`:203`); `ending` (`:207-234`) and the review's delivered endings (`review/endings.py:136`) read it.
  - `opening` reads its first 10 ms by hand against `HEARD_QUIET_DBFS` (`:272-274`); the judgment reads it (`narration/judgment.py:440`).
  - `ending` frames its last 300 ms by hand, at a literal 0.01 s, for its end ratio, a ratio of linear RMS values (`:216-218`).
- **The run-on cut.** `run_on_cut` reads frames one at a time in its own loop, from the thought's aligned end to one aligner step past the next unit's start, and cuts after the first `CUT_QUIET_FRAMES` frames in a row at or under the line (`narration/run_on.py:96-112`, `:33`); the judgment reads it (`judgment.py:512`).
- **The review's soundtrack.** `review/measurement.py` holds its own `frame_levels` of a mono signal, framed by hand (`:115-120`), which `audio_structure` alone reads, against the review's own line, -50 dBFS (`QUIET_DBFS`, `:74`, `:401-402`); its `quiet_runs` gives the seconds of each run of those quiet frames between two times (`:181-185`). Its quiet edges read the level of the 5 ms and the 1 ms beside each run of digital zero, against -45 dBFS, through its own `dbfs`, the RMS level in dBFS of samples already reduced to their channel mean, -120 dBFS for none (`:98-102`, `:294-319`). The method text of the review's endings states -55 dBFS and 10 ms frames by hand (`review/endings.py:29-47`).
- **The review's frame, restated.** The review counts its frames at a literal 100 a second, in `quiet_runs` (`measurement.py:183`, `:185`) and in `chapter_profile`'s voiced levels (`:388`); its structure's method text writes 10 ms (`:58-59`); and its endings' `DECAY_LEAD_SECONDS`, the lead that `decay` judges before what it is given, is a literal 0.01 (`review/endings.py:53-57`). `syllable_nuclei`'s centiseconds count its own 10 ms hop (`:160`, `:381`).
- **Other measures of a level.** The narration's flow reads a recording's 10 ms frames as their power in decibels, `10·log10(power + 1e-12)` of the channel mean, against a line 24 dB below the recording's speech median (`narration/flow.py:100-135`); its channel mean of 16-bit samples is exact in single precision, so precision does not separate it. The take's final fall reads every 1 ms window at every sample phase of the take at once (`narration/take_edges.py:71-77`). The soundtrack's pauses read an edge's level as the RMS of every sample of every channel, against `SILENT_EDGE_DBFS` (`soundtrack/pauses.py:293-296`, `:374`). Each keeps its own reading (decision 1).

One fact, the level of a window read alone or of whole 10 ms frames, as 20·log10 of the RMS of the channel mean plus 1e-12, with heard quiet, is read in eight places outside `quiet.py`: `_heard_quiet`, through a private name; `decay`'s frames and its last 10 ms; `opening`'s first 10 ms; `ending`'s frames; `run_on_cut`; the review's `frame_levels`; and its `dbfs`. Its frame and its line are written by hand in the review: in two method texts, in its count of frames a second and in the decay's lead.

## Goals / Non-Goals

**Goals:**

- One public reading in `soundtrack/quiet.py` of a window's level, of a take's or a soundtrack's 10 ms frame levels and of their runs of heard quiet, which every reader of the level of a window read alone or of whole 10 ms frames from a first sample, as 20·log10 of the RMS of the channel mean plus 1e-12, or of heard quiet, reads, with the frame's length and the line read from the soundtrack's constants.
- Each reader's answer unchanged, shown on a seeded set of synthetic and real takes, so no film's output byte changes.

**Non-Goals:**

- The line, the frame and each reader's rule stay as they are: each reader keeps its own window, its own least run and, for the review, its own line.

## Decisions

### 1. The interface: `frame_levels`, `level_dbfs` and `heard_quiet_frame_runs`, in `soundtrack/quiet.py`

- **Rests on:** the soundtrack owns the line and the frame, and every reader takes the RMS in dBFS of the channel mean of 16-bit samples, of one window or of whole 10 ms frames from a first sample (Context).
- **Chosen:**
  - `frame_levels(audio, rate, first=0, last=None)`: the levels in dBFS of the whole 10 ms frames of `audio` from sample `first` to `last`, the end where `last` is None, each the RMS of its channel mean; none where the window holds no whole frame.
  - `level_dbfs(audio)`: the RMS level in dBFS of the channel mean of any samples, -120 dBFS where there are none.
  - `heard_quiet_frame_runs(levels)`: each run of frames at or under `HEARD_QUIET_DBFS`, as a range of frame indices, in order, named by its unit beside `heard_quiet_run`, which gives the longest run in samples. It takes no least run: each reader keeps its own, in its own unit, so the answers hold at every rate.
  - `_mono` and `_frame_dbfs` stay private, read by `level_dbfs` and `frame_levels` alone; `clip_start` reads each frame through `level_dbfs`. One private finder, `_runs`, gives the runs of a mask to `longest_run` and `heard_quiet_frame_runs`.
- **The readers on it:**
  - `phrase_ends` and `sound_after` read `heard_quiet_frame_runs(frame_levels(...))` and keep each run that lasts at least their least, in samples as today; `_heard_quiet` is removed.
  - `decay` reads its speech median from `frame_levels`, and its drop window and its last 10 ms through `level_dbfs`, with the 10 ms from `FRAME_SECONDS` and the line from `HEARD_QUIET_DBFS`; its 30 ms and 50 ms windows and its voicing stay its own.
  - `opening` reads its first 10 ms through `level_dbfs`; `heard_before` reads the 10 ms before its stop through it.
  - `run_on_cut` cuts after `CUT_QUIET_FRAMES` frames of the first run of at least that many that `heard_quiet_frame_runs` finds in its window; `heard_quiet_run` takes `longest_run` of `frame_levels` at or under the line.
  - `ending`'s end ratio reads its frame's length from `FRAME_SECONDS` and keeps its linear RMS frames: it is a ratio, which a reading through dBFS would move in its last bits, and it is compared with no line of heard quiet. A linear reading beneath `frame_levels` would join there; nothing else reads 10 ms frames linearly, so none is built.
  - `review/measurement.py`'s `frame_levels` is removed, and `audio_structure` reads `quiet.frame_levels` of the soundtrack's samples, before it takes the channel mean that it keeps for the pitch and the syllables, so that one copy of the soundtrack in double precision stands at a time. `quiet_runs` and `chapter_profile` count those frames at `FRAMES_PER_SECOND`, `round(1 / FRAME_SECONDS)`, and the structure's method text writes the frame from `FRAME_SECONDS` and its quiet line from `QUIET_DBFS`, giving the same text. Its line, -50 dBFS, and its `quiet_runs`, seconds of runs between two times, stay its own: another measure of the delivered soundtrack. No name of the soundtrack's reading is one of the review's.
  - The review's `dbfs` is removed too, and `quiet_edges` reads `quiet.level_dbfs` of the soundtrack's samples beside each run of digital zero; it takes the samples and the rate, and `audio_structure` keeps its channel mean for the pitch and the syllables. Its line, -45 dBFS, and its 5 ms and 1 ms windows stay its own.
  - The flow's frames, the final fall's grid and the pauses' edges keep their own readings (Context). The flow's level is its frames' power in decibels, judged against a line set by its speech median: read as 20·log10 of the RMS plus 1e-12, its levels would move, by 1.4e-6 dB at -55 dBFS and by 120 dB at digital zero, and its verdicts at its line with them. The final fall reads a grid of 1 ms windows at every sample phase at once, which `frame_levels`, fixed at whole 10 ms frames from one first sample, does not read, and which `level_dbfs` would read one window a call, a call for each window of each phase. The pauses' edge is the RMS of every channel's samples, which a reading of the channel mean would change for a recording of two channels.
  - The method text of the review's endings writes the frame's length and the line from `FRAME_SECONDS` and `HEARD_QUIET_DBFS`, giving the same text, and its `DECAY_LEAD_SECONDS` is `FRAME_SECONDS`. Its other numbers stay as written: some restate constants of the take's edges, as `FALL_MS`, and some rules that hold no named constant, as the decay's 0.6 and 15 dB; writing them from their sources is outside this Change.
- **Alternatives:**
  - (a) Make `_frame_dbfs` public and keep each reader's framing: it ends the private import and keeps six framings by hand.
  - (b) The reading in `narration/take_edges.py`, imported by the soundtrack: the soundtrack owns the line, and its pauses read it.
  - (c) `frame_levels` alone, `opening` and `decay` reading one whole frame: a take sounded only within its first 10 ms has no whole frame before its last sounded sample, and its decay's answer would change; `level_dbfs` reads any window as those readers read it today.
  - (d) A least run in the reading, in seconds or in frames: either unit changes one reader's answer at a rate where 10 ms is no whole number of samples, as at 22.05 kHz, where three frames of 220 samples are 660 samples and 0.03 s is 662.
- **Scope:** `soundtrack/quiet.py` (366 effective lines, about 375 after); `narration/take_edges.py` (180, about 172); `narration/run_on.py` (62, about 59); `review/measurement.py` (462, about 452); `review/endings.py` (136, about 140) [S5]; and the one call of `quiet_edges` in `tests/soundtrack/test_pauses.py` (485 by the same counter at `34817587`).

### 2. Each answer unchanged

- **Rests on the code:** each reader on the new reading performs the same NumPy operations, in the same order, on the same values as at the base: a mono take's channel mean is its samples scaled by 1/32768 in both, each RMS and its dBFS are `_frame_dbfs`'s operations, and each window, run and least keeps its bounds. Two places differ in form only: `run_on_cut` reads each frame from a slice where `frame_levels` reduces whole frames along an axis, and the review takes the channel mean of the whole soundtrack before it frames or cuts a window, where the soundtrack's reading frames or cuts first; each sums the same values in the same pairwise order.
- **Checked on a seeded set:** 2,000 synthetic takes (seeds 20261203 and 20261205, 1,000 each: runs of voice and of near quiet around the line, 1 to 12 s, at 22.05, 24, 44.1 and 48 kHz, some ending in digital silence, 57 sounded only within their first 10 ms) and 400 real thought recordings of the fused film's copies on 0.41.0 (seed 20261204 for the questions asked of each; the 400 drawn with `random.Random(20261203)` from the 6,737 of both copies, which a script draws again identically [S4]). Each take was asked of `phrase_ends`, `sound_after`, `run_on_cut`, `decay`, `opening`, `heard_quiet_run`, `heard_before` and the review's frame levels of two channels: 0 differences in 19,200 comparisons, the review's levels compared by their bytes; `run_on_cut` found a cut in 380, 410 and 197 of them [S3].
- **The grid:** a seeded grid of 300,000 frames at 24, 44.1 and 48 kHz, levels from -75 to -35 dBFS (seed 20261203), read both ways: 0 frames whose two levels differ in any bit, 742 of them within 0.05 dB of the line [S3].
- **The review's window levels and quiet edges**, which joined the reading after [S3], rest on the build's answers probe, which hashes each reader's answers, those two and the review's frame levels among them, on the same seeds and takes at the base and at the Change's head, and finds every digest equal [S7].
- **Two answers that change, on no take a film records:** an empty take's opening reads -120 dBFS and opens quiet, where at the base its level is not a number and it does not; and a window that runs past the samples' end is read on the samples that stand, where at the base `heard_quiet_run` raises. Every take a film records holds speech, and no caller asks past the samples' end, so no film's output changes; a case holds each answer.

### 3. Place in the lane, and the files it shares

- **Order:** first of the drafts placed in 0.44.0, before row 6y (`state-each-refusal-in-the-plan`), `stop-the-rounds-of-a-thought-refused-alike` and `keep-a-heard-take-when-its-segment-is-narrated-anew`: it shares no file with them but `CHANGELOG.md`, and moves no line they cite.
- **Shared files:** `CHANGELOG.md` alone. It touches no file of 0.43.0's two Changes, `carry-each-take-a-pronunciation-edit-leaves` and `carry-each-reading-to-the-voice`, nor of the steps that answer the readings Change's review (`narration/hearings.py`, `narration/voice_readings.py`, `review/listening_plan.py`, `delivery/folder.py`).
- **Readers of the changed names:** `_heard_quiet` by `phrase_ends` and `sound_after`; `heard_before` by the four soundtrack sites of Context and `tests/soundtrack/test_quiet.py:248-256`; the review's `frame_levels` by `audio_structure` alone, its `dbfs` by `quiet_edges` alone, and `quiet_edges` by `audio_structure` and `tests/soundtrack/test_pauses.py:332`; `run_on_cut` by `judgment.py:512` and its tests; `decay` by `ending` and `review/endings.py:136`; `opening` by `judgment.py:440`; `heard_quiet_run` by `pauses.py:277` and `quiet.py:232`, `:483`. Every signature stays, but the review's `frame_levels` and `dbfs`, which are removed, and its `quiet_edges`, which takes the samples and the rate alone.

### 4. Tests, the probe, and the slice

- **Red, then green:** a structural case that no module of `src/filmkit` outside `soundtrack/quiet.py` imports a name of it that begins with `_`, which fails at the base on `take_edges.py:15`; cases of `frame_levels` (whole frames only, from `first` to `last`, none where no whole frame stands, a stereo take's channel mean), of `level_dbfs` (a window shorter than a frame read whole, -120 dBFS for none) and of `heard_quiet_frame_runs` (every run, a short one and one at the end of the levels included).
- **The frame count, one double copy, one reading, two answers:** cases that the review counts the soundtrack's frames by `FRAME_SECONDS`, that its audio structure holds one copy of the soundtrack in double precision at a time, that the channel mean and its level are read by the two public readings alone and the runs of a mask by one finder, and that an empty take and a window past the samples' end are answered as decision 2 states.
- **The answers kept:** a seeded case that asks each of the eight readers of decision 2, with `ending` and the review's quiet edges and window levels, of a set of synthetic takes drawn with a recorded seed and compares each answer with a digest recorded from the base, written and recorded before the change, so it passes at the base and after.
- **The probe:** decision 2's probe and grid, run again at the base (task 1.3) and at the Change's head (task 4.1).
- **Slice (est.):** one, about 30 lines of source added and 40 removed, and 100 of tests.
- **Review:** one independent review of the whole Change, by a reader that has not seen it. The heavy check is the lane's one landing check after its last Change.

## Risks / Trade-offs

- **A level at the line.** A frame within a rounding of -55 dBFS could change its verdict if its level moved in the last bit; the grid found none of 300,000 that moved, and the readers keep the same arithmetic.
- **The seeded set is a sample.** The 400 real takes are a draw of 6,737 and the synthetic takes are drawn; the structural case and the digest case hold the rule for every later change.

## Migration Plan

Nothing for a film to do: every output stays byte for byte as it is.

## Open Questions

None.

## Sources

Each source that task 1.2 copies stands in `build/evidence/read-a-takes-frames-and-quiet-in-one-place/` of the lane, whole, listed with its SHA-256 in that folder's `SHA256SUMS`; a path below names its copy there. Each probe ran through the maintainer's light-slot wrapper, one at a time, reading only.

- **[S1]** Rows 6ad, 6ae and 6ai of the engine's queue as they stood on 3 December 2026: `queue-rows-6ae-6ad-6ai.md`.
- **[S2]** The answers to the review of `refuse-a-take-with-a-sound-after-its-last-word`, 2 December 2026: `handback.md`; and that Change's design, archived at `openspec/changes/archive/2026-12-02-refuse-a-take-with-a-sound-after-its-last-word/design.md:41`.
- **[S3]** The probes of 3 December 2026: `frames_probe.py` on the engine at `34817587`, `frames-probe-20261203.out`, `frames-probe-20261205.out`, `frames-probe-real-20261204.out`; the grid, which reads NumPy alone, `levels_probe.py`, `levels-probe-20261203.out`.
- **[S4]** The real takes asked: `real-takes.txt`, drawn by `draw_real_takes.py`.
- **[S5]** The effective lines at `34817587` by ETHOS `0.2.0-beta.12`'s counter: `count.py`, `effective-lines-34817587.out`.
- **[S6]** The engine at `34817587`, read on 3 December 2026, with its main specifications.
- **[S7]** The build's answers probe of 3 December 2026, `answers_probe.py`, run on the engine at `34817587` and at the Change's head on the seeds of [S3]: `base/answers-*.out`, `head/answers-*.out`.
