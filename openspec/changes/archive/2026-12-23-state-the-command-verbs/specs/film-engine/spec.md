## RENAMED Requirements

- FROM: `### Requirement: A film is built through one command of twelve verbs`
- TO: `### Requirement: A film is built through one command of fifteen verbs`

## MODIFIED Requirements

### Requirement: A film is built through one command of fifteen verbs

The engine SHALL offer a film one console command, `filmkit`, with the verbs `supply`, `check`, `adopt`, `edit`, `subset`, `narrate`, `qualify`, `plan`, `build`, `preview`, `verify`, `review`, `deliver`, `release` and `publish`, and no other command that a film's tasks or gates run. A refusal SHALL be one line on standard error with exit status 1, and a refusal that names a step to run SHALL name it as the verb that runs it.

#### Scenario: The surface

- **WHEN** the installed engine's commands are listed
- **THEN** `filmkit` is its one console command, and `python -m` runs no command of `filmkit.produce`, `filmkit.tools`, `filmkit.durations`, `filmkit.adoption`, `filmkit.supply`, `filmkit.delivery.verification`, `filmkit.delivery.reproduction`, `filmkit.delivery.release`, `filmkit.delivery.folder` or `filmkit.review.round`

#### Scenario: A refusal names its verb

- **WHEN** `stage-picture` is asked of an edition whose soundtrack is not assembled
- **THEN** it refuses in one line that names `filmkit build assemble:<code>`

#### Scenario: The preview among the verbs

- **WHEN** `filmkit --help` runs
- **THEN** its listing names the fifteen verbs, `preview` among them, and `filmkit preview --help` states `--chapter`, `--span` and `--audit-only`

#### Scenario: The subset among the verbs

- **WHEN** `filmkit subset --help` runs
- **THEN** it states `--dry-run`, and `filmkit --help` names `subset` among the fifteen verbs
