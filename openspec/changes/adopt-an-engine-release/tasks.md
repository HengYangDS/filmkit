## 1. The adopt verb

- [x] 1.1 Add `filmkit.adopt`: read the engine pin from `pyproject.toml`, fetch the record
      `src/filmkit/released.json` at `TAG` over `filmkit.git` from the pinned repository, compute
      and write the `pyproject.toml`, `package.json` and root-document changes, and refuse in one
      line a tag of another form, a pin that is not a one-line `{ git, tag }` source, a missing
      tag or record, a record that states no versions, and a missing `package.json`.
- [x] 1.2 Share the stated-version pattern between `filmkit.check` and `filmkit.adopt`; add the
      `adopt` verb to `filmkit.graph.cli` and its row to `docs/verbs.md`; add the adoption steps
      to `docs/install.md` and an entry under `[Unreleased]` in `CHANGELOG.md`.

## 2. Tests

- [x] 2.1 `tests/test_adopt.py` covers: a film adopting a tag whose record names other versions
      (tag, npm versions, a missing package added, documents at adopted versions, locks
      untouched); `--dry-run` writes nothing; a film already at the release reports no change; an
      unknown tag refuses; a pin by branch or across lines refuses; a missing `package.json`
      refuses; a record that is not JSON refuses; and a document line of a film's own tool
      follows the manifest.
- [x] 2.2 The focused tests pass and the sample film's check passes: `filmkit check --read-only`
      (`build/evidence/adopt-an-engine-release/sample-check.txt`).

## 3. Acceptance

- [x] 3.1 `openspec validate adopt-an-engine-release --strict` passes.
- [ ] 3.2 An independent review of the whole change runs on a disposable clone before the
      archive, and its findings are answered in code or in the design.
- [x] 3.3 `filmkit adopt --dry-run` runs read-only on the released films `ddwg-film` and
      `ethos-film`, and its report is recorded under `build/evidence/adopt-an-engine-release/`.
- [ ] 3.4 The full proof passes under a host ticket on the head the lane takes to landing.
