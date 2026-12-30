# Tasks: report the picture words an edit leaves behind

## 1. The report

- [x] 1.1 `script_edits` lists in each changed segment's entry, under `picture_words`, each quoted phrase of the film's `picture/` modules (`.js`, `.mjs`, `.html`) whose units the old text said in sequence and the new text no longer says, with module, line and phrase; `tests/narration/test_edit_picture_words.py` covers a phrase left behind, one still said, one the old text never said, a string of fewer than two units and a dry run.
- [x] 1.2 `CHANGELOG.md` records the Change under `[Unreleased]`; `openspec validate report-the-picture-words-an-edit-leaves --strict` passes.

## 2. Verification

- [x] 2.1 `tests/narration/test_edit_picture_words.py` and the edit tests pass; the lint and format checks are clean.

Workflow follow-up, not tasks: the independent review of the whole change; archive; one full proof
of the archive head under one host ticket; landing; closeout; publication; the lane's retirement.
