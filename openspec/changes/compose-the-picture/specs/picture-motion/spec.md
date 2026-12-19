# picture-motion Delta

## MODIFIED Requirements

### Requirement: A finding names the scene line that drew it

Each motion finding SHALL name the line of the composition that drew its mark: the innermost line of a scene's own code on the call stack, a scene's body or a film module under `picture/film/`, rather than a shared helper, or else the innermost line of the composition. A finding SHALL also name the module the composition places that line in: the film's own module by its path, or the engine's library module as `filmkit:<path>`.

#### Scenario: A mark drawn by a shared helper

- **WHEN** a scene module's line calls a shared drawing helper that paints a ring that pops
- **THEN** the pop names the scene module's line and module, not the helper's

#### Scenario: A mark drawn by the engine's library

- **WHEN** a scene module calls a drawing helper of the engine's library
- **THEN** the pop names the line of the composition where the library module's code stands and that module as `filmkit:<path>`, the composition carrying no source map
