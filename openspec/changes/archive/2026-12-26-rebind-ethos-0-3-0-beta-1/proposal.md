## Why

ETHOS 0.3.0-beta.1 was published on 2026-12-26 at 00:12:51 UTC as a pre-release, tagged
`v0.3.0-beta.1` (annotated tag `c2788643`, peeling to `c007b0881`), with the release declaration
`ethos-0.3.0-beta.1.mise.toml`. The owner's rule R-68 asks every governed repository to move its
pin to each new ETHOS release at once. The same release carries the shared rule of Change
`measures-serve-their-outcome` (the design rule on derived measures and protected outcomes), and
the owner's C-48 asks the fleet's third-party supply to move to its latest stable release. This
repository pins ETHOS 0.2.0 with node 26.14.0, python 3.14.10, uv 0.13.13 and Vale 3.31.0, and
carries older npm dependencies and uv lock entries.

## What Changes

- Move `"github:HengYangDS/ethos"` in `.config/mise/config.toml` from 0.2.0 to 0.3.0-beta.1 and
  regenerate `.config/mise/mise.lock` with native `mise lock` for the five declared platforms.
- Move the third-party tools to their latest stable releases admitted by the 24-hour release age:
  node 26.14.0 -> 26.15.1, python 3.14.10 -> 3.14.11, uv 0.13.13 -> 0.14.0 and Vale 3.31.0 ->
  3.33.1.
- Update the npm dependencies in `package.json` and `package-lock.json`: `puppeteer-core`
  26.0.0 -> 26.3.0, `@puppeteer/browsers` 3.3.1 -> 3.3.3 and `prettier` 3.10.2 -> 3.10.3; and
  update `uv.lock` with `uv lock --upgrade`.
- Apply the paradigm repair (`ethos lane repair-paradigm --apply`) so `openspec/config.yaml`'s
  design rules begin with the new shared design rule on derived measures and protected outcomes.
- Rebind the repository runtime to 0.3.0-beta.1 through `ethos hook install`.
- Record the move under `Unreleased` in `CHANGELOG.md`.

**BREAKING**: none. No command, gate, record or film changes.

Out of scope: the engine's source and specs; the model pins; the publication to the forge and the
Lane's retirement, which follow landing.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None (`skip_specs`). The Change moves pins and supply, it changes no behaviour of the product.

## Impact

`.config/mise/config.toml`, `.config/mise/mise.lock`, `package.json`, `package-lock.json`,
`uv.lock`, `openspec/config.yaml`, `CHANGELOG.md`, and the host's runtime binding.
