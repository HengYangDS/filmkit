# Spec Delta

## MODIFIED Requirements

### Requirement: A film's tests reach the engine through one interface

The engine SHALL offer a film's tests the module `filmkit.api` and one Node entry, `filmkit/picture/testing.mjs`, found through `filmkit.api.TEST_ENTRY`, which SHALL export `openComposition`, `openModules` and `derivedTimeline`; the last SHALL give the timeline `filmkit.api.derived_timeline` gives. `openComposition` SHALL compose the film's modules first; `openModules` SHALL resolve `filmkit/` and `film/` likewise. A release that changes a name of either SHALL say in its note what a film does.

#### Scenario: A film's composition test

- **WHEN** a film's Node test imports the entry, takes `derivedTimeline("zh")` and opens the composition on it
- **THEN** the composition draws the edition's scenes as the source check draws them

#### Scenario: A module edited in a copy

- **WHEN** a film's test opens its composition and a module under `picture/film/` is edited in the film's copy
- **THEN** the next open draws what the edited module draws

#### Scenario: A film's module test

- **WHEN** a film's Node test opens its unbundled modules through `openModules` and renders a time, the entry importing both `filmkit/<path>` and `film/palette.js`
- **THEN** each paint reaches the test's callback with its scene, and the film's modules are covered as they run

#### Scenario: An internal function of the composition

- **WHEN** a film's test evaluates `wrapName(“证据”, 230, 26)` through the handle of `openComposition`
- **THEN** it receives the lines the composition's own function returns

#### Scenario: The engine's own tests

- **WHEN** the engine's tests of the sample open a composition
- **THEN** they import the entry and no other module of the picture

## ADDED Requirements

### Requirement: The test entry exports the shared picture test kit

The Node entry SHALL also export `openEdition`, `registerFilmHooks`, `scenesThatPaint`, `emptySpeech`, `LIBRARY` and `PLAYBACK`. `openEdition(code)` SHALL open the film's modules from `PLAYBACK` on the code's derived timeline; `registerFilmHooks(root)` SHALL resolve `filmkit/` and `film/` for a direct import; the two picture assertions SHALL behave as the scenarios state.

#### Scenario: The picture assertions both films share

- **WHEN** a film's test calls `scenesThatPaint(composition, film)` and `emptySpeech(composition, film)` on an opened edition
- **THEN** `scenesThatPaint` returns the scenes drawn while each segment's voice runs and `emptySpeech` returns each run of speech longer than 0.5 s over an empty frame as `<segment>@<start>`

#### Scenario: An edition opened and a module imported directly

- **WHEN** a film's test calls `openEdition("zh")`, or calls `registerFilmHooks()` before importing a film module
- **THEN** the modules resolve `filmkit/` to `LIBRARY` and `film/` to `picture/film/`, and `openEdition` opens them from `PLAYBACK`

### Requirement: The film interface exports the listening plan

`filmkit.api` SHALL export `listening_plan`, the function `filmkit.review.listening_plan.listening_plan` gives: it writes the plan to the path it is given and returns the summary.

#### Scenario: The listening plan through the interface

- **WHEN** a film calls `filmkit.api.listening_plan(path)`
- **THEN** the plan is written to the path and the call returns its summary
