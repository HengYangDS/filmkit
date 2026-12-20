## 1. The stage's check resolves the composed script

- [x] 1.1 Red: `tests/picture/staged_inputs.py` places the sample's composed script in a compose-picture key folder with the node's standing record and none at the place of today; a staged edition's `require_current_stage` refuses with "Staged member differs from its record or source: film.js" on the current `rendering.py`.
- [x] 1.2 `require_staged_members` compares each staged copy with `member_source(Path(member["source"]))`; 1.1 and every test of `tests/picture/` pass.
- [x] 1.3 The delta adds the scenario of the stage's check after the composer's key folder to `drawing-library`, and `CHANGELOG.md` records this Change under `[Unreleased]`.

## 2. Acceptance

- [ ] 2.1 `openspec validate resolve-the-staged-member-source --strict` passes and the Markdown and Python checks pass.
- [ ] 2.2 A full proof passes under one host ticket at the Change's head; its record is kept under `build/evidence/resolve-the-staged-member-source/`.
