Every command named here is light and runs at nice 15, each under two minutes; the whole suite runs in the release's ticket. Evidence goes to `build/evidence/let-a-caption-follow-the-speech/`.

## 1. The measure

- [ ] 1.1 Remove the caption echo list from the sync audit, its refusal and its record from the picture gate, and what served only them; move `repeated` into `filmkit.picture.text_trace` (design decisions 1 and 2). Done when `tests/picture/test_gates.py::test_a_cue_whose_words_a_legible_label_shows_whole_is_neither_refused_nor_recorded` fails against 0.37.0's engine and passes, and `tests/picture/test_gates.py`, `tests/picture/test_sync_audit.py`, `tests/picture/test_text_trace.py`, `tests/review/test_measurement_picture.py` and `tests/test_languages.py` pass.
- [ ] 1.2 Restate each text that named the measure: the docstrings of `sync_audit`, `gates`, `text_trace` and `label_matches`, the comment in `frame-audit.mjs` and the frame audit test's assertion (design, Context). Done when `tests/picture/frame-audit.test.mjs` passes and `git grep -n -E 'caption_echo|caption echo|caption-echo|ECHO_' -- src tests docs examples` names nothing.

## 2. The record

- [ ] 2.1 Record the Change under `Unreleased`, `Fixed` in `CHANGELOG.md`. Done when the Markdown check passes on it.

## 3. Acceptance

- [ ] 3.1 One independent review of the whole Change by a reader that has not seen it; its findings answered in the code, the tests or the design. Done when the review's verdict and each finding's answer are recorded here.
- [ ] 3.2 Run `check-picture` with the landed engine on each edition of `ddwg-film`, `ethos-film` and `ddwg-essentials-film`, each inside a host ticket, and keep each record beside the film's current one under `build/evidence/let-a-caption-follow-the-speech/`. Done when no new record holds a caption-echo line and each of its other findings is compared with the current record's, each difference named with its cause there.
