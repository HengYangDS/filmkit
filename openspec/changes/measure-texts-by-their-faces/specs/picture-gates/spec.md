## ADDED Requirements

### Requirement: The headless audits give a declared face's text the face's ink box

The frame and motion audits SHALL give each text in a face the film's stylesheet declares a vertical box covering the ink of the face's mapped glyphs above and below the baseline. The box SHALL place the face's em square at the anchor for `top`, `middle`, `alphabetic` or `bottom`, less the face's ascent above and plus its descent below. A family the stylesheet does not declare, and a table without those metrics, SHALL keep the estimate.

#### Scenario: A glyph's ink below the estimate

- **WHEN** the declared face's glyphs reach 0.66 em below a middle baseline and the composition draws a text in that face
- **THEN** the audit's box of that text reaches that far below its anchor

#### Scenario: The baselines place the em square

- **WHEN** the composition draws a text in a declared face with `textBaseline` `top`, `middle`, `alphabetic` or `bottom`
- **THEN** the audit's box places the face's em square at the anchor as the canvas specification places it

#### Scenario: A family without vertical metrics

- **WHEN** the table holds a family's advances but no vertical metrics
- **THEN** the audit's box keeps the estimate
