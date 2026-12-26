# Tasks: repair the release document and the text table

## 1. The release document

- [ ] 1.1 `src/filmkit/delivery/release.py`: the result names the manifest's path as a string. Done when `tests/delivery/test_release.py` reads one JSON document from `filmkit release --dry-run --json` and from a recorded release, its `manifest` `content/release.json`.

## 2. The text table

- [ ] 2.1 `src/filmkit/picture/metrics.py`: the table records the running engine's version beside the stylesheet's and fonts' digests, and `current_table` keeps a stored table only when those bindings are the running engine's. Done when `tests/picture/test_metrics.py` checks that a table without an engine version and a table of another engine version are measured again, and the running engine's table for the same fonts is kept.

## 3. Record and acceptance

- [ ] 3.1 `CHANGELOG.md` under `[Unreleased]` records both repairs.
- [ ] 3.2 `openspec validate repair-release-json-and-the-text-table --strict` and the Markdown check pass.
- [ ] 3.3 `mise run check` passes at the Change's head, with `tests/delivery/test_release.py` and `tests/picture/test_metrics.py` among its tests.
- [ ] 3.4 A full proof passes under one host ticket at the Change's head; its record is kept under `build/evidence/repair-release-json-and-the-text-table/`.
