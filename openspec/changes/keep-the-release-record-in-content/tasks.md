Each task's commit runs ETHOS's pre-commit hook, which holds each staged authored file to 500 effective lines and to its layout and format rules, and the focused tests the task names, which are light and run at nice 15 under the host rules. The whole suite, `mise run check`, is heavy and runs only at landing, inside the release's host ticket.

## 1. The record's place

Shown by `tests/delivery/test_release.py`, `tests/test_film_editions.py`, `tests/graph/test_cli.py` and `tests/test_api.py`.

- [x] 1.1 Write the tests first (design decision 3): the record's place stands below a folder of the film whose name begins with no dot, beside the declaration; the writer writes `content/release.json` and no `release.json` at the root; a film that holds `content/release.json` loads with no problem; the refusals of a manifest that is none name `reproduction.MANIFEST`; the scenario of a declaration every verb refuses holds `content/voice-performance.json`. Done when the three tests of the place (its rule, the writer's and the loader's) fail on the base and every other passes there.
- [x] 1.2 Set `repository.RELEASE_RECORD` to `content/release.json`, remove `content/release.json` from `declared_sources.REMOVED` with the import that only its message read, and say the place in the docstrings of `delivery/release.py` and `delivery/reproduction.py` and in `docs/film-layout.md` (design decisions 1 and 2). Done when 1.1's tests pass and `git grep -n 'release.json'` over `src`, `tests`, `docs`, `README.md` and `examples` names the root place nowhere.

## 2. The words

- [x] 2.1 Add under `Unreleased` in `CHANGELOG.md`, under `Fixed`, one line: what a film governed by ETHOS can now do and why it could not. Done when Prettier, the prose gate and the Markdown lint gate pass.

## 3. Acceptance

- [ ] 3.1 One independent review of the whole Change by a reader that has not seen it; its findings answered in the code or the design. Done when the review's verdict and each finding's answer are recorded here.
- [ ] 3.2 **Heavy.** The repository's full check on the landed head, through the release's ticket. Done when it passes.
