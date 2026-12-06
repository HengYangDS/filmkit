# Acceptance

## Independent review of the Change

The review of the whole Change by a reader that had not seen it: brief `review-brief.md`,
findings `review.md`, verdict **FIX** — one blocking, two material and eight minor findings — on
the working tree based at `e5d19f14`, 6 December 2026. Each finding is answered in the code, the
tests or the Change's files; the paragraphs below name where.

### Blocking and material findings

1. **The spec delta stated a rule the engine does not follow.** The ADDED requirement no longer
   covers every read a run makes of its own writes. It states the rule for the receipt a run
   replaces — "A carry reads the receipt its run replaces where the previous run left it" — and
   names the carry's two reads. Its scenarios are "A keyed narration carries the take its edition
   was last narrated with" and "No record states the receipt". The "Another run's output" scenario
   is dropped: the base requirement at `openspec/specs/run-records/spec.md` owns that rule.
   `specs/run-records/spec.md:3-22`.
2. **The Change's files named a session.** No file under the Change now does. Evidence is cited by
   artifact: `review-red.out`, `review-green.out`, `audit.md`, `review-tests.out`, `prose.json`,
   `markdown-lint.json`. The design's Sources name the copy `fused-picture/move-044/
chain-044-ch1-5/`, the chapter 1 to 5 copy's, 6 December 2026.
3. **The adoption claim exceeded what was proved.** The proposal and the CHANGELOG state the
   carry's proved result — a film that adopts the release carries the edition's takes where the
   release before refused — and name the full narration as adoption task 4.1, not yet run
   (`proposal.md:31-33`; `CHANGELOG.md` under `Unreleased`, `Fixed`).

### Minor findings

4. **A keyed path that no node writes.** The docstring states that such a path is returned as
   given, as `resolve` returns it, and `tests/graph/test_places.py:138-139` asserts it for a path
   under a real key folder that is not one of its outputs.
5. **The red evidence.** Task 2.1 and the design's distinguishing result state the observed
   result: before the change `kept_digests` returns the empty set, which leaves an older take's
   digest first; after it, the digest the edition's receipt states comes first.
6. **Citations.** The design and the proposal cite `graph/places.py:200-216`, the standing record
   at `:178-197`, and the carry's reads at `narration/carry.py:112-115` and `:287`.
7. **`receives`.** The sentence now reads "the digests of the part that the edition's receipt
   states for the request's segments".
8. **The standing-record branch, through the carry.** The carry's keyed case writes the narrate
   node's standing record that states the receipt in its key folder, and asserts `kept_digests`
   through it (`tests/narration/test_carry.py:369-444`).
9. **`today()`.** `previous_place` answers for the place of today under `today()`, and
   `tests/graph/test_places.py` asserts it.
10. **The name.** The rule is `places.previous_place`; the design's "Why this name" states why it
    is not `runs.previous`.
11. **The CHANGELOG entry.** Divided into three paragraphs: the fault, the rule and adoption.

## Gates

On the release head `b750c1cb02efc07ec0637f35c817ad0b1a3e2464`, 6 December 2026, under one host
ticket (`ethos host run --wait 14400`, queued 17:42:55 CST and admitted when the ticket before it
ended):

```
ethos prove --host --execute --actor agent:films:session:keen-heisenberg-66249c \
  --gate native-static --gate native-behavior --gate node-behavior \
  --change read-the-edition-receipt-where-it-stands --expect-head b750c1cb02efc07ec0637f35c817ad0b1a3e2464 --json
```

It passed all three gates with no gap (`verdict: pass`, `state: observed`, `required_gaps: []`).

| Gate              | Verdict | Seconds | Counts                                                                                                                               |
| ----------------- | ------- | ------- | ------------------------------------------------------------------------------------------------------------------------------------ |
| `native-static`   | pass    | 2.3     | 99 checked paths                                                                                                                     |
| `native-behavior` | pass    | 294.3   | 3,499 passed in 289.7 s, none failed or skipped                                                                                      |
| `node-behavior`   | pass    | 29.9    | 343 tests: 342 passed, 1 skipped — the still page's browser switch test, which finds no browser build supplied below the sample film |

The `node-behavior` coverage report reads 95.46 % of statements over all files. A run of
`native-static` and `native-behavior` alone reports `quality_obligation_unproven:behavior`: the
behaviour axis holds the Node suite too, so the three gates run together. Records:
`ticket-gates3.log` and `gates-3.json`, and the payload the result binds.

## Adoption

Task 4.1 first stood here, in these words:

> The fused December film's chapter 1 to 5 copy, re-pinned to the release that carries this
> Change, runs `narrate:zh` to the end instead of refusing, and writes a receipt that names the
> take of every segment it carried; the run's log is kept in the film's evidence folder.

It cannot close inside this Change. It runs against the release this Change produces, and this
repository's release order archives the Change before it cuts the tag, while ETHOS's archive
readiness refuses a Change that still holds an unfinished task. The adoption is the film's
acceptance: the trial copy `fused-picture/move-044/preview-044-ch1-5` runs `narrate:zh` against
the released tag, and its log and the byte comparison of the rebuilt outputs are kept in the
film's evidence folder. What this Change proves is unchanged — the independent review's finding
3, the two tests tasks 2.1 and 2.2 name, and the gates above. Moved on 6 December 2026; the
task's words, its object and its acceptance are as they were, and no other task changed.
