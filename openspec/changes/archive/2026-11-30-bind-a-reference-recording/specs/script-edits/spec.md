## ADDED Requirements

### Requirement: An edit binds an edition's reference recording

A `reference` edit, one per edition, SHALL bind an edition's reference from a record stating its SHA-256, transcript, derivation and any treatment, chained from the film's identity recording where the film holds one, and a recording of that digest, each path in or outside the film's root, or refuse. It SHALL write the recording at its place and those keys into the cast.

#### Scenario: A voice bound from another film's cast

- **WHEN** an edits file binds the Chinese reference from another film's cast, outside the film's root, and the recording that cast names by its digest
- **THEN** the Chinese recording at its place holds that digest, the cast states that film's digest, transcript, treatment and derivation with every other key it held, it holds no retake, and the report names the record and the recording by path and SHA-256

#### Scenario: A film that holds the identity recording only by a citation

- **WHEN** both casts' derivations cite `assets/audio/narrator-identity.wav`, no file stands there, and the record's chain starts there or the record cites no recording outside the editions' references
- **THEN** the edit refuses in one line that names that place and each cast with what it cites, as `filmkit check` refuses at `references`, and writes no file

#### Scenario: Two bindings of one edition

- **WHEN** an edits file lists two `reference` entries for the Chinese edition
- **THEN** the edit refuses in one line that names the edition, and writes no file

#### Scenario: A recording that is not the record's

- **WHEN** the recording's bytes differ from the record's `reference_sha256`
- **THEN** the edit refuses, naming both digests, and writes no file

### Requirement: A binding that changes the voice releases the cast's retakes

Where a `reference` edit changes the cast's digest, transcript or treatment, it SHALL release every retake of the cast, naming each under `released_retakes` with its seed, null where it states none, and name the edition's hearings and term references; where all three stand, it SHALL write the derivation alone and keep every retake.

#### Scenario: The same voice with its chain

- **WHEN** the record states the cast's present digest, transcript and treatment and a derivation that differs
- **THEN** the cast's derivation is written, every retake is kept, and the report names no hearing or term reference

#### Scenario: Another treatment

- **WHEN** the record states the cast's present digest and transcript and another treatment
- **THEN** the cast states the record's treatment, every retake of the cast is released, and the report's `released_retakes` names each with its seed, null where it states none

#### Scenario: What the new voice replaces

- **WHEN** the binding changes the Chinese voice, the film records the owner's hearing of a Chinese take, and the Chinese edition declares a term reference
- **THEN** the report names the hearing, the term reference and, under `released_retakes`, each released retake with its seed

#### Scenario: A dry run

- **WHEN** the same binding runs with `--dry-run`
- **THEN** it reports the same and writes nothing

### Requirement: An edit refuses a record that cites a recording the film does not hold

A `reference` edit SHALL refuse, in one line that names the record and the path, a record whose derivation cites a recording other than the identity recording and the editions' references, as the loader refuses a cast that cites one, and one that cites the identity recording where the film holds none, since the film would then hold it only by that citation, which `filmkit check` refuses.

#### Scenario: A record that cites another recording

- **WHEN** a step of the record's derivation names `assets/audio/narration-reference.wav` in its prose
- **THEN** the edit refuses in one line that names the record and that path, and writes no file

#### Scenario: A record that cites the identity recording where the film holds none

- **WHEN** the record's chain starts at `assets/audio/narrator-identity.wav` and the film holds none: no file stands there and no cast's derivation cites it
- **THEN** the edit refuses in one line that names the record and that place, and writes no file
