## Why

The narration can settle a take that the sound gate then refuses for a stopped phrase. The judgment measures a take's phrase ends on the take at its own rate, 24 kHz (`narration/judgment.py:403-405`, `:440-447` at `fd53086a`), while the gate measures them on the soundtrack, which the assembly builds from each recording decoded by FFmpeg to the film's 48 kHz (`media.py:174-199`, `soundtrack/assembly.py:186-198`). The two use one rule and one bound (`narration/take_edges.py:115-150`); the decode alone moves a fall across the line. In the fused film's preview of chapters 1 to 5 on 0.41.0, the Chinese thought 04.3 passed the judgment, its fall after 「录」 shortest 6.5 ms on the take, and the gate refused it: on the decode its fall is 5.0 ms at 6 dB, under the 6 ms bound [S2]. The engine's queue holds it as row 6ab [S1].

## What Changes

The end state: the narration judges the phrase line on the take decoded by the function the assembly decodes each recording with, the one owner of the decode, on that decode's scale, 3.01 dB below the take, at the same gains on that scale. Measured with the selection's alignment, on the films on 0.41.0 a take the narration settles is then one the gate passes on that line, and the reverse. On the three films that pin 0.22.3, whose soundtracks that engine assembled, their gates pass two phrase ends that the line stops on the decode, as they pass two that it stops today, and neither basis passes a phrase end the gates stop (design decision 2). The gains a soundtrack gives a thought, which the judgment does not know, leave a residual that the design measures and leaves open (design decision 4).

- **One owner of the decode.** The assembly's decode, `media.decoded_recording`, is the only decode of a recording. The function that decodes a take through a work file removed after, `_decoded` of the line `rate` today (`narration/caption_rate.py:139-142`), moves to `media` beside it, and the judgment and the line `rate` call it there.
- **The phrase line reads the decode.** `judgment.measured` decodes each take once and judges its phrase ends on the decode's first channel at the film's rate, on the decode's scale, 3.01 dB below the take, at the same gains on that scale, placed by the take's own alignment.
- **The line `rate` reads the same samples.** `caption_rate.measured` takes the decoded samples in place of the take's path, so a take is decoded once for both lines.
- **What stays:** every other line keeps the samples it reads today: the ending, the opening, the pauses, the terms and the length are measured on the take at its own rate, the units on the recognizer's reading of it and the clarity on the clarity measure's decode of it; the assembly, the sound gate and every record's form stay as they are. A phrase end's `end_sample` in the judgment's record counts samples at the film's rate.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `narration-convergence`: a take's phrase ends are judged on the take as the assembly decodes it, and its caption cues on the same samples.

## Impact

- **Engine:** `media.py` (the decode through a removed work file, moved from `narration/caption_rate.py`); `narration/judgment.py` (`measured` decodes once and judges the phrase line on the decode; the module's docstring names the basis); `narration/caption_rate.py` (`measured` takes the decoded samples; `_segment` calls the moved decode; the module's docstring); `narration/take_edges.py` (the comment on `FALL_GAINS` names the phrase line's scale).
- **Tests:** a new `tests/narration/test_phrase_decode.py`; the fixture `stand_ins` of `tests/narration/conftest.py` stands in for the decode, in place of the two copies in `tests/narration/test_caption_rate.py` and `tests/narration/test_converge_rate.py`, through a fixture of the decode alone, `decodes`, which the audition's fixture in `tests/narration/test_audition.py` asks for too.
- **Documentation:** `CHANGELOG.md` under `Unreleased`, `Fixed`.
- **Films** (design decision 5): no output byte changes on adoption. A film's next convergence judges every take again, as after every engine release; of the 1,072 takes and 5,017 phrase ends read across 14 editions, measured with the selection's alignment, the phrase line changes for one take of the films on 0.41.0, the fused film's Chinese 04.3, which would be refused and retaken, as the gate refused it, and which its copy has since retaken by hand; on the three films that pin an older engine it changes for two English takes of `ddwg-film`, one each way, when that film adopts the engine, and the gate of its soundtrack passes both [S3, S5].
- **Cost:** the judgment spends 0.02 to 0.17 s more CPU a take, or 0.05 to 0.22 s where the language declares no reading rate and the take was not decoded before (design decision 3).
- **Release:** 0.42.0, on the lane's head; not breaking.

Owner: the engine's maintainer.

## Sources

Numbered as in the design.
