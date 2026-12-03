## Why

The convergence gives each refused thought a round of candidates for each plain round asked and then a run-on round (`narration/converge.py:554-570` at `34817587`). When the speech recognizer hears one place of a thought's text as another word in every take, the `units` line refuses every take alike, and only the owner's hearing settles that line. On 1 December 2026 the fused film's preview of chapters 6 to 11 made 17 takes for two such thoughts, zh 27.6 and 27.7, in a run of 909 s, and named both not narratable as written [S1]. Asked of the films' last convergence records, by the installed engine's measure and by the records' own verdicts, the rule below stops 9 thoughts and leaves 27 plain takes unmade, none of which passed `units`; and the eight thoughts it would send to the owner's ear have each since been heard by him and recorded as saying their words ([S3], [S6]). The engine's queue holds the case as row 6ae [S2].

## What Changes

The end state: once a thought's first round shows the recognizer hearing one place of its text otherwise in every take, the narration makes no further plain take for it; after its last round, a thought that only `units` keeps refused waits for the owner's ear, named in the convergence's record and its report with its take, its transcript and each place heard otherwise with its window in the take. A thought whose refusals differ keeps every round.

- **The places heard otherwise.** `recognition.compared` names, beside the distance it counts, the units of the text heard otherwise on the cheapest alignment it already walks, a unit added apart; `judgment.measured` records them under `heard_otherwise`, each with its window in the take from the take's alignment, or none where the alignment does not cover the text.
- **Refused alike.** After round 1, a thought is refused alike when its take and each plain candidate of round 1 fail `units` and one place of its text is heard otherwise in each.
- **No further plain round; the run-on round stays.** A thought refused alike gets no candidate in rounds 2 and later, and keeps its run-on round; a run-on candidate that passes is chosen as today.
- **The ear at the end.** After its last round, a thought whose take and every candidate the run judged `units` refuses, one of them by `units` alone, waits for the owner's ear with the take `judgment.choose` would bind among those, the cast unchanged; once a record of hearing names that take, the next run binds it, generating nothing.
- **The entries for the ear name their lines.** Each entry under `for_the_ear` states the lines that hold it under `held_by`: `clarity`, `units`, or both where the take named by `units` also reads under its clarity line with no hearing that settles its clarity; a `units` entry names the transcript and each place with its unit and window, and the command's lines say them. `judge` names each place of a take that `units` refuses.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `narration-convergence`: a thought the recognizer refuses alike gets no further plain round; a take records each place heard otherwise with its window; a thought that only `units` keeps refused waits for the owner's ear after its last round, named with its places.

## Impact

- **Engine:** `narration/recognition.py` (`Compared.places`, named by `compared`); `narration/spoken_units.py` (the places' windows); `narration/judgment.py` (`measured` records `heard_otherwise`; `ear`, `waiting` and `refusal` name each entry's lines and, for `units`, its places); `narration/converge.py` (the stop, the end, the binding of a heard take, `round_of` and `converge`, `write_record`'s `for_the_ear` and `unsettled`, the docstring's steps 3 and 4 and its paragraph on the ear); `narration/judge.py` (its docstring names each entry's lines).
- **Tests:** `tests/narration/test_recognition.py`; `tests/narration/test_spoken_units.py` (the places' windows); `tests/narration/test_converge_alike.py`, new; `tests/narration/test_converge.py` and `tests/narration/test_units_line.py`, whose cases read an entry for the ear whole; `tests/narration/converging.py`, which holds the convergence tests' stand-in for a take's clarity.
- **Documentation:** `CHANGELOG.md` under `Unreleased`, `Changed`.
- **Films** (design decision 7): recordings, requests, selections and settled editions stay byte for byte as they are. The judgment and convergence records gain `heard_otherwise`, and each entry for the ear the lines that hold it, at the first narration after adoption. A narration with a thought refused alike makes fewer takes, 27 fewer over the films' last records, and a thought that only `units` keeps refused is named for the ear where today it is named not narratable as written; it exits 1 in both.
- **Release:** in 0.44.0, after `read-a-takes-frames-and-quiet-in-one-place` and row 6y (design decision 8); not breaking.

Owner: the engine's maintainer.

## Sources

Numbered as in the design.
