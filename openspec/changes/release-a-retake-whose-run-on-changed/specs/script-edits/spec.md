## ADDED Requirements

### Requirement: An edit releases a run-on retake whose words no longer follow its thought

After an edition's edits, `filmkit edit` SHALL release every run-on retake of the edition whose run-on is not the spoken text that follows its thought in the edited script through the current pronunciation, none following included, in whichever segment it stands, and name each in its segment's entry under `retakes_released`; a segment whose thoughts no edit changed SHALL get an entry for it. Every other retake SHALL be kept, and a dry run SHALL report the same and write nothing.

#### Scenario: A neighbour in the same segment

- **WHEN** the Chinese cast holds a retake of 03.6 that reads on into 03.7, and a sheets run rewrites 03.7 and leaves 03.6
- **THEN** the cast is written without 03.6's retake, and segment 03's entry names it under `retakes_released`

#### Scenario: A neighbour across a segment's end

- **WHEN** a retake of 03.2, the last thought of segment 03, reads on into 04.1, and an edit replaces a phrase of 04.1
- **THEN** the cast is written without 03.2's retake, and the report holds an entry of segment 03, whose thoughts did not change, naming it under `retakes_released`

#### Scenario: Words that still follow

- **WHEN** an edit changes 01.2 alone, and a retake of 03.2 reads on into 04.1
- **THEN** 03.2's retake is kept with its run-on, and no entry of segment 03 is written

#### Scenario: A run-on that an earlier edit left

- **WHEN** a retake of 05.7 reads on into words that 06.1 no longer says, and an edit changes another thought of the edition
- **THEN** 05.7's retake is released and named under its segment's `retakes_released`

#### Scenario: A retaken thought left last

- **WHEN** a retake of the last segment's first thought reads on into its second, and an edit rewrites that segment to its first thought alone
- **THEN** the retake, which no thought now follows, is released and named under its segment's `retakes_released`

#### Scenario: A dry run

- **WHEN** the edit of the same-segment scenario runs with `--dry-run`
- **THEN** it reports the same entry and writes nothing
