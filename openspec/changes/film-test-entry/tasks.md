# Tasks

## 1. Engine test entry and API

- [ ] 1.1 Extend `src/filmkit/picture/testing.mjs` to export `openEdition`, `registerFilmHooks`, `scenesThatPaint`, `emptySpeech`, `LIBRARY` and `PLAYBACK`, and have `openModules` use `registerFilmHooks`; done when `tests/picture/testing.test.mjs` covers the new exports and passes.
- [ ] 1.2 Export `listening_plan` from `src/filmkit/api.py`; done when `tests/test_api.py` names it and passes.

## 2. Documentation

- [ ] 2.1 Name the exported kit in `docs/film-tests.md` and record the change under `Unreleased` in `CHANGELOG.md`; done when the format check passes.

## 3. Verification

- [ ] 3.1 Check the repository; done when `mise run check` passes and `ethos prove --readiness --execute` passes.

Workflow follow-up, not tasks: independent review, archive, one full proof of the archive head,
landing on `dev`, publication and the Lane's retirement.
