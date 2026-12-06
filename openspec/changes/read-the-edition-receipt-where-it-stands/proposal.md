## Why

A film that adopts a release from 0.42.0 on and narrates an edition again while its script stands
cannot: the narration refuses in seconds, before it carries a single take. The fused December
film's chapter 1 to 5 copy, upgraded to 0.44.0, ran `narrate:zh` and ended with

```
filmkit.narration.thought_groups.RetainedUtteranceError: 01: the take carried from 491b927025fa
is not reused by its job: Retained utterance input changed; its former files stand
```

0.42.0 keeps each run's outputs in a folder named by its key. Inside the narrate node's open run,
the narration's receipt path resolves to the run's own key folder, which holds nothing yet. The
carry reads that same path as the edition's receipt, to learn which take the edition was last
narrated with. Under a keyed run it reads an absent file, so the edition's digest is unknown, its
former requests try an older take of the segment first, and the reuse check refuses the take that
was then carried. With no run open the same path resolves through the writer's standing record to
the place the edition's receipt stands at (`graph/places.py:200-216`, the branch above the keyed
one), so the carry finds it there: read from the code, no run of that case is logged. The fault
lies in the place rule's keyed branch, not in the film.

## What Changes

- **A reader of the output a run replaces resolves it where the previous run left it.** The place
  module gains one rule, `previous_place`: the place of an output as a reader outside the writer's
  open run resolves it, the place the writer's standing record states, or its place of today where
  no such record stands.
- **The carry reads the edition's receipt there.** `kept_digests`, which `carried` reaches through
  `former_requests`, and `keeps` read it at that place, so the digest the edition's receipt states
  for a segment is tried first, as the module's docstring already states.
- **No byte changes.** The run still writes each output in its own key folder; only the read
  moves. A film that adopts this release carries the edition's takes where the release before
  refused; a full narration to the end is the adoption task (task 4.1), not yet run.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `run-records`: a run that reads an output its own run writes reads it where the previous run
  left it.

## Impact

- `src/filmkit/graph/places.py`: the new rule.
- `src/filmkit/narration/carry.py`: `kept_digests` and `keeps` read through it.
- Tests: `tests/graph/test_places.py`, `tests/narration/test_carry.py`,
  `tests/narration/test_heard_kept.py`.
- No film's output bytes change on adoption, and no film declares anything.
- Out of scope: the places a node reads from another node, which the standing record resolves
  already; the recordings folder, a store that keeps its place; and the process work a run files
  under its receipt, which belongs to the run's own key folder.
