## Why

A run writes its outputs over the ones the last run left at the same place. So a rebuild destroys what a review round reads unless a person sets the round's films aside first; an interrupted build, undone, renders again, 190 to 220 s a UHD picture [S4]; and places that two nodes write need R2a's declared writers, 142 lines of the plan, which run nodes again for equal bytes [S2, S3]. The gates and the selection also bind more of the declaration than they read, so one hearing renders every picture again (row 6r) [S3]. The derivation's rule answers all of these: outputs below a folder named by their inputs, never overwritten [S1, §5.1], which the owner adopted (his record, D-37) [S5]. It is the condition for R3, R4 and R6 [S1, §5.7].

## What Changes

- **Each node binds the part of the declaration it reads.** The gates' records no longer bind the declaration whole; of the narration table, `select` binds the flow, the terms and its edition's hearings, `assemble` the flow and the terms, and `check-sound` its edition's hearings where it holds thoughts to a line (row 6r). A hearing leaves every picture fresh. `filmkit preview` holds the tables the picture gate binds.
- **The verifier asks only what no record states.** `filmkit verify --technical-only` and a release keep the content checks and drop the custody comparisons that the record check, which runs first, already holds.
- **One writer a place.** The caption refresh, which adds nothing after an assembly, retires with its node `refresh-captions`; `package-film` writes the viewing package, so `package-metadata` leaves the table; a film-wide node `entry` writes the entry page. R2a's declared writers retire. A re-recording of one edition no longer packages the other again.
- **The delivered set is laid out each time it is read.** A delivery clones the members from their places into its work folder, and a review round into its own folder below `build/artifacts`, kept while the round is open, as a release stages its assets; the prompts name a round's films there, and the records and sound they cite through a new field, `{outputs}`.
- **Outputs below a folder of their key.** A run writes each output at its place of today with `<node>/<key>/` before the last part, the key a digest of the run's inputs, way, engine and pins. Outside a run a place resolves to where its writer's standing record states it, else to its place of today. The narration's takes and caches stay where they stand. An input another node wrote is judged by that node's record. After a successful build after which every node is fresh, each node of its closure keeps only what its standing record and an open round name.
- **A kept key is adopted.** A stale node whose inputs give a key that a refused or interrupted build left, with a passing record and outputs that hash to it, is made fresh without running; the plan states it `kept`.
- **The set-aside retires** with the guard on `assemble` and `package-film`'s refusal of a bound package; `narrate --skip-generation` retires.
- **Tests first** for each slice, failing on the base and passing after.

**Breaking:** the nodes `refresh-captions` and `package-metadata`, `filmkit review set-aside` and `narrate --skip-generation` leave; the node `entry` joins; `filmkit plan --json` gains the state `kept`, ready and no work that will run; every output below `build/` moves into its key folder; the loader refuses a prompt line that names a place below `build/artifacts` or `build/evidence`, so each film rewrites those lines to cite `{outputs}`. A film compares its rebuild with its last delivery under its own reproduction standard, as at earlier adoptions; evidence records change once (design, Migration Plan).

Out of scope: the picture gate's own record of its inputs and the picture owners' comparisons, which R3 replaces; the selection's and assembly's bindings and the pruning of takes, which R4's lock replaces; findings and exceptions in the run record (R3); the browser tools' exit rule and pin, queue row 8b.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `run-records`: one writer a place, the order from places; outputs below a folder of their key and places resolved through the standing record; the narration's stores; an input another node wrote judged by its writer's record; a successful build's cleanup; a kept key adopted; the narration table bound by the part each node reads, and no gate's record bound to the declaration whole; freshness, the run record, a build's targets, a gate's refusal, the tables, verification and the partial record restated without declared writers, the set-aside or a narration of its checks alone.
- `review-rounds`: the set-aside retired; a round lays out its members and names its outputs by `{outputs}`; a round prepared again only while its prompts name the current films; `{editions}` names the round's folder of delivered files.
- `film-package`: a delivery lays out its members from their places; a release recorded on a build whose entry page has one writer, `entry`.
- `narration-anchors`: the assembly alone adopts a change of anchors.
- `caption-text`: the assembly alone writes the cues, the documents and the caption record.
- `narration-convergence`: no narration of its checks alone.
- `film-engine`: the loader refuses a prompt line that names an output's place; the crash rule's scenario names no task of this Change.

## Impact

- **Engine:** `graph/places.py` (new: the key, the place rule, resolution, the cleanup); `graph/` (`bindings.py`, `chain.py`, `nodes.py`, `plan.py`, `records.py`, `runs.py`, `build.py`, `cli.py`); `production.py`; `declared_sources.py`; `delivery/` (`folder.py`, `packaging.py`, `player.py`, `verification.py`, `reproduction.py`, `release.py`); `review/` (`endings.py`, `measurement.py`, `prompts.py`, `round.py`); `soundtrack/assembly.py`, `soundtrack/gates.py`, `narration/narrate.py`, `narration/anchors.py`, `picture/gates.py`, `picture/preview.py`, `picture/rendering.py`, `picture/repair.py`; deleted `captions/refresh.py` and `review/set_aside.py`. Sizes by slice in the design.
- **Tests:** new `tests/graph/test_places.py` and `tests/graph/test_keep.py`; the writers' scenarios of `tests/graph/`, `tests/captions/test_refresh.py` and `tests/review/test_set_aside.py` go; the tests that assert a recorded path take its key folder.
- **Films:** a film adopts by rewriting the prompt lines that name an output's place, recording or replacing an open round, and rebuilding; its first successful build after which every node is fresh removes its outputs of today's places; it stops running the set-aside.
- **Kit:** after this Change no engine verb sets a build aside, so the kit's set-aside step has nothing to call.
- **Documentation:** `docs/verbs.md` (the review verb), `docs/film-layout.md` (the prompt's fields), `CHANGELOG.md`.
- **Release:** filmkit 0.42.0, after 0.41.0; R3, R4 and R6 follow.

Owner of the Change: the engine's maintainer.

## Sources

Numbered as in the design.
