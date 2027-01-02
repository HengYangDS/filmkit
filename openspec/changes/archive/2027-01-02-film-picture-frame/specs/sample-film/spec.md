## MODIFIED Requirements

### Requirement: The sample film's picture is modules over the library

The sample film SHALL track its picture as modules under `examples/sample-film/picture/film/`, with entry `playback.js`, declaring its title, label, palette and faces in `[picture]` with camera and ink at their defaults and importing the library where its laws agree and its own functions else, and SHALL track no `picture/film.js`, `picture/index.html` or `picture/film/palette.js`. Its build SHALL compose it through `compose-picture` and pass its picture gate and verification over that script.

#### Scenario: The sample film's picture sources

- **WHEN** the sample film's tracked picture is listed
- **THEN** it holds `picture/film/playback.js` and its modules, and no tracked `picture/film.js`, `picture/index.html` or `picture/film/palette.js`

#### Scenario: The sample build composes its picture

- **WHEN** the sample film is built
- **THEN** `compose-picture` writes `build/runtime/work/composition/film.js`, and the stage, gate and render draw that script
