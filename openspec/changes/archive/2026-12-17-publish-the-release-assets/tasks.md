## 1. The publish module and its verb

- [x] 1.1 Add `filmkit.delivery.publish`: compose the notes, choose the asset set, verify the tag's
      record and the staged assets, drive `gh` with a deadline, a closed standard input and no prompt,
      and read the page back; `--dry-run` sends nothing.
- [x] 1.2 Add `gh` to `child_processes.HOST_TOOLS` and the verb
      `filmkit publish TAG --title TITLE --intro FILE [--set viewing|all] [--dry-run]` to
      `filmkit.graph.cli`.
- [x] 1.3 Add the `publish` row to `docs/verbs.md`, the `AGENTS.md` network sentence, and the entry
      under `[Unreleased]` in `CHANGELOG.md`.

## 2. Tests

- [x] 2.1 `tests/delivery/test_publish.py` and `tests/delivery/test_publish_page.py` cover the
      notes, the viewing and all sets, the
      refusals (a tag that differs on GitHub, a staged asset that differs, a missing changelog section,
      published notes that differ, a remote asset that differs), the rerun that skips held assets, the
      upload sent again on HTTP 408, the readback and `--dry-run`, against a fake `gh` on the path and
      a local repository with a tagged commit and a `github` remote.
- [x] 2.2 `tests/delivery/test_publish.py` and `tests/delivery/test_publish_page.py` pass (36
      tests) and the sample film's check is unchanged: `filmkit check --read-only` passes on
      the lane's code (`build/evidence/publish-the-release-assets/sample-check.txt`).

## 3. Acceptance

- [x] 3.1 `openspec validate publish-the-release-assets --strict` passes.
- [x] 3.2 The full proof passes under a host ticket on the head the lane takes to landing: `0485e689`, 13 gates, `verdict: pass` (`ethos prove --full --execute`, ticket `publish-the-release-assets-prove` 22:40:52–22:46:41; artifact `7580babc24f38c499136118076701c7655b83e42e1b034c1eda7c24014a4a86d.json`).
