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

PENDING
