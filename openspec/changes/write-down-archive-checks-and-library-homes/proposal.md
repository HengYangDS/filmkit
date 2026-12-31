## Why

Two Changes in a row met the same avoidable failures at their archive and proof:
`judge-a-flow-at-every-phase` (12-31) was stopped by the source-format gate, by the library
table test and by the behavior coverage claim, and needed three full-proof tickets; the release
before it had already lost time to the same format gate. Each failure has one cause a sentence in
`CONTRIBUTING.md` would have prevented: a candidate head is checked before it is archived, and a
new drawing-library module is entered in three places that no check lists together.

## What Changes

- `CONTRIBUTING.md` states that a Change's candidate head is committed and run through
  `mise run check` (which includes the readiness tier) before it is archived, and that JavaScript
  files are formatted the way the gate expects (`prettier --no-config --no-editorconfig
--print-width 100`); `mise run fix` covers Python and Markdown only.
- `CONTRIBUTING.md` states the three places a new module under `src/filmkit/picture/library/`
  is entered: the `LIBRARY` table in `tests/picture/test_library.py`, the browser-globals list in
  `.config/checks/eslint/policy.toml` where it reads `window` or `document`, and a Node test's
  import of it through the test entry so the behavior gate's coverage claims it.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. Documentation only; no requirement changes.

## Impact

`CONTRIBUTING.md`, `CHANGELOG.md` (`Unreleased`), and this Change.
