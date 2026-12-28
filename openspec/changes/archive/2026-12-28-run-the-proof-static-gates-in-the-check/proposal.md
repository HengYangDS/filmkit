## Why

`mise run check` and the proof's static gates were two different floors. The check ran the two suites
and a Prettier check of the Markdown files; it ran no `native-static` (ruff check and ESLint) and no
`source-format` of the JavaScript and Python sources. Two Changes of 27 December 2026 (D4 and its
0.54.0 release) then passed `mise run check` and failed the proof at `source-format` and
`native-static`, each time costing a compensated archive and a proof attempt. The check's own copy of
the Markdown rule was also a second place for one fact.

## What Changes

- `mise run check` runs the proof's readiness tier, `ethos prove --readiness --execute`, at the
  committed head before the Node and Python suites; that tier is the proof's own static gates,
  judged by ETHOS's providers with the proof's rules.
- The check drops its own `npm run format:markdown:check` step, and that script leaves
  `package.json`: the `source-format` gate of the readiness tier already judges the Markdown format,
  with the other formats and files the check never read. `mise run fix` still applies the Markdown
  formatter through `npm run format:markdown`.
- `CONTRIBUTING.md` states what the check runs and that its readiness tier judges the committed
  head.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `engine-verification`: the whole check runs the proof's static gates.

## Impact

`.config/mise/config.toml`, `CONTRIBUTING.md`, `CHANGELOG.md`, the `engine-verification` spec and its
test. A checkout must hold the ETHOS pin's `ethos` on the task's path, which `mise run` provides. A
check on a working tree that differs from the committed head fails the readiness tier with
`proof_execution_source_mismatch`, so a developer commits before running the check.
