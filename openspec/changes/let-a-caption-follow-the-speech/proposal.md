## Why

The films' owner decided on 29 November 2026 that a caption and a picture text that say the same words are no duplicate and no fault (item D-87 of the engine maintainer's record of the owner's words, `build/evidence/owner-words.md`). A caption is the narration's transcript, the sound's own layer, which a viewer chooses by choosing a film's captioned edition; the uncaptioned edition serves a viewer who does not want captions. Picture text is the picture's own content. A caption's presence follows the speech alone.

The engine holds the opposite premise in one place. The requirement "The sync audit lists caption cues that echo labels" of `picture-gates` has the sync audit list each cue of three or more words that one legible label draws whole, and each cue whose words labels repeat at 80 % or more; `check-picture` refuses the first and records the second. So a film whose label states the sentence its narration says is refused, or its reviewers are handed a fault that is not one.

## What Changes

- **The sync audit judges labels by their spoken words alone.** Its continuity report lists unnamed speech, held pictures and, given a mark trace, seats; it lists no caption cue, and the command prints no `caption-echo` line.
- **`check-picture` gates and records what the sync audit lists.** Its sync findings are the labels out of sync, the seats and the unnamed speech, which refuse, and the held pictures, which it records; a cue whose words a legible label shows, whole or in part, is neither refused nor recorded.
- **The requirement goes** from `picture-gates`, with its reason and its migration.
- **What served only the measure goes with it:** `caption_echoes`, `label_runs`, `quotation`, `ECHO_WORDS`, `ECHO_SHARE` and `QUOTATION_MARKS` of `filmkit.picture.sync_audit`. `repeated`, which the opening-title measure also reads, moves into `filmkit.picture.text_trace`, its one remaining reader.
- **A test holds the decision end to end:** the real sync audit on a cue and labels that show its words, whole or in part, and the real gate on its report, give a passing record with no gated and no recorded finding.
- **The acceptance rule holds a withdrawn finding too:** `openspec/config.yaml` has a Change that only withdraws a refusal or a recorded finding read each consumer's current record, as this Change reads the released films' gate records.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `picture-gates`: the requirement "The sync audit lists caption cues that echo labels" is removed.

## Impact

- **Code:** `src/filmkit/picture/sync_audit.py`, `src/filmkit/picture/gates.py` and `src/filmkit/picture/text_trace.py`; the docstring of `words` in `src/filmkit/picture/label_matches.py` and one comment of `src/filmkit/picture/frame-audit.mjs`.
- **Tests:** `tests/picture/test_gates.py`, `tests/picture/test_sync_audit.py`, `tests/picture/gate_reports.py` and `tests/picture/frame-audit.test.mjs`.
- **Text:** `CHANGELOG.md` and the acceptance rule of `openspec/config.yaml`; the specification through its delta.
- **Kept as they are:** every other audit and gate, the sample film, and every film's output bytes. A film's sync report, and with it the reviewers' `measurements.json`, loses its `caption_echoes` list, and its gate record the caption-echo lines among its findings.
- **Films:** none needs a change to adopt the release. No live file of `ddwg-film`, `ethos-film` or `ddwg-essentials-film` reads the measure; comments in `ddwg-essentials-film`'s picture code that describe choices made under it, and the fused film's own caption code, are each film's to change in its own pass.
- **Release:** filmkit 0.37.1, a fix release.

Owner of the Change: the engine's maintainer. Owner of the decision it carries out: the films' owner (item D-87).
