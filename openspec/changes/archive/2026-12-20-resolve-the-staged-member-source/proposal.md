## Why

Since `compose-the-picture` (filmkit 0.49.0), `compose-picture` writes the composed script in its
run's key folder and its standing record states that folder, so the place of today,
`build/runtime/work/composition/film.js`, no longer stands after the node ran. Every reader was
moved onto the place rule but the stage's check: `require_staged_members` compares each recorded
member against `repository.ROOT / member["source"]`, the place of today. On a film root built by
`filmkit build`, `check-picture` and every later stage check refuse with "Staged member differs
from its record or source: film.js" (`ddwg-film` lane `20261220-adopt-filmkit-0-49-0` and
`ethos-film`'s rebuild; its compose-picture record states
`build/runtime/work/composition/compose-picture/<key>/film.js` and no file stands at the place of
today). The tests missed it because their fixture writes the composed script at the place of today
and writes no compose-picture record.

## What Changes

- `require_staged_members` resolves each member's source through `member_source`, the place rule
  that `copy_member` already uses, so the recorded place-of-today source is compared where the
  composed script stands.
- The staging fixture of `tests/picture/staged_inputs.py` builds its film root as a build does:
  `compose-picture` has run, its record states the composed script in the run's key folder, and no
  file stands at the place of today.
- `CHANGELOG.md` records this Change under `[Unreleased]`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `drawing-library`: the composition requirement states that the stage's check reads the composed
  script where the place rule resolves it, after the composer ran in its key folder.

## Impact

`src/filmkit/picture/rendering.py`, `tests/picture/staged_inputs.py` and `tests/picture/`. No
command, option, declaration field or picture byte changes. Ships as 0.49.1.
