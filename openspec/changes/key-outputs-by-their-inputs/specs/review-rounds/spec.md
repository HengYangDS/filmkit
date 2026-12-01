## ADDED Requirements

### Requirement: A round lays out the members it reads

A round's preparation SHALL lay the delivered set out by clone in the round's folder of films, `build/artifacts/review/round-<n>/`, read the players back there, name each film there with its SHA-256 in `{media}`, and write beside its prompts the list of each place `{outputs}` names with its SHA-256. Recording a review SHALL compare the reviewed films with the current ones by name and SHA-256. Each preparation SHALL remove the laid-out folder of every round that holds each edition's review.

#### Scenario: A round's films after a rebuild

- **WHEN** round 19 is prepared, a chapter title is then edited, and the film is built again
- **THEN** the films that round 19's prompts name stand in its folder with the digests the prompts state

#### Scenario: A reviewed round's folder

- **WHEN** round 20 is prepared after round 19 holds each edition's review
- **THEN** round 19's laid-out folder is removed, and round 20's holds its members

#### Scenario: A review of films rebuilt since

- **WHEN** a round's reviews name films whose SHA-256 the current films no longer hold, and the reviews are recorded
- **THEN** recording refuses, naming the edition

#### Scenario: The places a round names

- **WHEN** a round is prepared on the sample built whole
- **THEN** beside its prompts stands the list of each place `{outputs}` named with its SHA-256, and each listed file holds those bytes

### Requirement: A prompt names the outputs it cites by a field

A round's preparation SHALL fill `{outputs}` with each output that the standing records of every edition's nodes state below `build/evidence`, the stores aside, and each output of every edition's `assemble` below `build/artifacts`, by its name and place, the prompt's own edition first.

#### Scenario: The assembly's outputs

- **WHEN** a round is prepared on the sample built whole
- **THEN** each prompt's `{outputs}` names each edition's `timeline.json` and `audio-assembly.json` in the key folders of its `assemble`, and every place it names stands

#### Scenario: No film and no picture

- **WHEN** a round is prepared on the sample built whole
- **THEN** no place that `{outputs}` names is a film or a picture, and `{media}` names each film in the round's folder

## MODIFIED Requirements

### Requirement: A round is prepared again only as a preparation

A second preparation of a round SHALL replace every file of the first when the round holds nothing else, SHALL read what it was given before it removes anything, and SHALL write it back before it derives anything. `prepare` SHALL refuse, by name and without changing a file, a round that holds any entry it does not write, and a round whose prompts name films other than the current ones by name and SHA-256, naming the next round's number.

#### Scenario: A corrected changes note

- **WHEN** a round was prepared, its changes note is corrected, the films stand as they were, and the round is prepared again
- **THEN** the prompts state the corrected note and no file of the first preparation remains

#### Scenario: A preparation run again without its note

- **WHEN** a round was prepared with a changes note and is prepared again without one
- **THEN** the round holds no changes note and the prompts state none

#### Scenario: A note read from the round itself

- **WHEN** the round's own copy of the changes note is corrected and named as the note of a second preparation
- **THEN** the prompts state the corrected note and the round holds it

#### Scenario: A second preparation that stops while it derives

- **WHEN** the round's own copies of the changes note and the dispositions are corrected and named as the sources of a second preparation, and the measurement refuses
- **THEN** the round holds both files with the bytes that were read, and no prompt

#### Scenario: A folder that bears a prepared file's name

- **WHEN** round 19 holds a folder named `prompt-zh.md` and is prepared again
- **THEN** the command refuses, names the entry, and every file of the round holds the bytes it held

#### Scenario: An image the readback does not list

- **WHEN** round 19 holds an image beside a readback that does not list it among its screenshots, and is prepared again
- **THEN** the command refuses, names the image, and every file of the round holds the bytes it held

#### Scenario: A listed file that holds other bytes

- **WHEN** round 19's readback lists as a screenshot a file of the round whose SHA-256 is not the listed one, an image changed since or a review listed by hand, and the round is prepared again
- **THEN** the command refuses, names the file, and every file of the round holds the bytes it held

#### Scenario: A listed folder

- **WHEN** round 19's readback lists as a screenshot a folder of the round, and the round is prepared again
- **THEN** the command refuses, names the folder, and removes nothing

#### Scenario: A reviewed round

- **WHEN** round 19 holds `review-zh.json` and is prepared again
- **THEN** the command refuses, names the review, and every file of the round holds the bytes it held

#### Scenario: A round whose films were set aside

- **WHEN** the films of round 19 were rebuilt, set aside or not, and round 19 is prepared again
- **THEN** the command refuses and names round 20

### Requirement: A round is prepared only on records that verify

A round's preparation SHALL run `filmkit verify` before it writes anything, and SHALL refuse with each of its lines when it refuses. A node that is stale, behind or without a record SHALL refuse it too.

#### Scenario: A package changed by no declared writer

- **WHEN** an edition's 1080p captioned film is changed after its `package-film` record by a command that is no node, and a round is prepared
- **THEN** the preparation refuses, naming that film and the node, and writes no prompt

#### Scenario: A round after a repair

- **WHEN** a round is prepared after `repair-pictures` rendered a picture again and `package-film` ran on it
- **THEN** the preparation writes the prompts

### Requirement: Each prompt names its edition's files and every other edition by fields

A round's preparation SHALL fill `{editions}` with every edition's script, timeline and laid-out folder of delivered files, the prompt's own edition first and the others in the declared order; `{others}` with the other editions by name and code, or with the statement that there is none; and each policy and clarity field with every edition's value in the declared order. It SHALL fill `{other}` and `{other_language}` no longer.

#### Scenario: The Chinese prompt of a film of two editions

- **WHEN** a round is prepared for a film that declares Chinese, then English
- **THEN** the Chinese prompt's `{others}` reads "the English (en) edition", and its `{editions}` names the Chinese script and timeline first and the English ones after them

#### Scenario: A film of three editions

- **WHEN** the film declares Chinese, English and a third edition `xb`, in that order
- **THEN** the English prompt's `{others}` names the Chinese and the `xb` editions, in that order

#### Scenario: A film of one edition

- **WHEN** the film declares one edition
- **THEN** its prompt's `{others}` states that the film has no other edition

#### Scenario: A template of the former fields

- **WHEN** the template cites `{other}` or `{other_language}`
- **THEN** the engine refuses at load, before the preparation writes anything, and names `{others}`

## REMOVED Requirements

### Requirement: An unreviewed build is set aside by its consumer's copies

**Reason**: a round reads its films from its own laid-out folder, and a build keeps what an open round names, so no rebuild moves them (design decisions 6, 9 and 10).

**Migration**: a film stops running `filmkit review set-aside`; the folders of earlier set-asides below `build/artifacts/film/superseded/` are no node's outputs, and no build reads or removes them.

### Requirement: A set-aside moves the editions and pictures it names

**Reason**: a round reads its films from its own laid-out folder, and a build keeps what an open round names, so no rebuild moves them (design decisions 6, 9 and 10).

**Migration**: a film stops running `filmkit review set-aside`; the folders of earlier set-asides below `build/artifacts/film/superseded/` are no node's outputs, and no build reads or removes them.

### Requirement: A bound build is set aside before it is rebuilt

**Reason**: a round reads its films from its own laid-out folder, and a build keeps what an open round names, so no rebuild moves them (design decisions 6, 9 and 10).

**Migration**: a film stops running `filmkit review set-aside`; the folders of earlier set-asides below `build/artifacts/film/superseded/` are no node's outputs, and no build reads or removes them.

### Requirement: A set-aside moves the films its build made

**Reason**: a round reads its films from its own laid-out folder, and a build keeps what an open round names, so no rebuild moves them (design decisions 6, 9 and 10).

**Migration**: a film stops running `filmkit review set-aside`; the folders of earlier set-asides below `build/artifacts/film/superseded/` are no node's outputs, and no build reads or removes them.

### Requirement: A set-aside moves a film's still scan record with the film

**Reason**: a round reads its films from its own laid-out folder, and a build keeps what an open round names, so no rebuild moves them (design decisions 6, 9 and 10).

**Migration**: a film stops running `filmkit review set-aside`; the folders of earlier set-asides below `build/artifacts/film/superseded/` are no node's outputs, and no build reads or removes them.
