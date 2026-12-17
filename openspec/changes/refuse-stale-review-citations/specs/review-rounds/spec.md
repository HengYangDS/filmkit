## ADDED Requirements

### Requirement: A round's changes note cites evidence that exists

Before `filmkit review prepare` derives anything, every file below `build/evidence/` that the
changes note cites in backticks SHALL exist, or the command SHALL refuse in one line that names
each missing citation. A citation is a path below `build/evidence/` in backticks, and a bare file
name in backticks that lies in the folder of the last cited path. A cited folder passes. The
round's directory SHALL not exist after a refusal.

#### Scenario: A cited evidence file that is missing

- **WHEN** the changes note cites `build/evidence/picture/ink-scan-zh.txt` and the film has no such file
- **THEN** the command refuses in one line that names the citation, and the round's directory does not exist

#### Scenario: A bare file name in the folder of a cited path

- **WHEN** the note cites `build/evidence/picture/ink-scan-zh.txt` and, in backticks, `ink-scan-en.txt`, which lies in that folder and is missing
- **THEN** the command refuses and names `build/evidence/picture/ink-scan-en.txt`

#### Scenario: A cited folder and a bare name that is no evidence file

- **WHEN** the note cites a directory below `build/evidence/` and a backticked name that does not lie in its folder
- **THEN** the command prepares the round as it did without the check

### Requirement: A round's changes note holds bound evidence to the current build

A cited file whose first line starts with `subject:` and binds the film's composition
(`picture/film.js`) or an edition's timeline (`build/artifacts/film/<code>/timeline.json`) to a
SHA-256 prefix of eight or more hexadecimal digits SHALL match the first digits of that file's
current SHA-256, or `filmkit review prepare` SHALL refuse in one line that names the citation, the
subject, the note's prefix and the current one. A record whose first line binds no subject passes.

#### Scenario: A cited record bound to another composition

- **WHEN** a cited record's first line is `subject: picture/film.js <prefix>` and the prefix is not the first digits of the film's current `picture/film.js` SHA-256
- **THEN** the command refuses in one line that names the citation, `picture/film.js`, the prefix and the current prefix, and the round's directory does not exist

#### Scenario: A cited record bound to another timeline

- **WHEN** a cited record's first line names `build/artifacts/film/zh/timeline.json <prefix>` and the prefix is not the first digits of the film's current Chinese timeline SHA-256
- **THEN** the command refuses in one line that names the citation, the timeline, the prefix and the current prefix

#### Scenario: A cited record bound to the current files

- **WHEN** every subject a cited record's `subject:` line names matches the first digits of the film's current file SHA-256
- **THEN** the command prepares the round as it did without the check

#### Scenario: An unbound record

- **WHEN** a cited record's first line is not a `subject:` line, or names no bound subject
- **THEN** the command prepares the round as it did without the check
