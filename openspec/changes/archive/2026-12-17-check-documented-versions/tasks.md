## 1. The check question

- [x] 1.1 Add the `documents` question to `filmkit.check`: `QUESTIONS`, `tracked` and
      `documents(root)` read the film's `package.json` dependencies, devDependencies and overrides
      and the engine's packages of `uv.lock`, and each version `NOTICE`, `README.md` and
      `CONTRIBUTING.md` state for those names, naming a difference with the document, the line,
      the package, the stated version and the held version.
- [x] 1.2 Add the `documents` clause to the `check` row of `docs/verbs.md` and an entry under
      `[Unreleased]` in `CHANGELOG.md`.

## 2. Tests

- [x] 2.1 `tests/test_check_tracked.py` covers the `documents` question: the held versions pass,
      another version is named with its document and line, capitalisation and backticks match,
      names the film does not hold are no finding, and a film without root documents passes;
      `tests/test_check.py` lists the question among every question's finding.
- [x] 2.2 The focused tests pass and the sample film's check passes: `filmkit check --read-only`
      (`build/evidence/check-documented-versions/sample-check.txt`).

## 3. Acceptance

- [x] 3.1 `openspec validate check-documented-versions --strict` passes.
- [x] 3.2 The question runs on the released films, `ddwg-film` and `ethos-film`, and its
      findings are recorded under `build/evidence/check-documented-versions/`.
- [x] 3.3 The full proof passes under a host ticket on the head the lane takes to landing:
      `ab0d679a`, 13 gates, `verdict: pass` (`ethos prove --full --execute`, ticket
      `check-documented-versions-prove-ab0d679a` 01:56:17-02:10:07 CST, 01:56:17 queued; attestation
      `735534b64eb700f672b45a71d0a36fc3f1b5562f1e0eaae9d726f47b8d837c12`).
