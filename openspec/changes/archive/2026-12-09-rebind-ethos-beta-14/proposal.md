## Why

The repository declares and runs ETHOS 0.2.0-beta.12, whose repository paradigm fixes the Python
floor at 3.12: it refuses any `requires-python` whose lower bound is not `>=3.12`, with
`repository_paradigm_module_floor:pyproject.toml`. The Change `raise-python-floor-to-3-14`, in the
same lane, raises the floor to 3.14 at the owner's request, so its proof cannot pass under
0.2.0-beta.12. From 0.2.0-beta.13 on, each governed repository declares its own Python version.
0.2.0-beta.14, published on 7 December 2026, is ETHOS's latest release, and dmgr and
ddwg-essentials-film already bind it; a proof preview of this lane by its runtime reports no gap. The
governing runtime moves in ETHOS's release wave and in a Change of its own, not in a supply Change.
On 28 November 2026 the owner exempted ETHOS's own releases from the 24-hour release age.

What 0.2.0-beta.13 and 0.2.0-beta.14 change that bears on this repository (a selection; the
releases' changelog entries are the full lists):

- Each governed repository declares its own Python version. A Ruff carrier, where a repository
  keeps one, declares its own `target-version`; this repository keeps none and formats with the
  shipped settings.
- The embedded OpenSpec moves from 2.0.0 to 2.3.0. From 2.2.0 on, a Change whose MODIFIED
  requirement grows past 500 characters fails OpenSpec's own validation. Neither this Change nor
  the open Changes of the repository modifies a requirement.
- **BREAKING** in ETHOS: ETHOS supports macOS and Linux only. The pin already takes only the Linux
  and macOS rows.
- **BREAKING** in ETHOS: `ethos land --release` derives its tag from `VERSION`. This Change releases
  nothing.
- The CI model that adopters render from pins `jdx/mise-action` v5.3.0 instead of v5.2.7. The
  repository's GitHub workflow is a projection of that model, so it takes the new pin.

## What Changes

- Replace the 0.2.0-beta.12 rows of the `http:ethos` declaration in `.config/mise/config.toml` with
  the `linux-arm64`, `linux-x64` and `macos-arm64` rows of the declaration published with
  0.2.0-beta.14, and lock again with native `mise lock`.
- Bind the repository family to the 0.2.0-beta.14 runtime with the locked console's
  `hook install`, keeping 0.2.0-beta.12 as the rollback.
- Apply the projection patch that `ethos lane project` previews to the generated CI files.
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
sources, tests and gates, any other supply, and a release; the next release carries this Change
with `raise-python-floor-to-3-14`.
