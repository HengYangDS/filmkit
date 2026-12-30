## Context

Decision 10 of `decide-before-heavy-work` asks for one study that names each of four threshold
values, the record it came from and its date, and what it does not cover. Its form was to follow
what ETHOS provides for research documents. ETHOS 0.2.0-beta.16 (2026-12-17) declares the role
homes of a documentation set, `research` among them, and filmkit's pages already carry the same
front matter (`subject`, `role`, `state`, `relations`).

## Goals / Non-Goals

**Goals:**

- One page a film's maintainer and the engine's maintainer can cite for each of the four lines.
- Each statement names its record, its date, and what the line does not cover.

**Non-Goals:**

- No change to a threshold, a gate or any engine behaviour.
- No spec requirement: a study informs; the specs own behaviour.

## Decisions

1. **The page lives at `docs/research/threshold-sources.md`.** `role: research`, `state: canonical`,
   `subject: filmkit:threshold-sources`, its `projects` relations the specs that own the four
   lines (`picture-motion`, `picture-detail`, `sound-gates`, `caption-text`); `docs/README.md`
   adds a row routing to it.
2. **Each value has one section with the same four fields:** where the engine reads it today and
   the films' declarations; the source review record with film, round, note and date; where it
   entered filmkit (Change, commit, date); what it does not cover.
3. **Sources are named by film, round, note and date.** The films' review records are untracked
   local evidence under `build/evidence/`, so the page cites them by name rather than by path.
   The essentials film's records are not on the host and are cited through filmkit's calibration
   note of 14 November 2026; the page says so under what it does not cover.
4. **The draft `decide-before-heavy-work` is not edited.** The study is the admission; the
   earlier slices did not write their `Admitted` lines into its design either.

## Risks / Trade-offs

- A review record named here is untracked local evidence and may not exist on another host. → The
  citation names the film, round, note and date, and a film's archive can be read beside it.
- The one em-sourced review note behind the 1.5 em floor is named by its Change record, not by
  its own round, since the essentials film's records are not on this host. → Stated on the page.
