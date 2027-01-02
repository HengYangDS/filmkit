# Design: The picture frame, palette contract and page

## Context

The library reads nine values from the film's `picture/film/palette.js`: `P` (colours), `FACES`,
`CAMERA`, `HEAD_INK`, `MEASURING_FONT`, `LABEL`, `TYPE`, `FRAME_WIDTH` and `FRAME`/`PLACER`
(`layout/declared.js`). The two films' palettes agree on `LABEL` 26, `TYPE` 1.12, the four face
roles, the eight colour roles, and both pages differ only in title, probe text and family names.
The page template is a 24-line HTML document with ten anchors that `rendering.picture_html`
substitutes; `picture/film/canvas.js` only computes the page width over the frame width.

## Goals / Non-Goals

**Goals:**

- One owner per fact: the engine fixes the frame, the label scale and the palette role contract; the
  film declares its colours, faces, camera, ink and title; the engine renders the page and the
  resolution.
- Every value the composition and the engine read comes from `film.picture`, the dict
  `picture_values` already builds.
- A film carries no `picture/index.html`, `picture/film/canvas.js` or `picture/film/palette.js`.

**Non-Goals:**

- Moving picture scenes, drawing helpers or `picture/film.css` (the stylesheet binds the declared
  fonts and draws the probe) into the engine.
- Changing the edition's picture words or caption size (`content/<code>/picture.json`), the
  language's `illustrative` word and `chapter_size`, or `chapter_hold`.
- Rewriting the two films' modules in this Change; each film adopts it in its own Change.

## Decisions

### 1. The palette module is `filmkit/palette.js`

`src/filmkit/picture/library/palette.js` reads `globalThis.window?.FILM?.picture` once at load and
exports `P`, `LABEL`, `TYPE` (defaults 26 and 1.12), `FACES`, `CAMERA` (default empty tables),
`HEAD_INK` (default 0.8) and `MEASURING_FONT` (`30px ` and the cjk face). It exports the frame
constants `FRAME_WIDTH` 1920, `FRAME_HEIGHT` 1080, `FRAME_AXIS` 960 and `FRAME_CY` 540, and
re-exports the layout `FRAME` from `layout/frame.js`. Library modules import it as
`../palette.js`; a film's modules import `filmkit/palette.js`. The value is film-wide, the same for
every edition, so one module instance per process reads it once. A palette is read in the browser
after the page's `window.FILM=` script; the Node tools set `window.FILM` before they import the
entry.

### 2. The declaration states the values

`Picture` gains `title` (`Stated`), `palette` (a table of role to `#rrggbb` colour that must state
the six roles the library reads — `ground`, `row`, `line`, `ink`, `muted`, `evidence` — and may
state any the film's modules read), `faces` (`latin`, `latinBold`, `cjk`, `cjkBold`), `camera`
(`push`, `reveal`, `drift` scene ids, each a segment the film declares), `head_ink` in (0, 1],
`label` (positive whole, default 26) and `type` (positive, default 1.12). `picture_values` adds
`palette`, `faces`, `camera`, `head_ink`, `label` and `type` to the dict it hands the page as
`film.picture`; the reader is already one for the stage, the timeline and the headless tools.

### 3. The page is the engine's

`filmkit.picture.template` becomes the page builder: `page(title, language, duration, width, height,
faces)` returns the document the three films' copies share, with the title as `<title>` and as the
probe text, the font loads of the four declared faces, the stylesheet link and the script tag
`rendering.picture_html` replaces with the inlined stylesheet and composed script. The film's
`picture/index.html` is no longer read; `filmkit check` drops its `template` question and the stage
no longer binds a template input. `declared_sources.REMOVED` names `picture/index.html`,
`picture/film/canvas.js` and `picture/film/palette.js`, so a film that still carries one is told to
remove it at load.

### 4. `resolution` is the library's

`library/canvas.js` exports `resolution` = the film element's `data-width` over `FRAME_WIDTH`
(1920 where the page names none), beside the drawing state it already exports. A film imports
`filmkit/canvas.js` and carries no `picture/film/canvas.js` copy.

### 5. The render key and output bytes

A render's inputs change in one way: the composition bundles the library's palette module instead of
the film's `palette.js`, so `compose-picture`'s output bytes change once and every picture node
rebuilds; `palette.js` leaves `composition_inputs` (`picture/film/**`), and the `[picture]` table
`PICTURED` already binds now holds the values. The rendered frames are compared before and after:
for the sample film its build's picture frames and for both production films the rendered frames of
this Change's proof are drawn by the declared values, which equal the palette values of today.

## Risks / Trade-offs

- `geometry-check.mjs` reads the page's global `P` through `page.evaluate("P")`; a bundled module
  may rename its local binding. The audit reads `film.picture.palette` from the page instead, or
  the page sets `window.P`? The implementation confirms the page's global `P` still stands or moves
  the audit to `window.FILM.picture.palette`, and states which.
- A film whose stylesheet declares a family other than its four declared faces would draw in a
  fallback font; `faces.held` already binds each CSS family to a declared font, and the declared
  faces are checked against the stylesheet's families name by name.

## Delivery

One stage: the library palette and canvas, the declaration and values, the page builder, the check
and loader changes, the sample film, tests and documentation.
