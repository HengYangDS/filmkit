## Context

See [proposal.md](proposal.md). The engine at 0.41.0 (`792be194`) declares five gates in `system/gates.toml`, and both proof sets hold all five (`:10-12`); a full proof adds ETHOS's own gates, 13 in all. `native-behavior` (`:43-94`) runs the Python suite in two pytest workers on the two CPUs that its `cpu_reservation` holds, and declares no deadline. Both forges' jobs run the full proof under the CI declaration's one deadline of 45 minutes (`.config/ci/verification.toml:4`, projected to `.github/workflows/ci.yml:20` and `.gitlab-ci.yml:26`) and keep only ETHOS's bounded summary of it, `build/evidence/ci/verification.json` (`.github/workflows/ci.yml:48-54`, `.gitlab-ci.yml:34-40`). `one-proof-per-head` named this deadline as the one to set from hosted seconds once a hosted run neared 600 s (`openspec/changes/archive/2026-11-30-one-proof-per-head/design.md:497-499`).

How ETHOS 0.2.0-beta.12 sets a gate's deadline, read in its installed package: `gate_timeout` returns the gate's own `timeout_seconds` with the source `gate`, else the paradigm's `timeout.gate_seconds` with the source `repository` or `default` (`ethos/adapters/gates/runner.py:511-515`). The default is 600 s and the bound 7200 s (`ethos/contracts/paradigm/paradigm.toml:130-140`); a repository's own value in `.ethos/rules.toml` covers every gate of the repository (`:105-110`); the gate contract refuses a gate's own value above the bound (`ethos/contracts/gates.py:164`, `:239-245`). One deadline covers a verified command and the provider's judgment of its reports (`runner.py:165`, `:300`). A proof names each gate's deadline and its source in the `gate_completed` event it writes to standard error. The payload of each hosted job's proof, at the boundary `host`, names them beside the gate's duration, and the payload of the release's proof, at the boundary `repository`, names the duration alone (`measures.md`, M1 and M3). ETHOS's maintainers, reading their development head `264cb6501` for this Change, report the same default, bound and refusal, the quality specification's requirement "Every gate runs under a recorded deadline", and no page of ETHOS's documentation for adopters that names a gate's deadline; they read it there and did not try it against filmkit. No page under the documentation that beta.12 ships names `timeout_seconds` either.

The measures stand in `build/evidence/give-the-behaviour-gate-its-hosted-time/measures.md`: the maintainer's host's runs (M1), GitHub's (M2), GitLab's (M3), the suite's own durations (M4) and the budget's computation (M5). The decisions below cite them by item.

## Goals / Non-Goals

**Goals:**

- `native-behavior` ends within its own deadline on every host that runs it, in a run as slow as the slowest measured and in one up to twice as slow.
- The rule that derives the budget stands once, in this design's decisions 2 to 5; the specification holds what the repository's declarations and its test enforce.

**Non-Goals:**

- A faster suite. Its time is spread over many tests (M4), and the slow run was the runner's (M2).
- A deadline for the other gates, none of which any record brings near half of the default (M1, M3).
- ETHOS's default, and what its hosted record keeps, which are ETHOS's (decision 7).
- Running a stopped gate again, which would hide the cause and double the wait.

## Decisions

The decisions are the engine's maintainer's, made on 1 December 2026 for this Change.

1. **The gate's own deadline.**
   - **Rests on:** ETHOS's two places for a deadline, the gate's own `timeout_seconds` and the repository's `timeout.gate_seconds`, which covers every gate.
   - **Chosen:** the gate's own, on `native-behavior` alone.
   - **Compared:** the repository's value, which would give the same longer deadline to the twelve other gates, eleven of which end within seconds on the maintainer's host (M1), so that a hang in any of them would hold the proof that long.
   - **Applies to:** `system/gates.toml`.
2. **The budget is twice the slowest run measured on any host that runs the gate, rounded up to a whole minute, and leaves the hosted job room for its other parts.**
   - **Rests on:** the slowest run measured is one stopped run, estimated from its progress (M2), and the suite grows between derivations (M4). The factor two is a chosen margin: it keeps a worker as slow again as that run, or a suite of twice the time, inside the deadline. A run that its deadline stopped counts as its duration over the share of the gate's time that the tests it finished took in the suite's own time profile, the one recorded at its head (M2, M4), since the suite's last tests take longer than its average; where a forge keeps no gate duration, the proof step that held the gate bounds it from above.
   - **Chosen:** twice the upper end of M2's estimate, rounded up to a whole minute; M5 computes it and is the one place the number stands. It holds only if the budget plus twice the rest of the slowest job measured stays inside the job's 45 minutes, which M5 checks. Cost: a hang in the suite holds a host ticket and a hosted job for the whole budget, against 10 minutes now.
   - **Compared:** the slowest run rounded up (720 s), which leaves no room for a slower worker or the suite's growth; twice the median of M2's four proof steps (944.6 s), which keeps the slowest run measured with 1.3 times its time; three times (2160 s), which holds a slower tail at 36 minutes per hang; the share of tests that the stopped run finished, which puts its complete run at 655.6 to 671.4 s and the budget at 1380 s, a run only 1.95 times the time-profile estimate's 707.6 s (M2); a round figure with no measure behind it.
   - **Reopened when:** a run passes either of decision 5's thresholds, or a forge's record names the gate's own time in a passing hosted run (decision 7).
3. **A gate declares a budget once a run of it takes more than half of ETHOS's default on a host that runs it.**
   - **Rests on:** decision 2's margin: a gate at half the default ends past it on a runner twice as slow.
   - **Chosen:** the rule names `native-behavior` today. `node-behavior` keeps ETHOS's default (M1, M3) and joins the rule when a run of it passes 300 s.
   - **Compared:** a budget for every test gate now, each from no measure.
4. **The measures come from ETHOS's records and the forges' job records, and stand once, in `measures.md`.**
   - **Rests on:** ETHOS keeps each local gate's duration in its gate results, the suite's own reports in its retained artifacts and each gate's deadline in its proof's events; a GitHub job's record names each step's start and end (`gh run view --json jobs`); a GitLab guest keeps the proof's payload, with each gate's duration and deadline, in its checkout (M3).
   - **Chosen:** the Change reads them once (task 1.1) and keeps the reading in its evidence; the rule's next derivation reads the same records.
   - **Compared:** a tracked file of durations in the repository, a second record of what ETHOS and the forges already keep.
5. **The budget is derived again when a run takes more than half of it.**
   - **Rests on:** decision 2's margin, which the declared value carries: a run past half of the gate's `timeout_seconds` has a deadline less than twice its time. And the two kinds of record: a gate's own time where a record names it (M1, M3), and on GitHub only the proof step that holds the gate (M2).
   - **Chosen:** at each release, before its tag, each record of the gate's own time is compared with half its declared `timeout_seconds`, and each hosted proof step with that half plus the time that the step holds besides the gate, 173.4 s in the slowest step measured (M2); a run past either has the budget derived again by decision 2. The gate's threshold follows from the declaration, the step's from it and M2's 173.4 s, and a complete run of the worker that the budget came from passes both: 720 s against about 707.6 s, 893.4 s against about 881.0 s (M5). A step check catches a gate past half its deadline only where the step's other parts took as long as the slowest measured: an 880 s step that held 90 s besides the gate passes, though its gate took 790 s. The Release section of `CONTRIBUTING.md` names the check. The new budget rests on a gate's own time where a record names it; where only a step does, the step bounds the gate from above, which can lengthen the budget by at most twice the time that the step holds besides the gate.
   - **Compared:** fixed thresholds taken from the estimate, which stand only in the evidence and go stale with the next budget; the stopped run's own step, which held a gate cut off before its end, so that a complete run as slow would pass it; half the budget against a whole proof step, which mixes the gate with the other gates and would fire on a run faster than the one the budget came from; deriving again only after a timeout, which stops a release first.
6. **A test holds the gate to a deadline of its own, shorter than the hosted job's.**
   - **Rests on:** a deadline at or past the job's own could never end the gate on a hosted run. The job's room for its other parts rests on measures that no repository file holds, and decision 2 checks it when the budget is derived.
   - **Chosen:** `tests/test_gates_registry.py` reads `system/gates.toml` and `.config/ci/verification.toml`: `native-behavior` declares `timeout_seconds`, and every gate's own deadline is shorter than the job's.
   - **Compared:** half the job's deadline (1350 s), which the rule's own budget (M5) passes; a margin written into the test, a second copy of a measure; a test that restates the budget, a second copy of M5's number.
7. **ETHOS's part.**
   - **Rests on:** two findings. The default of 600 s applies to every gate that declares no deadline of its own, in every repository ETHOS governs, hosted runners included, and no page for adopters names a gate's own deadline (the maintainers' reading above). The record that a hosted job keeps is ETHOS's bounded summary of the proof: it names a failing gate's duration and moves the passing gates' records into a payload that stays on the runner (`bound.moved`, `bound.detail.path` in the stopped run's `verification.json`), with no gate's native reports, so a governed repository measures a passing gate on GitHub only by its job step (M2).
   - **Chosen:** the engine's maintainer sends both findings to ETHOS's maintainers with `measures.md` (task 3.1), as the owner's C-5 asks of a fault found in a source. This Change rests on beta.12 as it is.

## Risks / Trade-offs

- A hang in the Python suite holds a local host ticket and a hosted job for the whole budget (M5), against 10 minutes now. → No test of the suite took longer than 20 s at `792be194` on the maintainer's host (M4); the job's 45 minutes bound the hosted cost.
- A hosted runner more than twice as slow as the slowest seen stops a release as on 1 December. → Decision 5 derives the budget again from that run.
- The hosted measure rests on one stopped run, estimated from its progress by the suite's time profile on the maintainer's host; the hosted worker's own profile is not recorded (M2). → Decision 5 compares each later run with half the declared budget. Task 1.1 read every run's job record at `792be194` and GitLab's own gate times, at most 239.48 s (M2, M3); a slower complete run moves the budget.
- The budget is one more number in the gate's declaration. → Decisions 2 to 5 derive it from named records, and a test holds it inside the job.

## Migration Plan

The Change lands in the 0.42.0 lane and ships with 0.42.0. The release's one proof names the gate's deadline and its source `gate` in its `gate_completed` event, which the release keeps beside the proof's JSON (M1); the release then compares each run with decision 5's thresholds before its tag, as the Release section of `CONTRIBUTING.md` states. To roll back, revert the declaration and the test's first assertion together; ETHOS's default applies again. No film is touched.

## Open Questions

None.
