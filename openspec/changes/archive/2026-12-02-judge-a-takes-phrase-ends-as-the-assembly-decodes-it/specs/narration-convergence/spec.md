## ADDED Requirements

### Requirement: A take's phrase ends are judged on the take as the assembly decodes it

The judgment SHALL judge a take's phrase ends on the take decoded as the assembly decodes a recording, by the function the assembly decodes with, on its first channel at the film's rate, and SHALL time the take's cues for the line `rate` on the same decoded samples, decoding each take once. A stop it records SHALL count its samples at the film's rate. The take's other lines SHALL keep their own samples.

#### Scenario: A phrase end that the decode cuts

- **WHEN** a take's phrase end falls in 6.5 ms on the take at 24 kHz and in 5.0 ms on the take decoded at 48 kHz, voiced where the fall begins
- **THEN** the line `phrase` fails and records that phrase end's stop, as the sound gate refuses it

#### Scenario: A phrase end that the decode holds

- **WHEN** a take's phrase end falls in 5.0 ms on the take at 24 kHz and in 8.0 ms on the take decoded at 48 kHz
- **THEN** the line `phrase` passes

#### Scenario: A take whose line `rate` is judged

- **WHEN** an English take is judged and its language declares a reading rate
- **THEN** the take is decoded once, and its phrase ends and its cues are measured on those samples

#### Scenario: A take whose line `rate` is not judged

- **WHEN** a Chinese take is judged and its language declares no reading rate
- **THEN** the take is decoded once for its phrase ends, and the line `rate` is recorded as not judged

#### Scenario: A line that keeps its own samples

- **WHEN** a take is judged
- **THEN** its ending, opening, pauses, terms and length are measured on the take at its own rate, its units on the recognizer's reading of the take and its clarity on the clarity measure's decode of it
