## 1. Judge a placed file by its last change

- [x] 1.1 `tests/delivery/test_clean_clone.py`: a file the build copies below `build/` with `shutil.copy2` after the first run, born before it and last changed after it, is accepted by `filmkit verify --release --clean-clone`; the test that refuses a tree with no birth time is removed
- [x] 1.2 `delivery/clean_clone.py`: `placed_before` refuses a file whose `st_ctime` is before the earliest run record's start; `born()` and the no-birth-time refusal are removed, and the module's text states the last change

## 2. Place a copy with its own time

- [x] 2.1 `tests/test_repository.py`: `repository.copy_placed` writes the file's bytes and mode below the root, creating its folder, and the copy keeps none of its source's modification or birth times
- [x] 2.2 `repository.py`, `picture/rendering.py`, `delivery/packaging.py` and `picture/repair.py`: `repository.copy_placed` places the staged picture members, the packaged cover and a repaired edition's kept record

## 3. Spec and changelog

- [x] 3.1 `openspec/specs/film-package/spec.md`'s clean-clone requirement is restated by this change's delta with the last-change criterion and the new scenario; `CHANGELOG.md` [Unreleased] `### Fixed` entry

## 4. Proof

- [x] 4.1 `tests/delivery/test_clean_clone.py` and `tests/test_repository.py` pass; `mise run check` passes
- [ ] 4.2 `ethos prove --full` passes
- [ ] 4.3 Acceptance on the real consumer: `filmkit verify --release --clean-clone` run on `ethos-film` v2.1.0's clean clone built in place accepts the clone's files and stops only at the unreleased declaration format this line carries; the `v0.47.2` maintenance release, with the same fix, writes v2.1.0's report; record under `build/evidence/judge-a-placed-file-by-its-last-change/`
