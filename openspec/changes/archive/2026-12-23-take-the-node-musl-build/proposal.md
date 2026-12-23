## Why

`.config/mise/mise.lock` names Node's source archive for `linux-arm64-musl` with `install = "source"`,
the entry written on 2026-12-01 when Node's unofficial builds published no 26.14.0 build for that
platform. They publish one now: their `SHASUMS256.txt` for v26.14.0 lists
`node-v26.14.0-linux-arm64-musl.tar.gz` with the checksum `3102e33c…`. Mise takes a precompiled build
when one exists, so every full `mise lock` rewrites that row to the unofficial build, and each
regeneration has needed a manual restore. The Change `move-coverage-and-node-to-latest-stable`
(archived 2026-12-02, design decision 4) already decided that a later reading finding the unofficial
build remakes that entry with the build and its sum.

## What Changes

- `.config/mise/mise.lock`: the `node` `linux-arm64-musl` row names the unofficial build and its
  checksum, and states no `install`. A full `mise lock` leaves it as written.
- `CHANGELOG.md`: an `Unreleased` entry names the lock's Node entry for that platform.

Out of scope: Node's other platform entries, the Node pin, and every other tool (`skip_specs`).

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None (`skip_specs`). No specification states which Node archive the lock names.

## Impact

`.config/mise/mise.lock` and `CHANGELOG.md`. No host or CI job runs on `linux-arm64-musl`; the
`macos-arm64` entry the engine's own runs use keeps its checksum.
