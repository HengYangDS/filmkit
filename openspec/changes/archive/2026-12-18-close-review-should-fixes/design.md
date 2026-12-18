## Context

The review of 17 December 2026 (`build/evidence/retrospectives/2026-12-17-project.md` in the films
session) confirmed nineteen Should-fix findings in the engine by reading the lines they name. Each
is a small defect on a case no delivered film has produced: a wrong value at a limit, a shared
work file or folder two runs can both use, a failure that leaves as a library error instead of the
engine's own, or a read that ignores part of what a file holds. This change fixes each at the line
it names, with a test that fails without the fix.

## Goals / Non-Goals

- Each finding is fixed at its one semantic owner, with the smallest change that meets it.
- A shared rule — the delivered-film duration criterion — has one function both checks call.
- No delivered film's bytes change, and no command, option or configuration value is added.

**Non-Goals:** the ten Nice-to-have findings and the audit plan's other tracks (`repository.hold`'s
stale-holder race, the delivery and release folder holders, the JS audit tools) are not taken
here. No new abstraction is introduced beyond the one shared duration predicate.

## Decisions

### 1. A ceiling-limited gain never lowers a thought

`level._toleranced_gain` caps a raised gain so the peak stays under `PEAK_CEILING_DBFS`. When the
peak is above the ceiling, the cap is negative and `min(gain, cap)` turns a positive gain into a
downward one — a quiet thought is pushed down up to the 1 dB tolerance the cap allows. The gain
becomes `max(0.0, min(gain, cap))`: a peak over the ceiling leaves the gain at zero, neither
raising nor lowering. Alternative: skip the cap when the cap is negative; rejected because the
clamp says the same in one call. Risk: a peak already over the ceiling stays over it; that is the
master's own level, and lowering it was never what the tolerance asked for.

### 2. A decode reads its own bytes

`assembly.decode_recordings` passes the fixed `work/<segment>-source.wav` as the file FFmpeg
writes and reads back, so two processes decoding the same segment overwrite and read each other's
bytes. Each decode now writes its process's partial file beside the final one
(`repository.partial_beside`), reads that file, then replaces the final name with it. The work
folder keeps only `<segment>-source.wav` files, as the dry-run test asserts. FFmpeg is told the
output format (`-f wav`) because a `.partial` suffix names no muxer.

### 3. A failed model or browser download is a refusal in one line

`supply_models` calls `snapshot_download` unguarded and `supply_browser` calls `repository.run`
unguarded, so a network failure or a failed installer leaves as `OSError` or `CalledProcessError`
with a traceback, where `supply_tokenizer` and `supply_pinned` refuse in one `SupplyError` naming
the address and the folder. Both join them: `supply_models` catches `OSError`;
`supply_browser` catches `OSError`, `CalledProcessError` and `TimeoutExpired`, using
`repository.last_line` for the command's last line.

### 4. A rerun into a refused key starts with empty key folders

`runs.key_folders` empties a key's folders only where a replaced record of that key stands
(`records.replaced(...).is_file()`). A record of the same key whose outcome is not `pass` leaves
the key's folders with the partial output of that failed run, and the rerun writes over it
without starting empty. `key_folders` now receives the standing record (`NodeRun.before`) and
counts a same-key record whose outcome is not `pass` as a rerun too.

### 5. A cleanup names a round file it cannot read

`keep.named_by_rounds` and `build`'s cleanup call catch `(OSError, ValueError, KeyError)`; a
round's outputs or binding of a wrong JSON type raises `TypeError` (iterating `null`, indexing a
list) or `AttributeError` (calling `.get` on a non-object), which escaped as a traceback instead
of the one line the same code prints for other unreadable round files. `TypeError` joins the
except tuple in both places, as `ValueError` already does. Tests: `tests/graph/test_build.py`.

### 6. Delivered-film duration has one criterion

`packaging.check_delivered_film` demands exact equality of container, sound and runtime;
`verification.verify_media` allows `media.DURATION_TOLERANCE`. A film within the tolerance passes
verification and fails packaging. One predicate, `media.durations_hold(info, runtime)`, requires
the container and every sound stream to last the runtime within `DURATION_TOLERANCE`; packaging
and verification both call it, and verification's local tolerance comparison goes.

### 7. A caption line holds a spoken unit

`full_width_punctuation.phrases` can yield a clause with only closing marks (no spoken unit), and
`timing._segment_cues` then indexes `times` at a zero-length line. Two owners, two guards: the
phrasing keeps a closing-mark-only clause with the clause before it, the sentence it closes; and
`phrasing.segment_caption_phrases`, the one check every phrasing and authored cue list passes
through, refuses any line with no spoken unit in `CaptionError`, so a zero-length line can reach
timing from no path.

### 8. A trace time rounded to hundredths matches its frame

`frame-audit.mjs` prints each trace time as `t.toFixed(2)`; Python asks `nearest_frame` for a
frame-grid time `round(a + k * step, 3)`. Nearest-frame matching accepts a sample within
`step / 2`, and the hundredths rounding adds up to 0.005 s on top; a sample at the edge is
dropped and the run is read as unnamed. The tolerance becomes `step / 2 + 0.005 + 1e-9`, the 0.005
named as the trace's rounding half-width. Alternative: emit more decimals from JS; rejected
because existing trace files keep their format.

### 9. The heard hierarchy weighs both thoughts

`heard_hierarchy` compares each boundary with the following thought's longest inner quiet only;
`boundary_ratios` uses the longer of either side. The hierarchy uses the same `beside = max(...)`
so both measures count the same boundaries worse.

### 10. A derived pair rechecks its bindings

`compare_derived` takes `equivalence.current_bindings(edition)` before the composition report and
does not recheck it after, where the decoding comparison's guard does. The three-line recheck
after `composition_report` raises `PictureError` when the picture, composition or timeline changed
mid-comparison.

### 11. Syllable nuclei read in chunks

`syllable_nuclei` builds every 40 ms Hann window of the soundtrack at once twice over (the frames
view times the window), about 2.5 GB on a feature film. It now computes the levels 2048 rows at a
time from one `np.hanning(size)` window, as `pitch_track` does, and reads each nucleus's frame
directly from `mono` for its autocorrelation. The result is unchanged. `tests/review/test_measurement.py`
keeps a peak-memory regression.

### 12. A preview holds its stretch folder

`preview` removes the fixed `work/preview/<code>-<start>-<end>` folder at the start, so a second
preview of the same stretch deletes the first's files. It now takes `repository.hold(folder)` for
the run: a second preview exits with `PictureError` naming the holding process, and the holder is
removed in a `finally`. The folder path stays fixed, so existing tests and their assertions stand.
Alternative: a unique folder per run; rejected because the folder's fixed place is what callers
and tests read.

### 13. A take is read channel-aware

`judgment.measured` and `run_on_judged` read a WAV as mono whatever `getnchannels()` says, so a
stereo take is read as interleaved samples at double length. The assembly's `_abrupt_thoughts`
and the review's `endings.thought_endings` read a take's ending the same way. All four read
through one helper, `soundtrack.support.mono_frames`, that reshapes by channel and averages the
channels to the nearest int16 sample, the form `take_edges` reads. The average is rounded to the
nearest sample: truncating it shifts a take's quiet ending by half a sample. Tests:
`tests/narration/test_judgment.py`, `tests/soundtrack/test_assembly.py`.

### 14. A missing cast reference is a cast refusal

`jobs.check_cast` hashes the reference with `repository.sha`, whose `FileNotFoundError` escapes
`admission.foreseen`'s `(ValueError, RuntimeError)` catch. `check_cast` catches `OSError` and
raises `RuntimeError` naming the reference.

### 15. Audition writes its proposals whole

`audition` writes `proposals` with `write_text`. It now calls `repository.write_text(proposals,
repository.serialized(rows))`, which writes the same serialized JSON through a partial file
replaced whole; `repository.write` takes a JSON object, and these proposals are an array. The existing
`FileExistsError` guard for an existing file stays.

### 16. Every changed thought says a spoken unit

`script_edits.edit` lets a `replace` or `split` leave a thought with no spoken unit; only the
rewrite path checks. The check moves into `edit` after all edits and before `_write_segment`, over
every thought whose text changed, with one message, and `_rewrite`'s copy goes. The existing
rewrite tests read the same message for rewrites through `edit`.

### 17. A missing alignment record is a selection refusal

`selection.select` and `narrated` index the alignment records by segment id without checking it
holds one, so a receipt and alignment of different segments raise a bare `KeyError`. `select`
names each missing segment in one `SelectionError` with the alignment file; `narrated` raises
`SelectionError` naming the segment and the missing alignment too (the gates call it with the
same map).

### 18. A take shorter than a frame does not end naturally

`take_edges.ending` computes `levels[-1]` over complete 10 ms windows of the last 300 ms, which
raises `IndexError` when the take is shorter than one frame; `valid_run_on` admits any positive
`cut_sample`. With no complete window, the end ratio is 0 and the take is not natural.

### 19. An ARPAbet target is a list of phones

`pronunciation._check_arpabet` iterates `value["arpabet"]` and indexes strings; a number raises
`TypeError`, a string iterates its characters, and `_arpabets` then joins them. The check first
requires a list whose members are all strings, refusing anything else in `PronunciationError`
naming the term.

## Risks / Trade-offs

- Two fixes loosen a comparison to a documented bound (duration to `DURATION_TOLERANCE`, trace
  matching to its rounding): both make two checks agree with their own rule, and neither admits
  a whole-frame error.
- A preview now refuses a concurrent preview of the same stretch where it earlier corrupted both;
  that refusal is `PictureError`, exit status 1, not 2.
- The caption guard refuses, in `CaptionError`, a zero-unit line no film has produced; a film
  that phrased one would now stop there with its segment's message instead of failing timing.

## Migration Plan

No data or format changes. All fixes land together; no command changes its interface.

## Out of scope

The ten Nice-to-have findings (retrospective items 25–34) and the audit plan's other tracks.
