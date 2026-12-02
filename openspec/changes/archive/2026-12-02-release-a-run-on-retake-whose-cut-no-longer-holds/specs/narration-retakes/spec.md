## ADDED Requirements

### Requirement: Synthesis records a run-on take whose cut does not end it as refused

Where a run-on retake's recorded cut lies outside the take that synthesis makes at its seed, or that take does not end naturally before the cut, synthesis SHALL write no take of the thought, SHALL record its request as refused with the cut and the take's length, and the narration SHALL fail naming the thought. A narration that plans a thought whose request stands refused SHALL synthesize it again.

#### Scenario: A cut that the new bytes do not end

- **WHEN** 24.10's run-on retake records its cut at sample 202320 and the take that synthesis makes at its seed does not end naturally there
- **THEN** synthesis writes no take of 24.10, records its request as refused with the cut and the take's length, and the narration fails naming 24.10

#### Scenario: A cut past the take's end

- **WHEN** a run-on retake's cut lies past the end of the take that synthesis makes at its seed
- **THEN** synthesis records the request as refused, as for a cut inside the voice

#### Scenario: A cut that still holds

- **WHEN** 15.5's segment is made anew and its run-on take ends naturally before its cut at 211920
- **THEN** the take is kept up to its cut and its request is recorded as received

#### Scenario: A refused request planned again

- **WHEN** a narration plans a thought whose request stands refused
- **THEN** synthesis narrates the thought again and records its request anew
