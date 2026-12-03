## Why

A pronunciation edit that changes no spoken text keeps every take: the narration carries each take to its new request, its audio unchanged and its files renamed by the new fingerprints (`narration/carry.py:1-22` at `e5d19f14`, tag `v0.44.0`). The assembly then writes the soundtrack, the timeline and the captions as before, byte for byte, yet every picture of the edition renders again. The assembly record names each recording by its path, whose name carries its request's fingerprint (`soundtrack/assembly.py:395`, `narration/jobs.py:77-79`), so the record's bytes change, and every node that binds the record by its SHA-256 runs again, from the two stages to the films. On the sample's Chinese edition, the carry Change's acceptance at its head `5aa0a6b4` ran `assemble`, `check-sound`, both stages, `geometry-check` and `player-check-cover`, then a heavy invocation whose ticket held 171 s for a 54 s edition, 102 s in its rerun at `73ae5511`; the soundtrack, the timeline and the captions kept their bytes, and the four films their streams [S2]. Pronunciation edits are how a polyphone is settled, so each would cost a whole edition's render. The engine's queue holds the case as row 6al [S1].

## What Changes

The end state: an edit that leaves every take leaves every picture node fresh; a change that moves what a picture shows still renders it again.

- **The assembly record names each recording by its segment and its audio.** Each entry of `records` keeps `id` and `source_sha256`, the selected take's audio SHA-256, which it states today, and no longer states `path`, the take's file. Equal takes then give an equal record, and the nodes that bind it stay fresh by the engine's rule for an upstream run of new inputs and equal outputs.
- **Nothing else moves.** The stage keeps binding the assembly record and the soundtrack beside the timeline, and its check that the soundtrack is the one the assembly made for the script stays; no reader of the record reads `path`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `film-engine`: the assembly record names each recording by its segment and its audio's SHA-256, so an edit that leaves every take leaves the record, and every node that reads it, as they were.

## Impact

- **Engine:** `soundtrack/assembly.py` (`_assembly_record` and the receipt's docstring).
- **Tests:** `tests/soundtrack/test_assembly.py` (every selected recording renamed with its bytes kept leaves the record's bytes).
- **Documentation:** `CHANGELOG.md` under `Unreleased`, `Changed`.
- **Films** (design decision 5): each edition's assembly record loses `path` at the first assembly after adoption, and the records that state the record's SHA-256 change with it; adoption runs every node of a film once whatever this Change does, since each run record names the engine's version. No published output changes: films, soundtracks, timelines, captions, transcripts, covers and staged documents keep their bytes.
- **Release:** in 0.45.0, beside `hold-each-request-while-the-handlers-change`, with which it shares only `CHANGELOG.md` (design decision 6); not breaking.

Owner: the engine's maintainer.

## Sources

Numbered as in the design.
