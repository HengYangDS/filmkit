## Context

The films' owner decided on 29 November 2026 that a caption is the narration's transcript, the sound's own layer, chosen by choosing a film's captioned edition, and that picture text is the picture's own content, so that a caption's presence follows the speech alone (item D-87 of the engine maintainer's record of the owner's words, `build/evidence/owner-words.md`). The engine already rests a caption on the speech: each cue holds its phrase as the segment's typeset text sets it (`caption-text`), and each edition renders a picture without its captions (`caption-equivalence`). One measure held the opposite premise. `gate-picture-continuity` (0.9.0) had the sync audit list each cue of three or more words that labels repeat: `check-picture` refused one drawn whole in one label, and recorded one repeated at 80 % or more and one that is itself a quotation; `answer-the-engine-notes` counted a quotation followed by its list's comma as one.

Every reader of the measure, searched at `c3209cc` (0.37.0) in `src/`, `tests/`, `docs/`, `examples/` and `openspec/specs/` for `caption_echoes`, `ECHO_`, `quotation`, `repeated` and the printed `caption-echo` line:

| Reader                                 | What it reads                                                                                                                                                                  | This Change                                                                             |
| -------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | --------------------------------------------------------------------------------------- |
| `src/filmkit/picture/sync_audit.py`    | `caption_echoes`, `label_runs`, `quotation`, `repeated`, `ECHO_WORDS`, `ECHO_SHARE`, `QUOTATION_MARKS`; `continuity` returns the list; `print_report` prints `caption-echo`    | the measure removed; `repeated` moved (decision 2); the docstrings restated             |
| `src/filmkit/picture/gates.py`         | `gated_findings` refuses a whole echo, `recorded_findings` records the others; the module docstring                                                                            | both blocks removed; the docstrings restated                                            |
| `src/filmkit/picture/text_trace.py`    | imports `repeated` and `words` from the sync audit for the opening title, and compares words "as the sync audit compares a cue with its labels"                                | `repeated` lives here; `words` comes from `label_matches`; the docstring restated       |
| `src/filmkit/picture/label_matches.py` | `words` and its pattern's comment name a cue and a label                                                                                                                       | restated by their readers, the stemmer and the opening title                            |
| `src/filmkit/picture/frame-audit.mjs`  | a comment gives the captions that labels repeat to the sync audit                                                                                                              | that sentence removed                                                                   |
| `src/filmkit/review/measurement.py`    | `picture_sync` hands the report's `continuity` whole to the reviewers' `measurements.json`, the echoes among them; its docstring names unnamed speech, held pictures and seats | unchanged; it now hands those three                                                     |
| `tests/picture/test_sync_audit.py`     | five tests of the list, the helper `captioned`, and the report's continuity keys                                                                                               | the five and the helper removed; three keys                                             |
| `tests/picture/test_gates.py`          | one gated case, a held picture tested with a partial echo, a quoted cue                                                                                                        | the case and the quoted test removed; the held picture alone; the new test (decision 3) |
| `tests/picture/gate_reports.py`        | `ECHO`, and `caption_echoes` in `CLEAN`                                                                                                                                        | removed                                                                                 |
| `tests/picture/frame-audit.test.mjs`   | asserts the frame audit's report holds no `caption_echoes`, "the sync audit's to measure"                                                                                      | the assertion and its clause removed                                                    |
| `openspec/specs/picture-gates/spec.md` | the requirement and its five scenarios                                                                                                                                         | removed by the delta                                                                    |

The other readers of the word, `narration.spoken_units` (`QUOTATION_MARKS`, `quotation_open`), `captions`, `concepts.quotations`, `soundtrack.quiet` and `review.sentences`, hold functions of their own and keep them; `docs/` and `examples/` hold no reader. In the three film repositories, at their heads on 29 November 2026 (`ddwg-film` `221d75e`, `ethos-film` `65a7519`, `ddwg-essentials-film` `1020151`), only archived Changes name the measure, besides three comments of `ddwg-essentials-film`'s picture code (`p03/order.js`, `p04/ladder.js`, `p05/scene.js`) that describe choices made under it; no live file reads its output.

## Goals / Non-Goals

**Goals:**

- `check-picture` judges a label by its spoken words, and a caption rests on its phrase alone: a cue whose words a legible label shows, whole or in part, is neither refused nor recorded.
- Every reader of the measure answered, and what served only it removed.
- Every film's output bytes kept.

**Non-Goals:**

- The films' own picture code and comments written under the measure, the fused film's caption code and its restored labels among them: each film's own pass, under D-87.
- The review briefs' check of a caption and a picture text that say the same words: each film's own review briefs, outside the engine.

## Decisions

The engine's maintainer took these decisions on 29 November 2026, carrying out the owner's decision D-87.

1. **The whole measure goes, list and gate alike.** The sync audit lists no caption cue, `check-picture` neither refuses nor records one, and the printed report has no `caption-echo` line. Reason: a recorded entry, or the list that the reviewers' `measurements.json` carries, would still hand the reviewers as a finding two layers each doing its work; a list kept for information, or a switch a film declares, would keep in the engine a premise the owner withdrew for every film. Scope: the sync audit, its report, the reviewers' measurements of it and the picture gate's record.
2. **`repeated` moves to its one remaining reader.** The opening-title measure finds the title words that a text repeats as one run of them; that function moves, unchanged in what it returns, into `filmkit.picture.text_trace`, and `words` stays in `filmkit.picture.label_matches`, whose stemmer also reads it. Each docstring names what reads it. Reason: each function has one owner, beside its reader; the sync audit keeps what it measures. Scope: two modules; the title measure's results do not change.
3. **One test holds the decision end to end.** `tests/picture/test_gates.py::test_a_cue_whose_words_a_legible_label_shows_whole_is_neither_refused_nor_recorded` runs the real sync audit on a cue and a label of its words and the real gate on that report: the label is judged in sync, and the record passes with no gated and no recorded finding. Against 0.37.0's engine the gate refuses it as "sync caption echo 4.00 s: one label repeats 'Solve the whole problem.'". Reason: the refusal was the gate's, built on the audit's list, so the test reads both. Scope: the tests of the measure go with it, and the frame audit test's assertion that no `caption_echoes` stands in its report, since no audit measures them now.
4. **A film's bytes stay; its records lose the echoes.** The renderer reads the composition, the timeline and the stage, and the gate record only for its verdict and bindings (`require_passing_gates`), so a picture drawn from the same sources is the same. A film's sync report loses its `caption_echoes` list, and its gate record the caption-echo lines among its findings. Scope: every film that adopts the release.

## Risks / Trade-offs

- **The reviewers no longer see where a label repeats its caption.** That was the measure's purpose; D-87 makes it no finding.
- **A film adopting the release checks its picture and renders again**, since its gate record binds the engine version, as for any release.

## Migration Plan

The engine contract (`AGENTS.md`, "Engine Contract") places a film's check at its adoption of a release, when the film rebuilds and compares under its own reproduction standard, and none of the three films adopts 0.37.1 by itself: the fused film adopts the latest release at its own release, the ETHOS film with its December edition, and the essentials film retires. So this Change runs `check-picture` on no film, in place of the acceptance on the released films that `openspec/config.yaml` asks of a Change that changes a check; the engine's maintainer decided so on 29 November 2026. A film adopts the release with its next edition and changes nothing it tracks; a picture that `check-picture` refused only for a caption a label repeats passes. A film that changed a label or a caption for this check may restore it in that edition. To roll back, a film pins 0.37.0.
