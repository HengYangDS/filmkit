## ADDED Requirements

### Requirement: The check holds each edition's folder to its declared places

`filmkit check` SHALL ask the question `edition-folder`: each entry in an edition's folder
`content/<code>/` that is none of `film-script.json`, `voice-reference.json`,
`pronunciation.json`, `readings.json` and `picture.json` SHALL be a finding naming the edition and
the entry's path below the film's root. A place that is missing SHALL NOT be reported here; the
declaration's question names it.

#### Scenario: A copy left in an edition's folder

- **WHEN** `content/en/player.html` stands beside the English edition's places
- **THEN** `filmkit check` exits 1 with a finding of `edition-folder` naming `en` and
  `content/en/player.html`

#### Scenario: A folder of its declared places

- **WHEN** each edition's folder holds only its places and nothing else
- **THEN** `edition-folder` reports no finding

### Requirement: The check holds the release's picture modules to the ones the composition reaches

Where a film's `[release] sources` is not empty, `filmkit check` SHALL ask the question
`picture-modules`: the `picture/film/**/*.js` modules `[release] sources` lists SHALL be exactly
the modules reachable from `picture/film/playback.js` through relative imports; each difference
and each relative import of a reached module that names no module under `picture/film/` SHALL be
a finding. A film whose `[release] sources` is empty SHALL report no finding.

#### Scenario: A module reached but not listed

- **WHEN** a module under `picture/film/` imports `./part.js` and `[release] sources` does not
  list it
- **THEN** `filmkit check` exits 1 with a finding of `picture-modules` naming that module

#### Scenario: A listed module no import reaches

- **WHEN** `[release] sources` lists a `picture/film/` module that no import from the entry
  reaches
- **THEN** `filmkit check` exits 1 with a finding of `picture-modules` naming it

#### Scenario: The sample film

- **WHEN** `filmkit check` runs on the sample film, whose `[release] sources` is empty
- **THEN** `picture-modules` reports no finding

### Requirement: The check reads each edition's summary in the edition's language

`filmkit check` SHALL ask the question `summary-language`: an edition whose summary holds a script
its language neither writes nor reads in another language SHALL be a finding naming the edition
and the script, an edition whose summary holds no character of a script its language writes SHALL
be a finding naming the edition, and one whose summary is written in another language its
language reads a script in SHALL be a finding naming the edition and that language.

#### Scenario: A summary in another script

- **WHEN** the Chinese edition's summary is written in English letters only
- **THEN** `filmkit check` exits 1 with a finding of `summary-language` naming `zh` and `en`

#### Scenario: A summary of no script

- **WHEN** an edition's summary holds only digits
- **THEN** `summary-language` names the edition

#### Scenario: A summary holding a script its language does not read

- **WHEN** the English edition's summary holds a Chinese character
- **THEN** `filmkit check` exits 1 with a finding of `summary-language` naming `en` and `han`
