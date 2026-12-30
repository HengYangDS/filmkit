## Why

Decision 6 of the draft `decide-before-heavy-work`: the DDWG film's staged audits refused both
editions at once ("Missing spoken cue") after narration and a runtime fit, because scene modules
still named words the narration no longer said. The film's own picture tests paint every scene
from the script and catch a missing cue; they do not catch a label that still shows the old
wording. The script editor holds the old and the new text of every segment it rewrites, so it
can list the picture modules' quoted phrases that an edit leaves behind, for the author, before
any narration or render.

## What Changes

- `filmkit edit` (a dry run too) adds `picture_words` to the report entry of each segment whose
  text it changed: each quoted phrase of the film's picture modules whose units the segment's
  old text said in sequence and the new text no longer says, with its module, line and phrase.
- The report refuses nothing and changes no byte; the film's tests remain the proof.

Out of scope: a gate on picture words, `content/<code>/picture.json` values, and any change to
`filmkit check`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

`script-edits`: an edit reports the picture words it leaves behind.

## Impact

`src/filmkit/narration/script_edits.py`, `openspec/specs/script-edits/spec.md` (through this
Change's delta), `CHANGELOG.md` and a new test file; no source a film declares changes.
