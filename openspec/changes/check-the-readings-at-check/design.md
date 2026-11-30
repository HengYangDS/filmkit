## Context

The engine at `b0e9eb9` (tag `v0.39.0`), read on 30 November 2026 [S2]. Paths are below `src/filmkit/` unless named otherwise, and lines are at `b0e9eb9`. This Change opens in the 0.40.0 lane after `bind-a-reference-recording` [S4], which edits `check.py` and `tests/test_check.py` before it; task 1.1 reads every site again at the lane's base. Where a site stands elsewhere at `a634c346`, the lane's head after `rebuild-a-release-from-a-clean-clone`'s task 4, the design names it there too.

- **What an edit carries and names.** Where an edit changes a segment's text, `_carry_readings` moves each part-of-speech reading keyed in that segment with its word, releases one whose word the edit changes, and names in the segment's report each heteronym occurrence that no reading then names, as to record (`narration/script_edits.py:581-601`, `:601-621` at `a634c346`, through `review/listening_plan.py:263-307`; the requirement "An edit carries the readings keyed by offset", `openspec/specs/script-edits/spec.md:125-147`). The edit writes the readings it carries and refuses nothing for an occurrence to record.
- **Where such an occurrence is refused today.** `listening_plan` (`review/listening_plan.py:327-402`) loads each edition's pronunciation, adds the analyst readings to it (`analyst_part`, `:128-138`, which adds to the part it is given, `:132-133`) and derives each target's occurrences (`target_entries`, `:189-235`). It raises `ReviewError` at the first occurrence outside every thought (`:206-209`) and at the first heteronym occurrence whose part of speech the edition's readings do not record, or record as one the heteronym does not read (`:226-231`); then `_refuse_stale` raises for every recorded key that names no current occurrence (`:405-419`), and in an edition whose language reads Han characters by their pinyin no occurrence carries a key, so every key there is stale. `filmkit review prepare` derives the plan (`review/round.py:233`) after the edition is narrated, drawn and assembled. The review's refusal is film-engine's to state, in its scenario "The listening plan takes the film's own readings" (`openspec/specs/film-engine/spec.md:47-51`), which this Change leaves as it stands; `Readings`' docstring says the same (`review/listening_plan.py:94-95`).
- **What the check asks of the readings.** The question `readings` asks `readings.check` of each edition and prefixes each line of its refusal with the edition's code (`check.py:328-333`, `:332-337` at `a634c346`); it catches `ReadingError` alone, and any other error ends the check without a verdict (`check.py:292-304`, `:296-308` at `a634c346`). `readings.check` (`narration/readings.py:427-477`) loads the edition's pronunciation once and turns its refusal into the question's (`:436-440`); reads the edition's thoughts (`edition_thoughts`, `:441`); asks the film's terms whatever the schema version (`:442-445`); gathers its failures and raises them in one `ReadingError` (`:453-466`); and writes the occurrence plan unless `write` is false (`:475-476`). Only `check.py` calls it (searched in `src/`). The check imports each question's module where it asks it (`check.py:311-317`, `:315-321` at `a634c346`). The check node binds every edition's script and readings (`graph/bindings.py:131-157`, readings at `:143-144`; `:135-166` and `:148-149` at `a634c346`), and every heavy or GPU node waits for it (`graph/chain.py:175-176`, `:423-425`).
- **What the check meets before the derivation.** Reading the thoughts calls `native_utterance_plan` (`narration/pronunciation.py:268-277`), whose `authored_groups` raises a `ValueError` for a segment whose text is not its thoughts joined (`narration/thought_groups.py:98-107`). A segment whose text holds a target after its last thought, the plan's occurrence outside every thought, therefore meets that refusal first, and it escapes the question; a light run at `b0e9eb9` on a copy of the sample, with " recording" added to the English segment 01's text, raised `ValueError: Utterance groups require exact text and complete thought endings` through the question's own call [S6]; the questions `concepts` and `register`, asked before it, read the same thoughts and let the same error escape (`check.py:321`, `:328`, at `a634c346` `:325`, `:332`; `concepts.py:323`, `:382`). The check's verdict on a segment whose text is not its thoughts is the queue's row 6k, `name-a-segment-whose-text-is-not-its-thoughts`, for 0.41.0, whose shared owner is `authored_groups`.
- **The readings' form.** The loader reads each edition's readings as JSON and no further (`declared_sources.py:547-550`, `:552-555` at `a634c346`). Their form is `Readings` (`review/listening_plan.py:84-101`), a declared table that forbids an unknown field (`declared.py:9-12`), read by `edition_readings` (`:104-109`), which raises the model's validation error.
- **What a film's tests reach.** `filmkit.api` names the film, its editions and places, the derived timeline and anchors, the typesetter, the composition and the release record (`api.py:29-41`), and no listening plan.
- **The tests.** `tests/review/test_listening_plan.py:30-123` holds the plan's entries and its two refusals by their first lines (`:108-122`); `tests/test_check.py:40-66` makes and supplies the copy of the sample that the check's tests take (`copied` and `supplied`), which at `a634c346` stands as `copy_film` and `supplied` in `tests/sourced.py` (`:107-125`), called by the fixture `copied` of `tests/conftest.py` (`:311-327`); and `:257-267` (`:232-242` at `a634c346`) holds the readings question's lines with the edition's code. The sample's English readings key the heteronym `recording`, read only as a noun, at `01:105` (`examples/sample-film/content/en/readings.json`).
- **The consumer** [S3]. The ETHOS film's test `test_the_listening_plan_derives_from_the_current_scripts` imported `filmkit.review.listening_plan` (`tests/test_film.py:12`, `:42-45` at `800e7b1`). Its December lane deleted it in `d82ee49` (30 November 2026, task 4.4), whose message gives the reason: `filmkit.api` does not offer that derivation. Its English readings record 33 keyed parts of speech (`content/en/readings.json` at `52a50a0`); its task 6.5 moves those its edits move and relies on `filmkit check --read-only` to hold them (`openspec/changes/ethos-film-december-edition/tasks.md:231-236` at `52a50a0`).

## Goals / Non-Goals

**Goals:**

- `filmkit check` refuses, before narration, every heteronym occurrence that an edition's readings leave without its part of speech and every recorded key that names no current occurrence, all at once.
- One derivation of an edition's occurrences, read by the check and by the review.
- Every film's output bytes kept.

**Non-Goals:**

- Moving `Readings` and the occurrence derivation out of `review/` into the narration's readings. The shared function of decision 2 is where that later Change joins: it moves with its two readers, the check and the plan, and the edit's carry beside them.
- A refusal by `filmkit edit`, whose report already names each occurrence to record.

## Decisions

The drafter took these decisions on 30 November 2026 for the engine's maintainer, who confirms them when the Change opens in the 0.40.0 lane.

### 1. The question `readings` asks the derivation, from `readings.check`

- **Options:** (a) `filmkit.api` offers the plan's derivation, and each film keeps a test of it; (b) a new question of the check; (c) the question `readings` asks it, through `readings.check`.
- **Chosen:** (c). `readings.check` asks the derivation of each edition with the pronunciation and the script it has read, whatever the pronunciation's schema version, as the review derives the plan whatever it is; it imports the derivation where it asks it, as the check imports each question's module.
- **Reason:** the occurrences belong to each edition's readings, which this question asks and the check's record binds; asked inside `readings.check`, the pronunciation loads once and a pronunciation that does not load is named once; a passing film's verdict keeps its keys; and every film is held, before narration, without a test of its own. (a) keeps one engine rule in every film's tests, run in the film's suite and not before the build; (b) adds a key to every film's verdict and splits one subject over two questions.
- **Scope:** every edition of every film; the question's name, place and verdict key stay.

### 2. One derivation, every gap at once

- **Options:** (a) the check runs `listening_plan` into a scratch file and reads its refusal; (b) a second rule written for the readings check; (c) the plan's derivation of one edition returns its occurrences and its gaps, and both callers read it.
- **Chosen:** (c). One function of `review/listening_plan.py` takes an edition's code, its pronunciation and its script, reads its readings, and returns the pronunciation with the analyst readings added, which the plan writes under `languages` (`:352`), the occurrences of every target and every gap: each heteronym occurrence without a recorded part of speech or with one its heteronym does not read, each recorded key that names no current occurrence, and each occurrence outside every thought. It adds the analyst readings to a copy of the pronunciation it is given, since `analyst_part` adds to the part (`:132-133`) and `readings.check` reads that part's targets after it (`narration/readings.py:458-463`). A readings file that the form does not hold is one gap, which names the file and the model's error, as the loader names a declaration that is not a film's (`film.py:855-857`), and nothing more is asked of that edition's readings. `listening_plan` gathers every edition's gaps and raises them in one `ReviewError` before it writes, each line naming its edition.
- **Reason:** the check names every finding at once (`check.py:1-2`), where the plan raises at the first; (a) writes a file and stops at the first gap of the first edition; (b) keeps one rule in two places.
- **Scope:** the plan's entries for an edition whose readings are whole stay as they are; its refusal names every gap where it named the first. The outside-thought gap stays the review's: in the check, such a script meets the refusal of its thoughts first (Context).

### 3. What a finding names

- **Chosen:** each gap is one line, which the check prefixes with the edition's code (`check.py:330-333`, `:334-337` at `a634c346`): an occurrence by its term and key and the readings file to record it in; a recorded part of speech that the heteronym does not read, with the parts it reads; a key that names no current occurrence, by its term and key, to remove or to key at its word's offset; and a readings file of another form, with the model's error. The first keeps the stem "record its part of speech" that the plan's tests match (`tests/review/test_listening_plan.py:109`).
- **Reason:** the reader of a refusal acts on the edition, the term, the key and the file, and the edit's report names the same key under `to_record` (`review/listening_plan.py:299-307`).
- **Scope:** the lines of the check's question `readings` and of the review's refusal.

### 4. Beside `bind-a-reference-recording`'s question `references`

- **Chosen:** this Change asks no new question. Bind asks `references` after `readings` in `QUESTIONS` and in `words`, adds an entry after `readings` to the module docstring, binds each reference recording in the check's record, moves the copy of the sample that the check's tests take (`copied` and `supplied`, `tests/test_check.py:40-66`) into `tests/sourced.py`, adds its cases to `tests/test_check.py`, and restates film-engine's requirement "One command checks a film's sources at once" with the references in its list [S4]. This Change leaves `QUESTIONS`, `words`, the bindings and that requirement as they stand: its lines reach the question `readings` from `readings.check`. The two meet only in text that each edits apart: `check.py`'s docstring, where this Change rewords the entry of `readings` (`:15-16`) and bind adds the next; new cases of each in `tests/test_check.py`, this Change's taking the copy from where bind leaves it; `docs/verbs.md`, where this Change edits the paragraph on what an edit carries (`:44`, `:45` at `a634c346`) and bind the check's row and the section on the edits file; and `CHANGELOG.md`. Their deltas touch different capabilities, bind's `film-engine` and `script-edits`, this one's `spoken-readings`, so either archives first without restating the other's requirement.
- **Reason:** a film's verdict changes once at adoption of 0.40.0, by bind's key alone; one question per subject.
- **Scope:** the order is the lane's: this Change opens on bind's head, and its cases take the copy from `tests/sourced.py`. Were it to open first, its cases would take `copied` in `tests/test_check.py` and move with the file's other cases in bind's move, and bind would add its docstring entry after the reworded one.

### 5. No film's output bytes change, and how the Change shows it

- **Chosen:** the derivation adds findings and writes nothing: `readings.check` writes the same occurrence plan, since the derivation works on a copy; a passing film's verdict keeps its keys and an empty list under `readings`; the listening plan of a film whose readings are whole holds the same entries. Nothing a viewer sees reads the analyst readings' parts of speech: in `src/`, the readings' `grammar` is read by the listening plan and the edit's carry alone (searched at `b0e9eb9`). Task 1.3 hashes the sample's verdict, its two occurrence plans and its listening plan at the lane's base, and task 5.1 again at the head, which must be equal; task 5.3 shows that nothing below `examples/` changed.
- **Reason:** the engine contract keeps every film's output bytes unless a release says otherwise (`AGENTS.md`, "Engine Contract").
- **Scope:** every film.

### 6. The tests and each file's room

- **Measured:** at `b0e9eb9`, by ETHOS `0.2.0-beta.12`'s counter (`ethos.measure.effective_code_lines_for_source`), effective lines, then room under 500 [S6]: `review/listening_plan.py` 312 (188), `narration/readings.py` 330 (170), `check.py` 292 (208); `tests/review/test_listening_plan.py` 239 (261), `tests/narration/test_readings.py` 444 (56), `tests/test_check.py` 278 (222).
- **Chosen:** the derivation's cases stand in `tests/review/test_listening_plan.py`, and the question's cases on the supplied copy of the sample in `tests/test_check.py`; `tests/narration/test_readings.py` keeps its room. The derivation's gathering adds an estimated 15 effective lines to `review/listening_plan.py`, and decision 1 an estimated 5 to `narration/readings.py`. Task 1.1 counts again at the base, where bind has edited `check.py` and `tests/test_check.py`: at `a634c346` each file holds the same but those two, `check.py` 298 (202) and `tests/test_check.py` 259 (241). Each task that edits a file is done only where the hook's counter holds it at 500 or fewer.
- **Reason:** ETHOS's pre-commit hook refuses a staged file of more than 500 effective lines.
- **Scope:** the five files this Change edits and `tests/narration/test_readings.py`, which it leaves.

### 7. The release and the landing check

- **Chosen:** 0.40.0, under `Changed`, without the mark **Breaking:**. The landing check follows `one-proof-per-head`'s decision 6 [S7]: before that Change lands in the lane, `mise run check` in a host ticket of its own; once its last code commit stands beneath this Change's head, the three behaviour gates on that head, `ethos prove --host --execute --gate native-static --gate native-behavior --gate node-behavior --change check-the-readings-at-check --expect-head <head> --json`, in a host ticket of its own. Under its decision 8 it lands first in 0.40.0, so the gates are this Change's landing check.
- **Reason:** this engine's Changelog marks **Breaking:** a change that a film must answer in its sources to adopt; this one asks nothing that the film's next review would not ask. The landing check is the one that Change sets for every Change of 0.40.0.
- **Scope:** this Change's entries in 0.40.0's Changelog and its own landing check.

## Risks / Trade-offs

- [An unrecorded English occurrence holds narration of every edition] → the check runs once for the film (`graph/chain.py:180-187`), as for every finding; the edit's report names the occurrence and its key, and recording it is one entry in the edition's readings.
- [A film that edited its scripts since its last review is refused at adoption] → each line names the key; the review would refuse the same.
- [The review's refusal grows from one line to every gap] → it reads as the check's does; the command prints it under `listening plan:` (`review/listening_plan.py:426-430`).

## Migration Plan

Built in its own Work Lane on the head of `bind-a-reference-recording`, or of the Change before this one in 0.40.0 where bind has not landed, and released in 0.40.0. A film adopts with no change of its sources; one whose readings leave an occurrence unrecorded records it, which its next review would ask. The ETHOS film's December edition records its moved readings in its task 6.5 and takes this question in that task's check. Each commit runs the hook and its task's focused tests; the landing check runs once (decision 7). To roll back, a film pins 0.39.x.

## Open Questions

None.

## Sources

- **[S1]** The engine's queue of 28 November 2026, section "The queue", row 6h, and section "Added on 29 November 2026, evening", copied at opening to `build/evidence/check-the-readings-at-check/sources/` (task 1.2).
- **[S2]** The engine at `b0e9eb9` (tag `v0.39.0`), read through Git on 30 November 2026, with its main specs.
- **[S3]** The ETHOS film's repository, `ethos-film`, read through Git on 30 November 2026 at the commits of its December lane: `tests/test_film.py` at `800e7b1`; commit `d82ee49` and its message; at `52a50a0`, `content/en/readings.json` and tasks 4.4 and 6.5 of `openspec/changes/ethos-film-december-edition/tasks.md` (`:157-163`, `:231-236`).
- **[S4]** The Change `bind-a-reference-recording`, in `openspec/changes/` of the 0.40.0 lane: its proposal, design decisions 1 and 6, task 3.1 and its film-engine delta.
- **[S5]** Item D-72 of the engine maintainer's record of the owner's words, `build/evidence/owner-words.md`; the films' forms as `openspec/changes/archive/2026-11-29-check-the-source-at-its-pin/tasks.md` task 7.4 records them.
- **[S6]** This Change's measure, copied at opening to `build/evidence/check-the-readings-at-check/measure/` (task 1.2): `room.py` and its output, the effective lines by ETHOS `0.2.0-beta.12`'s interpreter on a clone at `b0e9eb9`; and `probe_outside_thought.py` and its output, the question's call on a copy of the sample at `b0e9eb9` through the engine's own environment; both run on 30 November 2026.
- **[S7]** The Change `one-proof-per-head`, in `openspec/changes/` of the 0.40.0 lane or its archive: design decision 6, each Change's landing check, and decision 8, its place in 0.40.0.
