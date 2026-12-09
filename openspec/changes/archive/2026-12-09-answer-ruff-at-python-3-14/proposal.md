## Why

The Change `raise-python-floor-to-3-14` raises the floor to 3.14, and ETHOS 0.2.0-beta.14, bound
by `rebind-ethos-beta-14`, runs the static gate's Ruff 0.17.6 at the declared target, `py314`,
where 0.2.0-beta.12 ran it at `py312`. At `py314` two rules apply that do not apply at `py312`, and
the gate reports three findings, so the full proof of the lane's archived head is refused with
`quality_static_diagnostics`. Neither archived Change can cover a source file any more, so this
Change carries the answer.

## What Changes

- `src/filmkit/picture/faults.py`: the two `map()` calls that join a run's box with a frame's box
  take `strict=True` (B912, `map-without-explicit-strict`, which applies from Python 3.14, where
  `map` accepts `strict`). Both boxes always hold four numbers, so the pairs are unchanged.
- `tests/picture/test_decode_deadline.py`: the class attribute `made: list["Timer"]` loses its
  quotes (UP037). Python 3.14 evaluates annotations lazily, so the class may name itself.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. The behavior of the film kit is unchanged, so `.openspec.yaml` sets `skip_specs: true`.

## Impact

`src/filmkit/picture/faults.py` and `tests/picture/test_decode_deadline.py`. Out of scope: any
other rule, file or setting; the repository keeps formatting and linting with ETHOS's shipped
settings.
