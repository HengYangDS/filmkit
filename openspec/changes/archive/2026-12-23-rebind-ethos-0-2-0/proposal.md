## Why

`.config/mise/config.toml` pins ETHOS 0.2.0-beta.18 through `"github:HengYangDS/ethos"`. ETHOS
0.2.0 was published on 2026-12-23 as the first stable release after 0.2.0-beta.18 (tag `v0.2.0`
at `4521849e`), and the owner approved moving every managed repository to it (relayed
2026-12-23 15:24). Its Changelog entry adds a `CLI Surface` section to ETHOS's product design
contract, admits a stable version tag in ETHOS's release pipeline, and overrides `css-select` to
7.0.0 in ETHOS's own supply tree. The release reports no new required gap on filmkit and no gate
it ships changes the reading filmkit records.

## What Changes

- `.config/mise/config.toml`: the ETHOS pin moves from 0.2.0-beta.18 to 0.2.0, and
  `.config/mise/mise.lock` is regenerated with native `mise lock`; each ETHOS row keeps
  `provenance = "github-attestations"`.
- The repository's runtime selection converges to the installed 0.2.0 release with
  `ethos hook install`.
- `CHANGELOG.md`: the `Unreleased` entry that named 0.2.0-beta.18 as the release the repository
  runs now names 0.2.0.
- `.github/workflows/ci.yml`: the file is a generated projection; under 0.2.0
  `ethos lane project --check` reports drift on the upload step's `if:` condition, applied with
  `ethos lane project --apply`.

Out of scope: the engine's source, specs, gates and the sample film; no requirement of a
specification changes (`skip_specs`).

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None (`skip_specs`). `openspec/specs` names no ETHOS release (searched for the pin, the lock and
the ETHOS release).

## Impact

`.config/mise/config.toml`, `.config/mise/mise.lock`, `.github/workflows/ci.yml`, `CHANGELOG.md`,
and the repository family's runtime selection. No command, gate, record or film changes.
