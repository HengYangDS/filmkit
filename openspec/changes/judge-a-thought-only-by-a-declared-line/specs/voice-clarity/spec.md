## MODIFIED Requirements

### Requirement: A film declares its voice-clarity floors

A film MAY declare `review.clarity_minimum_db`, a floor in dB for each edition; the engine SHALL refuse a table that omits an edition, names another or holds a value outside 0 to 60. The measurement SHALL record each value to 0.01 dB beside its edition's floor and, for the soundtrack and each segment, whether that value stands below it, list the segments below it, and the prompts SHALL state the floors in `{clarity}`.

#### Scenario: A segment below its floor

- **WHEN** the Chinese floor is 18 dB and one Chinese segment measures below it
- **THEN** the measurement marks that segment below its floor and lists it among the segments below the floor

#### Scenario: A malformed floor table

- **WHEN** the declaration gives a floor for the Chinese edition only, for an edition the film does not have, or of 0 dB
- **THEN** the engine refuses the declaration, naming `review.clarity_minimum_db`

#### Scenario: A film without floors

- **WHEN** the declaration names no floors
- **THEN** the measurement records each value with no floor and no verdict, and the prompts state none declared

### Requirement: A thought's clarity is its median over sixteen grid phases

The measurement SHALL record each thought's clarity as the median of its medians on the 16 frame grids that start 0, 16 and so on to 240 samples into the soundtrack, each over the frames at or above the soundtrack's threshold whose centres lie from the thought's first word to before its last word's end. It SHALL record beside it the first grid's value and kept frames and the lowest and highest grid, and SHALL mark a thought with fewer than 150 kept frames short.

#### Scenario: The phase median

- **WHEN** a thought is measured step by step on each of the 16 grids
- **THEN** the record holds the median, lowest and highest of those values and the first grid's value and frame count

#### Scenario: A short thought

- **WHEN** a thought of 2 s keeps 125 frames and one of 3 s keeps 188
- **THEN** only the first is marked short and listed among the short thoughts

#### Scenario: Below the floor by its median

- **WHEN** a film declares a line for a single thought and a thought's grids read from 17.88 to 18.72 dB with a median of 18.3 dB against a floor of 18 dB
- **THEN** the thought records 18.3 dB and does not stand below its floor

## ADDED Requirements

### Requirement: A thought is judged only where the film declares a line for it

The measurement SHALL mark whether a thought stands below its edition's floor, and list it among the thoughts below the floor, only where the film declares a line for a single thought, `review.clarity_thought_margin_db`. Where the film declares none, each thought SHALL record its value with no verdict, as narration and the sound gate judge no thought.

#### Scenario: A film without a line for a single thought

- **WHEN** the Chinese floor is 18 dB, the film declares no `review.clarity_thought_margin_db`, and one Chinese segment and one of its thoughts measure below 18 dB
- **THEN** the measurement marks the segment below its floor, records the thought's value with no verdict, and lists no thought below the floor

#### Scenario: A film with a line for a single thought

- **WHEN** the same film declares `review.clarity_thought_margin_db = 1.0`
- **THEN** the measurement marks that thought below its floor and lists it among the thoughts below the floor
