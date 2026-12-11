## Context

The proposal states the need: nothing reads the order of an alignment's items before the captions and the
sound take them by position. What the engine already holds bears on the decisions below.

- **The cache binds identity and nothing else.** `narration/alignment.py` (`_aligned`) refuses a cached entry
  that names another recording, text or aligner, and rejects one whose items are not a list of objects; it
  never reads a time. `validate_aligned_recording` (`narration/selection.py`) adds the selection's binding —
  id, `wav_sha256` and the text's SHA-256 — and stops there.
- **Two consumers read the times by position.** `captions/timing.py` (`_shown`) starts a cue on
  `times[at][0]` and ends it on `times[at + length - 1][1] + tail`; `aligned_lookup` builds `times` in the
  items' order. `soundtrack/assembly.py` validates each alignment through `validate_aligned_recording` before
  it places the take. A timeline out of order would be placed and captioned without a word.
- **The aligner emits zero-width spans.** Over 1,269 records of the three films (proposal), 3,884 items have
  `start_time == end_time`, in 88 % of records, almost all function words, nearly always lone. The reader
  accepts them today and every film builds with them.

## Goals / Non-Goals

Goals: the selection refuses an alignment whose items are not an ordered timeline, with one owner of that
refusal; every film that builds today keeps building, byte for byte.

Non-goals: repairing or re-aligning a refused recording; widening a zero-length span; binding the timeline in
the cache reader (`_aligned`), which stays a cache that binds identity only; any change to how cues are timed
or takes placed.

## Decisions

### Decision 1: An ordered timeline is four properties of its items

An alignment is ordered when, for every item in order, `start_time` and `end_time` are finite numbers (not
booleans), `end_time >= start_time`, `start_time` is not below the previous item's `start_time`, and
`start_time` is not below the previous item's `end_time`. The four are the properties the consumers rely on:
the first two make a span a span, the last two make position mean order. Each is checked on the item as read,
so the refusal names the item's index and the property it broke.

Alternatives considered: comparing each item with any earlier item (quadratic, and stricter than the consumers
need — an item nested inside an earlier one that has already ended is still placed by position). Left out.

### Decision 2: A zero-length span is accepted

A word the aligner cannot place gets `start_time == end_time`; 88 % of the films' records hold one. No
consumer reads a word's own width: a cue is bounded by its first word's start and its last word's end plus the
tail, so a zero-width word inside a line moves nothing, and a zero-width line edge still sits at the instant
the aligner placed it. Refusing it would refuse every film's narration for a defect that changes no output.

Left out: widening a zero-width span to its neighbour's edge. That would change every film's cues and is not
this Change's to make; if a film ever hears a caption held too long at such a word, the fix belongs in the
timing's own Change, measured.

### Decision 3: The refusal lives in `validate_aligned_recording`

Both consumers of an alignment's times reach it through the selection: the soundtrack assembly validates each
alignment there before placing a take, and the captions read the selected alignment. Putting the timeline
check in the same function gives every consumer the same refusal and keeps one owner of "this alignment may be
used". The cache reader (`_aligned`) stays a cache: it binds identity, and a cache miss is a re-alignment, not
a refusal.

### Decision 4: The check refuses nothing today

On the four caches the films hold (proposal), the check passes every record. The engine contract — an engine
change keeps every existing film's output bytes unless its release says otherwise — is therefore kept by
construction, not by a comparison: no film rebuilds differently because no film is refused.

## Evidence

The measurement that this design rests on, rerun from the engine's checkout on 12 December 2026:

```bash
python3 - <<'EOF'
import json, glob, collections
paths = []
for repo in ("ddwg-film", "ethos-film", "ddwg-essentials-film"):
    paths += glob.glob(f"/Users/yheng/projects/{repo}/build/evidence/alignment-records*/*/*.json")
stats = collections.Counter()
zero = collections.Counter()
texts = collections.Counter()
for p in paths:
    items = json.load(open(p))["items"]
    prev = None
    for it in items:
        s, e = it["start_time"], it["end_time"]
        stats["items"] += 1
        if e < s: stats["negative"] += 1
        if e == s:
            stats["zero"] += 1; zero[p] += 1; texts[it["text"]] += 1
        if prev is not None:
            if s < prev[0]: stats["start_back"] += 1
            if s < prev[1]: stats["overlap"] += 1
        prev = (s, e)
print(len(paths), dict(stats), len(zero), texts.most_common(5))
EOF
```

It printed `1269 {'items': 273961, 'zero': 3884} 1116 [('a', 1164), ('to', 618), ('the', 595), ('一', 280), ('的', 256)]`:
no `negative`, `start_back` or `overlap` key was ever incremented.

## Risks / Trade-offs

- **A stricter check refuses an aligner the films have not met yet.** The four properties are what the
  consumers read; an aligner that emits a span before the previous one ends would make today's cues wrong
  silently. The risk is taken deliberately, and the refusal names the item so a film can see it.
- **A cache with an unreadable item passes as it does today.** The cache reader's `repository.read_entry`
  and its item-object test run before this check; an item that is not an object is already a miss.
