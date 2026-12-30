---
subject: filmkit:threshold-sources
role: research
state: canonical
relations:
  projects:
    - ../../openspec/specs/picture-motion/spec.md
    - ../../openspec/specs/picture-detail/spec.md
    - ../../openspec/specs/sound-gates/spec.md
    - ../../openspec/specs/caption-text/spec.md
---

# The sources of the threshold lines

Research date 2026-12-30. Review by 2027-06-30, or when a line below changes.

Question: where did the pace line, the row floor, the step between adjacent thoughts and the
reading rate come from, and what does each line not cover?

These four values are lines the engine reads or a film declares, each taken from a review record
of a film and each used or declared by more than one film. Decision 10 of `decide-before-heavy-work`
keeps their sources in one page so that the films cite one reading of each.

## Method

Read on 2026-12-30: filmkit's specifications and archived Change records at `dev` `ce8d02a4`; the
DDWG film's and the ETHOS film's review records in their repositories (untracked local evidence
under each film's `build/evidence/reviews/`, so cited by film, round, note and the review's date);
and filmkit's calibration note of 14 November 2026 that listed each new measure beside the notes
it answered. The essentials film's repository is not on this host, so its review round 16 is cited
through filmkit's records only, without its note text.

## The pace line: 450 px/s

| Field            | Content                                                                                                                                                                                                                                                                                |
| ---------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| In the engine    | `picture.motion.pace_limit` in `content/film.toml` (`src/filmkit/film_picture.py`), 450 to under 900 px/s. Without a declaration the motion audit records each stretch over 450 px/s; with one, `check-picture` refuses each stretch whose peak exceeds it. 900 px/s is the race line. |
| Films            | The DDWG film and the ETHOS film declare `pace_limit = 450`.                                                                                                                                                                                                                           |
| Source record    | DDWG film, review round 40 (2026-11-14): note Z40-7 (Chinese edition) records stage glides above the film's 450 px/s pace in ten scenes, up to 580 px/s; note EN40-12 (English edition) records 40 maxima above 450 px/s, largest 708. Both hold the film to 450 px/s.                 |
| Where it entered | filmkit Change `gate-the-review-measures` (commit `b9f45bd3`, 2026-11-14): the motion audit records stretches over 450 px/s and a film may declare its limit from 450 to under 900 px/s.                                                                                               |

What it does not cover:

- The motion audit follows the marks of scenes; text that no scene draws is followed by the
  detail audit, held to the same 450 and 900 px/s (`picture-detail`).
- A flow drawn with the shared library on a way that moves is judged at every phase of its clock
  since `judge-a-flow-at-every-phase` (decision 11 of `decide-before-heavy-work`); a film that
  draws its flows privately is still judged at the timeline's phase alone.
- The line is in 1080p px/s. A film's own limit above 450 is the film's declaration.

## The row floor: 1.5 em

| Field            | Content                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     |
| ---------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| In the engine    | `picture.spacing.row` in `content/film.toml`, each floor positive and optional, in em of the smaller face; the frame audit (`src/filmkit/picture/frame-audit/spacing.mjs`) reads each floor the film declares and reports each pair under it as `label_spacing`, which `check-picture` refuses unless an exception names it. `--gate-row-gaps` and `[picture] gate_row_gaps` are withdrawn.                                                                                                                                 |
| Films            | The DDWG film and the ETHOS film declare `row = 1.5`.                                                                                                                                                                                                                                                                                                                                                                                                                                                                       |
| Source records   | DDWG film, review round 40 (2026-11-14): note EN40-16 lists five rows where two names stand 30 to 43 px apart. Essentials film, review round 16: note ZH16-n3, cited in filmkit's calibration note. The space stated in em is in the Change record of `read-the-space-around-a-label` (2026-11-29): one review held a row's names 1.5 em apart, 87 px of a 58 px face at UHD. DDWG film, review round 41 (2026-11-16): note Z41-3 measured 17 to 19 px between names on alternating baselines and asked for 48 px at 1080p. |
| Where it entered | `gate-the-review-measures` (2026-11-14) recorded pairs under 1.5 em; `read-the-space-around-a-label` (2026-11-29) made the floor the film's declaration, with no default: a film that declared `gate_row_gaps = true` declares `row = 1.5`, and a film that declares no `row` is read for no row floor.                                                                                                                                                                                                                     |

What it does not cover:

- The row rule reads neighbouring names of one row that share a face; a pair under the floor that
  a film's reviewer accepted is the film's to declare as an exception.
- The 48 px clearance between names of one list that alternate between two baselines is a
  separate line of the detail audit, not the row floor.

## The step between adjacent thoughts: 0.5 dB, floor 0.25 dB

| Field            | Content                                                                                                                                                                                                                                                                                |
| ---------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| In the engine    | `thought_level_tolerance_db` in a script's voice performance, 0.25 to 6.0 dB: the assembly moves a thought farther than that from its segment's median to the edge of the tolerance by one static gain. The floor was 0.5 dB; it was lowered to 0.25 dB.                               |
| Films            | The DDWG film declares `thought_level_tolerance_db = 0.4` (with `segment_level_tolerance_db = 0.2` and `chapter_level_tolerance_db = 0.3` in English, the chapter 0.3 in Chinese).                                                                                                     |
| Source record    | DDWG film, review round 31 (2026-11-06): note R31-zh-4 measured thought loudness steps with median 0.45 LU and largest −1.51, +1.50 and +1.49 LU, and asked to tighten the in-paragraph tolerance to 0.5 dB. Restated in round 32 (R32-zh-7) and round 33 (R33-zh-7), both 2026-11-06. |
| Where it entered | `gate-the-review-measures` (2026-11-14), decision 4: two adjacent thoughts at opposite edges of a 0.5 dB tolerance stand 1.0 dB apart, the step reviewers note, and a quarter keeps them within half a decibel.                                                                        |

What it does not cover:

- The step between adjacent thoughts is measured and recorded, and its measurement refuses no
  soundtrack (`narration-flow`); the tolerance is a levelling line of the assembly, not a gate.
- It moves a thought within its segment toward the segment's median; the step across segments or
  chapters belongs to their own tolerances.

## The reading rate: 25 characters per second

| Field            | Content                                                                                                                                                                                                                                                                                                                                   |
| ---------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| In the engine    | `reading_rate = 25` in `src/filmkit/languages/en.toml` under `[captions]`; Chinese declares `"none"`. `check-sound` refuses each cue above the rate unless the film declares the cue's shown text in `[[captions.rate_exceptions]]`; the narration's judgment holds a take to the line (`rate`).                                          |
| Films            | Both editions of English are held to it; the DDWG film declares cues by their shown text in `[[captions.rate_exceptions]]`, and the ETHOS film declares none.                                                                                                                                                                             |
| Source record    | ETHOS film, English edition, review round 10 (2026-11-07): note EN-R10-07 measured three cues above 25 characters per second (27.6, 26.0, 28.6) and asked filmkit to join each with a neighbour to stay at or under 25 characters per second. Carried in round 13 (EN-R13-02, 2026-11-09), round 15 and round 16 (EN-R16-02, 2026-11-11). |
| Where it entered | filmkit Change `answer-the-engine-notes` (commit `6fb8d747`, 2026-11-12): `READING_RATES = {"en": 25}`, the measure of the English reviews; Chinese cues have no reading rate.                                                                                                                                                            |

What it does not cover:

- Only English; Chinese cues are held to no rate.
- A cue a film declares by its shown text is recorded with its rate instead of refused.
- The rate counts characters shown per second, not the spoken pace of a thought.

## What this page does not cover

- The essentials film's review records, which are not on this host; its round 16 is cited through
  filmkit's calibration note of 14 November 2026 only, and the 1.5 em review note's round and date
  are not yet confirmed from its own record.
- The voice clarity floor (18.0 dB in both films), which is a film's declaration rather than one of
  these four lines.
- Thresholds that one film only uses, and the lines set by filmkit's own measurement without a
  review record.
