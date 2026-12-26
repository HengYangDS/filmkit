## MODIFIED Requirements

### Requirement: One machine document per invocation

A command invocation SHALL write at most one JSON document to standard output: one object,
two-space indent, `schema_version` an integer first, then `ok` or the closed `verdict` the command
declares, remaining keys in declared order, one trailing newline. A refusal SHALL carry a
`problem` object of `title`, `evidence`, `impact` and `fix`. With `--json`, standard output holds
that document and nothing else.

#### Scenario: A tool's output is one document

- **WHEN** an engine tool runs and succeeds
- **THEN** standard output is one JSON object with `schema_version` 1, then `ok` or its closed
  `verdict`, indented by two spaces and ended by one newline, and nothing else

#### Scenario: A verb's success is one document

- **WHEN** `filmkit release --dry-run --json` succeeds on a film's build, or `filmkit release --json` records it
- **THEN** standard output is one JSON object with `schema_version` 1, then `ok` true, every value is JSON data, and the manifest's path is the string `content/release.json`

#### Scenario: A refusal is a document

- **WHEN** an engine tool refuses with `--json`
- **THEN** standard output is one JSON object whose `ok` is `false` and whose `problem` holds
  `title`, `evidence`, `impact` and `fix`, and the exit status is not zero

#### Scenario: Progress is not on standard output

- **WHEN** a narration, picture or delivery tool reports each step or each item as it runs
- **THEN** each report is a log record on standard error and standard output holds only the
  result
