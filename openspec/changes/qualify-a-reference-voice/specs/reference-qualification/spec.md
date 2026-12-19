## Purpose

Tell what an edition's own lines say of a candidate reference voice before a film binds it:
its first takes, its fit to the runtime and its pitch, read from one narration of every thought,
and bind only a recording that qualified.

## ADDED Requirements

### Requirement: A candidate reference is qualified on every thought of its edition

`filmkit qualify --edition CODE --record FILE --recording FILE` SHALL narrate every thought of the edition once, at the seeds its cast states and with no retake, from the candidate recording that the record of its voice states, in a copy of the film outside it, with the engine's own narration, selection, fit and judgment. It SHALL write nothing below the film's root but its record.

#### Scenario: A qualification leaves the film as it was

- **WHEN** `filmkit qualify --edition en --record voice.json --recording voice.wav` runs on a film
- **THEN** the film's sources, casts and narration are as they were, and the one file it wrote is its record below `build/evidence/qualification/en/`

#### Scenario: A record the binding would refuse

- **WHEN** the record's `reference_sha256` is not the recording's SHA-256
- **THEN** the command refuses in one line, as the `reference` edit refuses it, and narrates nothing

### Requirement: A reference qualifies where no seed can settle its edition

The qualification SHALL qualify the reference where no first take waits for the owner's ear by a clarity line the film declares and the script's pause policy fits the runtime as `fit` counts it. Its record SHALL name each reason it does not, and SHALL state, beside the verdict, each thought's lines failed and clarity, the count of first takes no line refuses, the speech's and the runtime's seconds and the narration's median pitch with its 10th and 90th percentiles.

#### Scenario: A reference whose takes fail other lines

- **WHEN** two first takes end abruptly, none waits for the ear and the pause policy fits
- **THEN** the reference qualifies, and the record counts the two takes and names the line that refused each

#### Scenario: A reference under the film's clarity line

- **WHEN** one first take reads under a clarity line the film declares for a single thought
- **THEN** the reference does not qualify, the record names that thought as for the ear, and the command exits 1

#### Scenario: A narration longer than its runtime

- **WHEN** the edition's speech does not fit its runtime under the script's pause policy
- **THEN** the reference does not qualify, and the record states the fit's seconds

### Requirement: Only a qualified recording is bound as a reference

The `reference` edit SHALL refuse, in one line, a recording that holds no qualification record of its SHA-256 for the edition, or whose record does not qualify it. It SHALL write the record's summary into the edition's cast as `reference_qualification`: the recording's SHA-256, the engine version, the counts, the clarity, the speech's and the runtime's seconds, the pitch and the record's SHA-256.

#### Scenario: A recording that was never qualified

- **WHEN** an edits file binds a recording for which no qualification was run
- **THEN** the edit refuses in one line naming the recording and the command that qualifies it, and writes nothing

#### Scenario: A qualified recording

- **WHEN** an edits file binds a recording whose qualification qualified it
- **THEN** the cast holds its `reference_sha256` and a `reference_qualification` stating the same SHA-256

### Requirement: The check holds a cast's qualification to its reference

The check's question `references` SHALL refuse a cast whose `reference_qualification` states another SHA-256 than its `reference_sha256`. A passing check SHALL name each edition whose cast holds no `reference_qualification` as not judged.

#### Scenario: A reference replaced by hand

- **WHEN** a cast's `reference_sha256` changes and its `reference_qualification` still states the former recording
- **THEN** `filmkit check` refuses, naming the edition, both SHA-256s and the command that qualifies the recording

#### Scenario: A cast bound before this release

- **WHEN** a cast holds no `reference_qualification` and no question finds anything
- **THEN** the check passes, and its passing line names that edition's reference as not qualified
