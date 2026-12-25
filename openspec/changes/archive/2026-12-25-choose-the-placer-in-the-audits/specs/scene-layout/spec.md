## ADDED Requirements

### Requirement: The audits and the renderer take the placer from FILMKIT_PLACER

When `FILMKIT_PLACER` names a placer, the composition's window SHALL carry it as `__placer` in the headless composition, the native canvas and the geometry check's page; unset or empty SHALL leave the window without it.

#### Scenario: A named placer reaches the window

- **WHEN** the engine opens a composition with `FILMKIT_PLACER` set to a placer's name
- **THEN** the composition's window holds that name as `__placer`

#### Scenario: No variable

- **WHEN** `FILMKIT_PLACER` is unset or empty
- **THEN** the composition's window holds no `__placer`
