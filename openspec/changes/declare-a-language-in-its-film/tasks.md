## 1. The place and the loader

- [ ] 1.1 `filmkit.places.language(code)` derives `languages/<code>.toml`; `docs/film-layout.md` names it in the place table and rewrites "The languages"; `tests/test_film_layout.py` passes.
- [ ] 1.2 `filmkit.languages.admit(root)` loads a film's `languages/*.toml` through `parse`, refuses a code the engine already declares and a file that cannot load, by its path; nothing changes on a refusal. `tests/test_film_languages.py` covers both refusals.
- [ ] 1.3 `filmkit.film.read` admits the film's declarations before judging editions, and refuses a declaration whose code no `[editions.<code>]` names. `film.load` accepts an edition code the film declares; `tests/test_film_languages.py` covers it.

## 2. The third language

- [ ] 2.1 A test copies the sample film to a temporary folder, adds `languages/xc.toml`, `content/xc/`, `assets/audio/xc/`, its cover and `[editions.xc]`, and loads three editions as equals with `production.codes` and `places` in declared order. `tests/test_film_languages.py` covers it.
- [ ] 2.2 The refusals are covered: a film file for `en` or `zh`, a stale file, an unknown caption phrasing or register rule named by the film's file, and the table left unchanged after a refusal. `tests/test_film_languages.py` covers them.

## 3. Record and verification

- [ ] 3.1 `CHANGELOG.md` records this Change under `[Unreleased]`; the `film-engine` spec delta passes `openspec validate declare-a-language-in-its-film --strict`.
- [ ] 3.2 The new tests, `tests/test_film.py`, `tests/test_film_editions.py`, `tests/languages/` and `tests/test_film_layout.py` pass.

Workflow follow-up, not tasks: the independent review of the whole change; archive; one full proof
of the archive head under one host ticket; landing; closeout; publication; the lane's retirement.
