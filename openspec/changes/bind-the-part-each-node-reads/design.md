## Context

The findings this Change answers [S1], read again at its base `ee03ad7` (0.36.0). Its draft was written on `5462d65` (0.34.2); of the sites the draft cited, two moved with 0.35.0's `measure-balance-on-content`, named below, and every other stands at the same line.

- **The cast and the source check (item 1).** The source check binds every edition's cast whole (`cast_<code>`, `graph/bindings.py:127`); every heavy and GPU node waits for it (`CHECKED`, `graph/chain.py:177`, applied at `:428-431`, which stood at `:419-421` on `5462d65`); and the convergence binds its chosen seeds into the cast's `retakes` (`bind`, `narration/candidates.py:96-108`; `bind_proposals`, `narration/retakes.py:103`). So narrating one edition makes the check stale, and every other edition's narration not ready until the check runs again. Of a cast, the check reads what its loader reads: `placement_problems` reads the withdrawn `reference_audio` and the recordings the `derivation` cites (`declared_sources.py:259` and `:278`; `cited_recordings` at `:201`), and `withdrawn_problems` reads each key the engine has withdrawn from a cast (`declared_sources.py:173`, through `withdrawn.keys("cast")`). The draft named `reference_audio` alone among those keys.
- **The script and the narration (item 5).** The narration and the selection bind each script whole (`sources`, `graph/bindings.py:93-103`; `narrate` and `select`, `graph/chain.py:190-198`). Marking an anchor changes a segment's `anchored_groups` alone, its `utterance_groups` and `text` being filled from them without the marks (`narration/anchors.py:3-12`). Of a script, the narration, its convergence and the selection read its `voice_performance` and its segments' `id`, `text`, `spoken_text` and `utterance_groups`, by a search of `src/filmkit/narration` at `ee03ad7`: `synthesis.py` (`load_request`, `speech_plan`), `selection.py` (`select`), `judgment.py` (`bench`, `held`, `holds_script`, `checked`, `gate_refused`), `judge.py` (`gate_of`, `current`), `converge.py` (`round_of`), `candidates.py` (`bind`), `audition.py`, `fitting.py` (`declared`, `read`), and through them `retakes.py` and `thought_groups.py`. The marks and the chapters are read by the assembly (`soundtrack/assembly.py:575-576`, `:605-610` and `:636`), the caption refresh (`captions/refresh.py:141-146` and `:156`), the stages (`picture/rendering.py:112-113`) and the picture gate (`picture/gates.py:489`, which stood at `:448` on `5462d65`).
- **The refresh asks its own question of a script.** `captions/refresh.py`'s `narration_source` (`:70-83`) keeps of a script all but what the assembly writes, the chapter values the engine derives, the caption phrases and timing, the visual events and the anchor marks; a segment's `chapter`, `title`, `source_sections` and `concepts` are among what it keeps. The refresh adopts an edit as a presentation revision, keeping the soundtrack, when that projection is unchanged (`:165`).
- **The picture and the narration (item 8, its second part).** The check binds every file under `picture/` (`checked_words`, `graph/bindings.py:106-115`), since it judges the picture's reads of anchors; every heavy and GPU node waits for it, so an edit of the picture leaves the narration waiting for a check of something the narration does not read. A wait orders and gates and binds none of the gate's bytes (`Wait`, `graph/nodes.py:50-56`); it holds while the gate is not fresh (`graph/plan.py:451-456`).
- **One part of a file is already bound:** a top-level table of the declaration, stated at `<file>#<table>` by the digest of its canonical JSON (`DeclarationTable`, `graph/records.py:153-160`; `build-a-film-by-its-verbs`, decision 12), which the check of what each run opens takes as a read of the declaration (`graph/opens.py:425` and `:441-453`).
- **What follows an edit of marks alone:** the assembly reads the whole script and runs again, light; the caption refresh rebinds the selection's own record to the current script (`_rebound_selection`, `captions/refresh.py:124-134`), so the verifier's comparison of the selection's `script_sha256` (`delivery/verification.py:100`) holds without the selection running again; and staging compares the assembly's script digest, which the new assembly states (`picture/rendering.py:122`).
- **The graph tests and the sample's build (item 12).** Loading the engine's table over the sample in place reads each edition's uncaptioned receipt below the sample's `build/` (`bindings.derived_uncaptioned`), and the plan reads each node's record there (`plan.standing`). A guard over `tests/graph`, run before task 3.3's fix, found 34 tests that open such a path, 31 of them in `test_plan.py`, `test_build_schedule.py`, `test_nodes.py`, `test_cli.py` and `test_verify.py` and 3 in `test_opens.py`; each passes in a checkout with no built sample.

Sources: [S1] the engine maintainer's record of the findings met on filmkit 0.34.0 (`engine-findings-0.34.0.md`, local evidence), items 1, 5, 8 and 12; every line cited here is the engine's at `ee03ad7`, read on 28 November 2026, and at `5462d65` where it moved.

## Goals / Non-Goals

**Goals:**

- A GPU narration pass follows an edit of what the narration reads, and only such an edit: a script's spoken part, its edition's cast, pronunciation, reference and readings, and the declaration's tables it reads.
- One statement of what each node reads of a source, read by the node's owner and bound by its record.
- Every film's declarations and delivered bytes stay as they are.

**Non-Goals:**

- **Keyed outputs, the owners' own bindings and the verifier's re-asks:** `key-outputs-by-their-inputs`, which follows this Change and takes it as its base.
- **The seeds' place:** they stay in the cast (decision 2).
- **Freshness of the narration by thought:** the narration stays one node an edition.

## Decisions

### 1. A part of a source is an input

- **Options:** (i) a named part of a JSON source as an input, stated at `<file>#<part>` by the digest of the part's canonical JSON, the owner reading the source through the part's one function; (ii) a list of fields per node in the table, which no owner reads; (iii) a binding by presence.
- **Chosen:** (i). It is the mechanism the declaration's tables already use, so `DeclarationTable` becomes one kind of part; and because the owner reads through the same function the node binds, what a node binds and what it reads are one statement, which (ii) cannot keep. (iii) binds too little: the loader reads fields of a cast, and a presence binding would leave the check fresh when a cast's `derivation` changes.
- **Applies to:**
  - `graph/records.py`: `Part(path, name)`, each named part registered once with its function (`records.parts`): `cast-loaded`, a cast's `derivation` and each key the engine has withdrawn from a cast (`declared_sources.cast_loaded`); `spoken`, a script's `voice_performance` and its segments' `id`, `text`, `spoken_text` and `utterance_groups` (`pronunciation.spoken`); every other name is a table of the declaration. A field the source lacks is left out of the part, so adding or removing it is a change; a source that holds no JSON object is stated by its whole digest.
  - The owners read through the parts: the loader reads a cast through `cast_loaded` (`declared_sources._cast`, in `placement_problems` and `withdrawn_problems`); the narration's, the convergence's and the selection's readers read a script through `pronunciation.read_spoken`.
  - `graph/bindings.py`: `checked` binds each `cast_<code>` as `cast-loaded`; `sources` binds `script` as `spoken` for `narrate` and `select`, with the cast whole, whose seeds they read; `authored` binds the script and the cast whole for `assemble` and `refresh-captions`. The stages and `check-picture` keep their owners' bindings of the whole script.
  - `graph/opens.py` takes a read of a file a part of which the node declares as a read of that part, as it takes a read of the declaration for a declared table.
- **Decided by:** the engine's maintainer, on 26 November 2026 in the draft of this Change, and in the form above on 28 November 2026, at the 0.36.0 head.

### 2. The seeds stay in the cast

- **Rests on:** item 1 named two candidates: (a) the convergence writing its chosen seeds to a tracked file of their own beside the cast, so that the cast stays a source only its author writes; (b) the check binding only what it reads of a cast.
- **Chosen:** (b), by decision 1's part. Decision 1 answers items 1 and 5 by one mechanism and changes no film's file. (a) would change the layout of every film's cast and migrate every film, `script_edits` rebinding retakes into the new file (`narration/script_edits.py:145-152`); the check would still bind whole casts and go stale on any author's edit of a cast that its loader does not read; and item 5 would stand. (a) stays open should the owner want the seeds out of the cast for another reason.
- **Decided by:** the engine's maintainer, on 26 November 2026, under the owner's delegation, for the reasons above.

### 3. A wait on the source check holds through what the node reads

- **Chosen:** a wait on the film-wide `check` holds a node while a reason of the check's own is other than a changed input (its run refused, it has no record, it names another engine), or while the check is stale by a changed input that the node reads anew: an input that overlaps a place the node binds, where the node's last whole run did not pass, stated that place otherwise than the node declares it now, or where a reason of the node's own names the input. The renders and the picture gate read the picture, so an edit of it holds them; the narration reads none of it and stays ready. The waits on an edition's own gates hold while the gate is not fresh, as before.
- **Why:** it is decision 1's rule, each node depending on what it reads, applied to the one film-wide gate, whose questions span every source. A refused check holds every node that waits for it, since which question refused is its verdict's to say. The node's own record decides whether it reads a changed input anew: a narration whose whole run passed over the script's spoken part, with that part unchanged, takes the check's change to the script's marks as nothing new to it.
- **Applies to:** `graph/plan.py` (`holds` and `reads_anew`).
- **Decided by:** the engine's maintainer, on 26 November 2026; built on 28 November 2026.

### 4. The scenarios of `narration-convergence`

- **Rests on:** the scenario "A retake before the source check" (spec lines 612 to 615, the same at `ee03ad7` as at `5462d65`) says that a cast edited for a retake refuses the narration until the check runs again; the scenario "A chapter's title" says that a retitled chapter makes the narration stale.
- **Chosen:** under decision 1 an edit of a cast's `retakes` leaves the check fresh, since the loader reads no retake, and a chapter's title is outside the script's spoken part. Both requirements keep their text. "A retake before the source check" edits the script's words, which the check and the narration both read, and a second scenario states that a seed bound into one edition's cast leaves every other edition's narration ready. "A chapter's title" keeps its name and states the narration fresh, and a scenario on the pause policy, which the narration reads and no take's request covers, states the stale case.
- **Decided by:** the engine's maintainer, on 28 November 2026.

### 5. The refresh keeps its own question of a script

- **Rests on:** the draft made `captions/refresh.py`'s `narration_source` the `spoken` part, so that the refresh would adopt as presentation every edit outside that part, a segment's chapter among them.
- **Chosen:** the refresh keeps `narration_source`. A presentation revision keeps the assembled soundtrack, and the soundtrack rests on more of a script than the narration reads: the assembly levels each chapter by its segments' `chapter` (`soundtrack/clip_levels.py:43-59`, `soundtrack/assembly.py:605-610`) and lays a chapter's pause where a segment's `chapter` differs from the one before (`soundtrack/pauses.py:167`). An edit of a segment's chapter asks for a new assembly, which the refresh's projection keeps asking for. The refresh and the narration ask different questions of a script, each of its own owner.
- **Decided by:** the engine's maintainer, on 28 November 2026, in building this Change; the draft's task on `tests/captions/test_refresh.py` goes with it.

### 6. A table of the declaration keeps its record path

- **Chosen:** a table is stated at `<declaration>#<table>`, as 0.36.0 states it, and a registered part at `<file>#<part>`; a name registered in `records.parts` is a part of its source, and every other name a table.
- **Why:** a record written by 0.36.0 stays valid over the declaration's tables, so a film's first plan on this release calls stale only the nodes whose bindings changed (decision 1). The draft named a table's part `table:<name>`, which would have restated every table's path in every record.
- **Decided by:** the engine's maintainer, on 28 November 2026.

### 7. The graph tests read an unbuilt sample

- **Rests on:** finding 12 named two ways: stand in the record each node is read from in the tests that judge by stand-ins, or point the sample's root at a temporary copy; and a test that fails when a test of `tests/graph` opens a path below `examples/*/build/`.
- **Chosen:** every test of `tests/graph` reads the sample from one copy of its tracked sources, made once for the test run, the film's root until the test names another (`reads_what_it_builds`, `tests/graph/conftest.py`), and an audit hook notes each path below a sample's `build/` that a test opens or lists; a test that opened one, or left a `build/` in the copy, fails. The 34 tests the guard found read the sample's build through the table's load and the plan, beyond the stand-in judgments: one copy answers them all, and the hook holds every later test to it.
- **Why one copy for the run:** the tests that read the sample in place write nothing there, which the check for a `build/` in the copy holds, so one copy of the sample's 2.1 MB serves them all; a test that builds makes its own copy, as before.
- **Decided by:** the engine's maintainer, on 28 November 2026.

## Risks / Trade-offs

- [The `spoken` part misses a field the narration reads, and a narration stays fresh over a change] → the narration's, the convergence's and the selection's readers read a script through `read_spoken` alone, so a field outside the part reaches none of them; `git grep` holds that the other readers of a script below `src/filmkit/narration` are the anchors' and the readings' checks and reports (`anchors.py`, `readings.py`) and the script's editor (`script_edits.py`).
- [The check of what each run opens sees a read of the whole script where the narration reads its part] → decision 1's one function bounds what the narration reads; the check still fails a read of any file the node does not declare.
- [The convergence's closing count reads the script whole] → it asks the assembly's own count (`fitting.read`, `soundtrack/fit.py`), which reads the chapters, and writes its answer to the convergence's record beside the receipt, which no node binds; the assembly binds the whole script and counts again when it runs.
- [The judgment's and the convergence's records state the whole script's digest] → each states what it was made from, and no reader compares it with the script as it stands; the plan judges the narration by its run record.
- [Nodes after the narration run after an edit of marks] → the assembly, the refresh and the gates run, all light but the picture gate, which reads the marks.
- [A table of the declaration and a registered part share a name] → the declaration's tables are the keys of the film's schema, and a part takes a name no table holds: `spoken` and `cast-loaded` today.

## Migration Plan

Released as 0.37.0, before `key-outputs-by-their-inputs` and `preview-a-stretch`. A film adopting it changes nothing it tracks. Its records state the script and the casts whole, so its first plan on this release calls `check`, `narrate` and `select` stale once, each by the inputs its way now declares: one light check, and one narration an edition that reuses every take whose request stands and synthesizes nothing new. To roll back, a film pins 0.36.0.
