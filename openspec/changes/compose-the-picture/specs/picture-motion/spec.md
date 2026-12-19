# picture-motion Delta

## MODIFIED Requirements

### Requirement: A finding names the scene line that drew it

Each motion finding SHALL name the line of the composition that drew its mark: the innermost line of a scene's own code on the call stack, a scene's body or a film module under `picture/film/`, rather than a shared helper, or else the innermost line of the composition. Where the library drew the mark, the finding SHALL name the line of the library's module instead. A finding SHALL also name the module.

#### Scenario: A mark drawn by a shared helper

- **WHEN** a scene module's line calls a shared drawing helper that paints a ring that pops
- **THEN** the pop names the scene module's line and module, not the helper's
