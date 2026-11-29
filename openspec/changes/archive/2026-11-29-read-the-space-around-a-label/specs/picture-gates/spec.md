## ADDED Requirements

### Requirement: A composition declares what belongs together

A composition MAY declare that a mark and its labels belong together by setting `window.__paintGroup` to one id, a non-empty string, while it paints them and back to `null` after. The headless audits SHALL record the group on each paint as they record its scene and role. The frame audit SHALL report as an error a group that is neither `null` nor a non-empty string. The renderer SHALL draw a paint of a group as any other paint.

#### Scenario: A figure and its caption

- **WHEN** a composition paints a figure's head and its name with `window.__paintGroup` set to `"researcher"`, and a question beside them with it `null`
- **THEN** the head's and the name's paints carry the group `researcher` and the question's paint carries none

#### Scenario: A group that is no id

- **WHEN** a composition sets `window.__paintGroup` to `""` or to a number while it paints
- **THEN** the frame audit reports an error naming the value, and `check-picture` refuses

#### Scenario: The picture keeps its frames

- **WHEN** the same stage is rendered with and without its groups declared
- **THEN** both renders state the same drawn-frame digest

### Requirement: The frame audit reads the space around a label at rest

For each relation whose floor the film declares, the frame audit SHALL read in every frame each run of a scene's name (a label whose whole holds a letter, legible at 3:1) while it and what it is read against stand at rest, each edge moving under 1.5 px/s, for 1 second or more. The report SHALL hold, as `label_spacing`, the floors read and each pair under its floor by its scene, kind and wholes, with its tightest measure, when it first stood at rest and its frames.

#### Scenario: A pair still moving

- **WHEN** two names stand 10 px apart on a row while one of them glides at 30 px/s
- **THEN** the report holds no pair of them

#### Scenario: A film that declares no floors

- **WHEN** a film declares no `[picture.spacing]`
- **THEN** the report's `label_spacing` holds no floor and no pair

### Requirement: The space reading pairs runs and marks by their groups

The space reading SHALL take as a run's group the one its paint declares, or else its registered whole, and as a mark's group the one its paint declares, or else the mark's own; a fill whose outline holds a run's centre is the panel the run is set on and SHALL stand in the run's group, as for touching marks, and a stroked outline round a run SHALL be read as any other mark. The reading SHALL pair two runs, or a run and a mark, of different groups.

#### Scenario: A name and its own mark

- **WHEN** a name and a line stand 1 px apart, painted in one group
- **THEN** the report holds no pair of them

#### Scenario: The lines of one label

- **WHEN** a label painted on two lines registers one whole and declares no group
- **THEN** the report holds no pair of its two lines

#### Scenario: A name on its panel

- **WHEN** a name stands on a filled panel that holds its centre
- **THEN** the report holds no `mark` pair of the name and the panel

#### Scenario: A name in a stroked outline

- **WHEN** a film declares `mark = 0.25` and a name stands 3 px inside a stroked outline painted in no group, for 2 seconds
- **THEN** the report holds a `mark` pair of the name and the outline

### Requirement: The frame audit reads two names on a row and stacked

The frame audit SHALL read as `row` a run's nearest name to its right on its row (box middles within 0.25 em, faces within 5 %, at least 0.5 em apart, the run ending in no joining mark, no lit mark or other text between), by the gap across; and as `stack` its nearest name below, off its row and overlapping it across, whose left, right and centre edges each stand more than 3 px from the run's, nothing lit between, by the clear down; each in em of the smaller face.

#### Scenario: Two names close on a row

- **WHEN** a film declares `row = 1.75` and two names of a 24.6 px face stand level 15.8 px apart for 7 seconds
- **THEN** the report holds a `row` pair with 15.8 px and 0.64 em

#### Scenario: A name stacked over another

- **WHEN** a film declares `stack = 1.0` and a name stands 9.7 px above another of its 29.1 px face for 2 seconds, overlapping it across by 100 px, their edges each more than 3 px apart
- **THEN** the report holds a `stack` pair with 9.7 px and 0.33 em

### Requirement: The frame audit reads a column against its line clear

The frame audit SHALL read as `column` a stacked pair whose two names share a left, right or centre edge within 3 px and one of which is painted on two or more lines, by the clear down over that label's line clear, the least clear between its consecutive lines.

#### Scenario: An item run into the item above

- **WHEN** a film declares `column = 1.5` and a left-aligned label of three lines with 6.4 px between its lines stands 8.3 px under the item above for 2 seconds
- **THEN** the report holds a `column` pair with 8.3 px, the line clear 6.4 px and the ratio 1.3

### Requirement: The frame audit reads a name against a mark

The frame audit SHALL read as `mark` each stroke or fill of a name's scene, of another group, at ink level 40 or more and still, by the distance from its path to the name's box less half its stroke, in em of the name's face, a path that enters the box measuring below zero.

#### Scenario: A name too close to a faded mark

- **WHEN** a film declares `mark = 0.25` and a name of a 29.1 px face stands 0.9 px from a row line at 0.3 opacity and ink level 66 for 3 seconds
- **THEN** the report holds a `mark` pair with 0.9 px, 0.03 em and the line's box

### Requirement: Each space around a label has one rule

Each space around a label SHALL be judged by one rule: boxes that meet by `label_overlap`, a mark the label rules report crossing the label in that frame by the collision rules, two neighbours of a rail on two baselines by the rail rule, and every other pair of the four relations by the space reading. In a film that declares a `mark` floor the space reading SHALL judge the space between a name and a mark, and the frame audit SHALL measure touching marks in a film that declares none.

#### Scenario: A rail's neighbours

- **WHEN** two neighbours of a rail on two baselines stand 20 px apart, one reaching under the other, in a film that declares `stack = 1.0`
- **THEN** the report holds no `stack` pair of them, and the detail audit reports the rail

#### Scenario: A mark floor judges the space a name keeps from a mark

- **WHEN** a name comes within 3 px of a mark's stroke in a film that declares `mark = 0.25`
- **THEN** the frame audit reports the space as a `mark` pair and reports no touching mark

### Requirement: Each run the audits keep by its length lasts by its samples

Each run the audits keep by its length SHALL last a limit when it holds as many samples as the limit makes at the audit's step, SHALL run longer than a limit when it holds more, and SHALL end at a sample of another key and at a gap of one sample. These runs are the space reading's pairs at rest; the frame audit's balance, sparse, vertical, text-layout, empty, blank, bare, dim and thin runs and its underfilled containers; and the mass audit's mass runs.

#### Scenario: A still state of exactly 2 seconds

- **WHEN** a scene's lit box stands still 60 px right of centre for exactly 60 frames at the gate's step of 0.0333333 s and is then centred
- **THEN** the frame audit reports one settled run for that scene

#### Scenario: A sample the audit could not draw

- **WHEN** a scene's lit box stands 500 px left of centre for 0.4 seconds, the frame audit cannot draw the next sample, and the box stands 500 px left for 0.4 seconds more
- **THEN** the frame audit reports no far run

#### Scenario: Speech over an empty picture for exactly its limit

- **WHEN** a scene is spoken over frames holding fewer than two of its firm marks and words for exactly 15 frames at the gate's step, 0.5 seconds
- **THEN** the frame audit reports no speech over an empty picture for that scene, and reports it when the frames are 16

#### Scenario: A pair at rest for exactly 1 second

- **WHEN** a film declares `row = 1.75` and two names of a 24.6 px face stand level 15.8 px apart at rest for exactly 30 frames at the gate's step
- **THEN** the report holds the `row` pair

### Requirement: A film declares its spacing floors

A film MAY declare `[picture.spacing]` in `content/film.toml`: `row` and `stack` in em of the smaller face, `mark` in em of the name's own face and `column` as a ratio to the line clear, each positive and each optional. `check-picture` SHALL pass the declared floors to the frame audit and SHALL refuse each `label_spacing` pair of the edition that no exception names. The loader SHALL refuse a floor that is not positive.

#### Scenario: A pair under the floor refuses

- **WHEN** the frame audit reports a `stack` pair and no exception names it
- **THEN** `check-picture` writes a refused record that names the scene, both wholes, the measure and the floor, and exits with a refusal

#### Scenario: A floor of zero

- **WHEN** a film declares `stack = 0`
- **THEN** the loader refuses the declaration

### Requirement: A film declares the spacing pairs it keeps

A film MAY declare `[[picture.spacing.exceptions]]`, each naming an edition, a scene, a kind, the pair's wholes (for `mark`, the name's alone) and a reason. `check-picture` SHALL record a named pair with the reason, and SHALL refuse an exception that names no pair of its edition. The loader SHALL refuse an exception without a reason, with the wrong number of wholes for its kind, or naming a pair that another names.

#### Scenario: A kept pair

- **WHEN** the film declares a reported `stack` pair for that edition with its reason
- **THEN** `check-picture` records the pair with the reason and passes it

#### Scenario: A kept mark

- **WHEN** the film declares a `mark` exception for one name in one scene of its Chinese edition, and the audit reports that name against two marks
- **THEN** both pairs are recorded with the reason, and the English gate refuses the same pairs

#### Scenario: A stale exception

- **WHEN** an exception names a pair that the edition's report does not hold
- **THEN** `check-picture` refuses and names the stale exception

## MODIFIED Requirements

### Requirement: The frame audit measures how settled text lines up

The frame audit SHALL measure the settled names and marks of the content band in every voiced frame it exercises, and SHALL report per scene each text-layout defect that lasts 1 second or more, with its start, its end, its texts and its measured offsets. It SHALL measure touching marks for a film that declares no `mark` floor in `[picture.spacing]`.

#### Scenario: A row of names on two baselines

- **WHEN** two names of one size stand side by side through 2 seconds of speech with baselines 6 px apart
- **THEN** the audit reports one ragged row for that scene with its start, its end, both texts and both baselines

#### Scenario: A passing misalignment is not reported

- **WHEN** the two names stand on different baselines for half a second and then share one
- **THEN** the audit reports no ragged row

#### Scenario: Lines and columns that do not line up

- **WHEN** the lines of one left-aligned block start 5 px apart, or a line's ink stands 4 px below the ink of the line above it
- **THEN** the audit reports a ragged column or crammed lines for that scene with the texts and the offsets

#### Scenario: Marks at uneven pitch and names that touch marks

- **WHEN** like marks stand at uneven pitch under names at equal gaps, or a name comes within 3 px of a mark's stroke in a film that declares no `mark` floor
- **THEN** the audit reports an uneven pitch or a touching mark, measured on the stroke's points rather than its bounding box

#### Scenario: A heading at the top of a tall card

- **WHEN** a name stands at the top of a card more than three of its lines tall
- **THEN** the audit reports no card-centre finding for it

## REMOVED Requirements

### Requirement: The geometry check records names that stand too close on a row

**Reason**: The frame audit reads the same pairs headless, by the same rule, as the `row` relation of "The frame audit reads two names on a row and stacked", before any stage, and gates them by the floor the film declares in `[picture.spacing]`.

**Migration**: A film that declared `gate_row_gaps = true` declares `row = 1.5` in `[picture.spacing]` for the same pairs; a film that declared none declares no `row` and is judged as before.
