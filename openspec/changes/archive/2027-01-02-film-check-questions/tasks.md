# Tasks

## 1. The three questions

- [x] 1.1 Add `edition-folder`, `picture-modules` and `summary-language` to `src/filmkit/film_contract.py`
      and wire them into `src/filmkit/check.py`: `QUESTIONS`, `words()` and the branch where a
      script is unreadable; done when
      `tests/test_check_film_contract.py` covers each finding and each pass and passes.
      (2027-01-03: 14 tests passed; the three questions found nothing on `ddwg-film` and
      `ethos-film` at their checkouts.)
- [x] 1.2 Name the questions in `docs/verbs.md` and record the change under `Unreleased` in
      `CHANGELOG.md`; done when the format check passes. (2027-01-03: both updated; the format
      check passed.)

## 2. Verification

- [x] 2.1 Run `mise run check` and `ethos prove --readiness --execute`; done when both pass.
      (2027-01-03 on `a2192f67`: `mise run check` exited 0 in 292.50 s with 4014 tests passed and
      8/8 activities; its readiness tier passed.)

Workflow follow-up, not tasks: independent review, archive, one full proof of the archive head,
landing on `dev`, publication and the Lane's retirement. The independent review's findings were
addressed before the archive: `summary-language` also refuses a script the edition's language
does not read, `picture-modules` names an unreadable module as a finding, the docs and spec say
an empty `[release] sources`, and the two Vale tests moved to `tests/test_check_vale.py` so
`tests/test_check.py` stays under the code-size ceiling.
