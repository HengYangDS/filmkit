## Context

`filmkit review prepare --round <n> [--previous <dir> --dispositions <file>] [--changes <file>]`
writes the round's directory (`filmkit.review.round.prepare`). What only reads comes first: it
calls `filmkit.review.prompts.read_round`, which reads the changes note as text (`changes_text`)
and the fields the prompts name, before anything is derived or written. The note's text is passed
to each reviewer prompt as `{changes}`.

The kit's `edition/cited-evidence.py` checks a changes note against a film checkout: every
backticked `build/evidence/...` path the note names (and a backticked bare file name that follows
one in the same folder) must exist, and where a cited file's first line binds
`picture/film.js <prefix>` or `build/artifacts/film/<code>/timeline.json <prefix>` to a SHA-256
prefix, the prefix must be the current file's. Round 21 of the `ethos-film` (16 November 2026)
cited two scans of the second build's composition for the third build's picture.

Surveyed before building (`tool-survey`): nothing in the installed Skills, plugins or CLIs checks
a review note's citations; `filmkit review prepare` owns the round's inputs, and the kit script is
the only implementation to port.

## Goals / Non-Goals

**Goals:**

- A changes note that cites evidence missing from the film, or bound to another composition or
  timeline than the current one, is refused by `filmkit review prepare` in one line before the
  round's directory is written.

**Non-Goals:**

- Rewriting the note, or checking evidence the note does not cite in backticks.
- A separate command: the check is part of the round's preparation.
- Past notes, and the films' adoption of the check.

## Decisions

1. **A module of the review, `filmkit.review.citations`, called where the note is read.**
   `prompts.read_round` reads the note through `changes_text` and then asks
   `citations.refuse(text)`, so the refusal is a `ReviewError` that `prepare` reports in one line,
   it comes before any file is written, and a second preparation from the round's own copy of the
   note is checked the same way. The module's interface is one function, `refuse(note)`.
2. **A citation is a backticked path below `build/evidence/`, and a backticked bare file name in
   the folder of the last cited path.** The note is Markdown; backticks mark the file names it
   cites (`build/evidence/picture/ink-scan-zh.txt`, `ink-scan-en.txt`). A bare name is a citation
   only when it names a file or folder that exists in that folder, so other backticked names
   (`changes.md`, `dispositions.json`) are not. Every citation counts once.
3. **A cited folder passes; a cited file must exist.** Notes cite round directories
   (`build/evidence/reviews/round-41/`) as context; a folder is not a record bound to a subject.
4. **The bound subjects are the engine's own places.** The composition (`COMPOSITION_SCRIPT`,
   `picture/film.js`) and each declared edition's timeline (`Edition(code).timeline`, below
   `build/artifacts/film/`). A cited file's first line binds a subject only when it starts with
   `subject:` and names a subject followed by eight or more hexadecimal digits; any other record
   is unbound and passes. A bound subject that is not a file of the film is refused as missing.
5. **The film's current file is the reference.** The prefix the note writes is compared with the
   first digits of the film's current file's SHA-256 (`repository.sha`), and the refusal shows the
   first eight digits of both.
6. **Every problem is named in one refusal.** A note with several bad citations gets one
   `ReviewError` that lists them, separated by semicolons.

## Risks / Trade-offs

- A film may cite, to describe history, a scan bound to an earlier build; the refusal asks it to
  cite the round's directory or a record bound to the current build. A film's next round writes
  its note against the build it reviews, so the check finds its citations current.
