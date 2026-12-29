## ADDED Requirements

### Requirement: A chapter card stands at full opacity for the film's declared hold

`framing/chapters.js` SHALL read the chapter card's full-opacity hold from
`film.picture.chapter_hold`. A chapter's card SHALL be fully opaque from `s.start − CARD_LEAD +
CARD_IN` to `cardLeaves(s)`. The full-opacity time SHALL be `chapter_hold` whenever the lead
`voice_start − s.start` is at least `chapter_hold + 0.85`, more when the lead exceeds
`chapter_hold + 1.05`, and less only where the voice caps the scene's lead at `voice_start −
0.55`.

#### Scenario: A lead that affords the hold

- **WHEN** a chapter's first segment starts 1.85 s before its first word and the film declares
  `chapter_hold = 1.0`
- **THEN** the card is fully opaque from `s.start + 0.2` to `s.start + 1.2`

#### Scenario: A long chapter pause

- **WHEN** a chapter's first segment starts 2.4 s before its first word and the film declares
  `chapter_hold = 1.0`
- **THEN** the card is fully opaque for 1.35 s

#### Scenario: The voice caps the scene's lead

- **WHEN** a chapter's first segment starts 1.2 s before its first word and the film declares
  `chapter_hold = 1.0`
- **THEN** the card is fully opaque for 0.35 s, shorter than the declared hold

### Requirement: A chapter's first scene begins AHEAD after its card begins to leave

`framing/chapters.js` SHALL compute `opening(s) = max(s.start, min(voice_start − 0.55,
max(voice_start − 0.75, s.start + 0.2 + chapter_hold + AHEAD)))` with `AHEAD` 0.1 s, and
`cardLeaves(s) = opening(s) − AHEAD`, so that the chapter's first scene begins 0.1 s after the
card begins to leave.

#### Scenario: The scene begins after the card leaves

- **WHEN** a chapter's first segment starts 2.4 s before its first word and the film declares
  `chapter_hold = 1.0`
- **THEN** `opening(s)` is `voice_start − 0.75`, and the card begins to leave at
  `opening(s) − 0.1`, 0.1 s before the scene begins
