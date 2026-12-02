## Context

The engine at `fd53086a`, the head of the 0.42.0 lane once `keep-each-retake-on-its-own-thought` (row 6z) and the slices 1 to 5 of `key-outputs-by-their-inputs` (row 8) had landed, read on 1 December 2026 [S5]. Paths are below `src/filmkit/` unless they name another root, and each `path:line` stands at that commit. The draft was first written at `4b4142d1`, once `release-a-retake-whose-speech-changed` (row 6t) had landed, and its measures of the films were taken on that engine; of the files below `src/` that it cites, `narration/retakes.py` and `narration/script_edits.py` have changed since, their cited lines moving by one and by six, and `tests/narration/conftest.py` has lost one effective line [S4].

- **How synthesis makes a run-on retake's take.** A cast's retake records its run-on text and its cut, "so synthesis narrates the same take and cuts it at the same sample without the aligner" (`narration/run_on.py:5-8`). `_record_child` writes the thought's request as `started`, synthesizes the thought with its run-on, and cuts it with `cut_run_on` (`narration/group_generation.py:178-215`, the request at `:183`, the cut at `:194-195`); it writes the take and its receipt, then the request as `received` (`:212-214`). `cut_run_on` raises where the cut lies outside the take or the 16-bit samples before it do not end naturally by `take_edges.ending` (`narration/run_on.py:111-123`). The raise leaves the request `started` and no take; the segment's process exits 1, the narration process fails (`narration/processes.py:229-237`), and the convergence's `narrate` raises `CalledProcessError` (`narration/converge.py:176-188`; `child_processes.py:512-531`). The next narration finds the request and refuses before replay (`narration/group_generation.py:157-175`); the convergence refuses before its first effect and names the file (`narration/converge.py:120-124`, `:162-173`, `:463-479`), as the specification of a run asked to end has it (`openspec/specs/narration-convergence/spec.md:261-279`).
- **What releases a retake today.** One rule, `retakes.stale_retakes`, names each retake that no longer binds its thought's speech, from the cast and the edition's thoughts alone: a key that names no thought, a recorded spoken text that is no longer the thought's, a run-on that is not the spoken text that follows (`narration/retakes.py:110-148`). The edit releases by it and names each release under its segment's `retakes_released` (`narration/script_edits.py:562-583`); the convergence releases by it before its first narration, writes the cast, names each released thought under the record's `retakes_released` and prints a `release` line (`narration/converge.py:32-36`, `:112-113`, `:438-448`, `:451-460`, `:489-494`). The main specifications state the run-on part as releasing a run-on retake whose words no longer follow (`openspec/specs/narration-convergence/spec.md:656-673`; `openspec/specs/script-edits/spec.md:221-223`); row 6t's deltas widen it to every retake that no longer binds its thought's speech. No rule reads a retake's take, and no requirement covers a recorded cut that new bytes no longer hold (`openspec/specs/narration-retakes/spec.md`, whole).
- **Why the bytes change.** A take's request names no library version, and since 0.39.0 moved the voice library a seed makes other bytes [S2]. A thought's take is filed under its segment's request, which names every thought's seed, so a retake of any thought of a segment makes the whole segment anew (`narration/converge.py:21-23`), each run-on retake of it cut again on the new bytes.
- **The fault** [S2]. In the fused film's preview of chapters 6 to 11 (ch6-11) on 0.41.0, the Chinese 24.10 was bound as a run-on retake at seed 91810 with its cut at sample 202320, measured on the earlier library's take of 355,200 frames. The narration made segment 24 anew; at 202320 the new take did not end naturally, `cut_run_on` raised, and the narration stopped 178 s into its ticket, its request left `started`. In the same run, 15.5's run-on retake, made anew, held at its cut 211920. The run's logs, which the diagnosis cites, have since been replaced by a later narration of that copy.
- **The films** [S3], read on 1 December 2026 twice: the sample at `4b4142d1` and a copy of it narrated on 0.41.0's supply, the ETHOS film at `65a7519` and its December lane at `954cbee`, `ddwg-film` at `697f793`, the essentials film at `52483aa`, and the fused film's two preview copies on 0.41.0, ch6-11 and the preview of chapters 1 to 5 (ch1-5). At the first read, 65 of 527 thought retakes read on; on the take each receipt holds for the thought, the cut holds for 64, 24.10 among them, its 0.35.0 take; ch1-5's Chinese 04.6 had been bound again since its receipt. At the second read, after both previews' Chinese casts had changed, 64 of 530 read on and the cut holds for all 64; 24.10 holds no retake.

| Edition                                  | Run-on retakes, first read | Run-on retakes, second read | Cut holds on the receipt's take |
| ---------------------------------------- | -------------------------- | --------------------------- | ------------------------------- |
| sample, English and Chinese, both copies | 0                          | 0                           | none to test                    |
| ch1-5, English                           | 8                          | 8                           | all                             |
| ch1-5, Chinese                           | 17                         | 17                          | 16, then 17                     |
| ch6-11, English                          | 11                         | 11                          | all                             |
| ch6-11, Chinese                          | 18                         | 17                          | all                             |
| the ETHOS film, Chinese                  | 2                          | 2                           | all                             |
| its December lane, English               | 1                          | 1                           | all                             |
| `ddwg-film`, English and Chinese         | 3 and 4                    | 3 and 4                     | all                             |
| the essentials film, English             | 1                          | 1                           | all                             |

The other editions of these films hold no run-on retake.

- **Room** [S4]. By ETHOS `0.2.0-beta.12`'s counter at `fd53086a`, in effective lines: `narration/run_on.py` 66, `narration/group_generation.py` 178, `narration/converge.py` 383, `narration/thought_groups.py` 482, `tests/narration/test_run_on.py` 141, `tests/narration/test_group_generation.py` 185, `tests/narration/test_converge_run_ons.py` 65. ETHOS's pre-commit hook refuses a staged file of more than 500.

## Goals / Non-Goals

**Goals:**

- A run-on retake whose cut does not hold on the take synthesis makes is released and named exactly once, in the convergence's record and report, as a retake that no longer binds its thought's speech is.
- Its thought is made at its segment's seed and judged, and a refused take of it goes to the rounds; no run of `filmkit narrate` stops on it.

**Non-Goals:**

- **A library version in a take's request,** which would make every take anew at each supply move (decision 1).
- **A request left `started`,** which a narration ended inside a thought leaves and the convergence refuses until it is inspected and removed, as the specification of a run asked to end has it.
- **The edit and the selection,** which release by the rule they release by today (decision 2).

## Decisions

### 1. What "the cut no longer holds" means

- **Rests on:** `cut_run_on` already tests a run-on's cut on the take synthesis makes, with no model but the voice that made the take (Context).
- **Options:** (a) on the take synthesized at the retake's seed, the cut lies inside the take and the 16-bit samples before it end naturally, `cut_run_on`'s test; (b) a retake bound to the library that measured its cut, released when the library moves; (c) the cut measured again with the aligner at synthesis; (d) the cut take written and left to the judgment's line `ending`; (e) the test on the take the receipt holds.
- **Chosen:** (a). (b) needs a library in the cast's form and releases retakes whose cut still holds, such as 15.5 [S2]: at a supply move every carried run-on retake, 64 in the films read, would be released and its thought judged again. (c) loads the aligner in synthesis for each run-on take and makes a cut no audition judged. (d) keeps a retake whose take does not end naturally, against the run-on's own rule (`narration/run_on.py:5-6`); a release the film declares for the thought's join would keep that ending (`take_edges.kept_ending`), and no release is named. (e) holds by construction, since synthesis writes a run-on take only where its cut holds [S3]; the question arises only when synthesis makes the take anew.
- **Scope:** `narration/run_on.py`: `cut_run_on` returns the samples before the cut where it holds and None where it does not, outside the take or inside its voice alike.
- **Decided by:** the engine's maintainer, on drafting (1 December 2026).

### 2. Where the release happens: synthesis records it, the convergence releases it

- **Rests on:** only synthesis meets the new bytes; the convergence writes the cast for its releases and bindings already (Context).
- **Options:** (a) the selection; (b) `filmkit edit`; (c) synthesis, writing the cast; (d) synthesis recording the refusal, and the convergence releasing it.
- **Chosen:** (d). (a) reads a narration's receipt, which a narration that stops does not write. (b) loads no model and holds no new bytes. (c) has a narration process write a tracked source of the film beside the node's declared outputs, while parallel processes narrate other segments. Synthesis: where `cut_run_on` gives None, `_record_child` writes no take and writes the thought's request as `{"state": "refused", "fingerprint", "cut_sample", "native_frames"}`, then raises an error of its own that names the thought and its cut, so that the narration fails as today and leaves the measure. The synthesis process's `main` refuses that error in one line on standard error that names the edition, the thought, and the retake's seed, cut and native length, as it refuses a narration process that fails, in one line that quotes the last lines of its log; the narration adds nothing to a step that fails and ends with the status 1. A `refused` request is no leftover, which the convergence reads as `started` alone; a narration that plans the thought again synthesizes it again and writes its request anew. The convergence: a function of `group_generation` says, for a thought the plan names, whether its current request stands refused in its segment's folder, by the request synthesis would plan for it, so the plan alone answers: one function of `thought_groups`, which loads no voice model, plans a thought's request, its fingerprint and its recording, and synthesis, this function and the check of a retained thought read it; before its first narration, beside the rule of row 6t, and after a narration whose process fails (`subprocess.CalledProcessError`), the convergence releases each run-on retake of the cast whose thought's current request stands refused, writes the cast, names each and narrates again. A failed narration with no such retake, and any other error of a narration, end the run with their failure, as today; each release removes a retake from a finite cast, so the run ends.
- **Scope:** `narration/group_generation.py`: `_record_child`, `_planned_child` and the function that reads a refused request; `narration/thought_groups.py`: the function that plans a thought's request; `narration/synthesis.py` and `narration/narrate.py`: their `main`; `narration/converge.py`: `converge` and a release function beside `without_stale_retakes`.
- **Decided by:** the engine's maintainer, on drafting (1 December 2026); the one line, the one planner and the release after a failed process alone on the independent review (2 December 2026).

### 3. What the record and the report say

- **Rests on:** the convergence names a release under `retakes_released` and in a `release` line, by its thought (Context); the specification exempts that key from a run that repeats nothing.
- **Chosen:** each released run-on retake is named once, by its thought, `segment.index`, in the run's `retakes_released`, in the order of its release, and in one `release` line of the report as the rule of row 6t's releases are; `docs/verbs.md` says so in a paragraph under the table of verbs, whose rows stay as they are: its rows (`:13-28`) are 535 characters each, the longest cell of its second column holds 443 and that of `filmkit narrate` (`:21`) 371, so a clause of more than 72 characters in that row would re-pad all 16 rows, where row 8 changes the review verb's row (`:26`). The refused request, in the thought's segment folder of recordings, keeps the cut and the native take's length that refused it. A thought two of whose retakes are released in one run is named once for each; that needs a run-on round's candidate whose synthesis gives other bytes than its audition did, which the engine relies on not to happen [S2, "Not established"].
- **Considered:** a key of its own for these releases, which would split one list of released retakes in two and change the record's form that `docs/verbs.md:21` describes.
- **Scope:** `narration/converge.py`; `docs/verbs.md`, a paragraph under the table of verbs.
- **Decided by:** the engine's maintainer, on drafting (1 December 2026).

### 4. What the released thought gets

- **Rests on:** the convergence's rounds and its run-on round (`narration/converge.py:15-26`).
- **Chosen:** the released thought is made at its segment's seed, with the rest of its segment at theirs, and judged by every line; a refused take gets candidates in the rounds that remain, and the run-on round may read it on again, its cut measured by the aligner on the current bytes. A thought released in the run-on round, when no round is left, is named unsettled, as a thought first refused by the last narration is.
- **The residual, as the rule leaves it:** a cut that still ends naturally on new bytes but falls elsewhere in the speech than the audition heard: inside the thought, or after the first sound of the words it reads into. The rule does not see it; the judgment does, by its lines `units`, `ending` and `phrase`, and the rounds retake it. It cannot be searched without the voice model; 15.5, the one cut the diagnosis names as made again on new bytes, had not been judged when its run stopped at 24.10 [S2].
- **Scope:** none beyond decision 2.
- **Decided by:** the engine's maintainer, on drafting (1 December 2026).

### 5. What each film's adoption changes

- **Rests on:** the films (Context).
- **Chosen:** no output byte, record or verdict of any film changes on adoption: every run-on retake read holds on the take its receipt holds, and a cut is tested again only when synthesis makes its segment anew. A film's next narration that makes such a segment anew releases a retake whose cut no longer holds and names it, in place of stopping. A request left `started` by an earlier engine, as 0.41.0's narration left the request of 24.10 in the fault, still stops the narration until it is removed, as today. Not breaking: no declaration, source or report changes form; a request file gains the state `refused`.
- **Scope:** the films' adoption; the engine changes no film's source.
- **Decided by:** the engine's maintainer, on drafting (1 December 2026).

### 6. Place in 0.42.0, the files it shares, and the landing check

- **Rests on:** the lane's Changes at `fd53086a` and the drafts beside this one [S5].
- **Shared files:** with `release-a-retake-whose-speech-changed` (row 6t), landed and not yet archived: the `narration-convergence` specification, whose requirement "A convergence releases a retake that no longer binds its thought's speech before it narrates" row 6t names and this Change modifies, so that its scenario of a run-on that still follows holds only where no run-on retake's current request stands refused. With `judge-a-takes-phrase-ends-as-the-assembly-decodes-it` (row 6ab): `CHANGELOG.md` and the `narration-convergence` specification, another requirement. With `key-outputs-by-their-inputs` (row 8), whose slices 1 to 5 have landed: `CHANGELOG.md`; `docs/verbs.md`, where it changes the review verb's row (`:26`) and this Change adds a paragraph under the table (decision 3); and the `narration-convergence` specification, its requirement "A narration asks the plan before any model loads". Row 8's task 6.3, in its slice 6, turns `evidence_paths` to resolved places, and the function of decision 2 reads the segment folders through the plan that reads it. With `run-the-browser-tools-as-the-engine-tools-run` (row 8b), `move-coverage-and-node-to-latest-stable` (row 15c) and `release-a-takes-tail-breath` (row 6aa): `CHANGELOG.md` alone.
- **Chosen:** this Change lands after row 6ab and before row 8's slice 6, so that row 8 carries one more reader of the narration's folder, and is archived after row 6t, whose requirement its delta modifies. The landing places each Change's changelog entries on the head it lands on. The landing check is the lane's one check after the last Change of 0.42.0 lands, held for every Change of the lane in a host ticket of its own: its gates run the engine's whole suites, and the host's admission rules let no two tickets do the same work for one head.
- **As landed:** the Change landed after row 8's slice 6 and after the sections of row 6af that came before it, not before slice 6: slice 6 (`cdee04dc`) had landed before the Change was read at `0568a5f6` and built, and turned `evidence_paths` to put a whole narration's receipt, alignment and transcript in the node's key folder, while the recordings folder keeps its place. The function of decision 2 so reads the segment folders through `evidence_paths` as slice 6 left it; `speech_jobs` and the synthesis process plan the same folder, and the Change's tests and the convergence's, synthesis's and the thought groups' reader cases pass on the landed head (task 1.1). The choice above stands as written; this records the order the lane took.
- **Scope:** this Change's place in the lane.
- **Decided by:** the engine's maintainer, on drafting (1 December 2026).

### 7. The tests, within the ceiling

- **Rests on:** Room (Context); the cases that assert today's raise (`tests/narration/test_run_on.py:64-68`; `tests/narration/test_group_generation.py:210-214`) and the convergence's release cases (`tests/narration/test_converge_run_ons.py`).
- **Chosen:** written first and seen to fail at the base: `cut_run_on` gives None for a cut at the take's start, past its end and inside its voice, in place of raising; synthesis of a run-on thought cut inside its voice writes no take, records the request `refused` with the cut and the native length, and raises the error that names the thought; a thought whose request stands refused is synthesized again when planned; a convergence whose narration stand-in refuses 26.1's run-on once releases it, names it once and narrates again, and one whose earlier narration left the refusal releases it before it narrates; a narration that fails with no refused request ends the run and releases nothing. A seeded case at seed 20261201 drives 200 runs of the convergence with a narration stand-in that refuses a random set of run-on retakes over random narrations and fails otherwise at random: every refused retake is released and named once, each run ends within one narration more than it released retakes, and a failure with no refusal ends it. The files grow to about 141, 200 and 130 effective lines (est.); `narration/group_generation.py` to about 192 and `narration/converge.py` to about 410 (est.). One convergence with stand-ins takes about 0.04 s in the file's cases at `fd53086a`, its six cases 1.29 s in all [S4]; the seeded case's 200 runs, each of a few narrations, take about 10 to 30 s (est.), within the two minutes a focused test file is held to, and its count of runs is cut to fit should they not.
- **Scope:** `tests/narration/test_run_on.py`, `tests/narration/test_group_generation.py`, `tests/narration/test_converge_run_ons.py`.
- **Decided by:** the engine's maintainer, on drafting (1 December 2026).

## Risks / Trade-offs

- [A cut that holds on new bytes may fall elsewhere in the speech than the audition heard (decision 4)] → the judgment judges the take by every line and the rounds retake it; no model-free search reaches it.
- [A refused request names no library, so after a later supply move the convergence would release a retake whose cut might hold again] → it releases before it narrates and the thought is made at its segment's seed and judged; the cost is a judgment and, where refused, a round.
- [Each release makes the thought's segment anew] → the segment's other thoughts are made at their own seeds; a narration of one segment costs what the convergence already pays for a retaken thought.

## Migration Plan

Built and landed in 0.42.0's lane on `fd53086a` or a later head (decision 6) and released in 0.42.0. A film adopts with no change of its sources (decision 5). Each commit runs ETHOS's pre-commit hook and the focused tests of its task; the lane's one landing check and the release's proof of its archived head each run in a host ticket of their own. To roll back, revert the Change's commits; a request file a narration wrote `refused` then stops each narration until it is removed: the convergence names before it opens a run only the requests a narration left `started` (`leftovers`), so the run opens, and synthesis then fails with "Unresolved native utterance; inspect before replay", naming no file.

## Open Questions

None.

## Sources

Each source that task 1.2 copies stands in `build/evidence/release-a-run-on-retake-whose-cut-no-longer-holds/` of the lane, whole, listed with its SHA-256 in that folder's `SHA256SUMS`; a path below names its copy there. The scripts read the films and the engine checkout only; each run held a light-work slot, one at a time.

- **[S1]** The engine's queue of 28 November 2026, as it stood on 1 December 2026, section "The queue", rows 6ab and 6ac: `queue-rows-6ab-6ac.md`.
- **[S2]** The diagnosis of the fused film's move to 0.41.0, 1 December 2026, read only, section 2 and "Not established": `diagnose-sound-zh-04-3.md`.
- **[S3]** The films' run-on retakes and their cuts on the takes their receipts hold, read twice: `measure/run_on_cuts.py`, `measure/out/run-on-cuts-first.jsonl` and `measure/out/run-on-cuts.jsonl`, with their runs' times.
- **[S4]** The effective lines by ETHOS `0.2.0-beta.12`'s counter (`ethos.measure.effective_code_lines_for_source`) at `4b4142d1`, `5a259f37` and `fd53086a`: `measure/count.py` and `measure/out/effective-lines.out`; the time of the cases of `tests/narration/test_converge_run_ons.py` at `fd53086a`: `measure/out/converge-run-ons.out` and `measure/out/converge-run-ons.time`.
- **[S5]** The engine at `fd53086a`, read on 1 December 2026, with its main specifications and the designs, specifications and tasks of the lane's Changes; the drafts of rows 6aa and 6ab beside this one.
