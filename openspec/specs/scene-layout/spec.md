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

One placement function SHALL take a scene's tree, the film's frame, the text measurer and a placer's name, and return a placed box `{x, y, w, h}` for every mark. The library SHALL hold a placer by Yoga and a placer by a constraint solver, and both SHALL place the same tree alike. An unknown placer SHALL be refused. A link SHALL join two placed marks, take no room in the layout, and have their span as its box.

#### Scenario: Both placers place one tree alike

- **WHEN** one tree of marks, rows and columns is placed by Yoga and by the constraint solver
- **THEN** every mark's box is the same for both

#### Scenario: An unknown placer

- **WHEN** the placement names a placer the library does not hold
- **THEN** it is refused

### Requirement: The frame is declared once for the film

The frame SHALL be the palette's `FRAME` — its width, height, axis, centre and margins — or the library's own when a film declares none. A frame with a missing or negative margin SHALL be refused.

#### Scenario: A film's frame

- **WHEN** a film's palette declares a frame with its own margins and axis
- **THEN** every placement of that film's scenes uses that frame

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
