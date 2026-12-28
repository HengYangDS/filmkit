## Context

See [proposal.md](proposal.md). `mise run check` is the engine's local check and `ethos prove --full
--execute` is the proof. Between them the proof's plan carries thirteen gates: ten readiness gates
that are not test or package gates (`config-quality`, `docs-registry`, `markdown-links`,
`markdown-lint`, `native-static`, `prose`, `schemas`, `source-format`, `source-integrity` and
`openspec`) and three test gates (`native-behavior`, `node-behavior` and `sample-sources`). The check
ran the suites itself and a Prettier check over a hand-listed set of Markdown files; it read none of
the ten readiness gates.

`ethos prove --readiness --execute` runs the full plan's readiness tier alone, writes no Attestation
and exits non-zero on the first failed gate; on this repository it takes about nine seconds.

## Goals / Non-Goals

**Goals:**

- One owner for every static rule of the proof: the check fails wherever the proof's static gates
  fail, because it runs those gates themselves.

**Non-Goals:**

- Running the three test gates through the check: the check runs both suites itself, as it did.
- Changing the proof, its gates or any rule they apply.

## Decisions

1. **The check calls the proof's readiness tier: `ethos prove --readiness --execute`.** The tier is
   derived by ETHOS from the proof plan (every gate that is neither a test nor a package gate and
   depends on none), so a gate added to the proof's plan joins the check with no edit here. Copying
   the seam's commands into the task — the product-pinned ruff's flags, ESLint's environment policy,
   Prettier's configuration — would be a second place for the same rules and would drift again.
2. **The check runs the readiness tier first, before the suites.** The tier takes seconds, and a
   failed static gate ends the check before a five-minute suite run.
3. **`npm run format:markdown:check` leaves the check task.** The `source-format` gate formats each
   authored text file through its native formatter with the repository's configuration; on this
   repository it covers the Markdown the npm check covered and the JavaScript and Python files it
   never did. The npm script stays for `mise run fix` to format Markdown; the formatter's output is
   what the gate accepts (both use Prettier's print width 100 and prose wrap preserve).
4. **The check judges the committed head.** The readiness tier binds its evidence to the committed
   tree and refuses a working tree that differs from it
   (`proof_execution_source_mismatch`). The check has always been run at a lane head before a
   ticket; `CONTRIBUTING.md` now says so.

## Risks / Trade-offs

- A developer who runs the check on uncommitted edits gets ETHOS's
  `proof_execution_source_mismatch` instead of test results. The remedy is written in
  `CONTRIBUTING.md`: commit, then check.
- The readiness tier's `openspec` gate judges the repository's OpenSpec state; a malformed Change
  fails the check before the suites.
- The tier needs the locked `ethos` that the repository already pins; `mise run` puts it on the
  task's path.
