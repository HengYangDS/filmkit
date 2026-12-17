## 1. Judge a placed file by its last change

- [x] 1.1 `tests/delivery/test_clean_clone.py`: a file the build copies below `build/` with `shutil.copy2` after the first run, born before it and last changed after it, is accepted by `filmkit verify --release --clean-clone`
- [x] 1.2 `delivery/clean_clone.py`: `placed_before` refuses a file whose `st_ctime` is before the earliest run record's start, and the module's text states the last change

## 2. Place a copy with its own time

- [x] 2.1 `tests/test_repository.py`: `repository.copy_placed` writes the file's bytes and mode below the root, creating its folder, and the copy keeps none of its source's modification or birth times
- [x] 2.2 `repository.py`, `picture/rendering.py`, `delivery/packaging.py` and `picture/repair.py`: `repository.copy_placed` places the staged picture members, the packaged cover and a repaired edition's kept record

## 3. Spec, changelog and release

- [x] 3.1 `openspec/specs/film-package/spec.md`'s clean-clone requirement is restated by this change's delta with the last-change criterion and the new scenario; `CHANGELOG.md` [Unreleased] `### Fixed` entry; `VERSION` 0.47.2 and `docs/install.md` pin
- [x] 3.2 `tests/delivery/test_clean_clone.py` and `tests/test_repository.py` pass; `mise run check` passes
- [x] 3.3 Acceptance on the real consumer: `filmkit verify --release --clean-clone` run by this release's engine on `ethos-film` v2.1.0's clean clone built in place passes the clean-clone check (v0.47.1 refused 26 placed files) and stops at the records of the tag's engine as `another engine: recorded 0.47.1, running 0.47.2`, with `filmkit check --read-only` naming the lock's `v0.47.1` pin; the tag's own engine compares the clone with the release and passes; record under `build/evidence/backport-the-clean-clone-fix/`
