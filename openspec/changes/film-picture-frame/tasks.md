# Tasks

## 1. Declaration and values

- [x] 1.1 Add `title`, `palette`, `faces`, `camera`, `head_ink`, `label` and `type` to `Picture` in
      `src/filmkit/film_picture.py`, validating the six roles the library reads, each camera scene id
      a declared segment, and the bounds; done when `tests/test_film_picture.py` covers each refusal
      and each default and passes.
- [x] 1.2 Add the declared values to `picture_values()` in `src/filmkit/picture/values.py`; done
      when its test asserts every key and its value.

## 2. Library palette and canvas

- [x] 2.1 Add `src/filmkit/picture/library/palette.js`, export `resolution` from `canvas.js`, and
      point every library module's palette import at `../palette.js`; done when the library tests
      set `window.FILM.picture` and pass.
- [x] 2.2 Move the sample film's values into `examples/sample-film/content/film.toml`, its own
      constants to `picture/film/values.js`, import `filmkit/palette.js`, and delete
      `picture/film/palette.js` and `picture/index.html`; done when the sample's picture tests and
      media tests pass.

## 3. The page, the check and the loader

- [x] 3.1 Make `src/filmkit/picture/template.py` the engine's page builder and have
      `rendering.picture_html` use it; drop the film template from `graph/bindings.staging`; done
      when the staging tests pass.
- [x] 3.2 Drop the `template` question from `filmkit check` and name `picture/index.html`,
      `picture/film/canvas.js` and `picture/film/palette.js` in `declared_sources.REMOVED`; done
      when the check and loader tests pass.
- [x] 3.3 Update `docs/` and `CHANGELOG.md` under `Unreleased`; done when the format check passes.

## 4. Verification

- [x] 4.1 Run `mise run check` and `ethos prove --readiness --execute`; done when both pass.
