## Why

Decision 7 of the draft `decide-before-heavy-work`: two films saw the order of two takes change
between the take and the assembled soundtrack (an English retake read 0.18 dB above the bound
take and 0.11 dB below it once assembled), and three DDWG English retakes read 0.4 to 0.7 dB
under the takes release 1.3.0 delivered. A take judged alone can pass its line and still read
lower than the take it replaces once it stands in the soundtrack, while only the soundtrack is
what the viewer hears.

## What Changes

- `[sound]` gains `previous`, a path to the previous edition's sound gate record, and
  `previous_margin_db` (default 0.3 dB).
- The sound gate record states each thought's selected take's audio SHA-256, and binds the
  previous record where one is declared.
- `check-sound` refuses a thought whose take changed and whose clarity on the assembled
  soundtrack reads lower than the previous edition's by more than the margin; a film that
  declares no previous edition is unchanged.

Out of scope: keeping the previous edition's soundtrack, exceptions to the comparison, and any
change to the clarity measure.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

`sound-gates`: a retake is compared on the soundtrack with the previous edition's take.

## Impact

`src/filmkit/film.py`, `src/filmkit/soundtrack/clarity.py`, `src/filmkit/soundtrack/gates.py`,
`src/filmkit/graph/bindings.py`, `docs/film-layout.md`, `CHANGELOG.md` and tests.
