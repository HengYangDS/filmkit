# Tasks

## 1. The three questions

- [x] 1.1 Add `edition-folder`, `picture-modules` and `summary-language` to `src/filmkit/film_contract.py`
      and wire them into `src/filmkit/check.py`: `QUESTIONS`, `words()` and the branch where a
      script is unreadable; done when
      `tests/test_check_film_contract.py` covers each finding and each pass and passes.
      (2027-01-03: 11 tests passed; the three questions found nothing on `ddwg-film` and
      `ethos-film` at their checkouts.)
- [x] 1.2 Name the questions in `docs/verbs.md` and record the change under `Unreleased` in
      `CHANGELOG.md`; done when the format check passes. (2027-01-03: both updated; the format
      check passed.)

## 2. Verification

- [ ] 2.1 Run `mise run check` and `ethos prove --readiness --execute`; done when both pass.
