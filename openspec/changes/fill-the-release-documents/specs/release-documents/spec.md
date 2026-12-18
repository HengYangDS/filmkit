## Purpose

Write a release's changelog section from the film's own text: `filmkit release` turns the
`[Unreleased]` text into the version's dated section, fills its fields from the records the
release binds, and moves the link references, so that no figure of the section is copied by hand.

## ADDED Requirements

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

### Requirement: A standing section is kept only for the record it was filled from

When the section of the version already stands and `[Unreleased]` is empty, the command SHALL leave the changelog as it is if the record it writes equals the standing manifest, and SHALL otherwise refuse, before any file is written, saying to move the section's text back under `[Unreleased]` with its fields. A section of the version beside text under `[Unreleased]` SHALL be refused.

#### Scenario: A second run on the same build

- **WHEN** the command runs again on the build it recorded
- **THEN** no byte of the film changes

#### Scenario: A record written again after its review changed

- **WHEN** the review was recorded again after the section was written, and the command runs
- **THEN** it refuses in one line that says how to fill the section again, and no file changes
