## 1. The native quiet that two pauses share is capped once

- [x] 1.1 Red: in `tests/soundtrack/test_quiet.py`, a word with no length in the middle of 300 ms of quiet between two words, at a cap of 0.12 s, leaves one cut of 180 samples: the recording is 180 samples shorter, the next word moves by 0.18 s and is heard where it is aligned.
- [x] 1.2 `_cap_cuts` joins a native quiet run that overlaps the one before it and caps the joined run once at the larger of their caps; 1.1 and the quiet tests pass.

## 2. A formant's bandwidth is the standard one

- [x] 2.1 Red: in `tests/narration/test_terms.py`, a model with roots at 1000 Hz, 300 Hz wide, and at 2000 Hz, 600 Hz wide, shows the formant at 1000 Hz alone.
- [x] 2.2 `formants` reads the bandwidth as −fs/π·ln r; 2.1 and the term tests pass.

## 3. Review

- [ ] 3.1 An independent review of the whole Change, by a session that has not seen it, is answered in code or in this design.
- [x] 3.2 `CHANGELOG.md` records this Change under `[Unreleased]`.

## 4. Acceptance

- [ ] 4.1 `openspec validate close-scan-last-findings --strict` passes and the Markdown check passes.
- [ ] 4.2 A full proof passes under one host ticket on the landed head; its record is kept under `build/evidence/close-scan-last-findings/`.
