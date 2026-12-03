## ADDED Requirements

### Requirement: The plan states what the build and the narration of its targets refuse

`filmkit plan` SHALL state each line with which `filmkit build` of its targets would refuse before it runs any node, or at a node whose refusal stands, by the build's own rule over the nodes the build judges, and, for each edition whose narration it lists, each line with which `filmkit narrate --edition <code>` would refuse before its first effect; under `--json`, each under `refusals` with its command. It SHALL run no command, write no file and import no MLX module.

#### Scenario: Narration is no build's

- **WHEN** the Chinese narration is stale and ready and `filmkit plan sound:all --json` runs
- **THEN** `refusals` names, for `filmkit build sound:all`, the line "narrate:zh is stale and narration is no build's: filmkit narrate --edition zh", the line `filmkit build sound:all` then refuses with, and the plan's text prints it

#### Scenario: The target all, which lists no narration

- **WHEN** the Chinese narration is stale, light nodes outside its closure are stale, and `filmkit plan all --json` runs
- **THEN** `refusals` names, for `filmkit build all`, the narration's line and the light invocation that `filmkit build all` names, which holds no node behind the narration

#### Scenario: A build that will run

- **WHEN** no narration in the targets' closure is stale, the heavy work that will run takes one invocation, every node that will run is heavy or lies behind the heavy work, and no node's refusal stands
- **THEN** `refusals` holds no line for the build's command, and the host programs that heavy work lacks stay under `missing_tools`

#### Scenario: A refusal that stands

- **WHEN** the Chinese sound gate's last run refused, nothing it reads has changed since, and `filmkit plan render:zh --json` runs
- **THEN** `refusals` names, for `filmkit build render:zh`, the gate's line with which `filmkit build render:zh` then refuses without running the gate

#### Scenario: The narration's own refusal

- **WHEN** the Chinese narration is ready, the recognizer's weights are not in its folder, and `filmkit plan narrate:zh --json` runs
- **THEN** `refusals` names, for `filmkit narrate --edition zh`, the line with which `filmkit narrate --edition zh` refuses, which names `filmkit supply models`, and the plan exits 0

#### Scenario: A host without the MLX runtime

- **WHEN** `filmkit plan --json` runs where `mlx` and `mlx_audio` cannot be imported
- **THEN** it states every node and each listed narration's refusals, loads neither, and exits 0
