## Why

The engine writes some of a film's tracked sources whole, each in one JSON form, indented by two with a final newline: each edition's script and cast (`filmkit edit`, and the binding of a convergence's or an audition's choices), its readings (`filmkit edit`), and the release record (`filmkit release`) [S4: `repository.py:126-129`; `narration/script_edits.py:501-511`, `:544-552`; `narration/candidates.py:114`; `delivery/release.py:347-351`, `:480`]. ETHOS, which governs each film's repository, gives every JSON file to Prettier unless the repository declares it a byte-bound carrier, and Prettier lays some of these files out otherwise: it puts a short array on one line [S5]. A film that adopted the readings in 0.39.0 found its readiness refused for format drift on its English readings, and Prettier's repair would be undone by the next `filmkit edit` [S1, row 6q]. The engine's own sample declares its written sources as carriers in the engine's format policy, but nothing the engine publishes tells a film to, and nothing checks that a written source stands as the engine writes it: `filmkit check` passes the sample with its readings in Prettier's layout [S5].

The end state: the engine names the sources it writes once, its check holds each of them to the form it writes and names the declaration that keeps ETHOS's formatter from them, and its documentation states that declaration, which the engine's own sample declares; the engine's writer and a film's format gate never take turns on one file.

## What Changes

- **One list of the sources the engine writes.** The engine names, in one place, the edition files it writes whole (script, cast and readings) beside the release record, and one function gives the form it writes JSON in, which its writer and the release record's writer both use.
- **Breaking: `filmkit check` asks `written`.** The question follows `references`, and so `captions`, which `refuse-a-caption-term-no-line-holds` adds after `readings`. Each written source that stands is held to the engine's form; a finding names the file, its first line that differs, the declaration a governed film adds to `.config/checks/format-selection/policy.toml`, and the command that writes the file back, run in the film's folder. A film whose written source stands in another form is refused until it declares the file and writes it back. An edition's written source that does not parse or holds no JSON object is the loader's, named once under `declaration`, and a check whose script is such a source, or missing, reaches its verdict.
- **The documentation states the form and the declaration.** `docs/film-layout.md` names the files the engine writes, their form, the question that holds them, and the format-selection increment a governed film declares for them, with every field ETHOS requires, validated by the film's gate that runs `filmkit check`.
- **The engine's own sample declares the page's increment.** Its format policy declares its written sources by the page's increment, validated by the gate that checks the sample's sources, and one test holds the page's increment equal to the sample's.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `film-engine`: `filmkit check` holds each source the engine writes to the form it writes, and names it among the check's findings; the loader names each source it cannot read as the JSON object it holds, and the check reaches its verdict where a script cannot be read.
- `engine-distribution`: the release states the sources the engine writes and their carrier, and the engine's own sample declares that carrier as the page states it.
- `spoken-readings`: the readings check names nothing of a readings file that the loader cannot read, one that holds no JSON object among them.

## Impact

- **Engine:** `places.py` (the edition files the engine writes); `repository.py` (the form of a JSON value, which `write` uses); `delivery/release.py` (the record's form through it); `check.py` (the question `written`, its docstring and its order, and the questions of the scripts where the loader names a script); `declared_sources.py` (the loader's one reading of a source that cannot be read as the JSON object it holds); `review/listening_plan.py` and a comment of `narration/readings.py` (the readings' reader leaves such a file to the loader); `graph/chain.py` (the node `check` reads the release record aside) and `graph/bindings.py` (the node binds the part of a cast the loader reads, though `written` reads it whole).
- **Tests:** the five cases of a segment's words in `tests/test_check.py`, moved unchanged to `tests/test_check_segments.py`, so that its case that asks every question at once names `written` within 500 effective lines; the question's cases in a file of their own beside it, `tests/test_check_written.py`, the fault seen red at the lane's base with a readings file in Prettier's layout, with the loader's cases of a source that cannot be read as an object; a test in `tests/test_gates_registry.py` that holds the page's increment equal to the sample's.
- **Repository:** `.config/checks/format-selection/policy.toml` (the sample's written sources in the page's increment); `system/gates.toml` (the gate `sample-sources` names `written`).
- **Documentation:** `docs/film-layout.md`; `docs/verbs.md` (the check's row names `written`); `CHANGELOG.md`, under `Changed`, marked **Breaking:**, with how a film adopts the question.
- **Films** (design decision 6): no delivered byte of any film changes; the check's verdict file gains the question. The ETHOS film's December lane holds its 7 written sources in the engine's form, and is to widen its increment `engine-written-readings` to the page's increment for its readings and release record when it adopts 0.41.0, its scripts and casts staying in the carrier that selects them now, validated by its gate `film-sources`. `ddwg-film` and the essentials film pin 0.22.3 and hold their readings at 0.22.3's place in Prettier's layout: `ddwg-film` meets the check when it adopts 0.41.0, which then names its readings until it declares them and writes them back, and the essentials film retires without adopting. The fused DDWG film is to declare the increment at its first release lane, with a gate that runs `filmkit check --read-only`, which its proof adds.
- **Release:** 0.41.0, in its lane after `refuse-a-caption-term-no-line-holds` (design decision 7); a minor release with a **Breaking:** entry, as the lane's 0.41.0 already is.

Owner: the engine's maintainer.

## Sources

Numbered as in the design.
