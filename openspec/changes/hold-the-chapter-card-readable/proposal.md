## Why

`ddwg-film`'s round-1 Chinese review of v2.2.0 (filmkit 0.53.0, finding M01) measured from the
rendered frames that each of its ten chapter cards stands at ≥95 % opacity only 0.30–0.33 s of the
2.005 s chapter pause, and the English edition's at 0.20 s of 1.8 s; the card is fully shown well
under a second and the first shot then starts from bare ground. The reviewer asks the card to hold
at full opacity across the pause for at least 1.0 s, with the first shot arriving as the card
leaves.

The cause is in the engine. `src/filmkit/picture/library/framing/chapters.js` stands the card for
`CARD_STANDS` 0.6 s from the segment's start, and that window includes the card's ink-in
(`CARD_LEAD` 0.1 s + `CARD_IN` 0.3 s) and its departure `AHEAD` 0.15 s before the scene: the card
is fully opaque for `opening − s.start − 0.35` = 0.25 s. The timeline also starts the picture of a
chapter's first segment `PICTURE_LEAD` (0.6) of the gap before its voice, and `opening` is capped
at `voice_start − 0.55`, so a 2.005 s chapter pause leaves at most 0.30 s for the card whatever
`CARD_STANDS` says. A film cannot declare any of this, and no check reports the shortfall.

## What Changes

- A film declares `[picture] chapter_hold`, in seconds (default 1.0, from 0.2 to 5): the time each
  chapter card stands at full opacity.
- The library gives the card its declared hold: the card is full from `s.start + 0.2`, begins to
  leave `AHEAD` (0.1, was 0.15) before the chapter's first scene, and the scene begins 0.1 s
  after it starts to leave; `opening` is the leave time plus `AHEAD`, capped at
  `voice_start − 0.55` and floored at `s.start`, so the hold is `chapter_hold` whenever the lead
  is at least `chapter_hold + 0.85` and shorter only where the voice's cap binds.
- The timeline starts a chapter's first segment's picture early enough for the hold: `lead =
min(gap − CHAPTER_TAIL, max(PICTURE_LEAD × gap, chapter_hold + 0.85))` seconds before its
  voice, never below zero, so the outgoing scene keeps its 0.5 s fade tail (`CHAPTER_TAIL`).
- `filmkit check` asks a new question, `chapter-pause`: each edition with more than one chapter
  whose designed chapter pause is shorter than `chapter_hold + CHAPTER_TAIL + 0.85` is a finding
  naming the edition, the declared pause, the declared hold and the least pause.
- Release as 0.56.0 (a new declared field; every film's chapter card and timeline change when it
  upgrades, and a film declaring nothing gets the 1.0 s default).

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `drawing-library`: the chapter card's full-opacity hold comes from `film.picture.chapter_hold`,
  and the chapter's first scene begins `AHEAD` after the card starts to leave.
- `film-engine`: a film declares `[picture] chapter_hold`, and `filmkit check` refuses a designed
  chapter pause that cannot afford it.

## Impact

`src/filmkit/picture/library/framing/chapters.js`, `src/filmkit/film_picture.py`,
`src/filmkit/picture/values.py`, `src/filmkit/soundtrack/pauses.py`,
`src/filmkit/soundtrack/assembly.py`, `src/filmkit/check.py`, the library's tests and
`examples/sample-film`'s chapter pause if it falls short. Out of scope: the films' own files; each
film lengthens its designed chapter pause and adopts the release in its own Change.
