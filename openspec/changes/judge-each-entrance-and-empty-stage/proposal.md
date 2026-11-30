## Why

Readers of the fused DDWG film's previews measure two classes by hand that `check-picture` passes [S1] [S2]:

- **A line or part of a name that enters before its own words.** On 27 November 2026 a reader found 「至少有一项」 (27.6, Chinese) legible 1.80 s before its word, passed by the gate; readers met the class in 13.1, 24.6 and 25.1 that day [S2, finding 17]. The passes since meet it again: the reading of pass 035s measured five name parts of pass 035r's Chinese chapters 1 to 5 early by 0.75 to 1.54 s, beside two ticks early by 0.23 and 0.60 s, which are marks and not judged here; pass 035t fixed thirteen parts of chapters 6 to 11, both editions, early by 0.35 to 1.14 s, each measured by hand [S4]. The frame audit traces every painted line of a placed name by the name's whole text (`picture/frame-audit.mjs:309`), and the sync audit judges a name whole and by its " · " parts at its first legible frame (`picture/sync_audit.py:85-103`), so a later line or part is never judged against its own words. At the lane's head `57c3b0f9`, whose audits stand unchanged at its head `9214f465`, a name whose second line is legible 2.5 s before its words is judged once, in sync [S5].
- **A clause spoken over a thin picture.** 28.5 held a dot on a stem, the word 「异常」 and one line across the stage while the narration spoke a must clause. The gate passed it. Its box measures read the box round the lit marks, which one line makes wide; its two mark counts, `thin_during_speech` (fewer than three firm marks) and `empty_during_speech` (fewer than two firm marks and words of the scene), each find enough marks [S2, finding 16]. On the build its reader read, the stage held 598 to 600 lit cells of the content band's 96,000 from 867.4 to 870.2 s, through the whole clause [S5] [S7]. The mass audit already counts every frame's lit cells (`picture/mass-audit.mjs:130-139`); no gate reads them against speech.

The owner's record holds constraint C-14, which the record reads, as very likely and not restated to him in these words, as the films reaching him with no blemish a viewer would see, a residue fixed rather than disclosed; it serves the record's goal G-4, the fused film's picture reaching him [S6]. A check that judges each entrance, and each clause spoken over a thin picture, lets the designers fix both before a render and the readers stop measuring them.

## What Changes

- **The film declaration's `[picture]` table moves into its own module, `film_picture.py`,** which `film.py` imports, so that the declarations this Change adds have room (design decision 1). Its readers read each moved class from `film_picture`, and `Pin` from `declared.py`, its owner.
- **The frame audit traces each painted text of a name beside its whole**, so the sync audit sees each line and part a composition grows.
- **The sync audit judges each line and part of a name against its own words**, at its own first legible frame, by the verdicts it gives a name: legible over 0.3 s before its clause opens, which no lead relaxes; then ahead of its words within the clause by more than the lead; then over 0.5 s after its words end. Each " · " piece of a name enters with the texts that paint it, and a line or part of a piece is placed inside that piece's words.
- **The lead is the film's.** `[picture.sync] lead` declares it; a film that declares none keeps today's 1.5 s. The value and its bound of 8 s stand once, in the declaration's module.
- **`thin_during_speech` also reads the lit cells, for a film that declares a floor.** `[picture.lit]` declares `least`, a share of the content band's cells, and `seconds`; the mass audit reports each run of one thought's speech through which the stage stays under that share for that long. `check-picture` refuses it as speech over a thin picture unless an exception of the edition names the thought with a reason, and refuses an exception that matches no run. `empty_during_speech` is unchanged.
- **Tests first** for each class, failing on the base and passing after.
- **Breaking:** `check-picture` may refuse a picture it passed: a name with a line or part out of sync by the verdicts above is refused, and a film that declares `[picture.lit]` is judged by it. No film's output bytes change. A film adopts by rebuilding its picture gate on the release, entering each refused line or part on its own words, or within its lead inside its clause, and comparing its verdicts under its own reproduction standard.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `picture-gates`: the sync audit judges each line and part of a name against its own words, a line or part of a " · " piece inside that piece's words; a film declares the lead of a name over its words; speech over a thin picture is also read on the lit cells against the floor a film declares, with the thoughts it keeps; the run rule and the gate's reading of the mass audit name the new runs.

## Impact

- **Engine:** a new `film_picture.py` (the moved `[picture]` table, then `Sync`, `Lit` and `LitException`); `film.py` (imports `Picture`; binds `Stated` to `languages.Stated`, as it binds `Code`); `declared.py` (`ThoughtName`); the readers of the moved classes (`picture/detail_gates.py`, `picture/spacing_gates.py`, `picture/gates.py`, `picture/subsets.py` and its docstring); `picture/frame-audit.mjs` (the trace's painted text); `picture/sync_audit.py` (parts, each " · " piece from its own texts, the lead, the clause bound named once); `picture/label_matches.py` (an occurrence's first unit); `picture/mass-audit.mjs` (the runs under a lit floor, from the file `FILMKIT_LIT` names, and the band's cells in its report); `picture/rules/ink.mjs` (`massLit` returns the cells it reads, `band`); a new `picture/lit_gates.py`; `picture/gates.py` (the lead and the floor passed to the audits, an empty floor where none is declared, those runs judged). `picture/preview.py` needs no change: a preview stages its stretch from the stretch's start (`preview.py:82-87`), and `audited` shifts each thought's speech by that start, as `mass_findings` already shifts its runs.
- **Other 0.41.0 drafts that touch `film.py`** (design decision 1, which gives the map): the move takes each line they cite, unchanged, 249 lines higher, or 247 from `editions_declared` on, and leaves `:45-46` and `:71-76` where they stand. `record-the-hearing-of-a-term-reference`, landed in the lane and not yet archived, cites `:511-538`, `:541-552` and `:765`, which read `:262-289`, `:292-303` and `:518` at the Change's head; `refuse-a-take-whose-captions-read-too-fast` cites `:549`, now `:300`, and with `break-captions-by-reading-rate` `:581-603`, now `:332-354`; `name-a-segment-whose-thoughts-do-not-read` cites `:606-641`, now `:357-392`, and with `name-each-pronunciation-fault-once` and `refuse-a-caption-term-no-line-holds` `:876-881`, now `:629-634`. `declare-the-sources-the-engine-writes` and `release-a-retake-whose-run-on-changed` record its count, 493 effective lines, which is 376 after the move and 377 at the Change's head.
- **Tests:** the import lines of the tests that name a moved class or read `Pin` through `film`; `tests/picture/test_sync_audit.py`, `tests/picture/frame-audit.test.mjs`, a new `tests/picture/frame-audit-thin.test.mjs`, `tests/picture/mass-audit.test.mjs`, a new `tests/picture/lit-floor-runs.test.mjs`, a new `tests/picture/test_gates_parts.py`, a new `tests/picture/test_lit_gates.py`, `tests/picture/test_gates.py`, `tests/picture/test_gates_stretch.py`, `tests/test_film_picture.py`; and the stand-in mass reports of `tests/picture/gate_reports.py` and `tests/graph/test_preview.py`, which hold `thin_during_speech` as the audit's report does.
- **Documentation:** `docs/film-layout.md`'s `[picture]` row; `CHANGELOG.md`.
- **Films:** design decision 11 states each one's effect and what the records cannot tell. The three released films pin 0.22.3 and meet this when they adopt. The fused film's current previews give the measure for its floor (design decision 8).
- **Release:** filmkit 0.41.0, the release its queue names [S1].

Owner of the Change: the engine's maintainer.

## Sources

Numbered as in the design.
