## MODIFIED Requirements

### Requirement: The heard pause at every word boundary is measured

For each pair of adjacent aligned words of a take or of a soundtrack, the measurement SHALL record the heard pause: the longest run of 10 ms frames at least 24 dB below the speech median between the middles of the two words. With it the measurement SHALL record the marks the text holds between the words, and whether they switch script: where the edition's language reads another script as another language and exactly one of the two words holds a character of a script the language writes.

#### Scenario: A pause inside a phrase at a script switch

- **WHEN** a take holds 0.49 s of quiet between 的 and Agent in 可以互相替换的 Agent
- **THEN** the measurement records a 490 ms pause at that boundary, with no mark and a script switch

#### Scenario: A pause at a comma

- **WHEN** a take pauses 0.34 s at a comma
- **THEN** the measurement records the pause with its mark

#### Scenario: Digits beside a Chinese character

- **WHEN** a Chinese take's aligned words 2026 and 年 stand side by side
- **THEN** the measurement records a script switch at their boundary

#### Scenario: An English take

- **WHEN** an English take's aligned words in and 2026 stand side by side
- **THEN** the measurement records the boundary with no script switch
