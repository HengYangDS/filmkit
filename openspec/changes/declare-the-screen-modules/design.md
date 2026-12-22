## Context

See [proposal.md](proposal.md). filmkit pins ETHOS through the one GitHub pin
`"github:HengYangDS/ethos"` in `.config/mise/config.toml` with `locked_verify_provenance = true`
(Change `ethos-github-pin`, 2026-12-16), and `.config/mise/mise.lock` records each platform's
archive, checksum and `provenance = "github-attestations"`. ETHOS v0.2.0-beta.18 (tag
`a1512bc5`, peeled `75c0a7de`) accepts `[screen] modules` in `.ethos/profile.toml`; the
repository paradigm reads the declaration there and reports writes outside it.

## Goals / Non-Goals

**Goals:**

- The paradigm scan reports no `screen-output` or `structured-logging` gap at filmkit's head.

**Non-Goals:**

- Adopting what ETHOS dev carries after beta.18, the `## CLI Surface` contract among it.

## Decisions

1. **Raise the pin to 0.2.0-beta.18 and regenerate the lock with a full `mise lock`.** The pin is
   one line; the lock is the tool's own output, as the 2026-12-16 Change established. A row a
   full lock moves outside the ETHOS pin is restored only if it was not intended.
2. **Declare the two modules by exact tracked path.** `[screen] modules` takes exact paths or a
   directory root ending in `/`; the complete set is these two files, not a directory.
3. **The spec keeps one requirement, now stating the declaration.** The sentence that deferred
   `[screen] modules` to this Change is replaced by the declaration the repository now makes.

## Risks / Trade-offs

- [A beta.18 gate changes what the proof runs] → the proof on this Change's head runs under the
  new toolchain and must pass as it stands; a gap is repaired here rather than worked around.
- [A full `mise lock` rewrites rows outside the ETHOS pin] → compare the lock diff and restore
  any non-ETHOS row the tool moved unintentionally, as the 2026-12-16 Change did for node.

## Migration Plan

None: the configuration is the repository's own; a film's pin is separate.
