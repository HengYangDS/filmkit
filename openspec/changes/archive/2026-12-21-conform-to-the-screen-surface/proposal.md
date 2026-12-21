## Why

ETHOS's Screen Surface contract (product design contract, `## Screen Surface`; R-65) gives every
governed repository one screen surface and one log form. The ETHOS repository session relayed
that its paradigm scan of filmkit at `5a987a5d` reports 65 gaps in 50 files: 47 `screen-output`
and 18 `structured-logging`. filmkit declares no presentation module; 41 files print compact JSON
on standard output, several of them many JSON objects in one invocation, and text, progress lines
and diagnostics are written straight to standard output and standard error from Python modules
and Node tools.

## What Changes

- `src/filmkit/surface.py` and `src/filmkit/surface.mjs` become filmkit's presentation modules.
  Every other authored Python and Node source file writes to the screen only through them. The
  two are declared under `[screen] modules` in `.ethos/profile.toml` by the pin-upgrade Change
  that adopts ETHOS v0.2.0-beta.18 or later, the first release whose profile reads that key.
- A command's result is one machine document on standard output: one JSON object with
  `schema_version` first, then the outcome (`ok`, or the closed `verdict` the program already
  declares), the remaining keys in declared order, two spaces of indent and one trailing newline.
  A refusal carries a `problem` of title, evidence, impact and fix. `filmkit` verbs write that
  document under `--json`; the engine's tools write it by default.
- Diagnostics and progress are logs on standard error through Python's `logging`, configured once
  in `surface.py` and followed by `surface.mjs`: a human record when standard error is a terminal
  and one JSON object per line otherwise, `LOG_FORMAT` overriding, levels error, warn, info
  (default) and debug (enabled by `FILMKIT_LOG_LEVEL=debug`), structured attributes and never a
  result.
- `filmkit` verbs render their result as a human frame: the command and its state first, labelled
  rows aligned in one label column and wrapped to the display width, reasons, then the next
  command or the fix; colour only on a terminal with `NO_COLOR` unset and `TERM` not `dumb`; a
  refusal states one problem as title, evidence, impact and fix on standard error. Exit status
  tells success from failure in both renderings.

## Capabilities

### New Capabilities

- `screen-surface`: filmkit's one presentation module per language, the machine document, the
  human frame, the log form and the refusal shape.

### Modified Capabilities

None.

## Impact

The 50 files the paradigm reports (`src/filmkit/delivery`, `graph`, `narration`, `picture`,
`review`, `soundtrack`, `released.py`, `unfinished.mjs`, and `tests/narration/conftest.py`),
the two presentation modules and the tests that read the old output.
What every command computes, writes to its records and delivers is unchanged. The command-line
text changes to the frame and the verbs gain `--json`.
