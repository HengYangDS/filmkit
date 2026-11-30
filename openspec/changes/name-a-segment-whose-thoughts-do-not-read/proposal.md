## Why

`filmkit check` asks every question of a film's sources at once and reaches one verdict, a finding for each fault (`check.py:1-4`; film-engine's requirement "One command checks a film's sources at once") [S2]. A segment whose thoughts do not read ends it without one. Measured on copies of the sample at `fd7388bb` (tag `v0.40.0`), each with one input changed [S4]:

- **Its text is not its thoughts joined, or a thought ends no sentence.** `authored_groups` raises a `ValueError` that names no segment (`narration/thought_groups.py:94-110`), and three questions let it escape: `concepts` (`check.py:326`, through `concepts.py:382` and `:323`), `register` (`check.py:333`, through `concepts.places`, `register/__init__.py:401`) and `readings` (`check.py:337`, through `narration/pronunciation.py:282`). The queue holds it as row 6k [S1]; the reader of the draft of 0.40.0's `check-the-readings-at-check` found it, and that Change left it to this row [S3].
- **Its spoken text is not the one its edition's normalization gives its thoughts**, as after a rule is added: `readings` escapes with "Utterance groups change the declared speech mapping" (`narration/pronunciation.py:284-286`), and a segment without `spoken_text` with a `KeyError` there. The same reader named this second escape of the thoughts' plan [S3].
- **Where the segment marks anchors, one fault is named twice.** A text edited by hand in an anchored segment is named by `anchors` (`narration/anchors.py:172-178`) and, word for word, by `picture_reads`, whose derived timeline places the anchors through the same rules (`narration/anchors.py:237`; `picture/anchor_reads.py:93-96`).

The owner wants a flaw repaired fully (C-14), at the place that owns it (C-5) [S5].

## What Changes

- **The owners of a segment's rules name the segment and every rule it breaks**, raising `ThoughtsError`, a `ValueError`. `authored_groups` owns the thoughts' rules: it states no text; its thoughts are not a list of two or more texts with words; they do not join to its text; a numbered thought ends no sentence. `native_utterance_plan` owns the spoken text's rule: the segment states none, or one other than its edition's normalization gives its thoughts, which the line then states; a segment that states none is named so in the same line as its thoughts' rules where they do not read.
- **The question `readings` names each segment whose thoughts do not read, once, under its edition**, by its `ThoughtsError`: all at once, and nothing more of that edition, as it names a refused pronunciation and nothing more.
- **A segment that marks anchors is named by `anchors` alone** where its plain thoughts or text are not its anchored ones; one predicate of `narration/anchors.py` states that condition for both questions.
- **`concepts` and `register` judge such a segment's words as one place**, its text, as one function beside `authored_groups` gives a segment's words, which the timeline the picture reads is derived from too; or none where it states no text, named by the segment, as `en 01`, read an exception that names one of its thoughts at that place, and name nothing of its thoughts.
- **`picture_reads` names nothing that `anchors` names**: an edition whose script breaks its anchors' rules is not drawn, and its picture reads are recorded as not loaded, with that reason. The timeline it derives reads a segment that states no text as an empty text, with no words.
- **What stays:** the rules of a segment's thoughts and of its anchors; every place's name where the thoughts read; the check's questions and its verdict's keys; narration, which refuses such a segment as before.
- **Out of scope:** a verb that derives a segment's spoken text again after its edition's normalization changes (Open Question 1); a script whose segments are not objects with an id; a script that keeps no derived copy of its text.

Not **Breaking:** the check refuses what narration already refuses, through the same two functions (`narration/synthesis.py:281`), and names it where it ended without a verdict. A film whose narration runs passes as before. No film's output bytes change.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `film-engine`: the check names a segment whose thoughts do not read once, under `anchors` where its anchored thoughts name it and else under its edition's `readings`, judges its words as one place in every other question, reads an exception at one of its thoughts there, and reaches its verdict; the picture reads draw each edition whose anchors keep their rules and record each other as not loaded, with that reason.

## Impact

- **Engine:** `narration/thought_groups.py` (`ThoughtsError`, `authored_groups`, `segment_words`), or `narration/thoughts.py` where `narration/thought_groups.py` would pass 500 effective lines (design decision 7); `narration/pronunciation.py` (`native_utterance_plan` raises `ThoughtsError`); `narration/readings.py` (`check` names each segment whose thoughts do not read; the module docstring's paragraph on what the check reports, `:34-41`); `narration/anchors.py` (one predicate for an anchored segment's plain fields, read by `segment_anchors`; `derived_timeline` reads each segment's words through `segment_words`, a segment that states no text as an empty text, `:283`, and its docstring says so, `:28-32`); `concepts.py` (`thoughts`, which reads `segment_words`, read by `edition_places`, `declarations` and `unnumbered`; the place that stands for a thought's name, read by `number_parity`); `register/__init__.py` (reads that place for an exception's); `picture/anchor_reads.py` (an edition whose anchors break is recorded as not loaded; its docstring); `check.py` (the docstring's entries of `readings` and `picture_reads`, `:15-25`).
- **Tests:** `tests/narration/test_thought_groups.py`, `tests/narration/test_pronunciation.py` (its matches at `:334-336` and `:338`; the spoken text's lines), `tests/narration/test_anchors.py` (a timeline over a segment that states no text; an edition whose mark does not close, recorded as not loaded), `tests/test_concepts.py`, `tests/register/test_register_check.py`, `tests/test_check.py`, or `tests/test_check_thoughts.py` where `tests/test_check.py` would pass 500 effective lines (design decision 7).
- **Documentation:** `CHANGELOG.md`, under `Fixed`.
- **Kept as they are:** `narration/synthesis.py`, `narration/judgment.py`, and the sample's tracked files.
- **Time:** none measurable: each segment's thoughts are read as before, once.
- **Release:** 0.41.0, after `name-each-pronunciation-fault-once`, on which it rests: that Change's form refuses a rule's fault before any thought is read, so the plan of a segment raises only the segment's own error (design decision 2). It follows `run-the-cmudict-test-in-every-proof`, whose `filmkit supply source` its tasks run.

Owner: the engine's maintainer.

## Sources

Numbered as in the design.
