## Why

Goal G-3 asks that the languages be equals: a third language is added by declaring it and adding
its folder, with no engine change. The engine's shared drawing library and the sample film still
carry a two-language branch: `filmkit/timeline.js` exports `en` (`film.edition === "en"`) and
`L(zh, english)`, `filmkit/framing/chapters.js` picks the chapter title size by `en` and draws the
pair "示意"/"Illustrative", and the sample's picture pairs 29 words by Chinese and English with two
size branches. A third edition would draw Chinese words and Chinese sizes, so the sample cannot
add a third language without editing engine code. The owner chose this way on 28 December 2026
(「按照推荐的方式」): engine and sample only.

## What Changes

- **Each edition declares its picture words and caption size** in `content/<code>/picture.json`:
  `words` (word id to text) and `caption_size`. The stage hands them to the page in `film.picture`.
- **A language declares its picture values** in its `src/filmkit/languages/<code>.toml`, under
  `[picture]`: the `illustrative` chip's word and the `chapter_size` of a chapter title.
- **The library holds no language branch**: `filmkit/timeline.js` exports `film` and `word(id)`
  (the edition's word by id, refused when the edition declares none) and no `en` or `L`;
  `filmkit/framing/chapters.js` reads `film.picture.chapter_size` and `film.picture.illustrative`.
- **The sample film** declares its zh and en words and caption sizes in `content/{zh,en}/picture.json`
  and its picture code reads them by id.
- A test adds a third language to a copy of the sample with only its declaration and folder, and
  holds that the engine gives its edition that language's own picture values.

BREAKING for a film: every edition declares `content/<code>/picture.json`, and picture code that
imported `L` or `en` from `filmkit/timeline.js` reads its words by id from that file. Out of
scope: the two production films' adoption (their own Changes), and a real third language's
declaration.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `film-engine`: each edition declares its picture words and caption size in its folder; a language
  declares its picture values.
- `drawing-library`: the library reads a picture's words and sizes from the edition's data and
  branches on no language code.

## Impact

`.config/mise/config.toml` unchanged; `src/filmkit/places.py`, `declared_sources.py`,
`languages/__init__.py`, `languages/zh.toml`, `languages/en.toml`, `picture/rendering.py`,
`picture/library/timeline.js`, `picture/library/framing/chapters.js`, the sample's
`content/{zh,en}/picture.json` and `picture/film/{scenes,playback}.js`, `docs/film-layout.md`,
`CHANGELOG.md` and the tests that pin the library's exports and the staged page's data.
