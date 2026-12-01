## RENAMED Requirements

- FROM: `### Requirement: A convergence releases a run-on retake whose words no longer follow before it narrates`
- TO: `### Requirement: A convergence releases a retake that no longer binds its thought's speech before it narrates`

## MODIFIED Requirements

### Requirement: A convergence releases a retake that no longer binds its thought's speech before it narrates

Before it first narrates, a convergence SHALL release each retake that `filmkit edit` would release over the current script and pronunciation, by the same rule; synthesis SHALL NOT refuse such a retake, for its spoken text or its run-on's words. Its record SHALL name under `retakes_released` the retakes its own run released, none where it released none; that key is exempt from "A convergence keeps a record and repeats nothing", so a run that repeats nothing after a release writes it empty.

#### Scenario: A neighbour changed by the pronunciation alone

- **WHEN** a change of the Chinese pronunciation changes the spoken text of 03.7, the source check has passed on that pronunciation, and 03.6's retake reads on into the former text
- **THEN** `filmkit narrate` releases 03.6's retake before it narrates, names it in its record, and narrates 03.6 at its segment's seed

#### Scenario: A thought the pronunciation alone respelled

- **WHEN** a change of the English pronunciation respells a word of 26.1, the source check has passed on that pronunciation, and 26.1's retake records the spoken text 26.1 had before
- **THEN** `filmkit narrate` releases 26.1's retake before it narrates, names it in its record, and narrates 26.1 at its segment's seed

#### Scenario: A run-on that still follows

- **WHEN** every retake of the edition records its thought's current spoken text, where it records one, and every run-on retake reads on into the spoken text that follows its thought
- **THEN** the convergence releases nothing, and its record names no released retake

#### Scenario: A run that repeats nothing after a release

- **WHEN** the convergence runs again on an edition it settled in a run that released 03.6's retake
- **THEN** no take is generated and no narration runs, the cast is byte for byte the same, and the record names no released retake and differs from the one before in that key alone, beside the measurement of its run
