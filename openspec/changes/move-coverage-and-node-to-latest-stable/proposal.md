## Why

The owner's direction of 29 November 2026 moves every third-party pin of each repository ETHOS governs to its latest stable release at the 24-hour release age (his record's C-17, relayed). The supply review at 0.41.0's release (`build/evidence/release-0.41.0/supply-review.md`) found two pins behind and every other at its latest: `coverage` at 7.17.5 in the development group, whose 7.18.0 was uploaded to PyPI on 2026-11-29T20:34:10Z, and Node at 26.13.1, whose 26.14.0, an LTS release, Node's project published on GitHub on 2026-11-30T23:07:33Z.

`coverage` is past its 24 hours. Node's 24 hours end at 2026-12-01T23:07:33Z, and Mise's age does not hold that pin: Mise filters no exact version, and 3.5 hours after the publication, under the repository's 24 hours, `mise latest node@26` gave 26.14.0 (design, Context). The move holds the age itself, by the publication time it reads.

## What Changes

- `pyproject.toml` pins `coverage` 7.18.0 (from 7.17.5) in the `dev` group, and `uv.lock` is written again for it.
- `.config/mise/config.toml` pins `node` 26.14.0 (from 26.13.1), written no earlier than 24 hours after its publication, and `mise lock` writes Node's entries for the lock's five platforms again. The npm that Node ships moves with it, from 11.20.0 to 11.21.3.
- The comment of `src/filmkit/languages/scripts.json` names the Unicode version whose Script property its Han and Latin ranges follow, in place of the Node version that read them (design decision 3).
- The Changelog names both moves and what the sample's comparison found.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. No requirement of the engine names a dependency's version, so `.openspec.yaml` sets `skip_specs: true`.

## Impact

`pyproject.toml`, `uv.lock`, `.config/mise/config.toml`, `.config/mise/mise.lock`, the comment of `src/filmkit/languages/scripts.json` and `CHANGELOG.md`. The engine's release record `src/filmkit/released.json` lists runtime packages alone and names neither `coverage` nor Node (`tests/test_released.py:59`), and `NOTICE` names neither, so both stay as they are, as do npm's lock and both CI files. `coverage` measures the proof's Python coverage and reaches no film. Node runs the picture pipeline's renderer and its audits, so the sample is built before the move and after it and its packaged files compared (task 3.2); the Changelog states the result. A film adopts the release only after it rebuilds and compares under its own reproduction standard; the films' own pins move in their own lanes.

Release: filmkit 0.42.0. Owner: the engine's maintainer. `tasks.md` is the sole progress ledger.
