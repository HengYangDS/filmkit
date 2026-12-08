## Why

On 8 December 2026 the owner asked that filmkit tag a release first, so that a film can follow the engine's supply to
`puppeteer-core` 26. A film declares the npm packages the engine runs at the versions the engine's own `package.json`
names under `dependencies`, and pins a release tag; `dev` already holds the Change `move-supply-to-latest-stable`,
but the newest tag, v0.44.1, still names `puppeteer-core` 25.19.0 and `@puppeteer/browsers` 3.3.0.

## What Changes

- Release 0.44.2: the `Unreleased` entries of `CHANGELOG.md` become the section of 0.44.2, dated 2026-12-08, with its
  compare link; `VERSION` reads 0.44.2, and the tag a film pins in `docs/install.md` is v0.44.2.
- No source, supply, check or output changes: the release carries `move-supply-to-latest-stable` as it landed.

Out of scope: adopting the release in a film, which each film does in its own Change.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. A release names the version of behavior already specified; no requirement changes.

## Impact

`CHANGELOG.md`, `VERSION` and `docs/install.md`. A film that adopts v0.44.2 moves its `puppeteer-core` and
`@puppeteer/browsers` declarations to 26.0.0 and 3.3.1, which `filmkit check` requires of a film on this release.

Queue: `maintenance`.
