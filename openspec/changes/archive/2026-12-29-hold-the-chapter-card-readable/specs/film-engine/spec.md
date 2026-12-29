## ADDED Requirements

### Requirement: A film declares its picture values

A film's `[picture]` declaration SHALL state the chapter card's full-opacity hold as
`chapter_hold`, in seconds from 0.2 to 5, 1.0 where the declaration names none. The engine SHALL
hand it to the page as `film.picture.chapter_hold` with the edition's other picture values.

#### Scenario: A film without chapter_hold

- **WHEN** a film's `[picture]` names no `chapter_hold`
- **THEN** its films declare `film.picture.chapter_hold` 1.0

### Requirement: A chapter's first segment starts its picture where the card's hold needs it

The timeline SHALL start the picture of a segment whose gap kind is `chapter` `lead = max(0,
min(gap − 0.5, max(0.6 × gap, chapter_hold + 0.85)))` seconds before its voice, so that the
outgoing scene keeps its 0.5 s fade tail and the picture never starts after its voice. A segment
with any other gap kind SHALL start `0.6 × gap` before its voice, as before.

#### Scenario: A chapter gap that affords the hold

- **WHEN** the chapter gap is 2.5 s and the film declares `chapter_hold = 1.0`
- **THEN** the chapter's first segment starts 1.85 s before its first word, the card is fully
  opaque for 1.0 s, and the first scene begins 0.1 s after the card starts to leave

### Requirement: The check refuses a chapter pause that cannot afford the card's hold

`filmkit check` SHALL ask the question `chapter-pause`: for each edition with more than one
chapter whose script loads, a `designed_pauses.chapter` shorter than `chapter_hold + 1.35`
seconds SHALL be a finding that names the edition, the declared pause, the declared hold and the
least chapter pause. An edition of one chapter has no chapter boundary to pause at and SHALL
report no finding.

#### Scenario: A chapter pause under the least pause

- **WHEN** a film declares `chapter_hold = 1.0` and a chapter pause of 2.0 s
- **THEN** `filmkit check` exits 1 with a finding of `chapter-pause` naming the edition, 2.0, 1.0
  and 2.35 s

#### Scenario: The sample film

- **WHEN** `filmkit check` runs on the sample film, which declares `chapter_hold = 0.6` s
  and chapter pauses of 2.0 s and 2.5 s
- **THEN** `chapter-pause` reports no finding
