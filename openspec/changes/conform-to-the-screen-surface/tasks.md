## 1. Presentation modules

- [x] 1.1 Red: `tests/test_screen_surface.py` states the document header, key order, indent and
      trailing newline, the closed verdict outcome, the refusal document, the frame's label column,
      wrapping, East Asian width, colour rules and log format and level rules; it fails on the
      engine before the modules exist.
- [x] 1.2 `src/filmkit/surface.py` provides `document`, `frame`, `problem`, `log`, `text` and
      `tool`; 1.1 passes for Python and the logger's format rules.
- [x] 1.3 `tests/surface.test.mjs` states the same document, refusal and log rules for Node and
      `src/filmkit/surface.mjs` passes it.

Deferred to the pin-upgrade Change that adopts ETHOS v0.2.0-beta.18 or later: `.ethos/profile.toml`
names both modules under `[screen] modules`. The pinned v0.2.0-beta.15 refuses the `[screen]` key
(the ETHOS repository session, 2026-12-21), and the paradigm scan at this head reports no screen
gap without the declaration.

## 2. Narration, soundtrack and review tools

- [x] 2.1 `src/filmkit/narration/synthesis.py`, `alignment.py`, `transcription.py`, `narrate.py`,
      `converge.py`, `judge.py`, `audition.py`, `anchors.py`, `readings.py` and `selection.py`
      write one result document on standard output and their progress as logs; their tests in
      `tests/narration/` pass.
- [x] 2.2 `src/filmkit/soundtrack/fit.py`, `assembly.py`, `gates.py` and `src/filmkit/review/`
      `listening_plan.py`, `measurement.py`, `round.py` do the same; `tests/soundtrack/` and
      `tests/review/` pass.
- [x] 2.3 `tests/narration/conftest.py` no longer prints compact JSON directly; the fixture writes
      its stand-in result through `surface`.

## 3. Picture and delivery tools

- [x] 3.1 `src/filmkit/picture/draft.py`, `equivalence.py`, `gates.py`, `qualification.py`,
      `renderer.py`, `rendering.py`, `repair.py`, `still_scan.py`, `sync_audit.py` and `preview.py`
      write their result documents and logs through `surface.py`; `tests/picture/` passes.
- [x] 3.2 The twelve Node tools (`anchor-reads.mjs`, `caption-equivalence.mjs`, `compose.mjs`,
      `detail-audit.mjs`, `frame-audit.mjs`, `geometry-check.mjs`, `mass-audit.mjs`,
      `motion-audit.mjs`, `native-canvas.mjs`, `whole-turns.mjs`, `player-check.mjs` and
      `unfinished.mjs`) write through `surface.mjs`; `picture.gates.refused()` reads the refusal
      document's `problem.title`; `tests/test_tools.py` and the Node tests pass.
- [x] 3.3 `src/filmkit/delivery/packaging.py`, `verification.py`, `reproduction.py`, `release.py`
      and `src/filmkit/released.py` write through `surface.py`; `tests/delivery/` and
      `tests/test_released.py` pass.

## 4. The `filmkit` command

- [x] 4.1 `src/filmkit/graph/cli.py`, `verbs/delivery.py`, `verbs/narration.py`, `verify.py`,
      `runs.py` and `build.py` render each verb's result as a frame and its `--json` rendering as
      the document, through `surface.py`; refusals are problems on standard error; the graph
      tests pass.
- [x] 4.2 `CHANGELOG.md` records this Change under `[Unreleased]` and the prose of every affected
      module's docstring states the new output where it named the old lines.

## 5. Acceptance

- [x] 5.1 The Markdown and Python checks and the Node tests pass at the Change's head
      (`f246a380`: `mise run check` under one host ticket, Node 361 of 362 with one skip, pytest
      3900 passed; record in `build/evidence/conform-to-the-screen-surface/`).
- [x] 5.2 The repository paradigm scan at the Change's head is recorded under
      `build/evidence/conform-to-the-screen-surface/`: no `screen-output` or `structured-logging`
      gap outside the two presentation modules; the modules' own four reporting gaps close with
      the deferred `[screen] modules` declaration.
- [x] 5.3 After the Change is archived, a full proof passes under one host ticket at the archived
      head; its record is kept under `build/evidence/conform-to-the-screen-surface/`.
- [x] 5.4 An independent review of the whole Change at `f246a380` raised eight findings; each is
      answered in code or in the design's "Review findings" section, the focused tests pass, and
      the gap scan is rerun at the fixed head.
