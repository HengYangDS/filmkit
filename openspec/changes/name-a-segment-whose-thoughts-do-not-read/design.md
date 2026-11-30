## Context

The engine at `fd7388bb` (tag `v0.40.0`), read on 30 November 2026 [S2]. Paths are below `src/filmkit/` unless named otherwise, and lines are at `fd7388bb`. Of the files this design cites, the 0.41.0 lane at its head `57c3b0f9` has changed `CHANGELOG.md` and `tests/conftest.py`, whose `copied` now stands at `:311`; its open Change `run-the-cmudict-test-in-every-proof` [S8] adds `filmkit supply source`, which this Change's tasks run. This Change rests on `name-each-pronunciation-fault-once` [S6], as decision 2 states; task 1.1 reads every site again at the lane's base.

- **A segment's thoughts.** A segment is narrated as its authored thoughts: `authored_groups` (`narration/thought_groups.py:94-110`) returns `utterance_groups` where they are a list of two or more texts with words that join to the segment's text and each ends a sentence, and raises `ValueError("Utterance groups require exact text and complete thought endings")` otherwise, naming no segment; a segment that states no text raises a `KeyError` there (`:105`). `native_utterance_plan` (`narration/pronunciation.py:278-287`) reads them, derives each thought's spoken text through `pronunciation_text` (`:213-221`), and raises a `ValueError` where their spoken texts do not join to the segment's `spoken_text` (`:284-286`), or a `KeyError` where the segment states none. At the tag the same call also raises, for every segment, a rule's fault: `_normalized`'s three refusals of a rule (`:228-241`) are `ValueError`s, and a part without `normalization` a `KeyError` (`:216`). Narration reads the same plan (`narration/synthesis.py:281`), the judgment the same thoughts (`narration/judgment.py:226`, through `readings.edition_thoughts`, `narration/readings.py:315-321`). `filmkit edit` fills a segment's text and spoken text from its thoughts where they change (`narration/script_edits.py:189-195`); a segment whose thoughts it does not change keeps its spoken text.
- **Which questions read them.** `concepts` (`check.py:326`) reads them in `declarations` (`concepts.py:382`), in `edition_places` (`:315-334`, each thought a place named as `en 01.2`) and in `unnumbered` (`:457`, `:462`, each clause named by its thought, as `01.2`), and catches `ConceptError` and `SourceError` alone; `register` (`check.py:333`) reads `concepts.places` and catches `ConceptError` alone (`register/__init__.py:400-403`); `readings` (`check.py:334-338`) reads the plan of every segment (`narration/readings.py:452`) and catches `ReadingError` alone. An error of another class ends `check.asked` without a verdict (`check.py:297-304`, `:376-398`).
- **What an exception names.** A register exception names its place as the check names it, and excuses a form there (`film.py:606-641`); the register judges it stale where no place of that name holds its text (`register/__init__.py:368-385`, `:408-417`). A number exception names a thought, as `01.2`, and is stale where no clause of that thought is flagged (`concepts.py:483-499`).
- **What the anchors' rules name.** For a segment that holds `anchored_groups`, `segment_anchors` names, in one line, plain thoughts or a text that are not the anchored thoughts without their marks (`narration/anchors.py:172-178`): "`en 01`: its utterance_groups and text are not its anchored_groups without marks; …, so change its words with `filmkit edit`". Wherever this condition fails, the plain thoughts fail to join to the text or are not the anchored ones; where it holds, the thoughts join to the text, and only their count, a thought without words or a thought's ending can break `authored_groups`. The check asks these rules under `anchors` (`check.py:344`); the picture reads (`check.py:348-352`) derive each edition's timeline from its script and place its anchors through the same `require` (`narration/anchors.py:234-242`, `picture/anchor_reads.py:90-96`), and the check takes the `AnchorError` there as the findings of `picture_reads`. The derived timeline reads each segment's thoughts, or else its text with no default (`narration/anchors.py:283`), so a segment that states neither ends the check with a `KeyError`, which no question catches. `anchor_reads.check` reports, beside its verdict, the scenes of each edition it could not judge, `not_judged`, and the editions whose composition does not load, `not_loaded`, each with its error's one line (`picture/anchor_reads.py:57-87`).
- **What the probe met** [S4], each question asked as `check.words` asks it, on copies of the sample (every segment of which marks anchors) at `fd7388bb`:

  | Input                                                                                | `concepts`, `register`, `readings` | `anchors`     | `picture_reads`                               | `check.asked` |
  | ------------------------------------------------------------------------------------ | ---------------------------------- | ------------- | --------------------------------------------- | ------------- |
  | `en` segment 01's text gains " recording" after its last thought                     | each escapes, `ValueError`         | names `en 01` | names `en 01`, the same two lines             | no verdict    |
  | its last thought loses its full stop in its anchored and plain thoughts and its text | each escapes, `ValueError`         | nothing       | nothing                                       | no verdict    |
  | as the first, the segment's anchored thoughts removed                                | each escapes, `ValueError`         | nothing       | the eight anchors its picture reads, unmarked | no verdict    |
  | the English normalization respells "soundtrack", no spoken text derived again        | `readings` escapes, `ValueError`   | nothing       | nothing                                       | no verdict    |

- **The drafts before this one.** The draft of `check-the-readings-at-check` first named such a segment from `readings.check` alone; its reader showed `concepts` and `register` escape first and that a catch there would also take a rule's fault as a segment's; the draft withdrew it and left it to this row [S3].

## Goals / Non-Goals

**Goals:**

- `filmkit check` reaches its verdict for any segment a script holds as an object with an id.
- Each segment whose thoughts do not read named once, with its edition, its id and each rule it breaks.
- Every word a viewer meets judged by `concepts` and `register`, whether or not its segment's thoughts read, and every exception read where it stands.
- Every film's output bytes kept.

**Non-Goals:**

- A verb that derives a segment's spoken text again where its thoughts did not change (Open Question 1).
- A script whose segments are not objects with an id: the form of a script is where a later Change joins, beside `name-each-pronunciation-fault-once`'s form of a pronunciation; the engine's maintainer opens a queue row for it at the planning of the release after 0.41.0.
- A script without derived copies of its text: `text`, `utterance_groups` beside `anchored_groups`, and `spoken_text` are each filled from another field, and a check holds them to it; a later Change that removed them would join at `authored_groups` and `native_utterance_plan`.

## Decisions

The drafter took these decisions on 30 November 2026 for the engine's maintainer, who confirms or changes them when the Change opens in the 0.41.0 lane.

### 1. The owners of a segment's rules name the segment and each rule it breaks

- **Options:** (a) the two functions that hold a segment's thoughts to its fields raise `ThoughtsError`, a `ValueError`, naming the segment by its id and every rule it breaks; (b) each question catches `ValueError` and words its own line; (c) the loader names the segment.
- **Chosen:** (a). Each line reads "segment `<id>`: " and then each rule broken, joined by "; ".
  - `authored_groups`, the owner of the thoughts' rules: "it states no text", "its utterance_groups are not a list of two or more texts with words", "its utterance_groups do not join to its text", "its thought `<n>` ends no sentence".
  - `native_utterance_plan`, the owner of the spoken text's rule: "it states no spoken_text", or "its spoken_text is not `<derived>`, which its edition's normalization gives its thoughts". Where the thoughts do not read, it adds "it states no spoken_text" to the line of `authored_groups` for a segment that states none; the second rule compares the spoken text with the thoughts', and is judged once they read.
- **Reason:** each rule has one owner, which narration reads too; a `ValueError` keeps every caller that catches one today (`narration/thought_groups.py:426-430`). (b) states each rule in three questions, and a catch of `ValueError` there takes a normalization rule's fault for a segment's (the reader's second gap [S3]); (c) refuses before any work in every command (`film.py:876-881`), `filmkit edit` among them, which is how an anchored segment's words change. The line on a spoken text states the one its thoughts are given, since no verb writes it (Open Question 1).
- **Scope:** every reader of a segment's thoughts and of its plan.

### 2. The question `readings` names it, once, under its edition

- **Options:** (a) `readings`; (b) `anchors`; (c) a question of its own.
- **Chosen:** (a). `readings.check` reads each segment's plan as `edition_thoughts` does, catches `ThoughtsError` alone, and gathers its line for each segment whose plan does not read. Where any segment does not read, the question names those segments, all at once, and nothing more of the edition, which it judges once they read, as it names a refused pronunciation and nothing more (`narration/readings.py:448-451`). Where `anchors` names every such segment (decision 3), it names nothing. Either way it returns at once, writing no plan, its report holding the edition and its pronunciation's path alone, as `name-each-pronunciation-fault-once` returns for a pronunciation the loader names.
- **Reason:** `readings` reads each edition's thoughts as narration plans them, and it alone reads the pronunciation that the spoken text needs; (b) asks the rules of marks, and a segment that marks none has none (`narration/anchors.py:187-198`); (c) adds a key to every film's verdict for a fault that narration's own plan defines.
- **Depends on:** `name-each-pronunciation-fault-once`, in substance. Its form refuses a rule's fault and a part without `normalization` in `pronunciation()`, before `readings.check` reads any thought (its decision 2; `narration/readings.py:448-451`); until then the plan of every segment raises the rule's fault, and a catch of `ValueError` there would name it once for each segment. With that form, the plan raises only the segment's own `ThoughtsError`.
- **Scope:** `readings.check`; `edition_thoughts`, which narration's judgment reads, still raises at the first segment.

### 3. A segment that marks anchors is named by `anchors` alone

- **Chosen:** one predicate of `narration/anchors.py` says whether an anchored segment's plain thoughts and text are its anchored thoughts without their marks; `segment_anchors` reads it for its line, and `readings.check` names nothing of a segment for which it fails.
- **Reason:** where that condition fails, `anchors` names the segment, and a `ThoughtsError` of the same segment would name the same hand edit again (Context); where it holds, only a thought's count, a thought without words or a thought's ending can break `authored_groups`, and `readings` names it. One predicate states the condition once.
- **Scope:** segments that hold `anchored_groups`; the anchors' rules and their words stay.

### 4. `concepts` and `register` judge such a segment's words as one place

- **Options:** (a) a segment whose thoughts do not read is read as one place, its text; (b) the two questions are not asked of an edition with such a segment, each saying why.
- **Chosen:** (a).
  - One function beside `authored_groups`, `segment_words(section)`, gives a segment's words: its thoughts where `authored_groups` reads them, its text as one where it raises `ThoughtsError` and the segment states a text, and none where it states no text, which then has no place. `concepts.thoughts(segment)` reads it and names each place, and the derived timeline reads it too (decision 5), so that the check judges and the picture is drawn over the same words. `edition_places` names the place of such a segment by the segment, as `en 01`, and of each thought that reads by its number, as today; `declarations` reads each segment's text, which is its thoughts joined wherever they read, and asks no segment that states no text to say its concepts, since `readings` names it; `unnumbered` names such a segment's clauses by the segment, as `01`.
  - An exception that names a thought of such a segment is read at the segment's place: one function of `concepts.py` gives the place that stands for a thought's name, the thought's own where its segment's thoughts read and the segment's where they do not. `register` reads it for an exception's place, so a register exception at `en 01.2` excuses its form within segment 01's text and is stale only where that text does not hold it; `number_parity` reads it for an exception's thought, so a number exception at `01.2` excuses its term in segment 01's clauses.
- **Reason:** every word a viewer meets is judged, every exception is read where it stands, and the segment's fault is named once (decisions 2 and 3); (b) names one fault in three questions and judges none of the edition's words. Without the second item, an exception at a thought of such a segment would make `register` name the excused form and the exception as stale, and `concepts` the number exception, naming the segment's fault twice more. No film declares such an exception today [S4], so no film's verdict changes.
- **Scope:** `concepts.py` and `register/__init__.py`.

### 5. `picture_reads` names nothing that `anchors` names

- **Chosen:** where the check asks the picture reads (`anchor_reads.check(rules=False)`, its one caller, `check.py:350`), an edition whose script breaks its anchors' rules is not drawn and stands under `not_loaded` with "its script breaks its anchors' rules, which the question anchors names"; the other edition is drawn and judged. `not_loaded` then holds each edition whose picture is not drawn, its composition not loading or its script breaking its anchors' rules, and the docstrings of `anchor_reads.check` and of `check.py`'s entry `picture_reads` say so.
- **Reason:** today the same refusal stands word for word under both questions (Context), and the picture of an edition whose anchors break cannot be placed; a picture that does not load is reported so already (film-engine's scenario "A picture that does not load"), and a new key would add to every verdict for the same state.
- **And:** the derived timeline reads each segment's words as `segment_words` gives them (decision 4; `narration/anchors.py:283`), a segment that states no text as an empty text, and its docstring says so (`:28-32`), so that such a segment, which `readings` names (decision 2), is drawn with no words, and `picture_reads` judges the rest of the edition.
- **Scope:** `anchor_reads.check` with `rules` false, and `derived_timeline`; with `rules` true `anchor_reads.check` refuses as before.

### 6. Not Breaking, and no film's output bytes change

- **Chosen:** the Changelog records the Change under `Fixed`. The check refuses what narration refuses through the same functions, and names it where it ended without a verdict; where every segment's thoughts read, every place keeps its name and every question its findings. Task 1.3 hashes the sample's verdict and its two occurrence plans at the lane's base, task 5.1 again at the head, and task 5.2 shows that nothing below `examples/` changed.
- **Reason:** a film whose narration runs holds no such segment; the engine contract keeps every film's output bytes (`AGENTS.md`, "Engine Contract").
- **Scope:** every film.

### 7. The tests and each file's room

- **Measured:** at `fd7388bb`, by the measure that ETHOS `0.2.0-beta.12`'s pre-commit hook applies to a Python file (`ethos.repository.paradigm.size.effective_lines`, which reads `ethos.measure.effective_code_lines_for_source`), effective lines and room under 500 [S4]: `narration/thought_groups.py` 469 (31), `narration/pronunciation.py` 188 (312), `narration/readings.py` 337 (163), `narration/anchors.py` 279 (221), `concepts.py` 356 (144), `register/__init__.py` 290 (210), `picture/anchor_reads.py` 54 (446); `tests/narration/test_thought_groups.py` 129 (371), `tests/narration/test_pronunciation.py` 273 (227), `tests/test_concepts.py` 412 (88), `tests/register/test_register_check.py` 390 (110), `tests/narration/test_anchors.py` 372 (128), `tests/test_check.py` 371 (129), before `name-each-pronunciation-fault-once` adds its cases.
- **Chosen:**
  - `ThoughtsError`'s cases in `tests/narration/test_thought_groups.py` and, for the spoken text, in `tests/narration/test_pronunciation.py`; one place per segment and the exceptions read at it in `tests/test_concepts.py` and `tests/register/test_register_check.py`; the timeline over a segment that states no text in `tests/narration/test_anchors.py`; the questions' cases on the supplied copy of the sample in `tests/test_check.py`, or in `tests/test_check_thoughts.py` where `tests/test_check.py` would pass 500, which takes the `copied` fixture from `tests/conftest.py` (`:312`).
  - `narration/thought_groups.py` takes about twenty lines, `ThoughtsError` and `segment_words`; where a step would pass 500, task 2.2 moves `ThoughtsError` and `authored_groups` to `narration/thoughts.py`, and their importers, `concepts.py`, `narration/pronunciation.py` and `narration/thought_groups.py`, read them from it.
- **Reason:** ETHOS's pre-commit hook refuses a staged file of more than 500 effective lines.
- **Scope:** the files this Change edits.

### 8. The release and the landing check

- **Chosen:** 0.41.0, under `Fixed`, after `name-each-pronunciation-fault-once` (decision 2). The landing check, as each Change's since `one-proof-per-head`'s decision 6 [S7]: once the Change's last code commit stands beneath the head, `ethos prove --host --execute --gate native-static --gate native-behavior --gate node-behavior --change name-a-segment-whose-thoughts-do-not-read --expect-head <head> --json`, in a host ticket of its own, in the bootstrapped lane.
- **Reason:** one proof of each head carries its verdict.
- **Scope:** this Change's entry in 0.41.0's Changelog and its own landing check.

## Risks / Trade-offs

- [An edition with such a segment is not judged further by `readings` until it reads] → the segment's line says what to do, and the check refuses meanwhile; a refused pronunciation is treated alike.
- [A segment whose anchored thoughts name it and whose thought also ends no sentence is named once now and once more after its fix] → each run names every fault that can be judged; the second appears once the first is fixed.
- [A concept's counterexample or an exception in such a segment is placed by the segment, not by its thought] → the place names the segment and the position in its text, and the exception is read there until the thoughts read.
- [A segment that states no text has no place, so no question but `readings` judges its words] → it holds no words to judge, and `readings` names it.

## Migration Plan

Built in the 0.41.0 lane on the head of `name-each-pronunciation-fault-once`, whose form it needs (decision 2), and released in 0.41.0. No film changes a file to adopt it. Each commit runs the hook and its task's focused tests; the landing check runs once (decision 8). To roll back, a film pins 0.40.x.

## Open Questions

1. For the engine's maintainer: no verb derives a segment's spoken text again where its thoughts do not change (`narration/script_edits.py:189-195`), so a film that adds a normalization rule writes each affected spoken text by hand, which this Change's line states. A verb or an edit kind that derives it is a Change of its own; the next action is a queue row for it, at the planning of the release after 0.41.0.

## Sources

- **[S1]** The engine's queue of 28 November 2026, section "The queue", row 6k, in its copy `build/evidence/name-a-segment-whose-thoughts-do-not-read/sources/triage-engine-drafts-2026-11-28.md`, made whole by task 1.2 and listed in that folder's `SHA256SUMS`.
- **[S2]** The engine at `fd7388bb` (tag `v0.40.0`), read through Git on 30 November 2026, with its main specs.
- **[S3]** The reading of the answers to the reading of 0.40.0's drafts of `check-the-readings-at-check` and `check-each-normalizations-source`, finding 1 under "6h", and the drafter's answers to it, copied by task 1.2 to `.../sources/` as `reading-6h-6i-answers.md` and `answers-6h-6i.md`; the archived design of `check-the-readings-at-check`, Context, "What the check meets before the derivation".
- **[S4]** This Change's measure, in its copy `build/evidence/name-a-segment-whose-thoughts-do-not-read/measure/`, made whole by task 1.2 and listed in that folder's `SHA256SUMS`, each script with its output, run on 30 November 2026: `probe_check.py`, each question of the check on copies of the sample at `fd7388bb`, one input changed; `room.py`, the effective lines by ETHOS `0.2.0-beta.12`'s interpreter. The declarations and concept contracts of the sample at `fd7388bb`, of the ETHOS film's December lane at `592cf2d` and of the fused DDWG film's two preview copies, read the same day: none declares a register exception or a number exception.
- **[S5]** The engine maintainer's record of the owner's words, `build/evidence/owner-words.md`: C-14 (a flaw is repaired fully) and C-5 (a fault is fixed at its owner).
- **[S6]** The Change `name-each-pronunciation-fault-once`, in `openspec/changes/` of the 0.41.0 lane.
- **[S7]** The Change `one-proof-per-head`, `openspec/changes/archive/2026-11-30-one-proof-per-head/`, design decision 6.
- **[S8]** The Change `run-the-cmudict-test-in-every-proof`, `openspec/changes/run-the-cmudict-test-in-every-proof/` of the 0.41.0 lane at `57c3b0f9`.
