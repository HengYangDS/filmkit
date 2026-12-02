## MODIFIED Requirements

### Requirement: What the check needs and what it writes

`filmkit check` SHALL need the pinned source supplied and, for an edition whose language declares `pinyin-readings`, the voice's pinned tokenizer, and no model's weights, browser, dictionary, FFmpeg or build, and SHALL write only its record, verdict and occurrence plans below `build/`, none with `--read-only`.

#### Scenario: What a check writes

- **WHEN** `filmkit check` runs without `--read-only` on a film whose source and voice's tokenizer are supplied
- **THEN** it writes its record, its verdict and its occurrence plans below `build/` and no other file

### Requirement: The supply supplies the parts that a run names

`filmkit supply` SHALL name its parts as its report does, in its order: `source`, `browser`, `dictionary`, `tokenizer`, `fonts` and `models`. It SHALL supply the parts named after the verb alone, in that order, or every part where none is named, and its report SHALL hold the supplied parts' entries alone. A word that names no part SHALL be refused in one line that names the six parts, before any part is supplied.

#### Scenario: Two parts named

- **WHEN** `filmkit supply dictionary source` runs for a film whose source and dictionary are served as pinned
- **THEN** it places the source and then the dictionary, its report holds the entries `source` and `dictionary` alone, and no browser build, tokenizer, whole font or model is installed

#### Scenario: The tokenizer alone

- **WHEN** `filmkit supply tokenizer` runs
- **THEN** it places the voice's `vocab.json`, `merges.txt` and `tokenizer_config.json` in the voice's folder, each holding its pin, its report holds the entry `tokenizer` alone, and no weights are downloaded

#### Scenario: No part named

- **WHEN** `filmkit supply` runs
- **THEN** it supplies the source, the browser build, the dictionary, the voice's tokenizer, the whole fonts and the models in that order, and its report holds the six entries

#### Scenario: A word that names no part

- **WHEN** `filmkit supply source dictionaries` runs
- **THEN** the verb exits 1 in one line that names the six parts, and nothing is supplied
