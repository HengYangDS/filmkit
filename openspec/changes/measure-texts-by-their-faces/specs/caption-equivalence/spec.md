## ADDED Requirements

### Requirement: The caption band covers the ink the captions' faces can paint

The band `prove-captions` writes SHALL cover every row the caption paints' faces can paint at their baselines: a caption text in a face the text-metrics table declares has the vertical box of that face's ink metrics, placed by its em square, so a face whose glyphs reach below the middle-baseline estimate widens the band. `compare-pictures` SHALL accept a picture whose captions paint only rows inside that band.

#### Scenario: A face whose ink falls below the estimate

- **WHEN** a caption in a declared face has glyphs whose ink reaches 0.66 em below its middle baseline
- **THEN** the proof's band covers those rows, and a picture whose captions paint only inside them passes `compare-pictures`
