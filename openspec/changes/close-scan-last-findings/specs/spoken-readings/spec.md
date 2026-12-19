## ADDED Requirements

### Requirement: A formant is a resonance narrower than 400 Hz

A resonance of a frame's linear-prediction model, a root of radius r at frequency f of a model of rate fs, SHALL count as a formant when f lies between 200 and 4000 Hz and its −3 dB bandwidth, −fs/π·ln r, is under 400 Hz.

#### Scenario: A narrow and a wide resonance

- **WHEN** a frame's model has a resonance at 1000 Hz, 300 Hz wide, and one at 2000 Hz, 600 Hz wide
- **THEN** the frame shows one formant, at 1000 Hz
