## 1. Deletion retires all of an edition's records

- [ ] 1.1 Red: in `tests/graph/test_keep.py`, retiring from a table that has dropped an edition
  leaves that edition's records in the list returned.
- [ ] 1.2 Walk every code-named child of `records.FOLDER` in `keep.retired`, not only
  `table.codes`; 1.1 passes and the existing keep tests pass.

## 2. Packaging refuses before it writes

- [ ] 2.1 Red: in `tests/delivery/test_packaging.py`, a film whose timeline states a wrong fps
  raises `PackagingError` without writing its cover file.
- [ ] 2.2 Move the cover copy and `refresh_shot_plan` call to after the runtime, fps, chapter-count
  and aspect refusals in `delivery.packaging.package_metadata`; 2.1 passes.

## 3. A truncated box raises `TrackLanguageError`

- [ ] 3.1 Red: in `tests/delivery/test_track_language.py`, a byte string that starts a valid
  extended-size header but is truncated at byte 12 raises `TrackLanguageError`.
- [ ] 3.2 Guard the extended-size unpack in `delivery.track_language.boxes` with an `at + 16 <=
  end` check; 3.1 passes.

## 4. `words()` reads the root the caller asked about

- [ ] 4.1 Red: in `tests/test_check.py`, `asked(root)` with a root other than `repository.ROOT`
  does not read `repository.ROOT`.
- [ ] 4.2 Add `root: Path` to `check.words` and replace its hardcoded `repository.ROOT` with it;
  4.1 passes and the existing check tests pass.

## 5. `still_scan --limit` refuses a value that can never trigger

- [ ] 5.1 Red: in `tests/picture/test_still_scan.py`, `judged` with a `limit` of `0.5` raises
  `StillScanError`.
- [ ] 5.2 Raise `StillScanError` in `picture.still_scan.judged` when `limit <
  REPORTED_SPEECH_SECONDS`; 5.1 passes.

## 6. `next_attempt` creates or skips

- [ ] 6.1 Red: in `tests/picture/test_repair.py`, two calls to `next_attempt` on the same edition
  return different folders.
- [ ] 6.2 Loop in `picture.repair.next_attempt` using `mkdir(exist_ok=False)` catching
  `FileExistsError` to increment; 6.1 passes.

## 7. `chapter_measures` writes no pitch or NaN for an empty chapter

- [ ] 7.1 Red: in `tests/review/test_measurement.py`, `chapter_measures` on a chapter with no
  voiced frames omits the pitch key; with no level frames, it omits the level key.
- [ ] 7.2 Guard `f0` and `levels` with length checks in `review.measurement.chapter_measures`,
  omitting the absent keys; 7.1 passes.

## 8. `admission.left` refuses an unreadable entry

- [ ] 8.1 Red: in `tests/narration/test_admission.py`, `left` on a record whose entry holds a null
  `spoken_sha256` returns a record with that entry excluded, not an empty record.
- [ ] 8.2 Wrap the per-entry body of `admission.entries` in try/except `(KeyError, TypeError)` and
  skip the offending entry; 8.1 passes and the existing admission tests pass.

## 9. `HAN_CHARACTER` is removed

- [ ] 9.1 Delete the `HAN_CHARACTER` line from `src/filmkit/narration/flow.py`; `ruff check` finds
  no unused variable.

## 10. `plan` refuses a non-mapping kind value

- [ ] 10.1 Red: in `tests/narration/test_script_edits.py`, `plan({"text": {"zh": ["a"]}})` raises
  `ValueError` naming `text`.
- [ ] 10.2 Validate in `narration.script_edits.plan` that every present kind maps to a `Mapping`;
  10.1 passes.

## 11. Light checks, suite, and proof

- [ ] 11.1 `openspec validate --strict` on `close-review-nice-to-haves` passes.
- [ ] 11.2 `mise run check` passes.
- [ ] 11.3 Independent review; no must-fix finding remains unanswered.
- [ ] 11.4 Full proof passes.
