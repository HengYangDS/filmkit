## Why

`close-the-guards` (archived 2026-12-15) named five checks the audit of 15 December could not reach. Each one
either reports equality it never established or states a number it did not observe:

- `picture/equivalence.py`: the caption band, widened, can cover every row of the picture. The comparison then
  holds no sample, `frame_measures` reports zero difference, and the pair passes as equal.
- The frame audit's `frames_checked` is `ceil((to - from) / step)`: the count of the range, not of the frames it
  exercised. `--at` reports that whole-range count for one frame, and a frame whose render threw is counted.
- The review measurement's `recognition()` reads the ASR evidence and looks each record's id up in the current
  selection. An id the selection no longer holds raises `KeyError` — a traceback where the engine promises one line.
- `clean_clone.placed_before` asks each file's `st_birthtime`. A tree on a filesystem that records no birth time
  raises `AttributeError`, and the check's answer would depend on where the tree sits.
- The rsync filter writes each member path as `+ /<path>`. A path holding a newline cannot be expressed in a filter
  file at all, and no test proves that a name holding a space round-trips.

## What Changes

- A comparison whose excluded rows leave no sample refuses in one line naming the band and the picture's height.
- `frame_measures` states how many samples a frame compared, and a frame with none counts as different, so the
  guard holds for every caller that builds its rows.
- The frame audit reports the frames it exercised; `--at` reports one.
- A recognised recording the current selection does not hold is a one-line `ReviewError` naming the id and the
  command that writes the evidence again.
- A tree whose files carry no birth time refuses the clean-clone check in one line that names the tree.
- `rules()` refuses a member path holding a newline or carriage return, naming the path, and a test proves that a
  name holding a space — inner or trailing — round-trips through the rsync 3 the delivery requires.

## Capabilities

### New Capabilities

None: every rule this change states extends one the engine already declares.

### Modified Capabilities

- `caption-equivalence`: a comparison with no sample outside the band refuses.
- `picture-gates`: the gate record's `frames_checked` is the count of frames the audit exercised.
- `review-rounds`: a recognition record outside the current selection is a refusal, not a traceback.
- `film-package`: the clean-clone check names a tree that records no birth time; the delivery's filter refuses a
  name it cannot express and proves one it can.

## Impact

- No delivered byte changes: four of the five refuse a case no film has produced, and the fifth changes a number
  the gate record states, not a picture.
- `frames_checked` in a new gate record differs for a preview's stretch and for `--at`; older records keep theirs.
- Out of scope: nothing the audit named. Each of the five is proven here.
