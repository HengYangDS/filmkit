## Why

A full review of the engine on 17 December 2026 (a ponytail audit and the ocr rule set; the
retrospective `build/evidence/retrospectives/2026-12-17-project.md` in the films session) found
five defects a run a person starts can reach, and the 15 December audit had left a sixth unproved.
Each was confirmed by reading the line it names. Two families:

- **A failure leaves by the wrong door.** A media read whose tool exits with an error, runs past
  its deadline or prints unreadable output ends as a subprocess or JSON error instead of the
  engine's media refusal; the release comparison reads the rebuilt film's container outside its
  guard; and a picture whose frames FFmpeg measured none of is reported as measured and passing.
- **A shared step is not held, or writes its target too early.** `filmkit supply` has no holder
  and its cleanup removes another fetch's work folder; the soundtrack assembly writes the
  unleveled audio to its final path before the gain and clipping checks; a group target drops
  the film-wide `entry` node; and consecutive full-width marks are dropped from a Chinese
  caption's clauses.

## What Changes

- **A media read that fails is the engine's media refusal**, not a subprocess, deadline or JSON
  error: `media.py` turns a failed FFmpeg or FFprobe run, its deadline and its unreadable output
  into `MediaError`, and the PSNR pass refuses a run that measured no frame.
- **The release comparison guards the rebuilt film's container** inside the decode guard and
  catches a decode that runs past its deadline, so a film that cannot be probed is a failed layer.
- **A group target includes its film-wide node**: `plan.named` names a film-wide member by its
  own name, so `package:all` and `package:zh` include `entry`.
- **The soundtrack assembly levels and checks the audio in a work file** and replaces the
  edition's soundtrack only once the gain and clipping checks have passed.
- **`supply_source` holds the source cache** with `repository.hold`, and its cleanup leaves
  dot-prefixed entries — the holder and another fetch's work folder — alone.
- **The Chinese phrasing keeps a run of consecutive full-width marks** in one clause, so a
  passage's lines hold its exact text.

## Capabilities

### New Capabilities

None: every requirement this change states extends a capability the engine already declares.

### Modified Capabilities

- `film-package`: a failed media read is a refusal or a failed layer; a picture whose frames were
  not measured fails its layer.
- `run-records`: a group target includes its film-wide node.
- `sound-gates`: a refused assembly leaves the soundtrack that stood.
- `pinned-source`: the supply holds the source cache.
- `caption-text`: a run of consecutive full-width marks stays together.

## Impact

- No delivered byte changes: each fix either refuses earlier, reports a failure it already
  counted, or corrects a verdict on a case no film has produced.
- Out of scope: the nineteen Should-fix and ten Nice-to-have findings of the same review, which a
  later Change takes, and the four unproved items of the 15 December audit that reading the code
  closed with no change.
