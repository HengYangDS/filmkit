## 1. Write the conventions

- [ ] 1.1 Add the section `## Working in a Work Lane` to `AGENTS.md` with five bullets: the
      lane's identity exported first (`ETHOS_ACTOR`, `ETHOS_CHANGE`) and the prewrite form; heavy
      work as the child of a host ticket queued through `queue-ticket.py`, with `mise run bootstrap`
      and the archive preview before the first proof; generated output in the canonical checkout's
      `build/` with the retirement preview read first; a test file split by subject near the static
      gate's effective-line ceiling (helpers in a module pytest does not collect) and its task's
      sentence kept in step; and names backticked in Markdown prose where the vocabulary knows
      another case. No rule's numbers are copied.
- [ ] 1.2 The Markdown format check and the Vale prose check pass on `AGENTS.md`.

## 2. Acceptance

- [ ] 2.1 `openspec validate write-the-lane-conventions --strict` passes.
- [ ] 2.2 The full proof passes under a host ticket on the head the lane takes to landing.
