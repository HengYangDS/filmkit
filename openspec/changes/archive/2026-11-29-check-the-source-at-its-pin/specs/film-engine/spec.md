## ADDED Requirements

### Requirement: What the check needs and what it writes

`filmkit check` SHALL need the pinned source supplied and no model, browser, dictionary, FFmpeg or build, and SHALL write only its record, verdict and occurrence plans below `build/`, none with `--read-only`.

#### Scenario: What a check writes

- **WHEN** `filmkit check` runs without `--read-only` on a film whose source is supplied
- **THEN** it writes its record, its verdict and its occurrence plans below `build/` and no other file

## MODIFIED Requirements

### Requirement: One command checks a film's sources at once

`filmkit check` SHALL report at once every problem of the declaration as the loader reads it, every finding of the pinned source as the supply placed it, and, for every edition, every finding of the concept contract, the register, the readings, the anchors and what the picture reads over the edition's derived timeline. It SHALL refuse while one stands, and a pass SHALL name what it did not judge.

#### Scenario: Every finding at once

- **WHEN** the declaration names a missing cover and a thought holds 你们
- **THEN** one run names both and exits 1

#### Scenario: A picture that does not load

- **WHEN** an edition's composition throws as it loads and no question finds anything
- **THEN** the check reports that edition's picture reads as not judged and refuses nothing for them, exits 0, and its passing line names that edition's picture reads with the error

#### Scenario: Where no model is supplied

- **WHEN** `filmkit check --read-only` runs after `filmkit supply --source-only`, where no speech model, browser or dictionary is supplied and no FFmpeg is installed
- **THEN** it runs to its verdict and writes no file

#### Scenario: A pass that judged everything

- **WHEN** every question judges and none finds anything
- **THEN** the passing line says that no question of the film's sources found anything
