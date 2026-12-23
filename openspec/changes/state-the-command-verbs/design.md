# Design

## Context

`openspec/specs/film-engine/spec.md` holds one requirement that names the `filmkit` console
command's verbs: its title and its two scenarios say twelve and list twelve. The parser in
`src/filmkit/graph/arguments.py` is the engine's single declaration of the verbs; `tests/graph/test_cli.py`
reads its verb table from that parser. At the lane base `5b8ff0ed` the parser offers fifteen
verbs, in this order: `supply`, `check`, `adopt`, `edit`, `subset`, `narrate`, `qualify`,
`plan`, `build`, `preview`, `verify`, `review`, `deliver`, `release` and `publish`.

## Goals / Non-Goals

**Goals:**

- The `film-engine` requirement states the fifteen verbs the parser offers, in its order, and
  its two scenarios say "the fifteen verbs".

**Non-Goals:**

- Any change to the parser or other engine code, `docs/verbs.md`, or any other requirement.

## Decisions

- State the closed set of fifteen in parser order in the requirement, and say "the fifteen
  verbs" in the two scenarios. The spec is prose and cannot read the parser, so the list is
  kept in the requirement; the test derives its table from the parser.
- Leave every other requirement of the spec untouched.

## Risks / Trade-offs

- Adding a verb later needs this requirement's count and list updated with it; the Change that
  adds a verb owns that edit.
