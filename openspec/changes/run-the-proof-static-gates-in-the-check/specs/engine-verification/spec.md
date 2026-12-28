## ADDED Requirements

### Requirement: The whole check runs the proof's static gates

`mise run check` SHALL run the proof's readiness tier, `ethos prove --readiness --execute` — every gate of the proof's plan that is neither a test nor a package gate — at the committed head before the Node and Python suites, so that the proof's static gates are judged by the proof's own providers, and SHALL NOT carry a static rule, formatter setting or lint selection of its own.

#### Scenario: A source-format drift

- **WHEN** `mise run check` runs at a committed head whose source differs from its native formatter's output
- **THEN** the check fails at the `source-format` gate and names the file, before either suite starts

#### Scenario: A static-analysis finding

- **WHEN** `mise run check` runs at a committed head on which the proof's static analysis draws a finding in a Python or JavaScript file
- **THEN** the check fails at the `native-static` gate, before either suite starts

#### Scenario: A clean committed head

- **WHEN** `mise run check` runs at a committed head whose proof's static gates pass
- **THEN** the readiness tier passes and the Node suite and the Python suite run after it

#### Scenario: A working tree that differs from the committed head

- **WHEN** `mise run check` runs in a checkout whose working tree holds a staged, unstaged or untracked non-ignored file not committed to its head
- **THEN** the readiness tier fails with `proof_execution_source_mismatch` before the suites start
