## ADDED Requirements

### Requirement: The picture gate refuses a still run at the film scan's limit

`check-picture` SHALL refuse each still run that holds 3.5 s of speech or more, the limit at which `scan-film` refuses the packaged film, and SHALL record a shorter run.

#### Scenario: Exactly the limit

- **WHEN** a still run holds 3.50 s of speech
- **THEN** `check-picture` writes a refused record that names the run

#### Scenario: Just under it

- **WHEN** a still run holds 3.49 s of speech
- **THEN** the gate records the run and refuses nothing
