## ADDED Requirements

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
