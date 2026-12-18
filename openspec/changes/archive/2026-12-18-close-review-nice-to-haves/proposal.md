## Why

The review of the engine on 17 December 2026 (evidence, not authority:
`build/evidence/retrospectives/2026-12-17-project.md` in the films session) listed ten Nice-to-have
findings beside the nineteen Should-fix ones the Change `close-review-should-fixes` closed. Each was
re-confirmed on this lane's sources at `80802bb3` by reading the line it names. They fall in four
groups:

- **A record or folder that outlives its reason.** A language deleted from the film's declaration
  leaves its run records standing, because retirement walks only the declared codes; and a dead
  constant stays defined after its last reader went.
- **A write that happens before its own refusal.** Packaging copies the cover and refreshes the
  shot plan before the timeline's runtime, fps, chapter count and cover aspect are refused; a
  repair attempt claims its numbered folder by looking first and creating later.
- **A failure that leaves by the wrong door.** A truncated MP4 box raises `struct.error` where the
  module has its own refusal; a still-scan `--limit` below what a report can ever hold is accepted
  and then never triggers; a chapter with no voiced frames crashes numpy or writes NaN; an edits
  file whose value is a list where a mapping is expected crashes on `.get`; and a narration record
  whose entry holds a null spoken hash or a non-string thought is silently dropped instead of
  refusing the run it cannot take up.
- **A root asked of one film and answered from another.** The check's `words()` reads the
  repository's own root whatever root the caller asked about.

## What Changes

- `graph.keep.retired` walks each record folder that stands under the records' root, so an edition
  deleted from the declaration retires its records like every other retired instance.
- `delivery.packaging.package_metadata` reads and refuses the runtime, fps, chapter count and cover
  aspect before it copies the cover or refreshes the shot plan.
- `delivery.track_language` checks every box header read against the bytes it holds, so a truncated
  extended-size box raises `TrackLanguageError`.
- `check.words` takes the root the caller asked about, so `asked(root)` answers from one root alone.
- `picture.still_scan` refuses a `--limit` below the speech a reported run can hold, negative
  limits included.
- `picture.repair.next_attempt` creates its numbered folder under `mkdir` and steps to the next
  number when the first is taken, so two sessions repairing one edition never collide.
- `review.measurement.chapter_measures` writes no pitch of a chapter with no voiced frames and no
  NaN of one with no levels.
- `narration.admission` refuses a record whose entry lacks a readable thought or spoken hash,
  rather than dropping the entry silently.
- `narration.flow` loses its dead constant.
- `narration.script_edits.plan` refuses an edits file whose kind maps to a non-mapping value in one
  line.

## Capabilities

### New Capabilities

None: every requirement this Change states corrects a capability the engine already declares.

### Modified Capabilities

- `run-records`: a deleted edition's records are retired like any other retired instance.
- `film-package`: packaging refuses a wrong fps, chapter count or cover aspect before it writes
  any output file.
- `narration-convergence`: a narration record whose entry holds an unreadable thought or spoken
  hash starts that thought fresh rather than dropping it silently.
- `script-edits`: `plan` refuses an edits file whose kind maps to a non-mapping value.

## Impact

- No delivered byte changes: each fix either refuses earlier, corrects handling of a retired
  edition's records, or removes dead code.
- Out of scope: the audit plan's other tracks — `repository.hold`'s stale-holder race, the
  delivery and release folder holders, and the JS audit tools — stay where the review left them.
