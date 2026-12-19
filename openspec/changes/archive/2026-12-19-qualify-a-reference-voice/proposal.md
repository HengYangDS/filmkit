## Why

The draft `let-narration-converge` holds, in its decision 8, that a reference voice is qualified on the film's own thoughts before the film narrates with it. Today that is done by hand. On 18 November 2026 a person cloned a film, replaced its cast's reference, emptied its retakes, narrated the edition and ran `select`, `fit` and `judge`, with scripts outside any repository (`build/evidence/let-narration-converge/voice-v3/` in the films session). A reference that the edition's lines refuse is found only after an edition has been narrated from it, and the cast keeps no trace of what its reference gave.

A reference holds what a seed cannot give. With the English reference the films released, 33 of 46 first takes of one edition read under the owner's line; with another reference, none did. And a reference sets the speech's length, which no choice of takes moves by more than a few per cent. On 22 November 2026 the owner's ear rejected two voices that the clarity number had ranked first, so the owner's ear still decides which voice; the engine can only say what the edition's lines would say of one, and give the measures the ear compares.

## What Changes

- **A new verb, `filmkit qualify --edition CODE --record FILE --recording FILE`.** It narrates every thought of the edition once from the candidate reference, in a copy of the film outside it whose cast speaks from that reference and holds no retake. It runs the engine's own narration, judgment and count there; the narration's own lines go to standard error. It writes the qualification record in the film's `build/evidence/qualification/<code>/` and prints one line.
- **What qualifies a reference.** No first take reads under a clarity line the film declares for a single thought, whatever its other lines say. The record also states every other line that refused a first take, the clarity of each take, the seconds of the first takes, the assembly's count of them and the narration's pitch as the review measures it. Those are readings, not the verdict: an edition lasts as long as its narration, a convergence settles the other lines, and the owner's ear judges the voice.
- **BREAKING: the `reference` edit binds only a qualified recording.** It refuses, in one line, a recording that has no qualification record of its SHA-256 for the edition, or one that did not qualify. It writes the record's summary into the cast as `reference_qualification`.
- **`filmkit check` holds a cast's qualification to its reference.** The question `references` refuses a `reference_qualification` of another recording than the cast's. A pass names each edition whose cast holds none as not judged, so the films whose references the owner chose before this release keep passing, and the gap stays visible.

## Capabilities

### New Capabilities

- `reference-qualification`: the verb, its record and verdict, the binding's requirement and the check's reading.

### Modified Capabilities

None. The `reference` edit's new refusal and the check's new findings are stated in the new capability.

## Impact

- `src/filmkit/narration/qualification.py` (new), `src/filmkit/narration/references.py`, `src/filmkit/narration/script_edits.py`, `src/filmkit/declared_sources.py`, `src/filmkit/check.py`, `src/filmkit/graph/cli.py`; `docs/verbs.md`; their tests.
- A film that binds a new reference runs `filmkit qualify` first. It is heavy work: it narrates a whole edition and needs the speech model supplied. A film's casts and output bytes do not change until it binds a reference.
- Out of scope: choosing a voice, which is the owner's ear; new thresholds; the selection over the whole edition (decision 3 of the draft), which follows this Change.
