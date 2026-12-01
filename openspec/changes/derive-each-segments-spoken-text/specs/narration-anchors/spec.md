## MODIFIED Requirements

### Requirement: Script edits work on the anchored thoughts

`filmkit edit` SHALL apply each edit to a segment's `anchored_groups` when it holds them and fill its `utterance_groups` and text from them. Retakes SHALL follow the plain thoughts, and an edit that changes only marks SHALL be written. Nothing SHALL be written unless every edit of every edition applies: no script, cast, readings file or declaration. The report SHALL name, each kind apart, every anchor removed, whose words changed, moved, moved by rank, or moved to another thought.

#### Scenario: A refused edit among several

- **WHEN** an edits file holds three replacements and the third is refused
- **THEN** no script, cast, readings file or declaration is written

#### Scenario: An edit of marks alone

- **WHEN** an edits file adds an anchor to a thought that holds a retake
- **THEN** the script is written with the new anchor, and the retake stays bound to its thought

### Requirement: Script edits mark and unmark words

An `anchor` edit SHALL name a thought, a span of units of the thought's text, the id, and the words it expects there. It SHALL place the open mark immediately before the span's first unit and the close mark immediately after its last, and SHALL be refused when the span's units differ from those of the expected words or the id is already marked in the segment. An `unanchor` edit SHALL remove an id's marks from a segment and SHALL be refused when the segment marks no such id.

#### Scenario: Words that are not where the edit says

- **WHEN** an `anchor` edit names a span whose units are not those of its expected words
- **THEN** script_edits refuses and names the thought, the span and both sets of words

#### Scenario: A span with marks inside it

- **WHEN** an `anchor` edit marks the units of 工作计划临时约定 in a thought that says 工作计划、临时约定，再往下
- **THEN** the thought holds `{plans}工作计划、临时约定{/plans}，再往下`

#### Scenario: The first anchor of a segment

- **WHEN** an `anchor` edit marks 有先后 in a segment that holds no `anchored_groups`
- **THEN** the segment gains `anchored_groups` equal to its utterance groups with that one anchor marked, and its `utterance_groups` and text keep their bytes
