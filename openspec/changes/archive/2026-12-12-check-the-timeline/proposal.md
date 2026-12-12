## Why

`validate_aligned_recording` binds an alignment to its recording by identity, waveform and text, and never
reads the alignment's own timeline. The captions and the sound take the items by position: a cue starts on
`times[at][0]` and ends on `times[at + length - 1][1]` (`captions/timing.py`, `_shown`). A span that starts
before the previous item ends, or a start that goes backwards, would therefore place a cue somewhere else or
shorten it, and nothing refuses it.

Measured on 12 December 2026 over every alignment cache of the three films — `ddwg-film` (902 records in four
cache revisions), `ddwg-essentials-film` (213 in two) and `ethos-film` (154 in two), 1,269 in all:

- 273,961 items, and no defect of order: no start below its predecessor's, no span beginning before the
  previous one ends, no span ending before it starts, no non-finite time.
- 3,884 zero-length spans in 1,116 of the 1,269 records, each on its own (3,876 lone, four runs of two), mostly
  function words: `a` 1,164 times, `to` 618, `the` 595, `一` 280, `的` 256.

So no film's output today rests on an unordered timeline. The gap is a missing refusal, not a live defect.

## What Changes

- `validate_aligned_recording` also refuses an alignment whose items are not an ordered timeline: a time that
  is not a finite number, a span that ends before it starts, a start below the previous item's start, or a
  span that begins before the previous item ends.
- A zero-length span stays accepted: it is what the aligner emits for a word it cannot place, it stands in 88 %
  of the records, and no consumer reads a word's own width — a cue runs from its first word's start to its last
  word's end plus the tail (`_shown`), so a zero-width word inside a line changes nothing.
- No output changes: on the four caches as they stand the check refuses nothing.

Out of scope: repairing an alignment whose timeline is refused. A film would narrate or align again, which is
the film's own step.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `narration-convergence`: the selection binds each alignment's timeline as well as its identity, and refuses
  an unordered one.

## Impact

- `src/filmkit/narration/selection.py` (the timeline check), with `tests/narration/test_selection.py`.
- No film changes output and no film rebuilds: the check refuses nothing on the four caches the films hold.
- Out of scope: repairing a refused alignment (the film narrates or aligns again), and widening a zero-length
  span (a timing change of its own, measured).
