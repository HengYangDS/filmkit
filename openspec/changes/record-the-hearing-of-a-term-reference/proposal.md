## Why

A film declares, for each Latin-script term its narration says, a reference occurrence in each edition that says it, by thought and index, and the engine holds every other occurrence's first vowel to that occurrence's, so that no absolute vowel target needs calibrating for each narrator [S4: `narration/terms.py:3-7`, `:26-41`]. The engine defines the reference as an occurrence "whose take a person heard correct" (`narration/terms.py:7`; `film.py:511-516`), yet the readings check, which runs before any narration, refuses an edition that says a term and declares no reference (`narration/terms.py:17-21`, `:158-186`, asked at `narration/readings.py:422-431`). So a film must name an occurrence that no one has heard, and nothing records that someone hears it or measures what it is for [S1, row 6n; S2, finding m5]. The ETHOS film's December edition names the second ETHOS of 03.7 in each edition and keeps its hearing as a clause of the owner's acceptance of the narration, its task 7.4 [S3].

The end state: a term's reference is declared by its place before any narration; what it is for, the narrator's usual sound for the term, is measured at the gates against the edition's other occurrences; whether that sound is the declared one is heard by the owner when he accepts the narration, and recorded against the take that holds it; until then the engine's records name the reference as to be heard. No step waits for the hearing.

## What Changes

- **A reference is a place; its hearing is a record.** The declaration keeps stating each reference by thought and index. A record of the owner's hearing (`[[narration.heard]]`) of the take that holds it names `reference`, which settles no line; the loader refuses a record that names `reference` on a thought that holds no reference of its edition. A later take of the thought leaves such a record stale, and a stale record that names `reference` alone refuses nothing: the selection, an audition's binding and a new voice name it stale, and its reference to be heard on the new take.
- **The records name each reference heard or to be heard.** `judge`'s record and the convergence's record name, for each reference, its take and the owner's hearing of it, with the listener and the date, or that it is to be heard, and count those to be heard, as `judge`'s summary on standard output also does. The listening plan of an assembled edition says the same, naming a reference heard only where the soundtrack holds the heard take. The entry changes no exit status, no line, no candidate and no proposal.
- **A reference is said like its edition's other occurrences.** At selection, on an assembled soundtrack, in `judge`'s gates and in the judgment of each take, a reference whose first vowel is more open than the median of its edition's other occurrences, by the bounds that hold every occurrence to the reference, is refused, named with both ratios and the count; a convergence so chooses, for the reference's thought, a candidate whose reference is said like the others.
- **The check asks the same as before.** `filmkit check` holds each reference to the edition's text; it reads no take.
- **A new voice's report says what follows for a reference.** The binding of a new voice names each term reference of the edition as made anew with the voice and to be heard, in place of telling the film to remove it or record it again.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `spoken-readings`: a term's reference is the occurrence every other is measured against, and is held to the edition's other occurrences at the gates and on each take.
- `narration-convergence`: a record of hearing may name `reference`, which settles no line; the loader refuses it where no reference stands, and once stale it refuses nothing; the requirement on a malformed record lists the values a record's lines may name; `judge`'s and the convergence's records and the listening plan name each term reference heard or to be heard. The requirement "The owner's hearing settles the lines it names for one take" stands as it is.

## Impact

- **Engine:** `film.py` (a hearing's lines admit `reference`; the loader passes the narration to the hearings' refusals; the docstrings of `TermReference` and `Heard`); `narration/hearings.py` (the refusal of `reference` where no reference stands; each reference heard or to be heard; a stale record that names `reference` alone, named and refused by none of `stale`, `replaced` and `revoiced`; the lines `revoiced` writes); `narration/selection.py` (its summary names each such stale record and its reference to be heard); `narration/terms.py` (a reference held to the median of its edition's other occurrences, at the gates and on each take); `narration/judgment.py` (each term's standard gains that median once the receipt's takes are measured); `narration/judge.py` and `narration/converge.py` (the entry in their records and the count of references to be heard); `review/listening_plan.py` (the entry beside the occurrences it lists); the docstrings of those modules. The listening plan's and the review measurement's records of each term (`review/listening_plan.py:457`, `review/measurement.py:503`) gain the reference's median, ratios and count through `term_record`; `review/measurement.py` is not edited.
- **Tests:** cases in `tests/test_film_hearings.py`, `tests/narration/test_terms.py`, `tests/narration/test_judgment.py`, `tests/narration/test_converge.py`, `tests/narration/test_reference_edits.py`, `tests/narration/test_selection.py` and `tests/review/test_listening_plan.py`, with `tests/review/test_measurement.py` passing unchanged, or a test file of its own beside `tests/narration/test_judgment.py` where that file would pass 500 effective lines, each fault seen red at the lane's base.
- **Documentation:** `docs/verbs.md` (what the report of a new voice names of a term reference); `CHANGELOG.md`, with how a film adopts it.
- **Films** (design decision 6): no film must act. No delivered byte of a film changes while its references lie within the measure's bounds, as the ETHOS film's do on each take alone [S5]; the records under its `build/` gain the entry. The ETHOS film's December edition pins `v0.40.0` and has narrated under it; it adopts only if it pins 0.41.0, and then records the owner's hearing of 03.7's take in each edition when he accepts the narration, which makes the nodes that bind the declaration run again. The fused DDWG film, the essentials film and the sample declare no term.
- **Release:** 0.41.0, in its lane after the Change before it there (design decision 7); a minor release, as the lane's 0.41.0 already is. Not breaking: no film records `reference` today, and the only film that declares a term holds each reference within 5 % of its edition's median, measured on each take of its December narration alone [S5]; should task 4.2 find a reference outside the bounds on its assembled soundtrack, the Change is Breaking for that film, and this section, design decision 6 and the `CHANGELOG.md` entry say so before it lands.

Owner: the engine's maintainer.

## Sources

Numbered as in the design.
