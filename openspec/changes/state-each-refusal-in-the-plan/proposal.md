## Why

`filmkit plan` states each node's state, reasons, classes, last seconds and readiness, and each host program that heavy work lacks, but not what `filmkit build` or `filmkit narrate` will refuse. The build decides its refusals in one function, `refusals` (`graph/build.py:214-246` at `34817587`), which only the build calls (`:274`), so a session that checks a step's readiness before a host ticket must re-derive the build's rule by hand. On 1 December 2026 the plan of the ETHOS film's December edition called `narrate:zh` stale and ready, a ticket was queued for `filmkit build sound:all`, and after 677 s in the queue the build refused in 2 s because "narration is no build's" [S1]. The same day, in the fused film's preview of chapters 1 to 5, `filmkit narrate --edition zh` ran 1008 s of GPU work before the selection refused a record of the owner's hearing of zh 02.10: the narration made segment 02 anew, the record named the earlier take, and a take made anew on the newer voice library has other bytes [S2]. Nothing told the session before the ticket that segment 02 would be made anew or that the record lay in it. The engine's queue holds both cases as row 6y [S1].

## What Changes

The end state: before any ticket, `filmkit plan`, in its text and under `--json`, states every refusal that `filmkit build` of its targets, or `filmkit narrate` of each edition it lists, would make on the inputs as they stand, each from the function that makes it, and names each record of hearing that the next selection refuses or whose take the next narration makes anew. A readiness check reads the engine's own rule and keeps no copy of it, and the plan imports no MLX module.

- **The build's refusals, from `refusals`.** The plan asks `refusals` and `missing_tools` over the same judged nodes the build judges, the narrations that the target `all` does not list among them, and states each refusal under `refusals` with the command `filmkit build <targets>`; the missing host programs stay under `missing_tools`, now with those that a narration's tools name for `all`.
- **The narration's refusals, asked before its first effect.** One function, `foreseen`, collects every refusal that an edition's inputs hold where every run, or its first narration, reads them: the pause policy, the dictionary, a request left started, the former record, a cast or reference recording that the synthesis's request refuses, each segment that synthesis refuses before replay on the cast the first narration narrates, the recognizer and the aligner where either is not placed at its pinned revision, the voice where the first narration generates a segment, and the count of the narration's processes where it narrates. `filmkit narrate` asks the plan's readiness and then `foreseen` for every edition asked before any edition converges, so a refusal it met after its first effect, or after another edition's GPU work, comes first; the plan states the same lines with the command `filmkit narrate --edition <code>`.
- **Records of hearing ahead of the selection.** For each edition whose narration it judges and calls ready, the plan names, from the selection's own comparison (`hearings.stale`), each record that settles a line and names another take than the one the selection would select, and each record of a thought whose segment the next narration makes anew, which the selection refuses unless the new take has the same audio.
- **The plan stays clear of the MLX runtime.** What `foreseen` reads moves into modules of the narration that import no MLX module: the synthesis's planning half into `narration/jobs.py`, the admission's checks into `narration/admission.py`, the dictionary's check into `narration/recognition.py`; a test fails where the plan imports `mlx` or `mlx_audio`.
- **What stays:** the build, its schedule and its exit statuses; the plan's nodes and its exit status; the weights' SHA-256, still compared where each model loads; what a round reads after a judgment; keeping a heard take when its segment is narrated anew, which row 6ad adds after this Change and which names such a record `kept`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `run-records`: the plan states each refusal of the build of its targets and of each listed narration, each from the function that makes it.
- `narration-convergence`: a narration refuses, before its first effect and for every edition asked, what its inputs refuse where every run or its first narration reads them; the plan names each record of hearing that the next selection refuses or whose take the next narration makes anew.

## Impact

- **Engine:** `graph/plan.py` (the plan keeps the closure it judged); `graph/cli.py` (the plan's `refusals` and `hearings`, in text and JSON; `filmkit narrate` asks every edition's refusals first; `narrated`'s docstring); `narration/narrate.py` (the readiness line from given entries); `narration/admission.py`, new (`foreseen`, `first_cast`, and the admission's checks and the releases moved from `narration/converge.py`); `narration/converge.py`; `narration/jobs.py`, new (the synthesis's planning half, row 6ac's reader of a refused request, and a job's state, which the dry run already prints); `narration/synthesis.py`; `narration/carry.py` (it reads `jobs`); `narration/recognition.py` and `narration/judgment.py` (the dictionary's check moved); `narration/group_generation.py` (it imports row 6ac's reader back from `jobs`); `narration/hearings.py` (the records ahead of the selection); `narration/snapshots.py` (a snapshot placed, read without hashing).
- **Tests:** `tests/speech_models.py`, new; `tests/graph/conftest.py`, `tests/graph/stand_ins.py`, `tests/graph/sample_sound.py`, `tests/narration/conftest.py`; `tests/graph/test_build_schedule.py`, `tests/graph/test_cli.py`, `tests/graph/test_foreseen.py`, new; `tests/narration/test_snapshots.py`, `tests/narration/test_synthesis.py`, `tests/narration/test_narrate.py`, `tests/narration/test_converge_fit.py`, `tests/narration/test_selection.py`, `tests/narration/test_converge.py` and `tests/narration/test_carry.py`. `tests/narration/test_converge_edges.py`, `test_converge_run_ons.py`, `test_converge_rate.py`, `test_units_line.py` and `test_converge_fit_refusals.py` reach the new checks, and `tests/narration/test_converge_carried.py` and `tests/test_ending.py` the moved planning; all run unchanged.
- **Documentation:** the module docstring of `graph/cli.py`; `docs/verbs.md`, a paragraph under the table of verbs; `CHANGELOG.md` under `Unreleased`, `Added` and `Changed`.
- **Films** (design decision 7): no output byte, run record or verdict of any film changes. The plan's text gains lines and its JSON two keys. A narration that its inputs refuse is refused before its first effect, exit 1, where today some such refusals end it as a failure to finish, exit 2, after it has written its record and the cast; with `--edition all`, no edition converges while any edition is refused. A readiness check of the films' coordinator's chains can drop its copies of the build's rule and of the models' check.
- **Release:** 0.44.0, the second of its four Changes, after `read-a-takes-frames-and-quiet-in-one-place` (row 6ai) and before `stop-the-rounds-of-a-thought-refused-alike` (row 6ae) and `keep-a-heard-take-when-its-segment-is-narrated-anew` (row 6ad); built and landed whole (design decision 8); not breaking.

Owner: the engine's maintainer.

## Sources

Numbered as in the design.
