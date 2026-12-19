## ADDED Requirements

### Requirement: The native quiet that two pauses inside a thought share is capped once

Where the native quiet that the assembly finds for one pause inside a thought overlaps the quiet it finds for the next, as around a word aligned with no length inside a pause, the two SHALL be one run of quiet, capped once at the larger of the two pauses' caps. The recording SHALL lose exactly the quiet that its aligned times lose, and no sample SHALL be heard twice.

#### Scenario: A word with no length inside a pause

- **WHEN** 300 ms of native quiet lie between two words, a third word is aligned with no length in its middle, and the cap is 0.12 s
- **THEN** one cut removes 0.18 s from the middle of the quiet, the recording is 0.18 s shorter, and the next word moves 0.18 s and is heard where it is aligned

#### Scenario: Pauses whose quiet does not overlap

- **WHEN** the native quiet of two consecutive pauses inside a thought does not overlap
- **THEN** each pause is capped in its own quiet at its own cap
