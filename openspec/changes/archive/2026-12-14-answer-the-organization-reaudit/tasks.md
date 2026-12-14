Each task's commit runs ETHOS's pre-commit hook. The hook holds each staged authored file, tests
included, to 500 effective lines and to its layout and format rules. The focused tests a task names
are light: single test files, or the two files a task names together, at nice 15 under the host
rules, one file set at a time, each under two minutes. No task takes a ticket of its own; the
whole suite runs in the lane's landing check. Evidence goes to the round folder's
`r1/evidence/acceptance.md`, which landing places below the lane's ignored
`build/evidence/answer-the-organization-reaudit/`. Each case is written
first and seen to fail at its section's base, and then passes with the section's code. Sections 2
and 3 are independent of each other.

## 1. The base

- [x] 1.1 At the lane's base, read again every site that the design's Context cites, and count with
      ETHOS's pre-commit counter the effective lines of `narration/flow.py` and
      `tests/narration/test_flow.py`. Done when `acceptance.md` states each site as cited or at its
      moved line, and each file's effective lines.

## 2. The Latin letter

- [x] 2.1 Write first `test_a_latin_letter_beyond_ascii_parts_no_word` in
      `tests/narration/test_flow.py`: `flow.syllables("jalapeño", "en")` is 4 and
      `flow.syllables("résumé", "en")` is 2. Done when, in a run of the file alone at the base, the
      case fails on jalapeño, which counts 3 there, and every other case of the file passes.
- [x] 2.2 Take `LATIN_PART` from `languages.pattern("latin", "apostrophes")`, keep in
      `latin_syllables` the letters of the class `latin`, each as its base letter, and state that
      measure in `RATE_METHOD` and the module docstring (design decision 2). Done when 2.1's case
      passes, each of `tests/narration/test_flow.py`, `tests/narration/test_judgment.py` and
      `tests/review/test_measurement.py` passes in a run of its own, and
      `git grep -nE 'A-Za-z|\[\^a-z\]|hyphens or stops' -- src/filmkit/narration/flow.py` prints
      nothing.

## 3. The layout page

- [x] 3.1 Write first `tests/test_film_layout.py`, with
      `test_the_layout_page_names_every_place_the_rule_derives` (design decision 3). Done when, at
      the base, it fails naming `assets/audio/<code>/narration-reference-tempo-<tempo>.wav` alone,
      and `find tests -name 'test_*.py' | xargs -n 1 basename | sort | uniq -d` prints nothing.
- [x] 3.2 Add the rate references' row to `docs/film-layout.md`, and name `rate_references` in its
      cast row. Done when 3.1's case passes, a run of `tests/test_film_layout.py` and
      `tests/graph/test_places.py` together passes, and the repository's Markdown check and prose
      gate pass on the page.

## 4. The Changelog

- [x] 4.1 Hold for the lane the bullets for `Unreleased` in `CHANGELOG.md`, under `Fixed`. Done when
      Prettier's check reads them formatted and
      `openspec validate answer-the-organization-reaudit --strict` passes:
  - design decision 2: a Latin word's syllables by the one class, the two `method` strings of the
    review's measurement that change with no figure, and that a film adopting the release makes no
    new review for them;
  - the page and its test of decision 3.

## 5. Acceptance

- [x] 5.1 **Light, on the real consumers.** Count every thought of each edition with the head's
      `flow.syllables` and with the base's, read-only. Done when `acceptance.md` states each
      edition's count of thoughts and that no thought's syllables differ, over these scripts, read
      at the commit named beside it and with its `content/film-script.json` at an edition of `zh`:
  - the sample's;
  - `ddwg-film`'s at its `dev` head;
  - `ethos-film`'s at its `dev` head and, where it can be read, its December lane.
- [x] 5.2 Compare each of the Change's commits with its parent by path. Done when `acceptance.md`
      lists them, `git diff --name-only <commit>^ <commit> -- examples` prints nothing for any, and
      every path they change is named in the proposal's Impact or is an OpenSpec file of the Change.
- [x] 5.3 One independent review of the whole Change by a reader that has not seen it, its findings
      answered in the code, the tests or the design. Done when the review's verdict and each
      finding's answer stand in `acceptance.md`, and the tests it added or changed pass with
      `tests/narration/test_flow.py`, `tests/test_film_layout.py` and `tests/graph/test_places.py`
      in one run.
