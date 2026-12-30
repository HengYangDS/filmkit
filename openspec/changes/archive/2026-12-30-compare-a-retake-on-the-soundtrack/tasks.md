# Tasks: compare a retake on the soundtrack

## 1. The declaration and the record

- [x] 1.1 `film.Sound` gains `previous` and `previous_margin_db` (default 0.3; refused without `previous`); `docs/film-layout.md` names them; `clarity.thought_rows` adds `take_sha256`; `check_sound` binds the previous record's SHA-256; `tests/soundtrack/test_previous_edition.py` covers the declaration and the row.
- [x] 1.2 `gates.check_sound` refuses a thought whose take changed and whose clarity reads lower than the previous record's beyond the margin, in one finding naming the thought, both readings, the margin and both take digests; `tests/soundtrack/test_previous_edition.py` covers a lower retake, a higher one, a within-margin one, an unchanged take, a thought the previous record lacks, and a missing or malformed previous record.
- [x] 1.3 `graph/bindings.py` binds the previous record file to the `check-sound` node when declared, so a change of it makes the node stale; a test covers it.

## 2. Record and verification

- [x] 2.1 `CHANGELOG.md` records the Change under `[Unreleased]`; `openspec validate compare-a-retake-on-the-soundtrack --strict` passes.
- [x] 2.2 `tests/soundtrack/test_previous_edition.py`, the sound gate tests and the film tests pass; lint and format checks are clean.

Workflow follow-up, not tasks: the independent review of the whole change; archive; one full proof
of the archive head under one host ticket; landing; closeout; publication; the lane's retirement.
