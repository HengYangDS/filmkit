## Context

`close-scan-findings` and `close-scan-open-items` closed every finding of the 18 December ocr
review but two, which change what a film hears or measures and were to be measured on the films
first. The measurements of 19 December are kept in `build/evidence/close-scan-last-findings/` in
the films session, with the independent review of this Change (`review.md`).

## Goals / Non-Goals

- Each fix sits in its one owner, with a test that fails without it.
- No command, option or declaration field changes.

**Non-Goals:** how many of the films' current recordings hold a native quiet that two pauses
share: the builds on this host that match a tagged source are of filmkit 0.22.3, and the films'
current checkouts are ahead of their builds, so the count waits for each film's next rebuild.

## Decisions

### 1. The quiet that two pauses of a thought share is one pause

Each pause inside a thought is measured in its own join window, from 65 ms before its left word
ends to 65 ms after its right word starts, and its native quiet is the longest quiet run there.
Two consecutive windows overlap where the word between them is shorter than 130 ms, so two runs
can overlap in two ways. Where that word lies inside their quiet, from its aligned start to its
end, as a word aligned with no length does, the two runs are one quiet: before this Change each
pause cut it, so the recording lost less than its aligned times, or, where the two cuts
coincided, played samples twice. Where the word does not lie inside it, the shorter run is the
other pause's quiet seen through a window that reaches past a short voiced word. `_shared` tells
the two apart. In `_cap_cuts` a shared run joins the run before it and is capped once at the
larger of their caps, as a pause takes the largest cap of its marks; otherwise the longer run
keeps its own cap. Runs that do not overlap are cut as before. Test:
`tests/soundtrack/test_shared_quiet.py`.

### 2. The same quiet reaches the larger of the two floors

`_floor_plans` already skipped a plan that began before the one before it ended, so shared
quiet was never lengthened twice, but the first pause's floor won: 「先，看。说」 lengthened a
shared quiet to the comma's 0.16 s and 「先。看，说」 to the sentence end's 0.32 s. It now joins
runs as decision 1 does, so a shared quiet is one pause at the larger of the floors, measured over
both runs, and records the marks of both. Test: `tests/soundtrack/test_shared_quiet.py`.

### 3. Two thought joins that share one quiet are refused

`thought_joins` measures each join between thoughts the same way. Two of them overlap only where
the thought between them is aligned inside the quiet, from its first word's start to its last
word's end under 130 ms: the independent review showed `design_thought_pauses` then moved the next
words 10 ms further than the sound. No pause can be designed at each of two joins in one quiet,
so the assembly refuses in one line that names both joins and says the thought between them is
aligned inside it, as it already refuses a join with no measured quiet. Test:
`tests/soundtrack/test_shared_quiet.py`, beside the tests of decisions 1 and 2, since `test_pauses.py` holds
its 500 lines.

### 4. A formant's bandwidth is the standard one, under 400 Hz

The −3 dB bandwidth of a resonance whose root has radius r at sampling rate fs is −fs/π·ln r;
`formants` read −0.5·fs/π·ln r, so `BANDWIDTH_HZ = 400` admitted resonances up to 800 Hz wide.
Doubling the constant with the formula would keep every reading, but 400 Hz is the line the
constant states and the usual one for a formant. Read by the standard formula under 400 Hz, the
45 occurrences of ETHOS in `ethos-film`'s soundtracks of its v2.0.1 build keep every verdict, one
zh occurrence's F2 moves 8 Hz and one en occurrence's F1 6 Hz, the references' F1 do not move
and the medians move by at most 0.1 Hz; `ddwg-film` declares no term. Test:
`tests/narration/test_terms.py`, through a model of known roots 390 Hz and 410 Hz wide.

## Risks / Trade-offs

- [A film's soundtrack changes where two pauses of a thought share a quiet run] → only there,
  and in three ways: a shared quiet that each pause cut is cut once; one that neither pause cut,
  each run being under its cap, may now be cut, as one run over the larger cap; and one that one
  pause cut takes the larger cap of the two. Its lengthening takes the larger floor likewise. The
  recorded assemblies of both films (1,565 cuts) show no cut overlapping the one before it, but
  they are of earlier builds and cannot show shared quiet that was cut once or not at all. The
  release says so, and each film rebuilds and compares before it adopts the release.
- [A take whose thought is aligned inside a quiet is refused at assembly] → such a thought is not
  heard as aligned; the film narrates it again.
- [Runs on either side of a thought join] → they overlap only where the time from the start of
  one thought's last word to the end of the next thought's first word is under 130 ms; each is
  cut in its own run, as before, since the quiet of a thought join is designed after the caps.
- [A take's term readings change] → a resonance 400 to 800 Hz wide no longer counts, so a frame
  may show fewer formants and a vowel's median may move. On the measured soundtracks no verdict
  changed; the readings of takes that were not selected were not measured.
