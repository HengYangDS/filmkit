## Why

The `film-engine` specification's requirement "A film is built through one command of twelve
verbs" names twelve verbs. The console command's parser, `src/filmkit/graph/arguments.py`,
offers fifteen: in its order it also names `adopt`, `qualify` and `publish`. The requirement's
title and its two scenarios repeat the stale count, so the spec describes a command that the
engine does not offer.

## What Changes

- `openspec/specs/film-engine/spec.md`: the requirement is renamed to "A film is built through
  one command of fifteen verbs"; its statement lists the fifteen verbs in parser order; the
  preview and subset scenarios say "the fifteen verbs".

Out of scope: the parser or any engine code; `docs/verbs.md`; any other requirement.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `film-engine`: the requirement that names the console command's verbs states all fifteen the
  parser offers.

## Impact

The `film-engine` specification alone. No code, test, gate or film changes, and the Changelog
gains no entry.
