## Why

The owner approves a film's words as sheets: each sheet shows the sentences that change, the current and the proposed text side by side, and his answer approves its bytes (items D-9, D-11 and D-17 of the maintainer's record of the owner's words, for the ETHOS film's December edition; D-12 later changed the other-texts sheet's rows of another film alone) [S4]. The program's goal is an edition built by the engine's verbs alone (G-1), and the December edition's draft names four steps of entering those words that no command carries at 0.37.1 [S1, decision 3; S2, rows 6b to 6d]:

- **An approved sheet becomes an edits file only by a tool outside the engine.** `filmkit edit` applies an edits file [S3: `narration/script_edits.py:378-399`]; the edits file of the essentials film was derived from the maintainer's proposal and gated by its sheet with a tool in the maintainer's working folder, outside the engine [S5].
- **`filmkit edit` edits thoughts and anchors alone** [S3: `narration/script_edits.py:55`]. A segment's title, an edition's synopsis and its player summary, which the owner approved in the same sheets, have no command.
- **An edited thought leaves the segment's authored caption lines behind.** The edit rewrites the segment's text and leaves its `caption_phrases` as they were, and the captions then refuse lines that no longer join to the narration [S3: `captions/phrasing.py:53-71`]. A script of the kit re-breaks them, outside the engine [S6].
- **An edited thought leaves the analyst readings keyed by offset behind.** A heteronym's part of speech is keyed by its segment and its offset in the segment's text, and the listening plan refuses an occurrence whose key the edit moved [S3: `review/listening_plan.py:81-96`, `:219-229`]. A script of the kit moves the keys, outside the engine [S6].

## What Changes

- **`filmkit edit --sheets FILE`** derives the edits from the sheets put to the owner and applies them, or with `--dry-run` reports them. The film's table names each sheet with its SHA-256, in the order its edits apply, and the place each row changes: a row whose first cell names a thought changes that thought; a row that shows a segment's caption lines is held to the carried lines; every other row is placed or left with its reason. The edit reads the sheet's rows and the film's current texts alone: each row's current pieces stand exactly once in the place's text, and its proposed pieces take their places. A choice that a sheet states outside its tables enters as a quoted entry whose words stand in the sheet. Every refusal of the derivation is reported at once, and nothing is written on a refusal.
- **An edits file reaches an edition's texts outside its narration:** the edition's title, its chapters' and segments' titles, the release's synopsis, comment and description, and the player summary, by a new kind `text`, each place named as the concept check names it. The declaration is written in its text, every other byte kept.
- **An edit carries a segment's authored caption lines:** each break moves with the words around it, and an edits file's new kind `captions` re-breaks a run of a segment's lines. The carried lines pass the language's caption rules or the edit refuses, naming the line.
- **An edit carries the readings keyed by offset:** each part-of-speech reading moves with its word, a reading whose word the edit changes is released, and the report names each occurrence of a heteronym target of the listening plan that no reading names.
- **The report** keeps each edition's list of changed segments: a segment's entry also names each caption line carried, joined or re-broken where the segment authors its lines, and each reading moved, released or to record where its readings key an offset there, as it names anchors only where the segment holds them; beside the editions, `texts` names each text changed, and a sheets run names its sheets, rows and derived edits.

Every node, gate, record and delivered byte stays as it is: no build runs `filmkit edit`. An edits file of 0.37.1 applies as before.

## Capabilities

### New Capabilities

- `script-edits`: an edit derived from the sheets put to the owner; an edition's texts outside its narration that an edit reaches; the authored caption lines and the readings keyed by offset that an edit carries.

### Modified Capabilities

- `narration-anchors`: script edits fill a segment from its anchored thoughts and write no file unless every edit applies, scripts, casts, readings and the declaration alike; the narration mirror that 0.31.0 removed leaves the requirement.
- `film-engine`: an edit writes the edition's sources it changes, its readings and the declaration among them, and still no narration text beside the script.

## Impact

- **Engine:** a new `narration/sheets.py` (the film's table of sheets, a sheet's tables and rows, the derivation); a new `edition_texts.py` (an edition's places outside its thoughts and caption terms, with where each is written), which `concepts.edition_places` and the edit read; a new `narration/text_map.py` (where an offset of a segment's former text stands in its new text); `narration/script_edits.py` (the kinds `text` and `captions`, the carries, the writes); `captions/phrasing.py` (the carried and re-broken lines); `review/listening_plan.py` (the carried readings and the occurrences of its heteronym targets to record); `graph/cli.py` (`--sheets`); the declaration's text rewrite of `let-each-language-own-its-forms` [S8], called for the player summary.
- **Tests:** new `tests/narration/test_sheets.py`, `tests/test_edition_texts.py`, `tests/narration/test_text_map.py`, `tests/captions/test_carried_phrases.py` and `tests/narration/test_edit_carries.py`; cases added to `tests/review/test_listening_plan.py` and `tests/graph/test_cli.py`; `tests/test_concepts.py` and `tests/narration/test_script_edits.py` pass unchanged.
- **Documentation:** `docs/verbs.md` (the edit's row, and a section on the edits file's kinds and the table of sheets); `CHANGELOG.md`.
- **The sample film:** unchanged; its acceptance edits a copy from a sheet written for the acceptance.
- **Films:** a film adopts with no change of its sources. The ETHOS film's December edition enters its approved texts with this release (its tasks 6.1 to 6.6 and 7.3); the probes of this draft ran the derivation's rules on that film's sheets and texts read only [S7].
- **Release:** 0.39.0, a minor release, after `let-each-language-own-its-forms`, whose `filmkit edit --successors` and declaration rewrite this Change builds on, and before `check-the-source-at-its-pin`.

Owner: the engine's maintainer.

## Sources

Numbered as in the design.
