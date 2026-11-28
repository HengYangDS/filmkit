## Why

On 21 November 2026 the films' owner asked the steward of the shared rules, who drafted the definition, for one standard definition of 信、达、雅: global, with no differing readings, and made known to every agent once settled. His request reached the engine's maintainer as relayed [S1]. The same day the definition was committed as the first section of the shared rules, 「信、达、雅与外部状态核验」, with an English text that says to cite it and not reword it, and whose first sentence of each item can be cited alone [S2].

filmkit still states the three in its own words. The sample film's review levels define 雅 by concision and the formal register, which the definition calls means to it, and narrow 达 to first hearing; its `language_quality` dimension carries under 雅 the idiomatic language that the definition puts under 达; its prompt judges each sentence by a fourth wording of the three; the engine explains the levels' order as the order a viewer meets them; and five tests hold readings of their own (design, Context). An audit of 28 November found the sample's gloss unchanged in the eight releases since [S6]. The engine's register standard, `src/filmkit/register/standard.md`, also words the three its own way, but the films' owner approved its words on 20 November, so a change to them is his to make.

## What Changes

- **The sample film's levels cite the definition.** Each of `[review.levels]` 信, 达 and 雅 asks the first sentence of its item of the definition's English text, word for word, and the comment above them names the section. What each level asked of this film stands in its dimensions: `narration_and_language` (under 达) gains "a newcomer understands each sentence on first hearing" and "each edition idiomatic in its own language, not a translation of the other"; `language_quality` (under 雅) keeps the formal register.
- **The sample's prompt judges each sentence by the levels**, as `{levels}` states them.
- **The order of the levels rests on the definition's precedence.** The comment on `LEVELS` in `src/filmkit/film.py` quotes it; the code does not change.
- **The tests hold no reading of their own.** `tests/review/test_levels.py` reads the sample's own levels; `tests/test_film.py` declares stand-in texts; `tests/register/test_register_check.py` finds the register through the dimension that 雅 holds; the two caption cases that glossed the three quote the definition. Each keeps its purpose (design decision 5).
- **The register standard's order cites the definition** (design decision 6, rows S1 to S5): the order opens with the definition's precedence, each item with its first sentence, and the rules' heading names the formal register. The rows were put to the films' owner as a sheet on 28 November 2026, and the engine's maintainer read the owner's go-ahead to the sheet's recommendation as approval of all five rows as put; the `formal-register` delta states the citations and the heading.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `sample-film`: the sample's levels ask the definition's first sentences, its prompt judges each sentence by them, and its `language_quality` dimension asks for the formal register and stands in 雅.
- `formal-register`: the document's order cites the definition and its precedence, by rows S1 to S5 (design decision 6).

`review-rounds` states the three levels by name, each with what a film declares it asks, and agrees with the definition; it does not change.

## Impact

- **Sample film:** `examples/sample-film/content/film.toml` (`[review.dimensions]` `narration_and_language` and `language_quality`, `[review.levels]` and its comment), `examples/sample-film/content/review/prompt.md` (one sentence).
- **Code:** `src/filmkit/film.py`, one comment. Behaviour does not change.
- **Tests:** `tests/review/test_levels.py`, `tests/test_film.py`, `tests/register/test_register_check.py`, `tests/captions/test_phrasing.py`, `tests/captions/test_timing.py`.
- **Text, by rows S1 to S5 (design decision 6):** `src/filmkit/register/standard.md`, and its opening line, which states their provenance. The rules R1 to R6 keep their bytes, so `register.rules()` and every film's `{register}` stay the same [S5].
- **Unchanged:** every film's output bytes; `tests/captions/cue-timing-segments.json`, the DDWG film's recorded narration; the files of the two Changes beside it in its lane, `rebind-ethos-beta-12` and `document-the-engine` (`.config/`, `system/gates.toml`, `README.md`, `docs/`, `CONTRIBUTING.md`, `package.json`, spec `engine-distribution`).
- **Changelog:** one entry under `Unreleased`, `Changed` (design decision 7).
- **Films:** none in this release. Each film's own declaration and prompt are its carriers and take the definition in that film's December edition [S1].
- **Release:** the patch after 0.36.0, whose content was prepared before the Change landed.

Owner of the Change: the engine's maintainer. Owner of rows S1 to S5: the films' owner. The sources are listed in the design.
