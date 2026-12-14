## Why

The register check runs the Vale version the engine's release record states and refuses any other
(`src/filmkit/register/__init__.py`; the spec's requirement "The register checker is the pinned
one"). The record states 3.30.0, where the supply Change of 8 December moved it. Vale has released
3.31.0, the newest stable release past this repository's 24-hour age (ETHOS's fleet audit of
14 December 2026, 09:51: `github:vale-cli/vale` 3.30.0 -> 3.31.0). Moving it is the engine's own
work: a film reads the Vale version only from this record, so the pin, not a hold, is what decides
what a film runs.

## What Changes

- Move `github:vale-cli/vale` in `.config/mise/config.toml` to 3.31.0 and re-resolve
  `.config/mise/mise.lock` with `mise lock`.
- Rewrite the release record with `python -m filmkit.released`, so `src/filmkit/released.json`
  states `"vale": "3.31.0"`. The record is what the check reads and what an installed engine
  carries.
- Record the move under Changed in the Changelog's Unreleased section.

The formal-register requirement does not change: the check still runs the version its record states.
The two DDWG film repositories are the consumers: each adopts the release at its next build under
its own reproduction standard, when its register check runs 3.31.0.

Out of scope: every other supply, the engine's own sources and checks, a tag or a release.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. The rule the check follows is the one the spec already states, so `.openspec.yaml` sets
`skip_specs: true`.

## Impact

`.config/mise/config.toml`, `.config/mise/mise.lock`, `src/filmkit/released.json` and
`CHANGELOG.md`. `NOTICE` names no Vale. The record's digest is one input of every run key, so a film
that adopts the release builds each node again, as with any engine release. `tasks.md` is the sole
progress ledger.
