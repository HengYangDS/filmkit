# speaking-rate Specification

## Purpose

Keep every thought of a film's narration at a pace its listeners can follow: one measure of a thought's speaking rate, the line a film may declare for an edition, the slowed references a thought above that line is narrated from, and the figures a reviewer judges the pace by.

## Requirements

### Requirement: A thought's speaking rate is its articulation rate

The engine SHALL measure a thought's speaking rate as its syllables over the summed durations of its aligned words, counting one syllable for each character of the scripts a language counts in characters and, for every Latin word, each run of its Latin letters and apostrophes by the vowel groups of its letters, each letter with a diacritic counted as the letter it marks, a final silent e dropped except in -le, and one at least.

#### Scenario: The December English edition's 27.14

- **WHEN** 27.14's seventy syllables are spoken over aligned words whose durations sum to 9.92 s
- **THEN** its speaking rate is 7.06 syllables a second in the flow record, the judgment and the review's measurement alike

#### Scenario: A pause between words

- **WHEN** two takes of one thought speak the same words for the same durations and one holds a pause of 0.6 s between two of them
- **THEN** both have the same speaking rate

#### Scenario: A Latin letter beyond ASCII

- **WHEN** an English thought says jalapeño, or résumé
- **THEN** jalapeño counts four syllables, as one run of Latin letters, and résumé two, its é counted as e

### Requirement: The judgment and the review state one speaking rate

The flow record, the review's measurement and the judgment of every take the narration holds SHALL state this one figure, read on the alignment of the thought's whole segment, to the hundredth of a syllable a second. A candidate, which no segment holds yet, SHALL be judged on its own alignment, and again on its segment's once it is bound.

#### Scenario: A take whose own alignment reads faster than its segment's

- **WHEN** a take of 28.5 reads above a line of 6.90 aligned alone and 6.79 in its segment
- **THEN** the judgment states 6.79 and passes it, as the review's measurement does

#### Scenario: One figure for the judgment and the flow record

- **WHEN** a take is judged and its thought is measured in the flow record of the narration that keeps it, both from the same aligned words
- **THEN** the rate the judgment records equals the thought's rate in the flow record

### Requirement: A speaking-rate line is stated to the hundredth

A film's speaking-rate line SHALL be a finite number above 0 that states no more than two decimals, as a take's rate is stated; any other SHALL be refused where the declaration is read.

#### Scenario: A line finer than a stated rate

- **WHEN** a film declares an English line of 6.905
- **THEN** the declaration is refused, naming the value and that it states more than two decimals

### Requirement: A take is held to its edition's speaking-rate line

Where a film declares a speaking-rate line for an edition, the judgment SHALL refuse a take of that edition whose speaking rate, stated to the hundredth, is above the line, naming the line `speaking_rate` with the take's rate and the line. Where the film declares none, the judgment SHALL record each take's rate and judge none, and the takes, choices and media of a narration SHALL be the ones it made before the line existed.

#### Scenario: A take above its line

- **WHEN** the film declares an English line of 6.90 syllables a second and a take of 27.14 reads 7.06
- **THEN** the take is refused, its verdict names `speaking_rate` with 7.06 and 6.90

#### Scenario: A take at its line

- **WHEN** a take reads exactly its edition's line
- **THEN** the `speaking_rate` line passes

#### Scenario: A take within half a hundredth of its line

- **WHEN** a take's rate measures 6.903 syllables a second and its edition's line is 6.90
- **THEN** its rate is stated as 6.90, and the take passes at its line

#### Scenario: A film that declares no line

- **WHEN** a film declares no speaking-rate line for its Chinese edition
- **THEN** each Chinese take's rate is recorded, the line is recorded as not judged, and the edition's narration and media are the bytes the release before this one made

### Requirement: A cast binds each rate reference by its tempo, its digest and its stretch

A cast MAY hold rate references, at most one a tempo above 0 and below 1. Each SHALL state its tempo, its recording's SHA-256 and its derivation: the edition reference's derivation and one step more, which states the tool, its version, its options and the tempo of the stretch that made it from that reference, and its `made_sha256`.

#### Scenario: A bound rate reference

- **WHEN** the English cast states a rate reference at tempo 0.92 with its SHA-256, the English reference's derivation and a last step naming Rubber Band 4.0.0, its options, the tempo and that SHA-256
- **THEN** the film's check passes it and narration may narrate from it

### Requirement: A rate reference that does not bind is refused

The film's check, and every narration that reads the cast, SHALL refuse a rate reference whose recording is missing or holds another SHA-256, whose last step lacks its tool, version, options, tempo or `made_sha256`, or whose tempo is out of range or held twice, naming the edition, the tempo and what is wrong.

#### Scenario: A rate reference whose bytes changed

- **WHEN** the English rate reference at tempo 0.92 no longer hashes to the SHA-256 its cast states
- **THEN** the check refuses, naming `en`, tempo 0.92 and both digests, and narration narrates nothing from it

#### Scenario: A step that names no tool

- **WHEN** a rate reference's last step states its tempo and `made_sha256` and no tool
- **THEN** the check refuses, naming the edition, the tempo and the missing tool

#### Scenario: A tempo held twice

- **WHEN** a cast holds two rate references at tempo 0.92
- **THEN** the check refuses, naming the edition and the tempo

#### Scenario: A rate reference faster than its reference

- **WHEN** a cast holds a rate reference at tempo 1.05
- **THEN** the check refuses, naming the edition and the tempo out of range

### Requirement: The engine makes and binds a rate reference

The engine SHALL make a rate reference of an edition at a tempo by stretching the edition's reference with the tool its step names, write the recording at the edition's place for that tempo, and bind it into the cast with its derivation. Building a film SHALL not run the stretch.

#### Scenario: A first rate reference

- **WHEN** the engine is asked for the English rate reference at tempo 0.92 and the tool is installed
- **THEN** the recording is written at the English place for tempo 0.92 and the cast binds it with its SHA-256 and its derivation's last step

#### Scenario: A voice replaced in the same edits

- **WHEN** one edits file binds another reference recording and asks for a rate reference at tempo 0.92, and the cast holds one at 0.85
- **THEN** the 0.85 rate reference is released and named, and the 0.92 one is a stretch of the new recording

#### Scenario: A build

- **WHEN** a film that holds rate references is built on a host without the stretch tool
- **THEN** the build runs as on a host with it

### Requirement: A rate reference follows the edition's reference

The engine SHALL stretch only a recording that holds the SHA-256 its cast states, and refuse any other, naming both. An edit that changes the edition's reference recording, its transcript, its treatment or its derivation SHALL release the cast's rate references and name their tempi in its report.

#### Scenario: A recording the cast does not bind

- **WHEN** the recording at the English reference's place holds another SHA-256 than the cast states and a rate reference is asked for
- **THEN** the engine refuses, naming both, and nothing is stretched or written

### Requirement: Making a rate reference changes nothing it cannot make again

Where the stretch tool is missing, the engine SHALL refuse, naming the tool and how to install it. Where a rate reference of the tempo is already bound, it SHALL write its recording only where that does not stand when the stretch gives the bound bytes, and refuse naming both SHA-256 values when it gives others. A refusal SHALL leave the film unchanged.

#### Scenario: The same rate reference again

- **WHEN** the engine is asked again for a bound tempo and the stretch gives the bound bytes
- **THEN** nothing is written

#### Scenario: A bound recording that is lost

- **WHEN** the recording of a bound tempo is missing or damaged and the stretch gives the bound bytes
- **THEN** the recording is written again and the cast stands

#### Scenario: Another tool version

- **WHEN** the stretch gives other bytes than the bound rate reference
- **THEN** the engine refuses, naming both SHA-256 values, and the bound rate reference stands

#### Scenario: No tool

- **WHEN** the stretch tool is not on the path
- **THEN** the engine refuses naming the tool and its install command, and the film is unchanged

### Requirement: The review states each thought's speaking rate

The review's measurement SHALL state, for each edition, every thought's speaking rate, the edition's speaking-rate line where the film declares one, and the median, the 95th percentile and the fastest of those rates, so that a reviewer judges a thought's pace by the engine's own figure.

#### Scenario: An edition with a line

- **WHEN** the review's measurement is made for an English edition whose film declares a line
- **THEN** it states each English thought's rate, the line, and the edition's median, 95th percentile and fastest rate

#### Scenario: An edition without a line

- **WHEN** the film declares no line for its Chinese edition
- **THEN** the measurement states each Chinese thought's rate and the edition's distribution, and states that no line is declared
