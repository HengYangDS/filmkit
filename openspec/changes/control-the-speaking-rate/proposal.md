## Why

The engine cannot make a thought slower. On 10 December 2026 the December edition of the DDWG film
could not be released because one English thought, 27.14, is spoken at about 7 syllables a second
of articulation, faster than the 6.90 its review holds a thought to; the review's narration
performance stayed at 94 against a floor of 95 for three rounds. Every means the engine has today
leaves the rate where the speech model puts it:

- The speech model, Qwen3-TTS 1.7B Base under mlx-audio 0.6.8, takes no rate: its `speed`
  argument is documented as not supported.
- The engine chooses among seeds. Fifteen seeds of 27.14 run 6.97 to 7.47 syllables a second;
  none reaches the line.
- The engine measures each thought's speaking rate in its flow record, for listening only; no line
  of the judgment holds a take to it. The `rate` line measures how fast its captions are read.

The owner decided the same day that the root remedy is the engine's own capability to control a
thought's speaking rate, and that changing the words is the lesser remedy (owner-words D-155,
D-156); the edition waits for this Change.

A measurement on the pinned model shows a lever that keeps the model speaking at its own pace: the
cloned speech follows the pace of its reference. With the edition's English reference stretched to
tempo 0.92 by Rubber Band's R3 engine, its formants kept, five seeds of 27.14 read 6.53 to 6.94
syllables a second of articulation (median 6.73), against 7.00 to 7.61 (median 7.42) with the
reference as it is.

## What Changes

- **One speaking rate, judged**: flow's thought rate becomes the articulation rate the reviews
  use — syllables over the summed durations of a thought's aligned words — and a film declares,
  per edition, the fastest a thought may be spoken by it. A take above it is refused by a new
  `speaking_rate` line of the judgment; a film that declares none has every take's rate recorded
  and not judged.
- **Rate references**: a film may hold slower references beside an edition's reference, each made
  once by one deterministic time stretch of it and bound in the cast by its tempo, its SHA-256 and
  its derivation, the reference's own and one step more. A command makes and binds one.
- **Candidates from them**: a thought that only the speaking rate refuses gets candidates narrated
  from the rate references, the tempo nearest the reference's own first. A retake binds the tempo
  it was narrated at beside its seed, and a narration narrates that thought from that reference.
- **The choice keeps the approved voice where it can**: among accepted candidates, the one from the
  reference nearest its own pace, then the widest margin, the speaking rate's among the margins.
- **The review measurement states each thought's speaking rate** by the same measure, with the line
  and the edition's distribution, so that a reviewer reads the engine's figure.

**BREAKING** for a film's cast: a retake may now name a tempo, which an earlier engine refuses.
A film that declares no speaking-rate line narrates and judges as before.

Out of scope: changing a take's speed after it is made; a speech model that takes a duration (the
model stays behind its interface, where one can be measured later); a line for speech that is too
slow; the films' words and their thresholds, which stay their owners'.

## Capabilities

### New Capabilities

- `speaking-rate`: the declared line on the thought rate, the rate references and their derivation,
  and the rate the review states for each thought.

### Modified Capabilities

- `narration-convergence`: the judgment holds the speaking-rate line; a thought refused for its rate
  gets candidates from the rate references; the choice prefers the reference nearest its own pace.
- `narration-retakes`: a retake binds the tempo of the reference it was narrated from.

## Impact

- `src/filmkit/narration/` (the judgment, candidates, retakes, references, synthesis's reference
  per thought), `src/filmkit/review/measurement.py`, the film declaration's loader, the sample film
  and their tests.
- A host tool for making a rate reference only, Rubber Band (`brew install rubberband`,
  GPL-2.0-or-later, run as a separate program); building a film does not run it.
- Each adopting film: declares its line and the tempi it admits, which the owner hears first; its
  editions re-converge where a take reads above the line. The DDWG film's December edition adopts
  this release before it is released.
