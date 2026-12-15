## Context

The audit of 15 December 2026 (evidence, not authority: `build/evidence/audit-2026-12-15/report.md` in the audit session) listed thirteen guards. Each was confirmed by reading the line it names. Three are races between processes, four are uncaught exceptions at a refusal boundary, and six are a rule stated twice with two answers.

The engine runs as one command per process on one host, and two of its commands may run at once: a build and a narration, or two builds told apart by the person who started them. That is the expected load: one person, one machine, more than one process.

## Goals / Non-Goals

- Every destructive step names the case in which it must not run, and refuses in one line.
- Every refusal the engine promises is one line that begins with the edition's code, with the reason and the file.
- A rule with one meaning has one owner in code and one requirement in the specs.

**Non-Goals:** no new command, option or configuration value; the Change changes what the
engine refuses and how it records, and keeps every film's delivered bytes. Review findings
the audit rejected are not reopened.

## Decisions

### 1. Two kinds of holder, one naming rule

`narration.processes` and `graph.build` each need an exclusive holder for a folder, naming the process that holds it, and neither may refuse a run whose holder has ended. One helper in `repository` (beside `partial_beside`, which already owns a process-numbered name) returns a holder path and takes it with `O_EXCL`; the caller writes `pid` and its start time, and a present holder whose process is gone is removed and retaken. The text is in hand before the file is created, so a holder that stands names its process; a holder whose text cannot be read yet is read again for a moment before its writer is taken as ended. The start time is read in one time zone and language (`started` pins both), so two readers of one process agree.

Alternative: a lock file keyed by directory inside `build/`. Rejected: `build/` is the tree the build replaces, and a holder inside it would be removed by the very step it guards.

### 2. The delivery's guard reads the page it would replace

`folder.refuse_unfit` already reads the destination for `index.html`. The film's own page is the one the delivery will write, so comparing the destination's page against the film's declared page is a comparison of two files the command already has. The title is the page's `<title>`; two films' pages differ in it because each is built from its own film's title. The guard reads it as text, not as a browser.

Alternative: a marker file the delivery writes (`.filmkit-delivery`). Rejected: existing deliveries hold none, so the first delivery would either refuse them or need a migration.

### 3. The decode's failure is a layer

`reproduction.compared` already turns a missing film into a failed layer. A decode error is the same kind of fact: the film cannot be compared, and the reason is the decoder's last line. The catch is placed where the decoder runs, not around the whole comparison, so a refusal keeps its own type, and the failed layer is the one whose decoder returned the error: the picture's for a video that does not decode, the audio's for a soundtrack.

### 4. Ready is asked where it is answered

`graph.plan` computes `ready`; `cli` prints it and `narrate` obeys it; `build` ignores it. The build holds a not-ready node as waiting with the plan's reasons and the gates that hold it, which is the state `graph.build` already has for a gate's refusal (`held`). No new state.

### 5. Retirement compares the pair

`keep.retired` compares node names and `keep.others` compares instances. Both become `(name, code)` sets derived from the plan's nodes. One derived set, used twice.

The cleanup's second pass still walks every edition the table declares, though those are not the node's instances: that pass is what retires the record and keys of an edition a node has left, and a walk over the node's own instances would keep them answering for it (`tests/graph/test_keep.py::test_a_node_that_leaves_an_edition_retires_that_edition_s_record_and_keys`). The review proposed the narrower walk; it is declined for that reason.

### 6. The still limit has one value

`final-film-scan` states 3.5 s of speech, and `scan-film` refuses at `>=`. `picture.gates.STILL_LIMIT` states the number a second time and refuses at `>`. The gate takes the same comparison; the number stays where it already is until a film declares otherwise.

### 7. The speed is the row's

`detail_gates` builds a `(scene, text)` table because `rows()` yields no speed. The audit already states each stretch's speed; `rows()` is changed to carry it, and the table goes. The delete removes the only place where two stretches could answer for each other.

## Risks / Trade-offs

- The holder adds a file beside `build/` for each film. A film whose build is killed leaves it; the ended-process rule removes it on the next run. A machine whose clock jumps backwards could read a live holder as ended; the holder records a start time and the check requires the process to be absent, so a clock jump alone does not.
- The delivery's page comparison refuses a destination that holds a page the film cannot read (a hand-edited file). The refusal names the folder, and a person may empty it; that is the behaviour the guard exists for. A film whose title changed is refused its own earlier folder for the same reason: its page states the title it had, and a delivery that cannot tell a change of title from another film's page refuses rather than overwrite. A person empties the folder or names another.
- A failing `mdimport` now refuses a delivery that would have passed silently when the tool errored. That is the intent: an unreadable import is not an absent importer.

## Migration Plan

None for films: no declaration changes, no delivered byte changes. A film's build tree gains a holder file and may lose records of editions it no longer declares.

## Out of scope

The audit's unproved items and the checks it could not reach: `picture/equivalence.py`'s empty-frame MSE, `frames_checked` against the real frame count, the review measurement's guards, `clean_clone`'s birth-time dependence, and the rsync filter's handling of a path with a space.
