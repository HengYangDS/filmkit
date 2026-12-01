## ADDED Requirements

### Requirement: The sync audit judges each line and part of a name against its own words

The frame audit SHALL trace each painted text of a name beside its whole. The sync audit SHALL judge each line or part of a name at its own first legible frame against its own words, inside the exact occurrence its name was judged by, or as a name is matched where it has none, and `check-picture` SHALL refuse each one out of sync, naming it and its name. A part that begins its name or a " · " piece, holds fewer than two letters or digits, or is a " · " piece SHALL NOT be judged again.

#### Scenario: A second line before its words

- **WHEN** the name "every task requirement at least one" stands on two lines, both legible from 0.50 s, its first words said at 0.60 s and "at least one" at 3.00 s within the same clause
- **THEN** the audit judges the name in sync and the line "at least one" `ahead-in-clause` at 0.50 s against 3.00 s, and `check-picture` refuses it, naming the line and its name

#### Scenario: A line on its words

- **WHEN** the line "at least one" becomes legible at 2.90 s
- **THEN** the audit judges it in sync and `check-picture` names no finding of it

#### Scenario: The first line of a name

- **WHEN** a name's first line holds its first words and enters with the name
- **THEN** the audit judges the name once and no finding names the first line apart from it

#### Scenario: A part whose name is said in other words

- **WHEN** a name has no exact occurrence and its second line is legible 1.0 s before the nearest occurrence of its own words, within their clause
- **THEN** the audit judges the line in sync by that occurrence, as it judges a name

#### Scenario: A line that is also a part of its name

- **WHEN** the name "rules · records" paints "rules" from 1.00 s, on its words, and "records" on a line of its own from 3.95 s, its words said at 4.00 s within the clause "rules" opens
- **THEN** the sync report holds one row of "records", judged in sync at 3.95 s

### Requirement: Each " · " piece enters with its own texts, and a line or part of it is judged inside its words

The sync audit SHALL take a " · " piece as legible in the frames of a text with a piece that is it or, being none of the name's, overlaps it by letters or digits at its first place in the name. It SHALL judge a line or part inside the exact occurrence that its piece, the first holding it, was judged by, at the place whose words start nearest its first legible frame; where those words start over 8 s away, or the piece took none, as a name is matched. A name without " · " is its own one piece.

#### Scenario: A piece whose letters stand inside a later one

- **WHEN** the name "data · metadata" paints "data" from 1.00 s, on its words, and "metadata" on a line of its own from 4.00 s, on its words
- **THEN** the audit judges "data" in sync at 1.00 s and "metadata" in sync at 4.00 s, each at its own first legible frame

#### Scenario: A line that holds one piece and opens the next

- **WHEN** the name "rules · every record kept" paints "rules · every" from 1.00 s and "record kept" from 5.60 s, and its piece "every record kept" is said from 5.90 s in a clause that opens at 5.50 s
- **THEN** the audit judges that piece `before-clause` at 1.00 s, where its first word stands, and `check-picture` refuses it

#### Scenario: A line of a piece whose words are said nearer elsewhere

- **WHEN** the name "rules · every record kept" paints "record kept" on a line of its own from 3.00 s, the piece "every record kept" is said from 5.90 s in a clause that opens at 5.50 s, and "record kept" alone at 2.00 s in an earlier clause
- **THEN** the audit judges the line `before-clause` against its words in the piece, at 6.30 s, and `check-picture` refuses it

#### Scenario: A part whose letters stand twice in its name

- **WHEN** the name "one step then step two" paints "step" from 2.25 s, and its two steps are said at 1.30 s and 2.30 s
- **THEN** the audit judges the part in sync against 2.30 s

### Requirement: A film declares the lead of a name over its words

`[picture.sync]` in `content/film.toml` MAY declare `lead`, over 0 and at most 8 seconds; a film that declares none SHALL have 1.5 s. The sync audit SHALL judge each name and part first by its clause, as `before-clause` when it is legible more than 0.3 s before the clause opens, whatever the lead; then as `ahead-in-clause` when it is legible more than the lead ahead of its words within the clause; then as `after-words` when it is legible more than 0.5 s after its words end.

#### Scenario: A film that declares no lead

- **WHEN** a part is legible 1.2 s ahead of its words within their clause and the film declares no `[picture.sync]`
- **THEN** the audit judges it in sync

#### Scenario: A declared lead

- **WHEN** the film declares `lead = 0.3` and a part is legible 0.5 s ahead of its words within their clause
- **THEN** the audit judges it `ahead-in-clause` and `check-picture` refuses it

#### Scenario: A part before its clause at any lead

- **WHEN** the film declares `lead = 8` and a part is legible 1.2 s before the clause that speaks it opens
- **THEN** the audit judges it `before-clause` and `check-picture` refuses it

#### Scenario: A lead out of bounds

- **WHEN** the film declares `lead = 0` or `lead = 9`
- **THEN** the loader refuses the declaration, naming `picture.sync.lead`

### Requirement: Speech over a thin picture is refused by its marks and by a declared lit floor

`check-picture` SHALL refuse speech over a thin picture: each run over 0.1 s of a scene's speech over frames holding fewer than three firm marks of all scenes, as the frame audit reports it, and, in a film that declares `[picture.lit]`, each run of `seconds` or more of one thought's speech through which the uncaptioned stage's lit cells over the content band stay under `least` of the band's cells, as the mass audit reports it with its thought, span and fewest cells.

#### Scenario: Speech over two firm marks

- **WHEN** a scene is spoken for 0.2 s over frames holding two firm marks
- **THEN** the frame audit reports a run of speech over a thin picture and `check-picture` refuses it

#### Scenario: A clause over one word and a line

- **WHEN** the film declares `least = 0.007` and `seconds = 2`, and through 2.75 s of thought 28.5's speech the stage holds 600 lit cells of the band's 96,000
- **THEN** the mass audit reports one run of 28.5 with its span and 600 cells, and `check-picture` refuses it

#### Scenario: A short dip

- **WHEN** the stage holds 600 lit cells for 1.75 s of a thought's speech
- **THEN** the mass audit reports no run of it

#### Scenario: A pause between thoughts

- **WHEN** the stage holds 600 lit cells for 1.5 s at a thought's end and 1.0 s at the next thought's start, a thought pause between them
- **THEN** the mass audit reports no run of either

#### Scenario: A film without a floor

- **WHEN** the film declares no `[picture.lit]`, whatever `FILMKIT_LIT` the shell sets
- **THEN** the mass audit reports no run of a thought's speech, and `check-picture` judges the frame audit's runs alone

### Requirement: A film declares its lit floor and the thoughts it keeps

`[picture.lit]` SHALL declare both `least`, over 0 and under 1, and `seconds`, over 0. `check-picture` SHALL record without refusing, with its reason, each run of the mass audit whose thought one of `[[picture.lit.exceptions]]` names with its edition and a reason, SHALL refuse an exception that no run of its edition matches over the whole timeline, and SHALL record such an exception as unmatched over a preview's stretch.

#### Scenario: A thought the film keeps

- **WHEN** the mass audit reports a run of zh 28.5 and an exception names zh 28.5 with a reason
- **THEN** `check-picture` records the run with the reason and refuses nothing for it

#### Scenario: A stale exception

- **WHEN** an exception names zh 24.9 and the mass audit reports no run of it over the whole timeline
- **THEN** `check-picture` refuses the exception as stale

#### Scenario: An exception outside a preview's stretch

- **WHEN** a preview of chapters 1 to 5 is checked and an exception names zh 24.9
- **THEN** the preview's record lists the exception as unmatched and refuses nothing for it

#### Scenario: A floor out of bounds

- **WHEN** the film declares `least = 0`, `least = 1`, `seconds = 0`, or `least` without `seconds`
- **THEN** the loader refuses the declaration, naming the field

#### Scenario: Two exceptions of one thought

- **WHEN** the declaration names zh 28.5 in two exceptions
- **THEN** the loader refuses the declaration

## MODIFIED Requirements

### Requirement: Each run the audits keep by its length lasts by its samples

Each run the audits keep by its length SHALL last a limit when it holds as many samples as the limit makes at the audit's step, SHALL run longer than a limit when it holds more, and SHALL end at a sample of another key and at a gap of one sample. These runs are the space reading's pairs at rest; the frame audit's balance, sparse, vertical, text-layout, empty, blank, bare, dim and thin runs and its underfilled containers; and the mass audit's mass runs and its runs under a declared lit floor.

#### Scenario: A still state of exactly 2 seconds

- **WHEN** a scene's lit box stands still 60 px right of centre for exactly 60 frames at the gate's step of 0.0333333 s and is then centred
- **THEN** the frame audit reports one settled run for that scene

#### Scenario: A sample the audit could not draw

- **WHEN** a scene's lit box stands 500 px left of centre for 0.4 seconds, the frame audit cannot draw the next sample, and the box stands 500 px left for 0.4 seconds more
- **THEN** the frame audit reports no far run

#### Scenario: Speech over an empty picture for exactly its limit

- **WHEN** a scene is spoken over frames holding fewer than two of its firm marks and words for exactly 15 frames at the gate's step, 0.5 seconds
- **THEN** the frame audit reports no speech over an empty picture for that scene, and reports it when the frames are 16

#### Scenario: A pair at rest for exactly 1 second

- **WHEN** a film declares `row = 1.75` and two names of a 24.6 px face stand level 15.8 px apart at rest for exactly 30 frames at the gate's step
- **THEN** the report holds the `row` pair

#### Scenario: A thought under a lit floor for exactly its seconds

- **WHEN** a film declares `least = 0.007` and `seconds = 2`, and a thought's stage holds 600 lit cells for exactly 8 samples at the mass audit's step of 0.25 s
- **THEN** the mass audit reports one run of that thought, and reports none when the samples are 7

### Requirement: The picture gate refuses a picture whose content stands off centre

`check-picture` SHALL refuse each off-centre run of the mass audit and each vertical run of the frame audit, naming its scene, span and offset. The mass audit's summary of each scene SHALL refuse nothing, and its runs under a declared lit floor SHALL be judged as speech over a thin picture.

#### Scenario: A mass run refuses

- **WHEN** the mass audit reports an off-centre run and no audit reports another gated finding
- **THEN** `check-picture` writes a refused record that names the run and exits with a refusal

#### Scenario: A vertical run refuses

- **WHEN** the frame audit reports a vertical run
- **THEN** `check-picture` writes a refused record that names it and exits with a refusal

#### Scenario: A summary alone

- **WHEN** a scene's mass stands 60 px left at its median, no run is reported and no other finding exists
- **THEN** `check-picture` passes and its record binds the mass report that states the median
