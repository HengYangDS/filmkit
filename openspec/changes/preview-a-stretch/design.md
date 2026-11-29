## Context

The engine at `c3209cc` (tag `v0.37.0`), read through Git on 29 November 2026 [S3], with `read-the-space-around-a-label` (the first Change of 0.38.0) as its base. Paths are below `src/filmkit/` and lines are at `c3209cc`.

- **Staging a stretch is already possible.** `rendering.stage_picture(edition, output, duration, width, height, start=0, *, captions=True)` (`picture/rendering.py:248-310`) takes a fractional start and a whole duration, admits the two sizes of `STAGE_SIZES`, UHD and 1920 × 1080 (`:51-52`, `:269-275`), writes below `build/` where it is told, and refuses what `candidate_picture_inputs` refuses (`:99-137`): broken anchors, a timeline that does not follow its script, an assembly of another script or soundtrack. It records `fps` 60 always (`:295`). An edition's runtime is a whole number of seconds (`Edition.runtime_in`, `production.py:286-297`).
- **Drawing a stretch is already possible.** `renderer.command(stage, output, fps, drawn_in)` (`picture/renderer.py:227-253`) reads the size and duration from the stage's record and draws in `renderer.spans()` spans, four unless `FILMKIT_RENDER_SPANS` names another count for a measurement (`:83-84`, `:202-212`); `record_render` (`:311-354`) writes a receipt where it is told and refuses a failed or changed draw; `rendering.require_picture_media(path, made, duration, size)` (`:528-541`) checks a 60 fps picture of any size. The UHD master's own path adds what binds it to the release: `require_passing_gates`, `require_current_stage`, which admits start 0, the whole runtime and UHD (`:331-376`), and the edition's fixed places.
- **The gate's audits and judgement are two functions** once `read-the-space-around-a-label` lands: `audited(edition, work, uncaptioned)` sets up and runs the frame, motion, detail and mass audits, and `audit_findings(edition, work)` turns their reports into every finding `check_picture` gates, the label spacing among them, and the recorded ones [S6, decision 10]. Of the audits, the frame audit takes `--from` and `--to` (`picture/frame-audit.mjs:4`, `:30`, `:45-66`), and so do the motion and detail audits (`motion-audit.mjs:21`, `:36`; `detail-audit.mjs:27`, `:54-55`); the mass audit draws a stage from its own 0 to its recorded duration (`mass-audit.mjs:107-133`). The sync audit judges every thought of the timeline from the frame audit's trace (`continuity`, `picture/sync_audit.py:392-418`), a label's appearance being a run of legible frames after 1 s illegible in its scene (`APPEARANCE_GAP`, `:57`); the text measures judge the opening title over the frames before the first word (`picture/text_trace.py:62-92`); the wrapping, motion and detail judgements gate as stale an exception that no finding of the edition matches (`picture/gates.py:277-281`, `:420-425`; `picture/detail_gates.py:139`), and so does the spacing judgement [S6, decision 9].
- **The verbs are a closed list.** "A film is built through one command of ten verbs" names the ten and no other command that a film's tasks or gates run (`openspec/specs/film-engine/spec.md:441-453`); `graph/cli.py:4-13` gives their usage and `docs/verbs.md:13-24` their table. A node's `run` takes only an edition (`graph/nodes.py:85`), a target is `<node>:<code>` or a group (`graph/__init__.py:17-20`), and `filmkit build` takes targets only. The draft render (`picture/draft.py:49-77`) draws the whole edition at 1920 × 1080 and 10 fps with no sound, only for a film that declares drafts, and every render waits for it.
- **The plan answers what a verb may start.** `filmkit narrate` refuses, before any model loads, while the plan calls an edition's narration not ready (`graph/cli.py:261-284`). A wait on the source check holds a node while the check's own reason is other than a changed input, while the check is stale by an input no other node binds, or while it is stale by an input the node reads anew, which a node whose last whole run did not pass reads anew wherever it binds a place there (`plan.holds`, `plan.reads_anew`, `graph/plan.py:431-451`, `:469`) [S7].
- **Missing host programs are named before heavy work.** `missing_tools` (`graph/build.py:204-211`) collects the programs the heavy nodes that will run declare as tools (`Node.tools`, through `runs.ENCODERS`) and names each the host lacks in one line by `child_processes.absent` (`child_processes.py:133-136`); `graph/chain.py:78` declares the media tools, FFmpeg and ffprobe. A build takes no host ticket (`graph/build.py:37-38`).
- **A chapter's bounds.** `_chapter_segments` groups the segments of each chapter (`captions/documents.py:78-91`); a chapter starts at its first segment's start, plus `CHAPTER_CARD_SHOWN` after the first chapter (`_chapters`, `:94-109`), and ends at the next chapter's start or the runtime (`_chapter_metadata`, `:213-227`), to the millisecond.
- **The still scan and the package's sound.** `picture/still_scan.py` measures a rendered film's still runs against the timeline's aligned words at their absolute times (`aligned`, `:142-152`; `speech`, `:155-162`; `reported`, `:192-221`; `judged`, `:339-376`). `packaging.encode_command` muxes with AAC at 256 kb/s, 48 kHz, two channels (`delivery/packaging.py:422-481`, the audio arguments `:459-466`).
- **The tests' sample.** The graph tests read the sample from a copy made by `sample_sound.copy_film` below a temporary folder (`tests/graph/conftest.py:49-56`), and the suite runs in two pytest-xdist workers, each with its own base temporary folder (`run-the-suite-in-two-workers`, design decision 7).
- **What the engine's maintainer did by hand** [S2], per edition of chapters 1 to 5 (713 s Chinese, 678 s English), on 0.34.0: `filmkit narrate` (every take reused; 105 s and 44 s), `filmkit build assemble:<code>` (16 s and 13 s, about 1.05 cores), `stage_picture` at 1920 × 1080 (under a second), the frame audit over the span (8.9 s and 9.9 s, about 1.1 cores), `renderer.command` with 4 spans and `record_render` (70.6 s for 42,780 frames and 64.5 s for 40,680), `require_picture_media` (passed), and a mux by hand with FFmpeg (AAC 256 kb/s, 48 kHz; 5 s and 4 s). The render's cores were not measured. The script restated by hand the chapter bounds (by grouping segment ids), part of `check_picture`'s judgement and the package's audio arguments; its judgement listed as recorded the wrapped labels that break a rule, which the gate refuses unless declared [S2, S3]. On the fused film's whole previews of 0.35.0 the gate's four audits ran at once for 9.5 to 25.9 s each [S5].

## Goals / Non-Goals

**Goals:**

- One verb that shows a stretch of an edition at 1080p, with its sound, from the narrated build as it stands, before any gate of either edition has passed.
- A stretch's frames, or a whole edition's, judged as the picture gate judges them, every finding the gate gates, by the gate's own functions.
- Each fact from its one owner: the stage, the draw and its spans, the chapter bounds, the judgement, the package's audio arguments, the missing programs and the plan's holds.

**Left to their owners:**

- **A node.** A node's outputs are a fixed function of its edition, and a stretch is the caller's; nothing downstream reads a preview.
- **The whole edition's audits as light nodes before the gate** (findings item 7, its node form): R3 writes the picture's audit nodes over one runtime [S4, §5.7 row R3]. Until then `filmkit preview <code> --audit-only` gives the gate's judgement on demand.
- **A dry run of the narration** (findings item 3): R4's, whose lock makes the narration's freshness per thought.
- **The time a preview saves on a real film:** measured by the engine's maintainer at the fused film's first render on 0.38.0, before that film's release (decision 8).

## Decisions

### 1. A verb, its stretch and its folder

- **Options:** (a) a node `preview:<code>`; (b) a verb `filmkit preview <code> [--chapter N | --span S-E] [--audit-only]`; (c) a module command `python -m filmkit.picture.preview`.
- **Chosen because:** (b). (a) cannot take a stretch, since a node's run takes only an edition and its outputs are fixed, and a preview would join the closure of `filmkit build all` for no reader. (c) is the form `build-a-film-by-its-verbs` retired for what a film runs: its decision 17 named every film-facing command as a verb. A verb asks the plan as `filmkit narrate` does, and writes in a folder of its own, as the review's commands do.
- **Applies to:** the verb's folder, `build/runtime/work/preview/<code>-<start>-<end>/`, in whole seconds, holds the stages, the audits' reports, the judgement, the picture, its receipt and the muxed `preview.mp4`, and each run of that stretch removes it and writes it whole. The judgement names the composition, the timeline and the declaration it judged, each by its SHA-256 read before the preview staged and again after it judged, and the preview refuses where they differ, as the gate does. The folder is work that the caller reads.

### 2. The preview asks the plan through what it reads

- **Rests on:** a wait on the source check holds a node through what the node reads [S7]; `filmkit narrate` asks the plan before any model loads (Context).
- **Chosen:** the preview reads the stage's inputs (`rendering.stage_places`, `picture/rendering.py:87-96`: the script, the timeline, the assembly, the soundtrack and the source manifest), the composition and its stylesheet, the declaration and the declared faces. It refuses before it stages while a node that writes one of them is not fresh (`assemble:<code>`, `refresh-captions:<code>`), or while the source check holds a reader of them: the check's run refused or it has no record, or it is stale by an input no other node binds or by an input among them. The preview keeps no record, so each changed input among its reads is new to it, as `plan.reads_anew` takes a node whose last whole run did not pass. One function of `graph/plan.py` judges a set of reads so, from `holds` and `reads_anew`, and the refusal names each node with the verb that builds it. So an edit of the picture holds the preview until `filmkit check` runs, light, as it holds `check-picture` and the renders, and every narration stays ready. The preview stages from the build as it stands, before any gate of either edition.
- **Decided by:** the engine's maintainer, 29 November 2026: the preview refuses only when something it reads is stale, as `bind-the-part-each-node-reads` defines waiting on `check`.

### 3. The stretch: a chapter in whole seconds, or a span

- **Chosen:** `--chapter N` takes the Nth chapter in order, its bounds as the delivered chapter metadata states them, from one function of `captions/documents.py` that `_chapter_metadata` calls too; the stretch is the whole seconds that contain the chapter, from the second at or before its start to the second at or after its end. A chapter ends at most at the runtime, a whole second, so the stretch stays within the edition. `--span S-E` takes whole seconds with S below E, and a span past the runtime is refused before anything is staged, naming the runtime. With neither, the stretch is the whole edition.
- **Decided by:** the engine's maintainer, 29 November 2026: a chapter's fractional bounds map to the whole seconds that `stage_picture` takes, the whole seconds that contain the chapter.

### 4. The judgement is the gate's own, over the stretch's frames

- **Rests on:** the hand preview's judgement differed from the gate's on wrapped labels [S2, S3]; at `c3209cc` the gate also judges the mass audit, the frame report's far runs and the text measures, and on 0.38.0 the label spacing (Context).
- **Chosen:** the preview stages the stretch uncaptioned at 1920 × 1080 for the mass audit and calls `audited` and `audit_findings` [S6, decision 10] with the stretch's bounds and that stage, so its judgement is the gate's, every finding the gate gates. A stretch joins the two functions at the place their design names, and changes in them only what the bounds decide:
  - the frame, motion and detail audits run with `--from` and `--to`, and the mass runs are named in the timeline's seconds, the stage's recorded start added;
  - the sync audit judges the thoughts that lie within the stretch and each appearance that begins 1 s or more after the stretch's start, since a label legible at its first frame may have stood before it; the text measures judge the texts at rest within the stretch, and the opening title where the stretch starts at 0;
  - an exception that no finding of the stretch matches is recorded as unmatched in the stretch, since a frame outside it may hold its finding; over the whole edition it is gated as stale, as before.
- **Audit only:** the preview's audit step, with or without `--audit-only`, runs the four audits of `check-picture` together and one after another, through `audited`, so a preview judges as the gate does and its step stays light; `check_picture` keeps them at once. Task 7.1 measures the step by host rule 3's two measures, the CPU time over the wall time at most 2.0 and the process tree's summed `%cpu`, sampled every 5 s, with no two consecutive samples above 200%; a step that measures over either is heavy from then on and enters a ticket. The wall time this costs, the sum of the four audits' times in place of the longest, is unmeasured until task 7.1.
- **Exit:** the preview prints each gated finding in one line, in the gate's words, draws the picture whatever the findings unless `--audit-only`, and exits 1 where any gated finding or still run at the limit stands, 0 otherwise.
- **Decided by:** the engine's maintainer, 29 November 2026: the preview's judgement is the judging function of `read-the-space-around-a-label`, whole, every finding `check_picture` gates at `c3209cc` with the label spacing, so a preview judges as the gate does, and its audits are set up by that Change's function; `--audit-only` keeps the four audits together, run one after another so that the step stays light, and task 7.1 measures it by host rule 3's two measures.

### 5. The draw and the sound

- **The draw:** `renderer.command` and `record_render` at 60 fps from the stretch's captioned stage at 1920 × 1080, in `renderer.spans()` spans, checked by `require_picture_media`.
- **The sound:** FFmpeg reads the soundtrack from the stretch's start for its duration and muxes it with the audio arguments of `packaging.encode_command`, factored into one function of `delivery/packaging.py` that both call.
- **The still scan** (findings item 8, its first part [S1]): the preview scans `preview.mp4` against the timeline with the stretch's start given to `still_scan.judged`, which takes each aligned word's time less that start (`aligned`), 0 for a whole film, and names each still run that carries the limit's speech as `scan-film` names it.
- **Decided by:** the engine's maintainer, 29 November 2026: the renderer's `spans()` and `FILMKIT_RENDER_SPANS` stand, and the verb takes no span count of its own.

### 6. What the preview measured and what it needs

- **Rests on:** host rule 3 measures light work by its CPU time, user and system with every descendant, over its wall time; the stage takes under a second, the frame audit about 1.1 cores, the gate's four audits run at once [S5], and the cores of a 4-span draw were not measured [S2].
- **Chosen:** the preview measures, for its audits and for its draw apart, the CPU time of every child it waited for, user and system (`resource.getrusage(RUSAGE_CHILDREN)`, which counts each descendant its children waited for), over the wall time, and prints both ratios with their seconds. The engine takes no ticket, as `filmkit build` takes none; a caller runs a preview as light work where its measure says so. Before it stages, the preview names each host program its draw and mux start that the host lacks, FFmpeg and ffprobe (`chain.MEDIA`), by the lookup of `missing_tools`, factored into one function that `missing_tools` and the preview call, and exits 2 as the build does; `--audit-only` starts neither.
- **Decided by:** the engine's maintainer, 29 November 2026: the verb prints the CPU time over wall time it measured, the way the host rules measure light work, and names each missing program with 0.37.0's `missing_tools`.

### 7. The engine's surface holds eleven verbs

- **Chosen:** the film-engine requirement that closes the list names eleven verbs, `preview` among them; `graph/cli.py`'s usage, `docs/verbs.md`'s table and `tests/graph/test_cli.py` name it.
- **Decided by:** the engine's maintainer, 29 November 2026.

### 8. Acceptance on the sample, the real film by reference

- **Chosen:** the verb's tests run on a copy of the sample made below the test's own temporary folder by `sample_sound.copy_film`, with stand-ins for the audits and the renderer, so two workers never share a file; the heavy acceptance previews the sample in its own folder after its supply, narration and build. The time a preview saves on a real film is measured by the engine's maintainer at the fused film's first render on 0.38.0, before that film's release; the engine's release notes cite that record where it is taken by then, and otherwise say it is not yet taken, naming the engine's maintainer and that render.
- **Decided by:** the engine's maintainer, 29 November 2026: the engine's acceptance runs on the sample, the tests in a `tmp_path` copy safe with two pytest workers; every task of this Change reads the engine's own sample alone.

### 9. The release's checks and each file's room

- **Rests on:** decision 12 of `read-the-space-around-a-label`, which names the release's checks as the engine and ETHOS run them and measures with ETHOS's pre-commit counter of effective lines against its ceiling of 500 [S6].
- **Measured:** each file this Change edits, at `c3209cc`, by that counter on a `git show` copy, on 29 November 2026 (effective lines, then room under 500): `picture/gates.py` 420 (80), which the first Change of the release brings to an estimated 445; `delivery/packaging.py` 490 (10); `picture/sync_audit.py` 384 (116); `graph/plan.py` 379 (121); `picture/still_scan.py` 364 (136); `graph/cli.py` 281 (219); `graph/build.py` 160 (340); `captions/documents.py` 145 (355); `picture/text_trace.py` 86 (414); `picture/detail_gates.py` 104 (396); among the tests, `tests/delivery/test_packaging.py` 496 (4), `tests/graph/test_plan.py` 494 (6), `tests/picture/test_gates.py` 467 (33), `tests/picture/test_still_scan.py` 450 (50), `tests/picture/test_sync_audit.py` 317 (183), `tests/captions/test_documents.py` 269 (231), `tests/graph/test_cli.py` 227 (273), `tests/graph/test_build_schedule.py` 189 (311), `tests/picture/test_text_trace.py` 83 (417). `picture/spacing_gates.py` and its test are new in the first Change.
- **Chosen:** no source file is split. The stretch adds an estimated 15 lines to `gates.py`, near 460; the one audio function shortens `packaging.py`, whose list of eight audio arguments becomes one name. The plan's cases of the preview go to `tests/graph/test_preview.py` and the stretch's judgement to the new `tests/picture/test_gates_stretch.py`, beside the files with under 35 lines of room; `tests/delivery/test_packaging.py` passes unchanged. Task 1.1 measures each file again at the lane's base, after the first Change, and each task that edits a file is done only where the hook's counter holds it at 500 or fewer.
- **Decided by:** the engine's maintainer, 29 November 2026: the tasks' preamble follows 0.37.0's archived ones, and this Change's room is planned after the first Change's.

## Risks / Trade-offs

- [A preview passes and the gate refuses] → the preview judges every finding the gate gates, over its frames; a finding in frames outside the stretch and a stale exception are the gate's to judge over the whole edition.
- [A preview of a stale build misleads] → it asks the plan first (decision 2) and names what it judged by SHA-256 (decision 1).
- [A span cuts a thought] → the sync audit judges the thoughts within the stretch, and a chapter's stretch holds whole thoughts.
- [The audit step measures over two cores] → it runs the four audits one after another (decision 4); where task 7.1 measures it over either of host rule 3's measures, it is heavy from then on and enters a ticket, and finding 7's light step rests on the frame audit alone, as R3 writes it.

## Migration Plan

Built in its own Work Lane on the head of `read-the-space-around-a-label` and released with it in 0.38.0, after 0.37.0. A film needs nothing; it may retire a hand preview script. Each commit runs the hook and its task's focused tests; the whole suite runs at landing and the archived head is proved once, each under a ticket. To roll back, a film pins 0.37.0.

## Open Questions

None. The draft's question, whether the whole edition's audits become a light node before R3, is R3's (Goals).

## Sources

- **[S1]** `build/runtime/work/films-session/draft-changes/engine-findings-0.34.0.md`, items 6, 7 and 8.
- **[S2]** `build/runtime/work/films-session/fused-picture/preview-034-ch1-5/render-034-ch1-5.sh` and `log-preview-034.md` (26 November 2026, about 10:17 to 11:30), and the render logs `trial/render-034/{zh,en}-all/render.log` it names.
- **[S3]** The engine at `c3209cc` (tag `v0.37.0`), read through Git on 29 November 2026; the draft's first reading was a delegated reader's pass over `5462d65` (tag `v0.34.2`) and [S2] on 26 November 2026, about 16:30, whose figures of cores are from [S2]'s log and whose claim about the wrapped labels is its own reading of that log against `wrapping_findings`.
- **[S4]** `build/evidence/engine-derivation/derivation-2026-11-23.md` in the engine's repository, §5.7 row R3.
- **[S5]** The fused film's preview copies' run records of `check-picture`, `build/runtime/work/films-session/fused-picture/preview-035-{ch1-5,ch6-11}/build/evidence/records/editions/<code>/check-picture.json`, read on 29 November 2026: the frame, motion, detail and mass audits' phases, 9.5 to 25.9 s.
- **[S6]** The draft Change `read-the-space-around-a-label`, design decisions 9, 10 and 12, revised on 29 November 2026.
- **[S7]** `openspec/changes/archive/2026-11-28-bind-the-part-each-node-reads/design.md` at `c3209cc`, decision 3.
