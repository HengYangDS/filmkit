## ADDED Requirements

### Requirement: An edit binds an edition's reference recording

A `reference` edit, one an edition, SHALL bind an edition's reference from a record stating its SHA-256, transcript, derivation and any treatment, chained from the film's identity recording, and a recording of that digest, each path in or outside the film's root, or refuse. It SHALL write the recording at its place and those keys into the cast; where the digest, transcript or treatment changes, it SHALL release every retake of the cast and name the edition's hearings and term references.

#### Scenario: A voice bound from another film's cast

- **WHEN** an edits file binds the Chinese reference from another film's cast, outside the film's root, and the recording that cast names by its digest
- **THEN** the Chinese recording at its place holds that digest, the cast states that film's digest, transcript, treatment and derivation with every other key it held, it holds no retake, and the report names the record and the recording by path and SHA-256

#### Scenario: The same voice with its chain

- **WHEN** the record states the cast's present digest, transcript and treatment and a derivation that differs
- **THEN** the cast's derivation is written, every retake is kept, and the report names no hearing or term reference

#### Scenario: Another treatment

- **WHEN** the record states the cast's present digest and transcript and another treatment
- **THEN** the cast states the record's treatment, every retake of the cast is released, and the report names each with its seed

#### Scenario: Two bindings of one edition

- **WHEN** an edits file lists two `reference` entries for the Chinese edition
- **THEN** the edit refuses in one line that names the edition, and writes no file

#### Scenario: A recording that is not the record's

- **WHEN** the recording's bytes differ from the record's `reference_sha256`
- **THEN** the edit refuses, naming both digests, and writes no file

#### Scenario: What the new voice replaces

- **WHEN** the binding changes the Chinese voice, the film records the owner's hearing of a Chinese take, and the Chinese edition declares a term reference
- **THEN** the report names the hearing, the term reference and each released retake with its seed

#### Scenario: A dry run

- **WHEN** the same binding runs with `--dry-run`
- **THEN** it reports the same and writes nothing
