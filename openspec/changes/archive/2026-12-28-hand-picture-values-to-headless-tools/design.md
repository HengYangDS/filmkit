## Context

See [proposal.md](proposal.md). `film_data` (the staged page) and `derived_timeline` (the checks
before narration, the tests) hand `film.picture`; the assembled `timeline.json` does not hold it.
The headless tools read that file through `readTimeline` (`headless-composition.mjs`) and open
the composition on it as `window.FILM`. Under 0.55.0 a film's picture code calls `word(id)` and
reads `film.picture.caption_size`, so every tool that opens the composition from the assembled
timeline throws before drawing.

## Goals / Non-Goals

**Goals:**

- The four tools that open the composition from the assembled timeline receive the edition's
  `film.picture` and draw the film as its staged page does.
- A caption proof or picture gate record is stale when `content/<code>/picture.json` changes.

**Non-Goals:**

- A change to the film format, the assembled timeline, the staged page or any drawn picture.
- Adopting the fix in the films; each film does so in its own Change.

## Decisions

1. **The Python side writes the edition's picture values and names the file to the tool.** A tool
   receives a timeline path only; `filmkit.picture.values.written(edition, folder)` writes
   `picture_values(edition)` into the tool's work folder as JSON, and the caller adds
   `FILMKIT_PICTURE=<file>` to the tool's environment, as `FILMKIT_TEXT_METRICS` names the
   metrics table. `readTimeline` sets `picture` from that file when the timeline holds none. The
   tools run in the repository root and know no edition declaration's language values; the
   Python owner of the edition computes them once.
2. **Where it is passed.** `equivalence.composition_report` (for `caption-equivalence`) and
   `gates.audited` (for `frame-audit`, its lead-in run, `motion-audit` and `detail-audit`).
   `anchor-reads` already receives the derived timeline, which holds `picture`.
3. **The edition's picture file is bound.** `equivalence.bound_inputs` and
   `gates.bound_inputs` gain `picture_values_sha256` from `edition.places.picture`, rooted at the
   film root as the graph's node places bind it. `preview.JUDGED` names the same binding, so a
   preview's judgement reports an edit of the file the audits read. The language's `[picture]`
   values (`illustrative`, `chapter_size`) are engine code, bound already by `engine_version`.
4. **The owning capability specs change with the code.** `caption-equivalence` and `picture-gates`
   each carry a MODIFIED requirement naming the edition's picture values file among the caption
   proof's and the gate record's bindings; `film-engine` states the tools' reading of it.

## Risks / Trade-offs

- [Records written by an older engine lack the new binding] → they are stale under the new
  engine version and rebuilt as usual; the record's shape changes only by that digest.
- [A tool run by hand without `FILMKIT_PICTURE` on a 0.55.0 film] → it fails as before with the
  film's own `film.picture` error; the engine's own runs always name the file.
