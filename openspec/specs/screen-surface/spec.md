# screen-surface Specification

## Purpose

filmkit writes to the screen the same way in every program it ships: a person at a terminal reads
one frame or one problem, and a program reads one JSON document on standard output and structured
logs on standard error.

## Requirements

### Requirement: One presentation module per language owns filmkit's screen streams

filmkit SHALL write to standard output or standard error from `src/filmkit/surface.py` and
`src/filmkit/surface.mjs` alone; no other authored Python or Node source file of the engine SHALL
write to either stream directly. The two modules SHALL be named as that complete set under
`[screen] modules` in `.ethos/profile.toml`.

#### Scenario: The paradigm reports no gap outside the presentation modules

- **WHEN** the repository paradigm scans filmkit at the Change's head
- **THEN** no authored file other than `src/filmkit/surface.py` and `src/filmkit/surface.mjs` has
  a `screen-output` or a `structured-logging` gap, and the declared modules make the scan report
  no gap at all

#### Scenario: A write outside the declared modules is reported

- **WHEN** an authored source file other than the two presentation modules writes to standard
  output or standard error
- **THEN** the paradigm reports that file as `screen-output` or `structured-logging`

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

### Requirement: Diagnostics are structured logs on standard error

Progress and diagnostics that are not a result SHALL go to standard error through Python's
`logging`, configured once in `surface.py`, and the same record form in `surface.mjs`. A record
SHALL be human-readable on a terminal and one JSON object per line otherwise; `LOG_FORMAT`
(`human` or `json`) overrides. Levels are error, warn, info and debug: info default, debug by
`FILMKIT_LOG_LEVEL=debug`. Records carry structured attributes, never a secret or a result.

#### Scenario: Piped standard error carries JSON lines

- **WHEN** a command runs with standard error captured rather than attached to a terminal
- **THEN** every diagnostic is one JSON object on its own line with `level`, `event` and its
  attributes

#### Scenario: The format is chosen by the caller

- **WHEN** a command runs with `LOG_FORMAT=human` and standard error captured, or with
  `LOG_FORMAT=json` on a terminal
- **THEN** every record takes the format the variable names

#### Scenario: Debug is off unless asked for

- **WHEN** a command runs without `FILMKIT_LOG_LEVEL` and logs a debug record
- **THEN** the record is not written; with `FILMKIT_LOG_LEVEL=debug` it is

### Requirement: A human frame states command, state, reasons and next

Without `--json`, a `filmkit` verb SHALL render its result as a frame on standard output: command
and state first, labelled rows in one aligned label column wrapped to the display width, then
reasons, then the next command or fix. Non-terminal output has no ANSI escape and no cut line.
Colour only on a terminal with `NO_COLOR` unset and `TERM` not `dumb`. A result waiting on a
person says so. A refusal states one problem: title, evidence, impact, fix.

#### Scenario: Display width

- **WHEN** standard output is not a terminal
- **THEN** the width is `COLUMNS` when set, else 80 columns

#### Scenario: A non-terminal stream has no colour

- **WHEN** standard output is not a terminal, or `NO_COLOR` is set, or `TERM` is `dumb`
- **THEN** the frame carries no ANSI escape

#### Scenario: Rows align and wrap

- **WHEN** a verb renders rows whose labels differ in length and whose values exceed the display
  width
- **THEN** every value begins in the same column and continues on the next line under that
  column, with no character dropped

#### Scenario: A refusal is one problem

- **WHEN** a verb refuses
- **THEN** standard error states the problem's title, evidence, impact and fix, and the exit
  status is not zero

### Requirement: The exit status tells success from failure

Both renderings SHALL keep the command's exit status: zero where the command did what was asked
and not zero where it refused or could not finish, so a caller decides by the status or the
document and never by parsing human text.

#### Scenario: The same status in both renderings

- **WHEN** a verb refuses under `--json` and without it
- **THEN** both invocations end with the same non-zero status and the document's `ok` is `false`
