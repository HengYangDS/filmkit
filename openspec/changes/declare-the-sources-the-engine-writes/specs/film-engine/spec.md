## ADDED Requirements

### Requirement: The source check holds each source the engine writes to the form it writes

`filmkit check` SHALL ask `written`: each edition's script, cast and readings, and the release record, where they stand, SHALL hold the engine's bytes of the JSON object each holds: indented by two, non-ASCII characters as themselves, a final newline. Each finding of a file in another form SHALL name the file, its first line that differs, the declaration that `docs/film-layout.md` states and the command that writes it back, run in the film's folder. The question SHALL write nothing.

#### Scenario: Readings in another layout

- **WHEN** the sample's English readings hold on one line an array that the engine writes one item a line
- **THEN** `filmkit check --read-only` exits 1 and names under `written` that file, its first line that differs, the declaration in `.config/checks/format-selection/policy.toml` that the page states, and the command that writes it back

#### Scenario: Sources as the engine wrote them

- **WHEN** `filmkit edit` has written an edition's script, cast and readings, and `filmkit release` the release record
- **THEN** `written` finds nothing

#### Scenario: A release record that holds no object

- **WHEN** the release record does not parse as JSON, or holds `[]`
- **THEN** `written` names it once, with why it cannot be read as a JSON object

#### Scenario: The command writes the form back

- **WHEN** the command a finding names runs on the file it names
- **THEN** the file holds the engine's bytes of its value, and `written` finds nothing of it

### Requirement: An edition's written source that cannot be read is named once

`filmkit check` SHALL name once, under `declaration`, an edition's script, cast or readings that does not parse as JSON or holds another JSON value than an object, and no other question SHALL name it. Where such a script, or a missing one, keeps the questions that read the scripts from asking, the check SHALL reach its verdict.

#### Scenario: A script that holds no object

- **WHEN** the English script holds `[]`, or does not parse as JSON
- **THEN** `filmkit check --read-only` names it once, under `declaration`, with why it cannot be read, and exits 1 with its verdict

#### Scenario: A cast or readings that hold no object

- **WHEN** the Chinese cast or the English readings hold `[]`
- **THEN** the check names that file once, under `declaration`, and `written` and `readings` name nothing of it

#### Scenario: A missing script

- **WHEN** the English script is missing
- **THEN** the check names it once, under `declaration`, as a missing file, and exits 1 with its verdict

## MODIFIED Requirements

### Requirement: One command checks a film's sources at once

`filmkit check` SHALL report at once every problem of the declaration as the loader reads it, every finding of the pinned source as the supply placed it, every source the engine writes that stands in another form, and, for every edition, every finding of the concept contract, the register, the readings, the caption terms, the references, the anchors and what the picture reads over the edition's derived timeline. It SHALL refuse while one stands, and a pass SHALL name what it did not judge.

#### Scenario: Every finding at once

- **WHEN** the declaration names a missing cover and a thought holds 你们
- **THEN** one run names both and exits 1

#### Scenario: A picture that does not load

- **WHEN** an edition's composition throws as it loads and no question finds anything
- **THEN** the check reports that edition's picture reads as not judged and refuses nothing for them, exits 0, and its passing line names that edition's picture reads with the error

#### Scenario: Where no model is supplied

- **WHEN** `filmkit check --read-only` runs after `filmkit supply source`, where no speech model, browser or dictionary is supplied and no FFmpeg is installed
- **THEN** it runs to its verdict and writes no file

#### Scenario: A pass that judged everything

- **WHEN** every question judges and none finds anything
- **THEN** the passing line says that no question of the film's sources found anything
