## 1. The four test files

- [x] 1.1 Compute the three narration modules' paths inside `place_rule.today()`; with the sample film's
      records standing in this checkout, `tests/narration/test_selection.py`, `tests/narration/test_audition.py`
      and `tests/narration/test_audition_medians.py` pass.
- [x] 1.2 Set `repository.ROOT` before the plan in `tests/delivery/test_refused_destinations.py`; with the
      sample film's records standing, the file passes.

## 2. Acceptance

- [x] 2.1 Run the four files together with the sample film's records standing; all pass, and the run is kept
      under `build/evidence/isolate-tests-from-sample-records/`.
- [x] 2.2 Run the full proof at the head in the fresh clone's state, no sample records standing; `ethos prove
      --full --execute` exits 0. Passed at `6e5d52af` after `mise run bootstrap` supplied the lane, 13 gates,
      attestation `448cb0ca18710fa22faa5b32d166a7516d018eb306c1b4a7d8801a55c5f0b3ef`. The whole suite with
      records standing is not run: minimal records state placeholder digests that other suites read, so they
      are no build's state; the four files' red and green runs of 2.1 stand for the records' effect.
