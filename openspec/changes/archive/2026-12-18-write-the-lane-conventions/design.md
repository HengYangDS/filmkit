## Context

`AGENTS.md` is the entry a session reads before any ETHOS command in this repository. It holds
the Agent Entry contract, the Engine Contract and the Host Tools, and no working conventions for
a lane beyond what ETHOS itself enforces.

The conventions were learned in the lanes of 17 and 18 December 2026 and recorded only in
`build/evidence/plan-2026-12-18.md` and the retrospectives: exporting the lane's identity first
(missing exports refused commits), heavy work through the host's ticket helper (a proof ran
outside a ticket, and a bare `ethos host run` was refused), bootstrap and the archive preview
before the first proof (a new lane's proof failed 94 tests for want of the bootstrap, and a
delta gap was found only by a full proof), generated output in the canonical checkout (lane
retirement was refused for content in a lane's `build/`), splitting a test file at the gate's
ceiling (commits refused on five consecutive days), and backticking names in Markdown prose
(the `prose-vale` gate refused bare `ethos-film` in `tasks.md`).

## Goals / Non-Goals

**Goals:**

- A new session reads one section of `AGENTS.md` and follows these conventions from the lane's
  first command to its retirement, recognizing the error each one avoids.

**Non-Goals:**

- Copying the host admission rules or their numbers, the effective-line ceiling, or any gate's
  own configuration into the repository. Where a number lives stays its owner's.
- Restating ETHOS's own guidance (`ethos status`, the agent guidance path) or the Change and
  lane workflow already in `CONTRIBUTING.md`.
- Changing any command, gate, requirement or film output.

## Decisions

1. **The section lives in `AGENTS.md`.** `docs/` pages serve a film's maintainer (as
   `docs/README.md` says), and `CONTRIBUTING.md` keeps the maintainer's workflow steps; this is
   the behaviour a session must know before it starts a lane, and `AGENTS.md` is the first file
   it reads. The section is one list of five bullets, in the order a lane meets them; each says
   what to do and names the tool, error code or gate message that tells a session it went
   wrong.
   - **Considered:** (a) a new page under `docs/`; (b) folding the bullets into
     `CONTRIBUTING.md`'s "Change the engine" steps; (c) the `AGENTS.md` section.
   - **Chosen because:** (c) is the one file every session reads at entry, and the plan named
     `docs/` or `AGENTS.md`.
   - **Applies to:** `AGENTS.md`.
   - **Reopened when:** a convention needs a page of its own (for example, a procedure with more
     than a line of steps).
2. **No rule numbers are copied; each convention names its owner.** The heavy-work bullet
   points to the host admission rules for what counts as heavy and gives `queue-ticket.py`'s
   synopsis as the entry. The split bullet points to the static gate's effective-line ceiling,
   not a number, and to `tests/delivery/publishing.py` as the worked example of a helper module
   pytest does not collect. The backtick bullet quotes the `prose-vale` message. The
   generated-output bullet names the retirement gaps.
3. **The steps the retrospectives assigned to this section are included.** The 18 and 19
   December retrospectives put four steps in "A5's section": `mise run bootstrap` and the
   archive preview before the first proof, the prewrite form with `--change` and `--editor-root`
   answered only on `verdict: pass` and `state: admitted`, the effective-line count and the
   split taken near the ceiling, and updating a task's sentence when its red test changes the
   wording. They sit inside the five bullets rather than as separate rules.

## Risks / Trade-offs

- A convention could be changed at its owner (for example, a new queueing helper replaces
  `queue-ticket.py`) and this section would name the old one. → The section names the owner
  ("the host's admission rules") beside the tool, so a reader knows where the rule is decided.
- The backtick bullet states the cause the gate gave (`ethos` in another case); a name the
  vocabulary does not know passes bare, and a session that meets a refusal can backtick it. →
  The bullet quotes the exact message, so the next refusal is recognizable.
