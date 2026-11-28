Every test run named here is light and runs at nice 15 under the host rules, one file set at a time; the whole suite runs in the release's ticket.

## 1. What the check and the audits say

- [x] 1.1 Name what the check did not judge on its passing line (decision 1). Done when `tests/test_check.py` fails on the base and passes, a pass over a picture that does not load naming it and a clean pass keeping its line.
- [x] 1.2 Write the mass audit's refusal into its report and name its reason in the gate's refusal (decision 2). Done when `tests/picture/mass-audit.test.mjs` and `tests/picture/test_mass_gates.py` fail on the base and pass.
- [x] 1.3 Set an opening single quotation mark as ‘ (decision 3). Done when `tests/captions/test_timing.py` fails on the base and passes. Findings 2, 3 and 5 of the second review of 29 November 2026, and findings 1, 2, 3 and 5 of the check of its answers, are answered in the same test and decision.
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

- [x] 5.1 The repository's full check on the landed head, through its host ticket. Done when it passes. Verified by the release's whole check of `2426eb2` under its ticket, the host's FFmpeg present (check-full passed head 2426eb2 05:20:04).
- [x] 5.2 One independent review of the whole change by a reader that has not seen it; its findings answered in the code or the design. Done when the review's verdict is recorded. Verdict of the review of 29 November 2026 on the fourteen commits: it can land as it stands, with nine findings, none blocking. The design's decisions 2, 3, 6, 7 and 8 and its Migration Plan record how each was answered, and the film-engine delta finding 6's.
