## ADDED Requirements

### Requirement: A narration keeps a heard take whose own request stands

When a narration makes a segment anew, a thought whose take a record of the owner's hearing names SHALL keep that take's bytes where its own request equals the take's but for the segment's fingerprint and the pronunciation part's digest, and the take's recording stands with the record's audio SHA-256. The narration SHALL reuse it and make the segment's other thoughts, and its dry run SHALL name each thought it keeps. A thought whose own request changed SHALL be made anew.

#### Scenario: Another thought of the segment retaken

- **WHEN** records of hearing settle `units` for the takes of a segment's second and third thoughts, the cast releases the retake of its first thought, and the narration makes the segment anew
- **THEN** the second and third thoughts keep their recordings' bytes at their new names, each receipt stating the new request and the former fingerprint, the selection settles `units` for each by its record, and no record of the segment is refused

#### Scenario: The thought's own request changed

- **WHEN** a record of hearing settles `clarity` for a thought's take and the cast's reference recording changes
- **THEN** the thought is made anew, and the selection refuses its record as naming another take than the selected one

#### Scenario: A recording that is not the heard audio

- **WHEN** a record names a take of a thought whose own request stands, and the recording at that receipt's path hashes to another SHA-256
- **THEN** the thought is made anew

#### Scenario: A record of the readings heard

- **WHEN** a record names `readings` for a heard take whose segment the narration makes anew, and the thought's own request stands
- **THEN** the thought keeps its take's bytes, and the record stands or lapses as it would on that take left standing

#### Scenario: The dry run

- **WHEN** the narration's dry run plans a segment anew with records of hearing of two of its thoughts whose own requests stand
- **THEN** it names the segment to be generated, keeping those two thoughts

### Requirement: The plan names each record of hearing whose take the next narration keeps

For each edition whose narration it judges and calls ready, `filmkit plan` SHALL name as `kept` each record of hearing that settles a line of a thought in a segment that the next narration generates and whose take the narration keeps for that thought, as a narration keeps a heard take whose own request stands; under `--json`, each under `hearings` with its edition and its state.

#### Scenario: A record whose take the narration keeps

- **WHEN** the Chinese cast no longer holds the retake of one thought of a segment, a record of hearing settles `units` for the take of another thought of that segment that the receipt holds, that thought's own request is unchanged, and `filmkit plan narrate:zh --json` runs
- **THEN** `hearings` names that record for zh as kept

## MODIFIED Requirements

### Requirement: The plan names each record of hearing that the next selection refuses or whose take the next narration makes anew

For each edition whose narration it judges and calls ready, `filmkit plan` SHALL name, by the selection's own comparison and with no model loaded, as `refused`, each record of hearing that the selection would refuse, of a thought the script no longer holds or of a take that does not stand, and as `made anew`, each other record not named `kept` that settles a line of a thought in a segment that the next narration generates; under `--json`, each under `hearings` with its edition and its state.

#### Scenario: A record in a segment made anew

- **WHEN** the Chinese cast no longer holds the retake of a thought whose take a record of hearing settles for `units`, and `filmkit plan narrate:zh --json` runs
- **THEN** `hearings` names that record for zh as made anew, saying that the selection refuses it unless the new take has the same audio, and names no record of a thought outside that thought's segment

#### Scenario: After the narration

- **WHEN** the narration has made a thought's take anew with other audio, and a record of hearing that settles `units` still names the earlier take
- **THEN** the plan names the record for zh as refused, with the line the selection refuses it with

#### Scenario: A record of a thought the script does not hold

- **WHEN** a record of hearing names a thought that the Chinese script no longer holds, in a segment that the script no longer holds or in one that the next narration generates
- **THEN** the plan names it for zh as refused, with the line the selection refuses it with

#### Scenario: A record of a term reference alone

- **WHEN** a record names `reference` alone, for a take that is not the selected take of a thought the script holds
- **THEN** the plan does not name it, since it refuses nothing

#### Scenario: A fresh narration

- **WHEN** the Chinese narration is fresh and each record of hearing names its thought's selected take
- **THEN** `hearings` names no record of zh
