## Why

A record of the owner's hearing settles a line for one take, named by its audio's SHA-256 (`narration/hearings.py:114-122` at `34817587`). When a narration makes the take's segment anew, it makes every thought of that segment anew, and on a newer voice library a thought made again from its unchanged request can come out with other bytes. The record then names a take that is no longer selected, the selection refuses it, and the thought stops the narration until the owner hears again. Between the fused film's copies on 0.35.0 and on 0.41.0, 7 of its 16 records went stale, all 7 this way, each on a thought whose own request stood against a request that the copy on 0.41.0 planned: the owner heard three of them again, zh 27.6 and 27.7 and en 28.3; zh 02.10 settled on a new take; and the three of `clarity`, a line the film does not declare, were removed as void ([S1], [S3], [S8]). The engine's queue holds the case as row 6ad [S2].

## What Changes

The end state: a record of hearing and the take it settles stay bound by the take's bytes, a narration that makes a heard thought's segment anew keeps that take where the thought's own request stands, and a take made anew passes only on a hearing of its own audio, named before and after the narration that makes it.

- **A heard take is kept.** When a narration makes a segment anew, each thought whose take a record of hearing names keeps that take's bytes, where its own request is unchanged but for its segment's fingerprint and the pronunciation part's digest and its recording stands with the record's audio: the recording is placed at the thought's new name with its receipt restated, as the carry restates a take, and the narration reuses it and makes the segment's other thoughts. Each record then stands or lapses by its own rule, a record of `readings` by the readings Change's.
- **The dry run and the plan name it.** The synthesis's dry run names each thought it keeps, and row 6y's plan names a record whose take is kept as `kept`.
- **A record follows no new audio.** A thought whose own request changed is made anew, and its record is named by the plan and refused by the selection, as today.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `narration-convergence`: a narration keeps a heard take whose own request stands when it makes the take's segment anew; the plan names the record of such a take as kept.

## Impact

- **Engine:** `narration/carry.py` (`keeps` and `kept`, and the one comparison of a thought's own request); `narration/thought_groups.py` (`holds_request`, the reuse's check of a thought's receipt answering yes or no, which that comparison asks, and `thought_stem`, the rule that names a thought's files); `narration/synthesis.py` (`narrate`, which calls it beside `carry.carried`) and row 6y's `narration/jobs.py` (`state`, which names the kept thoughts for the dry run); `narration/hearings.py` (`ahead`) and `narration/admission.py` (`foreseen`), both of row 6y; the plan's help in row 6y's `graph/cli.py`.
- **Tests:** `tests/narration/test_heard_kept.py`, new; `tests/narration/test_selection.py` and `tests/graph/test_foreseen.py`, for `ahead` and the plan; `tests/narration/test_synthesis.py`, which compares `jobs.state` with the dry run.
- **Documentation:** `CHANGELOG.md` under `Unreleased`, `Changed`; the plan's and the dry run's paragraphs in `docs/verbs.md`.
- **Films** (design decision 4): every record of the films' current copies names its selected take, so no record, recording or verdict changes on adoption. At the next narration that makes a heard thought's segment anew with its request unchanged, the thought keeps the bytes the owner heard, where today it is made anew.
- **Release:** in 0.44.0, last of the drafts placed there (design decision 5); not breaking.

Owner: the engine's maintainer, who chose option 2 of design decision 1 under delegation.

## Sources

Numbered as in the design.
