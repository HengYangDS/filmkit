## Why

The ETHOS film's December English narration holds, after the last word of its thought 09.3, a soft unvoiced sound 0.73 s after the word, heard for 0.58 s, that the owner heard as a breath in the join (his items D-92 and D-93); he then asked that its cause be found and cured where it arises. The diagnosis found it in the voice model's own output: the take is the model's whole output for its text, uncut, and the model generated about 2 s after "mistake" before its end code, the sound among them. No line of the judgment reads the span between a take's last word and its end, so every line passed it and the convergence bound it [S1]. Of the two cures put to him, a line that refuses such a take and a release of the sound at the join after the fact, the owner chose this line for 0.42.0 on 1 December 2026, and set the release aside (design decision 7).

## What Changes

- **A new judgment line, `tail`, beside `ending` and `phrase`.** From the end of a take's last aligned item to the take's end, read on the take at its own rate, once the voice has held `DECAYED_SECONDS`, 0.2 s, of heard quiet, a frame heard above the engine's heard line, voiced or not, refuses the take; the convergence then retakes the thought by its rounds, as for every refused line. No hearing settles it.
- **Its limits are the engine's where they exist.** The heard line is `soundtrack/quiet.py`'s `HEARD_QUIET_DBFS`, the line the assembly designs a join's quiet by, and the frame its `FRAME_SECONDS`; the decay of 0.2 s is a new constant of `narration/take_edges.py`, longer than the longest heard quiet inside any word of the films read, 0.11 s.
- **The take's record names what it found.** Each judged take gains `sound_after_last_word`: the sound found, `null` where none is, and no key where the take has no aligned item, the line then recorded as not judged with its reason; its `lines` gain `tail`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `narration-convergence`: a take is judged also by the sound after its last word, and refused when it holds one.

## Impact

- **Engine:** `narration/take_edges.py` (`DECAYED_SECONDS`, `sound_after`, and `_heard_quiet`, the one reading of a take's 10 ms frame levels and runs of heard quiet that `sound_after` and `phrase_ends` share); `narration/judgment.py` (`LINES`, `SAID`, `measured`, `judge` and the module's docstring); `narration/converge.py` and `narration/judge.py` (their docstrings count the lines).
- **Tests:** `tests/narration/test_take_edges.py`, `tests/narration/test_judgment.py`; `tests/narration/test_converge_edges.py`, whose halting takes say their words where their alignment alone places them (design decision 9).
- **Documentation:** `CHANGELOG.md` under `Unreleased`, `Fixed`; the specification through the delta.
- **Films:** no output byte changes on adoption until a film's next convergence, which judges every take again. On the acceptance scan of 1 December 2026, of the 1,327 distinct takes selected in any edition on disk, the line refuses one, the December English 09.3; of the 3,931 unselected takes read it refuses none, nor the seven others, read whole, though the proxy that reads the unselected takes sees only a sound under -40 dBFS after the decay; the fused film's preview copy of chapters 6 to 11, still converging, changes these counts. Every other selected take keeps its bytes.
- **09.3:** at the December lane's next convergence the line refuses its bound take, should the take's own alignment end its last word before about 13.33 s, as the segment's alignment does at 12.80 s; that alignment is unproved until then. Round 1 then judges again, from the files the former run left, the three candidates that passed every line on 0.41.0, generating nothing while the voice libraries' versions stand, and binds 91795, which that run bound in round 1 and replaced, for a reason its record does not keep. Should it be refused again, round 2 offers nothing and the run-on round generates three run-on takes; should those settle nothing, 09.3 ends not narratable as written. The films' coordinator then runs the convergence again with `--rounds 3`: where 91795 was left bound, its round 1 skips it and binds 107633 from disk, generating nothing; where a run-on take was bound last, its round 1 binds 91795 again, and should that be refused, the third round's new plain takes follow. Should that fail, the text is the owner's to change (design decision 6). A round that offered its other accepted candidates within the same run would save that rerun; it is a Change of the convergence, not taken here. The owner hears the bound take with the whole narration (item D-79).
- **Cost:** the line takes a median 0.068 ms a take on samples the judgment has already read. A refused thought costs, by the convergence's rule, up to `--rounds` times `--takes` candidates and a run-on round of `--takes`, each generated only where no former run left it under the same request; for 09.3, nothing generated should 91795 hold, three run-on takes should it not.
- **Release:** 0.42.0, on the lane's head; not breaking.

Owner: the engine's maintainer.

## Sources

Numbered as in the design.
