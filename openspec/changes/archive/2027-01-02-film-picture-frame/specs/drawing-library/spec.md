## RENAMED Requirements

- FROM: `### Requirement: A film imports the library as filmkit and reads its own values as film/palette.js`
- TO: `### Requirement: A film imports the library as filmkit and reads its declared values through filmkit/palette.js`
- FROM: `### Requirement: The library reads a film's values through film/palette.js`
- TO: `### Requirement: The library reads a film's values through filmkit/palette.js`

## MODIFIED Requirements

### Requirement: A film imports the library as filmkit and reads its declared values through filmkit/palette.js

A film's modules SHALL import a library module as `filmkit/<path>` and SHALL read the values that belong to the film from `filmkit/palette.js`, the engine library's palette module, which reads them from `film.picture`. The engine SHALL refuse an import of `filmkit/<path>` that the library does not hold, naming the import and the library's place.

#### Scenario: An import the library holds

- **WHEN** a film's module imports `filmkit/timing/easing.js`
- **THEN** the composition holds the library's easing module, named `filmkit:timing/easing.js`

#### Scenario: An import the library does not hold

- **WHEN** a film's module imports `filmkit/naming/empoem.js`
- **THEN** the engine refuses, naming that import and the library's place

### Requirement: The library reads a film's values through filmkit/palette.js

A library module SHALL read the frame width, a face name, the move tables, the ink and the measuring face from `filmkit/palette.js`, and SHALL read no other value of a film. `filmkit/palette.js` SHALL export the frame constants `FRAME_WIDTH` 1920, `FRAME_HEIGHT` 1080, `FRAME_AXIS` and `FRAME_CY`, the label scale `LABEL` and `TYPE`, and the film's declared `P`, `FACES`, `CAMERA`, `HEAD_INK` and `MEASURING_FONT` from `film.picture`.

#### Scenario: The film's values reach the library

- **WHEN** a library module reads the frame width, a face name, the move tables or the measuring face
- **THEN** it reads it from `filmkit/palette.js`

#### Scenario: The film's declared values on the page

- **WHEN** the page sets `film.picture` from the film's `[picture]` declaration
- **THEN** `filmkit/palette.js` exports the declared palette, faces, camera, ink, label and type, and `MEASURING_FONT` as `30px` and the cjk face

## ADDED Requirements

### Requirement: The library's canvas module exports the resolution

The library's `filmkit/canvas.js` SHALL export `resolution`, the page's film width over `FRAME_WIDTH`, beside the drawing state it holds, so that a film's module reads it from the library and carries no canvas module of its own.

#### Scenario: A film reads the resolution

- **WHEN** a film's module imports `resolution` from `filmkit/canvas.js` on a page 1920 wide
- **THEN** it receives 1
