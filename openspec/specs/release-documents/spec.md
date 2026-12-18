# release-documents Specification

## Purpose

Write a release's changelog section from the film's own text: `filmkit release` turns the
`[Unreleased]` text into the version's dated section, fills its fields from the records the
release binds, and moves the link references, so that no figure of the section is copied by hand.

## Requirements

### Requirement: A release writes its version's changelog section from the film's text

After it writes the manifest, `filmkit release` SHALL write the `[Unreleased]` text of `CHANGELOG.md`, its fields filled, as the section `## [<version>] - <date>` dated by the host's local date, leave `[Unreleased]` empty, point the `[Unreleased]` link at the version's tag and add the version's link. No other byte of the file SHALL change. `--dry-run` SHALL print the section and change no file.

#### Scenario: A first run of a version

- **WHEN** the changelog's `[Unreleased]` holds the version's text and the command records the release
- **THEN** the changelog holds that text, its fields filled, under `## [<version>] - <date>` below an empty `[Unreleased]`
- **AND** `[Unreleased]` compares from `v<version>`, the version's link compares from the previous version's tag, and every other line is as it was

#### Scenario: A dry run

- **WHEN** the command runs with `--dry-run`
- **THEN** it prints the section it would write and no file changes

### Requirement: The section's fields are filled from what the release binds

A field SHALL be written `{{name}}`. The command SHALL fill `{{version}}` with the film's version, `{{<code> score}}` with the edition's recorded overall score, `{{<code> notes}}` with the number of its review's findings of severity `note` and the language's English name, and `{{lowest dimension}}` with the lowest dimension score of every edition's review, and SHALL refuse any other field, naming it and the fields it fills.

#### Scenario: Each field filled

- **WHEN** the text cites every field and the Chinese review holds 3 notes
- **THEN** the section states the version, each edition's overall score, `3 Chinese notes` and the lowest dimension score

#### Scenario: A field the engine does not fill

- **WHEN** the text cites `{{zh round}}`
- **THEN** the command refuses in one line that names it and the fields it fills, and no file changes

### Requirement: A changelog the release cannot fill is refused first

The command SHALL refuse, in one line and before any file is written, a film with no `CHANGELOG.md`, a changelog without one `## [Unreleased]` heading or one `[Unreleased]: <base>/compare/<tag>...HEAD` link, an `[Unreleased]` with no text or whose text does not start with `### `, and a version that is not above the latest dated section's.

#### Scenario: Nothing under Unreleased

- **WHEN** `[Unreleased]` holds no text and no section of the version stands
- **THEN** the command refuses in one line that says to write the version's changes there, and no file changes

#### Scenario: No Unreleased link

- **WHEN** the changelog holds no `[Unreleased]` link of that form
- **THEN** the command refuses in one line that names the form, and no file changes

### Requirement: A standing section is kept only while its figures stand

When the section of the version stands and `[Unreleased]` is empty, the command SHALL keep the changelog where its record equals the standing manifest, or where the reviews that manifest binds give every field the value the records give now. Otherwise it SHALL refuse before any file is written, naming each field that changed and saying to move the text back under `[Unreleased]`. A section beside text under `[Unreleased]` SHALL be refused.

#### Scenario: A second run on the same build

- **WHEN** the command runs again on the build it recorded
- **THEN** no byte of the film changes

#### Scenario: A review recorded again with the same figures

- **WHEN** a review was recorded again with the scores and notes it held, and the command runs with `--replace`
- **THEN** the record is written again and the changelog keeps its bytes

#### Scenario: A review recorded again with other figures

- **WHEN** a review was recorded again with another overall score, and the command runs
- **THEN** it refuses in one line that names the field, its value then and now, and how to fill the section again, and no file changes
