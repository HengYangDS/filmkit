## Why

A thought whose takes end inside their last syllable is narrated on into the words that follow it and cut in the quiet between them; its retake records those words with its seed and its cut (`run_on`). `filmkit edit` keeps a retake bound to its thought's own text, and nothing to the words its run-on reads into: an edit that changes the following thought keeps the retake, and narration then reads on into words the film no longer says [S1, row 6m]. The ETHOS film's December edition met it: `filmkit edit --sheets` released the retakes of the thoughts it changed and kept the Chinese 03.6 retake, whose run-on quoted the former 03.7, so the film removed that entry by hand; its Chinese 05.7 retake already quoted a former 06.1 before that run [S2; S3].

The end state: an edit that changes a thought releases every take whose words it changes, those a neighbour's run-on reads into among them; the convergence releases, before it narrates, a run-on whose words a change of the pronunciation alone has changed; and a retake is bound only with the words that follow its thought.

## What Changes

- **An edit releases a run-on retake whose words no longer follow its thought.** After an edition's edits, every run-on retake of a segment the edited script holds, the edited segments' and every other's, is held to a run-on's form and to the spoken text that follows its thought in the edited script, read by the engine's one rule of what follows a thought; one that fails either is released and named in its segment's entry under `retakes_released`, a segment that no edit changed among them. A dry run reports the same. A binding of the edition's reference recording in the same edit acts on the retakes that the release leaves, so each released retake is named once.
- **The convergence releases such a retake before it first narrates.** `filmkit narrate` asks the same question of the cast over the current script and pronunciation once, before it narrates, and releases each one and names it in its record, which names the releases of its own run alone; synthesis refuses none for its run-on's words. The narration run alone, as the design's Non-Goals name it, after a change of the pronunciation and with no edit or convergence since, narrates such a thought with its run-on as recorded.
- **A binding refuses a run-on that no longer follows.** Binding an audition's proposals, or a convergence's choices, refuses a proposal whose run-on is not the spoken text that follows its thought now, as it refuses one whose own spoken text is not current, naming the edition and the thought and asking for the thought to be auditioned again.
- **One rule of what follows a thought.** The rule that reads the following thought's spoken text, with its word space where two Latin words meet, takes the edition's thoughts in narration order, read from a receipt by the audition and the convergence's run-on round, or derived from a script through the edition's pronunciation by the edit, the binding and the convergence's release.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `narration-retakes`: a binding refuses a proposal whose run-on no longer follows its thought.
- `narration-endings`: one rule gives what follows a thought, read from a receipt or derived from a script.
- `narration-convergence`: the convergence releases a run-on retake whose words no longer follow before it narrates.
- `script-edits`: an edit releases each run-on retake of the edition whose words no longer follow its thought, and names it; a binding that changes the voice releases the retakes that release leaves.

## Impact

- **Engine:** `narration/run_on.py` (the rule over an edition's thoughts in order, and the two readings of those thoughts); `narration/retakes.py` (the run-on retakes that no longer read into what follows, and the binding's refusal); `narration/script_edits.py` (the release after an edition's edits, and the entry of a segment that no edit changed); `narration/audition.py` (it calls the rule with a receipt's thoughts); `narration/candidates.py` (the edition's code before each of the binding's refusals); `narration/converge.py` (it calls the rule with a receipt's thoughts, and releases the stale run-ons before it first narrates).
- **Tests:** cases in `tests/narration/test_run_on.py`, `tests/narration/test_retakes.py`, `tests/narration/test_script_edits.py`, `tests/narration/test_sheets.py`, `tests/narration/test_converge.py` and `tests/narration/test_converge_run_ons.py`, which holds the convergence's release cases, each red at the lane's base and green after.
- **Documentation:** `docs/verbs.md` (what the edit's report names, and what `filmkit narrate` releases), the docstrings of `narration/retakes.py`, `narration/run_on.py`, `narration/script_edits.py` and `narration/converge.py`, and `CHANGELOG.md`.
- **Films** (design decision 5): no output byte of any film changes on adoption, and no film must act. A film's next edit or convergence of an edition releases each run-on retake there whose words no longer follow, which that edition's narration then makes anew: the fused DDWG film's preview copies hold 8 such retakes of their 61 run-on retakes; by display text, every run-on of `ddwg-film`'s and the essentials film's casts follows, and both pin 0.22.3; the ETHOS film's `dev` branch (`65a7519`), which pins 0.22.3, holds one, its Chinese 05.7, where nothing changes, since the December lane supersedes the branch; the ETHOS film's December lane and the sample hold no run-on retake.
- **Release:** 0.41.0, in its lane after `name-each-pronunciation-fault-once` and `name-a-segment-whose-thoughts-do-not-read` (design decision 6); not breaking, since no film changes a source to adopt and the binding's new refusal reaches only audition proposals below `build/`.

Owner: the engine's maintainer.

## Sources

Numbered as in the design.
