## ADDED Requirements

### Requirement: The Python suite's gate runs under a deadline of its own, inside the hosted job's

The proof's gate `native-behavior` SHALL declare its own deadline, `timeout_seconds`, and ETHOS SHALL run the gate under it. Every deadline that a gate of the proof sets declares SHALL be shorter than the deadline of the hosted job that runs the proof.

#### Scenario: The gate's own deadline

- **WHEN** ETHOS runs `native-behavior`, alone or in the full proof
- **THEN** the gate's completion event names the declared deadline, with the gate as its source

#### Scenario: Inside the hosted job

- **WHEN** the repository's gate declarations and its CI declaration are read
- **THEN** every deadline that a gate declares is shorter than the hosted job's deadline
