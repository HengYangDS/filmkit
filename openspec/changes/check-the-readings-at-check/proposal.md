## Why

An edit that changes a segment's text carries each part-of-speech reading keyed by an offset with its word, and names each heteronym occurrence it adds as to record (0.39.0's `edit-from-an-approved-sheet`; `narration/script_edits.py:581-601`). At 0.39.0 the first command that refuses such an occurrence, or a key that no longer names one, is `filmkit review prepare`, which derives the listening plan after the edition is narrated, drawn and assembled (`review/round.py:233`; `review/listening_plan.py:226-231`, `:405-419`) [S2]. `filmkit check`, which every heavy or GPU node waits for (`graph/chain.py:175-176`, `:423-425`), asks each edition's readings through `narration/readings.py` and reads neither the edition's analyst readings nor the plan's heteronyms (`check.py:328-333`; `narration/readings.py:427-477`), though its record already binds those readings (`graph/bindings.py:143-144`) [S2].

The ETHOS film held this derivation in its own test, which imported `filmkit.review.listening_plan` (`tests/test_film.py:12`, `:42-45` at `800e7b1`); its December lane deleted that test in `d82ee49`, since `filmkit.api` offers no such derivation, and its task 6.5 relies on `filmkit check --read-only` to hold the listening plan's readings as well as the readings and terms it already checks [S3]. The engine's queue asks the check to derive them (row 6h) [S1].

## What Changes

- **The check's `readings` question derives each edition's heteronym occurrences as the listening plan does.** Its findings gain, for each edition, all at once and in the script's order: each heteronym occurrence whose part of speech the edition's readings do not record, with the parts it reads and the field to record it under, or record as one the heteronym does not read; each recorded key that names no heteronym occurrence, with the target that reads the occurrence where one does; and a readings file that the readings' form does not hold, which `filmkit edit` refuses in the same words. Each line names the edition and the term with its key, or the readings file and its field; a readings file that is not JSON is the loader's to name.
- **One derivation serves the check and the review.** The listening plan derives one edition's occurrences and every gap in one function, gathering every gap where it raised at the first; `filmkit review prepare` refuses with the same lines, every edition's at once, and film-engine's scenario of the plan says so.
- **What stays:** the check's questions, its verdict's keys and its bindings; `filmkit.api`; the edit verb; the plan's entries for a film whose readings are whole. A film's own test of the derivation is no longer needed, since the check that narration waits for asks it.
- **Out of scope:** moving the analyst readings' form and the occurrence derivation out of `review/` into the narration's readings, which the design names as the place a later Change would join; a refusal by `filmkit edit` itself, whose report already names each occurrence to record.

**Breaking:** a key at an occurrence that another target reads, which the review kept and nothing read, is refused until the film removes it or drops that target so that its heteronym reading applies. Of the films measured on 30 November 2026, the ETHOS film's December lane holds one, `leads` at `04:1941` in its English readings, and the engine derives that edition's readings the same without it; the fused DDWG film's preview copies, the full DDWG film and the essentials film hold none [S8]. Otherwise the refusal moves earlier and asks nothing new of a film: a film whose readings and scripts pass the review passes this question, and one that edited its scripts since is refused at the check for what the review would refuse. No film's output bytes change.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `spoken-readings`: the readings check reads the listening plan's derivation, whatever the schema version, and refuses its gaps, each heteronym occurrence without its recorded part of speech and each recorded key without its heteronym occurrence, and names readings of another form; the released scenario of a version 1 contract says that the watched characters are not checked.
- `film-engine`: the listening plan's refusal names every gap of every edition at once, before it writes.

## Impact

- **Engine:** `review/listening_plan.py` (one derivation of an edition's occurrences and its gaps, in the script's order; the readings' one reader refuses a file of another form in the derivation's line; the plan refuses with every gap; the docstrings of the module and of `Readings`); `narration/readings.py` (its `check` asks the derivation of the pronunciation and the script it has read; the module docstring); `check.py` (the module docstring's `readings` entry, `:15-16`).
- **Tests:** `tests/review/test_listening_plan.py`, `tests/test_check.py`.
- **Documentation:** `docs/verbs.md` (the paragraph on what an edit carries, `:44`); `docs/film-layout.md` (the readings' form); `CHANGELOG.md`, under `Changed`, marked **Breaking:**.
- **Kept as they are:** `check.py`'s `QUESTIONS` and `words`, `graph/bindings.py`, `api.py`, `narration/script_edits.py`, and the sample's tracked files. A passing film's verdict, occurrence plans and listening plan keep their bytes (design decision 5).
- **Films:** the ETHOS film's December edition passes the question once its task 6.5 records the readings its edits move or add, which the task already asks, and answers its key `leads` `04:1941`; the fused DDWG film's preview copies are checked at acceptance; the full DDWG film and the essentials film stand at 0.22.3's forms and take the check at their own adoption, the essentials film retiring at the fused film's first release (D-72) [S5].
- **Time:** the derivation reads the scripts, pronunciations and readings that the check already reads; the acceptance times the sample's check at the base and at the head.
- **Release:** 0.40.0, after `bind-a-reference-recording` in that lane. It shares no requirement with `check-each-normalizations-source`, the queue's row 6i; both edit `narration/readings.py`, this one its `check` and the docstring's paragraph on what the check reports (`:34-37`), that one `term_failures` and the docstring's sentence on sources (`:7-9`), and both add cases to `tests/test_check.py`, so either lands first and the second rebases those lines.

Owner: the engine's maintainer.

## Sources

Numbered as in the design.
