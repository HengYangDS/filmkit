## ADDED Requirements

### Requirement: A segment's spoken text is derived where it is read

Every reader of a segment's spoken text SHALL derive it from the segment's text through its edition's pronunciation, and no script SHALL state it. Every timeline SHALL hold each segment's spoken text right after its text.

#### Scenario: A rule added to a pronunciation alone

- **WHEN** the English pronunciation gains the name rule that respells "rebuild" as "re-build", a word of segments 02 and 04, and no script is written
- **THEN** the narration's plan gives segments 02 and 04 the respelled spoken text and refuses no segment

#### Scenario: A script that states a spoken text

- **WHEN** segment 02 of `content/en/film-script.json` states `spoken_text`
- **THEN** the loader refuses it, naming the script, segment 02, `spoken_text` and `filmkit edit --successors`, beside the declaration's other problems

#### Scenario: The timeline after the stated texts are removed

- **WHEN** a film whose scripts state each segment's current spoken text runs `filmkit edit --successors` and assembles an edition again from the same takes
- **THEN** each timeline segment holds `spoken_text` right after `text`, and the timeline keeps its bytes

#### Scenario: The timeline the checks derive

- **WHEN** the checks derive the English timeline after the rule that respells "rebuild"
- **THEN** segments 02 and 04 hold the respelled spoken text right after their text
