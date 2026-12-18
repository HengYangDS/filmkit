## 1. Deletion retires all of an edition's records

- [x] 1.1 Red: in `tests/graph/test_keep_nice_to_haves.py`, retiring from a table that has dropped
      an edition leaves that edition's records in the list returned.
- [x] 1.2 Walk every code-named child of `records.FOLDER` in `keep.retired`, not only
      `table.codes`; 1.1 passes and the existing keep tests pass.

## 2. Packaging refuses before it writes

- [x] 2.1 Red: in `tests/delivery/test_packaging_runtime.py`, a film whose timeline states a wrong
      fps raises `PackagingError` without writing its cover file.
- [x] 2.2 Move the cover copy and `refresh_shot_plan` call to after the runtime, fps, chapter-count
      and aspect refusals in `delivery.packaging.package_metadata`; 2.1 passes.

## 3. A truncated box raises `TrackLanguageError`

- [x] 3.1 Red: in `tests/delivery/test_track_language_nice_to_haves.py`, a byte string that
      starts a valid extended-size header but is truncated at byte 12 raises `TrackLanguageError`.
- [x] 3.2 Guard the extended-size unpack in `delivery.track_language.boxes` with an `at + 16 <=
end` check; 3.1 passes.

## 4. `words()` reads the root the caller asked about

- [x] 4.1 Red: in `tests/test_check_nice_to_haves.py`, `asked(root)` with a root other than
      `repository.ROOT` passes that root to `written()`, not `repository.ROOT`.
- [x] 4.2 Add `root: Path` to `check.words` and replace its hardcoded `repository.ROOT` with it;
      4.1 passes and the existing check tests pass.

## 5. `still_scan --limit` refuses a value that can never trigger

- [x] 5.1 Red: in `tests/picture/test_still_scan_nice_to_haves.py`, `judged` with a `limit` of
      `0.5` raises `StillScanError`.
- [x] 5.2 Raise `StillScanError` in `picture.still_scan.judged` when `limit <
REPORTED_SPEECH_SECONDS`; 5.1 passes.

## 6. `next_attempt` creates or skips

- [x] 6.1 Red: in `tests/picture/test_repair_nice_to_haves.py`, `next_attempt` whose listing
      misses an existing numbered folder claims the next free slot instead of failing.
- [x] 6.2 Loop in `picture.repair.next_attempt` catching `FileExistsError` to increment; 6.1
      passes.

## 7. `chapter_measures` writes no pitch or NaN for an empty chapter

- [x] 7.1 Red: in `tests/review/test_measurement_nice_to_haves.py`, `chapter_measures` on a
      chapter with no voiced frames omits the pitch key; with no level frames, it omits the level key.
- [x] 7.2 Guard `f0` and `levels` with length checks in `review.measurement.chapter_measures`,
      omitting the absent keys; 7.1 passes.

## 8. `admission.left` refuses an unreadable entry

- [x] 8.1 Red: in `tests/narration/test_converge_nice_to_haves.py`, `entries` on a record whose
      entry holds a null `spoken_sha256` returns only its readable entries, not raising.
- [x] 8.2 Wrap the per-entry body of `admission.entries` in try/except `(KeyError, TypeError)`
      and skip the offending entry; 8.1 passes and the existing converge tests pass.

## 9. `HAN_CHARACTER` is removed

- [x] 9.1 Delete the `HAN_CHARACTER` line from `src/filmkit/narration/flow.py`; the flow suite
      and `tests/narration/test_flow_nice_to_haves.py` pass.

## 10. `plan` refuses a non-mapping kind value

- [x] 10.1 Red: in `tests/narration/test_script_edits_nice_to_haves.py`, `plan({"replace":
["en"]})` raises `ValueError` naming `replace`.
- [x] 10.2 Validate in `narration.script_edits.plan` that every present kind maps to a mapping;
      10.1 passes.

## 11. Light checks, suite, and proof

- [x] 11.1 `openspec validate --strict` on `close-review-nice-to-haves` passes.
- [x] 11.2 `mise run check` passes (3773 passed, 2026-12-18).
- [x] 11.3 Independent review; no must-fix finding remains unanswered.
- [x] 11.4 Full proof passes (head `afecd4d3`, 2026-12-18).
