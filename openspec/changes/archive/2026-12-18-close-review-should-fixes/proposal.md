## Why

The review of the engine on 17 December 2026 (evidence, not authority:
`build/evidence/retrospectives/2026-12-17-project.md` in the films session) listed nineteen
Should-fix findings beside the five Must-fix ones the Change `close-review-findings` closed.
Each was confirmed by reading the line it names. They fall in four groups:

- **A value a check computes off its rule.** A tolerance gain lowers a quiet thought below its
  offset when its peak is over the ceiling; the two delivered-film checks judge duration by
  different rules; the heard hierarchy weighs a thought boundary against the following thought's
  inner quiet alone; a caption phrasing can cut a closing mark into a line with no spoken unit; a
  trace time rounded to hundredths is matched to the frame grid too tightly; and an ARPAbet target
  that is not a list of phones slips past its validation.
- **A shared file or folder two runs share unsafely.** The soundtrack decode writes and reads one
  fixed work file per segment; a preview removes the fixed folder another preview of the same
  stretch is using; a rerun into a refused key reuses key folders that still hold its partial
  output; and audition writes its proposals outside the repository's whole-file write.
- **A failure that leaves by the wrong door.** A failed model or browser download in `filmkit
supply` raises a library or subprocess error instead of a one-line `SupplyError`; a malformed
  round's outputs or binding raises `TypeError` where cleanup names a `ValueError`; a missing cast
  reference raises `FileNotFoundError` where the admission expects its own refusal; a missing
  alignment record raises a bare `KeyError`; and a take shorter than one frame raises `IndexError`
  in its ending.
- **A read that ignores what a file holds or keeps what it need not.** Take measurements read a
  WAV's frames as mono whatever its channel count; syllable nuclei materialize every Hann-windowed
  frame at once; the "thought says no spoken unit" check runs for rewrites only; and the picture
  comparison does not recheck its bindings after the composition report, where the decoding
  comparison does.

## What Changes

- `soundtrack.level._toleranced_gain` clamps a ceiling-limited gain at zero.
- `soundtrack.assembly.decode_recordings` decodes each recording to its process's partial work
  file, reads it, and replaces `<segment>-source.wav`; two concurrent decodes read their own bytes.
- `supply.supply_models` and `supply.supply_browser` turn a failed download or installer into
  `SupplyError` naming the address and the folder.
- `graph.runs.key_folders` empties a key folder before a rerun into the key of a refused record.
- `graph.keep.named_by_rounds` and `graph.build.build` treat a malformed round outputs or binding
  that raises `TypeError` as one they cannot read.
- `media.durations_hold` is the one criterion of container and sound durations, called by both
  `delivery.packaging.check_delivered_film` and `delivery.verification.verify_media`.
- `captions.phrasing.segment_caption_phrases` refuses a caption line with no spoken unit, and
  `captions.full_width_punctuation.phrases` keeps a closing-mark-only clause with the sentence it
  closes.
- `picture.sync_audit.nearest_frame` allows the hundredths rounding of the trace times.
- `review.measurement.heard_hierarchy` weighs each boundary against the longer inner quiet of
  either thought, as `boundary_ratios` does; `syllable_nuclei` computes its levels in chunks.
- `picture.derivation.compare_derived` rechecks its bindings after the composition report.
- `picture.preview.preview` holds its stretch folder for the run and refuses one another process
  holds.
- `narration.judgment.measured` and `run_on_judged` read a take's channels and average them to
  mono; `narration.jobs.check_cast` turns a missing reference into a cast refusal;
  `narration.audition` writes its proposals through `repository.write`; `script_edits.edit` checks
  that every changed thought says a spoken unit; `selection.select` and `narrated` refuse a
  missing alignment record as `SelectionError`; `take_edges.ending` treats a take shorter than a
  frame as not ending naturally; `pronunciation._check_arpabet` refuses an `arpabet` that is not a
  list of strings.

Each slice carries a test that fails without it.

## Capabilities

### New Capabilities

None: every requirement this change states corrects a capability the engine already declares.

### Modified Capabilities

- `sound-gates`: a tolerance gain never lowers a quiet thought; a refused rerun starts with empty
  key folders.
- `pinned-source`: a model or browser download that fails is refused in one line naming its
  address and folder.
- `run-records`: a rerun into the key of a refused record starts with empty key folders, and a
  cleanup that cannot read a round's outputs or binding says so.
- `film-package`: both delivered-film checks judge duration by one criterion.
- `caption-text`: every caption line holds at least one spoken unit.
- `picture-preview`: a preview holds its stretch folder for its run.
- `narration-convergence`: takes are measured channel-aware, a missing cast reference and a
  missing alignment record are the engine's own refusals, and a take shorter than a frame does not
  end naturally.
- `spoken-readings`: an ARPAbet target must be a list of phone strings.
- `script-edits`: every changed thought must say a spoken unit.
- `native-picture`: a derived pair is refused if its bindings changed during its composition
  report.

## Impact

- No delivered byte changes: each fix either refuses earlier, corrects a value on a case no film
  has produced, or writes the same bytes more safely.
- Out of scope: the ten Nice-to-have findings of the same review, a later Change; and the
  separate tracks the audit's plan lists (`repository.hold`'s stale-holder race, the delivery and
  release folders' holders, and the JS audit tools).
