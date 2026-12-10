## MODIFIED Requirements

### Requirement: A take is judged by every line the film holds for a take

The engine SHALL judge a take of a thought by its length, its ending, its phrase ends, the sound after its last word, its opening, its unmarked pauses, the declared terms it says, its units, the reading rate of its captions and its speaking rate, and SHALL name every failing line at once. Each limit but those of the units and of the sound after the last word SHALL be the film's declaration or the constant of the engine's gate for that line, read from the function that gate asks.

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

#### Scenario: A take the voice never ended

- **WHEN** a take holds under 4 s of speech and then quiet until it fills the 2,100 tokens its cast allows, 168.0 s
- **THEN** the length line fails, whatever its other lines say

#### Scenario: A take that ends abruptly and reads too fast

- **WHEN** an English take ends abruptly with no declared release and a cue of it reads at 26.7 characters per second
- **THEN** its verdict names the ending line and the `rate` line together

#### Scenario: A take that ends abruptly and is spoken too fast

- **WHEN** an English take ends abruptly with no declared release and reads 7.06 syllables a second against its edition's line of 6.90
- **THEN** its verdict names the ending line and the `speaking_rate` line together

### Requirement: A choice takes the widest margin

Among the candidates no line refuses, the convergence SHALL choose the one with the widest margin from the lines that have one: its clarity above its line or floor, its unmarked pause nearest its limit below that limit, and its fastest undeclared caption cue below its language's reading rate, and its speaking rate below its edition's line, each as a share of that line; then the quietest ending, then the lowest seed.

#### Scenario: Two accepted candidates

- **WHEN** two accepted candidates read 1.8 dB and 0.9 dB above an 18.0 dB line
- **THEN** the candidate 1.8 dB above the line is chosen, whichever was generated first

#### Scenario: A short pause near its limit

- **WHEN** a take holds an unmarked pause of 0.19 s under a limit of 0.2 s and one of 0.25 s under 0.4 s
- **THEN** its margin is taken from the first pause

#### Scenario: A calmer take

- **WHEN** two accepted candidates of an English thought each read 1.8 dB above an 18.0 dB line, and their fastest cues read at 24.5 and 22.5 characters per second
- **THEN** the candidate at 22.5 is chosen, its margin 0.10 against the other's 0.02

#### Scenario: A slower take

- **WHEN** two accepted candidates of an English thought each read 1.8 dB above an 18.0 dB line, and their speaking rates read 6.60 and 6.85 against a line of 6.90
- **THEN** the candidate at 6.60 is chosen, its margin 0.043 against the other's 0.007

## ADDED Requirements

### Requirement: A thought spoken too fast gets its candidates from the rate references

A thought that the `speaking_rate` line refuses SHALL get its candidates from its edition's rate references, the tempo nearest 1 first, whichever round first refuses it. It SHALL move to the next tempo only where that line refuses every candidate the run judged at the present one, and past the last tempo it SHALL stay there at new seeds.

#### Scenario: A thought spoken too fast

- **WHEN** 27.14 is refused by `speaking_rate` alone and the cast holds rate references at tempo 0.97 and 0.92
- **THEN** its first round's candidates are narrated from the 0.97 reference, and only where none of them is accepted does a later round narrate them from the 0.92 reference

#### Scenario: A candidate slow enough that another line refuses

- **WHEN** 28.5's three candidates at tempo 0.92 read 6.15, 6.62 and 6.30 against a line of 6.90, each refused by `units` alone, and the cast also holds tempo 0.85
- **THEN** the next round narrates it at tempo 0.92 again, at new seeds

### Requirement: A refused thought keeps the reference it was narrated from

A thought already narrated from a rate reference SHALL get its candidates from that tempo, or from a slower one where its speaking rate is refused; every other thought that the `speaking_rate` line does not refuse SHALL get them from the edition's reference. A candidate SHALL be left out only where the thought's take was narrated at its seed from the same reference.

#### Scenario: A slowed take that another line refuses

- **WHEN** 27.14's take, narrated at tempo 0.92, reads under its line and is refused by `ending`
- **THEN** its candidates are narrated at tempo 0.92

#### Scenario: The seed of the take the thought had

- **WHEN** 17.4's take was narrated at seed 99722 from the edition's reference and a round narrates it at tempo 0.92
- **THEN** the round narrates its candidate at seed 99722 too

#### Scenario: A thought refused for its ending alone

- **WHEN** a thought's take ends abruptly and its speaking rate is under its line
- **THEN** its candidates are narrated from the edition's reference
