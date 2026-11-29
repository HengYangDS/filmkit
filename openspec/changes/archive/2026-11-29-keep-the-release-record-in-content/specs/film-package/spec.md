## MODIFIED Requirements

### Requirement: A release record is written from the reviewed, delivered build

`filmkit release` SHALL write the release manifest and stage every asset it names, under its release name, with the checksums file. It SHALL do so only from a build whose bound inputs the film verifier accepts, whose staged pictures are current, whose recorded reviews cover its current films, and whose members the film's own delivery folder holds. The first refusal SHALL stop it before any file is written.

#### Scenario: A reviewed and delivered build

- **WHEN** both editions are reviewed and delivered to the film's own folder, and the command runs
- **THEN** the release folder holds exactly every edition's films, captions, transcript, cover and review and the checksums file, each with the bytes the manifest records
- **AND** the manifest loads as a release manifest and states the film's version

#### Scenario: A bound input that moved

- **WHEN** an edition's soundtrack differs from the one its assembly record names
- **THEN** the command refuses in one line as the verifier words it, and no file changes

#### Scenario: A stale uncaptioned stage

- **WHEN** an edition's uncaptioned picture was derived and its staged document differs from the one its sources stage now
- **THEN** the command refuses in one line that names the edition and the uncaptioned picture, and no file changes

#### Scenario: An edition without a recorded review

- **WHEN** an edition has no production review record
- **THEN** the command refuses in one line that names the record, and no file changes

#### Scenario: A tracked manifest that is none

- **WHEN** `content/release.json` exists and cannot be read as a release manifest
- **THEN** the command refuses in one line that names the file, and no file changes

#### Scenario: A dry run

- **WHEN** the command runs with `--dry-run` on a build it would record
- **THEN** it prints the manifest it would write and no file changes

### Requirement: A stated source is a file of the film that is neither its record nor generated

The command SHALL take as a declared source a file below the film's root that is neither the release manifest nor below the folder that holds what the engine generates, and that no link leads to either or outside the root. It SHALL refuse any other by name, before any file is written. It compares paths as they are spelled.

#### Scenario: The record itself

- **WHEN** `[release] sources` names `content/release.json`, with or without a manifest to replace
- **THEN** the command refuses in one line that says it is the release record itself, and no file changes

#### Scenario: A path below the generated folder

- **WHEN** `[release] sources` names a file below `build/`, or a link elsewhere below the film's root that leads to one
- **THEN** the command refuses in one line that names the path, and no file changes

#### Scenario: A link that leads outside the film

- **WHEN** `[release] sources` names a link below the film's root that leads to a file outside it
- **THEN** the command refuses in one line that names the path, and no file changes

## REMOVED Requirements

### Requirement: The release record stands at the film's root

**Reason**: ETHOS's repository paradigm refuses a file at a governed repository's root that its catalogue does not name, and every film the engine builds is governed by ETHOS, so no film could hold its record there; the record stands beside the declaration, as "The release record stands beside the film's declaration" requires.

**Migration**: A film keeps `content/release.json` where it stands. A film that moved it to the root moves it back with `git mv`, its bytes unchanged.

## ADDED Requirements

### Requirement: The release record stands beside the film's declaration

The release record SHALL stand at `content/release.json`, beside the film's declaration, below a folder of the film whose name begins with no dot. The loader SHALL read a film that holds it as it reads any other film.

#### Scenario: The record's place

- **WHEN** `filmkit release` records a reviewed, delivered build
- **THEN** the record stands at `content/release.json`, and the film's root holds no `release.json`

#### Scenario: A film that holds its record

- **WHEN** a film holds `content/release.json` and every source its declaration names
- **THEN** the film loads, and the loader names no problem
