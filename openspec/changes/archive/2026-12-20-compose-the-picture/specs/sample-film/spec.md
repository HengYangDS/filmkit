# sample-film Delta

## ADDED Requirements

### Requirement: The sample film's picture is modules over the library

The sample film SHALL track its picture as modules under `examples/sample-film/picture/film/`, with an entry `playback.js` and its own palette, importing the engine's library where its laws agree and keeping its own functions elsewhere, and SHALL track no hand-written `picture/film.js`. Its build SHALL compose the picture through the engine's `compose-picture` node and pass its picture gate and verification over the composed script.

#### Scenario: The sample film's picture sources

- **WHEN** the sample film's tracked picture is listed
- **THEN** it holds `picture/film/playback.js` and its modules, and no tracked `picture/film.js`

#### Scenario: The sample build composes its picture

- **WHEN** the sample film is built
- **THEN** `compose-picture` writes `build/runtime/work/composition/film.js`, and the stage, gate and render draw that script
