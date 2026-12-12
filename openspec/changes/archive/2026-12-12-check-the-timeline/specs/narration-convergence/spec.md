## ADDED Requirements

### Requirement: An alignment's timeline is ordered

For every item of an alignment in order, the selection SHALL require a finite start and end, an end not before
its start, a start not before the previous item's start, and a start not before the previous item's end. It
SHALL refuse an alignment that breaks one of these, naming the item and the property, before the soundtrack
places the take or the captions time the cues. A span whose start and end are equal SHALL stand.

#### Scenario: A timeline that runs backwards

- **WHEN** an alignment's third item starts before its second item's start
- **THEN** the selection refuses it, naming item 3 and the start that precedes the previous start

#### Scenario: A span that begins before the previous item ends

- **WHEN** an alignment's fifth item starts before its fourth item's end
- **THEN** the selection refuses it, naming item 5 and the overlap

#### Scenario: A span that ends before it starts

- **WHEN** an alignment's item ends before it starts
- **THEN** the selection refuses it, naming the item

#### Scenario: A time that is not finite

- **WHEN** an alignment's item holds a start or end that is not a finite number
- **THEN** the selection refuses it, naming the item and the field

#### Scenario: A zero-length span stands

- **WHEN** an alignment's item for a word the aligner could not place has its start and end equal, as 3,884
  items of the three films' caches do
- **THEN** the selection passes the alignment, since no consumer reads a word's own width

#### Scenario: The films' caches pass

- **WHEN** the selection checks the 1,269 alignment records the three films' caches hold
- **THEN** every one passes and no film's output changes
