## Context

See [proposal.md](proposal.md). `graph.runs.Run` reads the host's 1-minute load at its start
and again in `measured`, and the record keeps both under `load_1m` (`{start, end}`). Host rule 9
admits a host ticket only while `sysctl vm.swapusage` shows swap used below its limit and
`sysctl kern.memorystatus_vm_pressure_level` reads 1; the engine takes no ticket and reads
neither. The Change `state-the-host-load-in-duration-records` (19 November 2026) left the host's
memory out of the record, and decision 24 of `decide-before-heavy-work` named this decision
for a later reading.

Evidence since that day: on 18 November 2026 a sample build took 894 s against 387 s at a like
load while swap was full; rule 9's limit became an absolute 32 GiB on 21 December 2026, which
holds the state at entry but not during a run, since a ticket's swap rose from 8.8 to 34.5 GiB
in thirteen minutes on 18 November 2026. Retrospectives record swap and pressure at queueing,
never during a run, and no duration record of a film's run has a memory reading beside it.

## Goals / Non-Goals

**Goals:**

- A reader of a run record can tell how much swap the host held and how its memory pressure
  stood when the run started and when it ended.

**Non-Goals:**

- A gate, a threshold or a plan line on memory; the host's admission, which is its owner's; a
  reading on any host that does not state one; the process tree's own memory.

## Decisions

1. **A run record states the host's memory at both ends under `host_memory`.** The same shape
   as `load_1m`: `{"start": ..., "end": ...}`, each end `{"swap_used_mb": <number>,
"pressure_level": <int>}` or null. The two readings are the ones host rule 9 reads: swap in
   use from `sysctl -n vm.swapusage`, in MB (a `M` suffix as stated, `G` times 1024, `K` over
   1024), and the level from `sysctl -n kern.memorystatus_vm_pressure_level`. A host whose
   readings cannot be run, parsed or state one of the two is null for the whole end.
2. **A record of an earlier engine states no `host_memory` and reads as before.** The field
   defaults to null, as a record's `key` does for one of an earlier engine.
3. **Nothing gates on the memory and `filmkit plan` prints as before.** The load has the same
   standing; the record is for a reader comparing durations.

## Risks / Trade-offs

- Two `sysctl` calls at each end of every run add about a few milliseconds to a run. → Accepted;
  a run already reads the load average at each end.
- A reader can misread one sample at one end as the run's peak. → The record states its two
  ends as `load_1m` does; a sample is not a peak.

## Open Questions

None.
