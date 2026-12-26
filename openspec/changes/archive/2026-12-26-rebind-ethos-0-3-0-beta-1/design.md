## Context

`.config/mise/config.toml` pins `github:HengYangDS/ethos` at 0.2.0 with node 26.14.0, python
3.14.10, uv 0.13.13 and Vale 3.31.0. `.config/mise/mise.lock` (lockfile_version 3) locks 25
targets for linux-arm64, linux-arm64-musl, linux-x64, linux-x64-musl and macos-arm64.
`package.json` and `package-lock.json` name the npm supply and `uv.lock` the Python supply.

## Goals / Non-Goals

**Goals:**

- The pin names 0.3.0-beta.1 and the lock holds its five archives with provenance.
- The tools, the npm dependencies and `uv.lock` sit at the latest stable releases the 24-hour
  age admits.
- `openspec/config.yaml` carries the new shared design rule on derived measures.

**Non-Goals:**

- Changing any command, gate, record or film; moving the model pins.

## Decisions

### 1. One Change for the pin, the shared rule and the supply move

R-68 moves the pin at once; C-48 and the shared rule are adopted in the same repository Change
so each repository sees one landing. Python stays on the 3.14 line (C-47).

### 2. The shared rule arrives through repair-paradigm

`ethos lane repair-paradigm --apply` writes the paradigm's common design rules first in
`openspec/config.yaml` and keeps the repository's own rules after them; no rule text is copied by
hand.

### 3. The runtime rebinds through the product's activation route

`ethos hook install --runtime` selects the 0.3.0-beta.1 runtime and records the rollback digest.

## Risks / Trade-offs

- A new release or dependency version can change behaviour the suite relies on -> the Change
  lands only after `mise run check`, readiness and the full proof pass on the lane head. If a
  supply upgrade adds a gap, the pin move lands first and the upgrade is split into its own
  Change.
