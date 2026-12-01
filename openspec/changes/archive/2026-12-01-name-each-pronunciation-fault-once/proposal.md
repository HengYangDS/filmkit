## Why

`filmkit check` asks every question of a film's sources at once and reaches one verdict, a finding for each fault (`check.py:1-4`; film-engine's requirement "One command checks a film's sources at once") [S2]. An edition's pronunciation breaks that contract in three ways, each measured on copies of the sample at `fd7388bb` (tag `v0.40.0`) [S4]:

- **A pronunciation of a form its readers cannot read ends the check without a verdict.** A normalization entry that is no object raises `AttributeError` from `validate_part` (`narration/pronunciation.py:79-84`), though the loader names it under `declaration` (`declared_sources.py:217-218`). So do a normalization that is no list, a rule without its kind or its display form, a rule of an unknown kind, a homophone that is not one for one, a rule with an empty form, a target that is no object or names no term, a pronunciation that holds no object, and one that is not JSON, which the loader names too (`declared_sources.py:564-568`): eleven inputs, eleven checks without a verdict. The queue holds the first as row 6o [S1] [S3].
- **A missing pronunciation is named twice, the second time with its edition twice.** `declaration` names the missing file (`declared_sources.py:559-563`), and `readings` adds `zh: zh: content/zh/pronunciation.json does not exist…`: `pronunciation()` puts the code in its message (`narration/pronunciation.py:60`), and the question prefixes it again (`check.py:335`). The queue's row 6p [S1] [S3].
- **In a film that declares a term, one part's fault is named under every edition.** Where the English normalization gives a declared term no spoken form, both `zh:` and `en:` name `content/en/pronunciation.json`, since each edition's question compares every edition's part (`narration/readings.py:425-433`) [S4]; the reader of 0.40.0's `check-each-normalizations-source` met the same [S3].

The owner wants a flaw repaired fully (C-14), at the place that owns it (C-5) [S6].

## What Changes

- **An edition's pronunciation has one declared form, held where it is read.** `pronunciation(code)`, the function every reader passes through, holds the part to the fields its readers read, each present where a reader reads it with no default: an object that states its `normalization` rules, each with a `display` and a `spoken` form of one or more characters and the kind `homophone` or `name`, a homophone respelling two or more characters one for one; whose `sources`, `targets` and `embedded_names`, where it states them, are lists; whose sources each state an `id`; whose targets each state a `term` and a `kind` text, and a `target_reading` text where they state one, as each does in an edition whose language reads Han characters by their pinyin; whose citations each name a source's id or a list of them; and whose embedded names are texts of one or more characters. A part of another form is refused in one line that names the file and each field at once, as a readings file of another form is (`review/listening_plan.py:131-136`). The three refusals of a rule in `_normalized` (`narration/pronunciation.py:228-241`) and the loader's three lines on rules (`declared_sources.py:212-220`) become this form's.
- **A pronunciation that is missing or cannot be read is the loader's to name.** `pronunciation()` raises it as `UnreadablePronunciation`, in a line that names the file and no edition, and the question `readings` names nothing more of that edition, as it names nothing more of readings that are not JSON (`narration/readings.py:454-456`).
- **Each edition's question judges its own part's spoken form of each declared term**, so a part's fault is named once, under its edition, as the requirement that owns that rule now says.
- **What stays:** the loader's refusal of each withdrawn key and kind; each target's stress and every citation, as `validate_part` checks them; every spoken text and every recording's request; the check's questions and its verdict's keys.
- **Out of scope:** the inner form of a target's `lexical_stress`, which `_check_stress` reads as before; a form that refuses the fields no reader reads; the forms of a film's other sources. The design names where each would join.

Not **Breaking:** every edition's pronunciation that the engine loads today holds the form: the sample's, the ETHOS film's December lane's at `0448cd4` and the fused DDWG film's two preview copies' [S4]. The full DDWG film, the essentials film and the ETHOS film's `dev` stand at 0.22.3's form: one contract for both editions, which the loader has refused since 0.30.0. They meet this form when they adopt. Where the check ended without a verdict it names the fault. No film's output bytes change.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `spoken-readings`: an edition's pronunciation is held to the form its readers read wherever it is read, and the check names each of its faults once: a missing or unreadable file under `declaration`, every other under its own edition's `readings`; a declared term's spoken form is judged under each language's own edition alone.

## Impact

- **Engine:** `narration/pronunciation.py` (the form, `UnreadablePronunciation`, `pronunciation`, `_normalized`, the docstrings of the module and `PronunciationError`); `declared_sources.py` (`_rules` names nothing, and its docstring and `withdrawn_problems`' say so; `placement_problems` names nothing unreadable at a place it names missing); `narration/readings.py` (`check` names nothing more of a pronunciation the loader names; `term_failures` reads the edition's own part; the module docstring's sentence on sources, `:7-10`); `declared.py` (one function that names each field of a validation error, and the one type of a text of one or more characters, which the form reads); `review/listening_plan.py` (`edition_readings` reads it); `narration/terms.py` (the docstring of `parity_failures`, which judges the parts it is given).
- **Tests:** `tests/narration/test_pronunciation.py`, `tests/test_film_editions.py` (the loader's lines on rules, `:322-337`), `tests/review/test_listening_plan.py` (three parts that state no normalization; the plan's refusals of a pronunciation that is missing or not JSON), `tests/narration/test_readings.py` (the term case that compared every edition's part), `tests/test_check.py`, or `tests/test_check_pronunciation.py` where `tests/test_check.py` would pass 500 effective lines (design decision 7).
- **Documentation:** `docs/film-layout.md`, the pronunciation's row; `CHANGELOG.md`, under `Fixed`.
- **Kept as they are:** `check.py`, every spoken text, and the sample's tracked files.
- **Time:** one validation of each part where it is read, in a check that reads files only; tasks 1.3 and 5.1 time the sample's check.
- **Release:** 0.41.0, first of the three Changes drafted for rows 6k, 6l, 6o and 6p. `name-a-segment-whose-thoughts-do-not-read` rests on its form and edits `narration/readings.py` and `tests/test_check.py` after it; `refuse-a-caption-term-no-line-holds` edits `tests/test_check.py` after both. It follows `run-the-cmudict-test-in-every-proof`, whose `filmkit supply source` its tasks run, and shares with it only `CHANGELOG.md`'s Unreleased section.

Owner: the engine's maintainer.

## Sources

Numbered as in the design.
