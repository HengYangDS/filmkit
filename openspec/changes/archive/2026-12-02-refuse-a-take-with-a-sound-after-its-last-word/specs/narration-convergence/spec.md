## MODIFIED Requirements

### Requirement: A take is judged by every line the film holds for a take

The engine SHALL judge a take of a thought by its length, its ending, its phrase ends, the sound after its last word, its opening, its unmarked pauses, the declared terms it says, its units and the reading rate of its captions, and SHALL name every failing line at once. Each limit but those of the units and of the sound after the last word SHALL be the film's declaration or the constant of the engine's gate for that line, read from the function that gate asks.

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

## ADDED Requirements

### Requirement: A take that holds a sound after its last word is refused

From the end of a take's last aligned item to the take's end, read on the take at its own rate, once the voice has held 0.2 seconds of heard quiet, a take that holds any frame heard above the heard line, voiced or not, SHALL fail the `tail` line, and the convergence SHALL retake its thought. The heard line SHALL be the one the assembly designs a join's quiet by. A take with no aligned item SHALL have the line recorded as not judged. No hearing SHALL settle the line.

#### Scenario: A breath after the last word

- **WHEN** 0.7 seconds after a take's last word and before its end, an unvoiced sound is heard for 0.6 seconds at about -50 dBFS
- **THEN** the `tail` line fails, the take is refused and its thought gets candidates

#### Scenario: A click after the last word

- **WHEN** a burst of 5 ms is heard above the heard line 0.4 seconds after the take's last word has decayed into quiet
- **THEN** the `tail` line fails

#### Scenario: A late consonant

- **WHEN** a stop's release is heard after a closure of 0.12 seconds that follows the take's last aligned item
- **THEN** the `tail` line passes

#### Scenario: A soft last syllable

- **WHEN** the last syllable reads -45 dBFS and the aligner ends the last item 0.2 seconds before the syllable ends
- **THEN** the `tail` line passes

#### Scenario: A voice that only decays

- **WHEN** nothing is heard after the take's last word until its end
- **THEN** the `tail` line passes

#### Scenario: A take with no aligned item

- **WHEN** the aligner places no item of a take
- **THEN** the `tail` line is recorded as not judged, with its reason
