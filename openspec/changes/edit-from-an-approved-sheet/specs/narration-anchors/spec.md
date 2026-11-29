## MODIFIED Requirements

### Requirement: Script edits work on the anchored thoughts

`filmkit edit` SHALL apply each edit to a segment's `anchored_groups` when it holds them and fill its `utterance_groups`, text and spoken text from them. Retakes SHALL follow the plain thoughts, and an edit that changes only marks SHALL be written. Nothing SHALL be written unless every edit of every edition applies: no script, cast, readings file or declaration. The report SHALL name, each kind apart, every anchor removed, whose words changed, moved, moved by rank, or moved to another thought.

#### Scenario: A refused edit among several

- **WHEN** an edits file holds three replacements and the third is refused
- **THEN** no script, cast, readings file or declaration is written

#### Scenario: An edit of marks alone

- **WHEN** an edits file adds an anchor to a thought that holds a retake
- **THEN** the script is written with the new anchor, and the retake stays bound to its thought
