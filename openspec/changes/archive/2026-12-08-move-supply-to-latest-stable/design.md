## Context

See [proposal.md](proposal.md). Each resolver holds the 24-hour release age in its own
configuration: Mise's `minimum_release_age = "24h"`, npm's `min-release-age=1` in
`.config/npm/npmrc`, and uv's `exclude-newer = "24 hours"` in `pyproject.toml`. Every direct
dependency is pinned exactly, so a newer release enters only when a pin moves; the two locks carry
the transitive packages.

The engine's release record accumulates all three statements: `python -m filmkit.released` writes
`src/filmkit/released.json` from `package.json`, `package-lock.json` (their integrity), `uv.lock`
(every Python package the engine's runtime resolves to, on each platform the lock covers) and the
Vale its Mise configuration pins. An installed engine holds none of those files, so the record is
the only place a caller reads what a release was built on; `NOTICE` names the npm packages a film
installs.

## Goals / Non-Goals

**Goals:**

- Every third-party pin and every locked package at its latest stable release at least 24 hours
  old when the resolvers run, except the holds the proposal names.
- A check pass and a release record and `NOTICE` that state the moved supply.

**Non-Goals:**

- Moving the engine's sources, its checks, its gates, the `ethos` governing runtime, the Python
  line, or the browser build's pin.
- A tag or a release: the next film build uses this engine once a release is cut.

## Decisions

1. **Each resolver writes its own lock.** npm writes `package-lock.json` from the moved pins with
   `npm install --package-lock-only` and `npm update --package-lock-only`; uv writes `uv.lock` with
   `uv lock --upgrade`; `mise lock` writes the Mise lock. Comparing: a hand-written version list,
   which could not be trusted to satisfy the locks' integrity fields. The npm diff holds three
   version moves and nothing added or removed; the uv diff holds seven moves and two arrivals
   (`kernels`, `tomlkit`), all of them the transitive packages of `transformers` 5.26.0.
2. **`puppeteer-core` 26.0.0 is admitted here and verified by the browser checks.** Its release
   notes name four breaking changes, among them scrolling and checking covered elements before a
   click, which the player check's switches drive. The engine owns the driver, so it moves with the
   engine rather than being held for a film's HyperFrames; `mise run check` exercises the browser
   checks that click, and the move's judge is that run. Compared: holding 25.19.0, which leaves a
   major release unexplained.
3. **The browser build stays at its pin.** The Chrome for Testing feed states a version per channel
   but no release date, so the 24-hour age cannot admit 158.0.8127.107 from the feed; the pinned
   build with its SHA-256 is the one the current release qualified. The next release re-derives
   both.
4. **The hosted Mise moves through the projection.** Only `[supply] mise_version` changes by hand;
   the generated workflow takes exactly the patch `ethos lane project` previews, and
   `.gitlab-ci.yml` is generated again with the same bytes.
5. **The record and the notice are regenerated, not edited.** `mise run fix` runs the record's own
   command; `NOTICE` names the two moved packages by hand because it is a notice no command
   writes.

## Risks / Trade-offs

- [A breaking change in `puppeteer-core` 26 changes what a click does] → `mise run check` drives
  the browser checks that click a player switch and a cover; a failure stops the Change.
- [A new `transformers` changes a take the sample film narrates] → the sample build's run records
  and its verification read every take; a changed take is recorded, not hidden.
- [Mise 2026.12.4 changes the hosted bootstrap] → the hosted runs on both Forges qualify it before
  landing.

## Migration Plan

The Change lands on `dev` in its own lane. Rollback is the revert of its commits; no stored state
changes.
