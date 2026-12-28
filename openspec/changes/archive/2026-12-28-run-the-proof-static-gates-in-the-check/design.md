## Context

See [proposal.md](proposal.md). `mise run check` is the engine's local check and `ethos prove --full
--execute` is the proof. The proof's plan carries thirteen gates: ten readiness gates that are not
test or package gates (`config-quality`, `docs-registry`, `markdown-links`, `markdown-lint`,
`native-static`, `prose`, `schemas`, `source-format`, `source-integrity` and `openspec`) and three
test gates (`native-behavior`, `node-behavior` and `sample-sources`). The check ran the suites itself
and a Prettier check over a hand-listed set of Markdown files; it read none of the ten readiness
gates.

`ethos prove --readiness --execute` runs the full plan's readiness tier alone, writes no Attestation,
runs every gate of the tier in parallel, and exits non-zero when any gate fails; on this repository
it takes about nine seconds.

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
   the proven plan's commands into the task — the product-pinned ruff's flags, ESLint's environment
   policy, Prettier's configuration — would be a second place for the same rules and would drift
   again.
2. **The check runs the readiness tier first, before the suites.** The tier takes seconds, and a
   failed gate ends the check before a five-minute suite run.
3. **The check's own Markdown format step leaves the task, and its npm script leaves
   `package.json`.** The readiness tier's `source-format` gate formats each authored text file
   through its native formatter with the repository's configuration; on this repository it covers
   the Markdown the npm check covered and the JavaScript and Python files it never did. The `format:markdown` script stays for `mise run fix` to write the Markdown. That script and the gate share
   Prettier's print width 100 and prose wrap preserve, but the gate runs ETHOS's bundled Prettier
   3.10.2 over the repository's 3.10.3 and then applies ETHOS's canonical Markdown list spacing;
   the two agree on this tree, and the gate is the authority when they ever do not.
4. **The check judges the committed head.** The readiness tier binds its evidence to the committed
   tree and refuses any working tree that differs from it — a staged, unstaged or untracked
   non-ignored file — with `proof_execution_source_mismatch`. The check therefore runs at a
   committed head; `CONTRIBUTING.md` now says to commit before running it.

## Risks / Trade-offs

- A developer who runs the check on uncommitted edits gets ETHOS's
  `proof_execution_source_mismatch` instead of test results, and must commit the edits (a signed,
  admitted commit in a lane) before the check runs. `CONTRIBUTING.md` says so.
- `mise run fix` formats Markdown with the repository's Prettier 3.10.3; the `source-format` gate
  judges it with ETHOS's 3.10.2 and the canonical list spacing. They agree on this tree; a future
  disagreement is the gate's to refuse.
- The readiness tier's `openspec` gate judges the repository's OpenSpec state; a malformed Change
  fails the check before the suites.
- The tier needs the locked `ethos` that the repository already pins; `mise run` puts it on the
  task's path. Its run records gate inputs under the Git-common store, and the Python suite writes
  its cache under the ignored `build/`; the check writes no tracked file.
