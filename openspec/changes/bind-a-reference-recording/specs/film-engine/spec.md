## ADDED Requirements

### Requirement: The check binds each reference recording to its cast and to the identity recording

`filmkit check` SHALL refuse an edition's reference recording whose SHA-256 differs from its cast's. Where the film holds the identity recording, it SHALL refuse a cast whose derivation does not state the identity's SHA-256 and a chain of steps to the reference, as the requirement on a cast's chain states it. The source check SHALL bind each reference, the identity recording and each cast's digest, transcript and treatment, so that a change of any holds the narration until the check passes.

#### Scenario: A reference with other bytes

- **WHEN** the Chinese reference recording differs by one byte from the digest its cast states
- **THEN** `filmkit check` refuses at `references`, naming the edition, the recording and both digests, before any narration is asked

#### Scenario: A chain that ends at another recording

- **WHEN** the film holds the identity recording and the Chinese cast's last step states a `made_sha256` other than its `reference_sha256`
- **THEN** the check refuses, naming the cast, the step and both digests

#### Scenario: A transcript that its request did not say

- **WHEN** the last step states its request and its `text` differs from the cast's `reference_text`
- **THEN** the check refuses, naming the cast and the step

#### Scenario: A film without the identity recording

- **WHEN** the sample, which holds no identity recording, is checked
- **THEN** each reference's digest is compared with its cast's, and no chain is read

#### Scenario: A new voice holds the narration

- **WHEN** an edition's reference recording and its cast's digest change together
- **THEN** the plan calls the source check stale and the edition's narration not ready until `filmkit check` passes

### Requirement: One reading says whether the film holds the identity recording

Whether a film holds the identity recording SHALL have one reading, the loader's: a file at `assets/audio/narrator-identity.wav`, or a recording outside the editions' references that a cast's derivation cites (the requirement "The loader names a cast's derivation that cites the identity recording elsewhere"). The check, the edit and the source check SHALL ask it; where the film holds it only by such a citation, the check and the edit SHALL refuse, naming that place and each such citation.

#### Scenario: An identity recording held only by a citation

- **WHEN** the Chinese cast's derivation cites `assets/audio/narrator-identity.wav` and no file stands there
- **THEN** the check refuses at `references`, naming that place as the one to put the identity recording, and the Chinese cast with what it cites

#### Scenario: An edition whose cast cites nothing

- **WHEN** the English cast's derivation cites `assets/audio/narrator-identity.wav`, the Chinese cast's cites no recording, and no file stands there
- **THEN** the check refuses the Chinese edition at `references`, naming that place and the English cast with what it cites

### Requirement: A cast's derivation chains from the identity recording to its reference

Where the film holds the identity recording, a cast's derivation SHALL state the recording's `path` and `sha256` under `identity_root`, and one or more `steps` in order, each with its request (`mode`, `text`, `seed`) or `recorded`, and possibly `made_sha256`; the last SHALL state the cast's `reference_sha256` as `made_sha256`, its `reference_text` as `text` where it states a request, and its `reference_treatment`, or neither does. Of the rest, `references` reads only the recordings it cites.

#### Scenario: The chain's form

- **WHEN** the Chinese derivation's `identity_root` states the identity recording's `path` and `sha256`, its first step states `mode`, `text` and `seed` with its other settings, and its last step `recorded`, where its recording was approved, and `made_sha256`, the reference's digest
- **THEN** the chain stands, and `references` reads no other key

#### Scenario: A step without its making

- **WHEN** a step states neither a request nor `recorded`
- **THEN** the check refuses, naming the cast and the step

#### Scenario: A last step without its digest

- **WHEN** the last step states its request or `recorded` and no `made_sha256`, its prose naming the reference's digest
- **THEN** the check refuses, naming the cast, the step and `made_sha256`

### Requirement: A bound reference's treatment is its record's

Where the film holds the identity recording, `filmkit check` SHALL refuse a cast whose `reference_treatment` differs from the one its derivation's last step states, the two stating a treatment together or not at all, so that a shared voice makes the same requests in every film that binds it.

#### Scenario: A treatment that is not its record's

- **WHEN** the film holds the identity recording and the Chinese cast states a `reference_treatment` that its derivation's last step does not state
- **THEN** the check refuses at `references`, naming the cast and both treatments

#### Scenario: No treatment

- **WHEN** neither the Chinese cast nor its derivation's last step states a treatment
- **THEN** the check finds nothing of the treatment, and every take's request carries none

## MODIFIED Requirements

### Requirement: A cast states none of the engine's pins and keeps its reference's history in its derivation

An edition's cast SHALL NOT declare `model`, `revision` or `reference_mode`, which restate the engine's pins, nor `scope`, whose history belongs in the cast's `derivation`; the engine SHALL refuse each at load in one line that names the cast and the key and says what to do instead. Beside its chain, the derivation is history for a person; the loader still reads each recording it cites (the requirement "The loader names a cast's derivation that cites the identity recording elsewhere").

#### Scenario: A cast that states the engine's pins

- **WHEN** the Chinese cast declares `model`, `revision` or `reference_mode`
- **THEN** the engine refuses at load, naming the cast and each key, and every request takes the engine's pinned model, revision and mode

#### Scenario: A cast that records its reference's history in scope

- **WHEN** the English cast declares `scope` with the history of its reference recording
- **THEN** the engine refuses at load in one line that names the cast and `scope` and says to move its text into the cast's `derivation` as `derivation.scope`

### Requirement: One command checks a film's sources at once

`filmkit check` SHALL report at once every problem of the declaration as the loader reads it, every finding of the pinned source as the supply placed it, and, for every edition, every finding of the concept contract, the register, the readings, the references, the anchors and what the picture reads over the edition's derived timeline. It SHALL refuse while one stands, and a pass SHALL name what it did not judge.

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

### Requirement: No copy of a script's narration is kept beside it

The engine SHALL neither write nor read a narration text kept beside an edition's script; every step that needs the narration SHALL read it from the script. A film that still keeps `content/<code>/narration.md` SHALL be refused at load and told to remove it.

#### Scenario: A script edited

- **WHEN** `filmkit edit` applies an edit to the Chinese script
- **THEN** it writes the Chinese sources that the edit changes, among the script, the cast, the readings, the declaration and the reference recording, and no narration text beside the script

#### Scenario: A narration verified

- **WHEN** the verifier binds an edition's narration
- **THEN** it reads the script's texts and compares no file of narration text with them
