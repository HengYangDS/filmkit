# Proposal: Ask the film contract's generic questions in `filmkit check`

## Why

`ddwg-film` and `ethos-film` each carry tests that repeat checks the engine can already make from a
film's declaration and tracked files: that an edition's folder holds only the places its code
derives, that the `picture/film/` modules `[release] sources` names are exactly the modules the
composition reaches from its entry, and that an edition's summary is written in that edition's
language. The copies have drifted, and the engine already holds every value the checks read. The
film-commons design (decision 3 of `sink-film-commons`) makes these questions of `filmkit check`,
so the films delete their copies when they adopt the release.

## What Changes

- `filmkit check` asks three more questions: `edition-folder`, `picture-modules` and
  `summary-language`.
- `docs/verbs.md` names them in the `filmkit check` row, and `CHANGELOG.md` records them under
  `Unreleased`.
- No film's build output changes.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `film-engine`: `filmkit check` asks the questions `edition-folder`, `picture-modules` and
  `summary-language`.

## Impact

`src/filmkit/film_contract.py`, `src/filmkit/check.py`, a new test module
`tests/test_check_film_contract.py`, `docs/verbs.md`, `CHANGELOG.md`; the two films when they
adopt the release.
