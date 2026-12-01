## ADDED Requirements

### Requirement: A whole narration by hand refuses a stale narration

A whole narration, `python -m filmkit.narration.narrate` with no `--ids` and no `--dry-run`, that the convergence of `filmkit narrate` does not run SHALL refuse before any model loads while the plan calls `narrate:<code>` ready and stale, in one line that names `filmkit narrate --edition <code>`. A narration of chosen segments and a dry run SHALL not refuse on that account.

#### Scenario: A whole narration by hand of a stale narration

- **WHEN** the plan calls `narrate:zh` ready and stale, as after an upgrade of the host's FFmpeg, and `python -m filmkit.narration.narrate --language zh` runs
- **THEN** it exits 1 before any step, in one line that names `filmkit narrate --edition zh`, and writes no record of `narrate:zh`

#### Scenario: A retake by hand of a stale narration

- **WHEN** the plan calls `narrate:zh` ready and stale and `python -m filmkit.narration.narrate --language zh --ids 06,07` runs
- **THEN** it narrates segments 06 and 07 into a partial record and writes no whole record of `narrate:zh`
