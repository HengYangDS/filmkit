## Why

ETHOS's repository paradigm admits at a governed repository's root only its catalogued entries and leaves each folder whose name begins with no dot to the product; every other file at the root is refused [S1]. filmkit 0.34.0 placed a film's release record at `release.json` in the film's root (design decision 15 of `build-a-film-by-its-verbs`) [S2], and every release since keeps it there, its loader refusing a film that holds the record at `content/release.json` [S3: `repository.py:23-24`, `declared_sources.py:420-429`]. Every film the engine builds is governed by ETHOS, each tracking ETHOS's profile [S5], so none can hold its record where the engine asks it to: the ETHOS film's December lane, adopting 0.38.0, was refused at its first step with the gap `repository_paradigm_root_catalog:release.json` [S4]. The sample film stands below the engine's `examples/` folder, where no rule of a film's root applies, so no check of the engine met the rule. The bracketed sources are listed under Sources in `design.md`.

## What Changes

- **The release record stands at `content/release.json`**, beside the film's declaration, where all three films hold it today [S5]. `filmkit release` writes it there, and `filmkit verify --release` and `filmkit.api.release` read it there.
- **The loader reads a film that holds `content/release.json`** as it reads any other film: the refusal that named the move to the root goes, with every message, docstring and layout row that names the root.
- **The film-bound sources stay declared** in `[release] sources`, and the writer still refuses the record's own path as a source, now `content/release.json`.
- **Out of scope:** a place of the record that a film declares, and any change of what the record states or of how its sources are declared.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `film-package`: the release record's place, and the record's path in the scenarios of a manifest that is none and of the record named as its own source.
- `film-engine`: the scenario of a declaration the loader refuses names a file the loader still refuses.

## Impact

- **Engine:** `repository.py` (`RELEASE_RECORD`), `declared_sources.py` (`REMOVED`), and the module docstrings of `delivery/release.py` and `delivery/reproduction.py`.
- **Tests:** `tests/delivery/test_release.py`, `tests/test_film_editions.py`, `tests/graph/test_cli.py` and `tests/test_api.py`.
- **Documentation:** `docs/film-layout.md`; `CHANGELOG.md`.
- **The sample film:** unchanged; it records no release.
- **Films:** a film adopts with no move of a file: its record, and the links of its README and its contributing guide, already stand at `content/release.json` [S5].
- **Release:** 0.39.0, after `edit-from-an-approved-sheet` and before `move-supply-to-latest-stable`.

Owner: the engine's maintainer.
