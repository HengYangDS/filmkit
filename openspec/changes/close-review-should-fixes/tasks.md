## 1. A ceiling-limited gain never lowers a thought

- [x] 1.1 Red: in `tests/soundtrack/test_level.py`, `chapter_level_gains` and `segment_level_gains` with a peak of 0.99 over the ceiling never give a thought a negative gain.
- [x] 1.2 Clamp the ceiling cap at zero in `_toleranced_gain` in `src/filmkit/soundtrack/level.py`; 1.1 passes and the existing level tests pass unchanged.

## 2. A decode reads its own bytes

- [x] 2.1 Red: in `tests/soundtrack/test_assembly.py`, a decode whose final work file is replaced between its write and its read returns the bytes it decoded, and the work folder holds only `<segment>-source.wav` files.
- [x] 2.2 Decode to `repository.partial_beside(final)` and replace it after reading in `assembly.decode_recordings`, telling FFmpeg `-f wav` in `media.decoded_recording`; 2.1 passes and `test_the_dry_run_writes_only_the_decode_work_files` passes.

## 3. A failed model or browser download is a refusal in one line

- [x] 3.1 Red: in `tests/test_supply.py`, a `snapshot_download` raising `OSError` refuses `supply models` in one line naming the address and folder; a browser installer exiting non-zero refuses `supply browser` in one line naming the build and folder.
- [x] 3.2 Catch `OSError` in `supply_models` and `OSError`, `CalledProcessError` and `TimeoutExpired` in `supply_browser`, raising `SupplyError` in `src/filmkit/supply.py`; 3.1 passes.

## 4. A rerun into a refused key starts with empty key folders

- [x] 4.1 Red: in `tests/graph/test_keep.py`, a run into the key of a standing refused record of the same key starts with its key folder emptied.
- [x] 4.2 Pass `NodeRun.before` into `key_folders` in `src/filmkit/graph/runs.py` and count a same-key record whose outcome is not `pass` as a rerun; 4.1 passes.

## 5. A cleanup names a round file it cannot read

- [x] 5.1 Red: in `tests/graph/test_build.py`, a round `outputs.json` of `{"outputs": null}` and a `player-check-artifacts.json` of `{"destination": null, "members": [{"path": "m.png"}]}` end the cleanup with its one-line message, not a traceback.
- [x] 5.2 Add `TypeError` to the except tuples in `keep.named_by_rounds` and `build.build`; 5.1 passes.

## 6. Delivered-film duration has one criterion

- [x] 6.1 Red: in `tests/test_media.py`, `media.durations_hold` accepts durations within `DURATION_TOLERANCE` and refuses one beyond; in `tests/delivery/test_packaging.py`, a finished film within the tolerance is accepted.
- [x] 6.2 Add `durations_hold` to `src/filmkit/media.py` and call it from `check_delivered_film` and `verify_media`; 6.1 passes and the delivery tests pass.

## 7. A caption line holds a spoken unit

- [x] 7.1 Red: in `tests/captions/test_phrasing.py`, `full_width_punctuation.phrases` keeps a closing-mark-only clause with its sentence and returns no line without a spoken unit, and `segment_caption_phrases` refuses a cue list holding one with `CaptionError`.
- [x] 7.2 Merge a unit-less clause into the clause before it in `full_width_punctuation.phrases` and refuse a unit-less line in `segment_caption_phrases`; 7.1 passes and the caption tests pass.

## 8. A trace time rounded to hundredths matches its frame

- [x] 8.1 Red: in `tests/picture/test_sync_audit.py`, a trace time written to hundredths matches its frame-grid time within the rounding half-width.
- [x] 8.2 Add the rounding half-width to the tolerance in `nearest_frame` in `src/filmkit/picture/sync_audit.py`; 8.1 passes.

## 9. The heard hierarchy weighs both thoughts

- [x] 9.1 Red: in `tests/review/test_measurement_frames.py`, a boundary no longer than the previous thought's longest inner quiet counts as worse in `heard_hierarchy`, as in `boundary_ratios`.
- [x] 9.2 Use the longer inner quiet of either thought in `heard_hierarchy`; 9.1 passes.

## 10. A derived pair rechecks its bindings

- [x] 10.1 Red: in `tests/picture/test_derived_pair.py`, bindings that change during the composition report refuse the comparison in `PictureError`.
- [x] 10.2 Recheck `equivalence.current_bindings(edition)` after `composition_report` in `compare_derived`; 10.1 passes.

## 11. Syllable nuclei read in chunks

- [x] 11.1 Red: in `tests/review/test_measurement_frames.py`, `syllable_nuclei` returns the same nuclei as a direct windowed computation and peaks below the one-copy level on a longer signal.
- [x] 11.2 Compute levels by chunks of 2048 rows from one Hann window in `syllable_nuclei`, reading each nucleus's frame from `mono`; 11.1 passes.

## 12. A preview holds its stretch folder

- [x] 12.1 Red: in `tests/graph/test_preview.py`, a preview whose stretch folder another live process holds is refused naming that process and changes nothing under the folder.
- [x] 12.2 Take `repository.hold(folder)` in `preview`, raise `PictureError` on `HeldError`, and unlink the holder in a `finally`; 12.1 passes and the preview tests pass.

## 13. A take is read channel-aware

- [x] 13.1 Red: in `tests/narration/test_judgment.py`, a stereo take is measured over its true length and the same waveform as its mono copy mean.
- [x] 13.2 Read a take's channels and average them to one int16 mono array in `judgment.measured` and `run_on_judged`; 13.1 passes.

## 14. A missing cast reference is a cast refusal

- [x] 14.1 Red: in `tests/narration/test_references.py`, a cast whose reference file is absent is refused with `RuntimeError` naming the reference.
- [x] 14.2 Catch `OSError` in `jobs.check_cast` and raise `RuntimeError` naming the reference; 14.1 passes.

## 15. Audition writes its proposals whole

- [x] 15.1 Red: in `tests/narration/test_audition.py`, the proposals are written to a partial sibling and then replace the target, leaving no partial file behind.
- [x] 15.2 Replace `proposals.write_text(...)` with `repository.write(proposals, rows)` in `narration/audition.py`; 15.1 passes.

## 16. Every changed thought says a spoken unit

- [x] 16.1 Red: in `tests/narration/test_script_edits.py`, a `replace` or `split` that leaves a thought with no spoken unit is refused by `edit` with the same message a rewrite gets.
- [x] 16.2 Check every changed thought's units in `edit` before `_write_segment`, and delete `_rewrite`'s own copy; 16.1 passes.

## 17. A missing alignment record is a selection refusal

- [x] 17.1 Red: in `tests/narration/test_selection.py`, an alignment without a segment's record refuses `select` with `SelectionError` naming the segment and the alignment file, and `narrated` raises `SelectionError` too.
- [x] 17.2 Name missing alignment records in `select` and `narrated` in `src/filmkit/narration/selection.py`; 17.1 passes.

## 18. A take shorter than a frame does not end naturally

- [x] 18.1 Red: in `tests/narration/test_take_edges.py` and `tests/narration/test_run_on.py`, `ending` on a silent take shorter than one 10 ms frame returns its full dict with `natural` False, and a run-on cut that short is refused.
- [x] 18.2 Guard the empty level array in `ending`; 18.1 passes.

## 19. An ARPAbet target is a list of phones

- [x] 19.1 Red: in `tests/narration/test_pronunciation.py`, an `arpabet` of a number, a string, or a list holding a non-string is refused with `PronunciationError` naming the term.
- [x] 19.2 Require a list of strings at the start of `_check_arpabet`; 19.1 passes.

## 20. The independent review's answers

- [x] 20.1 Red: in `tests/soundtrack/test_assembly.py`, a stereo thought take whose last 30 ms are anti-phase is assembled, and the mean of two channels is rounded to the nearest sample; in `tests/narration/test_take_edges.py`, `ending` on a take of no sample returns its full dict without a warning.
- [x] 20.2 The assembly and the review's `thought_endings` read a take through `soundtrack.support.mono_frames`, which `judgment` now uses too; `ending` reads no level from an empty take; 20.1 passes.
- [x] 20.3 `audition` writes its proposals through `repository.write_text` with `repository.serialized`, as `repository.write` takes an object and the proposals are an array.
- [x] 20.4 The caption guard that refuses a line with no spoken unit names every line, phrased or authored, in its message.

## 21. Acceptance

- [x] 21.1 The bundled `openspec validate --changes close-review-should-fixes --strict` passes and `openspec status --change close-review-should-fixes` reports every artifact complete.
- [x] 21.2 `mise run check` passes on the change: the Node tests, the Markdown check and the Python suite.
- [x] 21.3 The light suite of the touched tests passes: `pytest` on `tests/captions/test_phrasing.py`, `tests/delivery/test_packaging.py`, `tests/graph/test_build.py`, `tests/graph/test_keep.py`, `tests/graph/test_preview.py`, `tests/narration/test_audition.py`, `tests/narration/test_judgment.py`, `tests/narration/test_pronunciation.py`, `tests/narration/test_references.py`, `tests/narration/test_run_on.py`, `tests/narration/test_script_edits.py`, `tests/narration/test_selection.py`, `tests/narration/test_take_edges.py`, `tests/picture/test_derived_pair.py`, `tests/picture/test_sync_audit.py`, `tests/review/test_measurement.py`, `tests/review/test_measurement_frames.py`, `tests/soundtrack/test_assembly.py`, `tests/soundtrack/test_level.py`, `tests/test_media.py` and `tests/test_supply.py`; its record is kept under `build/evidence/close-review-should-fixes/`.
- [ ] 21.4 A full proof passes under one host ticket on the landed head; its record is kept under `build/evidence/close-review-should-fixes/`.
