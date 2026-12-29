# Tasks: hold the chapter card readable

## 1. Declaration and picture values

- [x] 1.1 Add `chapter_hold` (`float`, default 1.0, 0.2 to 5) to `film_picture.Picture`, and pass
      it as `film.picture.chapter_hold` in `picture_values()`; `tests/picture` holds the default
      and the refusal outside the range.
- [x] 1.2 `docs/film-layout.md` or the picture declaration's docstring names `chapter_hold`.

## 2. Library and timeline

- [x] 2.1 `framing/chapters.js` computes `cardLeaves` and `opening` from
      `film.picture.chapter_hold`, with `AHEAD` 0.1; `tests/picture/library.test.mjs` holds the
      full-opacity window and the `AHEAD` gap on a long pause, the cap on a short one, and the
      sample.
- [x] 2.2 `soundtrack/assembly.py` starts a chapter's first segment before its voice at
      `max(0.6 × gap, chapter_hold + 0.85)` s, capped so the outgoing scene keeps its
      `CHAPTER_TAIL` (0.5 s, in `soundtrack/pauses.py`); `tests/soundtrack` holds the start
      of a chapter segment and a paragraph segment.

## 3. Check and sample

- [x] 3.1 `filmkit check` asks `chapter-pause` (`src/filmkit/check.py`); `tests/test_check*` holds
      a short pause as a finding and the sample film as clean.
- [x] 3.2 `examples/sample-film` declares `chapter_hold` if its own card needs it; `mise run check`
      passes.

## 4. Documents

- [x] 4.1 `CHANGELOG.md` `Unreleased` states the added field and the timing change.

## Workflow follow-up

- One independent review of the whole Change before its archive; then the archive, the full proof
  on the archived head under one host ticket, land and closeout, release 0.56.0, publication, the
  hosted runs on the tagged head and the lane's retirement.
