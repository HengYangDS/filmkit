# Design

## Context

The lock holds Node 26.14.0 for five platforms. For `linux-arm64-musl` it names Node's source archive
with `install = "source"`, written on 2026-12-01 when the unofficial builds published no 26.14.0
build for that platform (Change `move-coverage-and-node-to-latest-stable`, design decision 4). The
unofficial builds now publish `node-v26.14.0-linux-arm64-musl.tar.gz`, and mise's node backend takes
a precompiled build when one exists, so a full `mise lock` rewrites the row. On 2026-12-16 and again
on 2026-12-23 each regeneration needed a manual restore of the source entry.

## Goals / Non-Goals

**Goals:**

- The lock takes the unofficial build with its published checksum, so `mise lock` no longer changes
  the row.
- The row keeps a checksum that its publisher states.

**Non-Goals:**

- Moving Node's pin or any other entry; changing a host or CI install.

## Decisions

- Adopt the unofficial build rather than compile from source: design decision 4 of
  `move-coverage-and-node-to-latest-stable` says a later reading that finds the unofficial build
  remakes that entry with the build and its sum, and the lock already takes the unofficial build for
  `linux-x64-musl`.
- Read the checksum from `https://unofficial-builds.nodejs.org/download/release/v26.14.0/SHASUMS256.txt`
  on 2026-12-23 (10:55Z), which states `3102e33c2381663ffe9fca5627d3ded194e3bb7aaf28ca23426155491baa1d69`, the
  same value `mise lock` writes.

## Risks / Trade-offs

- The unofficial build publishes no OpenPGP signature; mise verifies the archive against the
  publisher's `SHASUMS256.txt`, as it already does for `linux-x64-musl`.
- No host or CI job runs on `linux-arm64-musl`; a future job there would install this build.
