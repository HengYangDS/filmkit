## Context

The organization audit of filmkit and the three films (28 November 2026, item G-3 of the owner's
record) was read again on 13 December 2026 [S1, S2]. Of its 21 findings, the re-audit counts 4,
5 and 14 as partly closed and proposes one Change for what remains of them (its section 2, order
5). This Change answers findings 5 and 14; decision 1 states where finding 4 went. Every site
below is cited at `7b4620bc`, `dev` of the engine's canonical checkout (0.46.0 and its
`Unreleased` section), and was read again there on 14 December 2026. The films read are the
sample at that head, `ddwg-film` on `dev` at `28f7a238`, and `ethos-film` on `dev` at `10ac67a9`
and on its December lane at `159b1b8`; each of its scripts holds 57 thoughts at either commit.

### Finding 5: where a Latin letter is ASCII still

- `narration/flow.py:98` takes the Latin word from `languages.word("latin")`.
- `LATIN_PART = [A-Za-z'’]+` at `:101` splits the word into the parts whose syllables are
  counted, so a non-ASCII Latin letter splits it as a hyphen does.
- `latin_syllables` at `:490-496` keeps a part's letters by `[^a-z]` (`:493`).
- Both came with `control-the-speaking-rate` (0.45.0). They contradict `film-engine`, "Script and
  punctuation classes are defined once".
- The classes stand once in `languages/scripts.json` (`latin`, `apostrophes`), and
  `languages.pattern` builds a character class from them (`languages/__init__.py:279-296`).
- The flow counts syllables of a thought's text only: `syllables` (`narration/flow.py:479-487`)
  has one caller, `articulation_rate` (`:558-563`), which a take's flow (`:403`), the thoughts'
  measures (`:550`) and `thought_rates` (`:570`) call.
- Two texts state the measure in words, each part of a Latin word "between its hyphens or stops":
  the module docstring (`:26-29`) and `RATE_METHOD` (`:74-79`), which `CONTINUITY_METHOD` holds
  (`:80-85`). `rate_record` and `continuity_record` write them as their records' `method` (`:601`,
  `:660`), and the review's measurement holds both records (`review/measurement.py:504-505`).
- `filmkit review prepare` writes that measurement into each round as `measurements.json`
  (`review/round.py:270`), an input that each reviewer prompt names (`review/prompts.py:80-86`).
  The production review binds the films, the script and the composition by their SHA-256, not the
  measurement (`delivery/verification.py:317-327`), and `filmkit verify --release` holds the
  published review to that check (`delivery/reproduction.py:303-309`). Neither film tracks a
  measurement.
- No segment text of the sample's, `ddwg-film`'s or `ethos-film`'s scripts holds a Latin letter
  beyond ASCII: a scan of every string under each film's `content/` on 13 December 2026, and of the
  segment texts again on 14 December 2026. Such letters stand only in pinyin reading targets and
  readings and in the casts' reference texts (ēthos), none of which the flow counts.
- The register's shared rules use ASCII classes, but for other things:
  - `register/styles/register/marks.yml:20` passes a double hyphen before `[A-Za-z]`, a command's
    flag (`:6-8`).
  - `questions.yml:10` passes a question mark before a character of a web address (`:3-4`).
- `let-each-language-own-its-forms` (0.39.0) says of these two rules that they "state ASCII edges
  of an identifier" [S3, Context, line 6], and left them. Its decision 3 put `\p{Latin}` in
  English's own rule files [S3, lines 88-93].

### Finding 14: the layout page and the place rule

- `filmkit.places` derives each edition's script, cast, pronunciation, readings, reference
  recording and cover (`places`, `places.py:36-47`), the film's identity recording (`IDENTITY`,
  `:18-19`) and each rate reference at its tempo (`rate_reference`, `:50-53`; 0.45.0).
- `docs/film-layout.md:17-29` lists every one of them but the rate references, and its cast row
  (`:21`) does not name `rate_references`, which a cast holds (`declared_sources.py:504-514`).
  `ddwg-film` tracks two rate references (`assets/audio/en/narration-reference-tempo-0.85.wav`
  and `-0.92.wav`).
- One part of the page is already held to the place rule: `tests/test_gates_registry.py:87-109`
  reads the carrier block of the sources the engine writes and derives its paths from
  `places("*", "")`. The place table has no such test.
- No `__init__.py` stands below `tests/`, and the suite's configuration
  (`.config/checks/pytest/pytest.toml`) sets no import mode, so pytest 9.2.0 takes its default,
  `prepend`, which imports each test file by its file name: two test files of one name fail to
  import in one run [S4, M3]. `tests/graph/test_places.py` already holds the name
  `test_places.py`; `conftest.py` is the one name that two Python files below `tests/` share.

## Goals / Non-Goals

**Goals:**

- Every reader of a Latin letter in the flow takes it from the one class, and the method that the
  measurement records describes the measure the flow takes.
- The layout page names every place the place rule derives, and a test fails while it does not.

**Non-Goals:**

- Finding 4, which leaves this Change (decision 1).
- The flow's vowel estimate keeps its rules, a final silent e and the -le ending (Risks).
- The register's shared rules keep their ASCII edges (decision 2).

## Decisions

### 1. Finding 4 leaves this Change for one of its own on the skeleton's archive

- **Rests on:** the first independent reading of this Change's draft [S4, M1]. Finding 4 changes
  the functions that the open Change `hold-the-film-skeleton-once` (committed at `4563b10f`)
  rewrites: `film.timeline_values` (`film.py:562-593`), the assembly's read of the script
  (`soundtrack/assembly.py:529-545`), `follows_script`, `stage_places` and
  `candidate_picture_inputs` (`picture/rendering.py:68-131`), `authored` and `staging`
  (`graph/bindings.py:113`, `:240`) and `parts` (`graph/records.py:168`). The skeleton's task 2.2
  moves the reads of a script's content into `script.read`, the assembly's
  `read(edition.script)` and the stage's `read_bound(places["script"])` among them, and its ADDED
  `run-records` requirement makes every node that binds a script, whole or by a part, bind
  `chapters.order` with it. Findings 5 and 14 touch none of these functions and modify no
  requirement that the skeleton modifies.
- **Decided:** this Change keeps its name, answers findings 5 and 14 alone, and opens on `dev` at
  `7b4620bc`. Finding 4 is drafted again as a Change of its own on the archive of
  `hold-the-film-skeleton-once`, from that archive's code and specifications.
- **Scope:** finding 4's decisions, tasks and requirements leave this Change: its additions to
  `film-engine` and `run-records` and its modification of `narration-anchors`.
- **Considered:**
  - (a) Finding 4 kept here and the Change opened after the skeleton's archive: findings 5 and
    14, which change no film's source or delivered file, would wait on a breaking Change.
  - (b) Finding 4 kept here, whichever of the two Changes lands second rebasing on the other: the
    same functions would be written twice, once against code that the skeleton replaces.
- **Chosen because:** each finding is written once, on the code it changes.
- **Decided by:** the engine's maintainer, 14 December 2026, on the first independent reading
  [S4, M1].

### 2. The flow reads a Latin letter by the one class; the register's identifier edges stay

- **Rests on:** Context, finding 5.
- **Decided:**
  - `LATIN_PART` is a run of the classes `latin` and `apostrophes`
    (`languages.pattern("latin", "apostrophes")`).
  - `syllables` reads a text in Unicode's canonical composition (NFC) first, so that a text in
    its decomposition parts as its composed one. `latin_syllables` keeps the part's letters of
    the class `latin`, each read as its base letter: Unicode's canonical decomposition, its
    combining marks dropped. It then drops a final silent e and counts vowel groups as now.
  - `RATE_METHOD` and the module docstring state this measure, as the requirement does: for each
    run of a Latin word's letters and apostrophes, the vowel groups of its letters, each read as
    its base letter, a final silent e dropped except in -le, one at least. `CONTINUITY_METHOD`
    holds `RATE_METHOD` and follows it.
  - `marks.yml` and `questions.yml` stay as they are.
- **Considered:**
  - (a) The class without base letters. é would read as a consonant, and résumé would count one
    syllable where it counts two today.
  - (b) Also keep an accented final e (café) and part a vowel group at a diaeresis (naïve, Zoë).
    That is right for those words, but no film's thought holds such a word, so it would be a part
    that only a future need uses. It would join in `latin_syllables`.
  - (c) `\p{Latin}` in the two register rules. A flag and an address are ASCII by their own
    grammar, and `--résumé` would then pass as a flag.
- **Chosen because:** the flow then reads a Latin word, its parts and its letters by one class,
  as the requirement asks, an accented vowel reads as the vowel it marks, and the recorded method
  states the measure the figures come from.
- **Bytes:** no segment text of the three films holds a Latin letter beyond ASCII (Context), so
  every syllable count, rate, flow record and judgment keeps its value; task 5.1 counts it again
  on the films. The review's measurement changes in two strings, the `method` of its speaking
  rates (`thought_rates`) and of its thought continuity (`thought_continuity`), and in no figure.
  No record binds the measurement and no release compares it (Context), so a film that adopts the
  release meets the new text in its next review round's measurement and makes no new review for
  it. The Changelog names the two strings.

### 3. A test holds the layout page's places to the place rule

- **Rests on:** Context, finding 14.
- **Decided:**
  - The page gains a row, `assets/audio/<code>/narration-reference-tempo-<tempo>.wav`: a rate
    reference of the edition, its reference recording slowed to a tempo, one for each tempo the
    cast's `rate_references` holds. The cast row names `rate_references`.
  - The test file `tests/test_film_layout.py`, named for the page, derives the patterns of every
    place that `filmkit.places` derives:
    - each field of `places("<code>", "<slug>")` but its folder;
    - `IDENTITY`;
    - `rate_reference` of that reference at `<tempo>`.
  - The test reads every table the page holds and finds the place table by its header's first
    cell, `Path`, so that a table added above it changes nothing. It fails on each pattern that
    the table's first column does not hold.
  - It reads the other direction too: a path the table states with a placeholder (`<code>`,
    `<slug>`, `<tempo>`) must be a pattern the rule derives. The page's rows for the film's own
    files carry no placeholder and are not the rule's.
  - It also holds the module's public functions to the two it derives from, `places` and
    `rate_reference`, whose names it reads from the functions themselves; a public function it
    does not derive fails it by name.
  - No other test file of the suite holds its name, so it imports beside
    `tests/graph/test_places.py` under the default import mode (Context).
- **Considered:**
  - (a) The row alone: the page drifts again, as it did at 0.45.0.
  - (b) The table generated into the page: a generated copy beside its source, which 0.39.0's
    decision 3 records the owner's rule refusing [S3], with a writer step added to the proof.
  - (c) `filmkit.places` declaring its places as templates that `places` and `rate_reference`
    format. That is one table for code and test, but `rate_reference` takes a reference's path,
    and its six callers would change for a documentation check (`narration/references.py:190`,
    `:461`; `narration/retakes.py:122`, `:138`; `narration/converge.py:354`;
    `graph/bindings.py:140`).
  - (d) The case in `tests/test_gates_registry.py`, which already reads the page for its carrier
    block: that file holds the gate registry, and the place table is the place rule's.
- **Chosen because:** the place rule stays the one source, and the page is held to it as its
  carrier block already is.

## Risks / Trade-offs

- **The vowel estimate after the class.** A word beyond ASCII may count otherwise than before:
  jalapeño counts 4 where ñ split it into 3, and naïve 1 where the split counted 2, while café and
  Zoë stay at 1 and résumé at 2 (decision 2 simulated on the classes at `7b4620bc`, 14 December
  2026). A letter that Unicode does not decompose, as ø or æ, reads as itself and so as no
  vowel. The estimate stays English's rule, and decision 2 (b) is where its accents would join.
  No film's thought holds such a word today.
- **Overlap with the open Changes.** `hold-the-film-skeleton-once` also edits
  `narration/flow.py`, at other lines (`:395`, `:589`), and states the edition's table and the
  keyed scripts in `docs/film-layout.md` (its task 7.1), a text not yet written. The two Changes
  modify no requirement in common. Whichever lands second merges the two files' text and its
  `Unreleased` bullets, and decision 3's test then holds the page's place table.
  `let-narration-converge` names `flow.py` at v0.23.0 and holds no tasks.
- **Line ceiling.** `narration/flow.py` holds about 438 effective lines and
  `tests/narration/test_flow.py` about 273 (an estimate of 14 December 2026, blank lines,
  comments and docstrings left out, not ETHOS's counter); decision 2 adds a few lines to each.
  Task 1.1 counts both with ETHOS's counter.

## Migration Plan

No film changes a source, and no delivered byte changes. A film adopts the release by rebuilding
and comparing under its own reproduction standard (`AGENTS.md`); its next review round's
measurement states the new method (decision 2). To roll back, a film pins the release before.

## Open Questions

None.

## Sources

The audits and the reading are the maintainer's local evidence below the engine's ignored
`build/runtime/work/`, outside the tracked tree.

- **[S1]** `g3-audit/organization-audit-2026-11-28.md`: findings 4, 5 and 14.
- **[S2]** `g3-audit/reaudit-2026-12-13.md`: section 1, rows 4, 5 and 14; section 2, order 5.
- **[S3]** `openspec/changes/archive/2026-11-29-let-each-language-own-its-forms/design.md`: its
  Context (line 6) and decision 3 (lines 88-93).
- **[S4]** `draft-reaudit/reading-2026-12-14.md`, the first independent reading of this Change's
  draft, which then held findings 4, 5 and 14: its findings M1 and M3 and its section "Order with
  `hold-the-film-skeleton-once`".
