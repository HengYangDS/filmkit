# review-rounds Delta

## MODIFIED Requirements

### Requirement: A round's changes note holds bound evidence to the current build

A cited file whose first line starts with `subject:` and binds the film's composition
(`build/runtime/work/composition/film.js`) or an edition's timeline (`build/artifacts/film/<code>/timeline.json`) to a
SHA-256 prefix of eight or more hexadecimal digits SHALL match the first digits of that file's
current SHA-256, or `filmkit review prepare` SHALL refuse in one line that names the citation, the
subject, the note's prefix and the current one. A record whose first line binds no subject passes.

#### Scenario: A cited record bound to another composition

- **WHEN** a cited record's first line is `subject: build/runtime/work/composition/film.js <prefix>` and the prefix is not the first digits of the film's composed composition's SHA-256
- **THEN** the command refuses in one line that names the citation, `build/runtime/work/composition/film.js`, the prefix and the current prefix, and the round's directory does not exist

#### Scenario: A cited record bound to another timeline

- **WHEN** a cited record's first line names `build/artifacts/film/zh/timeline.json <prefix>` and the prefix is not the first digits of the film's current Chinese timeline SHA-256
- **THEN** the command refuses in one line that names the citation, the timeline, the prefix and the current prefix

#### Scenario: A cited record bound to the current files

- **WHEN** every subject a cited record's `subject:` line names matches the first digits of the film's current file SHA-256
- **THEN** the command prepares the round as it did without the check

#### Scenario: An unbound record

- **WHEN** a cited record's first line is not a `subject:` line, or names no bound subject
- **THEN** the command prepares the round as it did without the check
