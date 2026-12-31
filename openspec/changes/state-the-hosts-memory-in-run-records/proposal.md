## Why

Decision 24 of `decide-before-heavy-work` admitted the host's 1-minute load in every run record
and left the host's memory to be decided at its next reading. Three builds of the sample film on
17 November 2026 took 335.9 s, 468.7 s and 692.1 s; on 18 November 2026 a build took 894 s
against a baseline of 387 s at a like load while the host's swap was full, so the load alone did
not tell a slow engine from a host short of memory. No later reading can tell either, because no
record states the host's memory while a run takes place.

## What Changes

- A run record states the host's memory at both ends of its run, as host rule 9 reads it: the
  swap in use in MB and the memory pressure level, each null on a host that states none. A
  record of an earlier engine states no such field and reads as before. Nothing gates on it and
  `filmkit plan` prints what it printed.

## Capabilities

### New Capabilities

### Modified Capabilities

- `run-records`: a run record states the host's memory at both ends beside the load.

## Impact

`src/filmkit/graph/runs.py` (`host_memory`, `Run.measured`), `src/filmkit/graph/records.py`
(`Common.host_memory`, `MEASURED`), `src/filmkit/narration/converge.py` (the convergence record's
`run` section keeps it beside the load), `tests/graph/test_runs.py`, `tests/graph/test_records.py`
and `tests/narration/test_converge.py`.
