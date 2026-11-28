## MODIFIED Requirements

### Requirement: A narration asks the plan before any model loads

`filmkit narrate`, and the narration `python -m filmkit.narration.narrate` run to narrate or to check, SHALL refuse before any model loads while the plan calls the edition's narration not ready, naming each node before it that is not fresh with the verb that builds it. The narrations that the convergence of `filmkit narrate` runs SHALL not ask again.

#### Scenario: A retake before the source check

- **WHEN** the words of a thought of the Chinese script are edited for a retake and `python -m filmkit.narration.narrate --language zh --ids 24` runs before the source check has run again
- **THEN** it exits 1 before any step, in one line that names `check` and `filmkit build check`

#### Scenario: A seed bound into one edition leaves the others ready

- **WHEN** a seed is bound into the Chinese cast's retakes after the source check and both narrations ran, and the plan is asked whether the English narration is ready
- **THEN** it answers ready and fresh, so `filmkit narrate --edition en` is not refused on the source check's account

### Requirement: The verb narrates a stale narration though no take is due

Where the plan calls `narrate:<code>` stale, `filmkit narrate` SHALL narrate the edition once, reusing every take whose request is unchanged, so that the node is fresh after it, even where every take the cast asks for stands.

#### Scenario: The next engine

- **WHEN** a build made by one engine version is read by the next, every take standing
- **THEN** the plan calls each narration stale, no take's request has changed, and once `filmkit narrate` has narrated with every take reused, the narration is fresh

#### Scenario: A chapter's title

- **WHEN** the title of a chapter of the Chinese script is edited after a whole build
- **THEN** the plan calls the Chinese narration fresh, since a chapter's title is outside the part of the script that the narration reads

#### Scenario: A pause policy

- **WHEN** the pause policy of the Chinese script is edited after a whole build
- **THEN** the plan calls the Chinese narration stale, no take's request has changed, and once `filmkit narrate` has narrated with every take reused, the narration is fresh
