## Context

See [proposal.md](proposal.md). The chapter card's beat in `filmkit` 0.55.1 spans three owners:

- `src/filmkit/picture/library/framing/chapters.js`: `CARD_LEAD` 0.1 s (card inks in from
  `s.start − 0.1`), `CARD_IN` 0.3 s (full at `s.start + 0.2`), `CARD_OUT` 0.35 s,
  `AHEAD` 0.15 s, `CARD_STANDS` 0.6 s; `opening(s)` for a chapter's first segment is
  `max(s.start, min(voice_start − 0.55, max(voice_start − 0.75, s.start + CARD_STANDS)))` and
  `cardLeaves(s) = opening(s) − AHEAD`.
- `src/filmkit/soundtrack/pauses.py` and `assembly.py`: `PICTURE_LEAD = 0.6`, a segment's picture
  starts `0.6 × gap` before its voice; the previous segment ends where the next starts.
- the film's `playback.js`: a chapter's first scene fades in over 0.6 s from `opening(s)`; the
  previous chapter's last scene fades out over the last 0.5 s of its segment.

Measured on `ddwg-film`'s own timeline (zh, 0.53.0): the chapter gap is 2.005 s, `s.start` lies
1.203 s before the first word, and the card is fully opaque from `s.start + 0.2` to
`opening − 0.15 = s.start + 0.45`: 0.25 s (0.30–0.33 s by the reviewer's 95 % frame measure). The
English edition's 1.8 s gap gives 0.20 s.

## Goals / Non-Goals

**Goals**

- A chapter card is at full opacity for the time the film declares as `[picture] chapter_hold`,
  and the chapter's first scene begins `AHEAD` after the card starts to leave.
- The engine, not the film's luck, gives the card the room: the timeline places a chapter's first
  segment's picture where the hold needs it, and `filmkit check` reports a chapter pause that
  cannot afford the hold.

**Non-Goals**

- No change to the films' files, their chapter pauses or their adoption in this Change.
- The opening title card and the first chapter (which has no card) are out of scope.

## Decisions

### D1. The hold is declared by the film, `[picture] chapter_hold`

`film_picture.Picture` gains `chapter_hold: float = Field(default=1.0, ge=0.2, le=5.0)`.
`picture_values()` passes it as `film.picture.chapter_hold`, so the headless tools, the derived
timeline and the staged page read the one value. The 1.0 s default is the review's reverification
line; a film that wants the reviewer's "~1.2 s" declares it.

Alternative rejected: an engine constant in the library. The timeline and `filmkit check` live in
Python and would each carry a copy of it.

### D2. The library computes the card from the hold

`CARD_STANDS` goes. `CARD_LEAD` 0.1, `CARD_IN` 0.3 and `CARD_OUT` 0.35 stay; `AHEAD` becomes 0.1
so the first scene begins within 0.1 s of the card starting to leave (the review's reverification).

- full at `s.start − CARD_LEAD + CARD_IN` = `s.start + 0.2`
- `opening(s) = max(s.start, min(voice_start − 0.55, max(voice_start − 0.75, s.start + 0.2 + chapter_hold + AHEAD)))`
- `cardLeaves(s) = opening(s) − AHEAD`

The scene therefore always begins `AHEAD` after the card starts to leave, on a long pause as on a
short one. The full-opacity time is `opening − AHEAD − (s.start + 0.2)`: `chapter_hold` whenever
the lead (`voice_start − s.start`) is at least `chapter_hold + 0.85`, where the voice's cap
`voice_start − 0.55` still leaves `opening = s.start + 0.2 + chapter_hold + AHEAD`; more when the
lead exceeds `chapter_hold + 1.05` (the scene then stands whole on the first word, as before);
and less only when the lead is under `chapter_hold + 0.85`, where the cap binds — the state
`filmkit check` refuses (D4).

### D3. The timeline gives a chapter's first segment the lead the hold needs

A segment with `gap_kind == "chapter"` starts its picture `lead = max(0, min(gap − CHAPTER_TAIL,
max(PICTURE_LEAD × gap, chapter_hold + 0.85)))` before its voice, where `chapter_hold + 0.85` = the
card's in (0.2 after `s.start`), the hold, the departure (0.1) and the scene's nine-tenths lead
(0.55). The cap takes none of the outgoing scene's fade tail: `CHAPTER_TAIL = 0.5` (the tail the
timeline already gives a paragraph gap of 1.25 s or more, and the films' fade-out length), and the
floor keeps a gap under that tail from starting the picture after its voice. A chapter gap of
2.35 s or more therefore gives a 1.0 s hold; with the 2.0 s pause of today it gives a 1.5 s lead
and a 0.65 s hold, and the check refuses.

Alternative rejected: keep `lead = PICTURE_LEAD × gap` and require a 3.083 s chapter pause for a
1.0 s hold; that leaves 0.8 s of every chapter pause unused after the last word.

### D4. `filmkit check` asks `chapter-pause`

A new question in `src/filmkit/check.py`, after `subsets`: for each edition with more than one
chapter whose script loads and whose `voice_performance.designed_pauses.chapter` is shorter than
`chapter_hold + CHAPTER_TAIL + 0.85`, one finding naming the edition, the declared pause, the
declared hold and the least chapter pause. An edition of one chapter has no chapter boundary to
pause at and is not judged. The question is asked from the declaration and the scripts alone, as
the other questions of `filmkit check` are.

## Risks / Trade-offs

- A film adopting the release with a chapter pause under `chapter_hold + 1.35` is refused by
  `filmkit check` until it lengthens `designed_pauses.chapter`; its runtime grows by the
  difference in each chapter.
- `start` of a chapter's first segment moves later (by `lead − 0.6 × gap`), so the timeline, the
  captions' chapter bounds and the releases that bind them change when a film upgrades.
- A film that declares no `chapter_hold` still gets the 1.0 s default: its card timing and its
  chapter starts change when it upgrades, and `filmkit check` refuses its chapter pause until it
  lengthens `designed_pauses.chapter` to `chapter_hold + 1.35` s or more or declares a smaller
  hold.
- `CHAPTER_TAIL = 0.5` restates the films' fade-out length (`playback.js`, `s.end − 0.5`); the
  library and the timeline cannot read a film's playback, so the engine states it as its own
  contract and the films follow it.
