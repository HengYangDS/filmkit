## ADDED Requirements

### Requirement: A film declares that its narration requires a passed text review

A film's declaration MAY hold `[text_review]` with `required`, a boolean false where absent. When it is true, the engine SHALL refuse a narration that loads a model, before any step, unless `content/review/text-review.json` holds an entry for the edition reading `pass` whose `script_sha256` equals the edition's script's SHA-256 now.

#### Scenario: A film that does not declare it

- **WHEN** a film whose declaration holds no `[text_review]` table narrates an edition with no record
- **THEN** the narration runs as before

#### Scenario: A passing record for the current script

- **WHEN** a film declares `[text_review] required = true` and the record's entry for the edition reads `pass` with the script's SHA-256 now
- **THEN** the narration runs

#### Scenario: A record without a passing verdict for the edition

- **WHEN** the film declares the requirement and the record is missing, has no entry for the edition, or reads `fail`
- **THEN** the narration is refused before any model loads, in one line naming the record and the edition

#### Scenario: A record made for another script

- **WHEN** the film declares the requirement and the edition's script changed after the record was made
- **THEN** the narration is refused before any model loads, naming both the recorded SHA-256 and the script's SHA-256 now

#### Scenario: A dry run

- **WHEN** the film declares the requirement with no passing record and the narration is a dry run
- **THEN** the plan is printed and the run is not refused

### Requirement: The text review record's form

When a film declares `[text_review] required = true`, the record at `content/review/text-review.json` SHALL be a JSON object holding `schema_version` 1 and `editions`, keyed by the film's declared edition codes, each entry holding exactly `script_sha256`, 64 lowercase hexadecimal digits, and `verdict`, `pass` or `fail`. The engine SHALL refuse a record of another form, naming an undeclared edition, or unreadable, in one line naming the record and the problem.

#### Scenario: A record for an undeclared edition

- **WHEN** the record holds an entry for an edition the film does not declare
- **THEN** the engine refuses it, naming the record and the edition

#### Scenario: An unknown key or another verdict

- **WHEN** an entry holds a key other than `script_sha256` and `verdict`, or a verdict other than `pass` and `fail`
- **THEN** the engine refuses the record, naming the record and the entry
