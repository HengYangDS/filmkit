# Proposal: Rebind ETHOS 0.3.0-beta.4 and declare the planning-draft schema

## Why

ETHOS 0.3.0-beta.4 makes a Change without a tasks artifact admissible: spec-free acceptance
compiles from the artifacts the Change's OpenSpec schema declares done. filmkit's two planning
drafts (`faster-films-less-by-hand`, `let-narration-converge`) carry only a proposal and a design,
so the previous ETHOS refused them (`openspec_status_incomplete`). The owner's rule R-68 asks
every governed repository to move its pin to each new ETHOS release at once. This repository pins
ETHOS 0.3.0-beta.3.

## What Changes

- Move `"github:HengYangDS/ethos"` in `.config/mise/config.toml` from 0.3.0-beta.3 to 0.3.0-beta.4
  and regenerate `.config/mise/mise.lock` with native `mise lock` for the declared platforms.
- Rebind the repository runtime to 0.3.0-beta.4 through `ethos hook install`.
- Add the project schema `openspec/schemas/planning-draft/` (`schema.yaml` plus the proposal and
  design templates): a planning draft declares a proposal and a design, no specs and no tasks.
- Record the move under `Unreleased` in `CHANGELOG.md`.

**BREAKING**: none. No product behavior or specification requirement changes.

Out of scope: switching the two active drafts to the new schema and landing their reread text,
which each draft's own lane carries; any third-party supply upgrade; the Lane's retirement, which
follows landing.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. The pin and the schema name planning conventions; `.openspec.yaml` sets `skip_specs: true`.

## Impact

`.config/mise/config.toml`, `.config/mise/mise.lock`, `openspec/schemas/planning-draft/`,
`CHANGELOG.md`, and the host's runtime binding.
