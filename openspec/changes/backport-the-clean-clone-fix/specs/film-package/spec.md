## MODIFIED Requirements

### Requirement: A comparison asked of a clean clone refuses any other checkout

With `--clean-clone`, `filmkit verify --release` SHALL refuse, before it hashes any file, unless the film's Git checkout has HEAD at a commit that a tag points at, no changed or untracked path, Git's clone entry alone in HEAD's reflog, no run record started before that entry, and, below `build/` but the tool cache, no symbolic link and no file last changed before the earliest run record started. It SHALL name each failing condition in one line and leave the tool cache to the supply's checks.

#### Scenario: A clone of a tag, built in place

- **WHEN** a film is cloned at its tag, supplied and built in the clone, and the comparison runs there with `--clean-clone`
- **THEN** the checkout is accepted and the records and the comparison follow as without the option

#### Scenario: A copy the build places with its source's times

- **WHEN** a clean clone is built in place and the build copies a tracked file of the clone below `build/` with its source's modification and birth times, which are earlier than the earliest run record's start
- **THEN** the checkout is accepted

#### Scenario: A tool cache copied before the supply

- **WHEN** the clone's tool cache was copied from another checkout before its supply
- **THEN** the checkout is accepted

#### Scenario: A tracked file edited after the clone

- **WHEN** a tracked file of the clone is edited after the clone was made
- **THEN** the command refuses in one line that names the path, and no file is hashed

#### Scenario: A run record copied into the clone

- **WHEN** a run record that started before the clone was made stands below `build/evidence/records/`
- **THEN** the command refuses in one line that names the record, and no file is hashed

#### Scenario: Takes copied into the clone before its first run

- **WHEN** a narration folder is copied into the clone's `build/` before its first run, and the film is then narrated and built there
- **THEN** the command refuses in one line that names a copied file, and no file is hashed

#### Scenario: A folder or a take linked into the clone

- **WHEN** a symbolic link to a folder or to a file stands below the clone's `build/` outside the tool cache, made before or after the first run
- **THEN** the command refuses in one line that names the link and its target, and no file is hashed

#### Scenario: A checkout that Git did not clone at this commit

- **WHEN** the film's checkout is a worktree, or HEAD's reflog holds an entry besides the clone's
- **THEN** the command refuses in one line that names HEAD's reflog

#### Scenario: A commit that no tag points at

- **WHEN** no tag points at the clone's HEAD
- **THEN** the command refuses in one line that names the commit

#### Scenario: The option without the comparison

- **WHEN** `filmkit verify --clean-clone` runs without `--release`
- **THEN** the command refuses in one line that names `--release`, and nothing is hashed
