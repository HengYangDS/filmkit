Every command named here is light and runs at nice 15, each under two minutes; the whole suite runs in the release's ticket. Evidence goes to `build/evidence/let-a-caption-follow-the-speech/`.

## 1. The measure

- [x] 1.1 Remove the caption echo list from the sync audit, its refusal and its record from the picture gate, and what served only them; move `repeated` into `filmkit.picture.text_trace` (design decisions 1 and 2). Done when `tests/picture/test_gates.py::test_a_cue_whose_words_legible_labels_show_whole_or_in_part_is_neither_refused_nor_recorded` fails against 0.37.0's engine and passes, and `tests/picture/test_gates.py`, `tests/picture/test_sync_audit.py`, `tests/picture/test_text_trace.py`, `tests/review/test_measurement_picture.py` and `tests/test_languages.py` pass. Done on 29 November 2026 by the commit that lets a caption follow the speech alone: against 0.37.0's engine the test is refused as "sync caption echo 4.00 s: one label repeats"; the five files pass (`runs.md`, task 1.1).
- [x] 1.2 Restate each text that named the measure: the docstrings of `sync_audit`, `gates`, `text_trace` and `label_matches`, the comment in `frame-audit.mjs` and the frame audit test's assertion (design, Context). Done when `tests/picture/frame-audit.test.mjs` passes and `git grep -n -E 'caption_echo|caption echo|caption-echo|ECHO_' -- src tests docs examples` names nothing. Done on 29 November 2026 by the same commit (`runs.md`, task 1.2).

## 2. The record

- [x] 2.1 Record the Change under `Unreleased`, `Fixed` in `CHANGELOG.md`. Done when the Markdown check passes on it. Written on 29 November 2026 on 0.37.0's `CHANGELOG.md`; the Markdown check passes.

## 3. Acceptance

- [ ] 3.1 One independent review of the whole Change by a reader that has not seen it; its findings answered in the code, the tests or the design. Done when the review's verdict and each finding's answer are recorded here.
- [x] 3.2 Read the current gate record of each edition of `ddwg-film`, `ethos-film` and `ddwg-essentials-film` for its verdict and its gated and recorded caption echoes, as `openspec/config.yaml` asks of a Change that only withdraws a refusal or a recorded finding. Done when the record states that no verdict rests on a gated caption echo. Read on 29 November 2026: all six pass with no gated caption echo (`build/evidence/let-a-caption-follow-the-speech/films-records.md`).
