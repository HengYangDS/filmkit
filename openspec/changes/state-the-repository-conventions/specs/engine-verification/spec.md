## MODIFIED Requirements

### Requirement: The whole check runs the proof's static gates

`mise run check` SHALL run the proof's readiness tier, `ethos prove --readiness --execute` — every
gate of the proof's plan that is neither a test nor a package gate — at the committed head before
any test starts, so that the proof's static gates are judged by the proof's own providers, and
SHALL NOT carry a static rule, formatter setting or lint selection of its own.

#### Scenario: A source-format drift

- **WHEN** `mise run check` runs at a committed head whose source differs from its native formatter's output
- **THEN** the check fails at the `source-format` gate and names the file, before any test starts

#### Scenario: A static-analysis finding

- **WHEN** `mise run check` runs at a committed head on which the proof's static analysis draws a finding in a Python or JavaScript file
- **THEN** the check fails at the `native-static` gate, before any test starts

#### Scenario: A clean committed head

- **WHEN** `mise run check` runs at a committed head whose proof's static gates pass
- **THEN** the readiness tier passes, the repository-convention tests pass, and the Node suite and the Python suite run after them

#### Scenario: A working tree that differs from the committed head

- **WHEN** `mise run check` runs in a checkout whose working tree holds a staged, unstaged or untracked non-ignored file not committed to its head
- **THEN** the readiness tier fails with `proof_execution_source_mismatch` before any test starts

## ADDED Requirements

### Requirement: The whole check runs the repository-convention tests before the suites

`mise run check` SHALL run the repository-convention tests `tests/test_surface.py`,
`tests/test_film_layout.py` and `tests/test_gates_registry.py` after the proof's readiness tier and
before the Node suite and the rest of the Python suite.

#### Scenario: A broken repository convention

- **WHEN** `mise run check` runs at a committed head whose repository-convention tests fail
- **THEN** the check fails at those tests before the Node suite and the rest of the Python suite run

### Requirement: The repository declares its Ruff settings in its own carrier

The repository SHALL declare its Ruff settings in `.config/checks/ruff/ruff.toml`, the carrier the
pre-commit format check and the `source-format` gate read: 100 columns, the Python 3.14 target, the
shipped format settings and the `E,F,B,I,UP` lint selection the `native-static` gate applies.
`mise run fix` SHALL run `ruff format` with that carrier over `src` and `tests`.

#### Scenario: A Python file the formatter leaves unchanged

- **WHEN** `mise run fix` runs on the repository
- **THEN** `ruff format --config .config/checks/ruff/ruff.toml` leaves every file of `src` and
  `tests` unchanged and the `source-format` gate accepts them
