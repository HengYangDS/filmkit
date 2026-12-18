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

`Run.write` builds the run's outputs with `stated`, which keeps only the places that stand, and
compares each against the standing record. An output the record states that the run removed is
not compared, and the run passes. The held check also names each output of the standing record
that the run's node still declares and that no longer stands; the refusal line names the removed
places after the changed ones. An output the node no longer declares is not the key's and is not
named. Test: `tests/graph/test_places.py`.

### 2. 两 is a numeral

`languages/zh.toml` states that a clause carries a term's number by a number word, or by a
numeral counting with a classifier before the term, since a count after the term counts another
thing. 两 is a numeral, but the file lists it among the number words, which count anywhere. It
moves to `numerals`; 两个 Agent still passes, 「Agent 分两步完成」 is refused. 俩 and 双 stay
number words: 他们俩 and 双方 carry a number with no classifier. Test: `tests/test_concepts.py`.

## Risks / Trade-offs

- Decision 2 refuses clauses that passed before. The two films' canonical Chinese texts hold 两
  before a classifier everywhere a Latin-script word shares its clause except ethos-film's
  「GitLab 和 GitHub 两个平台」, whose terms have no plural form; this was read from the texts,
  not run through the engine, so each film confirms it on adoption.

## Migration Plan

None: no data or format changes.
