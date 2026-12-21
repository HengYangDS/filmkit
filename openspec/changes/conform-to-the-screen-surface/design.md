## Context

See [proposal.md](proposal.md) and the `screen-surface` delta. ETHOS's Screen Surface contract
(ETHOS `docs/governance/product-design-contract.md`, `## Screen Surface`) states one standard for
every governed repository. The paradigm's scan of filmkit at `5a987a5d` reports 65 gaps in 50
files (`fleet-gaps-20261221.md`, ETHOS session's scan): 47 `screen-output`, 18
`structured-logging`. Forty-one files write compact JSON to standard output, eleven of them many
objects in one invocation; nine write plain text to standard output; stderr carries plain
messages and tracebacks. filmkit declares no presentation module.

## Goals / Non-Goals

**Goals:**

- filmkit conforms to the Screen Surface contract: the paradigm scan at the Change's head
  reports no `screen-output` and no `structured-logging` gap outside the two presentation
  modules; the modules' own four reporting gaps close when the deferred `[screen] modules`
  declaration lands in the pin-upgrade Change.
- One presentation module per language owns every write to standard output and standard error,
  and the two are declared together under `[screen] modules` in `.ethos/profile.toml` once the
  pinned ETHOS reads that key.

**Non-Goals:**

- Changing what any command computes, the records it writes, the pictures, sound, captions or
  delivery bytes.
- Rewriting the engine's refusal sentences: their existing one-line message is the problem's
  title.
- ETHOS's check or the films' adoption.

## Decisions

1. **Two modules, one per language.** `src/filmkit/surface.py` and `src/filmkit/surface.mjs` are
   declared alone under `[screen] modules`; the paradigm reads the list as the complete positive
   contract. The declaration waits for the pin upgrade: the pinned ETHOS v0.2.0-beta.15 refuses
   the `[screen]` key, and v0.2.0-beta.18 is the first release that reads it (the ETHOS
   repository session, 2026-12-21); the pin-upgrade Change that adopts beta.18 adds the list. The
   scan at the Change's head `f246a380`, run against ETHOS's Screen Surface code, reports four
   reporting gaps, all in these two modules and none elsewhere; neither module matches the
   always-reported `compact_json` forms, so declaring both clears them. Both expose the same
   small surface: `document`, `frame`, `problem`, `log` and a raw
   `text` for the one product stream (`compose.mjs` prints the composed script when no output
   file is named); `surface.py` also exposes `say`, which writes a command's last line to standard
   error and flushes standard output without waiting for a reader (`child_processes.leave`).
   `tool-survey` found no installed or available capability covering this, and
   ETHOS deliberately ships no shared renderer (R-65 design §7); the shape follows the
   references aigw-cli `internal/terminal` (document header, frame rows, problem) and
   openai-responses-proxy `cli/presentation.py` (label column, wrapping).
2. **The machine document.** `surface.document(fields, ok=...)` writes one object: `schema_version`
   (1), then the outcome, then the remaining fields in the order the caller declared. The outcome
   is `verdict` when the value already declares that closed verdict (`pass`, `refuse`, …) and `ok`
   otherwise. Two-space indent, `ensure_ascii=False`, one trailing newline. A refusal is
   `{"schema_version": 1, "ok": false, "problem": {"title", "evidence", "impact", "fix"}}`.
   `filmkit` verbs print the document under `--json`; a verb that already had `--json` (`plan`)
   keeps it. Engine tools (`python -m filmkit.*`, the Node tools) print the document by default:
   they are the engine's program-facing commands. A verb that judges other tools' reports carries
   those reports in its one document, never only in its logs: `verify --technical-only` adds
   `editions` and `verify --release` adds `release`; `preview` carries `gated_findings` and, where
   a still run stands, `stills`, and its verdict is `refuse` where either stands.
3. **Progress becomes logs.** The JSON lines tools print while they work — a narration step's
   seconds, a segment's receipt, an aligned record, a transcribed take, a judged thought, a
   candidate, a packaged film, a staged picture, an assembled clip, a fitted variant, a repair
   attempt, an audition take, a preview step's measure — are diagnostics, not results. They go to
   standard error as log records; each tool's invocation ends with its one document names the
   record it wrote and the counts it states. A tool that only writes its result to a record file
   still ends with that document, so every invocation has one result on standard output.
4. **Logs.** `surface.py` configures `logging.getLogger("filmkit")` once at import: no
   propagation, one handler writing to the current `sys.stderr`. A record is human-readable
   (`filmkit <level> <event> k=v …`) when standard error is a terminal and one JSON object per
   line (`time`, `level`, `event`, attributes) otherwise; `LOG_FORMAT` (`human` or `json`)
   overrides. The default level is info; `FILMKIT_LOG_LEVEL=debug` enables debug. Attributes are
   keyword arguments; no secret and no result is logged. `surface.mjs` writes the same record
   form for the Node tools.
5. **Human frames.** `surface.frame(command, state, rows, reasons, next_step)` writes
   `<command>: <state>`, then labelled rows in one label column (the widest label plus two
   columns, at least nine), a value wrapped under its column to the display width, then each
   reason under a `why` label, then `next`. Width: the terminal width when standard output is a
   terminal, else `COLUMNS`, else 80; an East Asian wide or fullwidth character counts two cells.
   Wrapping breaks at spaces and between wide characters and never truncates. ANSI colour is
   written only when standard output is a terminal, `NO_COLOR` is unset and `TERM` is not `dumb`
   (bold title; state coloured green for `pass`/`ok`, red for `refused`/`fail`, yellow for a
   held or waiting state); non-terminal output carries no escape. A verb that waits for a person
   says so in a `waiting` row. `surface.py` owns the layout; a verb gives it the rows, reasons
   and next step derived from the same value it would print as the document.
6. **Refusals.** `Problem(title, evidence, impact, fix)`; the frame is `<command>: refused` with
   the non-empty fields as `problem`, `evidence`, `impact` and `fix` rows on standard error.
   Without `--json` the standard output stays empty; with `--json` the refusal document goes to
   standard output and the frame is written to standard error too, so a person at the terminal
   reads it. The exit status is the command's own (`1` for a refusal, `2` for a command that
   could not finish). The CLI's `main()` turns each `SystemExit` carrying a message and each
   refusal the verbs raise into a `Problem` whose title is that message; `graph.verify`,
   `graph.build`, `picture.preview` and the refusal a verb composes itself fill the fields they
   already know.
7. **The tools' `main()`.** `surface.tool(main, name)` runs a tool's `main`, turns a `SystemExit`
   carrying a message into a refusal document on standard output (and its frame on standard
   error) with exit status 1, and otherwise keeps the tool's status. Usage refusals from
   `argparse` (exit status 2) stay as they are.
8. **Parents read the new shape.** `picture.gates.refused()` reads the `problem.title` of a
   Node audit's refusal document; the other parents read named fields of the report, which the
   document keeps unchanged after its two header keys. `narrate` and `converge` no longer parse
   or reprint their children's standard output; the children's logs reach the same standard
   error.

## Review findings

An independent review of the whole Change (`5a987a5d..f246a380`) raised eight findings; each is
answered here and in the code at the head that follows it.

1. **`cover_refusal` raised `KeyError: 'problem'` on an ordinary cover mismatch.** The player's
   check writes `ok: false` with no `problem` when the cover is simply not identical; the refusal
   is a `problem` only where the check itself refused. `graph.chain.cover_refusal` now reads
   `problem.title` only when the document has one and otherwise names the cover, the painting
   and the pixels it found.
2. **Reports were logged and discarded.** `reproduction.judge` and `verification.verify_editions`
   logged the reproduction verdict and the edition reports, so `verify --release --json` and
   `--technical-only --json` lost them. Both now return their values and the verb puts them in its
   document and frame; the logs are gone. The same pattern in `soundtrack.fit` (each report's
   measures logged beside the document) and `picture.preview` (gated findings and still runs
   logged beside the judgement) is closed the same way: `fit` logs only the policy's name and
   writes the reports in its document; `preview` carries `gated_findings` and `stills` in its
   document and its frame's reasons.
3. **`child_processes._say` wrote standard error outside the presentation module.**
   `SAY_SECONDS`, `_takes_a_write`, `_waiting_pipe` and `_say` moved to `surface.say`; the
   child-process module calls it.
4. **`narration.qualification` pointed standard output at standard error and ran `narrate`
   in-process**, which wrote the narration document onto standard error. `narrate.recorded` runs
   the narration within the node's record and writes no document; `qualification` calls it and
   no longer redirects its descriptors.
5. **`unfinished.mjs` exited without flushing its streams.** It now calls `surface.exit`, which
   waits for both streams' writes before `process.exit`.
6. **The label column had no floor of nine.** Both modules now take the wider of the widest label
   plus two cells and nine, as decision 5 states.
7. **Node's `problem()` did not split multi-line evidence**, collapsing its line breaks; it now
   splits lines as `surface.py` does, the first under `evidence` and the rest under an empty
   label.
8. **`picture/mass-audit.mjs` docstring** still named a `{"refused": reason}` document; it now
   states the refusal document with `problem.title`.

## Risks / Trade-offs

- **Many test assertions change.** Tests that parsed compact JSON lines on standard output
  switch to the document on standard output or to JSON log lines on standard error; tests that
  compared exact objects include the two header keys or select the fields they assert. The
  Change updates them with each file.
- **The CLI text changes.** `filmkit plan`, `build`, `check`, `verify`, `preview`, `release`,
  `deliver`, `adopt`, `supply`, `edit`, `subset`, `qualify`, `narrate`, `publish` and `review`
  print a frame instead of their old lines, and accept `--json` for the document. Run records
  are unaffected; the filmkit proof and the sample film's records are compared as before.
- **A refusal message becomes a title.** Because the engine's existing messages are kept as the
  problem title, a refusal states evidence, impact and fix only where its call site states them.
