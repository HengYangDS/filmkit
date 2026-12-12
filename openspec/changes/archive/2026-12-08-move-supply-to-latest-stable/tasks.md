## 1. The moves

- [x] 1.1 Move the npm pins the proposal names and re-resolve `package-lock.json` with
      `npm install --package-lock-only` and `npm update --package-lock-only`. Done when the lock
      diff holds only version moves, every `resolved` URL is on `registry.npmjs.org` and every
      entry keeps its integrity. Three entries moved, none added or removed.
- [x] 1.2 Re-resolve `uv.lock` with `uv lock --upgrade`. Done when `uv lock --check` passes. Seven
      packages moved; `transformers` 5.26.0 adds `kernels` 0.19.1 and `tomlkit` 0.15.3.
- [x] 1.3 Move uv and Vale with the Mise configuration and `mise lock`. Done when the lock names uv
      0.13.13 and Vale 3.30.0, `mise install --locked` passes, and `mise exec -- vale --version`
      prints 3.30.0.
- [x] 1.4 Move `[supply] mise_version` to 2026.12.4 and apply exactly the patch that
      `ethos lane project --json` previews. Done when `ethos lane project --check --json` reports
      the projections conforming, the patch changes only the GitHub job's Mise line (SHA-256
      `959884628bbad021cbe2327387606b0695f111cb8ab377f92578db590690fd08`) and `.gitlab-ci.yml` is
      byte-identical.

## 2. What the moved supply states

- [x] 2.1 Rewrite the release record with `mise run fix` and name the moved npm packages in
      `NOTICE`. Done when `src/filmkit/released.json` states the moved versions and the Markdown
      format check passes.
- [x] 2.2 Run `mise run sample:supply-for-checks` and `mise run check` in the lane. Done when each
      passes; the check ran 3,499 tests with no failure.
- [x] 2.3 Record the move under Changed in the Changelog's Unreleased section, with the holds.
      Done when `npm run format:markdown:check` and
      `openspec validate move-supply-to-latest-stable --strict` pass. Both pass at 11:52.

## Workflow follow-up

- The full ETHOS proof runs on the archived head under one host ticket, and the hosted runs on both
  Forges qualify the head before it lands.
