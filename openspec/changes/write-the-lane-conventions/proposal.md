## Why

A session that works on filmkit in a Work Lane meets the same frictions, and what each one
asks is written only in the local plan and retrospectives under `build/evidence/`, which is
ignored and stays on one machine:

- a command that checks the actor or the Change, such as prewrite or commit, is refused when
  `ETHOS_ACTOR` and `ETHOS_CHANGE` were never exported (`invocation_actor_missing`,
  `openspec_material_path_uncovered`), and prewrite needs
  `--change <name> --editor-root <lane>` when several Changes are active;
- a proof, a full check, a build or a render started outside a host ticket breaks the host's
  admission rules, and a bare `ethos host run` is refused; a new lane's first proof failed
  for want of `mise run bootstrap`, and a delta gap the archive preview shows in seconds
  was found only by a full proof;
- generated output written into a lane's `build/` blocks the lane's retirement
  (`retirement_content_review_required`, `retirement_content_drift`);
- a test file that outgrows the effective-line ceiling the static gate enforces is refused,
  and the way through is to split it by subject; a task's sentence drifts from the red test
  written for it;
- a film's or a product's name written bare in Markdown prose is refused by the `prose-vale`
  gate when the vocabulary knows it in another case, with the message
  `Vale.Terms: Use 'ETHOS' instead of 'ethos'`; backticks pass.

A new session reads `AGENTS.md` first, and none of these is in it.

## What Changes

- `AGENTS.md` gains a section, `## Working in a Work Lane`, with five bullets: the lane's
  identity exported first and the prewrite form, heavy work as the child of a host ticket
  queued through `queue-ticket.py` with bootstrap and the archive preview before the first
  proof, generated output in the canonical checkout's `build/` with the retirement preview
  read first, a test file split by subject near the gate's ceiling with the task's sentence
  kept in step, and names backticked in Markdown prose. No rule's numbers are copied: the
  host admission rules, the ceiling and the gate stay with their owners.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. No requirement speaks of a contributor's working conventions, so `.openspec.yaml` sets
`skip_specs: true`.

## Impact

`AGENTS.md` alone. No product code, command, gate, requirement or byte of a film changes, and
the Changelog gains no entry.
