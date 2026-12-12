## Why

On 8 December 2026 the owner asked that every repository ETHOS governs move its third-party
supply to the latest stable release, under the 24-hour release age each resolver already holds.
This engine's supply last moved with 0.44.1; since then `puppeteer-core`, `@puppeteer/browsers`,
Prettier, the uv and Vale releases, the hosted job's Mise and seven locked Python packages have
newer stable releases. The move changes no source the engine is built from, so it lands in a
Change of its supply alone.

## What Changes

- Move the exactly pinned npm packages to their latest stable releases at the 24-hour age:
  `@puppeteer/browsers` 3.3.1 instead of 3.3.0, `puppeteer-core` 26.0.0 instead of 25.19.0, and
  Prettier 3.10.2 instead of 3.10.1; re-resolve `package-lock.json` with npm.
  `@napi-rs/canvas` 1.2.1 is the newest release and stays.
- Re-resolve `uv.lock` with `uv lock --upgrade`: seven packages move, among them `transformers`
  5.26.0, `huggingface-hub` 2.6.0 and `regex` 2026.12.6, and `kernels` 0.19.1 and `tomlkit`
  0.15.3 arrive.
- Move uv to 0.13.13 and Vale to 3.30.0 in the Mise configuration and its lock; Node 26.14.0 and
  Python 3.12.16 are already the newest of their declared lines.
- Run the hosted GitHub job with Mise 2026.12.4 from `[supply] mise_version`, through the pipeline
  ETHOS generates.
- Rewrite the engine's release record (`python -m filmkit.released`) and name the moved npm
  packages in `NOTICE`.

Held, each with the condition that lifts it:

- Chrome Headless Shell 158.0.8127.88: the Chrome for Testing feed states no release date, and
  its stable channel now reads 158.0.8127.107, so the 24-hour age cannot admit that patch from
  the feed alone; the pinned build is the one the current release qualified. It moves with the
  next release, which re-derives its SHA-256.
- The `ethos` tool stays at 0.2.0-beta.12: the governing runtime moves in ETHOS's own release
  wave, not in a repository's supply Change.
- Python stays at 3.12.16, the newest patch of the line the repository declares.
- `jdx/mise-action` keeps its commit: ETHOS's CI model names it, and it moves with the next ETHOS
  binding.

Out of scope: the engine's own sources, its checks and its gates, a tag or a release, the Mise
floor `min_version`, and the GitLab guest's Mise.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. The engine's behaviors and its checks are unchanged, so `.openspec.yaml` sets
`skip_specs: true`.

## Impact

`package.json`, `package-lock.json`, `uv.lock`, `.config/mise/config.toml`,
`.config/mise/mise.lock`, `.config/ci/verification.toml`, the generated `.github/workflows/ci.yml`,
`src/filmkit/released.json` and `NOTICE`. `.gitlab-ci.yml` is generated again with the same bytes.
The sample film's next build renders with the moved supply. `tasks.md` is the sole progress ledger.
