## MODIFIED Requirements

### Requirement: The loader refuses a prompt's former fields and an entry page that breaks its rule

The loader SHALL refuse each line of the review prompt that names an edition's file, or a place below `build/artifacts` or `build/evidence`, by path, `{other}` or `{other_language}`, or groups the declared codes in braces, and an entry page that the entry page's rule refuses.

#### Scenario: A prompt of the former fields

- **WHEN** the review prompt names `ROOT/content/en/film-script.json` and `{{zh,en}}` in one line and cites `{other_language}` in another
- **THEN** the refusal names each line with its number and the field to use instead

#### Scenario: An entry page with a root language

- **WHEN** the entry page opens with `<html lang="zh-CN">`
- **THEN** the refusal names the page's root language with `mul`

#### Scenario: A prompt that names an output's place

- **WHEN** the review prompt names `ROOT/build/evidence/editions/{code}/audio-assembly.json`
- **THEN** the refusal names the line with its number and `{outputs}`

### Requirement: A command's exit status tells a refusal from a failure to finish

Every verb SHALL exit 0 where it did what it was asked; 1 where the film or a gate said no, in one line on standard error, a declaration that the loader refuses among them; and 2 where it could not finish, an owner's exception with its traceback and a tool the host lacks in one line that names it. A command that a request ended SHALL exit with the status that names the request. A node's failure SHALL never count as its refusal.

#### Scenario: Done

- **WHEN** `filmkit supply` finds every supply as its pins state
- **THEN** it exits 0

#### Scenario: A refusal

- **WHEN** the dictionary that `filmkit supply` finds differs from its pinned SHA-256
- **THEN** it exits 1 with that one line

#### Scenario: A declaration the loader refuses

- **WHEN** a film still holds `content/voice-performance.json`, which the loader refuses, and `filmkit plan`, `filmkit build check`, `filmkit verify` or `filmkit check` runs
- **THEN** it exits 1 with the loader's problems in one line, `check` after printing each finding as its read-only mode does, and no record is written

#### Scenario: An exception

- **WHEN** an owner that a verb calls raises an exception that is no refusal of its own
- **THEN** the verb prints the traceback and exits 2

#### Scenario: A missing tool

- **WHEN** a verb or a node it runs needs a tool the host lacks: no `node`, `ffmpeg`, `ffprobe`, `exiftool` or Vale on the path, no rsync 3, no browser build where a tool drives the browser, or another canvas build than the engine draws with in the film's npm packages
- **THEN** it names the tool in one line and exits 2

#### Scenario: Outside any film

- **WHEN** a verb runs where no film's declaration stands, as with `FILMKIT_ROOT` naming an empty folder
- **THEN** it says so in one line and exits 2: no film was read, so nothing is refused

#### Scenario: A tool that crashes

- **WHEN** an engine tool of `tools.TOOLS` that a node runs, as the geometry check's, ends with an error that nothing catches, or a signal ends it
- **THEN** the tool exits 2 or by the signal, the node's run is a failure with the outcome `error`, never its refusal, and `filmkit build` exits 2; the renderer and the players' check are not yet held to this

#### Scenario: A node that fails

- **WHEN** a node's owner raises an exception that is no refusal during `filmkit build all`
- **THEN** the node's record states the outcome `error`, no node downstream of it runs, the other edition's nodes do, and the command exits 2

#### Scenario: A request to end a render

- **WHEN** `filmkit build` is sent SIGTERM while a node runs a render
- **THEN** it ends the renderer, says so in one line and exits 143

#### Scenario: A request to end a light node

- **WHEN** `filmkit build` is sent SIGTERM while a node runs that holds no renderer, no narration process and no step of `narrate`
- **THEN** SIGTERM ends the command by its default action, which a shell reports as 143, with no line and no run record written for the node
