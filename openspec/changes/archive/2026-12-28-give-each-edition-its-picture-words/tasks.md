# Tasks: give each edition its picture words

## 1. Engine

- [x] 1.1 Add `[picture]` (`illustrative`, `chapter_size`) to the language declaration model and
      to `zh.toml` and `en.toml`; `tests/languages/test_languages.py` holds the values and the refusal
      of a missing field.
- [x] 1.2 Derive `content/<code>/picture.json` in `filmkit.places` and the edition's named files
      (`filmkit.declared_sources`), and hand the edition's `words` and `caption_size`, and the
      language's `illustrative` and `chapter_size`, to the page in
      `filmkit.picture.rendering.film_data`; `tests/picture/test_staging.py` holds the filed data.
- [x] 1.3 `filmkit/timeline.js` exports `film` and `word(id)` and no `en` or `L`;
      `framing/chapters.js` reads `film.picture.chapter_size` and `film.picture.illustrative`;
      `tests/picture/library.test.mjs` and `tests/picture/test_library.py` hold the exports and the
      refusals.
- [x] 1.4 The timeline the checks before narration draw (`filmkit.narration.anchors.derived_timeline`)
      and the stage inputs (`filmkit.picture.rendering.stage_places`) carry the edition's picture
      values; `tests/narration/test_anchors.py` and `tests/picture/test_staging.py` hold them.

## 2. Sample film and the third language

- [x] 2.1 `examples/sample-film/content/{zh,en}/picture.json` hold the sample's words and caption
      sizes; `picture/film/scenes.js` and `playback.js` read them by id; the sample's texts stay the
      same.
- [x] 2.2 A test in `tests/picture/test_picture_words.py` copies the sample, adds a third language
      `xa` (derived from Chinese) with its declaration and folder only, and holds that its edition's
      picture values are `xa`'s words and sizes, with no engine code change.

## 3. Docs

- [x] 3.1 `docs/film-layout.md` names `content/<code>/picture.json` and a language's `[picture]`;
      `CHANGELOG.md` records the change and the breaking library export under `## [Unreleased]`.

## Workflow follow-up

- The independent review runs before the full proof on the archived head; the proof runs under one
  host ticket, then the Change lands and closes out.
