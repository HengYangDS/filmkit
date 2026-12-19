## Why

The ocr review of 18 December 2026 left three comments open after its triage
(`build/evidence/audit-2026-12-18-ocr/report.md` in the films session). Two of them were read again
on 19 December and stand as defects:

- **b1 #38.** A run of the standing key must leave its key's folder as the standing record states
  it. `NodeRun.write` compares only the outputs that still stand, because `runs.stated` drops a place
  that is gone, so a run of that key that removes one of its outputs is recorded as passing. The
  next plan builds the output again, so no wrong bytes stay, but the record says the run kept a
  key it broke.
- **b5 #4.** Chinese carries a Latin-script term's number by a number word anywhere in the clause,
  or by a numeral counting with a classifier before the term. `languages/zh.toml` lists 两 among
  the number words, so any 两 in the clause passes: in 「Agent 分两步完成」 the count is of steps,
  yet the clause passes for "the Agents finish in two steps". As a numeral 两 counts only with a
  classifier before the term, as 两个 Agent does.

The third open comment, the formant bandwidth in `narration.terms`, needs a measurement on the
films' recordings first and is not in this Change.

## What Changes

- `NodeRun.write` also refuses a run of the standing key that removes an output its standing
  record states; its line names each place as changed or removed, and a run that did not pass
  keeps its own line.
- `languages/zh.toml` moves 两 from `number.words` to `number.numerals`, and lists 双方 in place of
  双, which counted inside 双语 and 双击.
- `CHANGELOG.md` records this Change and `close-scan-findings` under `[Unreleased]`.
- Every test ends with the sample's film as the process's film, since `filmkit check` makes the
  film it reads the process's film and one fixture did not restore it.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `run-records`: a run of the standing key fails where it removes one of the outputs that its
  standing record states.
- `concept-contract`: the clause carries the word's number, by the new requirement that a Chinese
  clause carries it by a number word or by a numeral other than the singular counting with a
  classifier before the word; 两 is such a numeral.

## Impact

`src/filmkit/graph/runs.py`, `src/filmkit/languages/zh.toml` and their tests. No command, option or
declaration field changes. The independent review ran the concept check's own function on both films'
scripts under the old and the new table and found no clause refused under either; each film
confirms it through `filmkit check` when it adopts the release.
