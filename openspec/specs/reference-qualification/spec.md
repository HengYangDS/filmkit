# reference-qualification Specification

## Purpose

Tell what an edition's own lines say of a candidate reference voice before a film binds it:
whether a first take reads under the film's clarity line, with each take's lines, the seconds of
the speech, the assembly's count and the pitch, read from one narration of every thought, and bind
only a recording that qualified.

## Requirements

### Requirement: A candidate reference is qualified on every thought of its edition

`filmkit qualify --edition CODE --record FILE --recording FILE` SHALL narrate every thought of the edition once, at the seeds its cast states and with no retake, from the candidate recording that the record of its voice states, in a copy of the film outside it, with the engine's own narration, judgment and count. It SHALL write nothing below the film's root but its record.

#### Scenario: A qualification leaves the film as it was

- **WHEN** `filmkit qualify --edition en --record voice.json --recording voice.wav` runs on a film
- **THEN** the film's sources, casts and narration are as they were, and the one file it wrote is its record below `build/evidence/qualification/en/`

#### Scenario: A record the binding would refuse

- **WHEN** the record's `reference_sha256` is not the recording's SHA-256
- **THEN** the command refuses in one line, as the `reference` edit refuses it, and narrates nothing

### Requirement: A reference qualifies where no first take reads under the film's clarity line

The qualification SHALL qualify the reference where no first take reads under a clarity line the film declares for a single thought with no hearing that settles it, whatever the take's other lines say, and SHALL name each such thought where it does not.

#### Scenario: A reference whose takes fail other lines

- **WHEN** two first takes end abruptly and none reads under a clarity line
- **THEN** the reference qualifies, and the record counts the two takes and names the line that refused each

#### Scenario: A reference under the film's clarity line

- **WHEN** one first take reads under a clarity line the film declares for a single thought, whether or not another line refuses it
- **THEN** the reference does not qualify, the record names that thought, and the command exits 1

#### Scenario: A film that declares no clarity floor

- **WHEN** the film declares no clarity floor for the edition
- **THEN** the reference qualifies, and the record states no clarity

### Requirement: The record states the first takes' readings beside its verdict

The record SHALL state each thought's lines failed and clarity, the count of first takes no line refuses, the seconds of the first takes, the assembly's count of the narration as the convergence asks it, and the narration's pitch as the review measures it: the median F0 and the span between its 10th and 90th percentiles in semitones. These readings SHALL decide nothing.

#### Scenario: A count the selection refuses

- **WHEN** the selection refuses the first takes, as for a pause over its limit
- **THEN** the record states the count's refusal and the seconds of the first takes, and the verdict is the clarity's alone

### Requirement: Only a qualified recording is bound as a reference

The `reference` edit SHALL refuse, in one line, a recording that holds no qualification record of its SHA-256 for the edition, or whose record does not qualify it. It SHALL write the record's summary into the edition's cast as `reference_qualification`: the recording's SHA-256, the engine version, the counts, the clarity, the speech's seconds, the runtime the count gave, the pitch and the record's SHA-256.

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
