## ADDED Requirements

### Requirement: A chapter card stands at full opacity for the film's declared hold

`framing/chapters.js` SHALL read the chapter card's full-opacity hold from
`film.picture.chapter_hold`. A chapter's card SHALL be fully opaque from `s.start − CARD_LEAD +
CARD_IN` for `chapter_hold` seconds, SHALL begin to leave at `s.start − CARD_LEAD + CARD_IN +
chapter_hold` over `CARD_OUT`, and the chapter's first scene SHALL begin `AHEAD` (0.1 s) after the
card begins to leave, where `opening(s)` is `max(s.start, min(voice_start − 0.55, max(voice_start −
0.75, cardLeaves(s) + AHEAD)))`.

#### Scenario: A card of the declared hold on a long chapter pause

- **WHEN** a chapter's first segment starts 1.3 s before its first word and the film declares `chapter_hold = 1.0`
- **THEN** `opening(s)` is `s.start + 1.3`, the card is fully opaque from `s.start + 0.2` to
  `s.start + 1.2`, and the first scene begins 0.1 s after the card starts to leave

#### Scenario: The voice caps the scene's lead

- **WHEN** a chapter's first segment starts 0.6 s before its first word
- **THEN** `opening(s)` is `voice_start − 0.55` and the card's full-opacity time is shorter than
  the declared hold
