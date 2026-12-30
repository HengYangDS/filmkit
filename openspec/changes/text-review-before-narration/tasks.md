## 1. The declaration and the place

- [ ] 1.1 `film.Film` gains `[text_review]` (`TextReview.required`, false where absent); `filmkit.places.TEXT_REVIEW` is `content/review/text-review.json`; `docs/film-layout.md` names both; `tests/test_film.py` and `tests/test_film_layout.py` cover them.
- [ ] 1.2 `filmkit.review.text_review` reads and validates the record (schema_version 1, editions keyed by the film's codes, each entry `script_sha256` and `verdict`) and refuses a missing, malformed or undeclared-edition record in one line; `tests/narration/test_text_review.py` covers every refusal.

## 2. The narration gate

- [ ] 2.1 `narration/narrate.py`'s `main` refuses a run that is not a dry run before any model loads when the film declares `required = true` and the record has no `pass` entry whose `script_sha256` equals the edition's current script digest, naming the record, the edition and both digests where they differ; `tests/narration/test_text_review.py` covers missing record, no entry, `fail`, a digest made for another script, a passing record, a film that does not declare it and `--dry-run`.
- [ ] 2.2 The refusal runs for `--converging` too and does not touch the reference qualification's direct call of the narration steps.

## 3. Record and verification

- [ ] 3.1 `CHANGELOG.md` records this Change under `[Unreleased]`; `openspec validate text-review-before-narration --strict` passes.
- [ ] 3.2 `tests/narration/test_narrate.py`, `tests/narration/test_text_review.py`, `tests/test_film.py` and `tests/test_film_layout.py` pass.

Workflow follow-up, not tasks: the independent review of the whole change; archive; one full proof
of the archive head under one host ticket; landing; closeout; publication; the lane's retirement.
