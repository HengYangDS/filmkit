## 1. The native quiet that two pauses share is capped once

- [x] 1.1 Red: in `tests/soundtrack/test_shared_quiet.py`, a word with no length in the middle of 300 ms of quiet between two words, at a cap of 0.12 s, leaves one cut of 180 samples: the recording is 180 samples shorter, the next word moves by 0.18 s and is heard where it is aligned.
- [x] 1.2 `_cap_cuts` joins a native quiet run that overlaps the one before it and caps the joined run once at the larger of their caps; 1.1 and the quiet tests pass.

## 2. A formant's bandwidth is the standard one

- [x] 2.1 Red: in `tests/narration/test_terms.py`, a model with roots at 1000 Hz, 300 Hz wide, and at 2000 Hz, 600 Hz wide, shows the formant at 1000 Hz alone.
- [x] 2.2 `formants` reads the bandwidth as −fs/π·ln r; 2.1 and the term tests pass.

## 3. Review

- [x] 3.1 An independent review of the whole Change, by a session that has not seen it, is answered in code or in this design.
- [x] 3.2 `CHANGELOG.md` records this Change under `[Unreleased]`.
- [x] 3.3 Red: in `tests/soundtrack/test_shared_quiet.py`, a chain of three words with no length in 500 ms of quiet, with a comma's cap of 0.2 s among caps of 0.12 s, leaves one cut of 0.3 s; quiet that a comma's window finds past a voiced word of 60 ms keeps the cap of the pause before the word; `_cap_cuts` joins runs only where `_shared` holds; the quiet tests pass.
- [x] 3.4 Red: in `tests/soundtrack/test_shared_quiet.py`, 140 ms of quiet shared by a comma's and a sentence end's pause reach 0.32 s in either order; `_floor_plans` joins runs as `_cap_cuts` does; the quiet tests pass.
- [x] 3.5 Red: in `tests/soundtrack/test_shared_quiet.py`, two thought joins whose quiet a thought with no length lies inside are refused in one line naming both; `thought_joins` refuses an overlap; the pause tests pass.
- [x] 3.6 The formant test reads roots 390 Hz and 410 Hz wide, so a bandwidth read at another scale fails it.
- [x] 3.7 The proposal, the design, the spec delta and the changelog say where a film's bytes change, and the measurements of the term readings are kept beside their scripts.

## 4. Acceptance

- [x] 4.1 `openspec validate close-scan-last-findings --strict` passes and the Markdown check passes.
- [ ] 4.2 A full proof passes under one host ticket on the landed head; its record is kept under `build/evidence/close-scan-last-findings/`.
