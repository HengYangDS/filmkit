## ADDED Requirements

### Requirement: The headless audits read only a text table the running engine wrote

Before the frame and motion audits measure text, the engine SHALL keep a stored text table only when
it records the SHA-256 of the film's stylesheet and each declared font as they stand and the version
of the running engine; otherwise it SHALL measure the faces again and write the table the audits read.

#### Scenario: A table of an earlier engine

- **WHEN** the film's table records the current stylesheet's and fonts' digests and another version of the engine
- **THEN** the engine measures the faces again and the audits read the table the running engine writes

#### Scenario: A table without an engine version

- **WHEN** the film's table records the current stylesheet's and fonts' digests and no engine version
- **THEN** the engine measures the faces again

#### Scenario: The running engine's table

- **WHEN** the table records the current stylesheet's and fonts' digests and the running engine's version
- **THEN** the table is kept as it is, its bytes and modification time unchanged

#### Scenario: A font changed after the engine wrote the table

- **WHEN** a declared font's bytes change after the running engine wrote the table
- **THEN** the engine measures the faces again
