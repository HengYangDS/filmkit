## Why

A thought's retake binds its chosen seed to the speech it was auditioned on: its text, the spoken text the edition's pronunciation derived from it and, for a run-on, the words it reads on into. A pronunciation edit that respells a word of a retaken thought leaves its retake recording the former spoken text, which synthesis refuses, asking for a new audition. No verb releases it: `filmkit edit` moves or releases each retake of a thought it changes and releases each run-on retake whose words no longer follow, and `filmkit narrate` releases only the latter, so a person removes the entry by hand [S1, row 6t]. On a copy of the sample, after a rule respelled a word of the English 02.3, the convergence and an edit of another thought each released 02.2's run-on retake and kept 02.3's, which the narration's plan then refused [S2].

## What Changes

The end state: an edit that changes what a retake says releases that retake by one rule, whatever changed it: its thought, a neighbour its run-on quotes, or, for a retake that records the spoken text it was auditioned on, a pronunciation it reads. The rule `release-a-retake-whose-run-on-changed` gave the edit and the convergence is that rule's owner; this Change extends it to the retake's own speech.

- **One rule says which retakes no longer bind their speech.** A thought retake of a segment the edition's script holds no longer binds where its key names no thought of its segment, where it records a spoken text other than the one the edition's pronunciation now derives from its thought's text, or, for a run-on, where its run-on is no run-on in form or not the spoken text that follows its thought, or no thought follows it. A retake that records no spoken text binds by its text alone, as synthesis reads it.
- **The edit releases each such retake and names it.** After an edition's edits, `filmkit edit`, with `--edits` or `--sheets`, releases every retake of the edition the rule names, a retake whose own speech a pronunciation edit changed among them, and names it under its segment's `retakes_released`, a segment whose thoughts no edit changed among them; a dry run reports the same.
- **The convergence releases each such retake before it first narrates.** `filmkit narrate` asks the same rule of the cast over the current script and pronunciation once, before it narrates, releases each retake it names and names each in its record under `retakes_released`.
- **The binding of a reference recording acts on the retakes the release leaves**, as it does today on those the run-on release leaves; each released retake is named once.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `narration-retakes`: one rule names a retake that no longer binds its thought's speech: keyed to no thought, recording a spoken text the pronunciation no longer derives, or reading on into words that no longer follow.
- `script-edits`: an edit releases each retake of the edition that rule names; the binding of a reference recording acts on the retakes that release leaves.
- `narration-convergence`: the convergence releases each such retake before it first narrates.

## Impact

- **Engine:** `narration/retakes.py` (the rule, `stale_retakes`, in place of `stale_run_ons`, one condition more); `narration/script_edits.py` and `narration/converge.py` (each calls the rule, and names its release, by the new name; no other change of behaviour); the binding of proposals in `narration/retakes.py` keeps its refusals and their words.
- **Tests:** cases in `tests/narration/test_retakes.py`, `tests/narration/test_script_edits.py` and `tests/narration/test_converge_run_ons.py`, each written after the rule's rename, red there and green once the rule is extended; the two existing calls of `stale_run_ons` in `tests/narration/test_retakes.py` call the rule by its new name.
- **Documentation:** the rule's conditions once, in the docstring of `stale_retakes` in `narration/retakes.py`, which the docstrings of `narration/run_on.py`, `narration/script_edits.py` and `narration/converge.py`, a comment of `narration/converge.py` and the docstring of `tests/narration/test_converge_run_ons.py` name; `docs/verbs.md` (the rows of `filmkit narrate` and of the edit kind `reference`, and the paragraph on the edit's report); `CHANGELOG.md`.
- **Films** (design decision 4): no output byte of any film changes on adoption, and no film must act: no cast the probe read holds a retake whose recorded spoken text its edition's pronunciation no longer derives [S3]. The sample holds no retake that records a spoken text, so its output bytes stay as they are.
- **Release:** 0.42.0, in its lane after 0.41.0's release (design decision 5); not breaking.

Owner: the engine's maintainer.

## Sources

Numbered as in the design.
