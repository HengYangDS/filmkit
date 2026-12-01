## Why

When an edit leaves two retakes of one text bound to one thought, it loses one and names neither. `rebind` moves each retake of a changed segment to the one thought that still says its text, and writes the second over the first where two meet there (`narration/retakes.py:211-212` at the lane's head `10d962f1`). Reproduced at `6951c16d`, where those lines stand alike [S2]: segment 05 says `甲句。` twice, seeds 7 and 5 retaking its two thoughts. An edit of 05.1 reports no release and leaves seed 5 alone in the cast; seed 7 is named nowhere. An edit of 05.2 instead moves seed 5, auditioned on 05.2, onto 05.1, and seed 7 is lost the same way. `filmkit edit --edits` on a copy of the sample gives the same, as a dry run and applied. The engine's queue holds it as row 6z [S1].

## What Changes

The end state: no edit loses a retake silently. Each retake that no longer binds its thought is released and named once in the edit's report, and a retake stays only on the thought whose text and speech it was auditioned on, as the rule reads which thoughts the edit left.

- **A retake stays on its own thought.** `rebind` reads the segment's thoughts before the edit and after it. A thought the edit left keeps its retake: where the segment keeps its number of thoughts, the thought that says the same text at its index; where the number changes, each thought before the first changed thought and after the last, at its index moved by the thoughts added or removed.
- **A retake of a changed thought follows its exact text only to a thought the edit wrote**, the one such thought that says it, and only where no other retake follows there too; every other retake is released. No two retakes meet on one thought, and none moves onto a thought the rule reads as left by the edit.
- **Each retake is named once, by its own index.** The edit gives, for each segment it changed, the index before the edit of each retake it kept; the release of retakes that no longer bind their thought's speech names such a retake by that index, in place of the first retake of the former cast that is equal to it in every field.
- **What stays:** a segment whose thoughts each say a text of their own before the edit and after it gives every retake the outcome it gets today, and every film's segments say each text once today [S5]; an edit of marks alone, the one rule of a retake that no longer binds its thought's speech, the convergence's release, and the report's keys and form.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `script-edits`: an edit keeps each retake on its own thought or releases it, and its report names each retake once.

## Impact

- **Engine:** `narration/retakes.py` (`rebind` reads the thoughts before and after the edit; `_left`, new, gives the thoughts the edit left); `narration/script_edits.py` (`edit` and `_write_segment` give the edit's moves, and `_release_retakes` names a moved retake by them; the module's docstring and `edit`'s name the rule in place of restating it).
- **Tests:** `tests/narration/test_script_edits.py`, one test of five cases: the reproduction's two, an edit of a third thought, and two of retakes alike in every field; `tests/narration/test_retakes.py`, the rule's cases beside its existing test, which takes the thoughts before the edit and holds a rewrite that swaps two thoughts.
- **Documentation:** `docs/verbs.md` (the paragraph on the edit's report); `CHANGELOG.md` under `Unreleased`, `Fixed`.
- **Films** (design decision 5): no output byte, record or verdict of any film changes on adoption, and no segment of any film read says one text in two of its thoughts or holds two retakes of one text [S5]. A film's next edit of a segment can give a retake another outcome than today's: a retake whose text the edit makes said twice stays on its own thought where today's rule releases it; and a rewrite that removes, adds or swaps thoughts can leave a retake on a thought that says its text but is not its own, a residual the probe measured at 45 and 40 retakes over its segments that said every text once before the edit (design decision 5, Risks).
- **Release:** 0.42.0, built on a later head than `10d962f1` (decision 6), on which `derive-each-segments-spoken-text` (row 6v) has landed, carrying its lines; not breaking.

Owner: the engine's maintainer.

## Sources

Numbered as in the design.
