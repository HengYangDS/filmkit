## Context

`close-scan-findings` and `close-scan-open-items` closed every finding of the 18 December ocr
review but two, which change what a film hears or measures and were to be measured on the films
first. The measurements of 19 December are kept in `build/evidence/close-scan-last-findings/` in
the films session.

## Goals / Non-Goals

- Each fix sits in its one owner, with a test that fails without it.
- No command, option or declaration field changes.

**Non-Goals:** how many of the films' current recordings hold a native quiet that two pauses
share: the builds on this host that match a tagged source are of filmkit 0.22.3, and the films'
current checkouts are ahead of their builds, so the count waits for each film's next rebuild.

## Decisions

### 1. The native quiet that two pauses share is capped once

`_cap_cuts` measures each pause inside a thought in its own join window and cuts the native quiet
it finds there beyond its cap. Two consecutive windows overlap where the word between them is
shorter than the two join margins, and both find the same quiet where that word is aligned inside
it, as the aligner places a word with no length. Each then cuts it: `_crossfade_cuts` plays the
samples between the two cuts twice, and `_moved_by_cuts` moves every later word by both, so the
words are early against their sound. A pause's native quiet is one run of quiet samples, so a
run that overlaps the one before it joins it, and the joined run is capped once at the larger of
their caps, as a pause takes the largest cap of its marks. Where the runs do not overlap, every
cut is as before. Test: `tests/soundtrack/test_quiet.py`.

### 2. A formant's bandwidth is the standard one, under 400 Hz

The −3 dB bandwidth of a resonance whose root has radius r at sampling rate fs is −fs/π·ln r;
`formants` reads −0.5·fs/π·ln r, so `BANDWIDTH_HZ = 400` admits resonances up to 800 Hz wide.
Doubling the constant with the formula would keep every reading, but 400 Hz is the line the
constant states and the usual one for a formant. Read by the standard formula under 400 Hz, the
45 occurrences of ETHOS in ethos-film's soundtracks keep every verdict, one zh reading's F2 moves
8 Hz and one en reading's F1 6 Hz, and the references and medians do not move; ddwg-film declares
no term. Test: `tests/narration/test_terms.py`, through a model of known roots.

## Risks / Trade-offs

- [A film's soundtrack changes where two pauses share a quiet run] → only there: a shared run is
  capped once at the larger cap, where it was cut twice or capped by one pause alone. The release
  says so, and each film rebuilds and compares before it adopts the release.
- [A run joins only the run before it] → two runs on either side of a thought join overlap only
  where that join is shorter than the two join margins of 65 ms; such quiet is then cut once as
  well, where it was cut twice.
- [A take's term readings change] → a resonance 400 to 800 Hz wide no longer counts, so a frame
  may show fewer formants and a vowel's median may move. On the measured soundtracks no verdict
  changed; the readings of takes that were not selected were not measured.
