## Context

See [proposal.md](proposal.md). The lane raises the Python floor to 3.14 and binds ETHOS
0.2.0-beta.14, whose static gate runs Ruff at the target the repository declares. The answer
changes no behavior; it belongs to the lane's third Change only because the first two are archived.

## Goals / Non-Goals

**Goals:**

- The static gate reports no finding at `py314`, so the archived head's full proof can pass.

**Non-Goals:**

- Adopting other rules or settings of Python 3.14, or reformatting files the gate does not flag.
- A Ruff carrier of the repository's own: it keeps ETHOS's shipped settings.

## Decisions

1. **`strict=True`, not `strict=False`.** Both iterables of each call are two-number slices of
   four-number boxes, so they always have equal length; `strict=True` states that and would raise
   on a malformed box instead of silently dropping a coordinate. Alternative: `strict=False`, the
   current behavior made explicit; rejected because a shorter box is a defect, not a case to pass.
2. **Remove the quotes rather than ignore UP037.** Under Python 3.14's lazy annotations a class
   attribute may name its own class unquoted, which is the form Ruff's fix writes; nothing reads the
   annotation at runtime.

## Risks / Trade-offs

- [`strict=True` raises where the old call truncated] → Only for a box of other than four numbers,
  which `Twin.add` never builds; the tests of `tests/picture/test_faults.py` cover the joined runs.
