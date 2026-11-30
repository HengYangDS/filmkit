## ADDED Requirements

### Requirement: A take is held to its language's reading rate

For an edition whose language declares a reading rate, the judgment SHALL refuse a take by the line `rate` when a caption cue of its thought reads above that rate, naming the cue and its rate, unless the film declares the cue's shown text for the edition in `[[captions.rate_exceptions]]`. Where the language declares no rate, or the edition's script declares no caption timing or no pause contract, the line SHALL be recorded as not judged. No record of the owner's hearing SHALL settle the line.

#### Scenario: A cue read too fast

- **WHEN** a take's cue "There is a market-data pipeline", 31 characters, starts on its first word and the next cue starts 1.20 s later
- **THEN** the take fails `rate`, and its verdict names the cue at 25.8 characters per second

#### Scenario: A declared cue

- **WHEN** the film declares that cue's text for the English edition with a reason
- **THEN** the line passes, and its record names the cue as declared

#### Scenario: A language without a rate

- **WHEN** a Chinese take is judged
- **THEN** its `rate` line is recorded as not judged, since the language declares no reading rate

#### Scenario: A script without caption timing or a pause contract

- **WHEN** an English take is judged and its edition's script declares no `caption_timing`, or no `voice_performance`
- **THEN** its `rate` line is recorded as not judged, since the script declares no caption timing or no pause contract

#### Scenario: A heard take with a fast cue

- **WHEN** the owner's hearing of a take settles `units` and `clarity` and one of its cues reads at 25.8 characters per second
- **THEN** the take is refused by `rate`

#### Scenario: No take reads in time

- **WHEN** every candidate of a thought, the run-on takes among them, reads a cue above the rate
- **THEN** the thought is named not narratable as written, each candidate listed with its failing `rate`, and no exception is written

### Requirement: A take's cues are timed as the sound gate will time them

The line SHALL time a thought's cues by the function that times the edition's cues, on the edition's caption lines that fall in the thought as its segment's display copy sets them, each quote mark in the role that the whole segment gives it, the take's words aligned with the thought's display text, and its pauses inside the thought shaped as the assembly shapes them. A take whose words the timing cannot place SHALL fail the line.

#### Scenario: Authored lines

- **WHEN** a segment authors its caption lines
- **THEN** each thought's cues are timed on the authored lines that fall in it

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

The line SHALL hold a thought's last cue past its last word only by the least quiet the layout gives there: inside a segment, the join's least designed pause less two join margins of 0.065 s, less the declared lead where the next thought's first caption line ends a sentence or at a semicolon, never under zero; at a segment's end, the least clip end, the tail guard or the recording's end if sooner, plus 0.4 of the least gap of the next segment's kind, or the closing pause after the last segment.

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

### Requirement: A thought's last cue is counted from its first word

Where the timing starts a thought's last cue before its first word on the thought's own timeline, the line SHALL count that cue from its first word, and SHALL keep the cue before it ending where that early start ended it.

#### Scenario: A last cue that the bound makes brief

- **WHEN** a thought's last cue "And the last of it said.", 24 characters, runs from its first word at 1.00 s to the end of its last at 1.80 s, the thought range begins at 0.36 s, the declared lead is 0.1 s, the tail is 0.25 s and the next thought's first caption line ends a sentence
- **THEN** the cue is counted from 1.00 s to 1.93 s and reads at 25.8 characters per second, as the sound gate times it, and the take fails `rate`

### Requirement: A segment's cues are timed as the line times a take's

The gate `gate-rate` SHALL time each thought's cues on its segment's recording, decoded and shaped as the assembly does it, by the line `rate`'s function and bound, and SHALL shorten a thought's first cue by the quiet the design may remove before it, reading each join on the thoughts as the assembly levels them, and a segment's recording past its last word before a join's design moves that word, so that the sound gate refuses no cue of an edition the judgment accepts but a declared one.

#### Scenario: A first word inside the join's quiet

- **WHEN** a thought's first word is aligned before the middle of a heard quiet of 0.10 s at its join, and the design may remove that quiet
- **THEN** the thought's first cue is timed 0.10 s shorter

#### Scenario: A join that the levelling makes quiet

- **WHEN** a thought 6 dB louder than the next is levelled 2.27 dB down, so that the noise before the gain's change falls under the quiet's peak and the join's native quiet grows from 0.235 s to 0.405 s, past the thought range's 0.3 s, and the next thought's first word is aligned before the middle of the join's heard quiet of 0.10 s
- **THEN** the next thought's first cue is timed 0.10 s shorter

#### Scenario: A segment's last cue after a shortened join

- **WHEN** a segment's recording ends 0.15 s after its last word, the tail guard is 0.30 s, the closing pause is 2.6 s, and the design removes 0.10 s at a join before that word
- **THEN** the segment's last cue is held 2.75 s past its last word, as the layout holds it

#### Scenario: The sound gate refuses nothing the line passed

- **WHEN** the assembly lays out an English edition with a statement join at the thought range's low end, a question join and a segment's end
- **THEN** every thought with a cue that the sound gate finds above the rate and the film does not declare is refused by `gate-rate`

## MODIFIED Requirements

### Requirement: A take is judged by every line the film holds for a take

The engine SHALL judge a take of a thought by its length, its ending, its phrase ends, its opening, its unmarked pauses, the declared terms it says, its units and the reading rate of its captions, and SHALL name every failing line at once. Each limit but the units' SHALL be the film's declaration or the constant of the engine's gate for that line, read from the function that gate asks.

#### Scenario: A take that fails two lines

- **WHEN** a thought that opens its recording begins in sound and ends abruptly with no declared release
- **THEN** its verdict names the opening line and the ending line together

#### Scenario: A declared release

- **WHEN** a take ends abruptly and the film's pause contract declares a release for its join
- **THEN** the ending line passes, as the assembly keeps that ending

#### Scenario: A thought that does not open its recording

- **WHEN** the second thought of a segment begins in sound
- **THEN** the opening line is recorded as not judged for it

#### Scenario: A take of one second or less

- **WHEN** a take is 0.8 s long
- **THEN** the length line fails, as the engine refuses such a recording

#### Scenario: A take that ends abruptly and reads too fast

- **WHEN** an English take ends abruptly with no declared release and a cue of it reads at 26.7 characters per second
- **THEN** its verdict names the ending line and the `rate` line together

### Requirement: The selection's gates are asked about the narration

Where the narration's alignment of the receipt's recordings stands beside the receipt, a judgment SHALL ask the selection's own measure about each segment's pauses and declared terms, SHALL time its cues as the sound gate will, and SHALL refuse a thought whose pause, declared term or caption rate they refuse, naming the gate. Where no such alignment stands, the record SHALL say that the gates were not asked. In a convergence such a thought SHALL get candidates like any refused thought.

#### Scenario: A pause only the segment's alignment shows

- **WHEN** a take alone is fluent and the segment's alignment places its words either side of 0.9 s of quiet with no mark
- **THEN** the thought is refused by the gate's pause, gets a candidate, and is settled when the narration that follows passes the gate

#### Scenario: A cue only the segment's alignment shows fast

- **WHEN** a take alone reads each cue within the rate and the segment's alignment shows one of its cues, 32 characters, for 1.25 s
- **THEN** the thought is refused by `gate-rate` at 25.6 characters per second and gets candidates in the next round

### Requirement: A choice takes the widest margin

Among the candidates no line refuses, the convergence SHALL choose the one with the widest margin from the lines that have one: its clarity above its line or floor, its unmarked pause nearest its limit below that limit, and its fastest undeclared caption cue below its language's reading rate, each as a share of that line; then the quietest ending, then the lowest seed.

#### Scenario: Two accepted candidates

- **WHEN** two accepted candidates read 1.8 dB and 0.9 dB above an 18.0 dB line
- **THEN** the candidate 1.8 dB above the line is chosen, whichever was generated first

#### Scenario: A short pause near its limit

- **WHEN** a take holds an unmarked pause of 0.19 s under a limit of 0.2 s and one of 0.25 s under 0.4 s
- **THEN** its margin is taken from the first pause

#### Scenario: A calmer take

- **WHEN** two accepted candidates of an English thought each read 1.8 dB above an 18.0 dB line, and their fastest cues read at 24.5 and 22.5 characters per second
- **THEN** the candidate at 22.5 is chosen, its margin 0.10 against the other's 0.02
