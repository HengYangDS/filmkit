## MODIFIED Requirements

### Requirement: A film declares its picture values

A film's `[picture]` declaration SHALL state `title`; `palette`, its colours by role, stating the roles the library reads — `ground`, `row`, `line`, `ink`, `muted` and `evidence` — and its own; `faces`, the family names `latin`, `latinBold`, `cjk` and `cjkBold`; `camera`, the scene ids of `push`, `reveal` and `drift`; `head_ink`; `label` and `type`; and `chapter_hold`, in seconds from 0.2 to 5, 1.0 where the declaration names none. The engine SHALL hand them to the page as `film.picture`.

#### Scenario: A film without chapter_hold

- **WHEN** a film's `[picture]` names no `chapter_hold`
- **THEN** its films declare `film.picture.chapter_hold` 1.0

#### Scenario: A palette without a role the library reads

- **WHEN** a film's `[picture] palette` names no `ink`
- **THEN** the loader refuses it, naming the role

#### Scenario: Declared values reach the page

- **WHEN** a film declares its palette, faces, camera and ink
- **THEN** `film.picture` holds them, and `filmkit/palette.js` exports them

### Requirement: The source check holds the film's pins and pages to the engine's record

`filmkit check` SHALL also report every difference of the film's npm lock and Python lock from the engine's record of what it was released on, and every line of a review prompt that cites the runtime without "This edition".

#### Scenario: Another canvas in the film's lock

- **WHEN** the film's npm lock holds the canvas package at another version than the engine's record states
- **THEN** the check names both versions and refuses

#### Scenario: A prompt line that cites the runtime

- **WHEN** a review prompt's line cites `{duration}` and does not say "This edition"
- **THEN** the check names the line

## ADDED Requirements

### Requirement: The engine renders the picture page from the film's declaration

The engine SHALL render each edition's picture page from the film's declaration: its title, its language tag, the frame's width and height, the duration and the font loads of the four declared faces. A film SHALL carry no `picture/index.html` page and no `picture/film/canvas.js` copy; the loader SHALL name `picture/index.html`, `picture/film/canvas.js` and `picture/film/palette.js` where a film still holds one, and `filmkit check` SHALL ask no `template` question.

#### Scenario: A staged page

- **WHEN** an edition's page is staged
- **THEN** it holds its title, language tag, frame, duration and the font loads of its four faces, and inlines the stylesheet and the composed script

#### Scenario: A page a film still carries

- **WHEN** a film holds `picture/index.html`
- **THEN** the loader names it as a removed file
