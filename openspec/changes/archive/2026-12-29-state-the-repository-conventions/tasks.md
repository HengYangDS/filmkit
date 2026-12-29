# Tasks: state the repository conventions

## 1. Ruff settings

- [x] 1.1 Add `.config/checks/ruff/ruff.toml` with `line-length = 100`,
      `target-version = "py314"`, the shipped `[format]` block and
      `[lint] select = ["E", "F", "B", "I", "UP"]`; `mise run fix` runs `ruff format` with that carrier
      over `src` and `tests`, and the nine files the gate's 3.14 layout reflows are formatted with it.
      Done when the `source-format` host gate passes and `ruff format --config` leaves every tracked
      Python file unchanged.
- [x] 1.2 `tests/test_gates_registry.py` asserts the `check` task's new `run` and the `fix` task's
      Ruff step.

## 2. Convention tests first

- [x] 2.1 `.config/mise/config.toml` `check` runs `tests/test_surface.py`,
      `tests/test_film_layout.py` and `tests/test_gates_registry.py` after the readiness tier and
      before `npm test` and the whole Python suite.

## 3. Documents and check

- [x] 3.1 `CONTRIBUTING.md` names `--expect-head` and `--release-head`, the convention tests' place
      in the check, `mise run fix`'s Python formatter, and the `## Workflow follow-up` rule.
- [x] 3.2 Run `mise run check` on the lane head; its log stands at
      `build/evidence/state-the-repository-conventions/check.log`. Done when it passes.

## Workflow follow-up

- One independent review of the whole Change before its archive; then the archive, the full proof
  on the archived head under one host ticket, land and closeout, and the lane's retirement.
