## ADDED Requirements

### Requirement: The engine's own sample declares the carrier the page states

The engine's own sample SHALL declare the carrier of the sources the engine writes as the documentation states it for a film, its paths below the sample's folder and its validation owner the sample's gate.

#### Scenario: The page's carrier is the sample's

- **WHEN** the page's increment is read with each path below `examples/sample-film/` and `sample-sources` as its validation owner
- **THEN** it equals the engine's own increment for the sample's written sources, which ETHOS's format gate accepts on the engine's head

## MODIFIED Requirements

### Requirement: The release states what a film must provide

Each release SHALL state in the repository's documentation the folder layout the engine reads, the sources it writes and their carrier, the declaration's fields, the npm packages a film declares and the host tools a build needs; the README SHALL route to those pages and state none of them. Those packages SHALL be the ones the engine's npm manifest names as those it runs, each at the manifest's version; the documentation SHALL name the manifest as their versions' one source and restate none.

#### Scenario: A new film follows the README

- **WHEN** a film follows the README's "How to start" routes to the pages on installing the engine in a film and on a film's layout, and is laid out and declared as they state, with the npm packages and host tools they state installed
- **THEN** the engine loads it without refusal

#### Scenario: A package the engine runs takes another version

- **WHEN** the engine's manifest names another version of a package it runs in a film
- **THEN** the engine's record and its renderer state that version once the record is written again, and no sentence of the documentation changes

#### Scenario: The page names the sources the engine writes

- **WHEN** `docs/film-layout.md` is read
- **THEN** it names the patterns `content/*/film-script.json`, `content/*/voice-reference.json` and `content/*/readings.json` and the path `content/release.json`, their form, the question `written`, and an increment that gives `id`, `paths`, `format_owner`, `format_command`, `format_check`, `validation_owner`, `validation_command` and `mutation_policy`
