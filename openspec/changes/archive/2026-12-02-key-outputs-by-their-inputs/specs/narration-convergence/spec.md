## MODIFIED Requirements

### Requirement: A narration asks the plan before any model loads

`filmkit narrate`, and the narration `python -m filmkit.narration.narrate` run to narrate, SHALL refuse before any model loads while the plan calls the edition's narration not ready, naming each node before it that is not fresh with the verb that builds it. The narrations that the convergence of `filmkit narrate` runs SHALL not ask again.

#### Scenario: A retake before the source check

- **WHEN** the words of a thought of the Chinese script are edited for a retake and `python -m filmkit.narration.narrate --language zh --ids 24` runs before the source check has run again
- **THEN** it exits 1 before any step, in one line that names `check` and `filmkit build check`

#### Scenario: A seed bound into one edition leaves the others ready

- **WHEN** a seed is bound into the Chinese cast's retakes after the source check and both narrations ran, and the plan is asked whether the English narration is ready
- **THEN** it answers ready and fresh, so `filmkit narrate --edition en` is not refused on the source check's account
