Every command named here is light.

## 1. Findings

- [x] 1.1 Pass `strict=True` to both `map()` calls of `src/filmkit/picture/faults.py` that join a
      run's box with a frame's box, and remove the quotes of `list["Timer"]` in
      `tests/picture/test_decode_deadline.py`. Done when ETHOS's static gate reports no finding:
      `ethos prove --gate native-static --execute --json` passes.
      Ruff 0.17.6, as ETHOS beta.14's runtime carries it, run isolated at line length 100, target
      `py314` and rules E, F, B, I and UP over both files, prints `All checks passed!`, and
      `ruff format --check` finds both already formatted; the single-gate
      run then leaves only `quality_obligation_unproven:behavior`, which a static-only run always
      leaves.
- [x] 1.2 Run the tests that cover both files. Done when
      `uv run --python 3.14 --frozen --offline --group dev python -m pytest -q -c .config/checks/pytest/pytest.toml --rootdir=. tests/picture/test_decode_deadline.py tests/picture/test_faults.py`
      passes.
      15 tests pass in 8.6 s.

## Workflow follow-up

- Archive this Change and prove the archived head once.
- Publish the proposal, wait for both forges' review jobs, land, publish `dev` and `main`, and read
  the protected jobs back; then retire the lane.
