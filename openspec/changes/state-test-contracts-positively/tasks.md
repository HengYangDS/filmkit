## 1. Convert the reverse-patch tests

- [x] 1.1 `tests/graph/test_cli.py`: the `removed_file_held` fixture returns the tree snapshot taken after it writes the removed file, and the refused-verb test asserts the tree after the run equals it.
- [x] 1.2 `tests/graph/test_keep.py`: after `build all`, the files under both record folders equal the built nodes' record paths.
- [x] 1.3 `tests/picture/test_draft.py`: delete the retired font's absence line; the closed set of stage members already states the whole set.
- [x] 1.4 `tests/review/test_prepare_again.py`: the two name checks equal the first preparation's names less the removed members, and a stopped preparation leaves exactly the five files it writes.
- [x] 1.5 `tests/graph/test_keep_nice_to_haves.py`: `keep.retired(dropped) == [deleted]`.
- [x] 1.6 Delete `tests/narration/test_flow_nice_to_haves.py` and the `not hasattr` test in `tests/test_specification.py`; delete the redundant `not hasattr` lines in `tests/review/test_prepare.py` and `tests/picture/test_renders.py`, and the redundant `Documents` line in `tests/delivery/test_destination.py`.
- [x] 1.7 `tests/review/test_measurement_nice_to_haves.py`: exact three-key result.
- [x] 1.8 `tests/picture/test_gates.py`, `tests/soundtrack/test_sound_gates.py`, `tests/delivery/test_player.py`: exact key sets of the gate and package records.
- [x] 1.9 `tests/narration/test_synthesis.py`: exact key sets of the dry-run plan, the generate call and the receipt record.
- [x] 1.10 `tests/narration/test_terms.py`: exact six-key record set in both tests.
- [x] 1.11 `tests/graph/test_plan.py`: found entries equal the named package roots and their closures.
- [x] 1.12 `tests/test_supply_source.py`: the cache entries remaining equal the three expected names.
- [x] 1.13 `tests/delivery/test_track_language.py`: written bytes equal the expected file with both tracks in `zho`.
- [x] 1.14 `tests/picture/test_renderer.py`: the picture and draft commands equal the renderer's commands and each receipt's keys equal the exact key set.

## 2. Verification

- [x] 2.1 The affected test files pass in the lane after `mise run bootstrap`.
- [ ] 2.2 The Markdown format check and the Vale prose check pass on the Change documents.
- [x] 2.3 `openspec validate state-test-contracts-positively --strict` passes.
- [ ] 2.4 The full proof passes under a host ticket on the head the lane takes to landing.
