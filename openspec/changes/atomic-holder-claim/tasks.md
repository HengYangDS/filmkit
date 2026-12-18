## 1. Two concurrent processes cannot both claim a stale holder

- [ ] 1.1 Red: in `tests/test_repository.py`, two concurrent calls to `hold` on
  a folder whose holder names a dead process both return without raising; at most
  one holds the folder (the test confirms only one is the live holder).
- [ ] 1.2 Rename-based claim in `hold` in `src/filmkit/repository.py`; 1.1 passes
  and all existing repository tests pass unchanged.
