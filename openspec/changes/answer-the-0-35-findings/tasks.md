Every test run named here is light and runs at nice 15 under the host rules, one file set at a time; the whole suite runs in the release's ticket.

## 1. What the check and the audits say

- [x] 1.1 Name what the check did not judge on its passing line (decision 1). Done when `tests/test_check.py` fails on the base and passes, a pass over a picture that does not load naming it and a clean pass keeping its line.
- [x] 1.2 Write the mass audit's refusal into its report and name its reason in the gate's refusal (decision 2). Done when `tests/picture/mass-audit.test.mjs` and `tests/picture/test_mass_gates.py` fail on the base and pass.
- [x] 1.3 Set an opening single quotation mark as ‘ (decision 3). Done when `tests/captions/test_timing.py` fails on the base and passes.
- [x] 1.4 Name the hearing records a binding makes stale, in its dry run too (decision 4). Done when `tests/narration/test_audition.py` fails on the base and passes.

## 2. The voice and its words

- [x] 2.1 Move a start in a pause's quiet with the quiet inserted there, inside a thought and at a thought join (decision 5). Done when `tests/soundtrack/test_quiet.py` and `tests/soundtrack/test_pauses.py` fail on the base and pass.
- [x] 2.2 Refuse in `check-sound` a sentence whose voice begins more than 0.15 s after its first word, and record the sentences counted (decision 6). Done when `tests/soundtrack/test_sound_gates.py` fails on the base and passes and `tests/soundtrack/test_sound_thoughts.py` passes.

## 3. The build and the loader

- [x] 3.1 Find the host programs of the heavy work that will run before its first node, and fail naming each missing one with its Homebrew install (decision 7). Done when `tests/graph/test_build_schedule.py` fails on the base and passes, and `tests/test_ending.py`, `tests/graph/test_build.py` and `tests/graph/test_cli.py` pass with the host's FFmpeg hidden.
- [x] 3.2 Move the renamed delivery-folder key and the list form of `lead_words` into the one table of withdrawn keys (decision 8). Done when `tests/test_film_editions.py` fails on the base and passes, and `tests/test_film.py` and `tests/test_check_runtime.py` pass.

## 4. The texts

- [x] 4.1 List every place the engine derives and the languages it holds on the layout page, and state an edition in each declared language in `AGENTS.md`, the package's description, `film.py`, `concepts.py` and the Purposes of `review-rounds` and `spoken-readings` (decision 9). Done when the Markdown check, the prose gate and `openspec validate answer-the-0-35-findings --strict` pass.
- [x] 4.2 Record the Change in the Changelog's `Unreleased` section, each fix that changes a film's bytes under `Changed`, with what a film does to adopt it. Done when the Markdown check passes.

## 5. Acceptance

- [ ] 5.1 The repository's full check on the landed head, through its host ticket. Done when it passes.
- [x] 5.2 One independent review of the whole change by a reader that has not seen it; its findings answered in the code or the design. Done when the review's verdict is recorded. Verdict of the review of 29 November 2026 on the fourteen commits: it can land as it stands, with nine findings, none blocking. Answered on 29 November 2026, by the engine's maintainer's choice where a finding left one: 1 by `filmkit plan` and the build of all naming a missing host program before any ticket, with its test, the run-records requirement and decision 7; 2 by the Changelog and the Migration Plan telling each film that its rebuild is expected to clear its refusals, 4 Chinese sentences in `ethos-film`, 26 in `ddwg-film` and 1 in `ddwg-essentials-film`, and that one left is answered by a retake or an edit; 3 and 4 by the onset window, which runs past a short word to the bound and is read alone for each sentence, each with its test, in decision 6; 5 by a single quote that opens only where a word follows it and its quotation closes, and no decade follows, with its test cases and decision 3's limit; 6 by the pass line and the withdrawn forms folded into the requirements they extend, as MODIFIED blocks that keep every scenario name; 7 by retiring `withdrawn.keys`; 8 by decision 2, the picture-gates requirement, the proposal and the Changelog stating the refused exit and outcome; 9 by a shorter prelude in `tests/test_ending.py`, 483 effective lines, 489 with `run-the-suite-in-two-workers`.
