# drawing-library Specification

## Purpose

Give the engine one owner of a film's drawing library and of the composition it runs, so that a film tracks only its own modules and its own values, and every frame is drawn by one law per function.

## Requirements

### Requirement: The engine composes a film's picture from its modules

A film's picture SHALL be tracked as modules under `picture/film/` with the entry `picture/film/playback.js`, and the engine SHALL compose them with its library into one script at `build/runtime/work/composition/film.js` in the film's build. A film SHALL track no composed script and no bundler. The engine SHALL refuse a film with no `picture/film/playback.js`, naming the entry.

#### Scenario: A film's modules are composed

- **WHEN** the engine composes a film whose `picture/film/playback.js` imports a library module and a sibling module
- **THEN** it writes one script holding both, and the film's tracked tree holds no composed script

#### Scenario: A film with no entry

- **WHEN** the engine composes a film with no `picture/film/playback.js`
- **THEN** it refuses, naming the entry

### Requirement: A film imports the library as filmkit and reads its declared values through filmkit/palette.js

A film's modules SHALL import a library module as `filmkit/<path>` and SHALL read the values that belong to the film from `filmkit/palette.js`, the engine library's palette module, which reads them from `film.picture`. The engine SHALL refuse an import of `filmkit/<path>` that the library does not hold, naming the import and the library's place.

#### Scenario: An import the library holds

- **WHEN** a film's module imports `filmkit/timing/easing.js`
- **THEN** the composition holds the library's easing module, named `filmkit:timing/easing.js`

#### Scenario: An import the library does not hold

- **WHEN** a film's module imports `filmkit/naming/empoem.js`
- **THEN** the engine refuses, naming that import and the library's place

### Requirement: The composition names library modules by filmkit path and does not depend on where it was composed

The composed script SHALL name each library module by its `filmkit:<path>` and each of the film's own modules by its path relative to the film, and shall hold no path of the engine's installation or of the checkout. Two compositions of the same film and engine from two working folders SHALL give equal bytes.

#### Scenario: The composition from two folders

- **WHEN** the same film's modules are composed from two working folders
- **THEN** the two composed scripts are equal byte for byte

#### Scenario: A library module in the composition

- **WHEN** the composition is read for the library's easing module
- **THEN** its module comment names `filmkit:timing/easing.js`

### Requirement: The library holds the agreed functions with one law each

The library under `src/filmkit/picture/library/` SHALL hold, as its first functions, the functions whose copies in both production films agree in law, and no others: the modules and functions the library table of the Change's design names. A function whose copies differ in law SHALL stay in each film until one law is chosen for it. A module SHALL export the functions its line names and no other.

#### Scenario: A library module's exports

- **WHEN** the library's `timing/easing.js` is read
- **THEN** it exports `clamp`, `mix`, `ease`, `ramp`, `soon` and `standard`, and no other name

### Requirement: The library reads a film's values through filmkit/palette.js

A library module SHALL read the frame width, a face name, the move tables, the ink and the measuring face from `filmkit/palette.js`, and SHALL read no other value of a film. `filmkit/palette.js` SHALL export the frame constants `FRAME_WIDTH` 1920, `FRAME_HEIGHT` 1080, `FRAME_AXIS` and `FRAME_CY`, the label scale `LABEL` and `TYPE`, and the film's declared `P`, `FACES`, `CAMERA`, `HEAD_INK` and `MEASURING_FONT` from `film.picture`.

#### Scenario: The film's values reach the library

- **WHEN** a library module reads the frame width, a face name, the move tables or the measuring face
- **THEN** it reads it from `filmkit/palette.js`

#### Scenario: The film's declared values on the page

- **WHEN** the page sets `film.picture` from the film's `[picture]` declaration
- **THEN** `filmkit/palette.js` exports the declared palette, faces, camera, ink, label and type, and `MEASURING_FONT` as `30px` and the cjk face

### Requirement: The composition is the output of the node compose-picture

`compose-picture` SHALL be one film-wide node, applied to every edition, whose inputs are the film's `picture/film/**`, `package.json` and `package-lock.json`, and whose output is `build/runtime/work/composition/film.js`. The stage, the picture gate, the render, the comparison, the reviews, the packaging and the verification SHALL bind that output and no tracked `picture/film.js`. A stage SHALL copy the composed script.

#### Scenario: A module changes

- **WHEN** a film's module under `picture/film/` is edited after a build
- **THEN** `compose-picture` is stale by that module, and the stage, the gate, the render and the packaging after it are behind

#### Scenario: The staged script

- **WHEN** an edition is staged after `compose-picture` passed
- **THEN** the stage holds the composed script byte for byte

### Requirement: Records name the composed script's digest as composition_sha256

Every record that bound `picture/film.js` by its SHA-256 as `composition_sha256` SHALL hold the composed script's SHA-256 under the same field name, and the packaging SHALL name the composed place as the composition's owner.

#### Scenario: The composed script drawn

- **WHEN** an edition is staged and rendered after `compose-picture` passed
- **THEN** the stage record and the gate record state the composed script's SHA-256 as `composition_sha256`, and the render draws that script

### Requirement: The engine composes with its own pinned bundler

The engine SHALL compose with the bundler its own npm packages install, at the version it pins, and no film SHALL supply a bundler. The engine SHALL refuse an installed bundler at another version, naming both versions.

#### Scenario: Another bundler version

- **WHEN** the installed bundler is another version than the engine pins
- **THEN** composing refuses, naming both versions

### Requirement: The stage's check reads each member where the place rule resolves it

The stage's check SHALL compare each staged member with its source where the place rule resolves that source, so that a stage passes after `compose-picture` wrote the composed script in its run's key folder and no file stands at the place of today.

#### Scenario: The staged script after the composer wrote its key folder

- **WHEN** an edition is staged after `compose-picture` passed, the node's standing record states its output in the run's key folder, and no file stands at the place of today
- **THEN** the stage's check reads the composed script where the place rule resolves it and passes

### Requirement: The library holds no branch on a language

The library under `src/filmkit/picture/library/` SHALL hold no branch on an edition's language code, name, tag or script. `timeline.js` SHALL export `film` and `word(id)`, the edition's picture word by id, refused when the edition declares none, and no flag or pair of languages; `framing/chapters.js` SHALL read its chapter title size and illustrative chip word from `film.picture`.

#### Scenario: A word by id

- **WHEN** the library's `word("title")` is called in an edition whose picture words hold `title`
- **THEN** it returns that edition's text for `title`

#### Scenario: A word the edition does not declare

- **WHEN** the library's `word("title")` is called in an edition whose picture words hold no `title`
- **THEN** it is refused, naming the id

### Requirement: A chapter card stands at full opacity for the film's declared hold

`framing/chapters.js` SHALL read the chapter card's full-opacity hold from
`film.picture.chapter_hold`. A chapter's card SHALL be fully opaque from `s.start − CARD_LEAD +
CARD_IN` to `cardLeaves(s)`. The full-opacity time SHALL be `chapter_hold` whenever the lead
`voice_start − s.start` is at least `chapter_hold + 0.85`, more when the lead exceeds
`chapter_hold + 1.05`, and less only where the voice caps the scene's lead at `voice_start −
0.55`.

#### Scenario: A lead that affords the hold

- **WHEN** a chapter's first segment starts 1.85 s before its first word and the film declares
  `chapter_hold = 1.0`
- **THEN** the card is fully opaque from `s.start + 0.2` to `s.start + 1.2`

#### Scenario: A long chapter pause

- **WHEN** a chapter's first segment starts 2.4 s before its first word and the film declares
  `chapter_hold = 1.0`
- **THEN** the card is fully opaque for 1.35 s

#### Scenario: The voice caps the scene's lead

- **WHEN** a chapter's first segment starts 1.2 s before its first word and the film declares
  `chapter_hold = 1.0`
- **THEN** the card is fully opaque for 0.35 s, shorter than the declared hold

### Requirement: A chapter's first scene begins AHEAD after its card begins to leave

`framing/chapters.js` SHALL compute `opening(s) = max(s.start, min(voice_start − 0.55,
max(voice_start − 0.75, s.start + 0.2 + chapter_hold + AHEAD)))` with `AHEAD` 0.1 s, and
`cardLeaves(s) = opening(s) − AHEAD`, so that the chapter's first scene begins 0.1 s after the
card begins to leave.

#### Scenario: The scene begins after the card leaves

- **WHEN** a chapter's first segment starts 2.4 s before its first word and the film declares
  `chapter_hold = 1.0`
- **THEN** `opening(s)` is `voice_start − 0.75`, and the card begins to leave at
  `opening(s) − 0.1`, 0.1 s before the scene begins

### Requirement: The library's canvas module exports the resolution

The library's `filmkit/canvas.js` SHALL export `resolution`, the page's film width over `FRAME_WIDTH`, beside the drawing state it holds, so that a film's module reads it from the library and carries no canvas module of its own.

#### Scenario: A film reads the resolution

- **WHEN** a film's module imports `resolution` from `filmkit/canvas.js` on a page 1920 wide
- **THEN** it receives 1
