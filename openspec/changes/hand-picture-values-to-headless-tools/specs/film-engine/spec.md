## ADDED Requirements

### Requirement: The headless picture tools open the composition with the edition's picture values

`caption-equivalence`, `frame-audit`, `motion-audit` and `detail-audit` SHALL set the edition's picture values as `film.picture` on the timeline they open the composition with, when it holds none, from the file `FILMKIT_PICTURE` names (`filmkit.picture.values.written`). The caption proof and picture gate records SHALL bind the edition's `content/<code>/picture.json` as `picture_values_sha256`.

#### Scenario: A tool opens a film whose assembled timeline holds no picture

- **WHEN** `caption-equivalence` or any of the three audits opens the assembled timeline of a film whose picture code reads `film.picture` and calls `word(id)`, and the edition's picture values file is named by `FILMKIT_PICTURE`
- **THEN** it draws the film's edition with its picture words and caption size

#### Scenario: The edition's picture file changes

- **WHEN** `content/<code>/picture.json` changes after a caption proof or a picture gate record was written
- **THEN** the record no longer passes its binding check
