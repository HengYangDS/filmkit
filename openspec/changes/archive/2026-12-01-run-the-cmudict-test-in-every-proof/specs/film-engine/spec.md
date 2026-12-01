## ADDED Requirements

### Requirement: The supply supplies the parts that a run names

`filmkit supply` SHALL name its parts as its report does, in its order: `source`, `browser`, `dictionary`, `fonts` and `models`. It SHALL supply the parts named after the verb alone, in that order, or every part where none is named, and its report SHALL hold the supplied parts' entries alone. A word that names no part SHALL be refused in one line that names the five parts, before any part is supplied.

#### Scenario: Two parts named

- **WHEN** `filmkit supply dictionary source` runs for a film whose source and dictionary are served as pinned
- **THEN** it places the source and then the dictionary, its report holds the entries `source` and `dictionary` alone, and no browser build, whole font or model is installed

#### Scenario: No part named

- **WHEN** `filmkit supply` runs
- **THEN** it supplies the source, the browser build, the dictionary, the whole fonts and the models in that order, and its report holds the five entries

#### Scenario: A word that names no part

- **WHEN** `filmkit supply source dictionaries` runs
- **THEN** the verb exits 1 in one line that names the five parts, and nothing is supplied

### Requirement: The withdrawn source-only flag names its replacement

`filmkit supply --source-only` SHALL be refused, wherever it stands among the verb's words, in one line that names `filmkit supply source`, with exit status 1 and before any part is supplied. The flag SHALL stand in no help of the verb.

#### Scenario: The flag alone or beside a part

- **WHEN** `filmkit supply --source-only`, `filmkit supply source --source-only` or `filmkit supply source --source-only dictionary` runs
- **THEN** the verb exits 1 in one line that names `filmkit supply source`, and nothing is supplied

## MODIFIED Requirements

### Requirement: One command checks a film's sources at once

`filmkit check` SHALL report at once every problem of the declaration as the loader reads it, every finding of the pinned source as the supply placed it, and, for every edition, every finding of the concept contract, the register, the readings, the references, the anchors and what the picture reads over the edition's derived timeline. It SHALL refuse while one stands, and a pass SHALL name what it did not judge.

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
