## MODIFIED Requirements

### Requirement: A run of the standing key leaves its bytes and makes again a removed output

Where the standing record passed and every output stood as it states when a run of its key opened, the run SHALL fail where it leaves other bytes in that key's folder or removes one of those outputs, naming each place. Where an output was removed or changed since, the run SHALL make it again in that folder.

#### Scenario: Other bytes in the standing key's folder

- **WHEN** every output stands as the passing standing record states it, and a run of that record's key leaves there a file that the record does not state
- **THEN** the run fails, naming the file

#### Scenario: An output the run of the standing key removes

- **WHEN** every output stands as the passing standing record states it, and a run of that record's key removes one of them
- **THEN** the run fails, naming the removed output's place

#### Scenario: An output removed from its key's folder

- **WHEN** the picture of `render-picture-uncaptioned:zh` is removed from its standing record's key folder, as a refusal of `compare-pictures` asks, and `filmkit build render-picture-uncaptioned:zh` runs
- **THEN** the render writes the picture again in that folder, its run passes, and `compare-pictures:zh` is stale
