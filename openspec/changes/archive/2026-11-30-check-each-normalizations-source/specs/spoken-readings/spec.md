## MODIFIED Requirements

### Requirement: The declaration holds the pronunciation provenance that every edition shares

The schema version, the control boundary, the acceptance criteria and each source that more than one edition cites SHALL stand once, in the declaration's `[pronunciation]` table, and SHALL bind no recording. The source that a target or a normalization rule cites SHALL be found in its own edition's pronunciation or in that table, or the pronunciation SHALL be refused, naming each such target and rule with its source at once, and the readings check SHALL name the refusal under that edition alone.

#### Scenario: The shared provenance edited

- **WHEN** the acceptance criteria in the declaration's `[pronunciation]` table change
- **THEN** no recording's request changes

#### Scenario: A source cited by no list

- **WHEN** an English target cites `cmudict` and neither the English pronunciation nor the declaration's table lists it
- **THEN** the readings check refuses before narration, naming the target and the source

#### Scenario: A rule's source cited by no list

- **WHEN** the Chinese pronunciation's homophone rule that respells 去重 as 去虫 cites `measured-misreading`, and neither the Chinese pronunciation nor the declaration's table lists it
- **THEN** the readings check refuses before narration, naming the file, 去重, 去虫 and `measured-misreading`

#### Scenario: A rule's source in the shared table

- **WHEN** the Chinese rule that respells 行情 as 航情 cites `previous-film-normalization`, which the declaration's table lists and the Chinese pronunciation does not
- **THEN** the readings check accepts the rule

#### Scenario: A target and a rule cited by no list

- **WHEN** the Chinese pronunciation holds a target and a rule that each cite a source that no list holds
- **THEN** one refusal names both, the target first, each with its source

#### Scenario: A refused pronunciation in a film that declares terms

- **WHEN** the film declares a term in `[[narration.terms]]`, and a Chinese rule cites a source that no list holds
- **THEN** the check's question `readings` names the refusal once, under `zh`, and the check reaches its verdict
