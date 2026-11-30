## Context

The engine at `b0e9eb9` (tag `v0.39.0`), read on 30 November 2026 [S2]. Paths are below `src/filmkit/` unless named otherwise, and lines are at `b0e9eb9`. This Change opens in the 0.40.0 lane after `bind-a-reference-recording` [S4], which edits two files of this Change: `tests/test_check.py`, where it adds its own cases and moves the copy of the sample that the check's tests take (`copied` and `supplied`, `:40-66`) into `tests/sourced.py`, and `CHANGELOG.md`, under `Unreleased`. At `a634c346` the copy stands as `copy_film` and `supplied` in `tests/sourced.py` (`:107-125`), and the fixture `copied` of `tests/conftest.py` (`:311-327`) calls both; `rebuild-a-release-from-a-clean-clone`, before this Change in the lane, also adds its entries under `Unreleased`. Task 1.1 reads every site again at the lane's base; where a site stands elsewhere at `a634c346`, the design names it there too.

- **Where a pronunciation is checked.** `pronunciation(code)` (`narration/pronunciation.py:40-63`) reads an edition's pronunciation, reads a former name under its successor (`:60`), and checks it with `validate_part` against the ids of the sources in the declaration's `[pronunciation]` table (`:61-62`). `validate_part` (`:66-83`) checks each target's stress where the language holds its stress to CMUdict (`:71-73`), names each source a target cites (none, one or a list, `_cited`, `:86-90`) that neither the part's own `sources` nor the shared ids hold (`:74-81`), and raises them in one `PronunciationError` (`:82-83`), a `ValueError` (`:35`). Every reader of an edition's pronunciation calls `pronunciation(code)`: the readings check, the narration's synthesis, candidates, selection and judgment, the edit and the review's listening plan (searched in `src/`).
- **How the check names a refused pronunciation.** The question `readings` asks `readings.check` of each edition, catches `ReadingError` alone (`check.py:332`; `answer`, `:292-299`; `:336` and `:296-303` at `a634c346`) and prefixes each line with the edition's code. `readings.check` (`narration/readings.py:427-477`) turns the refusal of its own edition's pronunciation into a `ReadingError` (`:436-440`), then asks `term_failures` (`:442`). Where the film declares `[[narration.terms]]`, `term_failures` (`:409-424`) reads every edition's pronunciation, its own included, to compare the spoken form each normalization gives each term (`:419`; `terms.parity_failures`, `narration/terms.py:135-155`, which judges each edition's part apart), and a refusal there is no `ReadingError` (`narration/readings.py:81`). A light run at `b0e9eb9` on a copy of the sample, with a Chinese target citing a source that no list holds: with no term declared, the Chinese question names the refusal and the English question passes; with one term declared, the Chinese question names it and the English question's call raises `PronunciationError` [S6], which ends the check without a verdict.
- **What reads a rule.** The spoken text reads each rule's `display`, `spoken` and `kind` (`pronunciation_text` and `_normalized`, `narration/pronunciation.py:203-231`); the loader reads each rule's `kind` for a withdrawn value (`_rules`, `declared_sources.py:205-223`), naming a rule by its index (`:216`); the comparison of a Chinese transcript reads a homophone's display and spoken forms (`narration/readings.py:190-205`); the terms read each respelling, named as "the normalization respells <display> as <spoken>" (`narration/terms.py:217-230`). No reader reads a rule's `source`.
- **What a take binds.** Each take's request binds the SHA-256 of its edition's whole pronunciation (`narration/thought_groups.py:136`, `:188`), and the narration carries a take across a release's renames alone (`narration/carry.py:1-17`). The declaration's `[pronunciation]` table binds no recording (the requirement "The declaration holds the pronunciation provenance that every edition shares").
- **The requirement and its history.** That requirement names a target's source alone (`openspec/specs/spoken-readings/spec.md:220-232`), as does the module docstring of `narration/readings.py` (`:7-9`). 0.31.0 added the target's rule under the mark **Breaking:**, saying that 0.30.0 did not check it and that a film lists each such source (`CHANGELOG.md:219`; `:233` at `253b6376`).
- **The tests.** `tests/narration/test_pronunciation.py:119-127` holds a target's source found in its part, then among the shared ids, and the refusal's whole line. `tests/narration/test_readings.py:392-399` declares a term by replacing the readings module's `FILM`.
- **The films**, measured on 30 November 2026 by this Change's probe [S6]. The ETHOS film adopted three Chinese homophones citing `measured-misreading` in `a1a7a14` (3 November 2026, in `content/voice-performance.json`): 去虫 for 去重, 就荡 for 就当 and 荡真相 for 当真相; the third left with its words in `cde4f46` (9 November). The two that stand cite that source, which no list held, at its dev head `65a7519` and in its December lane up to `d82ee49` (`content/zh/pronunciation.json:45`, `:52` there); `8c033b5` lists it in the Chinese pronunciation (`:13-17`), its message naming the check as the engine's to add [S3]. The lane declares no term at `52a50a0`; its task 6.5 declares one for each Latin name respelled in other letters (`openspec/changes/ethos-film-december-edition/tasks.md:231-236` there). The essentials film's dev head `52483aa` holds two Chinese homophones, 画不出 for 划不出 and 掉用 for 调用, citing the same unlisted source. The full DDWG film's dev head `697f793`, the fused film's two preview copies and the sample hold no rule that cites a source.

## Goals / Non-Goals

**Goals:**

- Every source a pronunciation cites, a target's or a rule's, stands in a list the film keeps, or the pronunciation is refused before narration.
- One rule for every citation, in the one function every reader of a pronunciation passes through.
- A refused pronunciation named once, under its own edition, as a finding of the check, whether or not the film declares terms.
- Every film's output bytes kept.

**Non-Goals:**

- A citation required of every rule.
- A take that binds only the part of its pronunciation the narration reads. That is where a later Change would join, as `bind-the-part-each-node-reads` bound the spoken part of a script; this Change leaves each take's binding as it is.

## Decisions

The drafter took these decisions on 30 November 2026 for the engine's maintainer, who confirmed them on 30 November 2026, when the Change opened in the 0.40.0 lane.

### 1. One check of every citation, in `validate_part`

- **Options:** (a) `validate_part` reads each rule's source beside each target's; (b) the loader reads the rules' sources, as it reads their kinds; (c) every rule must cite a source.
- **Chosen:** (a). `validate_part` gathers the citations of the part's targets and then of its rules, in the file's order, and names in one refusal each that neither the part's own sources nor the shared ids hold.
- **Reason:** one function holds the rule for every citation, where every reader of a pronunciation passes (`narration/pronunciation.py:62`); (b) splits one rule between the loader and `validate_part`; (c) asks every film for a citation that no requirement has asked, while a rule without one stays read as a target without one is.
- **Scope:** every edition's pronunciation, wherever it is read.

### 2. What the refusal names

- **Chosen:** a rule's line reads as a target's (`narration/pronunciation.py:76-77`), naming the rule by the forms it maps, as the terms name a respelling (`narration/terms.py:230`): "`<path>`: the normalization rule that respells `<display>` as `<spoken>` cites the source `<id>`, which neither `<path>` nor the declaration's [pronunciation] sources list; list it in one of them". A target's line stays as it is.
- **Reason:** an author finds a rule in the file by its forms; the loader's index (`declared_sources.py:216`) moves whenever a rule is added before it.
- **Scope:** the refusal of `PronunciationError`, and so the lines of the check's question `readings`.

### 3. A pronunciation refused in the terms' comparison is its own edition's finding

- **Options:** (a) the question `readings` catches `PronunciationError` beside `ReadingError` (`check.py:332`, `:336` at `a634c346`); (b) `term_failures` turns another edition's refusal into a line of its own; (c) `term_failures` leaves out of the comparison an edition whose pronunciation the engine refuses, and that edition's own question names the refusal.
- **Chosen:** (c). `term_failures` reads each edition's pronunciation as now and compares the editions whose pronunciation reads; a refused one is named by its own question, through `readings.check` (`narration/readings.py:436-440`).
- **Reason:** the refusal is named once, under the edition whose file it is, and every other question is asked; the check refuses while it stands, so no verdict passes on a comparison that left an edition out, and the comparison is judged again once the pronunciation reads. (a) names one file's refusal under every edition's code and widens the question's catch beyond its own refusal; (b) names it twice, under its own edition and under each other.
- **Scope:** `term_failures`' reading of each edition's pronunciation; the refusal of an edition's own pronunciation stays as it is. It answers a target's source as well as a rule's, which 0.39.0 already refuses.

### 4. Breaking, and what a film does

- **Chosen:** 0.40.0's Changelog marks the rule's source **Breaking:** under `Changed`, as 0.31.0 marked the target's rule, and decision 3 under `Fixed`. A film whose rule cites an unlisted source lists it in its edition's pronunciation, where that edition alone cites it, or in the declaration's `[pronunciation]` table, where more than one edition cites it (the requirement "Each edition's pronunciation stands in its folder and binds only its own recordings"). A source listed in an edition's pronunciation changes that file's bytes, which each take of the edition binds, so the edition's takes are made again at its next narration; a source listed in the declaration's table binds no recording.
- **Reason:** this engine's Changelog marks **Breaking:** a change that a film must answer in its sources to adopt, and a film with such a rule must list its source. The films' state [S6] bounds the cost: the ETHOS film lists its source in `8c033b5`, in its December edition, whose task 7.1 binds each edition's reference anew and whose task 7.2 narrates both editions (`openspec/changes/ethos-film-december-edition/tasks.md:261-270` at `52a50a0`); the essentials film retires at the fused DDWG film's first release (D-72) and stands at 0.22.3's forms [S5], so it meets the rule only were it to adopt this release first, by listing `measured-misreading` in its Chinese pronunciation; no other film holds a rule that cites a source.
- **Scope:** each film at its adoption of 0.40.0 or later.

### 5. No film's output bytes change, and how the Change shows it

- **Chosen:** the check only refuses: every rule derives the same spoken text and every take's request is the same, and a film whose pronunciations read compares its terms as before. The sample holds no rule (`examples/sample-film/content/<code>/pronunciation.json`), so its verdict and occurrence plans keep their bytes; task 1.3 hashes them at the base and task 5.1 at the head, and task 5.2 shows that nothing below `examples/` changed.
- **Reason:** the engine contract keeps every film's output bytes unless a release says otherwise (`AGENTS.md`, "Engine Contract").
- **Scope:** every film.

### 6. The tests and each file's room

- **Measured:** at `b0e9eb9`, by ETHOS `0.2.0-beta.12`'s counter (`ethos.measure.effective_code_lines_for_source`), effective lines, then room under 500 [S6]: `narration/pronunciation.py` 181 (319), `narration/readings.py` 330 (170); `tests/narration/test_pronunciation.py` 242 (258), `tests/test_check.py` 278 (222).
- **Chosen:** the rule's cases stand beside the target's in `tests/narration/test_pronunciation.py`; the case of decision 3 stands in `tests/test_check.py`, on the supplied copy of the sample, since it is the check's question that must name the refusal. Measured by the same counter on tasks 2 and 3's code, written over `253b6376`, effective lines before and after: `validate_part` and its docstrings add 8 to `narration/pronunciation.py` (181 to 189), `term_failures` adds 4 to `narration/readings.py` (330 to 334), and the cases add 31 to `tests/narration/test_pronunciation.py` (242 to 273) and 31 to `tests/test_check.py` (259 to 290). Task 1.1 counts again at the base, where bind has edited `tests/test_check.py`: at `a634c346` each file holds the same but `tests/test_check.py`, 259 (241), which bind's move of the copy shortened.
- **Reason:** ETHOS's pre-commit hook refuses a staged file of more than 500 effective lines; each case stands with the code whose behaviour it shows.
- **Scope:** the four files this Change's code and tests edit.

### 7. The release and the landing check

- **Chosen:** 0.40.0. The landing check follows `one-proof-per-head`'s decision 6 [S7]: before that Change lands in the lane, `mise run check` in a host ticket of its own; once its last code commit stands beneath this Change's head, the three behaviour gates on that head, `ethos prove --host --execute --gate native-static --gate native-behavior --gate node-behavior --change check-each-normalizations-source --expect-head <head> --json`, in a host ticket of its own. Under its decision 8 it lands first in 0.40.0, so the gates are this Change's landing check.
- **Reason:** a minor release carries a **Breaking:** entry in this engine's Changelog, and 0.40.0 is one; the landing check is the one that Change sets for every Change of 0.40.0.
- **Scope:** this Change's entries in 0.40.0's Changelog and its own landing check.

## Risks / Trade-offs

- [A film's edition re-narrates after it lists a source in its pronunciation] → the take binds the whole pronunciation by design; the source may stand in the declaration's table only where more than one edition cites it. No film adopting 0.40.0 meets this cost alone: the ETHOS film's December edition narrates both editions on new references [S3].
- [A film adopting the release is refused for a citation it never checked] → the refusal names the file, the rule and the source, and the fix is one entry in a list.
- [While one edition's pronunciation is refused, the terms' comparison leaves it out] → the check refuses until it reads, and then compares it.

## Migration Plan

Built in its own Work Lane on the head of `bind-a-reference-recording`, or of the Change before this one in 0.40.0 where bind has not landed, and released in 0.40.0. A film adopts by listing each source that a rule of its cites and no list holds (decision 4); the ETHOS film has done so. Each commit runs the hook and its task's focused tests; the landing check runs once (decision 7). To roll back, a film pins 0.39.x.

## Open Questions

None.

## Sources

- **[S1]** The engine's queue of 28 November 2026, section "The queue", row 6i, and section "Added on 29 November 2026, evening", in its copy `build/evidence/check-each-normalizations-source/sources/triage-engine-drafts-2026-11-28.md`, made whole by task 1.2 and listed in that folder's `SHA256SUMS`.
- **[S2]** The engine at `b0e9eb9` (tag `v0.39.0`), read through Git on 30 November 2026, with its main specs and its `CHANGELOG.md`.
- **[S3]** The ETHOS film's repository, `ethos-film`, read through Git on 30 November 2026: `content/voice-performance.json` at `800e7b1`; `a1a7a14` (3 November 2026), which added the three homophones, and `cde4f46` (9 November 2026), which removed the third; `content/zh/pronunciation.json` at `d82ee49` and at `8c033b5`, and the message of `8c033b5`; at `52a50a0`, `content/film.toml` and tasks 6.5, 7.1 and 7.2 of `openspec/changes/ethos-film-december-edition/tasks.md`.
- **[S4]** The Change `bind-a-reference-recording`, in `openspec/changes/` of the 0.40.0 lane: design decision 6 and task 3.1, the move of the check's copy of the sample.
- **[S5]** Item D-72 of the engine maintainer's record of the owner's words, `build/evidence/owner-words.md`; the films' forms as `openspec/changes/archive/2026-11-29-check-the-source-at-its-pin/tasks.md` task 7.4 records them.
- **[S6]** This Change's measure, in its copy `build/evidence/check-each-normalizations-source/measure/`, made whole by task 1.2 and listed in that folder's `SHA256SUMS`, each script with its output, run on 30 November 2026: `room.py`, the effective lines by ETHOS `0.2.0-beta.12`'s interpreter on a clone at `b0e9eb9`; `probe_sources.py`, each film's rules and their sources, through Git on the ETHOS film at `65a7519`, `800e7b1`, `d82ee49` and `8c033b5`, the full DDWG film at `697f793`, the essentials film at `52483aa` and the sample at `b0e9eb9`, and as files on the fused film's two preview copies; and `probe_terms_escape.py`, the question's call on a copy of the sample at `b0e9eb9` through the engine's own environment.
- **[S7]** The Change `one-proof-per-head`, in `openspec/changes/` of the 0.40.0 lane or its archive: design decision 6, each Change's landing check, and decision 8, its place in 0.40.0.
