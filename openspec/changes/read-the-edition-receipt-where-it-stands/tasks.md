## 1. The place rule

- [x] 1.1 `graph/places.py` gains `previous_place`, which resolves a path's place of today
      through the writer's standing record, even inside that writer's open run, and returns the
      place of today where no record states the output. It is proved in `tests/graph/test_places.py`
      inside an open run of the sample's chain: after the previous run wrote its output,
      `previous_place` returns that place for both a keyed and an unkeyed argument; with no record
      it returns the place of today; a path under a key folder that no node writes is returned as
      given; under `today()` it answers for the place of today; and the file it names is the one
      the previous run wrote.
      Evidence: `review-red.out`, `review-green.out`.
- [x] 1.2 The module's docstring states the reader's rule beside the writer's, and no other
      docstring restates it.

## 2. The carry's reads

- [x] 2.1 `narration/carry.py`'s `kept_digests`, which `carried` reaches through `former_requests`,
      and `keeps` read the edition's receipt through `places.previous`.
      `tests/narration/test_carry.py` proves, with the run's variables set and a request whose
      receipt is the run's own keyed place, that `kept_digests` returns the digest the edition's
      receipt states, and that a segment whose take that digest names is carried from it rather
      than from a take of another digest; the same case before the change returns the empty set,
      which leaves an older take's digest first; and once a keyed run writes its receipt in the key
      folder, the narrate node's standing record states it there and the same digest is read
      through that record. `tests/narration/test_heard_kept.py` proves `keeps` the same way: a
      keyed narration keeps the take the edition's receipt names.
      Evidence: `review-red.out`, `review-green.out`, `audit.md`.
- [x] 2.2 No other reader of an output its own run writes is left: `readings.placed`, the
      picture gate's work folder and the receipt's own write are writes, the recordings folder is
      a store, and the narration's process work stays under the run's receipt. Each site is read
      in the file and named in the Change's design.
      Evidence: `audit.md`.

## 3. Acceptance

- [x] 3.1 `openspec validate read-the-edition-receipt-where-it-stands --strict` finds the Change
      valid, and Ruff's format check and lint pass on `graph/places.py`, `narration/carry.py`,
      `tests/graph/test_places.py`, `tests/narration/test_carry.py` and
      `tests/narration/test_heard_kept.py`.
      Evidence: `openspec.out`, `format.out`, `lint.out`, `review-openspec.json`,
      `review-source-format.json`.
- [x] 3.2 The changed tests pass, and the tests that read the narration's receipt and its places
      pass unchanged: `tests/narration/test_synthesis.py`, `tests/narration/test_converge_carried.py`,
      `tests/narration/test_edit_carries.py`, `tests/graph/test_places.py`. Evidence:
      `review-tests.out` (111 passed).
- [x] 3.3 The prose and markdown-lint gates pass on the Change's files and `CHANGELOG.md`.
      Evidence: `prose.json`, `markdown-lint.json`.
- [x] 3.4 One independent review of the whole Change by a reader that has not seen it; its
      findings answered in the code, the tests or the design. Done when the review's verdict and
      each finding's answer stand in `acceptance.md`.
      Evidence: `review.md`, `acceptance.md`.

## 4. Adoption

- [ ] 4.1 The fused December film's chapter 1 to 5 copy, re-pinned to the release that carries
      this Change, runs `narrate:zh` to the end instead of refusing, and writes a receipt that
      names the take of every segment it carried; the run's log is kept in the film's evidence
      folder.

## 5. Documentation

- [x] 5.1 `CHANGELOG.md` under `Unreleased`, `Fixed`, names the refusal, the place it was read
      from and that no output byte changes.
