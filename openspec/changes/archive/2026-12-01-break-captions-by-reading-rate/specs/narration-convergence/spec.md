## MODIFIED Requirements

### Requirement: A take's cues are timed as the sound gate will time them

The line SHALL time a thought's cues by the function that times the edition's cues, on the caption lines its segment authors in the thought or else those that function chooses from the thought's own words, as its segment's display copy sets them, each quote mark in the role the whole segment gives it, the take's words aligned with the thought's display text, and its pauses inside the thought shaped as the assembly shapes them. A take whose words the timing cannot place SHALL fail the line.

#### Scenario: Authored lines

- **WHEN** a segment authors its caption lines
- **THEN** each thought's cues are timed on the authored lines that fall in it

#### Scenario: Lines the reading rate chooses

- **WHEN** a segment authors no caption lines, a thought's last sentence has the grammar's lines A and B, together over 66 characters, B reads within the rate up to the next thought's first word but not up to the end of the least quiet after the thought, and the next thought's brief first line starts early
- **THEN** the thought's cues hold the lines that the edition's cues of the thought hold

#### Scenario: A quotation that closes in the next thought

- **WHEN** a straight quote opens in one thought and closes after a sentence's end in the next, whose last cue, "And so it went on and on and on to the end.", reads at 25.8 characters per second
- **THEN** that cue joins no cue before it, and the take fails `rate`, as the sound gate refuses the cue

#### Scenario: A pause inside a cue above its cap

- **WHEN** a pause with no mark inside a cue is longer than the script's inner pause cap
- **THEN** the cue is timed with that pause at the cap, as the assembly lays it out

#### Scenario: A respelled name

- **WHEN** a thought's spoken text respells a name that its display text writes otherwise
- **THEN** its cues are timed on the take aligned with the display text

#### Scenario: An alignment that misses its text

- **WHEN** the take's alignment with its display text misses a word
- **THEN** the take fails `rate`

### Requirement: A thought's last cue is held only by the least quiet after it

The line SHALL hold a thought's last cue past its last word only by the layout's least quiet: at a join, its least designed pause less two join margins of 0.065 s, less the declared lead where the next thought's first caption line, as the timing or, for a take alone, the phrasing chooses it, ends a sentence or at a semicolon, never under zero; at a segment's end, the tail guard or the recording's end if sooner, plus 0.4 of the next segment kind's least gap, or the closing pause after the last.

#### Scenario: A join inside a segment

- **WHEN** a thought's last cue of 49 characters runs 1.76 s from its first word to the end of its last, the thought range begins at 0.36 s, the declared lead is 0.1 s and the next thought's first caption line ends at no sentence's end or semicolon
- **THEN** the cue is held 0.23 s and reads at 24.6 characters per second, and the take passes `rate`

#### Scenario: A next line that ends a sentence

- **WHEN** a thought's last cue of 49 characters runs 1.76 s from its first word to the end of its last, the thought range begins at 0.36 s, the declared lead is 0.1 s and the next thought's first caption line ends a sentence
- **THEN** the cue is held 0.13 s and reads at 25.9 characters per second, and the take fails `rate`

#### Scenario: A thought that ends its segment

- **WHEN** a segment's last thought's recording runs 0.40 s past its last word, the tail guard is 0.30 s and a paragraph gap follows, whose range begins at 0.9 s
- **THEN** its last cue is held 0.66 s past its last word, whatever the clip's end waits for the voice

#### Scenario: A recording that ends within the guard

- **WHEN** a segment's last thought's recording runs 0.20 s past its last word, the tail guard is 0.30 s and a paragraph gap follows, whose range begins at 0.9 s
- **THEN** its last cue is held 0.56 s past its last word

#### Scenario: A next first line the reading rate breaks

- **WHEN** the segment's words are aligned, and the timing breaks the next thought's first sentence otherwise than the grammar, so that its first line ends at a semicolon or a sentence's end under one choice and not under the other
- **THEN** the thought's last cue is held by the least quiet that the timing's first line gives
