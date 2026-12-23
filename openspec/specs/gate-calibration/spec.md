# gate-calibration Specification

## Purpose

Hold a film's sound gate to what reviewers and the owner heard: keep the thoughts in which a fault was
named, and refuse a gate that no longer makes each named finding there or makes one that nobody named.

## Requirements

### Requirement: A film may keep recordings its sound gate is held to

A film MAY keep calibration recordings in `assets/audio/calibration/`. Each SHALL be a WAV file of one
thought cut from a delivered soundtrack and a JSON record of the same name, which states the
recording's SHA-256, the thought's timeline on the recording, the soundtrack's program gain, the
SHA-256 of the soundtrack it was cut from, who named the finding, and for each of the lines `onset`,
`ending` and `phrase` the complete set of places the line refuses there.

#### Scenario: A recording without its record

- **WHEN** the folder holds a WAV file with no JSON record of its name, or a record with no WAV file
- **THEN** `filmkit check` refuses at `calibration` and names the file that stands alone

#### Scenario: A record or a recording that cannot be judged

- **WHEN** a record lacks a field, holds a number that is not finite or a word beyond its recording, or
  its WAV file holds no sound
- **THEN** `filmkit check` refuses at `calibration` naming that file, and reports every other question's
  findings beside it

#### Scenario: A recording that changed

- **WHEN** a recording's SHA-256 is not the one its record states
- **THEN** `filmkit check` refuses at `calibration`, naming the recording and both digests

### Requirement: The check holds the sound gate to the kept recordings

`filmkit check` SHALL judge each kept recording by the functions `check-sound` judges a soundtrack by,
and SHALL refuse at `calibration` each place that a line refuses and the record does not state, and
each place the record states and the line does not refuse, naming the recording, the line and the
place. It SHALL load no speech model for it.

#### Scenario: A gate that no longer catches a named finding

- **WHEN** a record states that `onset` refuses 02.5 at 同 and the gate finds that sentence on time
- **THEN** the check refuses, naming the recording, `onset`, 02.5 and 同 as named and not caught

#### Scenario: A gate that refuses a sound place

- **WHEN** a record states no place for `phrase` and the gate refuses one there
- **THEN** the check refuses, naming the recording, `phrase` and the place as refused and not named

#### Scenario: Every recording agrees

- **WHEN** each line refuses exactly the places the records state
- **THEN** the question finds nothing, and the verdict states for each line the places named and caught

#### Scenario: A film that keeps none

- **WHEN** the film holds no calibration recording
- **THEN** the check finds nothing and names `calibration` among what it did not judge

### Requirement: A recording is kept only where its cut is judged as the whole

`python -m filmkit.soundtrack.calibration` SHALL cut a named thought from an edition's soundtrack with
its record. The caller SHALL state who named the finding, and each word it names with its line. The
command SHALL write neither file where a line refuses a place in the thought that the caller does not
name, where it passes a named one, or where it refuses other places on the cut than it refuses in that
thought on the whole soundtrack. It SHALL replace no recording or record that stands.

#### Scenario: A cut that agrees

- **WHEN** the caller names the onset at 同 in thought 02.5, and the gate refuses that one place in
  the thought, on the edition's soundtrack and on the cut
- **THEN** the command writes the recording and its record, whose `onset` states that place

#### Scenario: A finding the gate does not make

- **WHEN** the caller names a word that the line passes on the soundtrack
- **THEN** the command writes nothing and names the line and the word

#### Scenario: A thought kept already

- **WHEN** the folder holds a recording or a record of that edition and thought
- **THEN** the command writes nothing and names the file that stands

#### Scenario: An edition that is not assembled

- **WHEN** the edition's soundtrack, timeline or assembly record is missing
- **THEN** the command writes nothing and names the missing file and the command that builds it

#### Scenario: A cut that is judged otherwise

- **WHEN** a line refuses a place on the cut that it does not refuse on the whole soundtrack
- **THEN** the command writes nothing and names the line and the place
