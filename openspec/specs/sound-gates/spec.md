# sound-gates Specification

## Purpose

Judge an assembled soundtrack by the lines reviewers hold, before the picture is rendered on it, and let a film declare how closely each thought keeps its segment's level.

## Requirements

### Requirement: The assembled soundtrack is judged before the picture follows it

The engine SHALL provide a production action, `check-sound`, that takes from an edition's assembled soundtrack and its timeline the engine's measures of voice clarity and of delivered endings, which `soundtrack/clarity.py` and `soundtrack/endings.py` hold and the review reads, and writes them with their verdict to the edition's sound gate record, bound to the SHA-256 of the soundtrack and of the timeline it judged.

#### Scenario: A soundtrack that holds every line passes

- **WHEN** no segment reads below the declared floor, every thought ends naturally and no phrase stops
- **THEN** the record's verdict is pass, it holds the measures and both digests, and the action succeeds

#### Scenario: A refused soundtrack keeps its record

- **WHEN** the action refuses
- **THEN** the record holds the verdict refuse and every gated finding, so the refusal can be read after the command ends

### Requirement: The sound gate refuses the lines reviewers hold

`check-sound` SHALL refuse when the soundtrack or a segment reads below the clarity floor the film declares, when a thought ends abruptly as delivered or is cut while voiced, and when a phrase stops without a heard fall, naming each place with its figure. A record of the owner's hearing SHALL settle no soundtrack and no segment. A film that declares no clarity floor SHALL NOT be judged on clarity.

#### Scenario: A stopped phrase refuses

- **WHEN** one phrase inside a thought stops without a heard fall
- **THEN** the action exits naming the thought, the word and the time

#### Scenario: A segment under the floor refuses

- **WHEN** the film declares an English floor of 17 dB and one English segment reads 16.72 dB
- **THEN** the action refuses and names the segment, its figure and the floor

#### Scenario: A segment under the floor whose thoughts were heard

- **WHEN** the film declares a floor of 18.0 dB, records hearings that settle the clarity of every take in one segment, and that segment reads 17.6 dB
- **THEN** the action refuses and names the segment, its figure and the floor, as it would without the records

#### Scenario: A film without a floor

- **WHEN** the film declares no clarity floor
- **THEN** no clarity figure is gated, and the endings are judged as before

### Requirement: A film declares how closely each thought keeps its segment's level

A script's voice performance MAY declare `thought_level_tolerance_db` from 0.25 to 6.0. The assembly SHALL move a thought whose loudness stands farther than that from its segment's median to the edge of the tolerance by one static gain, and the engine SHALL refuse a value outside the range.

#### Scenario: A quarter of a decibel is accepted

- **WHEN** a script declares a thought-level tolerance of 0.25 dB
- **THEN** the pause policy holds it, and two adjacent thoughts of one segment are assembled at most 0.5 dB apart unless a gain limit or the peak ceiling holds one back

#### Scenario: A tighter value refuses

- **WHEN** a script declares a thought-level tolerance of 0.2 dB
- **THEN** the engine refuses the policy and names the range from 0.25 to 6.0

### Requirement: A film declares how closely each segment keeps its chapter's level

A script's voice performance MAY declare `segment_level_tolerance_db` from 0.1 to 3.0. The assembly SHALL then move a segment whose leveled thoughts' median loudness stands farther than that from the median over its chapter's leveled thoughts to the edge of the tolerance, by one static gain of at most 2 dB that keeps the segment's peak below −1 dBFS, before it levels the chapters, and SHALL record each segment's gain. The engine SHALL refuse a value outside the range.

#### Scenario: A segment that stands under its chapter is raised

- **WHEN** a script declares a segment-level tolerance of 0.2 dB and one of a chapter's three segments stands 0.8 dB under the chapter's median
- **THEN** that segment is assembled 0.6 dB louder, its record holds the gain, and the other two segments keep their level

#### Scenario: A film that declares nothing

- **WHEN** a script declares no segment-level tolerance
- **THEN** the soundtrack and the timeline hold the bytes the previous release assembled, every record's segment gain is 0, and the receipt's policy holds no tolerance

#### Scenario: A value outside the range refuses

- **WHEN** a script declares a segment-level tolerance of 0.05 dB
- **THEN** the engine refuses the policy and names the range from 0.1 to 3.0

### Requirement: The sound gate judges each thought against the film's thought line

A film MAY declare a margin of zero or more under its clarity floor. `check-sound` SHALL then refuse a thought the sound gate reads under the floor less that margin, and one between that line and the floor the film does not declare by name with a reason, unless the owner heard its selected take clear; and it SHALL refuse a declared thought reading at or over the floor. With a margin of zero no thought MAY be declared. Without a margin it SHALL refuse no thought.

#### Scenario: A thought under the thought line

- **WHEN** the floor is 18 dB, the margin 1.0 dB and a thought reads 16.9 dB
- **THEN** the gate refuses, naming the thought, its reading and the line of 17.0 dB, whether or not the thought is declared

#### Scenario: A thought between the two lines

- **WHEN** a thought reads 17.62 dB and the film declares it with a reason
- **THEN** the gate refuses nothing for it; undeclared, the gate names it and the declaration that would keep it

#### Scenario: A declared thought that reads at the floor again

- **WHEN** a declared thought reads 18.4 dB after a retake
- **THEN** the gate refuses the declaration as stale

#### Scenario: A margin of zero

- **WHEN** the floor is 18 dB and the margin 0
- **THEN** a thought that reads 18.0 dB passes, a thought that reads 17.99 dB is refused as under the floor to which the film holds every thought, and a declaration that names a thought to keep beside that margin is refused when it loads

#### Scenario: A film without a thought line

- **WHEN** a film declares no margin and one of its thoughts reads under the floor
- **THEN** the gate's record holds that thought's reading without marking it against the floor and lists no thought under the floor, and the gate refuses nothing for it

### Requirement: The sound gate takes the owner's hearing of the selected take

`check-sound` SHALL refuse nothing for the clarity of a thought whose selected take, the take the selection bound for it, the owner's hearing settles for its clarity. It SHALL name each thought it refuses for its clarity for the ear, with its reading, its line and its selected take's audio SHA-256.

#### Scenario: A thought heard clear on its selected take

- **WHEN** the floor is 18 dB, the margin 0, a thought reads 17.4 dB, and the film records the owner's hearing that settles the clarity of the thought's selected take
- **THEN** the gate refuses nothing for that thought

#### Scenario: A thought heard clear on another take

- **WHEN** the film's record of hearing names another take of that thought than the selected one
- **THEN** the gate refuses, naming the thought for the ear with its reading, the line and its selected take's audio SHA-256

### Requirement: The sound gate holds each cue to the edition's reading rate

`check-sound` SHALL refuse each caption cue of the edition's current timeline that reads above the edition's reading rate unless the film declares the cue's shown text for that edition with a reason, and SHALL refuse a declared cue that no cue above the rate matches.

#### Scenario: An undeclared fast cue

- **WHEN** an English cue of 33 characters is shown for 1.2 s and the film declares no cue
- **THEN** the gate names the cue's text, its 27.5 characters per second and the declaration that would keep it

#### Scenario: A declared fast cue

- **WHEN** the film declares that cue's text for the English edition with a reason
- **THEN** the gate reports the caption rate current

#### Scenario: A cue that no longer reads fast

- **WHEN** a declared cue's text no longer reads above the rate, or is declared for an edition without a reading rate
- **THEN** the gate refuses the declaration as stale

### Requirement: A sentence's voice begins with its first word

`check-sound` SHALL refuse each sentence whose voice begins more than 0.15 s after its first word's aligned start, or is not heard by the later of that word's end and that bound, naming the thought, the word and both times; a sentence begins each thought and follows each sentence end inside one. The voice begins at the first 10 ms frame heard above the quiet level. The gate's record SHALL state the sentences counted and each one refused.

#### Scenario: A voice that begins late

- **WHEN** thought 05.1's second sentence begins at 'Two', aligned at 0.5 s, and its voice begins at 0.95 s
- **THEN** `check-sound` refuses and names 05.1, 'Two', 0.5 s and 0.95 s, and its record holds the sentence

#### Scenario: A voice on time

- **WHEN** that voice begins at 0.6 s
- **THEN** no onset finding is made

#### Scenario: A short first word

- **WHEN** 'Two' is aligned from 0.5 s to 0.54 s and its voice begins at 0.56 s
- **THEN** no onset finding is made

### Requirement: The sound gate's lines stand in the sound table and each edition's

A film MAY declare the line under its clarity floor that a single thought may read, `clarity_thought_margin_db`, and the thoughts it keeps between that line and the floor, `[[sound.clarity_exceptions]]`, each with its edition, thought and reason; where it declares them, they SHALL stand in `[sound]`, and each edition's floor in its own table. `check-sound` SHALL bind `[sound]` and its edition's floor in place of `[review]`, and the loader SHALL refuse both keys under `[review]`.

#### Scenario: A review dimension reworded

- **WHEN** the words of a dimension in `[review.dimensions]` change after a whole build
- **THEN** every `check-sound` is fresh, and no render waits on its account

#### Scenario: The keys under the review

- **WHEN** the declaration states `review.clarity_thought_margin_db`
- **THEN** the engine refuses when it loads, naming the key and `[sound]`, beside the declaration's other problems

### Requirement: A refused assembly leaves the soundtrack that stood

The assembly SHALL level and check the soundtrack in a work file and replace the edition's
soundtrack whole only after the program gain and the clipping check have passed. An assembly
that refuses at or before that check SHALL leave the edition's soundtrack as it stood and
leave no work file behind.

#### Scenario: An assembly refused for a clipping peak

- **WHEN** the leveled soundtrack reaches full scale and the assembly refuses
- **THEN** the edition's soundtrack holds the bytes it held before the assembly ran, and no work file stands beside it

#### Scenario: An assembly that passes

- **WHEN** the assembly passes its checks
- **THEN** the edition's soundtrack holds the leveled samples the receipt records, and no work file stands beside it

### Requirement: The sound gate record states each thought's selected take

When a film declares `[sound.previous]` for an edition, each row of that edition's sound gate record's `clarity.thoughts` SHALL state `take_sha256`, the audio SHA-256 of the selected take the assembled soundtrack holds, or null where the thought has no selected take or the assembly holds another selection.

#### Scenario: A thought the soundtrack holds

- **WHEN** the film declares the edition's previous record and the assembly record names the selected take of a thought as its source
- **THEN** the thought's row states that take's audio SHA-256

#### Scenario: A thought no selection or another take stands for

- **WHEN** the film declares the edition's previous record and the edition has no selected take of a thought, or the assembly holds a recording other than the selected one
- **THEN** the thought's row states `take_sha256` null

#### Scenario: An edition without a previous record

- **WHEN** the film declares no `[sound.previous]` for an edition
- **THEN** its thought rows state no `take_sha256` and the record binds no previous record

### Requirement: A retake reading lower than the previous edition's take is refused

When a film declares `[sound.previous]` for an edition, a path to that edition's previous sound gate record, `check-sound` SHALL bind that record by SHA-256 and refuse each thought whose `take_sha256` differs from the previous record's, both clarity readings stated, when its clarity reads lower than the previous edition's by more than `sound.previous_margin_db` (default 0.3).

#### Scenario: A retaken thought that reads lower

- **WHEN** a thought's take changed and its clarity reads lower than the previous edition's by more than the margin
- **THEN** the sound gate is refused in one finding naming the thought, both readings, the margin and both take digests

#### Scenario: A retaken thought within the margin

- **WHEN** a thought's take changed and its clarity reads the previous edition's or lower by at most the margin
- **THEN** that thought is no finding

#### Scenario: A thought whose take did not change

- **WHEN** a thought's `take_sha256` equals the previous record's
- **THEN** that thought is no finding however its clarity reads

#### Scenario: A thought the previous record lacks

- **WHEN** the previous record holds no row for a thought, or its row states no `take_sha256`
- **THEN** that thought is no finding

#### Scenario: Each edition's own previous record

- **WHEN** a film declares a previous record for each of two editions
- **THEN** each edition's gate binds and compares against its own record

### Requirement: A previous record of another form is refused in one line

A previous sound gate record that is missing, unreadable, or whose `clarity.thoughts` is not a list of rows that state a text `id`, a number or null `cpp_db` and a text or null `take_sha256`, SHALL be refused in one line naming its path and the problem.

#### Scenario: A missing previous record

- **WHEN** the declared previous record file does not stand
- **THEN** the gate is refused in one line naming the path and that it is missing

#### Scenario: A malformed previous row

- **WHEN** a previous row has no text `id` or a `cpp_db` that is not a number
- **THEN** the gate is refused in one line naming the path and the problem
