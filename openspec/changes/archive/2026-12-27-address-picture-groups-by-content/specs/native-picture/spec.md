## RENAMED Requirements

- FROM: `### Requirement: A picture is drawn in four spans unless a count is named for a measurement`
- TO: `### Requirement: A picture is drawn in runs of whole groups, up to four at once

A picture SHALL be drawn in runs of whole groups, each group encoded to its own file and the groups joined by stream copy in frame order; the groups a draw must draw are shared among up to 4 processes at once, a run being one process's share. `FILMKIT_RENDER_SPANS` SHALL name the most processes at once for a measurement, and a value that is no positive whole number SHALL be refused before the renderer starts; a draft SHALL be drawn in one process. A process that fails SHALL end the others and fail the render at once.

#### Scenario: The count without the variable

- **WHEN** a picture is rendered with the variable unset and no stored group
- **THEN** the renderer command names at most 4 processes and the receipt records the groups

#### Scenario: A count named for a measurement

- **WHEN** `FILMKIT_RENDER_SPANS` is 6
- **THEN** the renderer command names at most 6 processes

#### Scenario: A value that is no count

- **WHEN** `FILMKIT_RENDER_SPANS` is `many`
- **THEN** the render is refused before the renderer starts, naming the variable

#### Scenario: A film shorter than its spans

- **WHEN** a film of two groups of frames is drawn in 8 runs
- **THEN** it is drawn in two processes of one group each

#### Scenario: One group missing

- **WHEN** one group of a picture is not stored and the rest are
- **THEN** the renderer draws that group in one process and joins it with the stored groups

#### Scenario: A render asked to end

- **WHEN** a command that draws a picture in runs is sent SIGTERM while its processes draw
- **THEN** no run process and no encoder is left when the command exits, and no picture or report that a later run could take for a whole render

#### Scenario: A draw that fails midway

- **WHEN** the composition fails at a frame after the encoders have started, in one process or in one of several
- **THEN** the renderer refuses at once with status 1, naming the time at which the composition failed, no encoder is left waiting for frames, the other runs end, and the receipt records the exit

#### Scenario: A span that a signal ends

- **WHEN** a signal ends one drawing process while the processes draw
- **THEN** the other runs end and the renderer exits 2, a failure to finish, with no encoder left waiting for frames

#### Scenario: An encoder that takes fewer frames than its span

- **WHEN** an encoder ends with status 0 before it was given every frame of its group
- **THEN** the renderer exits 2, a failure to finish, naming the frames it took and the frames of the group

#### Scenario: A spans' folder that holds anything else

- **WHEN** the folder named for a render's work holds a file that no render wrote
- **THEN** the render refuses and removes nothing

### Requirement: A render receipt names the canvas that drew the picture

Each render receipt SHALL name the canvas package with its installed version and integrity, the native library the render loaded, the text renderer, the operating system, the groups it drew or reused, the frames and the digest of the drawn frames; it SHALL hold no time and no absolute path. Validation SHALL refuse a picture whose receipt names another package, version or text renderer, or no canvas.

#### Scenario: The receipt of a render

- **WHEN** a picture is rendered
- **THEN** its receipt names `@napi-rs/canvas`, the installed version and its integrity, the loaded library's SHA-256, package and version, `system` text, the operating system's system, release and version, each group's key and the frames

#### Scenario: A receipt holds no time

- **WHEN** a picture is rendered
- **THEN** its receipt holds no `started_at`, `elapsed_seconds` or `deadline_seconds`, no `digests_path` or `output_path`, no absolute path, and for every group its key and whether the render drew or reused it

#### Scenario: One stage drawn twice

- **WHEN** one stage is rendered twice, the second drawing whole
- **THEN** both receipts hold the same frame digests and the same group keys

#### Scenario: A render that failed

- **WHEN** a render that did not complete left a receipt, which names no text renderer
- **THEN** validation refuses it as a render that did not complete, not as another renderer's

#### Scenario: A picture a browser drew

- **WHEN** a picture's receipt names no canvas, as the receipt of a render by a browser does
- **THEN** validation refuses the picture and asks for it to be rendered again

#### Scenario: A render that reports nothing

- **WHEN** a renderer exits 0 without reporting the frames it drew
- **THEN** the render is refused after its receipt is written
