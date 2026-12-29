## Why

Three repository conventions had no declared home, and each cost a failed commit or a slow feedback
loop on 29 December 2026 (retrospective `build/evidence/retrospectives/2026-12-29.md`):

- The Python formatter's width, 100 columns, was held only by ETHOS's shipped Ruff settings. A local
  `ruff format` without flags uses Ruff's default 88 columns and reflows unrelated lines, and the
  pre-commit format check refused a commit whose file it had reset; the width was found by trying
  several values.
- The repository-convention tests (`tests/test_surface.py`, `tests/test_film_layout.py`,
  `tests/test_gates_registry.py`) finish in seconds but ran inside the five-minute Python suite, so
  a broken declaration was reported last.
- `CONTRIBUTING.md` named only `--release-head` for `ethos land --release`, which also takes
  `--expect-head`; and `tasks.md` steps that can only follow the archive were written as numbered
  tasks, which the archive refuses.

## What Changes

- `.config/checks/ruff/ruff.toml` declares the repository's Ruff settings: 100 columns, the Python
  3.14 target, the shipped format settings and the `E,F,B,I,UP` lint selection. The pre-commit
  format check, the `source-format` gate and `mise run fix` read this one carrier. The gate now lays
  the engine out at the repository's declared 3.14 target rather than at ETHOS's default 3.12, so
  nine tracked files take 3.14 layout (`except (A, B)` becomes `except A, B`).
- `mise run fix` also runs `ruff format` over `src` and `tests` with that carrier.
- `mise run check` runs the three repository-convention tests right after the proof's readiness tier
  and before the Node suite and the rest of the Python suite.
- `CONTRIBUTING.md` states `--expect-head` and `--release-head`, the convention tests' place in the
  check, and that a step that can only follow the archive goes under `## Workflow follow-up`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `engine-verification`: the whole check runs the repository-convention tests before the suites, and
  the repository declares its Ruff settings in its own carrier.

## Impact

`.config/checks/ruff/ruff.toml`, `.config/mise/config.toml`, `CONTRIBUTING.md`,
`tests/test_gates_registry.py`, `CHANGELOG.md`, the nine engine source files reflowed to the 3.14
layout (`src/filmkit/declared_sources.py`, `graph/host.py`, `graph/records.py`,
`narration/carry.py`, `narration/references.py`, `picture/composition.py`, `register/__init__.py`,
`script.py`, `sources.py`) and this Change. The engine's output is unchanged.
