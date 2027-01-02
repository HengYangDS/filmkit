# Design: The film contract's generic check questions

## Context

The film-commons design (`sink-film-commons`, decision 3) moves generic checks that depend only on
the engine's contract into `filmkit check`. Both films keep copies of three such checks in their
own test suites; the engine holds every value they read: the places an edition's code derives
(`filmkit.places`), the composition's entry (`filmkit.picture.composition.ENTRY`), the release's
declared sources (`film.release.sources`) and a text's language (`filmkit.languages.written_in`).

## Goals / Non-Goals

**Goals:**

- Each question reads only the loaded declaration and tracked files; none reads an edition's
  script, so a script the loader cannot read does not keep them from being asked.
- Each finding names the edition or the file and what differs.

**Non-Goals:**

- Holding `[release] sources` to the ETHOS format policy: that policy belongs to ETHOS governance,
  and ddwg-film's own test of the two stays with the film.
- Naming a required place that is missing: the loader already names each missing file of an
  edition (`declared_sources.edition_files`).

## Decisions

### 1. `edition-folder`

The question holds each edition's folder `content/<code>/` to the names its places derive:
`film-script.json`, `voice-reference.json`, `pronunciation.json`, `readings.json` and
`picture.json` (`filmkit.places.places`). Every other entry is a finding naming the edition and
the entry's path below the film's root. Readings are an allowed place whether or not the edition
holds one, because a film records readings where it has analyst readings to record; a missing
script, cast, pronunciation or picture is the loader's finding.

### 2. `picture-modules`

Where the film's `[release] sources` is empty, the question reports no finding: the sample film
publishes no release and lists none. Where it lists any, the question walks the relative
imports (`import`/`export ... from`, bare `import "..."` and dynamic `import("...")`) from
`picture/film/playback.js` among the `picture/film/**/*.js` files on disk, as ddwg-film's
`tests/delivery/test_release.py` walks them, and holds the reached modules equal to the
`picture/film/**/*.js` modules `[release] sources` lists. A relative import of a reached module
that leaves `picture/film/` or names no module there is a finding in place of an exception. A
`picture/film.css` or other non-module source is outside this question.

### 3. `summary-language`

For each edition, `languages.written_in(summary, code)` gives the language the summary is written
in: the edition's own where the summary holds a character of a script its language writes, else
the language its language reads that script in, else none. The question reports a summary that
holds a script its language neither writes nor reads in another language, a summary in another
language (naming it) and a summary that holds no script at all. The first rule keeps what both
films' own tests held: an English summary holds no Han character.

## Risks / Trade-offs

- A film whose `[release] sources` lists picture modules that its composition reaches only through
  a dynamic import this regex does not match (for example `import(name)`) is refused until the
  import is written literally; both films' walkers already match the same three forms.

## Tool survey

Ran `tool-survey "film repository contract check questions tests"` before writing the new test
file: the installed Skills, the library and market and the host tool directories hold no checker
for a filmkit film's declaration contract. The questions belong in `filmkit check`, the engine's
existing owner of a film's contract questions, so that the engine's own pytest suite covers them.

## Delivery

One stage: the three questions in `filmkit/film_contract.py`, wired into `filmkit/check.py`
(`words()` and `QUESTIONS`), their tests, documentation and the changelog entry. The questions
stand in their own module so that `check.py` stays under the code-size ceiling.
