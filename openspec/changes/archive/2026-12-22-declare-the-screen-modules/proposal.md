## Why

The Screen Surface contract (`conform-to-the-screen-surface`, landed at `384f2655` and released as
v0.50.0) requires that filmkit name its two presentation modules, `src/filmkit/surface.py` and
`src/filmkit/surface.mjs`, as the complete set under `[screen] modules` in `.ethos/profile.toml`.
The pinned ETHOS v0.2.0-beta.15 does not read the `[screen]` key; v0.2.0-beta.18 is the first
release that accepts it. At the beta.15 pin the paradigm scan still reports four gaps —
`screen-output` and `structured-logging` in each of the two presentation modules, the modules
being undeclared. Raising the pin and declaring the modules closes them.

## What Changes

- `.config/mise/config.toml`: the ETHOS pin moves from `0.2.0-beta.15` to `0.2.0-beta.18`, and
  `.config/mise/mise.lock` is regenerated with the release's archives and GitHub artifact
  attestation provenance.
- `.ethos/profile.toml`: `[screen] modules = ["src/filmkit/surface.py", "src/filmkit/surface.mjs"]`.
- `openspec/specs/screen-surface/spec.md`: the requirement that deferred the declaration to this
  pin-upgrade Change now states it as the repository's declaration; the scan scenario drops the
  deferral.
- `CHANGELOG.md`: the pin and the declaration are recorded under `Unreleased`.

Out of scope: any change to the engine's source, supply or checks; the CLI Surface contract that
ETHOS dev carries and beta.18 does not.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `screen-surface`: the presentation-module requirement states the `[screen] modules` declaration
  instead of deferring it to this pin-upgrade Change.

## Impact

`.config/mise/config.toml`, `.config/mise/mise.lock`, `.ethos/profile.toml`, the `screen-surface`
specification and `CHANGELOG.md`. A film is untouched; its own pin is separate.
