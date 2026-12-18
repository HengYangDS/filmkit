## Context

`filmkit release` writes the release record (`content/release.json`) from the reviewed,
delivered build and stages its assets; `filmkit publish` later composes the release page's notes
from the tagged `CHANGELOG.md` section headed `## [<version>] - `. Between the two, a film's
changelog section was written by the kit's `edition/release-docs.py`, which moved `[Unreleased]`
into a dated section, moved the link references and filled `{{zh score}}`, `{{en score}}`,
`{{lowest dimension}}`, `{{zh notes}}` and `{{en notes}}` from the round's reviews, and checked
by `edition/section-figures.py`, which held a few hand-written figures of two films' sections to
the records. The owner decided on 19 December 2026 that the engine fills the documents (D-250):
the film writes the version's text under `[Unreleased]` with its figures as fields.

Both films follow Keep a Changelog: `## [Unreleased]` first, then `## [x.y.z] - YYYY-MM-DD`
sections that start with `### `, and link references at the end, `[Unreleased]:
<base>/compare/v<x>...HEAD` among them. `ethos-film` links each version as a compare from the
one before; `ddwg-film` links each as its tag page and lacks the link of 2.0.0, so its headings
show `[2.0.0]` unlinked and its `[Unreleased]` link compares from 1.3.1.

The release record may be written again for the version it already records, after a review was
recorded again or an edition rebuilt; the tests hold that a second run on the same build changes
no byte.

## Goals / Non-Goals

### Goals

- A release's changelog section is written by `filmkit release` from the film's own text, its
  figures filled from records, so that no figure in it is copied by hand.
- The command refuses a changelog it cannot fill before any file is written, in one line.
- A second run on the same build changes no byte, and a run whose records changed cannot leave a
  section that states the old figures.

### Non-Goals

- The film's README. Its sentences are the film's, and the engine checks none of them (Decision 8).
- Released sections. The command writes only the new version's section and the two link lines.
- Figures other than the review's and the version. A figure joins as a field when a section needs
  it (Decision 4).

## Decisions

1. **The changelog's form has one reader.** A new module, `filmkit.delivery.changelog`, reads a
   changelog's sections and link references and writes a version's section. `filmkit publish`
   reads the tagged section through it, so the two commands hold one form. The module is text in,
   text out; `filmkit.delivery.release` asks it and gives it the facts.
2. **Fields are written in double braces.** A field is `{{name}}`. The review prompt's
   `str.format` fields (`{outputs}`) cannot be used: `ethos-film`'s changelog names `{outputs}` in
   its prose (line 75), which a single-brace field would read as a field, and every literal brace
   of a changelog would have to be doubled. A name the engine does not fill is refused, with the
   names it fills. The kit's placeholders had the same form.
3. **The fields.** `{{version}}` is the film's version. For each declared edition,
   `{{<code> score}}` is the overall score its recorded review states, as the record states it,
   and `{{<code> notes}}` is the number of its findings of severity `note` with the language's
   English name, as `3 Chinese notes` or `1 English note`. `{{lowest dimension}}` is the lowest
   dimension score of every edition's review. These are the figures the last sections state
   (`Review round 21 scored the Chinese edition 99.5 … every one of the twelve dimensions at 96 or
more … Its 3 Chinese notes and 6 English notes`). The notes count findings of severity `note`
   alone, the least of the three severities both films' prompts define (material / minor / note):
   the 1.0.1 English review of `ethos-film` held 10 notes and 1 minor, which a count of every
   finding would have called 11 notes.
4. **A field reads only a fact the release record binds.** The version is the record's, and each
   review record is a release asset stated by its SHA-256. A record written again equal to the one
   that stands therefore means every field would fill as before. A new field joins in
   `release.fields` under the same rule; a figure from a record the release does not bind would
   break it.
5. **When the section is written.** The section is computed, and refused, with the record's other
   checks, before any file is written. It is written after the manifest, so a run stopped before
   the manifest leaves `[Unreleased]` with its text, and the next run fills it. With
   `[Unreleased]` empty and the section of this version standing, the run leaves the changelog as
   it is when its record equals the standing manifest byte for byte, or when the reviews that
   manifest binds, read from the release folder and held to its SHA-256s, give every field the
   value the records give now: a review recorded again with the same scores and notes keeps the
   section. Otherwise it refuses, naming each field with its value then and now, or saying that
   the folder no longer holds those reviews, and how to fill the section again: move its text back
   under `[Unreleased]` with its fields and remove its heading, or, once the version is tagged,
   give the film its next version. The fields cannot be read back from a filled section. Keeping the text with
   its fields elsewhere was weighed and not taken: in the changelog as a comment it doubles the
   prose in the file the owner reads; under `build/` it is state a fresh checkout lacks and that a
   hand correction of the section would be overwritten from. A section of this version beside text
   under `[Unreleased]` is refused, since writing over it could lose its text, as is a version below
   the latest section's.
6. **The date is the run's.** The heading's date is the host's local date when the command runs.
   The scripts' declared `release.date` is the films' creation date, which a release that rebuilds
   earlier films keeps: `ethos-film` 2.1.1 is dated 18 December 2026 while its films keep 2.1.0's
   date.
7. **The links follow Keep a Changelog.** The `[Unreleased]` line keeps its base and compares from
   the new tag, `<base>/compare/v<version>...HEAD`. The version's line, written after it, compares
   from the latest dated section's version, `<base>/compare/v<previous>...v<version>`, or is the
   tag page, `<base>/releases/tag/v<version>`, for a film's first section; a line of this version
   that stands is replaced. Each edit is made on its line, so no other byte of the file changes.
   `ddwg-film`'s missing 2.0.0 link is the film's to add (its source-fault record names it).
8. **The README stays the film's.** The option the owner approved on 19 December 2026 also
   refused a README that does not name this version. Two facts read afterwards bore on it:
   `ethos-film`'s README names no current version by design (「The current films are those of
   the latest release that publishes films」), and a release that rebuilds earlier films, as
   2.1.1, keeps the earlier version's films current. Put to him with them, the owner chose to drop
   the rule (D-252, 「1 不加（建议）」). The film's version has one owner, `VERSION`; a README
   that states it again is the film's to change.
9. **Tools surveyed.** `tool-survey` found no installed skill, CLI or tool that writes a Keep a
   Changelog section. `python-kacl` 0.7.7 (`kacl-cli release`) moves `[Unreleased]` and, with
   `--auto-link`, writes compare links, but parses and writes the whole file again, which would
   touch released sections, fills no field in the text, and would add a dependency and its tag and
   commit steps beside ETHOS's. `towncrier` builds sections from fragment files, and `git-cliff`
   from commits; the films write their sections as prose. The module's few dozen lines are
   smaller than any of them.

## Scope

The CHANGELOG step of `filmkit release` and the shared reader in `filmkit publish`. The kit's
`edition/release-docs.py` and `edition/section-figures.py` leave the kit when this lands; the
kit's reviewer-name and document-version steps are already covered (the prompts' own text and
`filmkit check`'s `documents`).

## Risks / Trade-offs

- A run whose figures changed after the section was written stops until its text is moved back.
  This is the price of never leaving a stale figure; such a run usually follows a rebuild whose
  section text changes too. A run that finds the release folder without the reviews the standing
  manifest binds, as after an interrupted staging, stops the same way, since it cannot tell.
- The engine names one severity of the films' prompts, `note`. A film whose prompt names its
  notes otherwise gets `0 … notes`; the field is the place to change that.
