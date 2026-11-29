## MODIFIED Requirements

### Requirement: No copy of a script's narration is kept beside it

The engine SHALL neither write nor read a narration text kept beside an edition's script; every step that needs the narration SHALL read it from the script. A film that still keeps `content/<code>/narration.md` SHALL be refused at load and told to remove it.

#### Scenario: A script edited

- **WHEN** `filmkit edit` applies an edit to the Chinese script
- **THEN** it writes the Chinese sources that the edit changes, among the script, the cast, the readings and the declaration, and no narration text beside the script

#### Scenario: A narration verified

- **WHEN** the verifier binds an edition's narration
- **THEN** it reads the script's texts and compares no file of narration text with them
