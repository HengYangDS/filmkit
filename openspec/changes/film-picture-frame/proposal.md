# Proposal: Give the picture frame, palette contract and page to the engine

## Why

Both films carry a copy of the picture page (`picture/index.html`), of `picture/film/canvas.js`, and
of `picture/film/palette.js`, which mixes film values (colours, faces, move tables, ink) with frame
constants and label scales the engine fixes. The page copies differ only in their title, probe text
and font families, and both canvas copies compute the same resolution. The film-commons design
(decision 4 of `sink-film-commons`) makes the frame and palette contract the library's, the values
the film's declaration, and the page and resolution the engine's.

## What Changes

- The library adds `filmkit/palette.js`: the frame constants `FRAME_WIDTH` 1920, `FRAME_HEIGHT`
  1080, `FRAME_AXIS`, `FRAME_CY`, the label scale defaults `LABEL` 26 and `TYPE` 1.12, and the
  film's declared `P`, `FACES`, `CAMERA`, `HEAD_INK` and `MEASURING_FONT`, read from
  `film.picture`. `filmkit/canvas.js` exports `resolution`. Library modules import the palette from
  `../palette.js`, and a film's modules from `filmkit/palette.js`.
- A film's `[picture]` declaration states `title`, `palette`, `faces`, `camera`, `head_ink`,
  `label` and `type`; `filmkit.picture.values.picture_values` hands them to the page as
  `film.picture` beside the edition's words and caption size.
- The engine renders the picture page from the declaration; `filmkit.picture.template` builds the
  page, `filmkit check` drops its `template` question, the loader names `picture/index.html`,
  `picture/film/canvas.js` and `picture/film/palette.js` where a film still holds one, and the stage
  no longer binds a film template.
- The sample film declares its values in `content/film.toml`, imports `filmkit/palette.js` and
  moves its own constants to `picture/film/values.js`.
- **BREAKING**: both films move their values into `content/film.toml` and delete the three copies
  in their adoption Changes. The render key changes as the design states; rendered frames stay the
  same.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `drawing-library`: the palette module is the library's and reads `film.picture`; `filmkit/canvas.js`
  exports the resolution.
- `scene-layout`: the frame is the library's, or a scene's own.
- `film-engine`: `[picture]` states the palette, faces, camera, ink, title and label scales; the
  engine renders the page; the check loses `template`; the loader names the removed copies.
- `sample-film`: the sample declares its values and carries no palette or page copy.

## Impact

`src/filmkit/film_picture.py`, `src/filmkit/picture/{template,values,rendering,canvas?}.py`,
`src/filmkit/picture/library/*`, `src/filmkit/check.py`, `src/filmkit/declared_sources.py`,
`src/filmkit/graph/bindings.py`, `examples/sample-film/`, tests, docs, `CHANGELOG.md`; the two
films when they adopt the release.
