## RENAMED Requirements

- FROM: `### Requirement: An edit releases a run-on retake whose words no longer follow its thought`
- TO: `### Requirement: An edit releases a retake that no longer binds its thought's speech`

## MODIFIED Requirements

### Requirement: An edit releases a retake that no longer binds its thought's speech

After an edition's edits, `filmkit edit` SHALL release every retake of a segment the edited script holds that no longer binds its thought's speech there through the current pronunciation, by the one rule that names such a retake, and name each under its segment's `retakes_released`, a segment no edit changed among them. It SHALL NOT read a retake of a segment the script lacks. Every other retake SHALL be kept; a dry run SHALL report the same and write nothing.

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

#### Scenario: A run-on in no run-on's form

- **WHEN** a retake of 03.2 reads on into the words of 04.1 with its cut at sample 0, and an edit changes 01.2 alone
- **THEN** 03.2's retake is released and named under segment 03's `retakes_released`

#### Scenario: A segment the script does not hold

- **WHEN** the cast holds a run-on retake of a segment 09 that the script does not hold, and an edit changes 01.2 alone
- **THEN** that retake is kept as it stands, and no entry of segment 09 is written

#### Scenario: A dry run

- **WHEN** an edit given with `--edits` and `--dry-run` replaces a phrase of 03.2, into which a retake of 03.1 reads on
- **THEN** it reports segment 03's entry naming 03.1's retake under `retakes_released` and writes nothing, and the same edit without `--dry-run` reports the same

#### Scenario: A pronunciation that respelled a retaken thought

- **WHEN** the English pronunciation gains a rule that respells a word of 02.3, whose retake records the spoken text 02.3 had before, and an edit changes 01.1 alone
- **THEN** the cast is written without 02.3's retake, and the report holds an entry of segment 02, whose thoughts did not change, naming it under `retakes_released`; the same edit with `--dry-run` reports the same and writes nothing

### Requirement: A binding that changes the voice releases the cast's retakes

Where a `reference` edit changes the cast's digest, transcript or treatment, it SHALL release every retake that the edition's other edits and its release of retakes leave, naming each under `released_retakes` with its seed, null where it states none, and name the edition's hearings and term references; where all three stand, it SHALL write the derivation alone and keep those retakes. A retake that the release of retakes released SHALL be named in its segment's `retakes_released` alone.

#### Scenario: The same voice with its chain

- **WHEN** the record states the cast's present digest, transcript and treatment and a derivation that differs
- **THEN** the cast's derivation is written, every retake is kept, and the report names no hearing or term reference

#### Scenario: Another treatment

- **WHEN** the record states the cast's present digest and transcript and another treatment
- **THEN** the cast states the record's treatment, every retake of the cast is released, and the report's `released_retakes` names each with its seed, null where it states none

#### Scenario: What the new voice replaces

- **WHEN** the binding changes the Chinese voice, the film records the owner's hearing of a Chinese take, and the Chinese edition declares a term reference
- **THEN** the report names the hearing, the term reference and, under `released_retakes`, each released retake with its seed

#### Scenario: A dry run

- **WHEN** the same binding runs with `--dry-run`
- **THEN** it reports the same and writes nothing

#### Scenario: The same voice over a run-on that no longer follows

- **WHEN** the Chinese cast holds a retake of 01.1 whose run-on is not what 01.2 says and a retake of 04.1, and the record states the cast's present digest, transcript and treatment
- **THEN** 01.1's retake is released and named under segment 01's `retakes_released`, 04.1's is kept, and `released_retakes` names none

#### Scenario: Another treatment over a run-on that no longer follows

- **WHEN** the record binding the same cast states another treatment
- **THEN** 01.1's retake is named under segment 01's `retakes_released` alone and 04.1's under `released_retakes` alone, with its seed, and the cast keeps no retake
