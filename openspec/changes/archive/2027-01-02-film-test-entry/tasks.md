# Tasks

## 1. Engine test entry and API

- [x] 1.1 Extend `src/filmkit/picture/testing.mjs` to export `openEdition`, `registerFilmHooks`,
      `scenesThatPaint`, `emptySpeech`, `LIBRARY` and `PLAYBACK`, and have `openModules` use
      `registerFilmHooks`; done when `tests/picture/testing.test.mjs` covers the new exports and
      passes. (2027-01-02: `tests/picture/testing.test.mjs` and `tests/picture/testing-edition.test.mjs`
      cover the exports; `npm test` passed 403 tests with 0 failures.)
- [x] 1.2 Export `listening_plan` from `src/filmkit/api.py`; done when `tests/test_api.py` names it
      and passes. (2027-01-02: `tests/test_api.py` passed 6 tests.)

## 2. Documentation

- [x] 2.1 Name the exported kit in `docs/film-tests.md` and record the change under `Unreleased` in
      `CHANGELOG.md`; done when the format check passes. (2027-01-02: both updated; `ethos lane
  format --check` passed.)

## 3. Verification

- [x] 3.1 Check the repository; done when `mise run check` passes and `ethos prove --readiness
  --execute` passes. (2027-01-02 on `d8106b81`: `mise run check` exited 0 in 359.93 s with
      4000 tests passed and 8/8 activities; its readiness tier passed.)

Workflow follow-up, not tasks: independent review, archive, one full proof of the archive head,
landing on `dev`, publication and the Lane's retirement. Independent review of the change was
addressed in the follow-up commit: the spec delta keeps the original requirement text and adds
two ADDED requirements, `docs` and `api` descriptions name the kit, and `openEdition` caches its
timeline.
