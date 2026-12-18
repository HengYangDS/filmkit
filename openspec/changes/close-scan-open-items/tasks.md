## 1. A run of the standing key that removes an output fails

- [x] 1.1 Red: in `tests/graph/test_places.py`, a second run of the standing key of `assemble` that removes its timeline is recorded as an `error` naming the timeline's place.
- [x] 1.2 Name each output of the standing record that the node still declares and that no longer stands in `Run.write`'s held check; 1.1 and the runs and places tests pass.

## 2. 两 is a numeral

- [x] 2.1 Red: in `tests/test_concepts.py`, 「Agent 分两步完成」 against "the Agents finish in two steps" is an unnumbered clause, and 两个 Agent is not.
- [x] 2.2 Move 两 from `number.words` to `number.numerals` in `languages/zh.toml`; 2.1 and the concept tests pass.

## 3. Review

- [ ] 3.1 An independent review of the whole Change, by a session that has not seen it, is answered in code or in this design.

## 4. Acceptance

- [ ] 4.1 `openspec validate close-scan-open-items --strict` passes and the Markdown check passes.
- [ ] 4.2 A full proof passes under one host ticket on the landed head; its record is kept under `build/evidence/close-scan-open-items/`.
