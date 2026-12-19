## Context

`close-scan-findings` fixed 40 of the 41 standing findings of the 18 December ocr review and left
three comments open. Re-reading two of them on 19 December showed each is a defect at one line
(`build/evidence/audit-2026-12-18-ocr/report.md`).

## Goals / Non-Goals

- Each fix sits in its one owner, with a test that fails without it.
- No delivered film's bytes change; no command or declaration field changes.

**Non-Goals:** the formant bandwidth of `narration.terms` (b2 #21), which needs the films'
recordings measured before its formula and threshold change together; the overlapping cuts of
`soundtrack.quiet` (b4 #24), which changes a film's bytes and takes its own Change.

## Decisions

### 1. A run of the standing key that removes an output fails

`NodeRun.write` builds the run's outputs with `stated`, which keeps only the places that stand,
and compares each against the standing record. An output the record states that the run removed
is not compared, and the run passes. The held check also names each output of the standing record
that the run's node still declares and that no longer stands. An output the node no longer
declares is not the key's and is not named; the check runs only where every output stood as
recorded when the run opened (`intact`), so it never names one the folder did not hold. The
refusal line says what the run did to each: "the run did not leave its key's folder as its record
states: <path> changed, <path> removed". The check runs only on a run that passed: a run that
refused or failed keeps its own line, and its key's folder is emptied before the next run of the
key. Test: `tests/graph/test_places.py`.

### 2. 两 is a numeral, and 双方 the number word

`languages/zh.toml` states that a clause carries a term's number by a number word, or by a
numeral counting with a classifier before the term, since a count after the term counts another
thing. 两 is a numeral, but the file lists it among the number words, which count anywhere: it
moves to `numerals`, so 两个 Agent still passes and 「Agent 分两步完成」 is refused. A number word
counts wherever it stands in the clause, inside another word too, so 双 also passed 双语, 双击 and
双向: the number word is 双方. 俩 stays, as in 他们俩. The rule moves into the spec as its own
requirement, since the requirement it serves stated number words alone. Test:
`tests/test_concepts.py`.

### 3. Each test ends with the sample's film

The first full proof of this Change failed one test of 3875: `tests/test_api.py` found
`api.film()` equal to the sample's film but not the same object. Since `close-scan-findings`
(its decision 4) `check.loaded` makes the film it reads the process's film each time, and
`test_check_tracked.project`, which `tests/test_check_runtime.py` uses, did not restore it, so the
tests that ran after it in the same worker read a film loaded from a copy. Only `copied` restored
it. An autouse fixture in `tests/conftest.py` now ends every test with the sample's film, and
`copied` drops its own line. Test: `tests/test_check_runtime.py` then `tests/test_api.py` in one
process.

## Risks / Trade-offs

- Decision 2 refuses clauses that passed before: a count after the term, and 两 or 双 before a
  character outside the classifiers, as 两者, 两人, 两大, 两边 and 双语. The independent review ran
  `concepts.unnumbered` on both films' scripts under the old and the new table (ethos-film main
  `0d4e561` and lane `ca88da9`, ddwg-film main `2b131e1` and lane `a4050da`): no clause is refused
  under either. Each film confirms it through `filmkit check` when it adopts the release.
- A numeral counts the term where it stands anywhere before the term's last occurrence in the
  clause, not only next to it: 「分两步让 Agent 完成」 still passes. This held for every numeral
  before this Change and is left as it is.
- Decision 1 records as an error a run of the standing key whose owner removes a declared output
  while it passes; that is the requirement's contract, and the tests of every owner pass.
- The refusal of an unnumbered clause still says "carries no number word" although a counted
  numeral carries a number too; its wording is left to a Change of the concept check's messages.

## Migration Plan

None: no data or format changes.
