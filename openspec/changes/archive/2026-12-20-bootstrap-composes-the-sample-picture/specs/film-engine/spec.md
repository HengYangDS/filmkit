# film-engine Delta

## MODIFIED Requirements

### Requirement: What the check needs and what it writes

`filmkit check` SHALL need the pinned source supplied, the voice's pinned tokenizer for an edition whose language declares `pinyin-readings` and whose narration holds a watched occurrence, and, where the picture declares a font subset, the composed picture at its place; it SHALL need no model's weights, browser, dictionary or FFmpeg, and `--read-only` SHALL run no node of the build. It SHALL write only its record, verdict and occurrence plans below `build/`, none with `--read-only`.

#### Scenario: What a check writes

- **WHEN** `filmkit check` runs without `--read-only` on a film whose source, voice's tokenizer and, where its picture declares a font subset, composed picture are in place
- **THEN** it writes its record, its verdict and its occurrence plans below `build/` and no other file

#### Scenario: A font subset whose composition does not stand

- **WHEN** `filmkit check --read-only` runs in a film that declares a font subset and whose composed picture does not stand
- **THEN** it exits 1 and names under `subsets` the composed place and `filmkit build compose-picture`
