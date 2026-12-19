## ADDED Requirements

### Requirement: The quiet that two pauses inside a thought share is one pause

Where the native quiet that the assembly finds for one pause inside a thought overlaps the quiet it finds for the next, and the word between them lies inside it, as a word aligned with no length does, the two SHALL be one pause: capped once at the larger of their caps and lengthened once to the larger of their floors. Where that word does not lie inside it, the longer run SHALL keep its own cap and floor. The recording SHALL lose or gain exactly the quiet its aligned times do.

#### Scenario: A word with no length inside a pause

- **WHEN** 300 ms of native quiet lie between two words, a third word is aligned with no length in its middle, and the cap is 0.12 s
- **THEN** one cut removes 0.18 s from the middle of the quiet, the recording is 0.18 s shorter, and the next word moves 0.18 s and is heard where it is aligned

#### Scenario: A chain of words with no length

- **WHEN** 500 ms of native quiet hold three words aligned with no length, and one of the four pauses is a comma's, capped at 0.2 s where the others are capped at 0.12 s
- **THEN** one cut leaves 0.2 s of the quiet

#### Scenario: Quiet that a window finds past a short voiced word

- **WHEN** a pause with no mark holds 400 ms of quiet before a voiced word of 60 ms, and the comma's pause after that word finds the last 5 ms of the same quiet through its window
- **THEN** the quiet before the word keeps the cap of its own pause

#### Scenario: Shared quiet below its floors

- **WHEN** 140 ms of quiet hold a word aligned with no length between a comma and a sentence end, with floors of 0.16 s and 0.32 s, in either order
- **THEN** the quiet is lengthened once, to 0.32 s

### Requirement: Two thought joins that share one quiet are refused

Where the native quiet that the assembly finds at one join between thoughts overlaps the quiet it finds at the next, the assembly SHALL refuse in one line that names both joins and says that the thought between them is aligned inside the quiet, since no pause can be designed at each.

#### Scenario: A thought aligned inside a quiet

- **WHEN** a thought's one word is aligned with no length inside 600 ms of quiet between two other thoughts
- **THEN** the assembly refuses with "Thought joins 1 and 2 share one native quiet: the thought between them is aligned inside it"
