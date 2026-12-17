## 1. The check

- [x] 1.1 Add `filmkit.review.citations` with `refuse(note)`: read the note's backticked citations
      below `build/evidence/` and the bare names in their folder, refuse a missing file, and
      compare each prefix a `subject:` first line binds to the current `picture/film.js` and
      `build/artifacts/film/<code>/timeline.json` SHA-256; call it from
      `filmkit.review.prompts.read_round` where the note is read.
- [x] 1.2 State the check under `review prepare` in `docs/verbs.md` and add an entry under
      `[Unreleased]` in `CHANGELOG.md`.

## 2. Tests

- [x] 2.1 `tests/review/test_citations.py` covers the citations and binds, and
      `tests/review/test_prepare.py` covers a preparation refused before its round's directory
      exists.
- [x] 2.2 The focused tests pass: `tests/review/`.

## 3. Acceptance

- [x] 3.1 `openspec validate refuse-stale-review-citations --strict` passes.
- [x] 3.2 The check runs on the released films' latest changes notes, `ddwg-film` and
      `ethos-film`, and records its findings under `build/evidence/refuse-stale-review-citations/`.
- [ ] 3.3 The full proof passes under a host ticket on the head the lane takes to landing.
