## ADDED Requirements

### Requirement: A film's engine pins follow the release record at the tag

`filmkit adopt TAG` SHALL write a film's engine pins to the release record at `TAG`: the tag the
film pins in `pyproject.toml`, and each npm package the record names at the record's version in
`package.json`, adding to `devDependencies` one the film declares under neither `dependencies`
nor `devDependencies`. It SHALL write no lock and run no other tool, and `--dry-run` SHALL write
nothing.

#### Scenario: A film adopts a release

- **WHEN** a film pinned at `v0.45.0` adopts `v0.48.0`, whose record names npm packages at other versions
- **THEN** `pyproject.toml` pins `v0.48.0`, `package.json` declares the record's npm versions, and `uv.lock` and `package-lock.json` are untouched

#### Scenario: A package the film does not declare

- **WHEN** the film's `package.json` declares under neither `dependencies` nor `devDependencies` a package the record names
- **THEN** adopt adds it to `devDependencies` at the record's version

#### Scenario: A dry run

- **WHEN** `filmkit adopt v0.48.0 --dry-run` runs
- **THEN** it reports the changes and writes no file

### Requirement: The record is read at the tag from the repository the film pins

`filmkit adopt TAG` SHALL read the release record `src/filmkit/released.json` at the tag `TAG`,
of the form `vX.Y.Z`, over the engine's Git runner, from the repository the film's
`pyproject.toml` names in `[tool.uv.sources].filmkit.git`.

#### Scenario: A film already at the release

- **WHEN** the film's tag and npm packages already state the release's versions
- **THEN** adopt reports no change

### Requirement: A film's root documents state the adopted versions

`filmkit adopt TAG` SHALL write each version `NOTICE`, `README.md` and `CONTRIBUTING.md` state
for a package whose adopted version is known from the record (filmkit at the tag's version, the
record's npm packages and Python runtime) or from the film's manifest, in the stated form the
check's `documents` question reads.

#### Scenario: A document version of a film's own tool

- **WHEN** `NOTICE` states another version of a package the film's `package.json` holds than the manifest's
- **THEN** adopt writes the manifest's version

#### Scenario: A document naming an engine package at another version

- **WHEN** `NOTICE` states filmkit at another version than the tag, or the record's npm packages at other versions
- **THEN** adopt writes the adopted versions

### Requirement: The adopt verb refuses what the record cannot supply

`filmkit adopt` SHALL refuse in one line, writing nothing, a tag of another form than `vX.Y.Z`,
a `pyproject.toml` that pins the engine by no one-line `{ git, tag }` source, an engine repository
that holds no such tag or record, a record that states no versions, and a film without
`package.json`.

#### Scenario: A tag the engine repository does not hold

- **WHEN** the engine repository holds no tag `v9.9.9`
- **THEN** adopt refuses in one line naming the tag and the repository, and writes nothing

#### Scenario: A pin that is not a tagged one-line source

- **WHEN** `pyproject.toml` pins filmkit by a branch or writes the source across lines
- **THEN** adopt refuses in one line and writes nothing

#### Scenario: A record that states no versions

- **WHEN** the record at the tag is not JSON of the record's shape
- **THEN** adopt refuses in one line naming the record and the tag, and writes nothing

#### Scenario: A film without an npm manifest

- **WHEN** the film holds no `package.json` at its root
- **THEN** adopt refuses in one line and writes nothing
