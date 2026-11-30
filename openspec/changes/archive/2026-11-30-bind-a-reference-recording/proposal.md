## Why

Every film speaks from one Chinese and one English voice, from the December editions on (C-7 in the maintainer's record of the owner's words). The ETHOS film's December edition binds them in its casts, each with its derivation from the identity recording, and its draft names that step among those no engine command carries at 0.39.0 [S1, decision 7; S2, row 6e]:

- **No command binds a reference recording.** A film that changes its voice copies the recording to its place and writes its cast's digest, transcript and derivation itself; no engine step does it or checks it [S3: `narration/script_edits.py:54-58`].
- **The reference's digest is compared only when a take is made or selected.** Narration refuses a reference whose bytes differ from its cast's SHA-256, and selection refuses a take bound to other bytes [S3: `narration/synthesis.py:245-253`, `narration/selection.py:33-60`]; `filmkit check`, which narration waits on, does not read the recording [S3: `check.py:64-77`, `graph/bindings.py:130-150`].
- **The derivation is history that the engine reads only for the path of the identity recording** [S3: `declared_sources.py:552-567`; the film-engine requirement "A cast states none of the engine's pins and keeps its reference's history in its derivation"]. Nothing ties the recording it describes to the recording the cast binds: the probe of this draft found no cast whose last step states its reference's digest in a key of its own; the fused film's English steps write theirs in prose, the Chinese steps of the fused film and of the ETHOS film state none, and the ETHOS film's English cast has no derivation [S6].

## What Changes

- **`filmkit check` asks `references`:** each edition's reference recording holds its cast's SHA-256; where the film holds the identity recording at its place, as the loader reads it, each cast's derivation states the identity's SHA-256 and its steps, each with its request or where its recording was approved, the last naming the reference's SHA-256 and the cast's treatment where it has one and, where it states its request, saying the cast's transcript; where a derivation cites the identity recording and none stands at its place, the check names that place. The source check binds each reference, the identity recording and the cast's digest, transcript and treatment, so a changed voice holds the narration until the check passes.
- **An edits file's kind `reference` binds an edition's reference recording**, one entry per edition in the list form every kind takes, from a record that states its SHA-256, its transcript, its derivation and, where its voice has one, its treatment (another film's cast is such a record): the recording's bytes, the recordings the record's derivation cites and its chain are checked first, a refusal in one line, then the recording is written at the edition's place and the four keys into its cast. Where the binding changes the cast's digest, transcript or treatment, every retake of the cast is released and the report names each released retake, under `released_retakes`, and each hearing and term reference of the edition, which rest on takes the new voice replaces; where all three stand, the derivation alone is written and every retake kept. The record and the recording may stand outside the film's root, and the report names each by path and SHA-256. With `--dry-run` it reports and writes nothing.
- **Breaking:** a film that holds the identity recording passes `references` only once each cast's derivation chains from it to the reference. It adopts by binding each edition's reference with the new kind, from a record whose derivation chains, and narrates anew each edition whose voice changes. Each film's check is stale once on adoption.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `film-engine`: the check asks `references`, binding each reference to its cast and to the identity recording, and each cast's treatment to its derivation's last step; a cast's derivation states the chain from the identity recording to its reference, the rest of it kept as history; an edit writes the reference recording among the sources it changes.
- `script-edits`: an edit binds an edition's reference recording from the record of its voice.

## Impact

- **Engine:** a new `narration/references.py` (the binding's rule, asked by the check and by the edit, its one comparison of a reference with its owner's digest, and the kind's work); `check.py` (the question `references`); `declared_sources.py` (`cast_loaded` reads the cast's digest, transcript and treatment beside its derivation, `holds_identity` is the one reading of whether the film holds the identity recording, and `cited_outside` the one rule of what a derivation cites outside the editions' references); `narration/selection.py`, `narration/synthesis.py` and `narration/thought_groups.py` (they ask the one comparison and read `REFERENCE_KEYS`); `graph/bindings.py` (the check binds each reference and the identity recording); `narration/script_edits.py` (the kind's dispatch and its entry in the report); `narration/hearings.py` (the hearings a binding that changes the voice makes stale).
- **Tests:** new `tests/narration/test_references.py` and `tests/narration/test_reference_edits.py`; cases added to `tests/test_check.py`, and the refusals' words in `tests/narration/test_selection.py` and `tests/narration/test_synthesis.py`; `tests/graph/` cases for the check's bindings, in `tests/graph/test_plan_sources.py`, to which the plan's tests on a recorded copy of the sample move from `tests/graph/test_plan.py` (design decision 7); one copy of the sample, its copying (`copy_film`, moved from `tests/graph/sample_sound.py`) and its supply from a stand-in source (`supplied`, moved from `tests/test_check.py`) in `tests/sourced.py`, taken supplied through one fixture in `tests/conftest.py` by `tests/test_check.py` and `tests/narration/test_reference_edits.py`, and copied alone by `tests/picture/test_subsets.py` and the graph tests.
- **Documentation:** `docs/film-layout.md` (the cast's derivation); `docs/verbs.md` (the check's questions, and the kind `reference` in its section on the edits file); `CHANGELOG.md`, with the breaking change and what a film does to adopt it.
- **The sample film:** unchanged; it holds no identity recording, so the check asks its references' digests alone.
- **Films** (design decision 8): the ETHOS film's December edition binds both voices in its task 7.1, which changes both and releases its 51 Chinese retakes, as the new voices ask in any case, from the fused film's two records once that film's lane commits them repaired: the Chinese record gains its last step and the English steps their `made_sha256` [S6]. The fused DDWG film's maintainer repairs and commits those records in `ddwg-film`'s first release lane and binds from them; a binding that keeps the preview casts' voices keeps their 21 Chinese and 10 English retakes. The essentials film retires at the fused film's first release (D-72) and adopts nothing. The sample needs nothing.
- **Release:** 0.40.0, the third of its Changes, after `one-proof-per-head` and `judge-a-thought-only-by-a-declared-line` (design decision 5); a minor release, since this Change is marked **Breaking:** and every Breaking entry of the engine's Changelog stands in a minor release, 0.39.0 the latest.

Owner: the engine's maintainer.

## Sources

Numbered as in the design.
