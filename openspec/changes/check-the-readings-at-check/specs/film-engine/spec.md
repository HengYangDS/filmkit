## MODIFIED Requirements

### Requirement: A film declares its parameters

A film SHALL declare, in one declaration, its file prefix, author, delivery folder, entry page, source manifest, its editions with each one's summary and caption terms, its picture's fonts, the pronunciation provenance its editions share, and its review prompt, floors and scored dimensions. The engine SHALL refuse an invalid or incomplete declaration before any work, naming each failing field with any key an earlier release renamed or withdrew; a cover may be absent until the engine paints it.

#### Scenario: An invalid declaration refuses before work

- **WHEN** the declaration names no edition, names a font or another file that is missing other than a cover, gives a malformed file prefix or a review floor outside 0 to 100
- **THEN** the engine refuses when it loads, before any synthesis, and names each failing field

#### Scenario: Two problems of different kinds

- **WHEN** the declaration still names its delivery folder by the key an earlier release used and gives a malformed file prefix
- **THEN** one refusal names the renamed key and the file prefix, and the folder the renamed key carries is not reported as missing

#### Scenario: Missing files and a player page together

- **WHEN** a declaration whose fields load leaves an edition's script missing from its folder, and an edition's folder still holds a player page
- **THEN** one refusal names both

#### Scenario: The declared fonts are staged in their declared order

- **WHEN** the engine stages a film's picture
- **THEN** the stage holds each declared font, and no other font, below `fonts/` in the declared order

#### Scenario: The listening plan takes the film's own readings

- **WHEN** the listening plan is derived for an edition whose folder holds its readings
- **THEN** each English heteronym occurrence takes the part of speech the edition's readings record for it
- **AND** an occurrence the readings record no part of speech for, or a recorded one that names no heteronym occurrence, refuses the plan, which names every gap of every edition at once, before it writes
