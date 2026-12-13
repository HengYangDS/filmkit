## RENAMED Requirements

- FROM: `### Requirement: The review measures voice clarity by one stated method`
- TO: `### Requirement: Voice clarity is measured by one stated method`

## MODIFIED Requirements

### Requirement: Voice clarity is measured by one stated method

The engine SHALL measure each edition's cepstral peak prominence over its soundtrack by one method, which the sound gate, the narration's judgment and the review's measurement read from `soundtrack/clarity.py`: the median, over the 1024-sample frames every 256 samples of the 16 kHz mono decode whose energy lies within 18 dB of their 95th percentile, of the peak of each Hann-windowed frame's cepstral level over quefrency bins 40 to 266 minus that level's least-squares line at the peak's bin.

#### Scenario: A clear voice and a breathy one

- **WHEN** one segment holds a harmonic voice and the next the same voice under noise
- **THEN** the first measures above 25 dB and the second below 18 dB

#### Scenario: Pauses do not count

- **WHEN** a voice is followed by a silence as long
- **THEN** only the frames of the voice and those that overlap its end are measured

#### Scenario: The stated steps

- **WHEN** a signal is measured both by the engine and step by step as the method states, with a least-squares solver for each frame
- **THEN** the two medians agree within 1e-9 dB over the same frames

### Requirement: A film declares its voice-clarity floors

Each edition MAY declare `clarity_minimum_db` in its table, its floor in dB; the engine SHALL refuse a film in which some editions declare a floor and others do not, and a value outside 0 to 60. The measurement SHALL record each value to 0.01 dB beside its edition's floor and, for the soundtrack and each segment, whether that value stands below it, list the segments below it, and the prompts SHALL state the floors in `{clarity}`.

#### Scenario: A segment below its floor

- **WHEN** the Chinese floor is 18 dB and one Chinese segment measures below it
- **THEN** the measurement marks that segment below its floor and lists it among the segments below the floor

#### Scenario: A malformed floor table

- **WHEN** the Chinese edition declares a floor and the English does not, an edition declares 0 dB, or the declaration states `review.clarity_minimum_db`
- **THEN** the engine refuses the declaration, naming `editions.en.clarity_minimum_db`, the value, or the withdrawn key with the editions' tables

#### Scenario: A film without floors

- **WHEN** no edition declares a floor
- **THEN** the measurement records each value with no floor and no verdict, and the prompts state none declared

### Requirement: A thought is judged only where the film declares a line for it

The measurement SHALL mark whether a thought stands below its edition's floor, and list it among the thoughts below the floor, only where the film declares a line for a single thought, `sound.clarity_thought_margin_db`. Where the film declares none, each thought SHALL record its value with no verdict, as narration and the sound gate then judge none.

#### Scenario: A film without a line for a single thought

- **WHEN** the Chinese floor is 18 dB, the film declares no `sound.clarity_thought_margin_db`, and one Chinese segment and one of its thoughts measure below 18 dB
- **THEN** the measurement marks the segment below its floor, records the thought's value with no verdict, and lists no thought below the floor

#### Scenario: A film with a line for a single thought

- **WHEN** the same film declares `sound.clarity_thought_margin_db = 1.0`
- **THEN** the measurement marks that thought below its floor and lists it among the thoughts below the floor
