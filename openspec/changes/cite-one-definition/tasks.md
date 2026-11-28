Every command named here is light and runs at nice 15, each under two minutes. Group 4 rests on the owner's go-ahead of 28 November 2026 to the sheet of rows S1 to S5, as design decision 6 states it. The release runs its own checks on every commit and proves the archived head once under its ticket (design, Migration Plan).

## 1. The base

- [x] 1.1 Confirm on the lane's base, the head of `work/20261128-document-the-engine` when the build starts, every site of the design's Context table, and read the definition's four first sentences again from the shared rules. Done when each site stands as the table states it, or the moved line is named here, and each quoted sentence is the shared rules' word for word; a sentence the rules have revised since `00fc59c` is taken in its new words, in the design and in every task below. Read on 2026-11-28 at the lane's head `76fb2f8`: since `8ef48f3` it changes none of the table's files but `CHANGELOG.md`, whose two records now stand at `:194` and `:572`; every other site stands as the table states it. The shared rules read again at `733eb2f` (the file last changed in `15d2045`): the four first sentences, the Clarity item's third sentence and the three Chinese cues of decision 5 are word for word as the design quotes them. The commits were later carried onto the lane `work/20261128-cite-one-definition` at `51704b4`, after 0.36.0 (`ee03ad7`), which changes no file of `src`, `tests`, `examples` or `CHANGELOG.md` since `aa9591c`; the Changelog's two records stand there at `:198` and `:576`.

## 2. The sample film

- [ ] 2.1 In `tests/register/test_register_check.py`, drop the assertion on the 雅 level's asks and keep those on `language_quality` and its place in 雅, as design decision 5 shows. Done when `tests/register/test_register_check.py` passes, on the base and again after task 2.2.
- [ ] 2.2 Write the texts of design decision 2 into `examples/sample-film/content/film.toml` and of decision 3 into `examples/sample-film/content/review/prompt.md`. Done when `tests/register/test_register_check.py`, `tests/review/test_prompts.py` and `tests/review/test_levels.py::test_the_sample_film_holds_its_dimensions_in_three_levels_and_cites_both_fields` pass, and each parsed `asks` equals its item's first sentence as read from the shared rules in task 1.1.
- [ ] 2.3 Write the comment of design decision 4 above `LEVELS` in `src/filmkit/film.py`. Done when `tests/test_film.py` passes and the file's diff is that comment alone.

## 3. The tests

- [ ] 3.1 In `tests/review/test_levels.py`, take `LEVELS` from the sample's levels and each asks of the prompt assertion from it, as design decision 5 shows. Done when `tests/review/test_levels.py` passes and holds no text of a level's asks.
- [ ] 3.2 In `tests/test_film.py`, declare the stand-in asks of design decision 5. Done when `tests/test_film.py` passes.
- [ ] 3.3 In `tests/captions/test_phrasing.py` and `tests/captions/test_timing.py`, put the quoted cases of design decision 5. Done when both files pass and each quote is the shared rules' word for word.
- [ ] 3.4 List every quote of the definition in the engine's code, tests and sample. Done when `git grep -n 信、达、雅与外部状态核验 -- src tests examples` names exactly the sample's level comment, `src/filmkit/film.py`'s comment, the two caption cases and `src/filmkit/register/standard.md` (task 4.2).

## 4. The register standard, with the owner's answer

- [x] 4.1 Put the sheet of design decision 6, rows S1 to S5, to the owner word for word, beside the definition's first sentences, through the engine's maintainer. Done when his answer to each row is kept in the engine's `build/evidence/owner-words.md`, quoted with its time. Put on 2026-11-28; the engine's maintainer read the owner's go-ahead to the sheet's recommendation as approval of all five rows as put and restated that reading to him; his words are under item C-6 of the owner's record (design, S7).
- [ ] 4.2 Write rows S1 to S5 as the sheet puts them into `src/filmkit/register/standard.md`, with the date of his answer, 28 November 2026, in its opening line, and make the `formal-register` delta state exactly what the rows change. Done when `tests/register/` and `tests/review/test_prepare.py` pass, `register.rules()` returns the same bytes as at the base, and `openspec validate cite-one-definition --strict` passes.

## 5. The record

- [ ] 5.1 Record the Change under `Unreleased`, `Changed` in `CHANGELOG.md`, on the lane's head when the entry is written, as design decision 7 states it. Done when the Markdown check and the prose gate pass on `CHANGELOG.md`.
