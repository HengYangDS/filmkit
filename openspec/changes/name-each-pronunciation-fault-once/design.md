## Context

The engine at `fd7388bb` (tag `v0.40.0`), read on 30 November 2026 [S2]. Paths are below `src/filmkit/` unless named otherwise, and lines are at `fd7388bb`. Of the files this design cites, the 0.41.0 lane at its head `57c3b0f9` has changed `CHANGELOG.md` and `tests/conftest.py`, whose `copied` now stands at `:311`; its open Change `run-the-cmudict-test-in-every-proof` [S8] adds `filmkit supply source`, which this Change's tasks run, and modifies no requirement that this Change modifies. Task 1.1 reads every site again at the lane's base.

- **How the check asks a pronunciation.** The question `readings` asks `readings.check` of each edition and prefixes each line of its refusal with the edition's code (`check.py:334-338`); it catches `ReadingError` alone, and any other error ends the check without a verdict (`check.py:297-304`, `:376-398`). The check reads no report that `readings.check` returns (`check.py:337`, through `lines`, `:307-309`), and nothing else in the engine calls it. `readings.check` turns a `PronunciationError` of its own edition into the question's refusal (`narration/readings.py:448-451`), then reads the edition's thoughts (`:452`), and, where the film declares terms, `term_failures` reads every edition's pronunciation and compares each part's spoken form of each term (`:414-433`, `narration/terms.py:135-155`), leaving out a part the engine refuses (`:425-428`, decision 3 of `check-each-normalizations-source`).
- **What reads a pronunciation.** `pronunciation(code)` reads the file, refusing a missing one in a line that begins with the edition's code (`narration/pronunciation.py:56-61`), parses it with no guard (`:62`), reads each former name under its successor (`declared_sources.under_successors`, `:323-334`) and checks it with `validate_part` (`:68-93`): each target's stress where the language holds it to CMUdict, and every source that a target or a rule cites. Every reader of a pronunciation calls it (searched in `src/`). The readers then read, with no default: `normalization` (`pronunciation_text`, `:216`); each rule's `display`, `spoken` and `kind` (`_normalized`, `:227-241`, which refuses an empty form, a homophone that is not one for one of two or more characters, and an unknown kind, as `ValueError`s); each target's `term` (`:78`, `narration/readings.py:476`), its `kind` (`review/listening_plan.py:288`) and, in an edition whose language reads Han characters by their pinyin, its `target_reading` (`review/listening_plan.py:293`, `narration/readings.py:177-181`); each source's `id` (`review/listening_plan.py:171`). They read `sources`, `targets` and `embedded_names` with a default of none: `validate_part` (`narration/pronunciation.py:73`, `:77`), `analyst_part` (`review/listening_plan.py:160-161`), `declared_words` (`narration/readings.py:174`), which `readings.check` calls at `:469`, and `readings.check` itself (`:475-476`). The engine's own tests write parts that state `normalization` alone and read them through `pronunciation()` (for instance `tests/narration/conftest.py:47`, `tests/narration/test_synthesis.py:42`, `tests/narration/test_units_line.py:98`, `tests/narration/test_audition.py:222`).
- **What the loader names of a pronunciation.** A missing file (`declared_sources.py:559-563`) and one that is not JSON (`:564-568`, through `_unreadable`, `:498-506`), as for every source of an edition, under the requirement "The loader names each misplaced, missing or retired file"; and, reading each rule's kind for a withdrawn value (`_rules`, `:205-223`), a normalization that is no list, a rule that is no object and a rule that states no kind (`:212-220`), which `tests/test_film_editions.py:322-337` asserts. The requirement "The loader refuses every withdrawn key wherever a source stands" adds: "No later step SHALL refuse what the loader refuses." Every command but the check refuses a film whose loader finds a problem, before any work (`film.py:876-881`); the check asks its other questions "problems and all" (`check.py:287-294`).
- **How the readings' form is held.** `edition_readings` (`review/listening_plan.py:113-136`) refuses a readings file that is not JSON as `UnreadableReadings`, which the loader names under `declaration` and the question `readings` leaves (`narration/readings.py:454-456`), and one of another form in one line that names the file and each field of the model's error (`:131-136`). Its model, `Readings`, is a declared table (`declared.py:9-12`).
- **What the probe met** [S4], on copies of the sample with one input changed, each question asked as `check.words` asks it: the eleven inputs that the proposal lists each end `check.asked` without a verdict, escaping as `AttributeError`, `KeyError`, `TypeError`, `ValueError` or `JSONDecodeError`; the loader names four of them, the three lines on rules and the file that is not JSON. With the Chinese pronunciation removed, the verdict holds `declaration`'s missing file and `readings`' `zh: zh: content/zh/pronunciation.json does not exist; write the edition's pronunciation there`. With a declared term that the English normalization does not give, the verdict names `content/en/pronunciation.json` under `zh:` and again under `en:`.
- **What the films hold** [S4]. Every edition's pronunciation that loads at the engine (the sample's, the ETHOS film's December lane at `0448cd4`, the fused DDWG film's two preview copies; eight parts) holds the form of decision 2, and more: every part states `sources`, `targets` and `normalization` as lists; every source an `id`; every target a `term` and a `kind`, every Chinese target a `target_reading`; every rule a `display`, a `spoken` form and the kind `homophone` or `name`. The full DDWG film (`697f793`), the essentials film (`52483aa`) and the ETHOS film's `dev` (`65a7519`) keep 0.22.3's one contract, `content/voice-performance.json`, which the loader has refused since 0.30.0.

## Goals / Non-Goals

**Goals:**

- `filmkit check` reaches its verdict for any pronunciation a film holds, but one whose target states a `lexical_stress` of another inner form, which the stress check reads as before and which stays outside this promise (Non-Goals).
- Each fault of a pronunciation named once: a missing or unreadable file by the loader, every other under its own edition.
- One statement of the pronunciation's form, where every reader passes.
- Every film's output bytes kept.

**Non-Goals:**

- The inner form of a target's `lexical_stress`, which `_check_stress` and `_arpabets` read as before (`narration/pronunciation.py:103-188`); the form of decision 2 is where it would join.
- Refusing the fields no reader reads (`status`, `sandhi`, a source's `provider`): the form would then become a declared table that forbids unknown fields, a Breaking change of its own.
- The forms of a film's other sources: a segment's thoughts are `name-a-segment-whose-thoughts-do-not-read`'s; the rest of a script, its casts and its readings stay as their questions hold them today.

## Decisions

The drafter took these decisions on 30 November 2026 for the engine's maintainer, who confirms or changes them when the Change opens in the 0.41.0 lane.

### 1. One form, held by `pronunciation()`

- **Options:** (a) `pronunciation()` holds the part to one declared form before `validate_part` checks its stress and citations; (b) the loader holds the part's form, as it reads its rules' kinds; (c) each reader guards the fields it reads.
- **Chosen:** (a).
- **Reason:** every reader of a pronunciation passes through `pronunciation()` (decision 1 of `check-each-normalizations-source`), so the form is held once, before any reader, in the check and outside it. (b) puts a second reading of the part beside `validate_part`'s, and the loader's requirements are a source's place, its readability and its withdrawn keys; (c) states one form in seven readers.
- **Scope:** every edition's pronunciation wherever it is read.

### 2. What the form holds

- **Chosen:** a Pydantic model of the part as its readers read it (Context), every other field kept as it stands.
  - **Present:** the part, an object; its `normalization`, a list, which `pronunciation_text` reads with no default.
  - **Absent and read as none, as every reader reads them, and a list where stated:** `sources`, `targets` and `embedded_names`.
  - **Each entry where it stands:** each source an object with an `id` of one or more characters; each target an object with a `term` of one or more characters, a `kind` text, and a `target_reading` text where it states one, which it states where the edition's language declares the reading check `pinyin-readings`; each rule an object with a `display` and a `spoken` form of one or more characters and the kind `homophone` or `name`, a homophone's `display` two or more characters as long as its `spoken` form; a citation, where a target or a rule states one, a source's id or a list of them; each of `embedded_names` a text of one or more characters.
  - **Its refusal:** a part of another form raises `PronunciationError` in one line, "`<path>` is not an edition's pronunciation: `<field>`: `<error>`; …", every field at once, as `edition_readings` names a readings file's (`review/listening_plan.py:131-136`). A value that is no object is said so in the words of the JSON a film writes, "Input should be an object", as the readings' refusal says it, and never by the engine's class. The formatting of a validation error's fields becomes one function of `declared.py`, which both read, beside the one type of a text of one or more characters, `Words`, which the form reads. The form is named `EditionPronunciation`, apart from the declaration's shared table, `filmkit.film.Pronunciation`. `_normalized` applies a rule of that form, and its three refusals leave it.
- **Reason:** one statement of what a pronunciation holds, declared as the engine declares its other tables (`declared.py:1-2`), read once before any reader. Each field's presence is its readers': a field that every reader reads with a default of none may be absent, as the engine's own tests write it. The measure's model [S4] held `sources` and `targets` present too, and accepted every part that loads; the form accepts every part that model accepted.
- **Scope:** `narration/pronunciation.py`, `declared.py` and the one line of `review/listening_plan.py` that formats its error. The tests whose parts the form refuses are restated: `test_a_pronunciation_with_a_contradictory_target_is_not_read` (`tests/narration/test_pronunciation.py:255-261`) states a `normalization` and its target's `kind`, so that the stress check still refuses it; the three tests of `tests/review/test_listening_plan.py` whose parts state no `normalization` state an empty one.

### 3. The loader names a rule's withdrawn kind alone

- **Options:** (a) `_rules` gives the place of each rule whose kind it reads and nothing for the rest; a normalization that is no list, a rule that is no object and a rule that states no kind are the form's (decision 2), named wherever the part is read, under `readings` in the check; (b) the loader keeps its three lines, and `readings` names nothing more of a part whose rules the loader names.
- **Chosen:** (a).
- **Reason:** (a) states a rule's form once, in the form. (b) states it twice, in the loader and in the form, which every reader still needs outside the check; and `readings` could stay silent only by reading the loader's problems or by stating their condition a third time. A missing or unreadable file differs (decision 4): the loader names it for every source of an edition, so it is no fact of the pronunciation's form. The cost of (a): a film whose rule is no object now loads, and its first reader of the pronunciation refuses it, before any narration; the loader's requirement holds, since it no longer refuses what a later step refuses.
- **Scope:** the three lines of `declared_sources.py:212-220`; the refusal of a withdrawn kind, `english-name`, stays the loader's. `tests/test_film_editions.py:322-337` is restated so that the loader names only the withdrawn kind and a normalization that is no list loads; the three faults stand among the form's cases.

### 4. A pronunciation that is missing or cannot be read is the loader's

- **Chosen:** `pronunciation()` raises `UnreadablePronunciation`, a `PronunciationError`, for a file that is missing, that it cannot open or that is not JSON, in one line that names the file: "`<path>` does not exist; write the edition's pronunciation there", or "`<path>` cannot be read: `<error>`", the loader's words (`declared_sources.py:505`). `readings.check` names nothing more of that edition and returns at once, writing no plan, its report holding the edition and the pronunciation's path alone; outside the check, the line names the file once. A folder at the file's place is named once too, as a missing file: the loader names nothing unreadable at a place it names missing (`placement_problems`).
- **Reason:** the loader names both under `declaration` for every source of an edition; the question `readings` leaves readings that are not JSON to it in the same way (`narration/readings.py:454-456`). The edition's code leaves the message because the question names the edition (`check.py:335`) and the path names the file. The report gains no status, since nothing reads it (Context).
- **Scope:** `pronunciation()`, `readings.check` and `placement_problems`.

### 5. Each edition's question judges its own part's spoken form of a term

- **Chosen:** `term_failures` compares the declared terms with the edition's own pronunciation, the one `readings.check` has read; it reads no other edition's.
- **Reason:** the check asks every edition (`check.py:336`), so each part is judged once, under its own edition, where today it is judged under every edition. The guard of `check-each-normalizations-source`'s decision 3 (`narration/readings.py:425-428`) then has nothing to guard and leaves with the loop; its outcome holds: a refused pronunciation is named once, under its own edition, and the verdict is reached. The requirement that owns the rule, "Every language speaks a declared term by its declared form", says so.
- **Scope:** `term_failures`; `terms.parity_failures` judges the parts it is given as before, and its docstring says so. The case of `tests/narration/test_readings.py` that compared every edition's part is restated so that each edition's check names its own part.

### 6. Not Breaking, and no film's output bytes change

- **Chosen:** the Changelog records the Change under `Fixed`. Every edition's pronunciation that loads holds the form [S4]; the films at 0.22.3's forms meet it when they adopt. The form only refuses: every spoken text and every recording's request stay the same. Task 1.3 hashes the sample's verdict and its two occurrence plans at the lane's base, task 5.1 again at the head, and task 5.2 shows that nothing below `examples/` changed.
- **Reason:** this engine's Changelog marks **Breaking:** what a film must answer in its sources to adopt; no film that loads must; the engine contract keeps every film's output bytes (`AGENTS.md`, "Engine Contract").
- **Scope:** every film.

### 7. The tests and each file's room

- **Measured:** at `fd7388bb`, by ETHOS `0.2.0-beta.12`'s counter (`ethos.measure.effective_code_lines_for_source`), effective lines and room under 500 [S4]: `narration/pronunciation.py` 188 (312), `declared_sources.py` 425 (75), `narration/readings.py` 337 (163), `declared.py` 8 (492), `review/listening_plan.py` 380 (120); `tests/narration/test_pronunciation.py` 273 (227), `tests/test_film_editions.py` 478 (22), `tests/review/test_listening_plan.py` 342 (158), `tests/test_check.py` 371 (129). The two restated tests of decisions 2 and 3 change parts and expected lines, not their number of cases.
- **Chosen:** the form's cases stand in `tests/narration/test_pronunciation.py`, where the refusals of `_normalized` are tested today (`:222-237`), and move there with them; the check's cases, on the supplied copy of the sample, in `tests/test_check.py`. `tests/test_check.py` also takes the cases of the two Changes after this one; where a step of this Change would take it past 500, its check cases stand in `tests/test_check_pronunciation.py`, which takes the `copied` fixture from `tests/conftest.py` (`:312`) as `tests/test_check.py` does.
- **Reason:** ETHOS's pre-commit hook refuses a staged file of more than 500 effective lines; each case stands with the code whose behaviour it shows.
- **Scope:** the files this Change edits.

### 8. The release and the landing check

- **Chosen:** 0.41.0, under `Fixed`. The landing check is the one each Change has taken since `one-proof-per-head`'s decision 6 [S7]: once the Change's last code commit stands beneath the head, `ethos prove --host --execute --gate native-static --gate native-behavior --gate node-behavior --change name-each-pronunciation-fault-once --expect-head <head> --json`, in a host ticket of its own, in the bootstrapped lane.
- **Reason:** one proof of each head carries its verdict; the gates run every test this Change adds.
- **Scope:** this Change's entry in 0.41.0's Changelog and its own landing check.

## Risks / Trade-offs

- [A film's pronunciation holds a field of another form that no film measured holds] → the check names the file and the field, and the check reaches its verdict where it ended without one.
- [A rule that is no object is no longer refused when the film loads, but when its pronunciation is first read] → every reader reads it through `pronunciation()`, so it is refused before narration, and the check names it once (decision 3).
- [The form states again what `_normalized` refused] → the refusals move; `_normalized` keeps none.

## Migration Plan

Built in the 0.41.0 lane after `run-the-cmudict-test-in-every-proof`, and released in 0.41.0; `name-a-segment-whose-thoughts-do-not-read` rests on its form (that Change's decision 2). No film changes a file to adopt it. Each commit runs the hook and its task's focused tests; the landing check runs once (decision 8). To roll back, a film pins 0.40.x.

## Open Questions

None.

## Sources

- **[S1]** The engine's queue of 28 November 2026, section "The queue", rows 6o and 6p, in its copy `build/evidence/name-each-pronunciation-fault-once/sources/triage-engine-drafts-2026-11-28.md`, made whole by task 1.2 and listed in that folder's `SHA256SUMS`.
- **[S2]** The engine at `fd7388bb` (tag `v0.40.0`), read through Git on 30 November 2026, with its main specs.
- **[S3]** The independent review of `check-each-normalizations-source` in 0.40.0, `build/evidence/release-0.40.0/lane-evidence/check-each-normalizations-source/review-findings.md`, section "Outside this Change's scope", and its probes P5 and P8; its reading at the draft, the 6i result (A) of `reading-6h-6i-answers.md`, copied by task 1.2 beside [S1].
- **[S4]** This Change's measure, in its copy `build/evidence/name-each-pronunciation-fault-once/measure/`, made whole by task 1.2 and listed in that folder's `SHA256SUMS`, each script with its output, run on 30 November 2026: `probe_check.py`, each question of the check on copies of the sample at `fd7388bb`, one input changed; `probe_part_form.py`, a model of decision 2's form, with `sources` and `targets` present, over every part that loads and over faulty parts; `probe_part_keys.py`, every field the films' parts hold; `room.py`, the effective lines by ETHOS `0.2.0-beta.12`'s interpreter.
- **[S5]** The ETHOS film's repository, `ethos-film`, read through Git on 30 November 2026: its December lane at `0448cd4`; its `dev` at `65a7519`. The full DDWG film at `697f793`, the essentials film at `52483aa`; the fused DDWG film's two preview copies as files.
- **[S6]** The engine maintainer's record of the owner's words, `build/evidence/owner-words.md`: C-14 (a flaw is repaired fully) and C-5 (a fault is fixed at its owner).
- **[S7]** The Change `one-proof-per-head`, `openspec/changes/archive/2026-11-30-one-proof-per-head/`, design decision 6.
- **[S8]** The Change `run-the-cmudict-test-in-every-proof`, `openspec/changes/run-the-cmudict-test-in-every-proof/` of the 0.41.0 lane at `57c3b0f9`.
