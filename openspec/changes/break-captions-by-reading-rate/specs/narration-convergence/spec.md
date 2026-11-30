## MODIFIED Requirements

### Requirement: A take's cues are timed as the sound gate will time them

The line SHALL time a thought's cues by the function that times the edition's cues: on the caption lines its segment authors that fall in the thought, or else on the lines that function chooses from the thought's own words, with the next thought's first line as the edition's timing chooses it; the take's words aligned with the thought's display text, and its pauses inside the thought shaped as the assembly shapes them. A take whose words the timing cannot place SHALL fail the line.

#### Scenario: Authored lines

- **WHEN** a segment authors its caption lines
- **THEN** each thought's cues are timed on the authored lines that fall in it

#### Scenario: Lines the reading rate chooses

- **WHEN** a segment authors no caption lines, a thought's last sentence has the grammar's lines A and B, together over 66 characters, B reads within the rate up to the next thought's first word but not up to the end of the least quiet after the thought, and the next thought's brief first line starts early
- **THEN** the thought's cues hold the lines that the edition's cues of the thought hold

#### Scenario: A next first line the reading rate breaks

- **WHEN** the timing breaks the next thought's first sentence otherwise than the grammar, so that its first line ends that sentence under one choice and not under the other
- **THEN** the thought's last cue is held by the least quiet that the timing's first line gives

#### Scenario: A pause inside a cue above its cap

- **WHEN** a pause with no mark inside a cue is longer than the script's inner pause cap
- **THEN** the cue is timed with that pause at the cap, as the assembly lays it out

#### Scenario: A respelled name

- **WHEN** a thought's spoken text respells a name that its display text writes otherwise
- **THEN** its cues are timed on the take aligned with the display text

#### Scenario: An alignment that misses its text

- **WHEN** the take's alignment with its display text misses a word
- **THEN** the take fails `rate`
