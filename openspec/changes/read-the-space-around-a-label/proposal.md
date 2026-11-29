## Why

On 27 November 2026 four readers read four 1080p previews of the fused DDWG film on filmkit 0.35.0 (composition `8ebe6980…`). `check-picture` refused each only for wrapped labels, 26.5's still and a half film's title; the readers found eleven blocking faults of two kinds it does not read: two labels too close to read as two, and a label too close to a drawn mark it does not belong to [S1, finding 13; S2]. Finding them took four renders and four readers.

The engine already holds most of what the reading needs. The frame audit draws every frame at 1/30 s and holds each label's box, its face on the screen and its registered whole, and each stroke's sampled path and width [S3]. A rule for the space between names on one row stands in `rules/rows.mjs` (1.5 em, at rest, 1 s), and the geometry check alone runs it, in a browser on the staged picture after the gate; the previews' preparation never ran the geometry check [S3; S4]. Run headless on the four previews, that rule finds 13.8's pair (15.8 px, 0.64 em) and 21 other pairs, which the fused film's own `gate_row_gaps = true` would refuse [S5]. Between a label and a mark, `touching_marks` reads a settled mark within 3 px of the label's ink and the collision rules a path deeper than 3 px inside its box; two labels stacked one over the other have no rule [S3].

The reading keeps a pair by its runs at rest of 1 s, and the runs the reviewers' balance rules keep carry a fault of their own: they are kept by seconds and joined across a gap of one sample, so a still state of exactly 60 frames at the gate's step reads 1.999998 s and is not kept (engine finding 9c) [S1; S3]. One run rule serves both.

## What Changes

- **The frame audit reads the space around each label at rest**, in the pass it already makes, as one module, `frame-audit/spacing.mjs`, built from `rules/rows.mjs`. It judges four relations of a label of a scene, each while both sides stand at rest for 1 s or more, `rows.mjs`'s definition: its neighbour on its row (`row`); the label stacked under it that overlaps it across and shares no edge with it (`stack`); the label stacked under it that shares its left, right or centre edge, against the clear between the lines of a wrapped one of the two (`column`); and each lit mark of its scene in another group (`mark`), measured from the mark's path to the label's box, a path that enters the box measuring below zero.
- **A composition declares what belongs together where it draws it**, by setting `window.__paintGroup` to an id while it paints a mark and its labels and `null` after, as it sets `window.__sceneId` and `window.__paintRole`. A run's group is the one its paint declares, or else its registered whole; a mark's group is the one its paint declares, or else the mark's own. A pair is two runs, or a run and a mark, of different groups.
- **The floors are the film's.** `[picture.spacing]` in `content/film.toml` declares `row`, `stack` and `mark` in em and `column` as a ratio, each optional; the frame audit reads each relation whose floor the film declares. `[[picture.spacing.exceptions]]` names a pair the film keeps closer, with its reason; a stale exception is refused. The gate refuses each finding that no exception names, as it refuses a wrapped label.
- **One run rule.** One function, `sampledRuns` in `rules/runs.mjs`, says when a run of samples lasts a limit, holding the samples the limit makes at the step, or runs longer than it, holding more, and when it ends, at a gap of one sample. The space reading, the reviewers' runs (`reviewedRuns`), balance through speech, the sparse runs, the text layout, the mass runs, the vertical runs, the frame audit's runs of empty, blank, bare, dim and thin frames and its underfilled containers all call it, which answers finding 9c.
- **The row rule moves into the frame audit.** `rules/rows.mjs`, `--gate-row-gaps`, the geometry receipt's `row_gaps` and `[picture] gate_row_gaps` are withdrawn; the loader refuses `gate_row_gaps`, saying to declare `row` in `[picture.spacing]`. This carries decision 2 of the open Change `decide-before-heavy-work`, the row gap's floor as a declaration, read headless as its admitted decision 15 reads the rails, with the floor the film's.
- **One rule owns each pair.** Boxes that meet are `label_overlap`'s, a path the collision rules report is theirs, the lines of one label are `crammed_lines`'s, a rail's neighbours are the rail rule's, and every other pair is the space reading's. In a film that declares the `mark` floor, the space reading judges the space between a name and a mark; in one that declares none, `touching_marks` judges it, as now.
- **The picture gate's audits and its judgement are two functions** of `picture/gates.py`: one sets up and runs the frame, motion, detail and mass audits, the frame audit with its rules files and traces; the other turns their reports into gated and recorded findings, the label spacing among them. `check_picture` calls both, and `preview-a-stretch`, the next Change of this release, builds on them.
- **The frame audit's list of a frame's declaration errors** holds a group that is neither `null` nor a non-empty string beside the role errors, as `declarationErrors()`, which takes the place of `roleErrors()`.

A film's picture changes where the film changes its composition: a declared group draws nothing, and the sample, the engine's test film, is recomposed where its floors refuse it (task 7.5). Verdicts change where a film declares floors, and for any film whose picture holds a run that lasts its limit exactly or two runs that a gap of one sample joined; task 7.3 measures each such verdict on the sample and the trial composition.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `picture-gates`: the group a composition declares; the space the frame audit reads around a label; the floors and exceptions a film declares and the gate that refuses by them; one rule for the runs the frame and mass audits keep by their length, each named; the row gaps read by the frame audit in place of the geometry check; touching marks measured for a film that declares no `mark` floor.
- `film-engine`: the loader refuses `gate_row_gaps` among the withdrawn keys; `[picture]` declares the editions rendered natively uncaptioned.

## Impact

- **Engine:** a new `picture/frame-audit/spacing.mjs` (from `picture/rules/rows.mjs`, which goes) and `picture/rules/runs.mjs`; `picture/rules/balance.mjs`, `picture/frame-audit/composition.mjs` and `picture/frame-audit/typography/index.mjs` (their runs by `sampledRuns`; `textLayout` measures touching marks only where no `mark` floor is read); `picture/headless-composition.mjs` (`recordPaint` records the group; the handle's `declarationErrors()`); `picture/frame-audit.mjs` (each text record carries its paint's face on the screen and its group, each graphic its group and a fill its outline; its own runs by `sampledRuns`; the reading among the measures; `FILMKIT_SPACING`); `picture/frame-audit/report.mjs` (`label_spacing`; the runs it keeps longer than a limit by `sampledRuns`); `picture/frame-audit/typography/measures.mjs` (exports `segmentToBox`); `picture/geometry-check.mjs` (no row gaps); a new `picture/spacing_gates.py`; `picture/gates.py` (the two functions, the spacing rules file); `film.py` (`Spacing`, `SpacingException`; `gate_row_gaps` withdrawn); `withdrawn.py` and `declared_sources.py` (a `picture` kind of withdrawn key); `graph/chain.py` (the geometry check runs without a row flag).
- **Tests:** new `tests/picture/rules/runs.test.mjs`, `tests/picture/spacing.test.mjs` (from `tests/picture/rules/rows.test.mjs`, which goes), `tests/picture/frame-audit-spacing.test.mjs` and `tests/picture/test_spacing_gates.py`; cases added to `tests/picture/rules/balance.test.mjs`, `tests/picture/frame-role.test.mjs`, `tests/picture/native-canvas.test.mjs`, `tests/picture/typography.test.mjs`, `tests/test_film_picture.py` and `tests/test_film_editions.py`; changes to `tests/picture/geometry-check.test.mjs` and `tests/graph/test_nodes.py`.
- **Documentation:** `docs/film-layout.md` names `[picture.spacing]` in the `[picture]` row in place of the geometry's row gaps; `CHANGELOG.md`.
- **Another Change:** `openspec/changes/decide-before-heavy-work/design.md` records the admission of its decision 2 by this Change.
- **The sample film:** declares its floors and the groups its composition draws, and is recomposed where the reading refuses it (tasks 7.4 and 7.5); it is the engine's test film, no film's source.
- **Films:** design decision 11 states each one's effect. The three released films pin 0.22.3 and are frozen until their December editions. The fused DDWG film, which declares `gate_row_gaps = true`, declares `[picture.spacing]` instead when it adopts this release; what the floors it proposes find in its four previews, by the measure the design cites, stands in the table of design decision 11. The run rule changes verdicts for every film that adopts the release; each rebuilds and compares under its own standard first.
- **Time:** one more measure in the frame audit's pass; the measure that reads all four relations and draws the composition headless took 5.8 to 7.1 s an edition [S5], beside a frame-audit phase of 10.9 to 19.4 s on the same previews [S6]; tasks 7.1 and 7.5 read the phase on the sample.
- **Release:** 0.38.0, a minor release after 0.37.1, with this Change marked **Breaking:** in the Changelog, then `preview-a-stretch`.

Owner: the engine's maintainer.

## Sources

Numbered as in the design.
