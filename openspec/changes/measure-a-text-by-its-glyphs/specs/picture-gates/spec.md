## MODIFIED Requirements

### Requirement: The headless audits give a declared face's text the face's ink box

The frame and motion audits SHALL give each text in a face the film's stylesheet declares a vertical box whose ascent and descent are each the larger of the estimate and the ink of the text's own mapped glyphs, placed by the face's em square for `top`, `middle`, `alphabetic` or `bottom`. The estimate SHALL be the one the audits use for a family the stylesheet does not declare. A character the face does not map SHALL add no ink. A family the stylesheet does not declare, and a table without those metrics, SHALL keep the estimate.

#### Scenario: A glyph's ink below the estimate

- **WHEN** a text in the declared face holds a glyph that reaches 0.66 em below a middle baseline and the composition draws it
- **THEN** the audit's box of that text reaches that far below its anchor

#### Scenario: A glyph inside the estimate

- **WHEN** every glyph the text draws reaches inside the estimate at its baseline
- **THEN** the audit's box of that text is the estimate, whatever wider glyphs the face maps

#### Scenario: The baselines place the em square

- **WHEN** the composition draws a text in a declared face with `textBaseline` `top`, `middle`, `alphabetic` or `bottom`
- **THEN** the audit's box places the face's em square at the anchor as the canvas specification places it

#### Scenario: A family without vertical metrics

- **WHEN** the table holds a family's advances but no vertical metrics
- **THEN** the audit's box keeps the estimate
