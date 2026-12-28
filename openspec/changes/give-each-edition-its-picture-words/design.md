## Context

See [proposal.md](proposal.md). The engine's shared drawing library (`src/filmkit/picture/library/`)
has one language branch, carried from the sample's picture when the library moved into the engine
on 19 December 2026: `timeline.js` exports `film = window.FILM`, `en = film.edition === "en"` and
`L = (zh, english) => (en ? english : zh)`. `framing/chapters.js` reads `en` for the chapter
title's size (54 English, 60 Chinese) and calls `L("示意", "Illustrative")` for the illustrative
chip. The sample's `picture/film/scenes.js` and `playback.js` call `L` 29 times and `en` twice
(the caption size 34 English, 36 Chinese).

`window.FILM` is built by `filmkit.picture.rendering.film_data` from the edition's timeline, its
render offset and, for the uncaptioned picture, no captions.

## Goals / Non-Goals

**Goals:**

- A third edition draws its own picture words and sizes with only its declaration and folder; the
  engine library has no branch on a language's code.

**Non-Goals:**

- Adopting this release in `ddwg-film` and `ethos-film`, which do so in their own Changes.
- Writing a third real language's declaration (plan 2026-12-23: no language code in advance).

## Decisions

1. **An edition's picture values stand in its folder, `content/<code>/picture.json`.** The place
   rule derives it, as it derives the edition's script, cast, pronunciation and readings. It holds
   `words`, an object naming each word's id and its text, and `caption_size`, a positive integer.
   The stage sends them to the page in `film.picture`.
2. **A language's picture values stand in its declaration, under `[picture]`.** The library's own
   writings about a picture in a language are language facts, as the player's words already are:
   `illustrative` (the chip's word) and `chapter_size` (the chapter title's size). A language
   declaration that holds no `[picture]` or lacks a field is refused when it loads, naming it.
3. **`filmkit/timeline.js` exports `film` and `word(id)` only.** `word(id)` returns the edition's
   declared text for the id, and refuses an id the edition does not declare. The `en` flag and the
   `L` pair go: a film names its words by id and its sizes come from `film.picture`.
4. **A word the library draws by id is declared by the language, not by the edition.** The
   illustrative chip is the library's own word; its English and Chinese values are what the two
   languages already say, and a third language declares its own.
5. **The sample's picture reads its words by id and no edition code.** Its zh and en picture files
   hold every id the sample draws.

## Risks / Trade-offs

- A film's picture code that imported `L` or `en` from `filmkit/timeline.js` breaks at adoption
  and reads its words by id from its edition's picture file.
- A word id the edition omits is refused when the picture draws, not at staging: the engine cannot
  know which ids a film's picture code will call.
- The stage's film data gains `picture`, so a picture whose inputs name the file's digest is built
  again once. The sample's drawn texts stay the same in both languages and its pictures' bytes
  are as before; its stage data gains the words it already draws.
