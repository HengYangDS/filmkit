## ADDED Requirements

### Requirement: A convergence releases a run-on retake whose words no longer follow before it narrates

Before it first narrates, a convergence SHALL release each run-on retake of the edition whose run-on is not the spoken text that follows its thought in the current script through the current pronunciation, and name each in its record; synthesis SHALL NOT refuse such a retake for its run-on's words.

#### Scenario: A neighbour changed by the pronunciation alone

- **WHEN** a change of the Chinese pronunciation alone changes the spoken text of 03.7, and 03.6's retake reads on into the former text
- **THEN** `filmkit narrate` releases 03.6's retake before it narrates, names it in its record, and narrates 03.6 at its segment's seed

#### Scenario: A run-on that still follows

- **WHEN** every run-on retake of the edition reads on into the spoken text that follows its thought
- **THEN** the convergence releases nothing, and its record names no released retake
