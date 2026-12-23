## Why

The sound gate refuses what reviewers would refuse, but nothing says whether it still does. Its
measures and the narration's judgment changed in more than 50 commits since 25 October 2026, and each
was checked against made examples or by hand against deliveries that no longer stand. Decision 7 of
the draft `let-narration-converge` asks for a calibration set for every gate on sound: recordings that
hold a finding a reviewer or the owner named, and the share of them the gate catches.

The question can be asked today without a model. Review round 21 of the ETHOS film named four
sentences whose voice began 0.40 to 0.45 s after their first word was aligned (finding `zh-R21-02`).
That soundtrack still stands, and on 23 December 2026 the current gate, asked about its 150 sentences,
refused those four and no other.

## What Changes

- **A film may keep calibration recordings** in `assets/audio/calibration/`: one thought cut from a
  delivered soundtrack, and beside it a record of its timeline, its program gain, who named what
  there, and the complete set of places each line is to refuse.
- **`filmkit check` asks a new question, `calibration`.** It judges every kept recording by the sound
  gate's own functions for a sentence's onset, a thought's ending and a phrase's ending, and refuses
  each place where the gate and the record differ: a named place the gate passes, or a place the gate
  refuses that nobody named. A passing check states, for each line, how many named places it caught.
- **A module command keeps a recording:** `python -m filmkit.soundtrack.calibration` cuts a thought
  from an edition's soundtrack with its record, and refuses a cut that the gate judges otherwise than
  it judges the whole soundtrack.

## Capabilities

### New Capabilities

- `gate-calibration`: the kept recordings, their record, the check's question and the command that
  keeps one.

### Modified Capabilities

None. The sound gate's lines and their verdicts stay as `sound-gates` and `narration-endings` state.

## Impact

- `src/filmkit/soundtrack/calibration.py` (new), `src/filmkit/check.py`, their tests,
  `docs/verbs.md`, `docs/film-layout.md`, `CHANGELOG.md`, and the draft `let-narration-converge`.
- A film that keeps no recording changes nothing: its check names the question as not judged, and no
  output byte of any film changes.
- Out of scope: the lines a take is judged by before assembly (`units`, `pause`, `terms`, the rates),
  and clarity, each for the reason design decision 3 gives; adopting a set in either film, which is
  that film's own Change.
