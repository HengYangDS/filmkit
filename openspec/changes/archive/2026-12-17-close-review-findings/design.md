## Context

The review of 17 December 2026 (evidence, not authority:
`build/evidence/retrospectives/2026-12-17-project.md` in the films session) confirmed five
Must-fix findings in the engine by reading the lines they name. The engine runs as one command
per process on one host, and more than one of its commands may run at once: a build and a
narration, two builds, or two supplies of one film.

The sixth defect closed here came from the 15 December audit's unproved list: the audit could
not tell whether `media.frame_psnr` returning no value reached a passing verdict. It does —
`reproduction.measured([])` reports a measured picture with no minimum and no frame below its
floor.

## Goals / Non-Goals

- A failure the engine promises as one line, or as a failed layer of the comparison, ends that
  way whatever the media tool did: a non-zero exit, a deadline, or output the read cannot parse.
- A shared step takes its holder before it writes, and a refused step leaves what stood.
- A target names every node it names in the table, and a passage's clauses hold every character.
- No delivered film's bytes change.

**Non-Goals:** no new command, option or configuration value; the 17 December review's
Should-fix and Nice-to-have findings are not taken here; `repository.hold`'s own retaking of a
stale holder is not changed.

## Decisions

### 1. The media module is the one place a tool's failure becomes a refusal

`media.py` reads through FFmpeg and FFprobe; its callers catch `MediaError` — `verify` prints
`<edition>: <reason>`, the release comparison records a failed layer, and the narration's fit
answers it as the edition's refusal beside its other unreadable inputs (`UNREADABLE`). Today
`probe`, `video_cadence`, `decoded_audio_frames`, `decoded_audio`, `frame_psnr`,
`decoded_recording` and `loudness` call `repository.run` (which raises `CalledProcessError` or
`TimeoutExpired`) and `json.loads` unguarded, and `decoded_video_frames` calls `subprocess.run`
with `timeout`.

One private helper in `media.py` runs a tool's command and turns `CalledProcessError` and
`TimeoutExpired` into `MediaError`, naming the tool's last line or the deadline; one helper
parses the JSON FFprobe prints and turns a decode error into `MediaError`. `decoded_video_frames`
catches `TimeoutExpired` from its own `subprocess.run`. The callers keep their own error types
and answer `MediaError` where they already answer their own failures; they catch
`CalledProcessError` and `TimeoutExpired` nowhere else.

Alternative: wrap each caller (`verification.py`, `reproduction.py`, `equivalence.py`) with its
own `except`. Rejected: the same conversion would be written at three boundaries and missed at
the next caller; the module's own docstring already promises that a file which does not meet a
check raises `MediaError`.

### 2. A PSNR pass that printed no frame measured nothing

`frame_psnr` returns the `psnr_avg` values FFmpeg prints. A pass that exits 0 without printing
any returns `[]`; `reproduction.measured([])` then reports `measured: True`, no minimum and no
frame below the floor, and the picture layer passes. `frame_psnr` refuses a pass with no value
with `MediaError`, the refusal Decision 1 already carries to the comparison and to
`equivalence.every_frame_psnr`, which catches `MediaError` and records the PSNR as unmeasured
with the reason. `CalledProcessError` and `TimeoutExpired` are turned into `MediaError` in
`media` and not caught again by its callers.

`reproduction.film` reads `media.container(rebuilt)` after its decode guard and does not catch a
probe's failure. The container read moves inside the guard with its own layer name `container`,
so a probe that fails there is reported as the container layer, and `MediaError` and `OSError`
are the errors caught there.

Alternative: in `reproduction.measured`, treat an empty list as unmeasured. Rejected: the
comparison would still count zero frames against the published film's count and could not tell
an unmeasured pass from a one-frame film; the empty result has no owner but the pass.

### 3. A group target names a film-wide member by its own name

`plan.named` expands each member through `node.codes(table.codes)`; a film-wide node returns no
codes, and a target with a code builds `entry:zh`, which no edge holds. A member whose `per` is
`FILM` is added by its own name, with no code, for an edition's target and for `all` alike. A
target whose code is not an edition's names no member: `package:zz` and `entry:zh` expand to no
node, and `plan.plan` refuses them in one line as it refuses an unknown group.

Alternative: add `entry` to the table's edges by edition. Rejected: the node runs once for the
film and its record stands at `records/film/entry.json`; a per-edition key would give it several
records of one run.

### 4. The assembly writes the soundtrack where it is checked

`_reach_program_level` writes the unleveled audio to the edition's soundtrack, measures it, then
applies the gain and refuses a clipping peak — leaving the bad bytes at the final path. The
unleveled audio goes to a sibling work file (`repository.partial_beside`), is measured there,
the leveled audio is written to the same work file, and only after the clipping check passes does
the work file replace the edition's soundtrack. A refusal before that point unlinks the work
file and leaves the soundtrack that stood.

Alternative: keep the two writes and restore the old bytes on failure. Rejected: a copy kept
for the case of failure is a second copy of a multi-megabyte file and still leaves the final
path wrong if the process is killed; replacing once is the write the rest of the engine uses.

### 5. The supply holds the source cache

`supply_source` creates a `.fetch-*` work folder in the source cache and, when it ends, removes
every entry of the cache but this commit's folder and receipt — another process's work folder
included — with no holder. The function takes `repository.hold(cache / "supply")` for its body
and unlinks the holder when it ends; a holder another live process holds becomes a `SupplyError`
in one line, as the rest of the supply's refusals are. The cleanup removes only the entries an
earlier supply placed: the committed folder and receipt alone, leaving dot-prefixed names (the
holder and a fetch's work folder) as they are. `repository.started` returns nothing where `ps`
cannot be run, so a holder written without `ps` names the process alone. `hold` takes a holder
another process names as live whenever the start time cannot be told at all (`started` returns
nothing for this process too), so two supplies on a host without `ps` cannot each unlink the
other's holder; a holder this process names stands.

Alternative: make the cleanup skip `.fetch-*` and leave the holder out. Rejected: two supplies
would still replace the same commit's folder and unlink the same receipt at once. The holder
and the skip together are the rule the build and narration already follow.

### 6. A run of marks is one clause

`full_width_punctuation._CLAUSE` is `[^marks]+[marks]?[closers]*`: a mark needs a non-mark
before it, so `？！` loses the `！` and `！` at the start is dropped. The pattern becomes
`[^marks]*(?:[marks][closers]*)+|[^marks]+`, as `english_grammar`'s clause pattern covers a
run of sentence ends, so every character belongs to exactly one clause and a run of marks stays
in the clause it closes. The lines hold the passage's exact text again.

Alternative: check the join and retry with the whole text. Rejected: a retry cannot tell which
mark the author wrote; the pattern is the cause.

## Risks / Trade-offs

- A media tool's failure is now reported as the edition's refusal or as a failed layer possibly
  where a traceback once showed its exit status. The stderr is kept in the message (its last
  line), which is what the comparison already recorded for a decode error.
- `supply_source` now refuses while another live supply holds the cache. Two supplies of one
  film used to race; one of them now exits 1 naming the holder's process, and a holder whose
  process ended does not refuse the next run.
- A passage that starts with a full-width mark, or holds marks no text precedes, now reaches
  the exact-text check with its mark kept; a passage the old pattern silently shortened and
  passed now fails its author's text check, which is the refusal it should have had.

## Migration Plan

None for films: no declaration changes, no delivered byte changes. A source cache gains a
holder file while a supply runs; a source cache with an old `.fetch-*` folder from a killed
fetch keeps it until removed by hand, since the cleanup no longer removes dot-prefixed entries.

## Out of scope

The review's Should-fix and Nice-to-have findings (nineteen and ten; a later Change); the
`repository.hold` retaking race the ponytail audit noted; the 15 December audit's four unproved
items that reading the code closed with no code change (the empty-frame MSE behind the band
guard, `frames_checked` as a real counter with gated errors, the review measurement behind
`graph_verify.check`, the clean-clone birth-time refusal and the rsync filter with a space).
