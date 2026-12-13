## Context

See [proposal.md](proposal.md). The rebind follows ETHOS's successor-first adopter cutover: bind the
release in the lane, prove, publish for review, land, and publish the accepted head. The runtime
selection lives in the Git common directory, so binding in the lane moves the whole repository
family at once, and the predecessor stays as the rollback until the landing is accepted.

The Change leaves beta.14 at the first point where breaking changes touch this repository's own
workflow: the next release runs `ethos land --release` without `--tag`, and the untracked local
release helper that passes it is adjusted before that release. Neither the engine's declared
commands nor its gates read the removed `sections` or `unindexed_plans` fields.

## Goals / Non-Goals

**Goals:**

- Run every gate and lifecycle command of the film kit, locally and in the hosted jobs, on
  0.2.0-beta.15.
- Keep the 0.2.0-beta.14 runtime as the rollback until the landing is accepted.
- Learn whether the new paradigm verdict in `ethos status` reports a gap for this tree, and bring
  the reported gaps this repository owns to the state 0.2.0 requires.

**Non-Goals:**

- Changing any source, test, declared command or gate of the film kit.
- Moving other supply; a repository's next supply wave carries supply moves.
- A release; the next release runs the new command and carries this Change.
- Rebinding the two film lanes; each does so in its own Change after this one lands.

## Decisions

1. **The declaration rows come from the release.** Each archive checksum equals that archive's
   published digest on the release, and the rows equal the file `ethos-0.2.0-beta.15.mise.toml`
   published with it. Alternative considered: the bare entry of
   `ethos lane repair-paradigm --pin`; rejected, as the repository keeps the table form.
2. **The bind runs now.** The owner asked on 13 December that the rebind proceed instead of waiting
   for the next day's wake-up. The bind moves the runtime of every worktree of the repository,
   including the two film lanes; both are idle at their accepted heads, and each rebinds in its own
   Change once this one lands. A lane that is mid-work at that moment rebases onto the landed
   declaration before its next proof.
3. **The installed runtime must equal its manifest.** `hook install` refuses with
   `hook_runtime_payload_mismatch` when the installed runtime holds a file its manifest does not
   list, which a run of its interpreter without `-B` can leave. Every preview by that interpreter
   runs with `-B`.
4. **The generated CI files change only by the projection's patch.** `ethos lane project` previews
   the patch under 0.2.0-beta.15, and only that patch is applied.
5. **The reported paradigm gaps are repaired here.** 0.2.0-beta.15 reports, without blocking, seven
   gaps: six docs pages whose `state` names the retired vocabulary or that keep the retired
   `relations.canonical_for` relation, and the Changelog preamble, which names a format version.
   ETHOS makes these obligations required after 0.2.0, and the product ships a deterministic repair
   for the six pages, so the lane applies it and writes the declared preamble sentence. Considered:
   leaving them to a later Change; rejected, as nothing else in flight would carry them before
   0.2.0.
6. **The release step loses `--tag` before the next release.** From this runtime on the command
   refuses it, and the tag name derives from `VERSION`. The tracked tree passes no `--tag`; the
   local helper `build/runtime/work/kit/tools/fkrel/fkrel.sh` does, and is adjusted as release
   preparation, outside this Change.

## Risks / Trade-offs

- [A gate that passed under 0.2.0-beta.14 fails under 0.2.0-beta.15] → The lane runs the
  repository's check and the full proof before it proposes. A failure is repaired at its owner, or
  the family binds the retained 0.2.0-beta.14 runtime again.
- [`ethos status` reports a required paradigm gap that beta.14 did not] → The lane reads `status`
  right after the install; the gap is repaired in this Change when its repair is a declaration this
  repository owns, and otherwise recorded with its owner and left out of this phase.

## Migration Plan

Move the declaration, lock and install; bind; check the projections, run the repository's check,
archive and prove the archived head; then propose, read both forges' review runs, land, and publish
`dev` and `main`. To roll back, bind the retained runtime from a Work Lane with the current
console's `hook install --runtime <0.2.0-beta.14 runtime> --reason <text>` and restore the
declaration rows in a new Change.
