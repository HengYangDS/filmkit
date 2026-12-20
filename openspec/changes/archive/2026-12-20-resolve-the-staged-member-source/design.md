## Context

`compose-the-picture` (0.49.0) made `compose-picture` a film-wide node whose output stands in its
run's key folder, resolved by the place rule (`filmkit.graph.places.resolve`). The archived design,
decision 3, says the place rule answers "for the composer's write and for every reader: the
template, the stage's copy, the records' digests, the subsets, the anchors, the reviews and the
packaging". `copy_member` reads its source through `member_source`. `require_staged_members` did
not: it read `repository.ROOT / member["source"]`.

Both films' lanes found it on the first rebuild at 0.49.0: `check-picture` refuses at
`rendering.py:381` with "Staged member differs from its record or source: film.js". In the
`ddwg-film` lane the compose-picture record's output is
`build/runtime/work/composition/compose-picture/<key>/film.js` and the place of today does not
exist.

## Goals / Non-Goals

- The stage's check reads every member where the place rule resolves it, at one site.
- A test's film root after `compose-picture` ran matches a real build: keyed output, standing
  record, no file at the place of today.

**Non-Goals:** changing what a stage records (`source` stays the place-of-today path, as the
declared members list it); changing any picture byte, record field or command.

## Decisions

### 1. The stage's check uses the reader every other reader uses

- `require_staged_members` compares the staged copy with `member_source(Path(member["source"]))`
  instead of `repository.ROOT / member["source"]`. The declared list stays the place-of-today
  strings that `staged_members()` returns and the stage record's `source` stays that string, so
  existing stages and records keep their form; only the file the digest is read from is resolved.
  For `film.css` and the fonts `member_source` returns the place of today, as before. For `film.js`
  it returns `composition.place()`, the composer's standing output. `require_staged_members` is the
  only reader of `member["source"]` that bypassed `member_source`; the grep over `src/filmkit`
  found no other. Test: `tests/picture/test_staging.py`.

### 2. The fixture root is composed as a build composes it

`tests/picture/staged_inputs.root` keeps writing the sample's composed script, but now places it
where `compose-picture`'s run left it: `build/runtime/work/composition/compose-picture/<key>/film.js`,
with the node's standing record written at `records.place("compose-picture", None)` whose output
states that path, and no file at `COMPOSITION_SCRIPT`. The key and the other record fields are
fixture values (`COMPOSE_KEY` beside `RUNTIME`), since the place rule reads only the record's key
and its output's path. Under the old code the existing stages then fail in `require_current_stage`
with the films' message; under the new code they pass. The three tests that changed the composed
script or read it at the place of today now do so through `member_source`. Tests:
`tests/picture/test_staging.py`, `tests/picture/test_rendering.py`, `tests/picture/test_mass_gates.py`.

## Risks / Trade-offs

- A stage recorded by an earlier engine whose compose-picture record is absent still resolves to
  the place of today, as before; a bare fixture without a composer record keeps working.
- `tool-survey` (2026-12-20) found no deployed Skill or CLI covering a staged-member place check;
  the change reuses the engine's own `member_source`.

## Migration Plan

Patch release 0.49.1: a film pins it and rebuilds; `check-picture` passes on the built root.
`build/` only; no tracked film file changes.
