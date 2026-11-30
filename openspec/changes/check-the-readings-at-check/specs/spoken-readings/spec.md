## ADDED Requirements

### Requirement: The readings check holds each heteronym occurrence to its recorded part of speech

Whatever the pronunciation's schema version, for every edition, the readings check SHALL read the listening plan's derivation of its occurrences and SHALL name at once, in the script's order, each heteronym occurrence whose part of speech the readings leave out or record as one the heteronym does not read, each recorded key that names no heteronym occurrence, and readings of another form. A readings file that is not JSON SHALL be named once, under the check's question `declaration`.

#### Scenario: An occurrence an edit adds

- **WHEN** `filmkit edit` adds to the English segment 01 a second occurrence of `recording`, which the English readings read as a heteronym, and the readings record no part of speech for it
- **THEN** `filmkit check --read-only` refuses, its question `readings` naming `en`, `recording` and the key that the edit's report names to record

#### Scenario: An occurrence without its part of speech

- **WHEN** the English readings no longer record the part of speech of `recording` at `01:105`
- **THEN** the check's question `readings` names `en`, `recording`, `01:105`, the part `noun` that `recording` reads and the field `grammar.recording`

#### Scenario: A version 1 contract

- **WHEN** the pronunciation declares schema version 1 and the English readings no longer record the part of speech of `recording` at `01:105`
- **THEN** the check's question `readings` names `en`, `recording` and `01:105`

#### Scenario: A key that names no current occurrence

- **WHEN** the English readings record a part of speech for `recording` at `01:140`, where no `recording` stands
- **THEN** the check's question `readings` names `en`, `recording` and `01:140`

#### Scenario: A key at an occurrence that a lexical target reads

- **WHEN** the English pronunciation declares `recording` as a lexical target and the English readings record its part of speech at `01:105`
- **THEN** the check's question `readings` names `en`, `recording`, `01:105` and the lexical target, and says to remove the key or to drop the target so that its heteronym reading applies

#### Scenario: A part of speech the heteronym does not read

- **WHEN** the English readings record `verb` for `recording` at `01:105`, and the heteronym `recording` reads only as a noun
- **THEN** the check's question `readings` names `en`, the key and the part of speech the heteronym reads

#### Scenario: Every gap at once

- **WHEN** one heteronym occurrence has no recorded part of speech and one recorded key names no current occurrence
- **THEN** one run of the check names both under `readings`, in the script's order

#### Scenario: Readings of another form

- **WHEN** an edition's readings hold a field that the readings' form does not
- **THEN** the question `readings` names the readings file and the field, and the check's other questions are asked
- **AND** `filmkit edit` refuses an edit of that edition's script in the same words

#### Scenario: Readings that are not JSON

- **WHEN** an edition's readings file is not JSON
- **THEN** the check's question `declaration` names the file once, and the question `readings` names nothing of it

## MODIFIED Requirements

### Requirement: Every watched character resolves to a declared reading

For a pronunciation contract of schema version 2, in each edition whose language declares the reading check `pinyin-readings`, every occurrence in the narration of a character on the watch list that the language's declaration holds for that check SHALL resolve to the reading of the longest declared word that covers it. An occurrence that does not resolve SHALL be refused with its segment, thought, position and surrounding text, and all such occurrences SHALL be reported together.

#### Scenario: An undeclared single character

- **WHEN** 还 occurs outside every declared word and the film does not declare 还
- **THEN** the check refuses and names the segment, thought, position and the text around it

#### Scenario: A version 1 contract

- **WHEN** the pronunciation contract declares schema version 1
- **THEN** no watched character's reading is checked, and narration proceeds as before

#### Scenario: A test language's own watch list

- **WHEN** the engine's tests declare `xa` with Chinese's values but a watch list without 还, and an `xa` thought says 还 outside every declared word
- **THEN** the check accepts the `xa` thought, while a Chinese thought that says 还 so is refused
