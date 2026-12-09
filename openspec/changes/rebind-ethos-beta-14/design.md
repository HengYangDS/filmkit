## Context

See [proposal.md](proposal.md). The rebind follows ETHOS's successor-first adopter cutover: bind the
release in the lane, prove, publish for review, land, and publish the accepted head. The runtime
selection lives in the Git common directory, so binding in the lane moves the whole repository
family at once, and the predecessor stays as the rollback until the landing is accepted. The lane
holds two Changes: `raise-python-floor-to-3-14`, archived first, and this one, whose bind lets the
archived head's single proof pass the floor that the first declares.

## Goals / Non-Goals

**Goals:**

- Run every gate and lifecycle command of the film kit, locally and in the hosted jobs, on
  0.2.0-beta.14, so that the paradigm reads the floor the repository declares.
- Keep the 0.2.0-beta.12 runtime as the rollback until the landing is accepted.

**Non-Goals:**

- Changing any source, test, declared command or gate of the film kit.
- Adding a Ruff carrier: the repository formats with the shipped settings, as since
  `retire-shipped-formatter-carriers`.
- Moving other supply; the weekly fleet wave carries supply moves.
- A release; the next release carries this Change with `raise-python-floor-to-3-14`.

## Decisions

1. **The declaration rows come from the release.** Each archive checksum equals that archive's
   published digest on the release, and the rows equal those that dmgr and ddwg-essentials-film
   bind, which serve as a cross-check, not as the source. Alternative considered: the bare entry of
   `ethos lane repair-paradigm --pin`; rejected, as the repository keeps the table form.
2. **The bind waits for the film maintainer.** The bind moves the runtime of every worktree of the
   repository, including the film maintainer's lanes, so it runs only once that maintainer agrees
   that it does not disrupt work in flight. The declaration, the lock and the Change can be written
   before; only the bind waits.
3. **The installed runtime must equal its manifest.** `hook install` refuses with
   `hook_runtime_payload_mismatch` when the installed runtime holds a file its manifest does not
   list, which a run of its interpreter without `-B` can leave. Every preview by that interpreter
   runs with `-B`.
4. **The generated CI files change only by the projection's patch.** `ethos lane project` previews
   the patch under 0.2.0-beta.14, and only that patch is applied.

## Risks / Trade-offs

- [A gate that passed under 0.2.0-beta.12 fails under 0.2.0-beta.14] → The lane runs the
  repository's check and the full proof before it proposes. A failure is repaired at its owner, or
  the family binds the retained 0.2.0-beta.12 runtime again.
- [A lane of the film maintainer meets the new runtime before it rebases onto the landed
  declaration] → Decision 2; the maintainer's lane rebases onto `dev` once this lane lands.

## Migration Plan

Move the declaration, lock and install; bind once the film maintainer agrees; check the
projections, run the repository's check, archive and prove the archived head; then propose, read
both forges' review runs, land, and publish `dev` and `main`. To roll back, bind the retained
runtime from a Work Lane with the current console's
`hook install --runtime <0.2.0-beta.12 runtime> --reason <text>` and restore the declaration rows in
a new Change.
