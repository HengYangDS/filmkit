## ADDED Requirements

### Requirement: A node that drives the browser binds its build

A node that drives the browser, `check-picture`, `geometry-check` or `player-check-cover`, SHALL state among its pins the browser build it drives: the product and version that the engine pins where the executable's SHA-256 is that build's, that SHA-256 for any other build, and `absent` where no executable stands. It SHALL be stale where the host's build differs from its record's, naming both.

#### Scenario: The supplied build

- **WHEN** a whole build runs with the browser build that `filmkit supply` installs
- **THEN** the run records of `check-picture`, `geometry-check` and `player-check-cover` of each edition state that build's product and version among their pins, and no other node's record states a browser

#### Scenario: Another browser named

- **WHEN** `FILM_CHROMIUM_PATH` names another browser build after a whole build
- **THEN** `check-picture`, `geometry-check` and `player-check-cover` of each edition are stale, each naming the build it recorded and the other build's SHA-256, and no node that drives no browser is stale by the build
- **AND** once `check-picture` of an edition has run under that build, its gate record, which names each report in the run's key folder, has changed, and `render-picture` of that edition, and `render-picture-uncaptioned` in its native way, are stale by that record
