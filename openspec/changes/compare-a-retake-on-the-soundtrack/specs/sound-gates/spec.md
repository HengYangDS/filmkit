## ADDED Requirements

### Requirement: The sound gate record states each thought's selected take

Each row of the sound gate record's `clarity.thoughts` SHALL state `take_sha256`, the audio SHA-256 of the selected take the assembled soundtrack holds, or null where the thought has no selected take or the assembly holds another selection.

#### Scenario: A thought the soundtrack holds

- **WHEN** the assembly record names the selected take of a thought as its source
- **THEN** the thought's row states that take's audio SHA-256

#### Scenario: A thought no selection or another take stands for

- **WHEN** the edition has no selected take of a thought, or the assembly holds a recording other than the selected one
- **THEN** the thought's row states `take_sha256` null

### Requirement: A retake reading lower than the previous edition's take is refused

When a film declares `[sound] previous`, a path to the previous edition's sound gate record, `check-sound` SHALL bind that record by SHA-256 and refuse each thought whose `take_sha256` differs from the previous record's, with both clarity readings stated, when its clarity reads lower than the previous edition's by more than `sound.previous_margin_db` (default 0.3). It SHALL refuse a previous record that is missing or unreadable in one line naming its path and the problem.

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

#### Scenario: A film that declares no previous edition

- **WHEN** the film states no `[sound] previous`
- **THEN** the gate behaves as before and binds no previous record
