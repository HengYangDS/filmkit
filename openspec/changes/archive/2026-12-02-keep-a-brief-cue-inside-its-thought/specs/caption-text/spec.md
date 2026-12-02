## MODIFIED Requirements

### Requirement: An English caption read too fast is joined, held or recorded

An English cue read faster than 25 characters per second SHALL join an adjacent cue of its thought when no sentence ends between them, they stand under 0.25 s apart and the joined line fits 66 characters; otherwise it SHALL hold into the quiet after it until it reads at that rate, never past the next cue's start. A cue still above the rate SHALL be recorded with its rate. Cue words and starts SHALL stay their own; Chinese cues SHALL not be held to a rate.

#### Scenario: A fast cue joins its neighbour

- **WHEN** the cue "The inference is that the vendor" of 32 characters is shown for 1.12 s, and its sentence continues in the next cue 0.05 s later with 30 characters
- **THEN** the two become one cue of 62 characters from the first cue's start to the second's end

#### Scenario: A fast cue at a sentence end

- **WHEN** a cue of 26 characters ends its sentence after 0.9 s and the next cue starts 0.8 s later
- **THEN** it keeps its text and start and ends 1.04 s after it starts

#### Scenario: A cue within the rate

- **WHEN** a cue of 40 characters is shown for 2 s and the next cue starts half a second or more after it
- **THEN** it is unchanged

#### Scenario: A fast cue that can neither join nor hold

- **WHEN** an authored line of 32 characters is shown for 1.12 s, joining it with the next cue of its sentence would make a line of 69 characters, and the next cue starts as it ends
- **THEN** it keeps its text and times, and the edition's caption record lists it at 28.6 characters per second

#### Scenario: A fast cue at a thought's edge

- **WHEN** a segment's first thought ends inside a quotation, its authored line She said "Stop. — carries the dash that opens the second thought, reads at 30.4 characters per second and stands directly before the second thought's line, and the two lines would fit as one
- **THEN** it joins no cue of the second thought, and the edition's caption record lists it at 30.4 characters per second

## ADDED Requirements

### Requirement: No caption cue crosses a thought

Every caption cue SHALL hold the spoken words of one thought. The timing SHALL refuse a segment whose caption line holds spoken words of two thoughts, naming the segment.

#### Scenario: One line across a thought's edge

- **WHEN** a Chinese segment's thoughts are 它停了。 and 团队核对每个值。, and it authors one line that holds both
- **THEN** the timing refuses the segment, naming it

### Requirement: A brief caption cue joins a cue of its thought or holds

A caption cue shown under a second SHALL join an adjacent cue of its own thought when no sentence ends between them, they stand under 0.25 s apart and the joined line fits its language's caption limit, 33 characters in Chinese and 66 in English. Otherwise it SHALL hold into the quiet before the next cue of its segment, across its thought's pause, until it is shown a second, or longer where its language's rate needs it, never past that cue's start; the hold SHALL move no cue's start.

#### Scenario: A brief line inside its thought

- **WHEN** a Chinese thought's line 这是信； is shown 0.8 s directly after its line 不写“基本按时”， and 0.6 s before the next sentence's line
- **THEN** the two lines become one cue, 不写“基本按时”，这是信；, from the first line's start to the second's end

#### Scenario: A brief line that carries the next thought's dash

- **WHEN** a Chinese segment's thoughts are 它停了。 and ——团队核对每个值，再存入档案。, it authors the lines 它停了。——, 团队核对每个值， and 再存入档案。, and the first line is shown 0.7 s and ends 0.1 s before the second starts
- **THEN** its cues hold those three lines, the first from 1.0 to 1.8 s, where the second starts on its first word
