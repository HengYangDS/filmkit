## Why

The ocr review of 18 December 2026 left two findings for Changes of their own
(`build/evidence/audit-2026-12-18-ocr/report.md` in the films session), each to be measured on the
films first. Both were measured on 19 December (`build/evidence/close-scan-last-findings/` there)
and stand as defects:

- **b4 #24.** Each pause inside a thought is capped in the native quiet that its own join window
  finds. Where the aligner places a word with no length inside a pause's quiet, the two pauses on
  either side of it find the same quiet, and each cuts it. With 300 ms of quiet around such a word
  at a cap of 0.12 s, the two cuts take 0.19 s from the aligned times and 0.17 s from the
  recording, so the next word is heard 20 ms after its aligned start, and the pause keeps 0.13 s
  of quiet where one cut would leave its cap; where the two cuts coincide, samples are played
  twice. The independent review of this Change found the same quiet read twice by the floors of
  the pauses, where the first pause's floor won, and by the joins between thoughts, where the next
  words moved 10 ms further than the sound.
- **b2 #21.** A resonance counts as a formant while its bandwidth is under `BANDWIDTH_HZ`, 400 Hz,
  but `narration.terms.formants` reads the bandwidth of a root of radius r as −0.5·fs/π·ln r, half
  the −3 dB bandwidth −fs/π·ln r, so it admits resonances up to 800 Hz wide. Read by the standard
  formula under 400 Hz, the 45 occurrences of ETHOS in `ethos-film`'s soundtracks keep every
  verdict; one reading moves 8 Hz and one 6 Hz. `ddwg-film` declares no term.

## What Changes

- `soundtrack.quiet` treats the quiet that two pauses of a thought share, where the word between
  them lies inside it, as one pause: capped once at the larger of their caps and lengthened once to
  the larger of their floors. Where the runs overlap only through a window that reaches past a
  short voiced word, the longer run keeps its own cap and floor.
- `soundtrack.pauses.thought_joins` refuses two joins between thoughts that share one quiet.
- `narration.terms.formants` reads a resonance's bandwidth as −fs/π·ln r and keeps one under
  400 Hz.
- `CHANGELOG.md` records them under `[Unreleased]`, and where a film's soundtrack and its term
  readings may change.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `narration-endings`: the quiet that two pauses inside a thought share is one pause; two thought
  joins that share one quiet are refused.
- `spoken-readings`: a formant is a resonance narrower than 400 Hz by the standard bandwidth.

## Impact

`src/filmkit/soundtrack/quiet.py`, `src/filmkit/soundtrack/pauses.py`,
`src/filmkit/narration/terms.py` and their tests. No command, option or declaration field
changes. A film's soundtrack changes where two pauses of a thought share a native quiet run; its
assembly refuses a take whose thought is aligned inside the quiet between two others; its term
readings change where a resonance between 400 and 800 Hz wide was read as a formant. Each film
rebuilds and compares under its own standard before it adopts the release.
