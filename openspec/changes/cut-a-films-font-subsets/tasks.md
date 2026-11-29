Each task's commit runs ETHOS's pre-commit hook, which holds each staged authored file to 500 effective lines and to its layout and format rules, and the focused tests the task names, which are light and run at nice 15 under the host rules, one file set at a time, each under two minutes. The whole suite, `mise run check`, is heavy at any worker count and runs only at landing, inside a host ticket, and the archived head is proved once under a ticket of its own, `ethos prove --host --execute --full --json` (design decision 10). A task marked **Heavy** runs as the child of one host ticket, `ethos host run --wait 14400 --root <lane> -- <command>`, queued under host rules 2, 8 and 9. A cut takes about a second a weight and is light. The supply sends no credential; with the browser build, the dictionary and the three model snapshots already in the tool cache it fetches the whole fonts alone, 33 MB in a few seconds, and with an empty tool cache it installs those first, about 193 MB and 7.4 GB (design decision 5), so task 6.1 runs where they stand. No test reaches the network. No task writes a film's file but the sample's declaration and its two subsets. Evidence goes to `build/evidence/cut-a-films-font-subsets/`.

## 1. The base

- [ ] 1.1 Read again at the lane's base, the head of `check-the-source-at-its-pin`, the last Change before this one in 0.39.0, every site the design's Context cites, and count with ETHOS's pre-commit counter the effective lines of each file design decision 10 names. Done when each site stands there as cited, or the design names its moved line, and decision 10 states each file's lines at that base.
- [ ] 1.2 Copy the measure of 29 November 2026 whole from `/Users/yheng/projects/filmkit/build/evidence/cut-a-films-font-subsets/measure/` to the lane's `build/evidence/cut-a-films-font-subsets/measure/` (design [S5]). Done when a SHA-256 list of the copy matches the source folder's file for file.

## 2. The declaration and the rule

Shown by `tests/test_film.py` and the new `tests/picture/test_subsets.py`.

- [ ] 2.1 Move `fonttools==4.68.0` from the `dev` group to `[project] dependencies` in `pyproject.toml`, lock again, and write the release record again with `python -m filmkit.released` (design decision 1). Done when `uv lock --check` passes, the lock's fontTools entry keeps its version and hashes and is a dependency of `filmkit`, `git grep -n fonttools -- pyproject.toml` finds it in `dependencies` alone, `src/filmkit/released.json` names `fonttools` 4.68.0 under `python`, and `tests/test_released.py` passes.
- [ ] 2.2 Write the cases: in `tests/test_film.py`, a declaration with two tables of `[[picture.subsets]]` loads; a `whole` without `sha256`, and one whose address is not `https`, are each refused in one line that names the field; a declaration with none loads with no subset; in `tests/picture/test_subsets.py`, `drawn()` on a copy of the sample holds the left and right double quotation marks of a thought quoted in straight quotes, the characters of a label that only `picture/film.js` holds, and no line break or tab (design decisions 3 and 4). Done when the cases fail on the base.
- [ ] 2.3 Write `declared.py`, holding `Declared`, the one definition of the copies at `film.py:70-73`, `concepts.py:95-98` and `languages/__init__.py:56-59`, which import it in their place, and `Pin` (`url`, `bytes`, `sha256`); `Subset` and `Picture.subsets` in `film.py`, which imports both; and `drawn()` in the new `picture/subsets.py` (design decisions 3 and 4). Done when `tests/test_film.py` and `tests/picture/test_subsets.py` pass; `tests/test_concepts.py`, `tests/test_languages.py`, `tests/delivery/test_reproduction.py` and `tests/review/test_listening_plan.py` pass unchanged; `git grep -n "class Declared" -- src` finds `declared.py` alone; and `film.py`, `concepts.py` and `languages/__init__.py` each hold at most 500 effective lines by the hook's counter.

## 3. The supply places each whole font

Shown by `tests/test_supply.py`.

- [ ] 3.1 Write the cases of `tests/test_supply.py` for the whole fonts, with the sample's tracked regular subset as the stand-in whole font, served on the loopback address: a copy of the sample that declares it is supplied, the font placed below its SHA-256 and reported, and supplied again, reported kept with no request made; bytes of another SHA-256 refused in one line that names the address and the place, nothing standing at the place; a 404, and a 401 to a request that carries no `Authorization` header, each refused in one line that names the address and the place; a film that declares no subset reported with `fonts` empty; and the dictionary's cases unchanged (design decision 5). Done when the new cases fail on the base.
- [ ] 3.2 Write one function for a pinned file in `supply.py`, which the dictionary and each declared whole font call, and add `fonts` to the supply's report (design decision 5). Done when `tests/test_supply.py` passes and `supply.py` holds at most 500 effective lines by the hook's counter.

## 4. The verb cuts the subsets

Shown by `tests/picture/test_subsets.py` and `tests/graph/test_cli.py`.

- [ ] 4.1 Write the cases of the cut in `tests/picture/test_subsets.py`, on a copy of the sample whose declaration names its tracked subset as the whole font, copied with its digest into the copy's tool cache before any cut: a thought that loses the only use of a character, cut, each subset then not mapping it and the report naming it dropped; then the thought gaining it back, `--dry-run` changing no file and naming it added, and the cut from the stand-in mapping it again and naming it added; the same cut again, writing nothing and reporting each subset not written with the same SHA-256; each character a cut keeps holding the charstring program and the advance it holds in the whole font; a whole font absent, and one of other bytes, each refused in one line that names the font and `filmkit supply`; a character the whole font does not map refused in one line that names the subset and the character, nothing written; and a subset outside `[picture] fonts` refused in one line that names it. In `tests/graph/test_cli.py`, `subset` among the verbs with its `--dry-run` (design decisions 2 and 6). Done when the cases fail on the base.
- [ ] 4.2 Write the cut in `picture/subsets.py`, fontTools' `Subsetter` with `Options(recalc_bounds=True, canonical_order=True)`, the font saved in memory and written by a temporary file and a rename only where its bytes differ, with its report; add `filmkit subset [--dry-run]` to `graph/cli.py` and its usage (design decisions 2 and 6). Done when `tests/picture/test_subsets.py` and `tests/graph/test_cli.py` pass, and `picture/subsets.py` and `graph/cli.py` each hold at most 500 effective lines by the hook's counter.

## 5. The check asks `subsets`

Shown by `tests/test_check.py`.

- [ ] 5.1 Write the cases of `tests/test_check.py`: a thought of a copy of the sample that gains a character its subsets do not map, refused with one finding of `subsets` for each subset that names the character; a character a subset maps and the film no longer draws, found nothing; a declaration that does not load, `subsets` marked not asked; the case that names a finding of every question names one of `subsets`; and the sample passing with no whole font supplied (design decision 7). Done when the cases fail on the base.
- [ ] 5.2 Ask `subsets` in `check.py` after `picture_reads`, among the questions marked not asked where the declaration does not load, and bind each declared subset in `graph/bindings.checked` (design decision 7). Done when `tests/test_check.py` passes, `test_the_check_s_record_names_every_source_it_read_and_what_it_wrote` among it with each declared subset among the check's inputs, `tests/test_check_runtime.py` and `tests/test_check_tracked.py` pass, and `check.py` and `graph/bindings.py` each hold at most 500 effective lines by the hook's counter.

## 6. The sample adopts

- [ ] 6.1 Declare the sample's two subsets in `examples/sample-film/content/film.toml` with the whole fonts of Noto Sans CJK SC 2.004 at the release tag `Sans2.004`, by the addresses, sizes and digests of the measure's section 7; in the sample, whose tool cache holds the browser build, the dictionary and the three model snapshots, run `filmkit supply`, then `filmkit subset`, then `filmkit subset` again; and draw the sample's characters in each weight with the measure's `raster.mjs`, from the former subsets and the new (design decision 8). Done when `cut.md` in the evidence holds the supply's report, fetching the two whole fonts alone, both reports of the cut, the first writing both subsets and dropping the nine characters the sample does not draw, `%@QVXYZ^~`, the second writing nothing, and the pixels' digests, equal between the former and the new subset of each weight, as the measure's section 4 found them.
- [ ] 6.2 Remove the Chinese case of `tests/picture/test_fonts.py`, which the check's question now asks, and restate its docstring (design decision 8). Done when its Latin case, `tests/picture/test_faces.py`, `tests/picture/test_metrics.py`, the Node tests of `tests/picture/` and `filmkit check --read-only` in the sample pass, and `git grep -n noto-sans-cjk-sc-subset -- tests/picture/test_fonts.py` finds nothing.

## 7. The words

- [ ] 7.1 State the verb and the declaration in `graph/cli.py`'s usage and the docstrings of `supply.py` and `check.py`; in `docs/verbs.md`, the row of `subset` and the supply's whole fonts; in `docs/film-layout.md`, `[[picture.subsets]]`; in the README's table of commands, `filmkit subset`. Add the release's entry under `Unreleased`, `Added`, in `CHANGELOG.md`, with what a film does to adopt it and the consumer's acceptance, the ETHOS film's December tasks 6.8, 8.1 and 9.2, cited or named as not yet taken (design decision 9). Done when the Markdown format check, the prose gate and ETHOS's pre-commit hook pass on each page.

## 8. Acceptance

- [ ] 8.1 One independent review of the whole Change by a reader that has not seen it; its findings answered in the code, the tests or the design. Done when the review's verdict and each finding's answer are recorded here.
- [ ] 8.2 **Heavy.** The repository's full check on the landed head, through the release's ticket. Done when it passes.

## Workflow follow-up

- Archive this Change and prove the archived head once.
- Publish the proposal and read both forges' review jobs, the GitLab pipeline as the child of one host ticket until its last guest job ends (host rule 6). Record them in `build/evidence/cut-a-films-font-subsets/hosted.md`; a run that fails is answered in the lane before it lands.
