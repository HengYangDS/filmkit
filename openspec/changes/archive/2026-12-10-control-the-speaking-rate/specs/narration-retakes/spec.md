## ADDED Requirements

### Requirement: A retake states the tempo of the reference it was narrated from

A thought's retake narrated from a rate reference SHALL state that reference's tempo beside its seed, as the convergence's choice of such a candidate writes it. Synthesis SHALL narrate that thought from the cast's rate reference of that tempo, its request naming that recording's SHA-256; a retake that states no tempo SHALL narrate from the edition's reference.

#### Scenario: A choice from a rate reference

- **WHEN** a convergence chooses a candidate of 27.14 narrated at seed 4677 from the rate reference at tempo 0.92
- **THEN** the cast's retake of 27.14 holds seed 4677, tempo 0.92 and both texts' SHA-256, and the narration that follows makes 27.14 anew from that reference and reuses every other thought's take

#### Scenario: A retake without a tempo

- **WHEN** a thought's retake states a seed and no tempo
- **THEN** synthesis narrates it from the edition's reference, and its request is the one the release before this one made

### Requirement: A retake whose tempo the cast does not hold is refused

Synthesis SHALL refuse a retake whose tempo names no rate reference the cast holds, naming the edition, the segment and the thought, and SHALL narrate nothing.

#### Scenario: A tempo the cast no longer holds

- **WHEN** 27.14's retake states tempo 0.92 and the cast holds no rate reference at 0.92
- **THEN** synthesis refuses, naming `en`, segment 27 and thought 27.14, and narrates nothing
