Every heavy command named here — a narration, the repository's full check and the acceptance on
the released films — runs as the child of one host ticket, `ethos host run --wait <seconds> --root
<lane> -- <command>`, queued under the host rules. Evidence named here is in
`build/evidence/control-the-speaking-rate/` of the lane.

## 1. The line

- [x] 1.1 Declare a speaking-rate line per edition in the film's `[narration.flow]` and load it
      (design decision 1). Done when `tests/test_film.py` loads a declaration with a line and one
      without, and refuses a line at or below 0.
- [x] 1.2 Make flow's thought rate the articulation rate and judge each take by the
      `speaking_rate` line on it, recording the rate always and judging it only where the line is
      declared (decision 1). Done when `tests/narration/test_flow.py` holds both scenarios of "A
      thought's speaking rate is its articulation rate" and `tests/narration/test_judgment.py` the
      four of "A take is held to its edition's speaking-rate line" and the ending-and-rate scenario
      of the judgment's lines.

## 2. Rate references

- [x] 2.1 Read and check a cast's rate references as the reference's chain and one stretch step
      (decision 3). Done when `tests/narration/test_references.py` holds the scenarios of "A cast
      binds each rate reference by its tempo, its digest and its stretch" and "A rate reference
      that does not bind is refused".
- [x] 2.2 Make and bind a rate reference with the stretch its step names (decision 3). Done when
      `tests/narration/test_reference_edits.py` holds the scenarios of "The engine makes and binds a
      rate reference" and "Making a rate reference changes nothing it cannot make again" with a
      stand-in tool, and Rubber Band 4.0.0 gives the same SHA-256 twice on the sample film's
      English reference.

## 3. Narration from a rate reference

- [x] 3.1 Let a thought's retake state its tempo, its request name the rate reference's SHA-256,
      and synthesis narrate it from that reference or refuse a tempo the cast does not hold
      (decision 4). Done when `tests/narration/test_retakes.py` and
      `tests/narration/test_thought_groups.py` hold the scenarios of "A retake states the tempo of
      the reference it was narrated from" and "A retake whose tempo the cast does not hold is
      refused".

## 4. Convergence

- [x] 4.1 Give a thought that the `speaking_rate` line refuses its candidates from the rate
      references, one tempo a round, the nearest to 1 first (decision 5). Done when
      `tests/narration/test_converge_rate.py` holds both scenarios of "A thought spoken too fast gets
      its candidates from the rate references".
- [x] 4.2 Add the speaking rate's margin to the choice (decision 5). Done when
      `tests/narration/test_converge.py` holds the slower-take scenario and the choice's other
      scenarios pass unchanged.

## 5. Review

- [x] 5.1 State every thought's rate, the edition's line and its distribution in the review's
      measurement (decision 6). Done when `tests/review/test_measurement.py` holds both scenarios
      of "The review states each thought's speaking rate".

## 6. Documents

- [x] 6.1 Record the Change in `CHANGELOG.md` under `Unreleased`, naming the cast's new retake key
      as the breaking interface. Done when the Markdown checks pass.
- [x] 6.2 Name Rubber Band in `AGENTS.md`'s Host Tools and in `CONTRIBUTING.md`'s tools as the tool
      for making a rate reference only. Done when the prose gate passes and neither file names it
      for a build.

## 7. Acceptance

- [x] 7.1 Run the line on the released films: every thought's flow rate in each released edition,
      each edition's median, 95th percentile and fastest rate, and the thoughts a line at that
      95th percentile would refuse, with their lengths. Done when the record in the evidence names
      every released edition. (`task-7.1-the-released-films.md`, all eight editions)
- [x] 7.2 Converge a scratch copy of the DDWG film's December English edition with a line of 6.90
      and rate references at 0.92 and 0.85 (the owner's choice, D-160 and D-161), and record every
      thought the line refuses, which tempo narrated it anew, its rate and its span. Done when the
      record shows every refused thought under the line or names what the convergence could not
      settle, and no take of a thought the line passes changed. (`task-7.2-the-convergence.md`: all
      ten under the line, 196 of 206 takes the film's bytes)
- [x] 7.3 Give the Change one independent review by a reviewer that has not seen it, and answer
      each finding in the code or in this Change. Done when every answer is recorded in the
      evidence.
- [x] 7.4 Run the repository's full check on the lane's head. Done when it passes and its test
      counts are recorded in the evidence. (`DONE-check-5.txt`: 3550 passed on `4799fee6`)
