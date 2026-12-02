## MODIFIED Requirements

### Requirement: A change of anchors alone keeps the soundtrack

`assemble` SHALL adopt a script whose segments differ from the timeline's only in `anchored_groups` and in caption fields: it SHALL give each timeline segment the script's `anchored_groups`, or none where the script holds none, with the `anchors` they take from the timeline's words, and the soundtrack, the words and the selection SHALL keep their bytes. A changed word SHALL still be refused, as a stale narration.

#### Scenario: An anchor added to a narrated edition

- **WHEN** an anchor is added to a segment of an edition whose soundtrack is assembled, `assemble` runs and the edition is staged
- **THEN** the timeline's segment holds the script's `anchored_groups` and the anchor's times, the soundtrack's SHA-256 is unchanged, and `stage-picture` accepts the timeline as following its script

#### Scenario: Anchors removed from a segment

- **WHEN** a script drops a segment's `anchored_groups` and `assemble` runs
- **THEN** the timeline's segment holds no `anchored_groups`, and `stage-picture` accepts the timeline

#### Scenario: A word changed with an anchor

- **WHEN** a script changes a word of a thought besides its marks
- **THEN** `filmkit build all` runs no node and names `filmkit narrate` with the edition
