# Design: Rebind ETHOS 0.3.0-beta.4 and declare the planning-draft schema

## Context

`.config/mise/config.toml` pins `github:HengYangDS/ethos` at 0.3.0-beta.3. ETHOS 0.3.0-beta.4
compiles spec-free acceptance from the artifacts a Change's OpenSpec schema declares done, and
OpenSpec 2.5.0 reads project schemas from `openspec/schemas/<name>/schema.yaml`. The two active
planning drafts declare `schema: spec-driven` and carry no `tasks.md`.

## Goals / Non-Goals

**Goals:**

- The pin names 0.3.0-beta.4 and the lock holds its archive.
- The repository runtime is rebound to 0.3.0-beta.4 with its rollback digest recorded.
- The project owns a `planning-draft` schema whose artifacts are `proposal` and `design`.

**Non-Goals:**

- Switching the two active drafts to the schema; each draft's own lane does that.
- Upgrading any third-party tool or dependency.

## Decisions

### 1. One Change for the pin, the runtime rebind and the schema

R-68 moves the pin at once. The schema is a declaration the new ETHOS reads: each draft's
`.openspec.yaml` names it, and the schema lives in the repository so every filmkit planning draft
compiles acceptance the same way.

### 2. The schema declares proposal and design only

`schema.yaml` follows the OpenSpec 2.5.0 built-in schema format: `artifacts` lists `proposal`
(`requires: []`) and `design` (`requires: [proposal]`), each with a template copied from the
official proposal and design templates. No `specs` and no `tasks` artifact exist. A Change on this
schema still declares `skip_specs: true` in `.openspec.yaml`, because a schema without a specs
artifact compiles only with the spec-free mode declared.

### 3. The runtime rebinds through the product's activation route

`ethos hook install --runtime <0.3.0-beta.4 runtime path> --reason …` selects the 0.3.0-beta.4
runtime and records the rollback digest.

## Risks / Trade-offs

- A new release can change behaviour the suite relies on -> the Change lands only after
  `mise run check`, readiness and the full proof pass on the lane head.
- A schema that declared no specs could be read as spec-free without the declaration -> each
  draft's `.openspec.yaml` carries `skip_specs: true`, which OpenSpec's zero-delta validation
  requires, and ETHOS compiles a schema without a specs artifact only when it is declared.
