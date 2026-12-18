## 1. One reader and writer of the changelog's form

- [x] 1.1 Red: `tests/delivery/test_changelog.py` holds `changelog.released` to the spec: the `[Unreleased]` text becomes the dated section with its fields filled, the two link lines move (a compare from the previous tag, the tag page for a first section) and every other byte stays; each refusal of "A changelog the release cannot fill is refused first" and of an unknown field is one line; a standing section with `[Unreleased]` empty gives no text, and beside `[Unreleased]` text is refused.
- [x] 1.2 `src/filmkit/delivery/changelog.py` reads a changelog's sections and links and writes a version's section; 1.1 passes.

## 2. The release fills the section from its records

- [x] 2.1 Red: `tests/delivery/test_release_changelog.py`, on the `built` fixture, holds `filmkit release` to the spec: the section is written after the manifest with each field filled from the version and the recorded reviews; `--dry-run` prints it and changes no file; a film with no `CHANGELOG.md` is refused; a second run on the same build changes no byte; a run after a review was recorded again is refused and changes no file.
- [x] 2.2 `src/filmkit/delivery/release.py` asks the changelog with the record's other checks and writes it after the manifest; the `built` fixture gives the film a changelog; 2.1 and every release test pass, the test of a record written again after its review moving the section's text back first.

## 3. The page's notes read the same form

- [x] 3.1 `src/filmkit/delivery/publish.py` reads the tagged section through `changelog`; the publish tests pass unchanged.

## 4. Documents

- [x] 4.1 `docs/verbs.md`'s release row, `docs/film-layout.md`'s `CHANGELOG.md` row with the fields, and `CHANGELOG.md`'s `[Unreleased]` state the step.

## 5. Acceptance

- [x] 5.1 The owner's answer on the README rule (design decision 8) is recorded, and the rule is built or left out as answered: left out (D-252).
- [x] 5.2 An independent review of the whole change is answered in code or in this design.
- [x] 5.3 The archive's full proof passes at the archived head.
