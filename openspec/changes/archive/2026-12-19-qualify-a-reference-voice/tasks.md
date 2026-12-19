## 1. The qualification's record and verdict

- [x] 1.1 Red: in `tests/narration/test_reference_qualification.py`, a judgment of three thoughts, one refused by `ending`, none under a clarity line, gives a record that qualifies, counts two first takes no line refuses and names the refused thought with its line; one thought under the line, whether or not another line refuses it, gives a record that does not qualify, naming it; a count the selection refuses is recorded and decides nothing; a film with no clarity floor qualifies with no clarity stated.
- [x] 1.2 `qualification.recorded` builds the record from the judgment, the count, the takes' seconds and their pitch as the review measures it; 1.1 passes.

## 2. The command

- [x] 2.1 Red: `filmkit qualify` with a stand-in for the child process writes its record below `build/evidence/qualification/<code>/`, leaves every other file of the film's root as it was, copies the film's sources without its `build/` or any `.git/`, `.venv/` or `node_modules/`, links its tool cache, removes its copy, and exits 1 for a reference that does not qualify; a child that fails is refused in one line and leaves no record; a record the binding refuses is refused in one line before the child narrates.
- [x] 2.2 `qualification.qualify` copies the film outside it, links its tool cache, runs the child with `FILMKIT_ROOT` naming the copy, and writes the record; the child binds the candidate with `references.bind`, narrates, judges and asks `fitting.read`, its lines on standard error; the verb `filmkit qualify` is added, the narration's and the delivery's verbs moving into `filmkit.graph.verbs`; 2.1 and the CLI tests pass.

## 3. The binding and the check

- [x] 3.1 Red: in `tests/narration/test_reference_edits.py`, the `reference` edit of a recording with no qualification record, or with one that did not qualify, is refused in one line; with a qualifying record the cast holds `reference_qualification` stating the recording's SHA-256; the existing binding tests write a qualifying record first; a record in the recording's place that names another edition is refused.
- [x] 3.2 The edit requires the qualification (`qualification.bound`) and `declared_sources.cast_loaded` reads `reference_qualification`; 3.1 and the edit tests pass.
- [x] 3.3 Red: the check refuses a cast whose `reference_qualification` states another SHA-256 than its reference, and its passing line names an edition whose cast holds none as not qualified.
- [x] 3.4 `references.check` holds the qualification and `check.asked` names an unqualified edition under `not_read`; 3.3 and the check tests pass.

## 4. Documents and acceptance

- [x] 4.1 `docs/verbs.md` states `filmkit qualify` and the `reference` edit's requirement; `CHANGELOG.md` records the Change under `[Unreleased]`, the binding's requirement as a breaking change; the draft `let-narration-converge` names this Change for its decision 8.
- [x] 4.2 One real qualification of the sample film's English edition with its own reference, under one host ticket, writes a record; its verdict and readings are kept in the Change's evidence.
- [x] 4.3 An independent review of the whole Change, by a session that has not seen it, is answered in code or in this design.
- [x] 4.4 The full proof passes on the archived head.
