## ADDED Requirements

### Requirement: Each outside stretch is held to its own speed

The detail audit SHALL report each stretch with its own fastest speed, and the picture gate SHALL judge each stretch by that speed alone, however many stretches of one scene share its words.

#### Scenario: One text, two stretches in one scene

- **WHEN** the words `The record` move in one scene at 380 px/s and then at 1,150 px/s, the film declaring a pace limit of 900 px/s
- **THEN** the gate records the first stretch and refuses the second
