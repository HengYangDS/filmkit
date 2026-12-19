## 1. A run of the standing key that removes an output fails

- [x] 1.1 Red: in `tests/graph/test_places.py`, a second run of the standing key of `assemble` that removes its timeline is recorded as an `error` naming the timeline's place.
- [x] 1.2 Name each output of the standing record that the node still declares and that no longer stands in `NodeRun.write`'s held check; 1.1 and the runs and places tests pass.

## 2. 两 is a numeral

- [x] 2.1 Red: in `tests/test_concepts.py`, 「Agent 分两步完成」 against "the Agents finish in two steps" is an unnumbered clause, and 两个 Agent is not.
- [x] 2.2 Move 两 from `number.words` to `number.numerals` in `languages/zh.toml`; 2.1 and the concept tests pass.

## 3. Review

- [x] 3.1 An independent review of the whole Change, by a session that has not seen it, is answered in code or in this design.
- [x] 3.2 Red: in `tests/graph/test_places.py`, the line of a held run that removed its output reads "the run did not leave its key's folder as its record states: <path> removed", and a held run that removes its output and refuses keeps its own refusal; `NodeRun.write` checks only a run that passed and names each place as changed or removed; the places tests pass.
- [x] 3.3 Red: in `tests/test_concepts.py`, 「Agent 生成双语字幕」 is unnumbered and 「双方的 Agent 交接」 is not; `zh.toml` lists 双方 in place of 双; the concept tests pass.
- [x] 3.4 `CHANGELOG.md` records this Change and `close-scan-findings` under `[Unreleased]`, and the concept-contract delta keeps the requirement's sentence but for the clause it changes.
- [x] 3.5 Red: `tests/test_check_runtime.py` then `tests/test_api.py` in one process fail `api.film() is FILM`; an autouse fixture in `tests/conftest.py` ends each test with the sample's film, `copied` drops its own restore, and the pair passes.

## 4. Acceptance

- [x] 4.1 `openspec validate close-scan-open-items --strict` passes and the Markdown check passes.
- [x] 4.2 A full proof passes under one host ticket on the landed head; its record is kept under `build/evidence/close-scan-open-items/`.
