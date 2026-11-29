Each task's commit runs ETHOS's pre-commit hook, which holds each staged authored file to 500 effective lines and to its layout and format rules, and the focused tests the task names, which are light and run at nice 15 under the host rules, one file set at a time, each under two minutes. The whole suite, `mise run check` (the Node suite, the Python suite in two workers and the Markdown format check), is heavy at any worker count and runs only at landing, inside a host ticket, and the archived head is proved once under a ticket of its own, `ethos prove --host --execute --full --json` (design decision 9). A task marked **Heavy** runs as the child of one host ticket, `ethos host run --wait 14400 --root <lane> -- <command>`, queued under host rules 2, 8 and 9. A task writes a film's file only in the sample, in group 7. Evidence goes to `build/evidence/preview-a-stretch/`.

## 1. The base

- [x] 1.1 Read again at the lane's base, the head of `read-the-space-around-a-label`, every site the design's Context cites, and count with ETHOS's pre-commit counter the effective lines of each file design decision 9 names. Done when each site stands there as cited, or the design names its moved line, and decision 9 states each file's lines at that base.

## 2. One owner for each piece the preview shares

Shown by `tests/captions/test_documents.py`, `tests/delivery/test_packaging.py`, `tests/graph/test_build_schedule.py` and `tests/picture/test_still_scan.py`.

- [x] 2.1 Give a chapter's bounds, in order, by one function of `captions/documents.py` that `_chapter_metadata` calls (design decision 3). Done when `test_documents.py` holds the bounds of the sample's chapters equal to its delivered chapter metadata's, the second starting `CHAPTER_CARD_SHOWN` after its first segment; and its earlier cases pass unchanged.
- [x] 2.2 Give `packaging.encode_command`'s audio arguments by one function of `delivery/packaging.py` that it calls (design decision 5). Done when `test_packaging.py` passes unchanged and `packaging.py` holds at most 500 effective lines by the hook's counter.
- [x] 2.3 Name each of a list of host programs that the host lacks by one function of `graph/build.py` that `missing_tools` calls (design decision 6). Done when `test_build_schedule.py` passes unchanged.
- [x] 2.4 Let `still_scan.judged` take the film's start in the timeline, 0 unless given, and `aligned` take each word's time less it (design decision 5). Done when `test_still_scan.py` holds a still run of a film that starts at 120 s reported at its time in that film with the speech its words carry; its earlier cases pass unchanged; and the file holds at most 500 effective lines by the hook's counter.

## 3. The stretch in the gate's judgement

Shown by `tests/picture/test_sync_audit.py`, `tests/picture/test_text_trace.py` and the new `tests/picture/test_gates_stretch.py`.

- [x] 3.1 Let `sync_audit.full_report` take a stretch's bounds and judge the thoughts that lie within it and each appearance that begins 1 s or more after its start (design decision 4). Done when `test_sync_audit.py` holds, over a stretch from 10 s, a label legible at its first frame read as no appearance, a thought that ends before 10 s left unjudged and a thought within it judged as over the whole timeline; and its earlier cases pass unchanged.
- [x] 3.2 Let `text_trace.report` take a stretch's bounds and judge the texts at rest within it, and the opening title where the stretch starts at 0 (design decision 4). Done when `test_text_trace.py` holds a stretch from 10 s judging no opening title and a text at rest within it judged as over the whole timeline; and its earlier cases pass unchanged.
- [x] 3.3 Let `gates.audited` and `gates.audit_findings` take a stretch's bounds and its own uncaptioned stage, `audited` running the four audits one after another for a preview: the frame, motion and detail audits with `--from` and `--to`, the mass runs in the timeline's seconds with the stretch's start added, the sync report and the text measures over the stretch, and each exception that no finding of the stretch matches recorded as unmatched, in `gates.py`, `detail_gates.py` and `spacing_gates.py` (design decision 4). Done when `test_gates_stretch.py` holds each of these on recorded reports and stand-in audits; `test_gates.py`, `test_mass_gates.py`, `test_detail_gates.py`, `test_motion_gates.py` and `test_spacing_gates.py` pass unchanged; and `gates.py` holds at most 500 effective lines by the hook's counter.

## 4. The verb

Shown by the new `tests/graph/test_preview.py` and `tests/graph/test_cli.py`.

- [x] 4.1 Write `tests/graph/test_preview.py` on a copy of the sample built by `sample_sound` below the test's own temporary folder, with stand-ins for the audits as `tests/picture/test_gates.py` stands them in: `filmkit preview zh --chapter 1 --audit-only` staging the whole seconds that contain chapter 1 at 1920 × 1080 below the copy's `build/runtime/work/preview/zh-<start>-<end>/`, judging with those bounds, running the four stand-in audits one after another, printing each gated finding in the gate's words, naming the composition, the timeline and the declaration by SHA-256, drawing nothing, and exiting 1 where a stand-in report holds a finding and 0 where none does; a span past the runtime refused, naming the runtime; and an edited composition, and a timeline whose `refresh-captions:zh` is stale, each refused before anything is staged, naming the node and the verb that builds it (design decisions 1 to 4). Done when the file fails because `filmkit preview` does not exist.
- [x] 4.2 Add `picture/preview.py`, the verb `filmkit preview <code> [--chapter N | --span S-E] [--audit-only]` in `graph/cli.py`, and the function of `graph/plan.py` that judges a set of reads by `holds` and `reads_anew` (design decisions 1 to 4). Done when `test_preview.py` passes, `tests/graph/test_plan.py` passes unchanged, `test_cli.py` lists `preview` among the verbs with `--chapter`, `--span` and `--audit-only` as its options, and `cli.py` and `plan.py` each hold at most 500 effective lines by the hook's counter.

## 5. The draw, the sound and what the preview measured

Shown by `tests/graph/test_preview.py`.

- [x] 5.1 Draw the stretch's captioned stage at 1920 × 1080 by `renderer.command` in `renderer.spans()` spans and `record_render` at 60 fps, check it by `require_picture_media`, mux the soundtrack's stretch with the package's audio arguments into `preview.mp4`, and scan it by `still_scan.judged` with the stretch's start (design decision 5). Done when `test_preview.py` holds, with a stand-in renderer and FFmpeg, the renderer given that stage in the spans `renderer.spans()` returns, FFmpeg given the soundtrack from the stretch's start for its duration with the audio arguments of task 2.2, the scan given the stretch's start, and a failed draw refused with the renderer's own line; and passes.
- [x] 5.2 Print the CPU time of the children over the wall time, with both in seconds, for the audits and for the draw apart, and name before staging each of FFmpeg and ffprobe that the host lacks by the function of task 2.3, exiting 2 (design decision 6). Done when `test_preview.py` holds both ratios printed, a host without FFmpeg (a stand-in `shutil.which`) refused before anything is staged in the line `child_processes.absent` gives and with exit 2, and the same host previewed with `--audit-only`; and passes.

## 6. The words

- [x] 6.1 Add the verb to `graph/cli.py`'s usage and to `docs/verbs.md`'s table, and the release's entry under `Unreleased` in `CHANGELOG.md`, under `Added`: the verb, its stretch, its judgement, what it prints and its refusals, and the fused film's measure of decision 8 cited or named as not yet taken (design decisions 7 and 8). Done when the Markdown format check and ETHOS's pre-commit hook pass on both pages, and `docs/verbs.md`'s table holds the eleven verbs the film-engine requirement names.

## 7. Acceptance

- [ ] 7.1 **Heavy.** On the sample at the Change's head, after its supply, its narration and a whole build, run `filmkit preview zh --chapter 1 --audit-only`, then `filmkit preview zh --chapter 1`, and the same for `en`, each alone in its ticket while it is not yet measured (host rule 7) and measured by host rule 3's two measures: the CPU time, user and system with every descendant, over the wall time, at most 2.0; and the process tree's summed `%cpu`, sampled every 5 s, with no two consecutive samples above 200%. Done when `sample.md` states each run's exit, findings, seconds, the ratios it printed and both measures' readings, and the audit step's wall time beside the longest of its four audits; the keeper has each reading; and design decision 4 states whether the audit step measured light, or that it is heavy and enters a ticket.
- [ ] 7.2 One independent review of the whole Change by a reader that has not seen it; its findings answered in the code or the design. Done when the review's verdict and each finding's answer are recorded here.
- [ ] 7.3 The repository's full check on the landed head, through the release's ticket. Done when it passes.
