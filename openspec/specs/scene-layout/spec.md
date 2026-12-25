# scene-layout Specification

## Purpose

Let a film declare a scene's marks, relations and words with no typed coordinate, and let one layout contract place them, whichever placer runs, inside the composed script the gates already read.

## Requirements

### Requirement: A scene is declared as marks, relations and words

A scene SHALL be declared as a tree of marks and groups: a mark is a node `{id, kind, ...props}` sized by its kind, a group is a `row` or a `column` of nodes with a `gap` and a cross-axis alignment (`start`, `center` or `end`). The declaration SHALL type no coordinate. The root SHALL be centred on the frame's axis and stand at the top margin, the frame's centre or the bottom margin as its `y` names. Every mark SHALL stand within the frame's margins; a mark outside them SHALL be refused.

#### Scenario: A row lays its marks out with a gap

- **WHEN** a row of a note and a box is placed with a gap of 20 and top alignment
- **THEN** the box starts 20 px after the note's right edge and both share the row's top

#### Scenario: A mark outside the frame's margins

- **WHEN** a mark is placed whose box crosses a margin of the frame
- **THEN** the placement is refused, naming the mark and its box

#### Scenario: A malformed tree

- **WHEN** a mark names a kind no module registered, a gap below 0, or an alignment other than start, center or end
- **THEN** the placement is refused

### Requirement: A film registers its own mark kinds

A film SHALL be able to register a mark kind with a measure and a draw. The measure SHALL state the mark's intrinsic box given the text measurer and the widest line the mark may take; the draw SHALL receive the placed box and paint the mark into it, never at a coordinate of its own. Registering a kind that is already registered SHALL be refused.

#### Scenario: A film's own kind

- **WHEN** a film registers a kind whose measure states a square and whose draw paints a dot in the box
- **THEN** the layout places the square and the dot is painted at the box's centre

### Requirement: The layout contract has two placers that agree

One placement function SHALL take a scene's tree, the film's frame, the text measurer and a placer's name, and return a placed box `{x, y, w, h}` for every mark. The library SHALL hold a placer by Yoga and a placer by a constraint solver, and both SHALL place the same tree alike within 0.01 px, the rounding of Yoga's 32-bit arithmetic. An unknown placer SHALL be refused. A link SHALL join two placed marks, take no room in the layout, and have their span as its box.

#### Scenario: Both placers place one tree alike

- **WHEN** one tree of marks, rows and columns is placed by Yoga and by the constraint solver
- **THEN** every mark's box is the same for both within 0.01 px

#### Scenario: Fractional sizes at the bottom margin

- **WHEN** a tree of marks with fractional widths and heights, ending on the bottom margin, is placed by either placer
- **THEN** both place it and every box is the same for both within 0.01 px

#### Scenario: An unknown placer

- **WHEN** the placement names a placer the library does not hold, a name such as `toString` among them
- **THEN** it is refused

### Requirement: The frame is declared once for the film

The frame SHALL be the palette's `FRAME` — its width, height, axis, centre and margins — or the library's own when a film declares none. A frame a film declares SHALL state its width, height, axis, centre and each of its four margins; a missing field or a negative margin SHALL be refused.

#### Scenario: A film's frame

- **WHEN** a film's palette declares a frame with its own margins and axis
- **THEN** every placement of that film's scenes uses that frame

#### Scenario: A frame with a missing margin

- **WHEN** a film's palette declares a frame whose margins lack a side, or whose margin is negative
- **THEN** the frame is refused

### Requirement: A declared scene runs in the composed script

The scene registry SHALL accept a declared scene as it accepts a hand-written one. A declared scene SHALL place each stage at the first draw of that stage and keep the boxes for that stage and edition, and SHALL open and close each stage by `stageIn` and `stageOut` on the scene's anchors. A composed script SHALL instantiate a placer whose runtime loads asynchronously synchronously from its bytes.

#### Scenario: A composed film draws a declared scene

- **WHEN** a film whose scene is declared is composed and drawn on the headless composition
- **THEN** the layout record holds the scene's texts with `placed` true and the whole text

### Requirement: Declared scenes draw through the library's primitives

A declared scene SHALL draw its marks through the library's text, stroke, fill and shape primitives, so that its layout records are those of a hand-written scene: a placed name states its whole text and is read as placed. No gate SHALL change for a declared scene, and a hand-written scene SHALL stay valid beside one.

#### Scenario: A hand-written scene beside a declared one

- **WHEN** a film registers one declared scene and one hand-written scene
- **THEN** the playback, the gates and the proofs read them alike

### Requirement: A margin is crossed only beyond the placer's precision

Every mark SHALL stand within the frame's margins. A mark outside them by more than 0.01 px, the rounding of Yoga's 32-bit arithmetic, SHALL be refused, naming the mark and its box.

#### Scenario: A mark outside the frame's margins

- **WHEN** a mark is placed whose box crosses a margin of the frame by more than 0.01 px
- **THEN** the placement is refused, naming the mark and its box

#### Scenario: A mark exactly on a margin

- **WHEN** a column whose height exactly fills the frame between its margins stands at the bottom margin and is placed by either placer
- **THEN** it is accepted and its last mark ends on the margin within 0.01 px

### Requirement: A tree names each mark once and its gaps are numbers

A group's `gap` SHALL be a finite number at least 0, and a mark's or group's id SHALL be unique in the tree. A gap that is not such a number, or a second mark or group with an id already named, SHALL be refused.

#### Scenario: A gap that is not a number and a repeated id

- **WHEN** a row names a gap that is a string or a boolean, or two marks in one tree name the same id
- **THEN** the placement is refused

### Requirement: A link names two placed marks and a kind a module registered

A link whose `from` or `to` is not a placed mark — an unknown id, or a group's id — SHALL be refused, naming the link and the id. A link whose id is already held by a mark or another link SHALL be refused. A link's kind SHALL be a mark kind a module registered; an unregistered kind SHALL be refused, naming the link and the kind.

#### Scenario: A link that names a group, an unknown mark or a taken id

- **WHEN** a link's `from` or `to` is a group's id or an unknown id, its id equals a mark's id or another link's id, or its kind is not registered
- **THEN** the placement or the draw is refused, naming the link and the id or the kind

### Requirement: A declared scene draws as a hand-written scene does

A declared scene SHALL take the playback's scene alpha as its third argument and multiply every mark's alpha by it. It SHALL place a stage for the drawing context that draws it; boxes placed while a measuring pass runs SHALL NOT be used for the drawn frames. Its stage list and each stage's tree SHALL be the same at every `t`; only its anchors, times and appearance may depend on `t`.

#### Scenario: A declared scene drawn in a measuring pass and then for real

- **WHEN** a declared scene's stage is drawn under a measuring context whose text widths are estimates and then under the drawing context with real widths
- **THEN** the drawn frame's boxes are placed from the real widths

#### Scenario: A declared scene fades with its scene

- **WHEN** the playback draws a declared scene with a scene alpha below 1
- **THEN** the marks' alpha is the mark's own times the scene alpha times the stage's `q`

### Requirement: The audits and the renderer take the placer from FILMKIT_PLACER

When `FILMKIT_PLACER` names a placer, the composition's window SHALL carry it as `__placer` in the headless composition, the native canvas and the geometry check's page; unset or empty SHALL leave the window without it.

#### Scenario: A named placer reaches the window

- **WHEN** the engine opens a composition with `FILMKIT_PLACER` set to a placer's name
- **THEN** the composition's window holds that name as `__placer`

#### Scenario: No variable

- **WHEN** `FILMKIT_PLACER` is unset or empty
- **THEN** the composition's window holds no `__placer`
