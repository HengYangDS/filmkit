## Context

`review.clarity_thought_margin_db` declares a line for a single thought: the floor less the margin.
`clarity.thought_lines` (`src/filmkit/review/clarity.py:237-247`) reads it and gives no line where the film declares
no margin. Every site is cited at `v0.39.0` (`b0e9eb9`), 0.40.0's base; `one-proof-per-head`, the Change before this
one (decision 2), changes none of the sites this Change cites, and task 1.1 reads every site again at `cea89df`, the
commit beneath this Change's first. Three consumers judge thoughts:

- **Narration.** `judge` measures and marks a take with `take_clarity(path, held.floor)` (`narration/judgment.py:491`, `:466-473`),
  which marks its value against the floor (`clarity.phased`); `clarity_line` then refuses nothing where `held.line` is
  None and says `NO_THOUGHT_LINE` (`:481`). `margin` ranks takes by the value against the line, or the floor where no line is declared, not by the mark (`:575-584`).
- **The sound gate.** `check_sound` writes `clarity.voice_clarity` into its record (`soundtrack/gates.py:275`, `:284`);
  `thought_findings` returns no finding where the margin is None, read from the declaration directly (`:90-92`),
  and words its message for a margin of zero from the same read (`:115-116`); `gated` decides from the margin directly whether the gate reads the owner's hearings (`graph/bindings.py:85-90`, the
  read at `:89`). Each reads the film from its own module: the gate from `soundtrack.gates.FILM`, passed on to
  `thought_lines` (`gates.py:93`), the graph from `graph.bindings.FILM`, and `thought_lines` from `review.clarity.FILM`
  unless given `film=` (`clarity.py:237-239`); the tests patch each where its reader takes it
  (`tests/graph/test_opens.py:450-452`, `tests/soundtrack/test_sound_thoughts.py:38-40`).
- **The review.** `review/measurement.py:556` writes `clarity.voice_clarity` into the measurements every reviewer
  reads, and the printed summary carries `thoughts_below_floor` (`clarity.py:270-277`, printed at `measurement.py:603`).

`voice_clarity` passes the floor to `report`, which marks each thought against it (`clarity.py:162-185`, `:200-217`).

## Goals / Non-Goals

**Goals:** one reading of the declaration, so that every record gives a single thought a verdict exactly where the
film declares a line, and nowhere else.

**Non-Goals:** the clarity method, the floors, the verdicts of the soundtrack and the segments, and the gate's rule for
a declared line stay as they are.

## Decisions

1. **A thought's verdict follows the declared line, read once.** Rests on: the owner's decision of 27 November 2026,
   which withdrew the per-thought clarity line and kept the floor for the soundtrack and each segment; the requirement
   "A take's clarity is judged only by a line the film declares for a single thought" (narration-convergence), whose
   text already asks a take's clarity to be recorded and not judged without a margin. Chosen: `thought_lines` gives
   the line as the floor less the margin to 0.01 dB, and as the floor itself where the margin is 0, and
   `clarity.ThoughtLines.marked` is the floor a thought is marked against: the floor where that line is declared,
   else None. `report(samples, timeline, floor, thought_floor)` takes the thoughts' floor as a required argument, and
   `voice_clarity` passes `marked` there; narration's `Held` keeps the edition's `ThoughtLines` whole, and
   `take_clarity(path, lines)` measures wherever `lines.floor` is declared and marks the take against `lines.marked`;
   `thought_findings` and `bindings.gated` ask `thought_lines` whether the film holds a thought to a line, each
   passing its own module's `FILM` as `gates.py:93` already does, so that a run reads one film and a test reads the
   film it patches; `thought_findings` words a margin of zero where that line is the floor
   (`lines.line == lines.floor`), since the film then holds every thought to the floor. With a declared line every
   record stays as it is: a thought is marked against the floor, and the gate applies the line and the kept thoughts
   (`gates.py:80-136`). Compared: each consumer deriving the thoughts' floor from the line itself. That writes one
   rule in two places, the pattern by which narration's mark came apart from its line. Compared: a separate key
   naming why a thought has no verdict. The record already says "no verdict" with a null, as it does for a film
   without floors (the voice-clarity scenario "A film without floors"), and narration's record already says that a
   single thought has no line; a key would state the declaration a second time. Compared: a default for
   `thought_floor`. It would need a sentinel beside None, and `report`'s other callers are three tests
   (`tests/review/test_clarity.py:117`, `:131`, `:144`). Scope: the three consumers named in the Context. Decided by
   the engine's maintainer on 29 November 2026, and on 30 November 2026, answering the Change's independent review,
   for `marked`, the lines `Held` keeps and the line at a margin of 0.
2. **Its place in 0.40.0 and its landing check.** The engine's maintainer set 0.40.0's order on 30 November 2026:
   `one-proof-per-head`, then this Change, then `bind-a-reference-recording`, then
   `rebuild-a-release-from-a-clean-clone`; `one-proof-per-head`'s later commits land after this Change's and do not
   change its base. The reason: this is the smallest code Change of the four, its scope stands
   unchanged at the base, and the ETHOS film's December edition waits on it for its first review round; it shares only
   `graph/bindings.py` with `bind-a-reference-recording`, in another function (`gated`, where that Change edits
   `checked`). Its landing check follows the rule that the engine's maintainer set the same day for 0.40.0's Changes
   and those after them (`one-proof-per-head`, design decision 6): once `one-proof-per-head`'s last code commit
   stands beneath this Change's head, the three behaviour gates on that head in a host ticket of its own; before it,
   `mise run check` in a host ticket of its own. The reason: the release's ticket, whose whole check ticked each
   Change's landing task, leaves the chain with `one-proof-per-head`. Scope: this Change.

## Risks / Trade-offs

- [A film's review prompt that asks to judge a thought] → the prompt is the film's own. The ETHOS film's December
  edition puts its rejected pattern 4 to the owner; the fused film reads its prompt in its own lane.

## Migration Plan

None for a film: the declaration is unchanged. A film's records change at its next narration, sound gate and review.

## Open Questions

None.
