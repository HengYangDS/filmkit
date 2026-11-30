## Context

The engine at `b7b0669f`, read on 30 November 2026 [S4]. Paths are below `src/filmkit/` unless they name another root, and lines are at `b7b0669f`; no commit since `v0.40.0` (`fd7388bb`) changed a file this design cites below `src/`, `tests/` or `openspec/specs/`, and the 0.41.0 lane's commits up to `dac4508e`, its head when this Change was built, changed none of them: task 1.1 read every site again there, and each stands as cited (the Change before this one in the lane, `refuse-a-caption-term-no-line-holds`, was not yet built, so its head was not yet the base).

- **What a retake holds.** A thought's retake is `{"seed", "text_sha256"}` and may add `spoken_sha256` and `run_on` (`narration/retakes.py:1-10`, `:24-26`, `:29-36`). A run-on is `{"spoken_text", "cut_sample"}`: the spoken text the take reads on into and the sample at which it is cut (`narration/run_on.py:1-8`, `:100-109`).
- **What a run-on's words are.** They are the spoken text of the thought that follows in the film, across a segment's end, with a word space where two Latin words meet (`narration/run_on.py:31-56`). The audition and the convergence read them from the narration receipt (`narration/audition.py:133-137`; `narration/converge.py:281-285`), and the binding writes them beside the seed (`narration/retakes.py:103-137`, the entry at `:130-135`).
- **What a run-on does to a take.** Synthesis narrates the thought's spoken text followed by the run-on's and keeps only the samples before `cut_sample` (`narration/group_generation.py:184-195`), so the words a run-on reads into are never heard; the run-on is part of the thought's request (`narration/thought_groups.py:77`) and so of its fingerprint. The cut was found in the quiet after the thought's last aligned unit, on the take the audition made reading into those words (`narration/run_on.py:59-82`; `narration/judgment.py:428-460`). Another following text makes another take, whose cut is found only by narrating and aligning it again.
- **What binds a retake today.** Synthesis refuses a retake whose text or spoken text is not its thought's, and checks only the form of its run-on (`narration/retakes.py:56-73`); the binding refuses a proposal whose text or spoken text is not current (`:123-128`). The requirement "A retake binds the speech it was auditioned on" names the text and the spoken text.
- **What an edit does to retakes.** For each segment whose thoughts changed, each retake moves to the one thought that still has its text, or is released (`narration/script_edits.py:176-198`; `narration/retakes.py:140-157`): `rebind` names a released retake by its former index and keys a moved one by its new index. A retake moves with its run-on as written, and the retakes of a segment whose thoughts did not change are not read (`narration/script_edits.py:157-164`). `edit(...)` returns the edited script and cast at `:520`; the entries are keyed and each segment's caption lines and readings carried after it (`:521-523`), every entry of a segment that authors its lines gaining `caption_lines` (`:578-581`). `filmkit edit --sheets` derives one rewrite of each segment with a changed thought and applies it through the same edit (`narration/sheets.py:22-31`).
- **When a pronunciation alone changes what follows.** A change of an edition's pronunciation changes the spoken text of the thoughts it normalizes, and its SHA-256 binds every recording of the edition, so the next narration makes each take anew; a run-on retake is narrated again with its seed and its run-on as recorded. The convergence, `filmkit narrate`, binds the cast's retakes already, and narrates first after `begin(...)` (`narration/converge.py:416-418`).
- **What the ETHOS film met** [S2; S3]. At `081bbd7`, before the sheets were entered, its Chinese cast held two run-on retakes: 03.6, reading on into 03.7, and 05.7, whose run-on quoted 06.1 with words that 06.1 no longer said (在干活, 编好). The sheets run (`44815ec`) released 05.7, whose own text changed, and kept 03.6, whose own text did not, though its run-on quoted the former 03.7; the commit removed 03.6's entry by hand. The voice binding of task 7.1 (`0448cd4`) then released every retake of both casts. The film's `dev` branch, at 0.22.3 (`65a7519`), still holds 03.6 and 05.7; the December lane supersedes it.
- **The fault, on the sample.** This draft's light run [S5]: in a scratch clone of the lane at `b7b0669f`, two run-on retakes seeded in the sample's Chinese cast, 01.1 reading on into 01.2 and 03.2 into 04.1, then `filmkit edit --edits` replacing a phrase in 01.2 and one in 04.1. The edit exited 0, released 04.1's own retake, and kept both run-on retakes with run-on texts the script no longer says.
- **Run-on retakes in the films** [S6], by the engine's own rule of what follows a thought, read only on 30 November 2026: the fused DDWG film's preview copies (`fused-picture/preview-035-ch1-5`, `preview-035-ch6-11`) hold 61 run-on retakes, 8 of which read on into words that no longer follow (Chinese 02.7 and 09.2; Chinese 15.6, 24.6, 27.4 and 29.1; English 26.6 and 29.1); the ETHOS film's December lane holds none, at `0448cd4` and at `592cf2d`, whose casts hold 8 Chinese and 6 English retakes, none with a run-on; the sample holds none. `ddwg-film` at `697f793` and the essentials film at `52483aa` pin 0.22.3, whose pronunciation stands at no place the engine at `b7b0669f` reads, so their spoken texts were not derived; compared by display text [S8], each of `ddwg-film`'s 3 English and 4 Chinese run-on retakes and the essentials film's 1 English one reads on into the thought that follows, and the essentials film's Chinese cast holds none.
- **Room.** By ETHOS `0.2.0-beta.12`'s counter (`ethos.measure.effective_code_lines_for_source`) at `b7b0669f` [S5], and the same at `dac4508e` by task 1.1, in effective lines: `narration/script_edits.py` 410, `narration/retakes.py` 103, `narration/run_on.py` 58, `narration/audition.py` 205, `narration/converge.py` 336; `tests/narration/test_script_edits.py` 314, `tests/narration/test_retakes.py` 194, `tests/narration/test_run_on.py` 110; at `dac4508e`, `tests/narration/test_converge.py` 413 and `tests/narration/test_sheets.py` 199, which tasks 3.3 and 3.2 change [S10]. ETHOS's pre-commit hook refuses a staged file of more than 500.

## Goals / Non-Goals

**Goals:**

- After any edit of an edition, and before its convergence first narrates, every retake of the edition reads on, if at all, into the words that follow its thought.
- A binding writes no run-on that no longer follows.
- One rule says what follows a thought, whether it is read from a receipt or derived from a script.

**Non-Goals:**

- **A new take at the edit.** The edit loads no model; the narration makes the released thought's take anew, and its convergence reads it on again where its ending needs it (decision 1).
- **What nothing enforces between edits.** The edit releases a run-on made stale by an edit of its neighbour, or by a change of the pronunciation, since it derives what follows through the current pronunciation (decision 3); the binding refuses a proposal that carries one (decision 4); the convergence releases one before it first narrates (decision 7). The narration run alone, `python -m filmkit.narration.narrate --language <code>` without `--converging` (`narration/narrate.py:1-13`, `:145-168`), run after a change of the pronunciation with no edit or convergence since, narrates such a thought with its run-on as recorded, and nothing releases it there; `filmkit narrate` is the convergence (`graph/cli.py:403-413`).
- **A retake whose own spoken text a pronunciation changed.** Synthesis refuses it, and no verb releases it (`narration/retakes.py:66-73`); it is the same kind of gap from another cause, for a queue row of its own.

## Decisions

### 1. Release such a retake, never refresh it

- **Rests on:** the take is a function of the seed and the whole text read, and its cut was measured on that take (Context); the edit loads no model; the convergence narrates a released thought at its segment's seed, judges it, and for a thought still refused tries run-on candidates and binds its choice (`narration/converge.py:3-27`, step 4).
- **Options:** (a) keep the retake, as today; (b) refresh it: write the new following text and keep the seed and the cut; (c) release it and name it.
- **Chosen:** (c). (a) narrates the thought reading on into words the film does not say. (b) writes a take that no audition made or judged, with a cut measured on another take; synthesis would find out only at narration, where `cut_run_on` refuses a cut that does not end naturally (`narration/run_on.py:85-97`). (c) keeps the retake's contract: a seed stands only for the speech it was chosen on, and the narration's own convergence finds a run-on again where the thought needs one. A stale run-on is never heard, since synthesis keeps only the samples before the cut (Context); what the release protects is the take's ending, judged against a continuation the film no longer has, and what it costs is the convergence's run-on round, on the GPU, where the thought needs a run-on again.
- **Scope:** every run-on retake of an edition that an edits file or a sheets run names, or that `filmkit narrate` converges.
- **Decided by:** the engine's maintainer, on opening the lane (drafted 30 November 2026).

### 2. One rule of what follows a thought

- **Rests on:** the rule reads a receipt's records today (`narration/run_on.py:31-56`); the edit and the binding hold a script and the edition's pronunciation, from which each thought's spoken text is derived (`narration/pronunciation.py:277-287`), and a receipt that is current holds the same texts.
- **Chosen:** `following_spoken_text` takes the edition's thoughts in narration order, each as its segment, its index and its spoken text, and keeps its join rule; `receipt_thoughts(records)` reads them from a receipt, for the audition and the convergence, and `script_thoughts(script, contract)` derives them from a script, for the edit and the binding. The run-on retakes whose words no longer follow are one function of `narration/retakes.py`, `stale_run_ons(cast, thoughts)`, which the edit, the binding and the convergence ask, the convergence over `script_thoughts` of the current script (decision 7).
- **Considered:** comparing a run-on with the following thought's display text, which differs from its spoken text wherever the pronunciation normalizes a word, and has no word space where two Latin words meet.
- **Scope:** `narration/run_on.py`, `stale_run_ons` and their callers: the audition, the convergence, the edit and the binding; the convergence reads a receipt's thoughts for its run-on round and derives the current script's for its release.
- **Decided by:** the engine's maintainer, on opening the lane (drafted 30 November 2026).

### 3. The edit releases them over the whole edition and names each

- **Rests on:** a run-on can read into the next segment (Context), so the segment whose thought changed is not always the one whose retake reads into it; and a retake that was stale before the edit, as the ETHOS film's 05.7 was, is the same fault.
- **Chosen:** right after `edit(...)` returns (`narration/script_edits.py:520`), before the entries are keyed and the lines and readings carried, the edit asks `stale_run_ons` of the edited cast over `script_thoughts` of the edited script, through the current pronunciation, and releases each one; a retake keyed to an index that no thought of its segment has, and one whose thought an edit leaves the edition's last, so that no thought follows it, are released as stale. A retake that `rebind` moved and the release then releases is named by its index before the edit, as `retakes_released` names every other (`narration/retakes.py:140-157`; `narration/script_edits.py:420-431`), so that two released retakes never share one name. A released retake is named in its segment's entry under `retakes_released`, and leaves `retakes_moved` where it had moved; a segment whose thoughts no edit changed gets an entry as a segment whose caption lines alone were broken again gets one (`narration/script_edits.py:593-599`). A dry run reports the same. Every other retake is kept.
- **Considered:** a key of its own beside `retakes_released`: a released retake is released whatever the reason, and the film does the same for each, narrating its thought anew.
- **Scope:** `filmkit edit`, with edits or sheets, and its dry run.
- **Decided by:** the engine's maintainer, on opening the lane (drafted 30 November 2026); the index that names a moved retake the release releases, by the films' coordinator, 30 November 2026, on the re-check of the answers [S9, 6m finding 4].

### 4. The binding refuses a run-on that no longer follows

- **Rests on:** the binding refuses a proposal whose spoken text is not current (Context), and an audition made before an edit of the following thought proposes a run-on that the edit has made stale.
- **Chosen:** `bind_proposals` refuses a proposal whose `proposed_run_on` is not the spoken text that follows its thought in the current script, naming the thought, as it refuses stale spoken text; a convergence binds its choices at once, so its run-ons are current. The requirement that owns the binding's refusals, "An audition's proposal binds the speech it narrated", states it.
- **Scope:** `bind_proposals`, which an audition's `apply` and a convergence call.
- **Decided by:** the engine's maintainer, on opening the lane (drafted 30 November 2026).

### 5. What each film's adoption costs

- **Rests on:** the films' run-on retakes (Context).
- **Chosen:** the release writes no source and changes no take until a film edits or converges an edition. Not breaking: no film must change a source to adopt, and the binding's new refusal reaches only audition proposals, which stand below `build/runtime/work/auditions` (`narration/audition.py:66`), no tracked source. Then:

  | Film                                   | What its next edit of an edition does                                                                                                                                                                                                                                                                            |
  | -------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
  | Fused DDWG film                        | releases and names each of the 8 run-on retakes of its preview copies whose words no longer follow, if its lane carries those casts; the narration makes those thoughts' takes anew and its convergence reads them on again where they need it, so the edition's narration and what is built from it change then |
  | `ddwg-film` (tracked), essentials film | nothing: by display text every run-on of both casts follows (Context); both pin 0.22.3 and meet this Change only when they adopt 0.41.0; the essentials film retires at the fused film's first release (D-72)                                                                                                    |
  | ETHOS film, December edition           | nothing: at `592cf2d` its casts hold no run-on retake                                                                                                                                                                                                                                                            |
  | Sample                                 | nothing: it holds no run-on retake, so its output bytes stay as they are; the tests use stand-ins                                                                                                                                                                                                                |

- **Scope:** the films' adoption; the engine changes no film's source.
- **Decided by:** the engine's maintainer, on opening the lane (drafted 30 November 2026).

### 6. Order in 0.41.0 and the landing check

- **Rests on:** the queue places row 6m in 0.41.0 [S1]; the lane holds `run-the-cmudict-test-in-every-proof`, which changes no file this Change changes below `src/`. At the lane's head `eaf5b02b`, `name-each-pronunciation-fault-once` and `name-a-segment-whose-thoughts-do-not-read` change no file this Change changes but `CHANGELOG.md`'s Unreleased section, and `refuse-a-caption-term-no-line-holds` (row 6l) changes `docs/verbs.md`, the check's row. The draft `record-the-hearing-of-a-term-reference` (row 6n) changes `narration/converge.py`, `tests/narration/test_converge.py` and the paragraph of `docs/verbs.md:45` that this Change changes too.
- **Chosen:** this Change's base is the head of the Change before it in the lane, which task 1.1 reads; the lane opens 6l first, and whichever of this Change and 6n opens second carries the other's lines of `narration/converge.py`, `tests/narration/test_converge.py` and `docs/verbs.md:45` as its base holds them. Its landing check is the one the lane states for every Change since `one-proof-per-head`: the three behaviour gates on its head in a host ticket of its own (task 6.3).
- **Scope:** this Change's place in the lane.
- **Decided by:** the engine's maintainer, on opening the lane (drafted 30 November 2026).

### 7. The convergence releases them before it first narrates; synthesis does not refuse them

- **Rests on:** a change of the pronunciation alone changes what follows a thought and binds every recording, so the next narration makes the take anew with its run-on as recorded (Context); the convergence writes the cast's retakes already; synthesis's `apply_retakes` sees one segment (`narration/retakes.py:80-91`), while a run-on reads across a segment's end.
- **Options:** (a) leave it to the next edit; (b) synthesis refuses such a retake; (c) the convergence releases it before it first narrates.
- **Chosen:** (c): `converge` asks `stale_run_ons` of the cast over `script_thoughts` of the current script once, after `begin(...)` and before it first narrates (`narration/converge.py:416-418`), releases each one and names it in its record; narration then makes those segments anew, and the run-on round finds a run-on again where a thought needs one. (a) leaves the outcome to whether an unrelated edit comes first. (b) stops narration with no verb that releases the retake, so a person removes it by hand, as the ETHOS film did for 03.6, which is what this Change ends.
- **Scope:** `filmkit narrate`; the narration run alone keeps its behaviour, as the Non-Goals state.
- **Decided by:** the films' coordinator, 30 November 2026: the release, on the independent reading of this draft's Open Question 1 [S7]; that the requirement states no behaviour of the narration run alone, which the Non-Goals name, on the re-check of the answers [S9, 6m finding 2].

## Risks / Trade-offs

- [A film's next edit releases run-on retakes it did not expect] → the report names each; its narration makes those takes anew, as it does for a changed thought.
- [A released thought needs a run-on again] → the convergence's run-on round tries one for a thought still refused (decision 1); a GPU round where the release costs one.
- [A neighbour's spoken text changes by its pronunciation alone] → the convergence releases the retake before it narrates (decision 7); the narration run alone narrates it as recorded until then (Non-Goals).
- [The rule over a script disagrees with the rule over a receipt] → one function reads both (decision 2), and task 2.1 holds both readings to the same texts on the sample, under the requirement "A run-on reads into the next words with a word space".

## Migration Plan

Built in 0.41.0's lane on the head of the Change before it and released in 0.41.0. A film adopts with no change of its sources: its next edit of an edition releases and names each run-on retake whose words no longer follow, and its narration makes those takes anew (decision 5). Each commit runs ETHOS's pre-commit hook and the focused tests of its task; the landing check runs as decision 6 states, and the release's archived head is proved once, each in a host ticket of its own. To roll back, revert the Change's commits; no film's source holds anything only this Change writes.

## Open Questions

None.

## Sources

Each source that task 1.2 copied stands in `build/evidence/release-a-retake-whose-run-on-changed/`, whole, listed with its SHA-256 in that folder's `SHA256SUMS`; a path below names its copy there.

- **[S1]** The engine's queue of 28 November 2026, as it stood on 30 November 2026, section "The queue", row 6m: `sources/triage-engine-drafts-2026-11-28.md`.
- **[S2]** The ETHOS film's December lane, `ethos-film-worktrees/20261129-ethos-film-december-edition`: its Chinese cast and script at `081bbd7` and `44815ec`, read through Git, and the message of `44815ec`, read on 30 November 2026; its `dev` branch at `65a7519`, as the independent reading [S7] read it.
- **[S3]** The independent reading of that film's round 3, section "Faults outside the round", item "Retakes": `sources/efdec-engine-reading-r3.md`.
- **[S4]** The engine at `b7b0669f` (the 0.41.0 lane) and at `fd7388bb` (`v0.40.0`), read on 30 November 2026, with its main specs.
- **[S5]** This draft's light run and counts, in `measure/`: `seed_run_ons.py`, `edits-6m.json`, the edit's report `edit-6m.report.json` and the cast's diff after it `edit-6m.cast-after.diff`; the effective lines `effective-lines.out` by `count.py`.
- **[S6]** This draft's probe, `measure/probe_run_ons.py` and its output `measure/probe_run_ons.out`, run on 30 November 2026 with the engine at `b7b0669f`, read only.
- **[S7]** The independent reading of this draft, 30 November 2026, with its answer to this draft's former Open Question: `sources/reading-6m-6q/findings.md`, beside the reading's brief `sources/reading-6m-6q/brief.md`.
- **[S8]** This draft's probe of the films that pin 0.22.3, `measure/probe_display_run_ons.py` and its output `measure/probe_display_run_ons.out`, read through Git on 30 November 2026.
- **[S9]** The re-check of the answers to the readings of this draft and of rows 6n and 6q, 30 November 2026, with the films' coordinator's decisions on its findings: `sources/reading-6m-6n-6q-recheck/findings.md`.
- **[S10]** Task 1.1's reading at `dac4508e`: `base/sites-dac4508e.txt`, the cited sites and the empty `git diff --stat b7b0669f dac4508e -- src tests openspec/specs`, and `base/effective-lines-dac4508e.out`, the effective lines by `measure/count.py`.
