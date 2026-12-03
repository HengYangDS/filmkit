## ADDED Requirements

### Requirement: A narration meets every refusal its inputs hold before its first effect

`filmkit narrate` SHALL refuse, before any edition asked writes its record or cast, with each line that each edition's inputs refuse where every run, or its first narration, reads them: the plan's readiness, the convergence's checks, the cast, each segment's recording, the recognizer and the aligner, the voice where the first narration generates a segment, and the count of processes where it narrates. It SHALL exit 1 with those lines and converge no edition while any edition asked is refused.

#### Scenario: A model not supplied

- **WHEN** the recognizer's folder holds no weights and `filmkit narrate --edition zh` runs
- **THEN** it exits 1, naming the recognizer and `filmkit supply models`, and writes no record and no cast

#### Scenario: The voice not supplied, every segment reused

- **WHEN** the voice's folder holds no weights, every segment's recording stands for the cast as it stands, and `filmkit narrate --edition zh` runs
- **THEN** no refusal names the voice, and the narration converges as it does today

#### Scenario: A recording left unresolved

- **WHEN** a segment's recording stands without its receipt and `filmkit narrate --edition zh` runs
- **THEN** it exits 1 naming the segment, writes no record and releases no retake into the cast

#### Scenario: A count that is no count

- **WHEN** `FILMKIT_NARRATION_PROCESSES` names no count, a segment is to be narrated, and `filmkit narrate --edition zh` runs
- **THEN** it exits 1 naming the count, and writes no record and no cast

#### Scenario: Every edition asked first

- **WHEN** an English narration left a request started and `filmkit narrate --edition all` runs
- **THEN** it exits 1 naming that file before the Chinese edition converges, no edition converges, and no model loads

#### Scenario: Weights placed with other bytes

- **WHEN** the voice's weights stand in its folder at the pinned revision with other bytes than the pin
- **THEN** no refusal before the first effect names them, and where a take is generated the narration fails as it loads the voice, exit 2

### Requirement: The plan names each record of hearing that the next selection refuses or whose take the next narration makes anew

For each edition whose narration it judges and calls ready, `filmkit plan` SHALL name, by the selection's own comparison and with no model loaded, as `refused`, each record of hearing that the selection would refuse, of a thought the script no longer holds or of a take that does not stand, and as `made anew`, each other record that settles a line of a thought in a segment that the next narration generates; under `--json`, each under `hearings` with its edition and its state.

#### Scenario: A record in a segment made anew

- **WHEN** the Chinese cast no longer holds the retake of one thought of a segment, a record of hearing settles `units` for the take of another thought of that segment that the receipt holds, and `filmkit plan narrate:zh --json` runs
- **THEN** `hearings` names that record for zh as made anew, saying that the selection refuses it unless the new take has the same audio, and names no record of a thought outside that segment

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
