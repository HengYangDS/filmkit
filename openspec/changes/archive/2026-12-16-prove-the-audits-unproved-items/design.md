## Context

`close-the-guards` fixed what the audit of 15 December could prove without a real film. Its design listed five
facts it left unproven, each a place where a check can report a verdict it did not earn. This change takes them one
at a time, smallest first, and proves each in the engine's own tests.

## Goals / Non-Goals

**Goals:** every one of the five either refuses the case it cannot judge or reports only what it observed.

**Non-Goals:** a new gate, a new record field the films read, or a change to any rendered byte.

## Decisions

### The band that leaves no row

`excluded_rows` is the one place that decides which rows the comparison ignores. When the caption band, widened by
its margin, reaches the top or bottom of the picture, the rows outside it hold no sample. `frame_measures`
currently answers `mse = 0.0` and `psnr = None` for such a frame, and `differs` treats both as equal.

Decision: `compare_pictures` refuses in one line naming the band and the picture's height when the rows leave none
outside it. The check sits where the rows are read for this comparison, because only there are both the band and
the picture's height known.

Why not in `excluded_rows`: `derivation.py` calls it for a band it narrows further through `band_audit` and
`ground_rows`, which already refuse a band that leaves nothing; a second refusal there would judge its callers'
use of the answer. Why not a zero-sample mark on each frame's measures: the frame would be reported as "differing
beyond its captions", which is untrue — nothing was compared.

### The count the frame audit states

`frameReport` computes `frames_checked` from the range. The loop already knows which frames it rendered and which
threw.

Decision: the loop counts the frames it rendered and passes the count to `frameReport`, which no longer takes
the range. A frame whose render threw is not counted, because the audit did not check it; a `--at` probe prints
its texts and strokes and no report, so it states no count either way.

### A recognition outside the selection

`recognition()` guards the wav digest and the recording against the selection, but looks the id up first with
`selected[record["id"]]`. A selection rewritten after the ASR was measured raises `KeyError`.

Decision: the lookup becomes a guarded one that raises `ReviewError` in the same form as its neighbours, naming
the id and the command that writes the ASR evidence again.

### A tree with no birth time

`placed_before` compares each file's `st_birthtime` with the first source change. On a filesystem that records
none, `os.lstat` has no such field and the check raises `AttributeError`.

Decision: the check asks each file it compares for its birth time; a file that records none is refused in one
line naming it, rather than the check answering on a time it could not read.

### A member path the filter cannot express

rsync 3.5.2 (measured on this host) matches a filter rule written `+ /name with space` against a file of that
name, inner spaces and a trailing space included; the escaped `\ ` form matches nothing. What no filter file can
express is a name holding a newline or carriage return, since those end a rule.

Decision: `rules()` refuses such a path, naming it, before any rsync runs. A test pins that a name with an inner
space and one with a trailing space round-trip through `rsync --filter=merge` — the version the delivery requires,
read through `rsync_version()` as the code already does.

## Risks / Trade-offs

- `frames_checked` in a new gate record falls where a stretch's frames failed to render. That is the intended
  change: the old number was the range's size. No film reads an old record's count as a floor.
- A comparison that now refuses needs the band narrowed. No film's caption band reaches the frame's edge; the
  sample film passes unchanged.

## Migration Plan

None: no stored format changes.

## Open Questions

None.
