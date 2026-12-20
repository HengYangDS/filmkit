# engine-verification Delta

## ADDED Requirements

### Requirement: The bootstrap composes the sample film's picture

`mise run bootstrap` SHALL compose the sample film's picture with the task `sample:compose-for-checks`, `filmkit build compose-picture` in the sample's folder, offline and after the dependency check, so that every bootstrapped checkout holds the composed picture at `build/runtime/work/composition/film.js` before the check and the proof read it.

#### Scenario: The sample's picture before the proof

- **WHEN** the hosted job or a fresh clone's bootstrap runs, starting with no composed picture
- **THEN** the bootstrap composes the sample film's picture at `build/runtime/work/composition/film.js` before the full proof starts, and the gate `sample-sources` reads it

#### Scenario: A second bootstrap

- **WHEN** the bootstrap runs again in a checkout whose sample holds its source, its CMUdict, the voice's tokenizer and a composed picture
- **THEN** it reaches no network and leaves the composed picture standing at its place
