## Why

Each segment of a script stores `spoken_text`, a copy of what its text and its edition's pronunciation derive. Its one writer, `filmkit edit`, writes it only where a segment's thoughts change (`narration/script_edits.py:207`), while people edit the pronunciation by hand, so a new rule leaves stale each copy it respells. On a copy of the sample, after an English rule respelled a word of segments 02 and 04, `filmkit narrate`'s plan refused "Speech text differs from the declared pronunciation mapping", naming no segment (`narration/pronunciation.py:324-326`, through `narration/synthesis.py:202`); the readings check's path names both, and an edit of another thought left both stale, so a person writes each copy [S1, row 6v; S2], a gap 0.41.0 left open [S4].

In the owner's design rules each fact has one source, and a check refusing a disagreement afterwards is none [S5]; the engine's table withdraws each key whose value it derives from one source (`withdrawn.py:5-7`).

## What Changes

- **A segment's spoken text is derived where it is read.** Every reader derives it from the segment's text through its edition's pronunciation, as the narration's plan already derives each thought's (`narration/pronunciation.py:376-404`). No script states it, and `filmkit edit` writes none.
- **Breaking: a script that states `spoken_text` is refused.** The key joins the table of withdrawn keys. The loader names each segment that states it, with the script, and says that the engine derives it and that `filmkit edit --successors` removes it. The verb removes each withdrawn key that the table marks as removable, which this Change does for `spoken_text` alone, from a source the engine writes whole, and writes that source in the engine's form.
- **The timeline keeps its spoken text.** `film.timeline_values`, which already derives each segment's chapter values for every timeline, also derives each segment's spoken text, placed after its text, where the timeline holds it now. The timeline the assembly writes and the timeline the checks derive both carry it, and a film's picture code reads it as before.
- **What stays:** every spoken text the narration plans, every take's request and recording, the selection's refusal of a take recorded on other spoken text, and the refusal of a segment whose thoughts' spoken texts do not join to its own.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `spoken-readings`: a segment's spoken text is derived where it is read; no script states it, and the timeline carries it after the segment's text.
- `film-engine`: the requirement that the check names a segment whose thoughts do not read is restated without the spoken-text rule, since no script states a spoken text to name; the picture reads draw only an edition whose pronunciation reads, and record each other as not loaded with why; `filmkit edit --successors` removes each withdrawn key its table marks for removal.
- `narration-anchors`: the edit fills a segment's thoughts and text from its anchored thoughts, and no spoken text.
- `script-edits`: a re-break of an unchanged segment keeps its text, and no stored spoken text.

## Impact

- **Engine:**
  - `withdrawn.py`: the row and a `removable` field, which the refusal reads.
  - `declared_sources.py`: `successors` removes each removable row's key from the sources `places.WRITTEN` names.
  - `narration/pronunciation.py`: `pronunciation_text` and `native_utterance_plan` read no stored text, and `SPOKEN_SEGMENT` loses it.
  - `narration/synthesis.py`: `load_request` derives each segment's spoken text before the language check.
  - `narration/script_edits.py`: `_write_segment` writes none.
  - `film.py`: `timeline_values` derives it, and the derived keys of a timeline's segment gain it.
  - `captions/refresh.py`: reads those keys.
  - `soundtrack/assembly.py`, `narration/anchors.py` and `api.py`: pass the edition's code to `timeline_values`.
  - `graph/bindings.py` and `graph/chain.py`: the node `assemble` binds the pronunciation it now reads.
  - `picture/anchor_reads.py` and the module docstring of `check.py`: the check of what each picture reads draws no edition whose pronunciation does not read, and says why.
  - `graph/cli.py`: the help and the docstrings of `filmkit edit --successors` name the removal.
- **Sample:** `examples/sample-film/content/{en,zh}/film-script.json` lose the key, by the verb.
- **Tests:** `tests/narration/test_spoken_text.py`, new; `tests/test_check_segments.py`; `tests/test_withdrawn.py`; `tests/test_successors.py`; `tests/narration/test_script_edits.py`; `tests/narration/test_pronunciation.py`; `tests/narration/test_synthesis.py`; `tests/soundtrack/test_assembly.py`, its golden timeline and `tests/soundtrack/conftest.py`; `tests/captions/test_refresh.py`; `tests/graph/test_records.py`; `tests/graph/test_nodes.py`; `tests/test_check.py`; `tests/narration/test_anchors.py`; the other callers of `timeline_values`, `tests/assembled.py`, `tests/captions/test_documents.py`, `tests/delivery/test_player.py` and `tests/test_film_editions.py`; `tests/graph/test_cli.py`, the edit's report; `tests/graph/sample_sound.py`, the sample's stand-in narration, which derives each spoken text before its language check reads it; each fixture that writes a script segment's `spoken_text`, and each test that reads it (`tests/narration/test_edit_carries.py`, `tests/narration/test_cmudict.py`).
- **Documentation:**
  - `docs/film-layout.md`: the script's fields.
  - `docs/verbs.md`: the row of `filmkit edit --successors`, the edit's paragraph and the paragraph of its report.
  - `CHANGELOG.md`: under `Changed`, marked **Breaking:**, with the verb a film runs to adopt and the review round it records again where it adopts after one.
- **Films** (design decision 5): each film's scripts lose the key when it runs the verb, and every record that binds a script's SHA-256 names the new script once it is written again. The nodes write theirs again as they run. Two no node writes: the production review, which `filmkit deliver` holds to the script, so a film that recorded its review round before it adopts records a new round before it delivers; and the tracked release record, which the film's next `filmkit release` writes. The narration's requests, the takes, the soundtrack, the timeline, the captions and the pictures keep their bytes, and each film every byte but the time written when it is packaged: their derived spoken texts are the stored ones, and sit where the stored ones sat, in every script this draft read [S3]. Until the film's next `filmkit release`, `filmkit verify --release` refuses the earlier release by its scripts where it declares them among its film-bound sources, so the film compares its narration's takes, soundtrack, timeline, captions and pictures by SHA-256 with its build from before adoption, and each film by the layers `filmkit verify --release` compares, apart from the packaging tags.
- **Release:** 0.42.0, after `release-a-retake-whose-speech-changed` (row 6t), whose light run writes the stored text this Change withdraws (design decision 6).

Owner: the engine's maintainer.

## Sources

Numbered as in the design.
