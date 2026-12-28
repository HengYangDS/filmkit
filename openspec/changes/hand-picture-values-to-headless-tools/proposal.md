## Why

filmkit 0.55.0 gives each edition its picture values under `film.picture` on the staged page
(`film_data`) and on the derived timeline (`derived_timeline`), and `filmkit/timeline.js` reads a
film's words only from `film.picture`. The headless picture tools — `caption-equivalence`,
`frame-audit`, `motion-audit` and `detail-audit` — open the composition from the assembled
timeline, which holds no `picture`: the first film to adopt 0.55.0 (`ethos-film`, whose rebuild
failed at `prove-captions:zh`) stops at `TypeError: Cannot read properties of undefined (reading
'caption_size')`, and the engine's own sample, whose `playback.js` reads
`film.picture.caption_size`, would fail the same way. The caption proof and the picture gate
records also bind the composition, timeline and engine but not the edition's picture values, so
an edit of `content/<code>/picture.json` would leave a proof and a gate record reported current.

## What Changes

- Hand each edition's picture values to the headless tools through `FILMKIT_PICTURE`, a file
  `filmkit.picture.values.written` writes into the tool's work folder, which `readTimeline` reads
  as `film.picture` when the timeline holds none.
- Bind the edition's `content/<code>/picture.json` in `equivalence.bound_inputs` and
  `gates.bound_inputs`, so a caption proof or picture gate record is stale when an edition's
  picture words or caption size change.
- Release the fix as 0.55.1; no film's sources or drawn picture change.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

`film-engine`: the headless picture tools open the composition with the edition's picture values,
and the caption proof and picture gate records bind the edition's picture file.

## Impact

`src/filmkit/picture/values.py`, `src/filmkit/picture/headless-composition.mjs`,
`src/filmkit/picture/equivalence.py`, `src/filmkit/picture/gates.py`, their tests, and the
records they write (a new `picture_values_sha256` binding). Out of scope: any change to the film
format, the assembled timeline, the staged page or the drawn picture.
