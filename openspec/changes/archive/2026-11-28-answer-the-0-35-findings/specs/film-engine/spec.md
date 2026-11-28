## MODIFIED Requirements

### Requirement: One command checks a film's sources at once

`filmkit check` SHALL report at once every problem of the declaration as the loader reads it and, for every edition, every finding of the concept contract, the register, the readings, the anchors and what the picture reads over the edition's derived timeline. It SHALL refuse while one stands, and a pass SHALL name what it did not judge. It SHALL need no model, browser, dictionary, FFmpeg or build, and write only its record, verdict and occurrence plans below `build/`, none with `--read-only`.

#### Scenario: Every finding at once

- **WHEN** the declaration names a missing cover and a thought holds 你们
- **THEN** one run names both and exits 1

#### Scenario: A picture that does not load

- **WHEN** an edition's composition throws as it loads and no question finds anything
- **THEN** the check reports that edition's picture reads as not judged and refuses nothing for them, exits 0, and its passing line names that edition's picture reads with the error

#### Scenario: Where no model is supplied

- **WHEN** `filmkit check --read-only` runs where no speech model, browser or dictionary is supplied and no FFmpeg is installed
- **THEN** it runs to its verdict and writes no file

#### Scenario: A pass that judged everything

- **WHEN** every question judges and none finds anything
- **THEN** the passing line says that no question of the film's sources found anything

### Requirement: The loader refuses every withdrawn key wherever a source stands

As it loads the declaration, the engine SHALL read each edition's script, cast and pronunciation where the declaration still names them, else at their derived places, and SHALL refuse each key, renamed key or withdrawn form that its one table of withdrawn keys names there, in one refusal with the declaration's other problems, each in a line saying what to write instead; a renamed key is judged under its new name where that is not declared too. No later step SHALL refuse what the loader refuses.

#### Scenario: A withdrawn key in a script not yet moved

- **WHEN** the declaration still names `content` as the Chinese edition's folder and `content/film-script.json` declares `duration`
- **THEN** the refusal names `content/film-script.json` and `duration` with what to do instead, beside `editions.zh.sources`

#### Scenario: A withdrawn form

- **WHEN** `[picture.wrapping]` declares `lead_words` as a list
- **THEN** the loader refuses it, naming `picture.wrapping` and `lead_words` as a list, and says to key the words by the code of the language they lead in; the same key keyed by code loads
