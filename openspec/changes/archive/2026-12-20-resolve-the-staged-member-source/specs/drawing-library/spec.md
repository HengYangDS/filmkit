## ADDED Requirements

### Requirement: The stage's check reads each member where the place rule resolves it

The stage's check SHALL compare each staged member with its source where the place rule resolves that source, so that a stage passes after `compose-picture` wrote the composed script in its run's key folder and no file stands at the place of today.

#### Scenario: The staged script after the composer wrote its key folder

- **WHEN** an edition is staged after `compose-picture` passed, the node's standing record states its output in the run's key folder, and no file stands at the place of today
- **THEN** the stage's check reads the composed script where the place rule resolves it and passes
