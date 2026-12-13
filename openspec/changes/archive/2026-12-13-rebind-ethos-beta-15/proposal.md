## Why

The repository declares and runs ETHOS 0.2.0-beta.14. ETHOS 0.2.0-beta.15, published on
13 December 2026, is its latest release: it repairs three known defects and lets a Work Lane take a
declared publication peer's accepted history through the product. The governing runtime moves in
ETHOS's release wave and in a Change of its own, not in a supply Change. On 28 November 2026 the
owner exempted ETHOS's own releases from the 24-hour release age, and on 13 December he asked that
this rebind proceed rather than wait for the next day's wake-up.

What 0.2.0-beta.15 changes that bears on this repository (a selection; the release's changelog
entry is the full list):

- **BREAKING**: `ethos land --release` no longer accepts `--tag`. The tag name derives from the
  committed `VERSION`, and an adopter whose own workflow passes `--tag` has it refused as an
  unknown argument. This repository's next release runs the command without it.
- **BREAKING**: the agent guidance under `governance_context.agent_guidance` no longer has
  `sections`. Each reader role carries the whole page it reads, bound by its digest, and the
  page's `nonblank_lines`; a tool that read `sources[].sections` finds no such field.
- **BREAKING**: docs health drops the `plan-discoverability` dimension and the `unindexed_plans`
  field. No gate of this repository read either.
- `ethos status` evaluates the repository paradigm and joins its required gaps to the verdict, so a
  tree that fails the paradigm reads `block` where it read `pass`. `prove`, `land` and `publish`
  already refused such a tree.
- A full proof reads generated-artifacts residue before its first gate and ends at once when the
  provider refuses some; a failed gate now carries a bounded excerpt of its output under
  `data.checks[].failure_output`.

## What Changes

- Replace the 0.2.0-beta.14 rows of the `http:ethos` declaration in `.config/mise/config.toml` with
  the `linux-arm64`, `linux-x64` and `macos-arm64` rows of the declaration published with
  0.2.0-beta.15, under a comment that names the release, and lock again with native `mise lock`.
- Bind the repository family to the 0.2.0-beta.15 runtime with the locked console's
  `hook install`, keeping 0.2.0-beta.14 as the rollback.
- Apply the projection patch that `ethos lane project` previews to the generated CI files.
- Repair the reported paradigm gaps that 0.2.0-beta.15 finds and that this repository owns: the
  docs pages' `state` values and the retired `relations.canonical_for` relation through the
  product's deterministic `ethos lane repair-paradigm`, and the Changelog preamble, which stops
  naming a format version. ETHOS makes these obligations required after 0.2.0.
- Record the move under `Changed` in the Changelog's `Unreleased` section.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. The bind changes the governance runtime, not the film kit, its commands or its packaging, so
`.openspec.yaml` sets `skip_specs: true`.

## Impact

`.config/mise/config.toml`, `.config/mise/mise.lock`, the generated CI files that the projection
patch names, `CHANGELOG.md` and the repository-common runtime selection under the Git common
directory, which moves every worktree of the repository at once. Out of scope: the engine's
sources, tests and gates, any other supply, a release, and the two film lanes, which rebind in
their own Changes after this one lands.
