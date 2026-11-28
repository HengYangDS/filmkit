## Why

The builds and audits of 0.34.0 to 0.36.0 left nine faults whose owner is the engine, each a few lines; the engine's maintainer's triage of 28 November 2026 puts them in one Change for 0.37.0. A viewer sees two: an English caption that opens a single quotation with ’, and a caption or label up to 0.45 s before its voice after an inserted pause. Two cost tickets: a hearing record that an audition's binding leaves stale, and a host tool that a heavy build finds missing only at the node that starts it. Two leave the reader of a run without the reason: the source check's pass line says nothing was found when a question could not judge, and the mass audit's ground refusal reaches only standard error. Three misstate the engine: the withdrawn table lacks a renamed key and a withdrawn form, the layout page omits four derived places and the languages, and six texts state a fixed pair of languages or withdrawn keys.

## What Changes

- **`filmkit check` names what it did not judge.** Its passing line names each edition's picture that does not load, each scene that threw and each comparison not made, with the reason; a pass with no such gap keeps its line. A question that cannot judge still refuses nothing.
- **The mass audit writes its refusal into its report.** A stage it refuses to weigh (a frame without its ground, a record without a duration) is reported as `{"refused": reason}` with exit 1, and the picture gate refuses, naming that reason beside the report, where the stage failed it before.
- **An opening single quotation mark is set as ‘.** The display copy sets a straight single quote as ‘ where it begins the text or follows a space or an opening bracket or mark and a word, a symbol, a dash, an opening mark or an ellipsis follows it, or follows a dash and a letter, a digit or an opening mark follows it, and its close comes before another opening, as it sets a double one by the same marks; and as ’ elsewhere: an apostrophe, and a leading elision such as 'tis where no close comes before the next opening, while 'tis the students' is set as a quotation. The marks the rule reads are classes of the engine's data file of marks, so a quotation in a full-width bracket, as in （"你好"）, opens too.
- **Binding an audition names the hearings it makes stale.** `audition apply`, in a dry run too, names each `narration.heard` record of a thought it gives another take, in the selection's own words, before any narration's ticket.
- **A word moves with its voice after an inserted pause.** Where the assembly inserts quiet into a pause, a word whose aligned start lies in that pause's quiet before the insertion moves with it; a word's end there stays with the voice before.
- **`check-sound` holds each sentence's voice to its first word.** It refuses a sentence whose voice begins more than 0.15 s after its first word's aligned start, or is not heard by the later of that word's end and that bound, reading only each sentence's window of the soundtrack, and records the sentences it counted.
- **Heavy work's host tools are found before any ticket.** `filmkit plan`, and `filmkit build` before any node, find each program that the heavy work that will run starts; each one missing is named in one line with its Homebrew install, and the build then runs nothing and exits 2, so a build of all names it outside any ticket.
- **The withdrawn table holds the renamed key and the withdrawn form.** `documents_folder` (renamed `delivery_folder`) and `[picture.wrapping] lead_words` as a list become rows of `filmkit.withdrawn`, refused by the loader beside every other withdrawn key.
- **The engine's texts state an edition in each declared language.** The layout page lists every place the engine derives and the languages it holds; `AGENTS.md`, the package description, two docstrings and two specifications' Purposes state no fixed pair and no withdrawn key.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `film-engine`: the source check's passing line names what was not judged; the one table of withdrawn keys holds renamed keys and withdrawn forms.
- `run-records`: the plan and the build find the host programs of the heavy work that will run before any ticket.
- `picture-gates`: the mass audit's refusal of a stage is written into its report, and the picture gate refuses on it.
- `caption-text`: an opening single quotation mark is set as ‘.
- `narration-retakes`: binding an audition names the hearing records it makes stale.
- `narration-endings`: a word whose aligned start lies in a pause's quiet moves with the quiet inserted there.
- `sound-gates`: a sentence's voice begins within 0.15 s of its first word.

## Impact

- **Source:** `src/filmkit/check.py`, `graph/cli.py`, `graph/build.py`, `picture/mass-audit.mjs`, `picture/gates.py`, `captions/timing.py`, `narration/hearings.py`, `narration/audition.py`, `soundtrack/quiet.py`, `soundtrack/pauses.py`, `soundtrack/gates.py`, `withdrawn.py`, `declared_sources.py`, `film.py` and `concepts.py`, with the tests of each.
- **Text:** `docs/film-layout.md`, `AGENTS.md`, `pyproject.toml`'s description, the Purposes of `review-rounds` and `spoken-readings`, and `CHANGELOG.md`.
- **Films' bytes:** a caption that opens a single quotation, or a double one in a full-width bracket; a word's start, and the caption, anchor and label on it, after an inserted pause; every edition's sound-gate record, `sound-gates.json`, which gains `sentence_onsets`. The design gives the sample film's before and after.
- **Films' gates:** `check-sound` may refuse a soundtrack it passed, where a sentence's voice begins late for another cause than the inserted pause; a stage the mass audit refuses ends `check-picture` refused, exit 1, where it failed it, exit 2.
- **Release:** a minor release, 0.37.0, after `bind-the-part-each-node-reads` and `run-the-suite-in-two-workers`.
