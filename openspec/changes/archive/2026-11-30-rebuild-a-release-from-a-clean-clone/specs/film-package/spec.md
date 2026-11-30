## ADDED Requirements

### Requirement: The comparison reads a release's assets from the folder it names

`filmkit verify --release DIR` SHALL read each asset that the release manifest names from DIR and hold it to the manifest's size and SHA-256 before any layer is compared; `--release` without a folder SHALL read `build/artifacts/release`. A folder that does not stand SHALL be refused in one line that names it, before any film is decoded.

#### Scenario: Assets kept outside the film

- **WHEN** the release's assets stand only in a folder outside the film's root and the comparison runs with that folder
- **THEN** every layer is compared as it is from the release folder, and no file below the film's root changes

#### Scenario: An asset that differs in the named folder

- **WHEN** one asset in the named folder holds a byte that the manifest's SHA-256 does not
- **THEN** the comparison refuses, naming the asset, and no film is decoded

#### Scenario: No folder named

- **WHEN** the comparison runs with `--release` alone
- **THEN** it reads the assets from `build/artifacts/release`, as before

#### Scenario: A folder that does not stand

- **WHEN** the named folder does not exist
- **THEN** the command refuses in one line that names the folder, and no film is decoded

### Requirement: A comparison asked of a clean clone refuses any other checkout

With `--clean-clone`, `filmkit verify --release` SHALL refuse, before it hashes any file, unless the film's Git checkout has HEAD at a commit that a tag points at, no changed or untracked path, Git's clone entry alone in HEAD's reflog, no run record started before that entry, and, below `build/` but the tool cache, no symbolic link and no file born before the earliest run record started. It SHALL name each failing condition in one line and leave the tool cache to the supply's checks.

#### Scenario: A clone of a tag, built in place

- **WHEN** a film is cloned at its tag, supplied and built in the clone, and the comparison runs there with `--clean-clone`
- **THEN** the checkout is accepted and the records and the comparison follow as without the option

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

### Requirement: The clean-clone check reads the checkout as the supply runs Git

With `--clean-clone`, `filmkit verify --release` SHALL run each Git command of its check in the environment that the requirement "The supply's Git reads only the environment the supply gives it" sets for the supply's Git, so that no Git file or variable of the host decides what the check reads.

#### Scenario: A path that only the host's configuration hides

- **WHEN** the host's global Git configuration names an excludes file that hides an untracked path of the clone
- **THEN** the command refuses in one line that names the path, and no file is hashed

#### Scenario: A path that only the host's own ignore file hides

- **WHEN** the host's `XDG_CONFIG_HOME` holds Git's per-user ignore file, `git/ignore`, which hides an untracked path of the clone
- **THEN** the command refuses in one line that names the path, and no file is hashed

### Requirement: The comparison's whole report is written where it is asked for

With `--report FILE`, `filmkit verify --release` SHALL write to FILE, as JSON, every layer of every edition that the comparison reports and the running engine's version, and with `--clean-clone` the checkout's tags, commit and the clone's address and time, once the comparison ends and before its verdict is judged. A refusal before the comparison SHALL write no report.

#### Scenario: A comparison that passes

- **WHEN** the comparison passes and runs with `--report FILE`
- **THEN** FILE holds every edition's layers and the verdict `pass`, and the command prints the verdict and the release as before

#### Scenario: A comparison that fails

- **WHEN** a rebuilt film fails a layer and the comparison runs with `--report FILE`
- **THEN** FILE holds every layer with the failing one, and the command refuses, naming it

#### Scenario: Records that refuse

- **WHEN** the records refuse and the command runs with `--report FILE`
- **THEN** no report is written

#### Scenario: The report of a clean clone

- **WHEN** the comparison runs with `--clean-clone` and `--report FILE` in a clone made from a forge's address
- **THEN** FILE names the tags at HEAD, the commit, the time the clone was made and that address without any user part

#### Scenario: A report that holds no folder of the host

- **WHEN** the assets are read from a folder named to `--release`, and the clone was made from a folder of the host
- **THEN** FILE names each asset by its name and SHA-256, the clone's address as `local`, and no absolute path

#### Scenario: A report's file that cannot be written

- **WHEN** FILE names a folder, or the nearest folder above it that stands cannot hold it
- **THEN** the command refuses in one line that names FILE, before the records are read, and no report is written

#### Scenario: A report asked without the comparison

- **WHEN** `filmkit verify --report FILE` runs without `--release`
- **THEN** the command refuses in one line that names `--release`, and no report is written
