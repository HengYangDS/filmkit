## Why

A film declares, for each edition, caption terms: names that stay whole on one caption line (`film.py:71-76`). The English phrasing keeps a term together where a caption sentence says its words in a row (`captions/english_grammar.py:397-400`, `:465-471`, `:525-542`). Nothing asks whether the edition says a term at all; the queue's row 6l asks that a line hold each term [S1], which this Change reads as a caption sentence saying its words. In the ETHOS film's December lane, two English terms (`content/film.toml:65`, `:76` at `52a50a0`) were said by no segment, and a third (`:66`) stopped being said when the approved texts entered; `filmkit check` passed with all three, and an independent reader found them by hand [S3] [S5]. On a copy of the sample at `fd7388bb` (tag `v0.40.0`), a term that no segment says leaves every question of the check passing [S4]. A declaration that states what the engine never does is a flaw that a reader, not the engine, finds today; the owner wants such a flaw repaired fully (C-14) [S6].

## What Changes

- **`filmkit check` asks `captions`: each edition's caption terms against its narration.** The question follows `readings`. It names each caption term that no caption sentence of its edition's narration says, the term's words read as the edition's phrasing reads a caption's words (letter case and the punctuation around a word aside), whether or not the segment authors its lines, a term with no non-empty word included; and each caption term of an edition whose phrasing keeps no term on one line, as the Chinese phrasing, `full-width-punctuation`, keeps none (`captions/full_width_punctuation.py:106-109`). Each line names the term's place as the concept check names it, `en caption term 'stored away as truth'`, and its one remedy: remove the term, or correct it to the words the narration says.
- **One reading of a term's words.** Each phrasing states how it reads a term's words, or that it reads none; the English phrasing's reading serves both its line breaks and the question.
- **One name of a term's place.** One function beside the declared terms in `captions/phrasing.py` gives it, read by the concept check and by the question.
- **What stays:** every caption line the phrasing makes; the concept and register checks' reading of each term as a place; a passing film's findings under every other question.
- **Out of scope:** the rules of a segment's authored caption lines, refused today when the captions are made (`captions/phrasing.py:73-86`); this question is where they would join.

**Breaking:** a film whose edition declares a caption term that the edition does not say is refused at `captions` until it removes the term or corrects it to the words its narration says, and every film's verdict gains the key `captions`. No caption line moves when an unsaid term goes, since such a term binds no break [S4]. The films, measured on 30 November 2026 [S4]: the sample and the ETHOS film's December lane at `592cf2d` hold no unsaid term; the ETHOS film's `dev` holds 2, both already removed in its December lane; the full DDWG film holds 4, all among the fused DDWG film's 20 below, and the essentials film 1. These three pin 0.22.3 and meet the question when they adopt. The fused DDWG film leaves 20 of its 33 English terms unsaid over its whole narration; its two preview copies each declare all 33 over their own chapters and leave 26 and 22 unsaid. No film's output bytes change.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `caption-text`: each declared caption term is said by its edition's narration, or `filmkit check` names it.
- `film-engine`: the check's findings include the caption terms.

## Impact

- **Engine:** `check.py` (`QUESTIONS` and `words` ask `captions`; the docstring's entry); `captions/phrasing.py` (each phrasing's reading of a term's words in `PHRASINGS`; the function that gives a caption term's place; the function the question asks, and its refusal); `captions/english_grammar.py` (one function gives a caption sentence's words, read by `phrases` and by the question's reading of a term); `concepts.py` (`edition_places` reads the caption term's place from `captions/phrasing.py`).
- **Tests:** `tests/captions/test_phrasing.py`, `tests/test_check.py`, and `tests/test_check_captions.py` where `tests/test_check.py` would pass 500 effective lines (design decision 9).
- **Documentation:** `docs/film-layout.md`, the row of `[editions.<code>]`; `docs/verbs.md`, the check's row; `CHANGELOG.md`, under `Changed`, marked **Breaking:**.
- **Specifications:** film-engine's "One command checks a film's sources at once" as `run-the-cmudict-test-in-every-proof` leaves it, with the caption terms added.
- **Kept as they are:** `film.py`, `register/__init__.py`, `captions/full_width_punctuation.py`, every caption line, and the sample's tracked files.
- **Films:** as the Breaking entry states; each removes or corrects its unsaid terms when it adopts 0.41.0 or a later release (design decision 7).
- **Time:** the English phrasing's sentence split of each segment once, in a check that reads files only; tasks 1.3 and 5.1 time the sample's check.
- **Release:** 0.41.0, after `run-the-cmudict-test-in-every-proof`, whose text of film-engine's requirement this Change's delta carries and whose `filmkit supply source` its tasks run; and after `name-each-pronunciation-fault-once` and `name-a-segment-whose-thoughts-do-not-read`, which add their cases to `tests/test_check.py` before it and on whose behaviour it does not rest.

Owner: the engine's maintainer.

## Sources

Numbered as in the design.
