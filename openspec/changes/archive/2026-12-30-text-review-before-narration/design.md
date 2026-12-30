## Context

See [proposal.md](proposal.md). `filmkit narrate` and the narration convergence both start
`python -m filmkit.narration.narrate --language <code>`; its `main` asks the plan before any step
that loads a model, and a dry run prints the plan alone. The reference qualification
(`filmkit.narration.qualification`) calls the narration steps directly. Review rounds already bind
each script by `repository.sha(edition.script)` as `script_sha256`.

## Goals / Non-Goals

**Goal:** a film that declares it narrates an edition only while a passing text review record
covers the edition's current script.

**Non-Goal:** the engine judges no recheck's independence; no record writer command; no change to
`filmkit check`; no change to any film's output bytes.

## Decisions

1. **The declaration is a new top-level table `[text_review]` with one field `required`**, a
   boolean defaulting to false, on `film.Film` as `TextReview`. It is opt-in: the sample film and a
   film in its first draft narrate before any review exists.
2. **The record is the film's tracked source `content/review/text-review.json`**, its place
   derived by `filmkit.places.TEXT_REVIEW`. One object: `schema_version` 1 and `editions`, an
   object keyed by the film's declared edition codes. Each entry holds exactly `script_sha256` (64
   lowercase hexadecimal digits) and `verdict` (`pass` or `fail`); an unknown key, an undeclared
   edition code or another form is refused. The film's session writes it after an independent
   recheck; the engine only reads and validates it, in `filmkit.review.text_review`.
3. **The refusal stands with the narration's other refusals before its first effect**:
   `admission.checked`, which `foreseen` asks and so both the `filmkit narrate` verb and the plan
   state before any convergence writes its record or loads a model, and
   `narration/narrate.py`'s `main` for every run that is not a dry run, including the convergence
   subprocess. When the film declares `required = true`, the edition's entry must exist, read
   `pass`, and carry the SHA-256 of `content/<code>/film-script.json` now; otherwise one line
   names the record and the edition, the verdict where it is `fail`, and both the digest the
   entry was made for and the digest now where the script changed. A dry run and the reference
   qualification, which does not go through `main`, are not refused.
4. **A refused record reads as a refusal, not a fault:** an unreadable record refuses in the same
   one-line form, naming the record and the problem.

## Risks / Trade-offs

- The record is written by the film's session, not by a command; a malformed file is found at the
  narration gate instead of at `filmkit check`.
- Reference qualification may narrate a panel of a film that declares the requirement before a
  text review exists; the gate does not reach it by design.
