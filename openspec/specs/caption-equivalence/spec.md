# caption-equivalence Specification

## Purpose

Give each edition a picture without its captions that is, apart from the captions, the picture with them, and prove that before its films are packaged.

## Requirements

### Requirement: Each edition renders a picture without its captions

`stage-picture-uncaptioned` SHALL stage the composition and timeline of the captioned picture with the timeline's captions replaced by none, in a stage of its own, and `render-picture-uncaptioned` SHALL render it, for every edition, with the captioned picture's renderer settings to its own picture file and receipt. Each stage record and receipt SHALL name its picture, and validation SHALL refuse a receipt read for the other picture.

#### Scenario: The uncaptioned stage

- **WHEN** an edition's uncaptioned picture is staged
- **THEN** its document inlines the captioned document's timeline with no captions, and its record names the uncaptioned picture

#### Scenario: Both editions of the sample

- **WHEN** `render-picture-uncaptioned` runs for each edition of the sample film
- **THEN** each draws its edition's uncaptioned stage to that edition's uncaptioned picture and receipt

#### Scenario: A receipt of the other picture

- **WHEN** the uncaptioned picture is validated with a receipt that names the captioned picture or none
- **THEN** validation refuses and names both pictures

### Requirement: The composition's proof runs before any render

`prove-captions` SHALL run the composition headlessly with and without the captions at every caption's start, middle and end and every half second, and SHALL refuse unless each frame without captions paints the frame with them, in order, less its caption paints: texts painted outside every scene whose letters and digits are a current cue's display text and that the frame's layout names as captions.

#### Scenario: A caption painter that alone reads the captions

- **WHEN** the sample film's composition runs with and without its captions
- **THEN** `prove-captions` passes, every instant matches and every cue is shown at its middle

#### Scenario: A mark drawn from the captions

- **WHEN** a composition also paints a mark outside every scene while a caption shows
- **THEN** `prove-captions` refuses, naming the instant and the mark, and no picture is rendered

### Requirement: Every render waits for a current caption proof

`prove-captions` SHALL write the edition's caption proof record binding the composition, the timeline, the edition's picture values file (`content/<code>/picture.json`) and the engine version, with the band of rows the caption paints cover in the composition's 1,080-row frame and its verdict. `render-draft`, `render-picture`, `render-picture-uncaptioned` and `compare-pictures` SHALL wait for that record and refuse a missing, stale or refused one, naming `prove-captions`.

#### Scenario: The proof record names the band

- **WHEN** `prove-captions` passes on the sample film's edition
- **THEN** its record binds the composition, timeline, picture values file and engine, and names the band the caption paints cover

#### Scenario: A proof of other sources

- **WHEN** the composition or the timeline changes after `prove-captions` passed
- **THEN** a render and `compare-pictures` refuse, naming `prove-captions`

#### Scenario: The edition's picture values changed after the proof

- **WHEN** `content/<code>/picture.json` changes after `prove-captions` passed
- **THEN** a render and `compare-pictures` refuse, naming `prove-captions`

### Requirement: The drawn pictures agree outside the caption band

`compare-pictures` SHALL refuse a frame whose outside-band digest differs between the captioned and the uncaptioned picture, naming the frame, its time and both commands that draw the pictures again. The band rows are the proof's band scaled to the picture's rows, first rounded down and last up. It SHALL refuse a picture whose receipt names other band rows than the proof's for the picture's height, naming that picture's render command. Nothing SHALL decode a picture to compare it.

#### Scenario: Pictures that differ only by their captions

- **WHEN** the two pictures' draws differ only in the rows inside the caption band at every frame
- **THEN** every frame passes and the record states the frames compared and the band rows

#### Scenario: A label missing outside the captions

- **WHEN** the uncaptioned picture's draw lacks a label that the captioned picture shows above the caption band at one frame
- **THEN** `compare-pictures` refuses, naming that frame, its time, and `render-picture` and `render-picture-uncaptioned` for the edition

#### Scenario: A band scaled to the picture

- **WHEN** the proof reports a band in the composition's 1,080-row frame and the picture is 2,160 rows tall
- **THEN** the renderer is given the band scaled to the picture's rows and its digests divide the frame at those rows

#### Scenario: A picture drawn with another band

- **WHEN** a picture's receipt names band rows other than the proof's for its height
- **THEN** `compare-pictures` refuses, naming the picture and its render command

### Requirement: Packaging waits for a current passing comparison of the drawn digests

`package-film` SHALL refuse an edition until both pictures validate and its equivalence record passes and binds the current composition, timeline, engine, caption proof and both pictures' files, receipts, stage documents and digests.

#### Scenario: A picture rendered again after its comparison

- **WHEN** the uncaptioned picture changes after `compare-pictures` passed
- **THEN** packaging refuses and asks for `compare-pictures`

#### Scenario: A proof written again after the comparison

- **WHEN** the caption proof changes after `compare-pictures` passed
- **THEN** packaging refuses and asks for `compare-pictures`

### Requirement: No picture changes for one frame in its caption band

`compare-pictures` SHALL refuse, in each picture, a frame that is neither the first nor the last whose inside-band digest differs from both its neighbours' while those two are equal.

#### Scenario: A captioned frame drawn wrong alone

- **WHEN** the captioned picture's inside-band digest at one frame differs from its two neighbours, which are equal
- **THEN** `compare-pictures` refuses, naming that frame, its time, the captioned picture and `render-picture` for the edition

#### Scenario: An uncaptioned frame drawn wrong alone

- **WHEN** the uncaptioned picture's inside-band digest at one frame differs from its two neighbours, which are equal
- **THEN** `compare-pictures` refuses, naming that frame, its time, the uncaptioned picture and `render-picture-uncaptioned` for the edition

#### Scenario: A caption that appears and leaves

- **WHEN** a caption appears at one frame and leaves at a later one
- **THEN** the caption band passes

#### Scenario: Two frames differ together

- **WHEN** a frame and its next differ from each other inside the band
- **THEN** neither is refused by the rule, since neither differs from both its neighbours while they are equal

### Requirement: A refusal names the command that draws the picture again

When `compare-pictures` refuses a frame, its record SHALL list each refused frame with its frame number, its time and the picture or pictures whose draw is to be made again, and the refusal SHALL name the command that draws each such picture again.

#### Scenario: A frame of the uncaptioned picture

- **WHEN** the uncaptioned picture's draw differs inside the band at one frame
- **THEN** `compare-pictures`'s refusal names `render-picture-uncaptioned` for the edition

### Requirement: The caption band covers the ink the captions' faces can paint

The band `prove-captions` writes SHALL cover every row the caption paints' faces can paint at their baselines: a caption text in a face the text-metrics table declares has the vertical box of that face's ink metrics, placed by its em square, so a face whose glyphs reach below the middle-baseline estimate widens the band. `compare-pictures` SHALL accept a picture whose captions paint only rows inside that band.

#### Scenario: A face whose ink falls below the estimate

- **WHEN** a caption in a declared face has glyphs whose ink reaches 0.66 em below its middle baseline
- **THEN** the proof's band covers those rows, and a picture whose captions paint only inside them passes `compare-pictures`
