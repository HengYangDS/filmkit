## MODIFIED Requirements

### Requirement: The supply fetches the pinned source at its commit

`filmkit supply` SHALL fetch with Git, from the repository the film's source manifest names, each member document at the pinned commit and no other document, place each at its path below `build/runtime/tool-cache/source/<commit>/`, and then write beside that folder the receipt `<commit>.json`, each member's SHA-256 as fetched, and refuse in one line what it cannot fetch. The part `source`, named alone (`filmkit supply source`), SHALL supply the source alone.

#### Scenario: The source fetched

- **WHEN** `filmkit supply source` runs for a manifest that pins 17 documents of a repository at one commit
- **THEN** the 17 documents stand at their paths below that commit's folder with the bytes the commit holds, the receipt states each one's SHA-256, no other document of the commit is fetched, and no browser build, dictionary or model is installed

#### Scenario: A source in place

- **WHEN** the supply runs again where the receipt names the manifest's repository, commit and members and every document holds the SHA-256 its receipt states
- **THEN** it reaches no network for the source and reports it kept

#### Scenario: The manifest moves

- **WHEN** the manifest pins another commit and the supply runs
- **THEN** that commit's documents and receipt are placed, and the former commit's folder and receipt are removed

#### Scenario: A member the commit does not hold

- **WHEN** the manifest names a path that the pinned commit does not hold
- **THEN** the supply exits 1 with one line that names the repository, the commit and the path

#### Scenario: A commit the repository does not give

- **WHEN** the repository the manifest names does not give the commit it pins
- **THEN** the supply exits 1 with one line that names the repository and the commit

#### Scenario: A path outside its folder

- **WHEN** a member's path is absolute or climbs out of the commit's folder
- **THEN** the supply exits 1 with one line that names the repository, the commit and the path, and writes nothing

#### Scenario: A repository that does not answer

- **WHEN** the repository cannot be reached
- **THEN** the supply exits 1 with one line that names the repository and the commit, and no prompt waits for an answer
