## Context

The engine at `fd7388bb` (tag `v0.40.0`), read on 30 November 2026 [S2]. Paths are below `src/filmkit/` unless named otherwise, and lines are at `fd7388bb`. Of the files this design cites, the 0.41.0 lane at its head `57c3b0f9` has changed `CHANGELOG.md`, the supply's row of `docs/verbs.md` and `tests/conftest.py`, whose `copied` now stands at `:311`. This Change opens after `name-each-pronunciation-fault-once` and `name-a-segment-whose-thoughts-do-not-read` [S7]; task 1.1 reads every site again at the lane's base, and every requirement as the lane's earlier Changes leave it, their pending deltas included.

- **The requirement this Change modifies, as the lane leaves it.** The lane's open Change `run-the-cmudict-test-in-every-proof` [S9] modifies film-engine's "One command checks a film's sources at once": its scenario "Where no model is supplied" runs `filmkit check --read-only` after `filmkit supply source`, which that Change adds in place of the withdrawn `filmkit supply --source-only`. This Change's delta carries that text and adds the caption terms to it, so that archived after it, it keeps the lane's scenario.
- **How a caption term is declared and read.** Each edition's table may declare `caption_terms`, words kept as written (`film.py:71-76`). The captions read them through `phrasing.caption_terms` (`captions/phrasing.py:57-60`): a segment that authors `caption_phrases` keeps its lines, and any other is broken by the phrasing its language declares, with the edition's terms (`:63-72`). The English phrasing, `english-grammar`, reads a term as its words, each as `_word` reads a caption token, lowercased without the punctuation around it (`captions/english_grammar.py:392-400`); within each caption sentence (`sentences`, `:77-97`) it prefers the layout that splits the fewest terms, matching a term only where a sentence's words hold it in a row (`_splits_term`, `:465-471`; `phrases`, `:525-542`). A term with no non-empty word is one none of whose words, as `_word` reads them, holds a character: `""`, `"  "` and `"—"` among them. It keeps nothing whole. The Chinese phrasing, `full-width-punctuation`, keeps no term (`captions/full_width_punctuation.py:106-109`). The requirement is caption-text's "A declared caption term stays on one line whatever its case" (`openspec/specs/caption-text/spec.md:117-134`), which lets a term longer than a line take the fewest splits.
- **What else reads a term.** The concept check reads each term as a place named `en caption term '<term>'`, formed at `concepts.py:327`, and the register check reads the same places (`register/__init__.py:401`). Neither asks whether the edition says it, and the concept check is asked only where a film declares a contract (`concepts.py:510-511`).
- **What the check asks.** Its questions and their order (`check.py:68-82`), each answered in `words` (`:312-353`); where the declaration does not load, every question from `source` to `subsets` is marked as not asked (`:389`); every finding refuses (`:391`), and the only reports that refuse nothing name what the check could not judge. No question reads the caption terms against the narration.
- **What a term's removal restales.** `caption_terms` stands in the `[editions.<code>]` table, which every node binds through the declaration's tables (`graph/bindings.py:47`, `:51`, `:79-84`; `narrate` at `graph/chain.py:190`), each by the digest of its canonical JSON (`graph/records.py:205-215`); `filmkit build` refuses a stale `narrate` (`openspec/specs/run-records/spec.md:243`).
- **What the probe met** [S4]. On a copy of the sample at `fd7388bb`, the English terms gained "stored away as truth", which no segment says: every question but `source`, which names the unsupplied source, found nothing.
- **What the films hold** [S4], measured on 30 November 2026, each term's words read as the English phrasing reads them, sentence by sentence; no film declares a Chinese term:

  | Film, at                                                  | Engine pinned        | English terms | Said where the phrasing breaks | Said only in authored lines | Said by none |
  | --------------------------------------------------------- | -------------------- | ------------- | ------------------------------ | --------------------------- | ------------ |
  | sample, `fd7388bb`                                        | the engine itself    | 2             | 2                              | 0                           | 0            |
  | ETHOS film, December lane head `592cf2d`                  | `v0.40.0`            | 45            | 37                             | 8                           | 0            |
  | ETHOS film, `dev` `65a7519`                               | `v0.22.3`            | 48            | 38                             | 8                           | 2            |
  | full DDWG film, `dev` `697f793`                           | `v0.22.3`            | 33            | 18                             | 11                          | 4            |
  | essentials film, `dev` `52483aa`                          | `v0.22.3`            | 25            | 24                             | 0                           | 1            |
  | fused DDWG film, preview copy of chapters 1 to 5          | a 0.35.0 build, path | 33            | 7                              | 0                           | 26           |
  | fused DDWG film, preview copy of chapters 6 to 11         | a 0.35.0 build, path | 33            | 11                             | 0                           | 22           |
  | fused DDWG film, both copies' narration, chapters 1 to 11 | as its copies        | 33            | 13                             | 0                           | 20           |

  The ETHOS film's two at `dev` are the two its December lane held at `52a50a0` and removed in `44815ec`, with the third that the approved texts stopped saying [S5]. The full DDWG film's four are "sources of truth", "release owner", "human–AI collaboration" and "something others can safely rely on"; the essentials film's one is "someone should have said"; the fused copies declare the full DDWG film's list. In every film, phrasing each segment that the phrasing breaks with its terms and again without its unsaid terms gives the same lines.

## Goals / Non-Goals

**Goals:**

- `filmkit check` names each caption term that its edition does not say, or whose phrasing keeps no term, once, with its one remedy.
- One reading of a term's words, the phrasing's, for its line breaks and for the check; one name of a term's place.
- Every film's output bytes kept.

**Non-Goals:**

- The rules of a segment's authored caption lines: today `segment_caption_phrases` refuses lines that do not hold the narration, pass the limit or cross a sentence when the captions are made (`captions/phrasing.py:73-86`); the question `captions` is where that check would join, before narration.
- Refusing a term said only by a segment that authors its lines (decision 1).

## Decisions

The drafter took these decisions on 30 November 2026 for the engine's maintainer, who confirmed them on 30 November 2026, when the Change opened in the 0.41.0 lane; the coordinator of the 0.41.0 drafts confirmed decisions 4 and 6 the same day, on the independent reading's recommendation [S10].

### 1. What it is for a line to hold a term

- **Options:** (a) a caption sentence of the edition's narration says the term's words in a row, read as the phrasing reads a caption's words, whether or not the segment authors its lines; (b) a segment that the phrasing breaks says it, so that the term binds a break; (c) a caption line holds the term whole.
- **Chosen:** (a). A term with no non-empty word (Context) is said by none. A segment says a term only through a `text` that is a string (`require_said_terms`), so a segment that states no text, which `readings` names, says none.
- **Reason:** a term whose words the edition says states something true of its captions wherever their lines come from, and one it does not say states nothing; the reader's three terms are of that kind [S3]. (b) refuses the ETHOS film's 8 terms and the full DDWG film's 11 that only segments authoring their lines say [S4], which the phrasing reads again as soon as such a segment's lines are dropped. (c) refuses a said term longer than a line, which caption-text lets the phrasing split, and judges authored lines, a Non-Goal. A term with no non-empty word would otherwise pass (a) in any sentence, or wherever a dash stands alone, while it keeps nothing whole.
- **Scope:** every edition whose phrasing keeps terms.

### 2. A question of its own, `captions`

- **Options:** (a) a question `captions`, after `readings`; (b) the loader, under `declaration`; (c) the concept check, which reads each term as a place.
- **Chosen:** (a). One function of `captions/phrasing.py` asks every edition in the film's order and refuses with every unsaid term at once, as `anchors.require_editions` refuses for every script; the check catches that refusal alone.
- **Reason:** (b) refuses before any work in every command (`film.py:876-881`), `filmkit edit` among them, which is how the words that say a term change; (c) is asked only of a film that declares a concept contract. A question of its own is where the authored lines' rules join later (Non-Goals). After `readings`, it stands among the questions marked as not asked where the declaration does not load (`check.py:389`), with no code of its own for that case.
- **Scope:** every film's verdict gains the key `captions`, as 0.40.0's verdict gained `references`.

### 3. A phrasing that keeps no term

- **Chosen:** each phrasing in `PHRASINGS` states how it reads a term's words, or that it keeps none. In an edition whose phrasing keeps none, every declared term is named: "`zh caption term '<term>'`: the phrasing full-width-punctuation, which zh declares, keeps no term on one line; remove it from editions.zh.caption_terms in content/film.toml".
- **Reason:** such a term states what the engine never does; no film declares one [S4], so no film pays for it.
- **Scope:** `captions/phrasing.py`.

### 4. What a finding says, and where its place is named

- **Chosen:** one line a term, its place first, with no edition prefix: "`en caption term '<term>'`: no sentence of the English narration says its words; remove the term, or correct it to the words the narration says, in editions.en.caption_terms of content/film.toml", the language named by its English name (`filmkit.languages`). One function beside `caption_terms` in `captions/phrasing.py` (`:57-60`), which owns the declared terms, gives a caption term's place; `concepts.edition_places` (`concepts.py:327`) and the question read it.
- **Reason:** a caption term follows the narration, the film's approved text, so the remedy is in the term; a line that offered to say the term would point a film at its approved narration to suit a line-break hint (C-5) [S6]. Each finding names its place once, and the same place reads the same, from one function, in the three questions that read it; beside the terms it serves, the function keeps the caption phrasing, which the build's caption steps and the edit import, from importing the concept check.
- **Scope:** the question `captions`, `captions/phrasing.py` and `concepts.edition_places`.

### 5. One reading of a term's words

- **Chosen:** `captions/english_grammar.py` gains one function that gives a caption sentence's tokens and their words, which `phrases` reads (`:530-535`) and which the English reading of a term reads to say whether a sentence holds the term's words (`caption_term_words`, `:397-400`) in a row; `captions/phrasing.py` asks each edition's terms against the texts of its segments through the phrasing's reading (decision 3).
- **Reason:** the question holds a term to the words the phrasing binds, read once.
- **Scope:** `captions/english_grammar.py` and `captions/phrasing.py`; every line the phrasing makes keeps its bytes.

### 6. A refusal, not a warning or a declared exception

- **Options:** (a) the question refuses; (b) it warns; (c) a film declares an exception for a term it keeps unsaid.
- **Chosen:** (a).
- **Reason:** an unsaid term is a stale declaration: it binds no line (decision 8), no viewer meets it, and yet the register and concept checks read it as words a viewer meets; and a term mistyped against the narration stops binding without a word. Removing it moves no caption line [S4]. (b) adds a third verdict state to a check whose every finding refuses (Context), and a check that passes with a warning is how the reader's three terms stood unseen; (c) keeps a second declaration to excuse a false first one, with no delivered film behind it.
- **Scope:** the question `captions`.

### 7. Breaking, and what a film does

- **Chosen:** 0.41.0's Changelog marks the question **Breaking:** under `Changed`. A film adopts by removing each term the check names from its edition's `caption_terms`, or correcting it to the words its narration says; a film whose terms are all said adopts with no change, and its verdict gains `captions`. By the films' state [S4]: the sample and the ETHOS film's December lane adopt with no change; the ETHOS film's `dev` holds the 2 terms its December lane has removed; the full DDWG film removes or corrects 4 and the essentials film 1, each when it adopts from 0.22.3; the fused DDWG film, 20, at its first release on 0.41.0 or later; a preview copy, 26 or 22, only if it is bound to 0.41.0, since each is bound to a 0.35.0 build.
- **Reason:** this engine's Changelog marks **Breaking:** what a film must answer in its sources to adopt, and a film with an unsaid term must, as 0.40.0's entries name each film's state.
- **Scope:** each film at its adoption of 0.41.0 or later.

### 8. No film's output bytes change, and how the Change shows it

- **Chosen:** the question reads and writes nothing else, and a film that removes an unsaid term keeps every caption line: the phrasing matches a term only where a sentence's words hold it in a row (`_splits_term`), so an unsaid term binds no break; in every film measured, no segment's lines differ without its unsaid terms [S4]. Task 2.1 shows it on a case; task 1.3 hashes the sample's verdict and its two occurrence plans at the lane's base, task 5.1 at the head: the plans equal, the verdict equal but for the key `captions` with no finding; task 5.2 shows that nothing below `examples/` changed.
- **Reason:** the engine contract keeps every film's output bytes (`AGENTS.md`, "Engine Contract"); the verdict is the check's record, below `build/evidence/check/`.
- **Scope:** every film.

### 9. The tests and each file's room

- **Measured:** at `fd7388bb`, by ETHOS `0.2.0-beta.12`'s counter, effective lines and room under 500 [S4]: `check.py` 298 (202), `captions/phrasing.py` 90 (410), `captions/english_grammar.py` 443 (57), `concepts.py` 356 (144); `tests/captions/test_phrasing.py` 91 (409), `tests/test_check.py` 371 (129), before the two Changes before this one add their cases.
- **Chosen:** the reading's cases in `tests/captions/test_phrasing.py`; the question's on the supplied copy of the sample in `tests/test_check.py`, or in `tests/test_check_captions.py` where `tests/test_check.py` would pass 500, which takes the `copied` fixture from `tests/conftest.py` (`:312`); the restated case that asks every question at once (`tests/test_check.py:88-124`) stays in `tests/test_check.py`.
- **Reason:** ETHOS's pre-commit hook refuses a staged file of more than 500 effective lines.
- **Scope:** the files this Change edits.

### 10. The release and the landing check

- **Chosen:** 0.41.0, under `Changed`, marked **Breaking:**, after `run-the-cmudict-test-in-every-proof`, whose text of film-engine's requirement this delta carries (Context), and after the two Changes before it, with which it shares only files: `tests/test_check.py`, `check.py`'s docstring and `concepts.py`. The landing check, as each Change's since `one-proof-per-head`'s decision 6 [S8]: once the Change's last code commit stands beneath the head, `ethos prove --host --execute --gate native-static --gate native-behavior --gate node-behavior --change refuse-a-caption-term-no-line-holds --expect-head <head> --json`, in a host ticket of its own, in the bootstrapped lane.
- **Reason:** a minor release carries a **Breaking:** entry in this engine's Changelog, and 0.41.0 is one.
- **Scope:** this Change's entry in 0.41.0's Changelog and its own landing check.

## Risks / Trade-offs

- [A film that edits its texts is refused for a term that its edit stopped saying] → the line names the term and its remedy; the edit is the time the term stopped being true.
- [A term's removal outside an engine adoption restales both editions' narration, since `narrate` binds the editions table whole (Context)] → at an adoption every node is stale anyway; narration binding a field it does not read is the graph's own matter, for which the engine's maintainer opens a queue row at the planning of the release after 0.41.0.
- [A chapter copy of a film declares the whole film's terms] → it is refused, once bound to 0.41.0, until it keeps its own chapters' terms; the fused film's preview copies are such copies (decision 7).
- [A term said only across a caption sentence's end is named] → the phrasing could not keep it whole there either.
- [A segment that states no text, which `readings` names, says no term] → `captions` names a term that only it said; restoring the text clears both findings.

## Migration Plan

Built in the 0.41.0 lane on the head of `name-a-segment-whose-thoughts-do-not-read`, after `run-the-cmudict-test-in-every-proof` (decision 10), and released in 0.41.0. A film adopts by removing or correcting each term the check names (decision 7). Each commit runs the hook and its task's focused tests; the landing check runs once (decision 10). To roll back, a film pins 0.40.x.

## Open Questions

None.

## Sources

- **[S1]** The engine's queue of 28 November 2026, section "The queue", row 6l, in its copy `build/evidence/refuse-a-caption-term-no-line-holds/sources/triage-engine-drafts-2026-11-28.md`, made whole by task 1.2 and listed in that folder's `SHA256SUMS`.
- **[S2]** The engine at `fd7388bb` (tag `v0.40.0`), read through Git on 30 November 2026, with its main specs.
- **[S3]** The independent reading of the ETHOS film's December round 3, finding m6 and section "Faults outside the round", copied by task 1.2 to `.../sources/reading-r3.md`.
- **[S4]** This Change's measure, in its copy `build/evidence/refuse-a-caption-term-no-line-holds/measure/`, made whole by task 1.2 and listed in that folder's `SHA256SUMS`, each script with its output, run on 30 November 2026: `probe_check.py`, each question of the check on a copy of the sample at `fd7388bb` with one term added; `probe_caption_terms.py`, each film's English terms against its narration as the English phrasing reads them, and each segment's lines with and without its unsaid terms; `room.py`, the effective lines by ETHOS `0.2.0-beta.12`'s interpreter.
- **[S5]** The films' repositories, read through Git on 30 November 2026: the ETHOS film's `content/film.toml` and `content/en/film-script.json` of its December lane at `52a50a0`, `44815ec` and `592cf2d`, and of its `dev` at `65a7519`; the full DDWG film at `697f793`; the essentials film at `52483aa`; each film's `pyproject.toml` for its engine pin. The fused DDWG film's two preview copies as files.
- **[S6]** The engine maintainer's record of the owner's words, `build/evidence/owner-words.md`: C-14 (a flaw is repaired fully) and C-5 (a fault is fixed at its owner).
- **[S7]** The Changes `name-each-pronunciation-fault-once` and `name-a-segment-whose-thoughts-do-not-read`, in `openspec/changes/` of the 0.41.0 lane.
- **[S8]** The Change `one-proof-per-head`, `openspec/changes/archive/2026-11-30-one-proof-per-head/`, design decision 6.
- **[S9]** The Change `run-the-cmudict-test-in-every-proof`, `openspec/changes/run-the-cmudict-test-in-every-proof/` of the 0.41.0 lane at `57c3b0f9`, `specs/film-engine/spec.md`.
- **[S10]** The independent reading of this draft, 30 November 2026, section "The refusal itself", copied by task 1.2 to `.../sources/reading-6l.md`.
