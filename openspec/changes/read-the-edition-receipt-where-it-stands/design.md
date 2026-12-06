## Context

The engine at `e5d19f14`, 0.44.0's head; paths are below `src/filmkit/` and each `path:line`
stands there.

- **The fault.** The fused December film's chapter 1 to 5 copy, upgraded to 0.44.0, ran
  `narrate:zh` twice and each run refused in seconds: `01: the take carried from 491b927025fa is
  not reused by its job: Retained utterance input changed; its former files stand`
  (`narration/thought_groups.py`'s `RetainedUtteranceError`). The copy's edition receipt stands
  where 0.41.0 left it, beside the recordings at
  `build/evidence/editions/zh/ear-first/narration-receipt.json`, and no key folder above it holds
  one; the refused run's own key folder, `narrate/66cb09121b341561/`, holds nothing.
- **The places.** A run's key is stated in `KEY` beside the node's name in `FILMKIT_NODE`, and
  every child inherits both (`graph/places.py:11`, `:47`). `places.resolve` returns the writer's
  open key folder for an output of the writer's own node (`graph/places.py:200-216`, the keyed
  branch at `:211-212`), the writer's standing record's place for any other node, and the place
  of today where no such record stands.
- **The receipt's place.** The narration names its receipt through the place rule, inside the
  node's open run (`narration/narrate.py:69-78`), so `--receipt` names the run's own (not yet
  written) file. That is right for the run's write.
- **The read.** `carry.kept_digests` reads `request.receipt` as "the digests of the part that the
  edition's receipt states for the request's segments" (`narration/carry.py:112-115`), and
  `carry.keeps` reads it for the takes a record of hearing names (`:287`). Both use
  `repository.read_entry`, which reads the path as given. Under a keyed run they read the run's
  own file, absent at that moment; under a run with no key the same path is the standing receipt.
  `former_requests` then orders the digests that the receipt states with the edition's digest
  first (`:123-135`); with that digest unknown, an older take's digest comes first, `found` reuses
  that take, `carry` copies it, and the job's reuse check refuses it.

## Goals / Non-Goals

**Goals:**

- A keyed run reads the edition's receipt where it stands, and carries the take the edition was
  last narrated with.
- One owner for the new rule, in the module that already owns where a place stands.
- No output byte changes: the write places stay as they are.

**Non-Goals:**

- The recorder's folder and the two caches, stores that keep their places (design decision 11 of
  `key-outputs-by-their-inputs`).
- A node's reads of another node's output, which the standing record already resolves.
- The process work a run files under its receipt, which belongs to the run's own folder.

## Decisions

### 1. The rule, in the place module

- **Chosen:** `places.previous_place(path)` returns the place of an output as a reader outside the
  writer's open run resolves it: the place where the writer's standing record states the output,
  the place of today where no record states it, and the path itself where no node writes it. It
  resolves the path's place of today first (`unkeyed`), so it answers alike for a keyed and an
  unkeyed path; under `today()` it answers for the place of today, where `resolve` answers as
  given.
- **Rests on:** the places resolution (`graph/places.py:200-216`) and the standing record
  (`:178-197`).
- **Why this name:** `runs.previous(node, code)` answers a node's previous record, a different
  notion; `previous_place` says what this rule returns.
- **Why not inside `resolve`:** `resolve` answers for the caller's own run, and its keyed branch is
  right for the writes the narration makes. A run's outputs and the edition it replaces are two
  different places; naming them apart is what the rule is for.
- **Why not an environment mask:** clearing `FILMKIT_NODE` or `KEY` around the read would make
  every other resolution in the same process answer for the wrong caller, and every child inherits
  the variables.
- **Scope:** `graph/places.py`; its docstring.

### 2. The carry reads through it

- **Chosen:** `kept_digests`, which `carried` reaches through `former_requests`, and `keeps` read
  `places.previous_place(request.receipt)`. The module's docstring, which already says "the
  edition's receipt", stands.
- **Rests on:** the two reads (Context).
- **Weighed:** a second `--receipt` argument for the edition's place. It keeps the read inside
  `narrate.evidence_paths`, where both places are named, and costs a new argument on the
  synthesis's interface and its callers. The carry is the only reader of the edition's receipt,
  and it is the module whose docstring names it.
- **The audit (task 2.2):** no other read of the kind was found. Inside a node's run, the receipt's
  own write and the process work beside it are the run's (`narration/narrate.py:76`,
  `narration/synthesis.py:109`, `narration/processes.py:121-128`); the alignment and transcript
  the same run reads are read from its new receipt (`narration/alignment.py:97`,
  `narration/transcription.py:70`), and their caches are stores (`graph/bindings.py:197-204`); the
  check's verdict, the readings' plans, the picture gate's work folder and the package's artifacts
  are each written by the run that reads them (`check.py:549`, `narration/readings.py:495`,
  `picture/gates.py:682`, `delivery/packaging.py:225`). The judgment and convergence records are
  not declared outputs: their write places stay as they were, and their readers (`judge.py:91`,
  `narration/admission.py:166`) run outside the narrate node's open run.
- **Scope:** `narration/carry.py`.

### 3. What the tests hold

- **`tests/graph/test_places.py`:** inside an open run, `previous_place` returns where the previous
  run left its output, and with no record it returns the place of today; it reads the file the
  previous run wrote and not the run's own folder. A keyed and an unkeyed argument answer alike; a
  path under a key folder that no node writes is returned as given; under `today()` a path answers
  for its place of today.
- **`tests/narration/test_carry.py`:** a keyed request whose receipt is the run's own place reads
  the digest the edition's receipt states, first while that receipt stands at the place of today,
  then while the narrate node's standing record states it in a key folder; a segment whose take
  that digest names is carried rather than the take of another digest.
- **`tests/narration/test_heard_kept.py`:** a keyed narration of a segment narrated anew keeps the
  take the edition's receipt names, though the film's declared hearings name another take first.
- **The distinguishing result:** before the change, `kept_digests` returns the empty set, which
  leaves an older take's digest first; after it, the digest the edition's receipt states comes
  first, and the take it names is carried.

## Risks / Trade-offs

- A film built before 0.42.0 has no standing record naming its receipt; `previous` then returns
  the place of today, which is where that build wrote it: the read is the one 0.41.0's run made.
- A standing record that names another output of the same node keeps its answer: the rule reads
  the record's own statement for the output, not the node's first output.
- No write moves, so no key changes and no film's outputs change bytes.

## Migration Plan

A film adopts by pinning the release that carries this Change. Its next narration reads its
edition's receipt where its last run left it; nothing in the film's sources or its build changes,
and a rebuild from the former tag is unchanged. The release is a patch, not breaking.

## Open Questions

None.

## Sources

- The two refusals and the copy's evidence folders are the chapter 1 to 5 copy's, of 6 December
  2026, `fused-picture/move-044/chain-044-ch1-5/`.
- The read-only probe of the edition's receipt and the digest order is `move-044/probe_keyed.py`.
