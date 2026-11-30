## Why

An edition's pronunciation may cite a source for each of its targets and each of its normalization rules. Since 0.31.0 the engine refuses a target whose source neither the edition's pronunciation nor the declaration's `[pronunciation]` table lists, wherever the pronunciation is read (`narration/pronunciation.py:66-83`, the targets at `:74-81`) [S2]. A rule's source is read by nothing: `validate_part` reads the targets alone, and every reader of a rule takes its display form, its spoken form and its kind (`narration/pronunciation.py:203-231`; `declared_sources.py:205-223`) [S2].

The ETHOS film adopted three Chinese homophones on 3 November 2026, each citing `measured-misreading`; two stand, 去虫 for 去重 and 就荡 for 就当, the third having left with its words on 9 November. No list held that source until its December lane listed it on 30 November, and no release refused them; the commit that lists it names the check as the engine's to add [S3]. The essentials film's two Chinese homophones cite the same source, which no list of its holds [S6]. The engine's queue asks for the check (row 6i) [S1].

Where a film declares `[[narration.terms]]`, the readings check of each edition reads every edition's pronunciation to compare the terms' spoken forms, and a pronunciation the engine refuses there escapes the check's question `readings`: the check then ends without a verdict and names no other finding (`narration/readings.py:409-424`; `check.py:332`). This stands at 0.39.0 for a target's source; a light run confirms it [S6]. The ETHOS film's December edition declares terms in its task 6.5 [S3].

## What Changes

- **A normalization rule's source is found as a target's is:** in its edition's pronunciation or in the declaration's `[pronunciation]` table, or the pronunciation is refused wherever it is read, first by the check's question `readings`, before narration. The refusal names the file, the rule by the form it respells and the form it gives, and the source, and names every citation that no list holds, the targets' and the rules', at once.
- **A pronunciation refused in a film with declared terms is a finding of its own edition's question.** The comparison of the terms' spoken forms leaves out an edition whose pronunciation the engine refuses, and that edition's question names the refusal once, beside every other question's findings; the comparison is judged again once the pronunciation reads.
- **What stays:** a rule that cites no source is read as before, as a target that cites none is; every spoken text the rules derive, and so every recording's request; the loader's reading of each rule's kind.
- **Out of scope:** asking every rule to cite a source; making a take bind only the part of the pronunciation that the narration reads, which the design names as the place where a later Change would join.

**Breaking:** a film whose normalization rule cites a source that no list holds is refused until it lists the source, in its edition's pronunciation or, where more than one edition cites it, in the declaration's table. Of the films measured on 30 November 2026, the ETHOS film's December lane lists its source since `8c033b5`; the essentials film's dev head holds two such rules and stands at 0.22.3's forms until it retires at the fused DDWG film's first release (D-72); the fused film's preview copies, the full DDWG film and the sample hold no rule that cites a source [S3] [S5] [S6]. No film's output bytes change.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `spoken-readings`: the source a normalization rule cites is found in its edition's pronunciation or in the declaration's table, as a target's is, or the pronunciation is refused, and the readings check names that refusal under the refused edition alone.

## Impact

- **Engine:** `narration/pronunciation.py` (`validate_part` reads each rule's source beside each target's; the docstrings of the module, `PronunciationError`, `pronunciation` and `validate_part`); `narration/readings.py` (`term_failures` leaves out of the terms' comparison an edition whose pronunciation is refused; the module docstring's sentence on sources, `:7-9`); `film.py` (the docstring of `Pronunciation`, `:691-695`, which names the sources the targets cite).
- **Tests:** `tests/narration/test_pronunciation.py`, `tests/test_check.py`.
- **Documentation:** `CHANGELOG.md`, under `Changed`, marked **Breaking:**, and under `Fixed`.
- **Kept as they are:** `check.py`, `declared_sources.py`, every rule's derivation of spoken text, and the sample's tracked files.
- **Films:** as the Breaking entry above states. A film that lists a source in its edition's pronunciation changes that file's bytes, which each take of the edition binds (design decision 4).
- **Time:** one lookup a rule, in a check that reads files only.
- **Release:** 0.40.0, after `bind-a-reference-recording` in that lane. It shares no requirement with `check-the-readings-at-check`, the queue's row 6h; both edit `narration/readings.py`, this one `term_failures` and the docstring's sentence on sources (`:7-9`), that one its `check` and the docstring's paragraph on what the check reports (`:34-37`), and both add cases to `tests/test_check.py`, so either lands first and the second rebases those lines.

Owner: the engine's maintainer.

## Sources

Numbered as in the design.
