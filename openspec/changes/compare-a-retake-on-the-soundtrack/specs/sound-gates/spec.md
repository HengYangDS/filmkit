## ADDED Requirements

### Requirement: The sound gate record states each thought's selected take

When a film declares `[sound.previous]` for an edition, each row of that edition's sound gate record's `clarity.thoughts` SHALL state `take_sha256`, the audio SHA-256 of the selected take the assembled soundtrack holds, or null where the thought has no selected take or the assembly holds another selection.

#### Scenario: A thought the soundtrack holds

- **WHEN** the film declares the edition's previous record and the assembly record names the selected take of a thought as its source
- **THEN** the thought's row states that take's audio SHA-256

#### Scenario: A thought no selection or another take stands for

- **WHEN** the film declares the edition's previous record and the edition has no selected take of a thought, or the assembly holds a recording other than the selected one
- **THEN** the thought's row states `take_sha256` null

#### Scenario: An edition without a previous record

- **WHEN** the film declares no `[sound.previous]` for an edition
- **THEN** its thought rows state no `take_sha256` and the record binds no previous record

### Requirement: A retake reading lower than the previous edition's take is refused

When a film declares `[sound.previous]` for an edition, a path to that edition's previous sound gate record, `check-sound` SHALL bind that record by SHA-256 and refuse each thought whose `take_sha256` differs from the previous record's, both clarity readings stated, when its clarity reads lower than the previous edition's by more than `sound.previous_margin_db` (default 0.3).

#### Scenario: A retaken thought that reads lower

- **WHEN** a thought's take changed and its clarity reads lower than the previous edition's by more than the margin
- **THEN** the sound gate is refused in one finding naming the thought, both readings, the margin and both take digests

#### Scenario: A retaken thought within the margin

- **WHEN** a thought's take changed and its clarity reads the previous edition's or lower by at most the margin
- **THEN** that thought is no finding

#### Scenario: A thought whose take did not change

- **WHEN** a thought's `take_sha256` equals the previous record's
- **THEN** that thought is no finding however its clarity reads

#### Scenario: A thought the previous record lacks

- **WHEN** the previous record holds no row for a thought, or its row states no `take_sha256`
- **THEN** that thought is no finding

#### Scenario: Each edition's own previous record

- **WHEN** a film declares a previous record for each of two editions
- **THEN** each edition's gate binds and compares against its own record

### Requirement: A previous record of another form is refused in one line

A previous sound gate record that is missing, unreadable, or whose `clarity.thoughts` is not a list of rows that state a text `id`, a number or null `cpp_db` and a text or null `take_sha256`, SHALL be refused in one line naming its path and the problem.

#### Scenario: A missing previous record

- **WHEN** the declared previous record file does not stand
- **THEN** the gate is refused in one line naming the path and that it is missing

#### Scenario: A malformed previous row

- **WHEN** a previous row has no text `id` or a `cpp_db` that is not a number
- **THEN** the gate is refused in one line naming the path and the problem
