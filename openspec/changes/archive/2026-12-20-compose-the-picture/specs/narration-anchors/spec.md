# narration-anchors Delta

## MODIFIED Requirements

### Requirement: The check before narration names what it could not judge

A scene that throws while the check before narration draws it SHALL be named as not judged with its error and the ids it read before it threw, and a composition that does not load SHALL be named as not judged for its whole edition with its error's one line, whether or not the film marks anchors; neither SHALL stop the narration, and the check's answer SHALL then say not judged, not pass. A check whose tool or packages are missing SHALL refuse, naming the reason.

#### Scenario: A scene that throws for another reason

- **WHEN** a scene throws `Missing spoken cue` while the check draws it
- **THEN** the check names the scene, the error and the ids it read before, refuses nothing for its error, and the narration goes on; an unmarked id that the scene read before it threw is refused

#### Scenario: A composition that does not load

- **WHEN** the film's composition throws as it loads, in a film whose scripts mark anchors
- **THEN** the check names the edition as not judged with the error's one line, its answer says not judged, and the narration goes on

#### Scenario: Packages that are missing

- **WHEN** the film's Node packages are missing
- **THEN** narration refuses before any model loads and names the reason
