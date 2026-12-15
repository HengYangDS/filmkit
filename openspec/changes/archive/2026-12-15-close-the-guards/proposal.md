## Why

A read-only audit of the engine on 15 December 2026 found thirteen guards that are missing, doubled or stated in two places that disagree. Each one can be reached by a run a person starts, and none changes a delivered film's bytes. Three families:

- **A run can destroy another's work.** A delivery to a folder that holds another film's player empties that film's delivery; two narrations of one receipt remove each other's work folder; two builds of one film remove each other's key folders.
- **A reported failure is an uncaught error.** A truncated rebuilt film, a film with no `content/release.json`, a failing `mdimport` and a refused retained recording each print a traceback instead of the one-line refusal the engine promises, and two of them skip the report they were meant to write.
- **A verdict is read from the wrong place.** The picture gate judges an outside stretch by the speed of another stretch that shares its words, refuses a still run at `>` while the film scan refuses it at `>=`, runs nodes the plan says are not ready, retires a record by node name rather than by node and edition, and lets a cleanup failure turn a finished build into a failure.

## What Changes

- **A delivery refuses a folder that holds another film's player page**, naming the folder and that film, before it writes, removes or moves a file.
- **A narration holds its receipt's work folder** with an exclusive holder naming its process; a holder whose process ended does not refuse the next run.
- **A build holds the film's build folder** the same way; two builds of one film do not run at once.
- **The comparison survives what it cannot decode**: a decode error becomes a failed layer with the decoder's last line, and the release's report is still written.
- **A missing release record is refused in the release command's own line**, and `--report` cannot name that record.
- **A failing importer is a refusal naming the tool**, not a traceback.
- **Each outside stretch is judged by its own speed**; the `(scene, text)` speed table goes.
- **The picture gate refuses a still run at 3.5 s of speech or more**, the limit `scan-film` already applies.
- **The build runs only what the plan reports as ready**, holding the rest as waiting with the plan's reason.
- **A refused retained recording prints one line** that begins with the edition's code.
- **A record of an edition the plan no longer holds is retired.**
- **A build's cleanup never changes its outcome**: an unreadable record leaves the build green and names the file.

## Capabilities

### New Capabilities

None: every requirement this change states extends a capability the engine already declares.

### Modified Capabilities

- `film-package`: a delivery refuses another film's folder; a film that does not decode is a failed layer; a failing importer is a refusal; the comparison refuses a film with no release record and never writes over it.
- `narration-convergence`: a narration holds its receipt's work folder; a refused retained recording is one line.
- `run-records`: the build runs what the plan says is ready; one build of a film at a time; a record outside the plan is retired; a cleanup failure never changes the build's outcome.
- `picture-detail`: each outside stretch is judged by its own speed.
- `picture-motion`: the picture gate refuses a still run at the scan's limit.

## Impact

- No delivered byte changes: every change either refuses earlier, reports a failure it already counted, or corrects a verdict on a case no film has yet produced.
- A build tree gains a holder file beside `build/`; generated output only.
- Out of scope: the checks the audit could not reach without a real film (`picture/equivalence.py` empty-frame MSE, `frames_checked` reconciliation), and the Node audits beyond the two lines this change reads.
