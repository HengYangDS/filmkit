## Why

The repository selects ETHOS 0.2.0-beta.15 through the `http:ethos` table and its platform rows
copied from the release packet. The release now installs through one pin,
`"github:HengYangDS/ethos" = "<version>"` under `[tools]`, with `locked_verify_provenance = true`
under `[settings]` and no other option for that tool, and reads a configuration that holds the
`http:ethos` table as an `adoption_conflict` (`docs/architecture/adoption-profiles.md` and
`openspec/specs/distribution/spec.md` in the ETHOS checkout, read 16 December 2026).

The owner said at 13:45:40 on 16 December, relayed by the 工具供应链 session, to change the
adopters once dmgr proves the pin. dmgr's Change `ethos-github-pin` landed on main `fbd1cf355`; its
review, dev and main pipelines passed, and Linux and macOS both reported the release's GitHub
artifact attestations verified. Unproved there: that an install passes with no token at all,
because the instance-level CI variables could not be read.

What the pin changes here: an install checks each archive against its GitHub artifact attestation
as well as the digest its `SHA256SUMS` lists, and the lock records `provenance =
"github-attestations"`. ETHOS's provenance page (read 16 December) records that Mise has no option
naming an attestation's signer workflow or source ref, so that record alone proves neither; an
install through the pin is described as checksum-verified until the release journey's refusal cases
hold for the Mise version in use.

## What Changes

- `.config/mise/config.toml`: `[settings]` gains `locked_verify_provenance = true`; the
  `[tools."http:ethos"]` table and its platform sub-table leave, and
  `"github:HengYangDS/ethos" = "0.2.0-beta.15"` takes their place under a comment that names the
  release.
- `.config/mise/mise.lock`: regenerated with native `mise lock`; every ETHOS entry names its
  platform's archive and carries `provenance = "github-attestations"`, and every other entry keeps
  its version, checksum and platform rows.
- Install the locked supply and read the installed console's version; each ETHOS digest equals the
  row the table held.
- Record the move under `Changed` in the Changelog's `Unreleased` section.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. The pin changes the governance runtime's distribution form, not the film kit, its commands,
its packaging or its gates, so `.openspec.yaml` sets `skip_specs: true`.

## Impact

`.config/mise/config.toml`, `.config/mise/mise.lock` and `CHANGELOG.md`. Out of scope: the engine's
sources, tests, gates and any release; the two film lanes, which rebind in their own Changes after
this one lands; and the host's `http-ethos` installation, which the 工具供应链 session removes once
every adopter has moved.

Every command named here is light except the repository's check, which runs as the child of one
host ticket. No task changes a source, test, declared command or gate of the film kit.
