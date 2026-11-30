## ADDED Requirements

### Requirement: The readings check holds each heteronym occurrence to its recorded part of speech

For every edition, the readings check SHALL read the listening plan's derivation of its occurrences and SHALL name at once as its findings each heteronym occurrence whose part of speech the readings leave out or record as one the heteronym does not read, each recorded key that names no current occurrence, and readings of another form, naming the edition and the term with its key and the parts it reads, or the readings file and its field.

#### Scenario: An occurrence an edit adds

- **WHEN** `filmkit edit` adds to the English segment 01 a second occurrence of `recording`, which the English readings read as a heteronym, and the readings record no part of speech for it
- **THEN** `filmkit check --read-only` refuses, its question `readings` naming `en`, `recording` and the key that the edit's report names to record

#### Scenario: An occurrence without its part of speech

- **WHEN** the English readings no longer record the part of speech of `recording` at `01:105`
- **THEN** the check's question `readings` names `en`, `recording` and `01:105`

#### Scenario: A key that names no current occurrence

- **WHEN** the English readings record a part of speech for `recording` at `01:140`, where no `recording` stands
- **THEN** the check's question `readings` names `en`, `recording` and `01:140`

#### Scenario: A part of speech the heteronym does not read

- **WHEN** the English readings record `verb` for `recording` at `01:105`, and the heteronym `recording` reads only as a noun
- **THEN** the check's question `readings` names `en`, the key and the part of speech the heteronym reads

#### Scenario: Every gap at once

- **WHEN** one heteronym occurrence has no recorded part of speech and one recorded key names no current occurrence
- **THEN** one run of the check names both under `readings`

#### Scenario: Readings of another form

- **WHEN** an edition's readings hold a field that the readings' form does not
- **THEN** the question `readings` names the readings file and the field, and the check's other questions are asked
