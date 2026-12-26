## REMOVED Requirements

### Requirement: The layout contract has two placers that agree

**Reason**: the trial chose the constraint solver (D-269); the library holds one placer, stated under "The layout contract has one placer, the constraint solver".

**Migration**: a film that set `scene.placer = "yoga"` or `palette.PLACER = "yoga"` sets `"kiwi"` or removes the name; a placement with no placer named places with the constraint solver.

## ADDED Requirements

### Requirement: The layout contract has one placer, the constraint solver

One placement function SHALL take a scene's tree, the film's frame, the text measurer and a placer's name, and return a placed box `{x, y, w, h}` for every mark. The library SHALL hold one placer, by a constraint solver, and SHALL place with it when no placer is named. An unknown placer SHALL be refused. A link SHALL join two placed marks, take no room in the layout, and have their span as its box.

#### Scenario: A tree placed with no placer named

- **WHEN** one tree of marks, rows and columns is placed with the constraint solver and with no placer named
- **THEN** every mark's box is the same for both

#### Scenario: An unknown placer

- **WHEN** the placement names a placer the library does not hold
- **THEN** it is refused, naming the placer and the one the library holds

#### Scenario: Fractional sizes at the bottom margin

- **WHEN** a tree of marks with fractional widths and heights, ending on the bottom margin, is placed
- **THEN** it is placed and every box stands where the sizes and gaps state, within 0.01 px

## MODIFIED Requirements

### Requirement: A margin is crossed only beyond the placer's precision

Every mark SHALL stand within the frame's margins. A mark outside them by more than 0.01 px, the floating-point remainder of a box that ends exactly on a margin, SHALL be refused, naming the mark and its box.

#### Scenario: A mark outside the frame's margins

- **WHEN** a mark is placed whose box crosses a margin of the frame by more than 0.01 px
- **THEN** the placement is refused, naming the mark and its box

#### Scenario: A mark exactly on a margin

- **WHEN** a column whose height exactly fills the frame between its margins stands at the bottom margin and is placed
- **THEN** it is accepted and its last mark ends on the margin within 0.01 px
