## 1. The qualification's record and verdict

- [ ] 1.1 Red: in `tests/narration/test_qualification.py`, a judgment of three thoughts, one refused by `ending`, none for the ear, with a fit that fits, gives a record that qualifies, counts two first takes no line refuses and names the refused thought with its line; one thought for the ear by clarity, or a fit that does not fit, gives a record that does not qualify, with each reason.
- [ ] 1.2 `qualification.recorded` builds the record from the judgment, the fit and the takes' pitch; 1.1 passes.

## 2. The command

- [ ] 2.1 Red: `filmkit qualify` with a stand-in for the child process writes its record below `build/evidence/qualification/<code>/`, leaves every other file of the film's root as it was, removes its copy, and exits 1 for a reference that does not qualify; a record the binding refuses is refused in one line before the child narrates.
- [ ] 2.2 `qualification.qualify` copies the film outside it, links its tool cache, runs the child with `FILMKIT_ROOT` naming the copy, and writes the record; the child binds the candidate with `references.bind` and runs the narration, the selection, the fit and the judgment; the verb is added to `graph/cli.py`; 2.1 and the CLI tests pass.

## 3. The binding and the check

- [ ] 3.1 Red: in `tests/narration/test_reference_edits.py`, the `reference` edit of a recording with no qualification record, or with one that did not qualify, is refused in one line; with a qualifying record the cast holds `reference_qualification` stating the recording's SHA-256; the existing binding tests write a qualifying record first.
- [ ] 3.2 The edit requires the qualification (`qualification.bound`) and `declared_sources.cast_loaded` reads `reference_qualification`; 3.1 and the edit tests pass.
- [ ] 3.3 Red: the check refuses a cast whose `reference_qualification` states another SHA-256 than its reference, and its passing line names an edition whose cast holds none as not qualified.
- [ ] 3.4 `references.check` holds the qualification and `check.asked` names an unqualified edition under `not_read`; 3.3 and the check tests pass.

## 4. Documents and acceptance

- [ ] 4.1 `docs/verbs.md` states `filmkit qualify` and the `reference` edit's requirement; `CHANGELOG.md` records the Change under `[Unreleased]`, the binding's requirement as a breaking change; the draft `let-narration-converge` names this Change for its decision 8.
- [ ] 4.2 One real qualification of the sample film's English edition with its own reference, under one host ticket, writes a record; its verdict and readings are kept in the Change's evidence.
- [ ] 4.3 An independent review of the whole Change, by a session that has not seen it, is answered in code or in this design.
- [ ] 4.4 The full proof passes on the archived head.
