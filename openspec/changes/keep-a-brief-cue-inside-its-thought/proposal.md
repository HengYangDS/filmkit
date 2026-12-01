## Why

The caption timing gives a cue shown under a second, or an English cue read faster than 25 characters per second, its reading time by joining it to an adjacent cue or holding it into the quiet after it (`steady_short_cues`). Its description says it joins a cue "of the same segment and thought", and the rest of the engine keeps a cue inside its thought: the module states that a cue never crosses a thought, the timing refuses a caption line across a thought's edge, and the caption-text specification says that no cue crosses a thought. The join itself compares only the two cues' segments, so it stops at a thought's edge only where a sentence ends there. The cue that ends a thought ends other than at a sentence's end when its line also carries a mark with no spoken unit that opens the next thought, a dash or an opening quote. A Chinese segment's authored lines may do so; an English segment's may where its first thought ends inside a quotation, or at an abbreviation such as "U.S." that the English phrasing does not read as a sentence's end. The edition then shows a cue that holds two thoughts, and the next thought's first words appear before its pause is over. The narration's judgment, which times each thought alone as the sound gate will, cannot give that cue: the line and the sound gate judge different texts, and a film cannot declare one text that settles both. On the search that found it, the line passes five segments whose joined cue the sound gate refuses, against the guarantee that the gate refuses nothing the line accepts; each holds a thought that ends no sentence, an input the narration refuses. It has been so since the engine's import.

The third re-check of `break-captions-by-reading-rate` found it outside that Change, in 492 of the 1,216 lead cases its search timed, and in none of the twelve consumer editions; the engine's queue holds it as row 6w, for filmkit 0.42.0.

## What Changes

- **A brief or fast cue joins only a cue of its own thought.** The timing reads each cue's thought where it places the cue's line, from the same thought ends by which it refuses a line across a thought's edge, and `steady_short_cues` joins two cues only where their segment and their thought are the same. Its description, which already says so, now holds.
- **The hold is unchanged.** A cue that joins nothing still holds into the quiet before the next cue of its segment, across its thought's pause; it shows only its own words and moves no cue's start.
- **One statement in the specifications.** The caption-text requirement on a fast English cue says "of its thought" where it said "of its segment"; a new requirement states that no caption cue crosses a thought and refuses a line that would; and another states the brief join, which stood in no requirement: its measures, its thought and its hold. A new narration-convergence requirement states what the line's timing then gives: on the words the edition lays out, a thought's own cues show the edition's text of that thought in the edition's lines, but where the thought's own timeline times a line differently, from its first word, without the early start that the word before may give the first line, to the least quiet after it, the timing may join the thought's lines otherwise than the edition does.
- **No film's output byte changes.** Measured on the twelve consumer editions and the sample's two: every cue and every caption record byte-identical, and no cue across a thought's edge before or after.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `caption-text`: an English cue read too fast joins only a cue of its thought; no caption cue crosses a thought; a cue shown under a second joins a cue of its thought by stated measures, or holds.
- `narration-convergence`: a thought's own cues show the edition's text of that thought in its lines, but where the thought timed alone, from its first word to the bound after it, joins its lines otherwise.

## Impact

- **Code:** `src/filmkit/captions/timing.py` (`_segment_cues`, `_timed`, `steady_short_cues`); the comment on line ends in `src/filmkit/narration/spoken_units.py`.
- **Tests:** `tests/captions/test_thought_cues.py`.
- **Text:** `CHANGELOG.md`; the specifications through the deltas.
- **Kept as they are:** `thought_cues`, `thought_holds` and every other function of `captions/timing.py`, `narration/caption_rate.py`, `soundtrack/gates.py`, the form of a timeline's cue, `examples/`, and every film's file and output byte.
- **Host:** light runs only: single test files at nice 15, and this draft's measure again, about a minute in all; the lane's one landing check carries the heavy gates for every Change of the lane.
- **Release:** filmkit 0.42.0, a `Fixed` entry, with the lane's other Changes.
- **Films:** none rebuilds for it. The ETHOS film, the full DDWG film and the essentials film keep every cue, caption byte and verdict.

Owner: the engine's maintainer.
