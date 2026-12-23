## 1. State the verbs the parser offers

- [ ] 1.1 Rename the `film-engine` requirement to "A film is built through one command of fifteen
      verbs" and list the fifteen verbs `src/filmkit/graph/arguments.py` offers, in its order.
      Done when the delta's list and order equal the parser's verbs at the lane head.
- [ ] 1.2 Update the two scenarios to say "the fifteen verbs". Done when
      `openspec validate state-the-command-verbs --strict` passes.
- [ ] 1.3 Run `mise run check` on the lane head. Done when it passes.

## Workflow follow-up

- Archive this Change and prove the archived head once under one host ticket; land, close out,
  publish `dev` and `main`, read the hosted run back, and retire the lane.
