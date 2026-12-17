## MODIFIED Requirements

### Requirement: A target names a node, a group or all

The plan and the build SHALL take as a target a node, or one of the groups `sound`, `audit`,
`picture` and `package`, for one edition or for `all`; the film-wide node `check`; or `all`,
which holds every node but `narrate`. A group SHALL include each film-wide node it holds by
that node's own name alone, for an edition's target and for `all` alike. A target that names
none of these SHALL be refused in one line naming the groups and nodes.

#### Scenario: A group's target

- **WHEN** `filmkit plan picture:zh --json` runs
- **THEN** it lists `render-picture:zh`, `render-picture-uncaptioned:zh`, `validate-picture:zh`, `validate-picture-uncaptioned:zh`, `compare-pictures:zh`, the qualification where the film qualifies Chinese, and every node upstream of them

#### Scenario: An unknown group

- **WHEN** `filmkit build pictures:zh` runs
- **THEN** it is refused in one line that names the groups and nodes, and no node runs

#### Scenario: A group that holds a film-wide node

- **WHEN** `filmkit plan package:all --json` runs, or `filmkit build package:zh`
- **THEN** the target names `entry` by its own name beside `package-film` and `scan-film` of each edition, or of Chinese, and the plan lists `entry` or the build runs it
