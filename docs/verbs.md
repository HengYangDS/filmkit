---
subject: filmkit:verbs
role: reference
state: active
relations:
  projects: ../openspec/specs/film-engine/spec.md
---

# The verbs

Run in a film's folder. A refusal is one line on standard error, and the command exits 1. A command that cannot finish exits 2: a tool the host lacks is named in one line, any other fault shows its traceback.

| Verb                                                             | What it does                                                                                                                                                                           |
| ---------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `filmkit supply [--source-only]`                                 | Places the pinned source, then installs the pinned browser build, dictionary and speech models and the whole font of each declared font subset; with `--source-only`, the source alone |
| `filmkit check [--read-only]`                                    | Asks every question of the film's sources at once, the pinned source as supplied among them; with `--read-only` it writes no file                                                      |
| `filmkit edit --edits FILE [--dry-run]`                          | Applies an edits file's exact edits to the editions' sources                                                                                                                           |
| `filmkit edit --sheets FILE [--dry-run]`                         | Applies the edits that the rows of the sheets put to the owner derive, the sheets that the film's table of sheets names                                                                |
| `filmkit edit --successors [--dry-run]`                          | Writes in the film's sources the new name of each renamed key or value that the loader refuses, on a film that does not load for them                                                  |
| `filmkit subset [--dry-run]`                                     | Cuts each declared font subset from its supplied whole font to the characters the film draws, and writes each whose bytes change                                                       |
| `filmkit narrate [--edition CODE\|all] [--rounds N] [--takes N]` | Narrates each edition until every thought holds an accepted take; refused while the plan calls the narration not ready                                                                 |
| `filmkit plan [TARGET...] [--json]`                              | Prints each node's state, reasons, host class, last seconds and readiness; writes nothing                                                                                              |
| `filmkit build [TARGET...]`                                      | Makes the targets fresh from the run records, `all` where none is named                                                                                                                |
| `filmkit preview CODE [--chapter N\|--span S-E] [--audit-only]`  | Stages a stretch at 1080p, judges it as `check-picture` does and draws it with its sound; refused while the plan holds what it reads                                                   |
| `filmkit verify [--technical-only] [--release]`                  | Hashes every recorded file and judges every node; then checks the delivered films, or compares the build with the release; writes nothing                                              |
| `filmkit review prepare\|record\|set-aside`                      | Prepares a review round, records its reviews, or sets a reviewed build's packages aside                                                                                                |
| `filmkit deliver [--to DIR] [--dry-run]`                         | Fills the film's delivery folder once the records, the films and the reviews verify                                                                                                    |
| `filmkit release [--replace] [--dry-run]`                        | Records the release of the delivered build from the sources `[release] sources` declares, and stages its assets                                                                        |

## The edits file and the table of sheets

An edits file, JSON, maps each kind of edit to the editions' lists of edits. A thought is `<segment>.<index>`, counted from 1 as before the edits; the kinds of thoughts apply first, then the re-breaks of caption lines and the texts outside the narration; and nothing is written unless every edit of every edition applies.

| Kind       | An edit                                | What it does                                                                                                                                                                                                            |
| ---------- | -------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `replace`  | `[thought, old, new]`                  | Replaces a phrase that stands exactly once in the thought                                                                                                                                                               |
| `split`    | `[thought, seam]`                      | Cuts the thought after a seam that stands exactly once inside it                                                                                                                                                        |
| `rewrite`  | `[segment, [thoughts]]`                | Replaces the segment's thoughts whole and moves each anchor whose words they still say                                                                                                                                  |
| `anchor`   | `[thought, [first, after], id, words]` | Marks an anchor on the thought's units `first` to `after`, which say `words`                                                                                                                                            |
| `unanchor` | `[segment, id]`                        | Removes an anchor's marks from the segment                                                                                                                                                                              |
| `captions` | `[segment, [from], [to]]`              | Breaks a run of the segment's caption lines, authored or its language's own, again into lines of the same characters                                                                                                    |
| `text`     | `[place, old, new]`                    | Replaces a phrase that stands exactly once in `title`, `chapter <id> title`, `<segment> title`, `release synopsis`, `release comment`, `release description` or `player summary`, the summary in the declaration's text |

An edit that changes a segment's text carries the segment's authored caption lines and its readings keyed by offset with their words. The report names each changed segment's thoughts, retakes and anchors, each caption line carried, joined or broken again, each reading moved, released or to record, and each text outside the narration before and after.

The film's table of sheets, TOML, names the sheets put to the owner, in the order their rows apply:

| Key                                                 | What it holds                                                                                                             |
| --------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------- |
| `[[sheets]]` `file`, `sha256`                       | A sheet below the film's root, and the SHA-256 of its bytes as the owner approved them                                    |
| `[[sheets.tables]]` `heading`                       | The text of the sheet's one Markdown heading under which the table stands                                                 |
| `[[sheets.tables]]` `edition`                       | The edition whose thoughts the table's rows number, as `05.4`                                                             |
| `[[sheets.tables]]` `places`                        | A row's first cell and the places it changes, named as the concept check names them, as `en release synopsis`             |
| `[[sheets.tables]]` `lines`                         | A row's first cell and the segment of the table's edition whose caption lines the row shows                               |
| `[[sheets.tables]]` `left`                          | A row's first cell and the reason the edit leaves the row                                                                 |
| `[[sheets.quoted]]` `places`, `current`, `proposed` | A choice the sheet states outside its tables: its places and its two texts, each as the sheet holds it without bold marks |

A table's first column names the row, its second holds the current text and its third the proposed; later columns are a person's. A row's current pieces, parted by ellipses, stand exactly once in order in the place's text, and its proposed pieces take their places. Every refusal is reported at once; `--dry-run` reports the sheets, the rows and the derived edits in the edits file's form and writes nothing.

## Targets and run records

A target is `<node>:<code>`, `<node>:all`, a group (`sound`, `audit`, `picture`, `package`) or `all`. Every node's run writes its run record below `build/evidence/records/`, which binds its inputs, outputs, tools and the declaration's tables it reads; `plan` and `build` judge each node by it.
