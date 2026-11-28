## Context

See [proposal.md](proposal.md) for why and what. The definition is the first section of the shared rules, 「信、达、雅与外部状态核验」 [S2]. Its English text says "(cite it, do not reword it)" and "The first sentence of each item can be cited alone." Its four first sentences, as they stand at the commit read:

- "Fidelity (信): meaning, facts, conditions and limits, who does the work and who is responsible, and what is uncertain all stay intact."
- "Clarity (达): the reader understands the text and can judge and act on it."
- "Elegance (雅): on top of fidelity and clarity, the writing is fitting and beautiful."
- "When they conflict, fidelity prevails over clarity and clarity over elegance."

The text has changed twice since it landed on 21 November: 信's item gained "who does the work" on 23 November, and the Chinese 雅 item changed its wording on 25 November [S2].

**The carriers.** Every tracked file of the engine at `8ef48f3` that states, glosses or orders the three, found by `git grep` [S3]. "Agrees" means the same meaning, the order read as a precedence, and nothing added or narrowed. The words voice clarity and concept fidelity name other things (`voice-clarity`, `concept-contract`) and are left aside.

| #   | Carrier                                                                                                     | Its words                                                                                                                                                                                                                                                                                                                                                                                                                                                    | Agrees                                                                                                                                                                                                                                                                                                                                                                                                                                                 | Readers                                                                                                                                                                                                                                                                          |
| --- | ----------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1   | `examples/sample-film/content/film.toml:117-133`, the asks of `[review.levels]`                             | 信 "faithful: every statement says what the cited README says, in its order, and each concept keeps its one rendering and its meaning in both editions"; 达 "conveyed: a newcomer understands each sentence on first hearing and the picture shows what is said as it is said"; 雅 "graceful: the words are formal standard written language, concise and exact, by the rules of the formal register; and the cover, credits, files and player are finished" | No. Each rewords its item. 达 keeps understanding and drops "can judge and act on it". 雅 is defined by concision and the register, which the definition calls means to it ("restraint, concision, order and consistency are means to it, not its definition"), and gains the finished files                                                                                                                                                           | `review.prompts.levels_text`, which gives them to the reviewers as `{levels}`; `tests/register/test_register_check.py:46`                                                                                                                                                        |
| 2   | the same file, `:106-109`, the dimension `language_quality`, which 雅 holds                                 | "formal standard written language (规范书面语) in each edition, concise and exact, by the rules R1 to R6 of the formal register as the prompt states them; each edition idiomatic in its own language, not a translation of the other"                                                                                                                                                                                                                       | No. Its last clause is what the definition's Clarity item names: "fluent, natural, idiomatic language, without word-for-word rendering of another language"                                                                                                                                                                                                                                                                                            | the prompt's `{dimensions}` and `{levels}`; `tests/register/test_register_check.py:45`, `:47`; `tests/review/test_prompts.py:142` (its opening words)                                                                                                                            |
| 3   | the same file, `:114-116`, the comment on the levels                                                        | "The review's three levels, which a first-time viewer judges the whole film by"                                                                                                                                                                                                                                                                                                                                                                              | Yes. It names the levels; it becomes the place that names the asks' source                                                                                                                                                                                                                                                                                                                                                                             | none                                                                                                                                                                                                                                                                             |
| 4   | `examples/sample-film/content/review/prompt.md:33`                                                          | "judge it at each level: is it true to the source, understood the first time it is heard, and formal standard written language as the rules of the formal register state it?"                                                                                                                                                                                                                                                                                | No. 雅 is read as the register; 达 is narrowed to first hearing                                                                                                                                                                                                                                                                                                                                                                                        | the reviewers                                                                                                                                                                                                                                                                    |
| 5   | the same file, `:29`, the section "Levels"                                                                  | each level judged as a whole, a strong score never making up for a fault                                                                                                                                                                                                                                                                                                                                                                                     | Yes                                                                                                                                                                                                                                                                                                                                                                                                                                                    | the reviewers                                                                                                                                                                                                                                                                    |
| 6   | `src/filmkit/register/standard.md:13-22`, "The order" and the heading of the rules                          | 1 "**信** first, unchanged: every statement keeps its source's scope, …"; 2 "**达**: a first-time listener understands each sentence at one hearing, …"; 3 "**雅**: formal standard written language (规范书面语), concise and exact. …"; "## Rules of 雅 (formal register)"                                                                                                                                                                                 | In part. The order agrees with the precedence ("信 first, unchanged"; "No register repair may narrow or widen a claim"). 信 and 达 are reworded as their application to a film. 雅 is defined as the register. The heading reads R1 to R6 as the rules of 雅, and R5's "no staged contrast, no one-line closer, no forced triad" is what the definition's Clarity item names "stock and templated phrasing". Approved by the owner on 20 November [S4] | `register.rules()` reads from R1 to the next heading; `tests/register/placing.py` reads R1 and R3; `tests/register/test_register_check.py:215` reads the whole text for R3's and R5's quotations; `tests/review/test_prepare.py:140` reads from R1 on. None reads lines 13 to 22 |
| 7   | `src/filmkit/film.py:297-298`, the comment on `LEVELS`                                                      | "in the order a viewer meets them: faithful, conveyed, graceful"                                                                                                                                                                                                                                                                                                                                                                                             | No. The order rests on the precedence; "conveyed" and "graceful" reword Clarity and Elegance                                                                                                                                                                                                                                                                                                                                                           | none. `LEVELS` itself and the validator that refuses another order (`film.py:392-394`) agree                                                                                                                                                                                     |
| 8   | `src/filmkit/film.py:327`, `src/filmkit/review/record.py:7`, `src/filmkit/review/prompts.py:26-28`          | state the levels a film declares, two of them naming the three                                                                                                                                                                                                                                                                                                                                                                                               | Yes                                                                                                                                                                                                                                                                                                                                                                                                                                                    | none                                                                                                                                                                                                                                                                             |
| 9   | spec `formal-register`, requirement "The engine carries the formal register as approved"                    | "its order of 信, 达 and 雅 … as the films' owner approved it on 20 November 2026"                                                                                                                                                                                                                                                                                                                                                                           | Yes, as a description of row 6; it follows row 6                                                                                                                                                                                                                                                                                                                                                                                                       | none                                                                                                                                                                                                                                                                             |
| 10  | spec `review-rounds`, the three requirements on levels                                                      | "the three levels `信`, `达` and `雅`, each with what it asks of the whole film"                                                                                                                                                                                                                                                                                                                                                                             | Yes                                                                                                                                                                                                                                                                                                                                                                                                                                                    | none                                                                                                                                                                                                                                                                             |
| 11  | spec `sample-film`, scenario "The sample's register"                                                        | "the sample's `language_quality` dimension and `雅` level ask for formal standard written language"                                                                                                                                                                                                                                                                                                                                                          | No for the level, which it reads as the register. The requirement's "ask for formal standard written language under 雅" agrees: a dimension that 雅 holds                                                                                                                                                                                                                                                                                              | `tests/register/test_register_check.py:41-47`                                                                                                                                                                                                                                    |
| 12  | `tests/review/test_levels.py:20-24`, `:211-219`                                                             | asks "true", "understood", "graceful"                                                                                                                                                                                                                                                                                                                                                                                                                        | No                                                                                                                                                                                                                                                                                                                                                                                                                                                     | its own assertions on the prompt                                                                                                                                                                                                                                                 |
| 13  | `tests/test_film.py:141-153`, `:168-170`, `:192`                                                            | asks "true to the source, to the other edition and to the words", "understood on first hearing and first sight", "natural, restrained and finished"                                                                                                                                                                                                                                                                                                          | No. 雅 is read by its means and its check                                                                                                                                                                                                                                                                                                                                                                                                              | its own assertions                                                                                                                                                                                                                                                               |
| 14  | `tests/register/test_register_check.py:41-47`                                                               | requires the 雅 level to ask for "formal standard written language"                                                                                                                                                                                                                                                                                                                                                                                          | No. It holds row 1's reading                                                                                                                                                                                                                                                                                                                                                                                                                           | none                                                                                                                                                                                                                                                                             |
| 15  | `tests/captions/test_phrasing.py:217-221`, a case from an English film script                               | "Fidelity preserves meaning, facts, and relationships without distortion, keeping sources, contrary evidence, uncertainty, failure, and limits clear."                                                                                                                                                                                                                                                                                                       | No                                                                                                                                                                                                                                                                                                                                                                                                                                                     | its four phrasing assertions                                                                                                                                                                                                                                                     |
| 16  | `tests/captions/test_timing.py:157-167`                                                                     | 「信达雅要分开看。」「也能行动。」「雅，是用审美和修养。」                                                                                                                                                                                                                                                                                                                                                                                                   | No. It reads the three as apart; it rewords 雅                                                                                                                                                                                                                                                                                                                                                                                                         | its timing assertions                                                                                                                                                                                                                                                            |
| 17  | `tests/captions/cue-timing-segments.json`, English segment 25                                               | "Writing aims for fidelity, clarity and elegance, in that order. Fidelity preserves the meaning: …"                                                                                                                                                                                                                                                                                                                                                          | No. It is the DDWG film's narration as recorded with its word timings when the engine was imported on 30 October 2026                                                                                                                                                                                                                                                                                                                                  | `tests/captions/test_timing.py`                                                                                                                                                                                                                                                  |
| 18  | archived Changes; `CHANGELOG.md:190`, `:568`; the active Change `decide-before-heavy-work`, `design.md:113` | records of their dates                                                                                                                                                                                                                                                                                                                                                                                                                                       | They rest on their dates                                                                                                                                                                                                                                                                                                                                                                                                                               | none                                                                                                                                                                                                                                                                             |

## Goals / Non-Goals

**Goals:**

- Every carrier of rows 1, 2, 4, 7 and 11 to 16 rests on the definition: what states a level quotes its item's first sentence, and what orders them quotes the precedence.
- Each test keeps what it shows (decision 5).
- The register standard's order rests on the definition, by rows S1 to S5 of the sheet put to the owner (decision 6).

**Non-Goals:**

- **Each film's own declaration and prompt** are that film's carriers; each takes the definition in its December edition, as the engine's maintainer recorded on 21 November [S1].
- **Row 17** stays as recorded: its words and its word timings come from one recording of the DDWG film (decision 5).
- **Row 18** stays as written.
- **An engine rule** that a film's `asks` quote the definition: the brief admits none, and the films' own lanes carry their texts.

## Decisions

### 1. Each carrier quotes the sentence it rests on and names the section

- **Rests on:** the definition's "(cite it, do not reword it)" and "The first sentence of each item can be cited alone" [S2]; the shared rules' "Each fact has one source; what repeats it is derived from that source or filled in from it, never maintained beside it."
- **Options:** (a) one engine document holding the whole definition, which the other carriers cite; (b) each carrier quotes the sentence it rests on, word for word, and names the section; (c) each carrier names the section and quotes nothing.
- **Chosen because:** (b). The reviewers read the levels through `{levels}`, so the sample's asks must hold the words themselves, which rules out (c); (a) would keep a second whole copy of the definition beside its source. Every quote names the section 「信、达、雅与外部状态核验」, so that `git grep -n 信、达、雅与外部状态核验` lists every place a later revision of the definition must reach. The English carriers quote the English text, and the one Chinese carrier the Chinese.
- **Trade-off:** a revision of a quoted sentence leaves its quotes behind until a Change brings them along; the search finds them.

### 2. A level asks the definition's sentence; the film's application stands in its dimensions

- **Rests on:** rows 1 and 2; `levels_text` gives each level's asks and, under it, each dimension it holds with what that dimension asks [S3].
- **Chosen because:** what each old ask said of this film is in a dimension of its level after the Change. 信: the README and the concepts are in `subject_and_faithfulness` and `concept_fidelity` already. 达: "a newcomer understands each sentence on first hearing" moves to `narration_and_language`; its picture clause is `picture_and_sync`'s already. 雅: the register is `language_quality`'s and the finished files are `deliverable_craft`'s already. `language_quality`'s last clause moves to `narration_and_language`, under 达, where the definition names idiomatic language. `language_quality` keeps "concise and exact" beside the register, the words the approved standard gives the register (row S4 keeps them). Each dimension keeps its level.

The texts, before and after, in `examples/sample-film/content/film.toml` (a `\` ends a line inside a TOML string). Before:

```toml
narration_and_language = """\
  natural delivery with audible phrase tails and distinct thought pauses; consistent terms."""
```

```toml
language_quality = """\
  formal standard written language (规范书面语) in each edition, concise and exact, by the \
  rules R1 to R6 of the formal register as the prompt states them; each edition idiomatic in \
  its own language, not a translation of the other."""
```

```toml
# The review's three levels, which a first-time viewer judges the whole film by: each asks one
# thing of the film and holds some of the dimensions, every dimension in one level. A review passes
# only when each level does, with every dimension it holds at the floor and no material finding.
[review.levels."信"]
asks = """\
  faithful: every statement says what the cited README says, in its order, and each concept keeps \
  its one rendering and its meaning in both editions."""
dimensions = ["subject_and_faithfulness", "concept_fidelity"]

[review.levels."达"]
asks = """\
  conveyed: a newcomer understands each sentence on first hearing and the picture shows what is \
  said as it is said."""
dimensions = ["narration_and_language", "picture_and_sync"]

[review.levels."雅"]
asks = """\
  graceful: the words are formal standard written language, concise and exact, by the rules \
  of the formal register; and the cover, credits, files and player are finished."""
dimensions = ["language_quality", "deliverable_craft"]
```

After:

```toml
narration_and_language = """\
  a newcomer understands each sentence on first hearing; each edition idiomatic in its own \
  language, not a translation of the other; natural delivery with audible phrase tails and \
  distinct thought pauses; consistent terms."""
```

```toml
language_quality = """\
  formal standard written language (规范书面语) in each edition, concise and exact, by the \
  rules R1 to R6 of the formal register as the prompt states them."""
```

```toml
# The review's three levels, which a first-time viewer judges the whole film by: 信, 达 and 雅 as
# the shared rules define them (section 「信、达、雅与外部状态核验」), each asking the first sentence
# of its item there, word for word, and holding some of the dimensions, every dimension in one
# level. A review passes only when each level does, with every dimension it holds at the floor and
# no material finding.
[review.levels."信"]
asks = """\
  Fidelity (信): meaning, facts, conditions and limits, who does the work and who is \
  responsible, and what is uncertain all stay intact."""
dimensions = ["subject_and_faithfulness", "concept_fidelity"]

[review.levels."达"]
asks = "Clarity (达): the reader understands the text and can judge and act on it."
dimensions = ["narration_and_language", "picture_and_sync"]

[review.levels."雅"]
asks = "Elegance (雅): on top of fidelity and clarity, the writing is fitting and beautiful."
dimensions = ["language_quality", "deliverable_craft"]
```

Parsed, the three asks equal the definition's first sentences as extracted from the shared rules, and the declaration validates [S5].

### 3. The prompt judges each sentence by the levels it states

- **Rests on:** row 4; the template states the levels in its section "Levels", just above.
- **Chosen because:** the sentence then holds no wording of the three, and a sentence's verdict follows whatever the levels ask. The template's fields stay the same set [S5].
- **The text** (`examples/sample-film/content/review/prompt.md`, inside line 33):
  - Before: "Hear each one as speech, at the pace of the narration, and judge it at each level: is it true to the source, understood the first time it is heard, and formal standard written language as the rules of the formal register state it?"
  - After: "Hear each one as speech, at the pace of the narration, and judge it at each level by what the level asks and by the dimensions it holds, as the levels above state them."

### 4. The order of the levels rests on the precedence

- **Rests on:** row 7; the validator refuses levels in another order.

The text, in `src/filmkit/film.py:297-298` (`LEVELS` and `LevelName` do not change):

```python
# Before
# The levels a film's review may declare, in the order a viewer meets them: faithful, conveyed,
# graceful.

# After
# The levels a film's review may declare: 信, 达 and 雅 as the shared rules define them (section
# 「信、达、雅与外部状态核验」), in the order of their precedence there: "When they conflict,
# fidelity prevails over clarity and clarity over elegance."
```

### 5. The tests hold no reading of their own and keep what they show

- **Rests on:** rows 12 to 17; the owner's rule of 20 November that a test comparing two hand-kept copies is no source; and the answer of the steward of the shared rules, who drafted the definition, on 28 November 2026, as its reading as the drafter: a test that uses the definition's words only as sample text for line breaking states no standard, so it may quote a later sentence word for word with a comment naming its source [S8]. The timing case uses them as sample text in the same way, for cue timing.
- **Chosen because:** where a test needs a level's words, it reads the sample's; where it needs some text, a stand-in names no reading; where a case needs a natural sentence of a given shape, it quotes the definition. Row 17 is one recording, its words bound to measured word timings; new words would need a new recording, and the test would lose the real narration it times.

| Test                                                                                                             | What it shows, kept                                                                                         | Change                                                                                                                                                             | Evidence                                                                                                                                                                                                                                                                                                                                                                                                                         |
| ---------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `tests/review/test_levels.py`                                                                                    | the record passes level by level; the prompts state each level with its asks, then its dimensions           | `LEVELS` is the sample's own levels; the prompt assertion takes each asks from it; the import of `Level` goes                                                      | the placement of the dimensions is the sample's, so every other assertion holds as it stands                                                                                                                                                                                                                                                                                                                                     |
| `tests/test_film.py`                                                                                             | a declaration holds the three levels in order, every dimension in one, each asking something                | the three asks become stand-ins                                                                                                                                    | the assertions compare the parsed levels with the same stand-ins                                                                                                                                                                                                                                                                                                                                                                 |
| `tests/register/test_register_check.py::test_the_sample_film_passes_and_its_review_asks_for_the_formal_register` | the sample passes the register check, its review asks for the register, and its template cites `{register}` | the assertion on the 雅 level's asks goes; the dimension's and its place in 雅 stay                                                                                | the register is asked by `language_quality`, which 雅 holds                                                                                                                                                                                                                                                                                                                                                                      |
| `tests/captions/test_phrasing.py::test_english_captions_keep_complements_and_rebalance_short_tails`              | a complement stays with its object, no line ends in "without", "and" or "per", no short tail                | the first passage becomes the third sentence of the definition's Clarity item, quoted as sample text; the case quotes the definition and proves no complement rule | at `8ef48f3` both passages meet all four assertions; the new one phrases as "The meaning arrives whole, in fluent, " / "natural, idiomatic language, " / "without word-for-word rendering of another language, " / "piled jargon, or stock and templated phrasing. " [S5]. With "without", "and" or "or" taken out of the grammar's word lists, the old passage and the new pass alike, so neither proves a complement rule [S9] |
| `tests/captions/test_timing.py::test_a_brief_caption_holds_into_the_quiet_without_moving_the_next_one`           | a brief cue holds into the quiet, and the next cue still starts on its first word                           | the cues quote the Chinese text: `held` the one sentence, a clause of 达's item and 雅's first sentence; `lent` the clause and the one sentence                    | with no reading rate, a brief cue joins its neighbour under 0.25 s of quiet when no sentence ends between them and the joined text fits the limit of 33 characters; in `held` the first two cues fit together and in `lent` both do, so only the sentence end keeps each pair apart: with that guard taken out both halves fail, and with it they pass [S9]                                                                      |

The test texts, before and after:

```python
# tests/review/test_levels.py, before
from filmkit.film import FILM, Level
# The sample film's dimensions in three levels.
LEVELS = {
    "信": Level(asks="true", dimensions=("subject_and_faithfulness", "concept_fidelity")),
    "达": Level(asks="understood", dimensions=("narration_and_language", "picture_and_sync")),
    "雅": Level(asks="graceful", dimensions=("language_quality", "deliverable_craft")),
}
    assert (
        "Levels:\n- 信: true\n"
        f"  - subject_and_faithfulness: {dimensions['subject_and_faithfulness']}\n"
        f"  - concept_fidelity: {dimensions['concept_fidelity']}\n"
        "- 达: understood\n"
    ) in text
    assert (
        f"- 雅: graceful\n  - language_quality: {dimensions['language_quality']}\n"
        f"  - deliverable_craft: {dimensions['deliverable_craft']}\n"
    ) in text

# tests/review/test_levels.py, after
from filmkit.film import FILM
# The sample film's levels, which hold its six dimensions.
LEVELS = FILM.review.levels
    assert (
        f"Levels:\n- 信: {LEVELS['信'].asks}\n"
        f"  - subject_and_faithfulness: {dimensions['subject_and_faithfulness']}\n"
        f"  - concept_fidelity: {dimensions['concept_fidelity']}\n"
        f"- 达: {LEVELS['达'].asks}\n"
    ) in text
    assert (
        f"- 雅: {LEVELS['雅'].asks}\n  - language_quality: {dimensions['language_quality']}\n"
        f"  - deliverable_craft: {dimensions['deliverable_craft']}\n"
    ) in text
```

```python
# tests/test_film.py, before
# Review levels that hold the sample film's six dimensions.
LEVELS = """[review.levels."信"]
asks = "true to the source, to the other edition and to the words"
...
[review.levels."达"]
asks = "understood on first hearing and first sight"
...
[review.levels."雅"]
asks = "natural, restrained and finished"
...
    assert levels["达"] == film.Level(
        asks="understood on first hearing and first sight",
...
    leveled(declared, LEVELS.replace('asks = "natural, restrained and finished"', 'asks = " "'))

# tests/test_film.py, after
# Review levels that hold the sample film's six dimensions, each asking a stand-in text.
LEVELS = """[review.levels."信"]
asks = "what this film asks under 信"
...
[review.levels."达"]
asks = "what this film asks under 达"
...
[review.levels."雅"]
asks = "what this film asks under 雅"
...
    assert levels["达"] == film.Level(
        asks="what this film asks under 达",
...
    leveled(declared, LEVELS.replace('asks = "what this film asks under 雅"', 'asks = " "'))
```

```python
# tests/register/test_register_check.py, before
    # Its two declarations of language ask for the standard's register: the dimension that
    # scores each edition's language, and the level that holds it.
    review, asked = film.FILM.review, "formal standard written language"
    assert asked in review.dimensions["language_quality"]
    assert asked in review.levels["雅"].asks
    assert "language_quality" in review.levels["雅"].dimensions

# tests/register/test_register_check.py, after
    # Its declaration of language asks for the standard's register: the dimension that scores
    # each edition's language, which the level 雅 holds.
    review, asked = film.FILM.review, "formal standard written language"
    assert asked in review.dimensions["language_quality"]
    assert "language_quality" in review.levels["雅"].dimensions
```

```python
# tests/captions/test_phrasing.py, before
    passages = [
        (
            "Fidelity preserves meaning, facts, and relationships without distortion, "
            "keeping sources, contrary evidence, uncertainty, "
            "failure, and limits clear. "
        ),

# tests/captions/test_phrasing.py, after
    passages = [
        # The third sentence of the Clarity item of the shared rules' definition of 信、达、雅
        # (section 「信、达、雅与外部状态核验」), word for word.
        (
            "The meaning arrives whole, in fluent, natural, idiomatic language, "
            "without word-for-word rendering of another language, piled jargon, "
            "or stock and templated phrasing. "
        ),
```

```python
# tests/captions/test_timing.py, before
    held = captions_timing.steady_short_cues(
        [
            cue(0, 2.0, "信达雅要分开看。"),
            cue(2.0, 2.6, "也能行动。"),
            cue(3.4, 5.0, "雅，是用审美和修养。"),
        ],
        33,
    )
    assert [c["text"] for c in held][1] == "也能行动。"
    ...
    lent = captions_timing.steady_short_cues(
        [cue(2.0, 2.6, "也能行动。"), cue(2.75, 5.0, "雅，是用审美和修养。")], 33
    )

# tests/captions/test_timing.py, after
    # Cues that quote the shared rules' definition of 信、达、雅 (section
    # 「信、达、雅与外部状态核验」), word for word.
    held = captions_timing.steady_short_cues(
        [
            cue(0, 2.0, "以信为根，达而后雅。"),
            cue(2.0, 2.6, "达是信得以实现的途径。"),
            cue(3.4, 5.0, "雅，是有文采：在信和达之上，让文字得体而有美感。"),
        ],
        33,
    )
    assert [c["text"] for c in held][1] == "达是信得以实现的途径。"
    ...
    # Together the two cues fit the limit, so only the sentence end that closes the first keeps
    # them apart.
    lent = captions_timing.steady_short_cues(
        [cue(2.0, 2.6, "达是信得以实现的途径。"), cue(2.75, 5.0, "以信为根，达而后雅。")], 33
    )
```

### 6. The register standard's rows go to the owner as a sheet

- **Rests on:** row 6; the spec `formal-register` carries the standard "as the films' owner approved it on 20 November 2026", and the approved original's order, heading and rules are word for word those of the engine's document [S4]; and the answer of the steward of the shared rules, who drafted the definition, on 28 November 2026, as its reading as the drafter: a carrier may quote an item's first sentence word for word, marked as a quotation, then add its own application as a separate sentence, so long as the application does not read as part of the definition and adds no meaning the owner did not give [S8].
- **Chosen because:** his words change only by his answer, row by row. The sheet below was put to him word for word on 28 November 2026, each row to be answered alone [S7]. In S2 to S4 the sentence after the quotation opens "In a film,", so that it reads as the film's application and not as part of the definition. None of the rows touches R1 to R6: with every row applied, `register.rules()` returns the same bytes, so every film's `{register}` stays the same, and the forms and quotations the tests read stay where they are [S5].
- **His answer:** the same day the owner gave the engine's maintainer a go-ahead to the sheet's recommendation, which was all five rows as put. The maintainer read it, as likely, as approval of the five rows as put and restated that reading to him; it is a reading of a go-ahead, not an approval given row by row, and his words are under item C-6 of the owner's record [S7]. The rows go into `src/filmkit/register/standard.md` as the sheet puts them. The document's opening line, which is the engine's own, states in the designed form what holds: the standard made final on 20 November 2026, and the citations and the heading of 28 November 2026 by rows S1 to S5 of a sheet put to the owner, with the maintainer's reading of his go-ahead and the items of the owner's record. The `formal-register` delta states the citations and the heading of 28 November 2026.

**The sheet, as put to the owner**, in `src/filmkit/register/standard.md`, section "The order" and the heading after it.

| Row | Before (approved 20 November 2026)                                                                                                                                                                                               | After (put on 28 November 2026)                                                                                                                                                                                                                                                                                                                                     | Rests on                                                                                                                                  |
| --- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------- |
| S1  | (the heading "## The order", then item 1)                                                                                                                                                                                        | a paragraph under the heading: 信, 达 and 雅 are the three of the shared rules' one definition (section 「信、达、雅与外部状态核验」); each item below opens with the first sentence of its item there, and their order is that definition's precedence: "When they conflict, fidelity prevails over clarity and clarity over elegance."                            | the definition's precedence, which item 1's "first" states as an order                                                                    |
| S2  | 1. **信** first, unchanged: every statement keeps its source's scope, subject, modality and qualifiers, and each concept keeps its approved rendering (`content/concepts.toml`). No register repair may narrow or widen a claim. | 1. **信**: "Fidelity (信): meaning, facts, conditions and limits, who does the work and who is responsible, and what is uncertain all stay intact." In a film, every statement keeps its source's scope, subject, modality and qualifiers, and each concept keeps its approved rendering (`content/concepts.toml`). No register repair may narrow or widen a claim. | the Fidelity item's first sentence; "first" moves to S1                                                                                   |
| S3  | 2. **达**: a first-time listener understands each sentence at one hearing, at the narration's pace: a clear subject, familiar collocations, no double negation, no abstract noun standing for a mechanism.                       | 2. **达**: "Clarity (达): the reader understands the text and can judge and act on it." In a film, a first-time listener understands each sentence at one hearing, at the narration's pace: a clear subject, familiar collocations, no double negation, no abstract noun standing for a mechanism.                                                                  | the Clarity item's first sentence                                                                                                         |
| S4  | 3. **雅**: formal standard written language (规范书面语), concise and exact. Plain does not mean colloquial: a sentence is plain when it is clear, not when it sounds like conversation.                                         | 3. **雅**: "Elegance (雅): on top of fidelity and clarity, the writing is fitting and beautiful." In a film, the words are formal standard written language (规范书面语), concise and exact. Plain does not mean colloquial: a sentence is plain when it is clear, not when it sounds like conversation.                                                            | the Elegance item's first sentence; the item states concision as a means to 雅                                                            |
| S5  | ## Rules of 雅 (formal register)                                                                                                                                                                                                 | ## Rules of the formal register                                                                                                                                                                                                                                                                                                                                     | R5's "no staged contrast, no one-line closer, no forced triad" is what the definition's Clarity item names "stock and templated phrasing" |

### 7. Edition

- **Chosen because:** no behaviour of the engine changes and no film's output bytes change, so the Change asks for no release of its own: it goes in the patch after 0.36.0, whose content was prepared before the Change landed (`aa9591c`). Its Changelog entry stands under `Unreleased`, `Changed`, above 0.36.0 (task 5.1): the sample film's levels and prompt cite the definition, the tests hold no reading of their own, and the standard's order cites it by rows S1 to S5, with the provenance decision 6 states.

## Risks / Trade-offs

- [The definition is revised again] → `git grep -n 信、达、雅与外部状态核验` lists every quote, and a Change brings them along.
- [The sample's reviewers score a clause under another level than before] → the sample only; its texts are written for the tests, and no film's review moves.
- [The sample's graph records bind its declaration or prompt] → its next build makes them again; no released film is touched.

## Migration Plan

The Change is built in a clone on the head of the lane `work/20261128-document-the-engine` and landed there by the engine's maintainer. Group 4 rests on the owner's go-ahead of 28 November 2026, as decision 6 states it [S7]. Every task runs light: the focused tests named in each task, at nice 15, each under two minutes. The release proves the archived head once under its ticket. To roll back, restore the files of the Impact list.

## Open Questions

None. The two this design asked were answered on 28 November 2026:

- **Rows S1 to S5:** the owner's go-ahead of 28 November 2026, which the engine's maintainer read as approval of all five as put (decision 6) [S7].
- **A sentence other than an item's first, quoted alone:** the definition says "The first sentence of each item can be cited alone." The steward of the shared rules answered, as its reading as the drafter, that this grants it to each first sentence only, and that a test that uses the words only as sample text for line breaking states no standard, so it may quote them word for word with a comment naming the source; it named 「达是信得以实现的途径。」 a clause, not a sentence, of the Chinese text [S8]. Decision 5 keeps its caption cases, each with that comment.

## Sources

- **[S1]** Item C-6 of the owner's record (`build/evidence/owner-words.md` in the engine maintainer's local evidence), read on 2026-11-28: the owner's request of 2026-11-21 with his words, relayed to the engine's maintainer by the steward of the shared rules, who drafted the definition; the definition's commit the same day; and the state that the three films' files change with their December editions.
- **[S2]** The shared rules, `~/projects/agentic-workstation-notes/rules/AGENTS.md`, section 「信、达、雅与外部状态核验」, read on 2026-11-28 at commit `00fc59c`, with `git log` of the file: the definition landed in `56db9f0` (2026-11-21); 信's item gained "who does the work" in `096bb7d` (2026-11-23); the Chinese 雅 item changed its wording in `8310236` (2026-11-25).
- **[S3]** The engine at `8ef48f3` (`measure-balance-on-content` archived, after 0.35.0), read on 2026-11-28 with `git grep` over its tracked files: every site of the Context's table.
- **[S4]** `build/evidence/formal-register/standard.md` in the engine's canonical checkout, read on 2026-11-28: the draft the films' owner made final on 20 November 2026 (item C-4 of the owner's record); its section "The order", the heading of its rules and R1 to R6 are word for word those of `src/filmkit/register/standard.md` at `8ef48f3`; a section after them, marked superseded on 21 November, is not in the engine's document.
- **[S5]** Runs on 2026-11-28 in the canonical checkout at `8ef48f3`, with its environment's Python under `-I -B` and the sample film as `FILMKIT_ROOT`, writing no tracked file: `english_grammar.phrases` and `timing.steady_short_cues` on the old and the new test texts of decision 5; the sample's review declaration with the texts of decision 2, parsed by `tomllib` and validated by `filmkit.film.Review`; the template's fields before and after decision 3; and `register.rules()`, the R1 to R6 bodies that `tests/register/placing.py` reads and the quotations of `contractions.yml` and `marks.yml`, on the document with rows S1 to S5 applied, each the same as at the base.
- **[S6]** Item C-6 of the owner's record, its reading again of 2026-11-28: the audit that found the sample's gloss unchanged in the eight releases since the definition landed, and the drafter's brief that followed it.
- **[S7]** Item C-6 of the owner's record, read on 2026-11-28: the sheet of rows S1 to S5 (SHA-256 `017c0b0cb268882aa9d8d29c918f801b277a8a35a6db2be017dcc8352a91b00f`), put to the owner on 2026-11-28 with the options all five, only S2 to S4, or none, and the recommendation all five; his go-ahead to the recommendation, which the engine's maintainer read, as likely, as option 1 and restated to him; his words.
- **[S8]** The same item C-6: the answer of the steward of the shared rules, who drafted the definition, on 2026-11-28, given as its reading as the drafter, to the two questions the draft asked of it.
- **[S9]** The independent review of this Change on 2026-11-28 and the runs that answered it, in the engine maintainer's local evidence: with "without", "and" or "or" taken out of the English grammar's word lists, the phrasing case's old and new passages pass alike; with the join's sentence-end guard taken out of `timing.steady_short_cues`, both halves of the timing case fail, and with it both pass.
