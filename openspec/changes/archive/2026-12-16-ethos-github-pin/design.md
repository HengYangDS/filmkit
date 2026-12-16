## Context

See [proposal.md](proposal.md). The selection is a tracked file, so the pin moves each checkout that
picks up the landing; ETHOS's own family binding is not touched: the hook's CURRENT names a runtime
under ETHOS's installations folder (`fda39382…`, read 16 December), not Mise's install path, and a
GitHub-pinned release installs to a different folder of Mise's store than the `http:ethos` table did.
The bound console therefore runs the same release before and after this Change, and beta.14 stays
the rollback the previous rebind recorded.

## Goals / Non-Goals

**Goals:**

- Select 0.2.0-beta.15 through the one pin the release publishes, with `locked_verify_provenance`
  on, so that no adoption step reads the selection as a conflict.
- Keep every other lock entry as it is: same versions, checksums and platform rows.
- Learn what the GitHub backend writes for each platform the lock declares, the two musl platforms
  included, and record it.

**Non-Goals:**

- Moving the version; beta.15 stays.
- Rebinding the two film lanes, which each do so in their own Change after this one lands.
- A release, and any change to the engine's sources, tests, declared commands or gates.

## Decisions

1. **The bare pin replaces the table.** ETHOS's distribution spec requires one entry,
   `"github:HengYangDS/ethos" = "<version>"` under `[tools]`, with `locked_verify_provenance = true`
   under `[settings]` and no other option for that tool; the release's own `ethos adopt` and
   `ethos lane repair-paradigm --pin` write exactly that and read the table as an `adoption_conflict`.
   The archives are the same bytes: a full `mise lock` reads each platform's asset from the release
   and records its digest, which the Change compares with the row the table held.
2. **The edit is made by hand, not through `ethos lane repair-paradigm --pin`.** The repair plans the
   same lines but ships with its own patch; dmgr's run of it carried a 129 KB patch with front-matter
   state changes. This Change is three declaration lines and the lock, each checked against ETHOS's
   published form.
3. **The lock is regenerated whole.** `mise lock` re-resolves every tool, so the Change accepts its
   result only where every entry but ETHOS's keeps its version and checksum; a full lock also prunes
   rows the declarations no longer own.
4. **A platform the GitHub backend cannot resolve leaves `lockfile_platforms`.** This lock declares
   five platforms, and the copied table mapped the two musl ones onto the glibc archives because the
   release publishes no musl build. The GitHub backend names each platform's asset after that
   platform; whether it resolves the musl rows is read from `mise lock`'s result. If it cannot, the
   two musl platforms leave the declaration in this Change with the reason recorded, because a
   platform the release publishes nothing for cannot hold a lock entry; if it can, the declaration
   stays as it is.
5. **The provenance record is not an attestation check by itself.** ETHOS's provenance page records
   that Mise has no option naming a GitHub attestation's signer workflow or source ref, so a lock's
   `provenance = "github-attestations"` records that Mise checked the archive against the
   attestation; it proves neither the signer nor the ref. The Change says what the install checked
   and no more, and carries dmgr's unproved scope: an install with no token at all.

## Risks / Trade-offs

- **A full lock moves another tool.** Accepted only where every other entry keeps its version and
  checksum; otherwise the lock's diff is read entry by entry and the Change stops for the owner.
- **A platform loses its entry.** The two musl platforms are held to the release's assets, which
  publish no musl build; dropping them narrows what the lock binds for other machines. No hosted job
  of this repository runs musl, and the decision is recorded with the backend's refusal beside it.
- **The install path moves in Mise's store.** The GitHub pin installs below a different folder than
  the table did; ETHOS's family hook names its own installations folder, so the bound runtime does
  not move. A worktree that still carries the old declaration keeps the old folder.
- **Provenance is recorded, not proven.** The lock's `provenance` field records that Mise checked
  the archive against the release's attestation; it names no signer or source ref, and an install
  with no token is unproved here.
