## Context

The repository's contribution guide (`CONTRIBUTING.md`) already names `mise run check`, the
formatters and the release flags. It does not say what the readiness tier caught in
`judge-a-flow-at-every-phase`: a JavaScript test file the source-format gate refused, a library
module missing from the unit's table, a module the behavior gate's coverage did not claim.

## Goals / Non-Goals

**Goals:**

- A contributor reads one place and knows the checks to run before archiving and the three
  entries a library module needs.

**Non-Goals:**

- Adding a check, changing a gate, or editing the test tables themselves.

## Decisions

1. **The note lives in `CONTRIBUTING.md`, under "Change the engine".** Step 5 becomes step 5
   (archive) with a new step before it: commit, run `mise run check` and the JavaScript
   formatter, then archive. The same section carries one paragraph on a library module's three
   entries, since the three owners are a test, a lint policy and the coverage source no single
   tool lists.
2. **A `CHANGELOG.md` entry under `Unreleased`** states the documentation change.

## Risks / Trade-offs

- A note is not a gate: the check still runs at the proof. The note names the measure that
  catches the same failure earlier, at minutes instead of a proof ticket.
