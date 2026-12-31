# Tasks: write down the archive checks and library homes

- [x] 1.1 `CONTRIBUTING.md` "Change the engine": a step before the archive says to commit the head, run `mise run check` (readiness tier included) and format JavaScript with `prettier --no-config --no-editorconfig --print-width 100` (`mise run fix` covers Python and Markdown only); done when both edits are in the same section and `mise run check` passes on the committed head.
- [x] 1.2 The same section names a new `src/filmkit/picture/library/` module's three entries: the `LIBRARY` table in `tests/picture/test_library.py`, the browser-globals list in `.config/checks/eslint/policy.toml` where it reads `window` or `document`, and a Node test's import of it through the test entry so the behavior gate's coverage claims it. Done when the paragraph names all three paths.
- [x] 1.3 `CHANGELOG.md` under `Unreleased` records the documentation change; `openspec validate write-down-archive-checks-and-library-homes --strict` passes.

## Workflow follow-up

- The full proof runs on the archived head under one host ticket, then the Change lands and
  closes out.
