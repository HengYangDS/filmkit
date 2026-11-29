## Why

The ETHOS and essentials films and the sample set their Chinese text in subsets of a whole font that map only the characters each draws; the subsets are tracked files that `[picture] fonts` declares, and each one's font test requires them to map every character of its scripts and its composition (`tests/picture/test_fonts.py`, the same in the engine and in the films). No engine command cuts them, so a film whose words change cannot be built by the engine's verbs alone, the program's end that the owner set (G-1). The engine also draws from whole fonts, as the full DDWG film does with its two tracked, 33.4 MB; subsets keep the ETHOS film's tree at 7.0 MB and the engine's, which holds the sample and which every hosted job clones, at 10.4 MB, for a cut of about a second a weight when the words change. The ETHOS film's December edition meets this first: its approved texts hold 13 characters that its subsets do not map, 举仅但向尚析添竟继足较送馈 (its December draft's decision 3 and task 6.8).

Measured on 29 November 2026, the subsets of the films and the sample were cut by off-the-shelf subsetters, by two methods, and each of the six is cut again byte for byte from its whole font: the ETHOS film's by fontTools' subsetter with recalculated bounds, the head's time set to the file's own and OpenType's table order; the essentials film's and the sample's by HarfBuzz's `hb-subset` with the outline of `.notdef` kept. Both methods keep each character's glyph, outline and advance and the same layout features, and on the engine's canvas a cut by fontTools draws the same pixels as the tracked subset, in both weights of the ETHOS film and of the sample. What is missing is one method, owned by the engine and pinned by its lock.

## What Changes

- **A verb, `filmkit subset`**, that cuts each declared subset from its whole font to the characters the film draws, with fontTools' subsetter at its defaults, recalculated bounds, OpenType's table order and the layout tables packed by fontTools alone, the whole font's time kept, so that a cut depends only on the whole font, the characters and the engine's lock. `--dry-run` reports the characters each cut adds and drops and writes nothing. It writes tracked sources, as `filmkit edit` does, and runs as no node.
- **The characters a film draws, by one rule:** every character of the composition `picture/film.js`, the ten digits with which it numbers, and every character of every string of each edition's script as the picture sets it. The cut, the check and the engine's tests read this one function; it is the rule the films' font tests hold.
- **A film declares each subset with its whole font**, as `[[picture.subsets]]`: the subset among `[picture] fonts`, and the whole font pinned by URL, size and SHA-256. `filmkit supply` places each declared whole font in the tool cache, checked as the dictionary is; it is never tracked.
- **`filmkit check` asks the question `subsets`**: a declared subset that does not map a character the film draws is a finding that names the subset and the characters. It reads the tracked subsets alone and needs no whole font.
- **fontTools becomes a runtime dependency** at the version the lock already holds, 4.68.0, and the release record names it; the picture's text metrics already import it at runtime.
- **The sample declares its two subsets**, and the verb cuts them.

## Capabilities

### New Capabilities

- `font-subsets`: the declaration of a film's subsets and their whole fonts, the rule for the characters a film draws, the whole fonts' supply, the verb that cuts the subsets, and the check's question.

### Modified Capabilities

- `film-engine`: the one command offers twelve verbs, `subset` among them.

## Impact

- **Engine:** a new `picture/subsets.py` (the rule, the cut, the question); a new `declared.py` holding the declared tables' base, of which `film.py`, `concepts.py` and `languages/__init__.py` each hold a copy today, and the pinned file; `film.py` (the `subsets` field); `supply.py` (one function for a pinned file, the dictionary's and each whole font's); `check.py` (the question); `graph/bindings.py` (the check node binds each subset the question reads); `graph/cli.py` (the verb); `repository.py` (one writer of a whole file, which the cut calls); `pyproject.toml` and `uv.lock` (fontTools among the runtime dependencies) and `released.json`, the release record that `python -m filmkit.released` writes from them and against which the check holds each film's lock; `.config/mise/config.toml` (the sample's supply names the whole fonts); `docs/verbs.md`, `docs/film-layout.md`, `docs/build-a-film.md`, `docs/install.md`, `NOTICE` and the Changelog.
- **Tests:** a new `tests/picture/test_subsets.py` on a stand-in whole font, the sample's own subset, so that no test reaches the network; cases added to `tests/test_supply.py`, `tests/test_check.py`, `tests/test_film.py`, `tests/graph/test_cli.py` and `tests/test_repository.py`, with `tests/declaring.py` setting the subsets a case declares; the fixture of `tests/narration/test_anchors.py` that passes the check's other questions passes `subsets` too; `tests/test_released.py` passes on the new record; the Chinese case of `tests/picture/test_fonts.py` gives way to the check's question, and its Latin case reads the rule's part for one edition.
- **Sample:** its declaration gains its two subsets; their bytes change, from `hb-subset`'s method to the engine's, every character it draws keeping its glyph, outline, advance and pixels in both weights, and `.notdef` losing its outline; `filmkit supply` on the sample downloads 33 MB of whole fonts once.
- **Films:** no film's bytes change until it runs the verb. The ETHOS film adopts in its December edition: it declares its two subsets, runs `filmkit supply` and then `filmkit subset`, and is done when `filmkit check --read-only` finds nothing under `subsets` (task 6.8, which waits on task 2.6, the release pin). The full DDWG film draws with its whole fonts and declares no subset, and the essentials film stays frozen until it retires at the fused DDWG film's first release (D-72); neither adopts anything.
- **Release:** 0.39.0, last of its four Changes, built on the head of `check-the-source-at-its-pin`, in the order the engine's maintainer set.

Owner: the engine's maintainer.
