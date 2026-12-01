## ADDED Requirements

### Requirement: An edit keeps each retake on its own thought or releases it

When an edit changes a segment's plain thoughts, each of its retakes SHALL stay on its own thought while the edit leaves that thought's text: where the segment keeps its number of thoughts, the thought at the same index; otherwise one before the first changed thought or after the last, its index moved by the thoughts added or removed. Any other retake SHALL move to the one thought the edit wrote that says its exact text where no other retake would move too; every other retake SHALL be released.

#### Scenario: One of two retaken thoughts of one text edited

- **WHEN** segment 05 says `甲句。` in both its thoughts, each with a retake of its own, and an edit replaces a phrase of 05.1
- **THEN** 05.2 keeps its retake, and 05.1's is released

#### Scenario: The other of them edited

- **WHEN** the same edit replaces a phrase of 05.2 instead
- **THEN** 05.1 keeps its own retake, 05.2's is released, and no retake moves onto 05.1

#### Scenario: Another thought of the segment edited

- **WHEN** a segment says one text in its first two thoughts, each retaken, and an edit replaces a phrase of its third
- **THEN** both retakes stay on their thoughts, and none is released

#### Scenario: A split before them

- **WHEN** a segment's second and third thoughts say one text, each retaken, and an edit splits its first thought in two
- **THEN** the two retakes move to its third and fourth thoughts

#### Scenario: A rewrite around one of them

- **WHEN** a rewrite of a segment that says one text in its first two thoughts, each retaken, changes its first and third thoughts and keeps its second, as a sheets run that changes those two thoughts gives it
- **THEN** the second thought keeps its retake, and the first's is released

#### Scenario: Two retakes that would move to one thought

- **WHEN** a rewrite of a segment that says one text in its first two thoughts, each retaken, changes all three of its thoughts and says that text once, in its third
- **THEN** both retakes are released, and neither moves

#### Scenario: A rewrite that swaps two thoughts

- **WHEN** a rewrite swaps a segment's first two thoughts, each retaken and each saying a text of its own, and keeps its third, also retaken
- **THEN** each of the two retakes moves with its text to the other's index, the third stays, and none is released

#### Scenario: Every text said once

- **WHEN** each thought of a segment, each retaken, says a text of its own before the edit and after it, and an edit replaces a phrase of its first thought
- **THEN** the first thought's retake is released, and every other retake stays on its thought

### Requirement: An edit names each retake once

The report of an edit SHALL name each retake of a segment whose thoughts the edit changes once in the segment's entry: a kept retake under `retakes_moved` by its index after the edit, a released retake under `retakes_released` by its own index before the edit. A kept retake that the release of retakes that no longer bind their thought's speech then releases SHALL be named once, under `retakes_released` by its index before the edit, however alike two retakes are.

#### Scenario: The reproduction's report

- **WHEN** segment 05 says `甲句。` in both its thoughts, each with a retake of its own, and an edit replaces a phrase of 05.1
- **THEN** segment 05's entry names 05.2's retake under `retakes_moved` and 05.1's under `retakes_released`, each once, and the cast holds 05.2's alone

#### Scenario: Two retakes alike in every field

- **WHEN** a segment's two thoughts say one text, their retakes are alike in every field and record a spoken text that their thoughts no longer have, and an edit replaces a phrase of one of the segment's thoughts
- **THEN** both retakes are released, and the segment's entry names each once under `retakes_released`, by its own index before the edit
