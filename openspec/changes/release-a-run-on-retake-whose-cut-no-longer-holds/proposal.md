## Why

A run-on retake whose recorded cut no longer ends its take stops the whole narration, and nothing releases it. Synthesis narrates a run-on retake's thought into the words that follow and cuts it at the sample its audition measured, without the aligner (`narration/run_on.py:5-8` at `fd53086a`); where the take does not end naturally there, `cut_run_on` raises (`:111-123`), the segment's process exits 1 and the narration ends (`narration/group_generation.py:178-215`; `narration/processes.py:229-237`). A take's request names no library version, so after the voice library moved in 0.39.0 a seed makes other bytes. In the fused film's preview of chapters 6 to 11 on 0.41.0, the Chinese 24.10, bound at seed 91810 with its cut at sample 202320 measured on the earlier library's take, stopped the narration 178 s into its ticket [S2]. The specifications release a run-on retake only where the words after it no longer follow (`openspec/specs/narration-convergence/spec.md:656-673`; `openspec/specs/script-edits/spec.md:221-223`), so neither `filmkit edit` nor the convergence releases it. The engine's queue holds it as row 6ac [S1].

## What Changes

The end state: a run-on retake whose cut no longer holds on the take as it stands is released and named exactly once, in the report and the record that name a retake that no longer binds its thought's speech, and its thought is judged and retaken by the narration's own rounds; no run of `filmkit narrate` stops on it.

- **The cut holds or it does not, by the test synthesis makes today.** On the take synthesized at the retake's seed, the cut lies inside the take and the 16-bit samples before it end naturally (`run_on.cut_run_on`). `cut_run_on` says so in place of raising.
- **Synthesis records the refusal.** Where the cut does not hold, synthesis writes no take of the thought and records its request as `refused`, with the cut and the native take's length, in place of leaving it `started`; the narration that made the take still fails, in one line that names the edition and the thought, and `filmkit narrate` releases the retake, as below.
- **The convergence releases it.** Before its first narration, and after a narration whose process fails, `filmkit narrate` releases each run-on retake of the cast whose current request stands refused, names it under `retakes_released` in `convergence.json` and in a `release` line of its report, as it names a retake that no longer binds its thought's speech, and narrates again. A failed narration that leaves no such request ends the run as today.
- **The thought is then the rounds'.** The released thought is made at its segment's seed and judged by every line; a refused take gets candidates in rounds, and the run-on round may read it on again with a cut measured on the current bytes.
- **What stays:** a run-on retake whose cut holds is cut there, as today; `filmkit edit` and the selection release by the rule they release by today; a request left `started`, as an earlier engine leaves one, still stops the narration until it is removed, as today.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `narration-retakes`: synthesis records a run-on retake's request as refused where its cut does not end the take naturally, and writes no take of it.
- `narration-convergence`: a convergence releases a run-on retake whose request stands refused, names it once and narrates its thought again; row 6t's requirement on a retake that no longer binds its thought's speech releases nothing for a run-on that still follows only where no run-on retake's current request stands refused.

## Impact

- **Engine:** `narration/run_on.py` (`cut_run_on` says whether the cut holds); `narration/group_generation.py` (`_record_child` records a refused request and raises an error that names the thought; whether a planned thought's request stands refused; `_planned_child` narrates a refused request again); `narration/thought_groups.py` (the one planner of a thought's request); `narration/synthesis.py` (`main` refuses a cut that does not hold, and a narration process that fails, in one line that names the edition); `narration/narrate.py` (`main` adds nothing to a step that fails); `narration/converge.py` (the release of a refused run-on before the first narration and after a narration whose process fails).
- **Tests:** `tests/narration/test_run_on.py`, `tests/narration/test_group_generation.py`, `tests/narration/test_converge_run_ons.py`, `tests/narration/test_synthesis_processes.py`, `tests/narration/test_narrate.py`, `tests/narration/conftest.py` and `tests/test_ending.py`.
- **Documentation:** `docs/verbs.md` (a paragraph under the table of verbs); `CHANGELOG.md` under `Unreleased`, `Fixed`.
- **Films** (design decision 5): no output byte, record or verdict changes on adoption. Of the 64 run-on retakes the films hold at the second read, the cut holds on the take each receipt holds for every one; a retake's cut is tested again only when synthesis makes its segment anew, and a cut that no longer holds then is released in the run in place of stopping it [S3].
- **Release:** 0.42.0, after `judge-a-takes-phrase-ends-as-the-assembly-decodes-it` (row 6ab), chosen before the slice 6 of `key-outputs-by-their-inputs` (row 8) and landed after it, archived after `release-a-retake-whose-speech-changed` (row 6t) (design decision 6); not breaking.

Owner: the engine's maintainer.

## Sources

Numbered as in the design.
