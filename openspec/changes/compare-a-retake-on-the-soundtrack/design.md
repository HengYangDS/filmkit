## Context

See [proposal.md](proposal.md). `soundtrack/gates.py:check_sound` writes the edition's gate
record with `clarity`'s `thoughts` rows (`id`, `cpp_db`, its grids, `below_floor`), binding the
soundtrack, timeline and assembly by SHA-256 and the engine version. `gates.selected_takes`
gives each thought's selected take by its audio SHA-256 and whether the assembly holds it.
`graph/bindings.py:gated` binds the `[sound]` table to the `check-sound` node, so a change of
the table makes the node stale.

Surveyed before building: no installed skill or engine helper compares two sound gate records
or keeps a previous edition's thought clarity; `soundtrack.clarity` measures one soundtrack.

## Goals / Non-Goals

**Goals:**

- A film that names its previous edition's sound gate record is refused when a retaken thought
  reads lower on the assembled soundtrack than the take it replaces, beyond the margin.

**Non-Goals:**

- Keeping or decoding the previous edition's soundtrack; exceptions to the comparison; any
  change to the clarity measure or to films that declare no previous edition.

## Decisions

1. **The film names the previous record at `[sound] previous`.** A path relative to the film's
   root or absolute, read as a JSON object holding `clarity.thoughts`; `previous_margin_db`, a
   float 0 to 6, defaults to 0.3, and a film that states the margin without `previous` is
   refused at load, as `clarity_exceptions` needs its margin.
2. **Each thought row states its take.** `clarity.thoughts` rows gain `take_sha256`, the audio
   SHA-256 of the selected take the assembled soundtrack holds, null where the thought has no
   selected take or the assembly holds another selection (`gates.selected_takes`).
3. **The gate compares on the soundtrack.** With `previous` declared, `check_sound` reads the
   previous record (missing or unreadable: one refusal naming the path and the problem) and
   for each current thought whose `take_sha256` differs from the previous row's, with both
   readings stated, refuses when the current clarity is lower than the previous by more than
   the margin (compared at 0.01 dB), in one finding naming the thought, both readings, the
   margin and both take digests. A thought absent from the previous record, or whose row
   states no `take_sha256`, is not compared; a thought whose take did not change is not
   compared.
4. **The node binds the previous record.** With `previous` declared, `check-sound`'s bound
   inputs include the previous record file, and the gate record states its SHA-256 as
   `previous_sha256`: a change of the record or of its path makes the plan call the node
   stale.

## Risks / Trade-offs

- The previous edition's gate record must be kept by the film where it declares; a record
  written before this Change states no `take_sha256`, so it compares nothing until the film
  records a gate of its previous edition again.
- A previous edition whose thought was renamed or removed is not compared, which is the
  intended scope.
