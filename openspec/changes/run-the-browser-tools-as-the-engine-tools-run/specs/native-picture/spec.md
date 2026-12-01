## MODIFIED Requirements

### Requirement: A render draws the staged composition on a native canvas

`render-picture`, `render-picture-uncaptioned` in its native way, `render-draft` and `qualify-renderer` SHALL draw a stage with the engine's own Node module on a canvas of the `@napi-rs/canvas` package that the film's npm packages install, running the staged composition unchanged, with the canvas's text renderer set to `system` and each face the stage's record names registered from the staged fonts. No render SHALL start a browser.

#### Scenario: A picture is rendered

- **WHEN** `render-picture` runs on an edition's current stage
- **THEN** its command starts Node on the engine's module with the stage, and no browser process is started

#### Scenario: A face that does not register

- **WHEN** a staged font that the stage's record names cannot be registered
- **THEN** the renderer refuses the stage with status 1, naming the family, the render is refused, and its receipt records the exit

#### Scenario: A stage that names no faces, or holds a font none registers

- **WHEN** a stage's record names no faces, as a stage of an earlier engine, or the stage holds a font file that no face of its record registers
- **THEN** the renderer refuses the stage with status 1 before it draws, asking for the picture to be staged again or naming the font

#### Scenario: Another canvas version

- **WHEN** the film's npm packages install another version of the canvas package than the engine draws with, or none
- **THEN** staging, rendering and the engine's tools stop before the renderer or a tool starts, naming both versions as a tool the host lacks, and the command exits 2

### Requirement: A picture is drawn in four spans unless a count is named for a measurement

A picture SHALL be drawn in 4 contiguous spans of whole groups of frames, one process and one encoder each, joined by stream copy, unless `FILMKIT_RENDER_SPANS` names a positive whole number, which it then uses; a draft SHALL be drawn in one process. A value that is no positive whole number SHALL be refused by the variable's name before the renderer starts. A span that fails, by its draw or by its encoder, SHALL end the others and fail the render at once.

#### Scenario: The count without the variable

- **WHEN** a picture is rendered with the variable unset
- **THEN** the renderer command names 4 spans and the receipt records 4

#### Scenario: A count named for a measurement

- **WHEN** `FILMKIT_RENDER_SPANS` is 6
- **THEN** the renderer command names 6 spans and the receipt records 6

#### Scenario: A value that is no count

- **WHEN** `FILMKIT_RENDER_SPANS` is `many`
- **THEN** the render is refused before the renderer starts, naming the variable

#### Scenario: A film shorter than its spans

- **WHEN** a film of two groups of frames is drawn in 8 spans
- **THEN** it is drawn in two spans of one group each

#### Scenario: A render asked to end

- **WHEN** a command that draws a picture in spans is sent SIGTERM while they draw
- **THEN** no span process and no encoder is left when the command exits, and no picture or report that a later run could take for a whole render

#### Scenario: A draw that fails midway

- **WHEN** the composition fails at a frame after the encoders have started, in one process or in one span of several
- **THEN** the renderer refuses at once with status 1, naming the time at which the composition failed, no encoder is left waiting for frames, the other spans end, and the receipt records the exit

#### Scenario: A span that a signal ends

- **WHEN** a signal ends one span's process while the spans draw
- **THEN** the other spans end and the renderer exits 2, a failure to finish, with no encoder left waiting for frames

#### Scenario: An encoder that takes fewer frames than its span

- **WHEN** an encoder ends with status 0 before it was given every frame of its span
- **THEN** the renderer exits 2, a failure to finish, naming the frames it took and the frames of the span

#### Scenario: A spans' folder that holds anything else

- **WHEN** the folder named for a render's spans holds a file that no render wrote
- **THEN** the render refuses and removes nothing
