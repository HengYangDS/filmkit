# script-edits Specification

## Purpose

Enter the words the owner approved into a film by the engine's one edit verb, from the bytes put to him, and keep every source that binds the edited words consistent with them: an edition's texts outside its narration, a segment's authored caption lines and the readings keyed by offset.

## Requirements

### Requirement: An edit enters the rows of the sheets put to the owner

`filmkit edit --sheets FILE` SHALL derive its edits from the sheets that the film's table names, each bound by its SHA-256, and from the film's current texts alone, applying each row's proposed pieces in place of its current pieces at the places the table gives it. It SHALL report every refusal of the derivation at once and write no file on a refusal; `--dry-run` SHALL report the derived edits and write nothing.

#### Scenario: A row enters its thought

- **WHEN** a sheet's table that names the edition `en` holds the row `01.1` with the current cell `This short film **shows** how a film is rebuilt from its sources.` and the proposed cell `This short film **explains** how a film is rebuilt from its sources.`, and the English thought 01.1 says the current sentence
- **THEN** the edit writes 01.1 with `explains` in place of `shows`, every other character of the thought kept

#### Scenario: Pieces between ellipses

- **WHEN** a row's current cell opens with `……` and holds two sentences parted by `……`, and its proposed cell two
- **THEN** the empty piece before the first ellipsis is dropped; the first current sentence is found once in the place's text and the second once in the text after it, and each is exchanged for its proposed sentence; with three proposed sentences the row is refused

#### Scenario: A sheet whose bytes changed

- **WHEN** a sheet's bytes differ from the SHA-256 the table states for it
- **THEN** the edit refuses, naming the sheet and both digests, and writes no file

#### Scenario: Words that are not the film's

- **WHEN** a row's current piece stands nowhere in its place's text, or stands there twice, and another row of the run is refused too
- **THEN** both refusals are reported, each naming the sheet, the row and the piece, and no file is written

#### Scenario: Every row placed or left

- **WHEN** a table holds a row whose first cell names no thought of the table's edition and that the table neither places, holds to lines nor leaves, or the table places a first cell that no row carries
- **THEN** the edit refuses, naming the row or the name

#### Scenario: A row of a segment's caption lines

- **WHEN** the table holds a row under `lines` for the English segment 03, and one of its proposed pieces stands within none of that segment's lines after the run
- **THEN** the edit refuses, naming the row and the piece; with each piece within exactly one line, the row changes no text and the run applies

#### Scenario: Sheets in their order

- **WHEN** the second sheet's row shows as current the words that the first sheet's row proposed for the same thought
- **THEN** its piece is found in the first sheet's result, and the thought is written once with both changes

#### Scenario: A choice outside the tables

- **WHEN** the table's quoted entry gives a place, a current and a proposed text, and the proposed text stands nowhere in its sheet
- **THEN** the edit refuses, naming the entry; with both texts in the sheet, the current text is exchanged for the proposed one

#### Scenario: A table that cannot be read as rows

- **WHEN** a table holds `lines` and states no `edition`, and a row under its heading holds two cells
- **THEN** the edit refuses, naming the table and the key `edition`, and the row by its line, and writes no file

### Requirement: A row keeps the anchors whose words it leaves

`filmkit edit --sheets` SHALL keep each anchor of a thought that a row changes on its words where one map of the segment's former text to its new carries them unchanged, as a replacement keeps it, and SHALL report no change of that anchor. An anchor whose words a row changes SHALL move by a rewrite's rule or be refused, the refusal naming the anchor and `filmkit edit --edits`.

#### Scenario: A word changed beside an anchor

- **WHEN** a row changes `draws` to `paints` in the English thought 01.2, whose anchor `voice` marks `narrator` inside `narrator's`
- **THEN** the edit writes 01.2 with `paints`, every mark of the thought kept on its words, and the segment's entry names no anchor

#### Scenario: An anchor's words changed

- **WHEN** a row changes `a film` to `the film` in the English thought 01.1, whose anchor `film` marks `a film`, and the new thoughts say `a film` nowhere
- **THEN** the edit refuses, naming `film`, its words and `filmkit edit --edits`, and writes no file

### Requirement: An edit reaches an edition's texts outside its narration

An edits file's `text` edits SHALL replace a phrase that stands exactly once in an edition's title, a chapter's or a segment's title, the release's synopsis, comment or description, or the player summary, each named as the concept check names it, from one list of these places that the check and the edit read. The declaration SHALL be written in its text, every other byte kept, or the edit SHALL refuse. The report's `texts` SHALL name each place changed, before and after.

#### Scenario: A segment's title

- **WHEN** an edits file holds the `text` edit `["02 title", "soundtrack", "sound"]` for `en`
- **THEN** the English script's segment 02 is titled `Narration, sound and captions`, the report's `texts` names the title before and after, and no thought, retake or anchor of the edition changes

#### Scenario: The player summary in the declaration

- **WHEN** an edits file holds a `text` edit of `player summary` for `en`
- **THEN** the declaration's `[editions.en]` summary holds the new phrase, every other byte of the declaration, its comments among them, stands as before, and the declaration loads with that one value changed

#### Scenario: A place an edition does not hold

- **WHEN** an edits file names the place `02 subtitle`
- **THEN** the edit refuses, naming the place, and writes no file

#### Scenario: One list for the check and the edit

- **WHEN** the concept check gathers an edition's places
- **THEN** every place outside the thoughts and caption terms that it names is one the `text` edit takes, and none other

### Requirement: An edit carries a segment's authored caption lines

When an edit changes the text of a segment that authors its caption lines, each break between two lines SHALL move with the words around it, and the carried lines SHALL pass the language's caption rules or the edit SHALL refuse, naming the segment and the line. An edits file's `captions` edits SHALL re-break a run of a segment's lines after the carry, under the same rules. The segment's entry in the report SHALL name each line carried, joined or re-broken.

#### Scenario: Words changed inside lines

- **WHEN** a thought of an English segment whose lines break after `sources, ` and after `voice, ` changes `the script` to `its script` and `the narrator's` to `its narrator's`
- **THEN** the lines break after `sources, ` and after `voice, `, hold the new words, and the segment's entry names the two lines carried

#### Scenario: A line replaced whole

- **WHEN** an edit replaces the whole sentence of a line by another sentence
- **THEN** the new sentence is a line of its own, the breaks on either side kept

#### Scenario: A break inside a change

- **WHEN** a change holds a break inside it, and the two lines joined there are longer than the language's limit
- **THEN** the edit refuses, naming the segment and the joined line; with a `captions` edit in the same edits file that re-breaks that joined line within the limit, the edit applies and writes the re-broken lines

#### Scenario: A re-break of an unchanged segment

- **WHEN** an edits file holds the `captions` edit `["03", [line], [first, second]]`, where `first` and `second` join to `line` and its segment's text does not change
- **THEN** the segment authors `first` and `second` in place of `line`, and its text stays as it was

#### Scenario: A re-break that changes the words

- **WHEN** a `captions` edit's new lines join to other characters than the run they replace
- **THEN** the edit refuses, naming the segment, and writes no file

### Requirement: An edit carries the readings keyed by offset

When an edit changes a segment's text, each part-of-speech reading of the edition's readings keyed by an offset in that segment SHALL move to its word's offset in the new text where the word stands unchanged, and SHALL be released where the edit changes or removes the word. The segment's entry in the report SHALL name each reading moved and released, and each occurrence of a heteronym target of the listening plan that no reading names.

#### Scenario: A reading moved

- **WHEN** an edit adds 21 characters before the heteronym `recording` that the English readings key at `01:105`
- **THEN** the readings key it at `01:126` with its part of speech, and the segment's entry names the move

#### Scenario: A reading released

- **WHEN** an edit replaces the word that a reading keys
- **THEN** the readings no longer hold that key, and the segment's entry names it released

#### Scenario: An occurrence to record

- **WHEN** an edit adds an occurrence of a word that the listening plan reads as a heteronym target
- **THEN** the segment's entry names its offset to record, and the readings by a word stand as before

#### Scenario: A segment without lines or readings

- **WHEN** an edit changes a segment that authors no caption lines and in which no reading keys an offset and no occurrence is to record
- **THEN** its entry names its thoughts and retakes, and anchors where it holds them, and holds no `caption_lines` or `readings`

### Requirement: An edit binds an edition's reference recording

A `reference` edit, one per edition, SHALL bind an edition's reference from a record stating its SHA-256, transcript, derivation and any treatment, chained from the film's identity recording where the film holds one, and a recording of that digest, each path in or outside the film's root, or refuse. It SHALL write the recording at its place and those keys into the cast.

#### Scenario: A voice bound from another film's cast

- **WHEN** an edits file binds the Chinese reference from another film's cast, outside the film's root, and the recording that cast names by its digest
- **THEN** the Chinese recording at its place holds that digest, the cast states that film's digest, transcript, treatment and derivation with every other key it held, it holds no retake, and the report names the record and the recording by path and SHA-256

#### Scenario: A film that holds the identity recording only by a citation

- **WHEN** both casts' derivations cite `assets/audio/narrator-identity.wav`, no file stands there, and the record's chain starts there or the record cites no recording outside the editions' references
- **THEN** the edit refuses in one line that names that place and each cast with what it cites, as `filmkit check` refuses at `references`, and writes no file

#### Scenario: Two bindings of one edition

- **WHEN** an edits file lists two `reference` entries for the Chinese edition
- **THEN** the edit refuses in one line that names the edition, and writes no file

#### Scenario: A recording that is not the record's

- **WHEN** the recording's bytes differ from the record's `reference_sha256`
- **THEN** the edit refuses, naming both digests, and writes no file

### Requirement: A binding that changes the voice releases the cast's retakes

Where a `reference` edit changes the cast's digest, transcript or treatment, it SHALL release every retake that the edition's other edits and its release of retakes leave, naming each under `released_retakes` with its seed, null where it states none, and name the edition's hearings and term references; where all three stand, it SHALL write the derivation alone and keep those retakes. A retake that the release of retakes released SHALL be named in its segment's `retakes_released` alone.

#### Scenario: The same voice with its chain

- **WHEN** the record states the cast's present digest, transcript and treatment and a derivation that differs
- **THEN** the cast's derivation is written, every retake is kept, and the report names no hearing or term reference

#### Scenario: Another treatment

- **WHEN** the record states the cast's present digest and transcript and another treatment
- **THEN** the cast states the record's treatment, every retake of the cast is released, and the report's `released_retakes` names each with its seed, null where it states none

#### Scenario: What the new voice replaces

- **WHEN** the binding changes the Chinese voice, the film records the owner's hearing of a Chinese take, and the Chinese edition declares a term reference
- **THEN** the report names the hearing, the term reference and, under `released_retakes`, each released retake with its seed

#### Scenario: A dry run

- **WHEN** the same binding runs with `--dry-run`
- **THEN** it reports the same and writes nothing

#### Scenario: The same voice over a run-on that no longer follows

- **WHEN** the Chinese cast holds a retake of 01.1 whose run-on is not what 01.2 says and a retake of 04.1, and the record states the cast's present digest, transcript and treatment
- **THEN** 01.1's retake is released and named under segment 01's `retakes_released`, 04.1's is kept, and `released_retakes` names none

#### Scenario: Another treatment over a run-on that no longer follows

- **WHEN** the record binding the same cast states another treatment
- **THEN** 01.1's retake is named under segment 01's `retakes_released` alone and 04.1's under `released_retakes` alone, with its seed, and the cast keeps no retake

### Requirement: An edit refuses a record that cites a recording the film does not hold

A `reference` edit SHALL refuse, in one line that names the record and the path, a record whose derivation cites a recording other than the identity recording and the editions' references, as the loader refuses a cast that cites one, and one that cites the identity recording where the film holds none, since the film would then hold it only by that citation, which `filmkit check` refuses.

#### Scenario: A record that cites another recording

- **WHEN** a step of the record's derivation names `assets/audio/narration-reference.wav` in its prose
- **THEN** the edit refuses in one line that names the record and that path, and writes no file

#### Scenario: A record that cites the identity recording where the film holds none

- **WHEN** the record's chain starts at `assets/audio/narrator-identity.wav` and the film holds none: no file stands there and no cast's derivation cites it
- **THEN** the edit refuses in one line that names the record and that place, and writes no file

### Requirement: An edit releases a retake that no longer binds its thought's speech

After an edition's edits, `filmkit edit` SHALL release every retake of a segment the edited script holds that no longer binds its thought's speech there through the current pronunciation, by the one rule that names such a retake, and name each under its segment's `retakes_released`, a segment no edit changed among them. It SHALL NOT read a retake of a segment the script lacks. Every other retake SHALL be kept; a dry run SHALL report the same and write nothing.

#### Scenario: A neighbour in the same segment

- **WHEN** the Chinese cast holds a retake of 03.6 that reads on into 03.7, and a sheets run rewrites 03.7 and leaves 03.6
- **THEN** the cast is written without 03.6's retake, and segment 03's entry names it under `retakes_released`

#### Scenario: A neighbour across a segment's end

- **WHEN** a retake of 03.2, the last thought of segment 03, reads on into 04.1, and an edit replaces a phrase of 04.1
- **THEN** the cast is written without 03.2's retake, and the report holds an entry of segment 03, whose thoughts did not change, naming it under `retakes_released`

#### Scenario: Words that still follow

- **WHEN** an edit changes 01.2 alone, and a retake of 03.2 reads on into 04.1
- **THEN** 03.2's retake is kept with its run-on, and no entry of segment 03 is written

#### Scenario: A run-on that an earlier edit left

- **WHEN** a retake of 05.7 reads on into words that 06.1 no longer says, and an edit changes another thought of the edition
- **THEN** 05.7's retake is released and named under its segment's `retakes_released`

#### Scenario: A retaken thought left last

- **WHEN** a retake of the last segment's first thought reads on into its second, and an edit rewrites that segment to its first thought alone
- **THEN** the retake, which no thought now follows, is released and named under its segment's `retakes_released`

#### Scenario: A run-on in no run-on's form

- **WHEN** a retake of 03.2 reads on into the words of 04.1 with its cut at sample 0, and an edit changes 01.2 alone
- **THEN** 03.2's retake is released and named under segment 03's `retakes_released`

#### Scenario: A segment the script does not hold

- **WHEN** the cast holds a run-on retake of a segment 09 that the script does not hold, and an edit changes 01.2 alone
- **THEN** that retake is kept as it stands, and no entry of segment 09 is written

#### Scenario: A dry run

- **WHEN** an edit given with `--edits` and `--dry-run` replaces a phrase of 03.2, into which a retake of 03.1 reads on
- **THEN** it reports segment 03's entry naming 03.1's retake under `retakes_released` and writes nothing, and the same edit without `--dry-run` reports the same

#### Scenario: A pronunciation that respelled a retaken thought

- **WHEN** the English pronunciation gains a rule that respells a word of 02.3, whose retake records the spoken text 02.3 had before, and an edit changes 01.1 alone
- **THEN** the cast is written without 02.3's retake, and the report holds an entry of segment 02, whose thoughts did not change, naming it under `retakes_released`; the same edit with `--dry-run` reports the same and writes nothing

### Requirement: An edit keeps each retake on its own thought or releases it

When an edit changes a segment's plain thoughts, each retake that binds its own thought's text SHALL stay on that thought while the edit leaves that text: where the segment keeps its number of thoughts, the thought at the same index; otherwise one before the first changed thought or after the last, its index moved by the thoughts added or removed. Any other retake SHALL move to the one thought the edit wrote that says its exact text where no other retake moves too; the rest SHALL be released.

#### Scenario: One of two retaken thoughts of one text edited

- **WHEN** segment 05 says `甲句。` in both its thoughts, each with a retake of its own, and an edit replaces a phrase of 05.1
- **THEN** 05.2 keeps its retake, and 05.1's is released

#### Scenario: The other of them edited

- **WHEN** the same edit replaces a phrase of 05.2 instead
- **THEN** 05.1 keeps its own retake, 05.2's is released, and no retake moves onto 05.1

#### Scenario: Another thought of the segment edited

- **WHEN** a segment says one text in its first two thoughts, each retaken, and an edit replaces a phrase of its third
- **THEN** both retakes stay on their thoughts, and none is released

#### Scenario: A split before them

- **WHEN** a segment's second and third thoughts say one text, each retaken, and an edit splits its first thought in two
- **THEN** the two retakes move to its third and fourth thoughts

#### Scenario: A rewrite around one of them

- **WHEN** a rewrite of a segment that says one text in its first two thoughts, each retaken, changes its first and third thoughts and keeps its second, as a sheets run that changes those two thoughts gives it
- **THEN** the second thought keeps its retake, and the first's is released

#### Scenario: Two retakes that would move to one thought

- **WHEN** a rewrite of a segment that says one text in its first two thoughts, each retaken, changes all three of its thoughts and says that text once, in its third
- **THEN** both retakes are released, and neither moves

#### Scenario: A rewrite that swaps two thoughts

- **WHEN** a rewrite swaps a segment's first two thoughts, each retaken and each saying a text of its own, and keeps its third, also retaken
- **THEN** each of the two retakes moves with its text to the other's index, the third stays, and none is released

#### Scenario: Every text said once

- **WHEN** each thought of a segment, each retaken, says a text of its own before the edit and after it, and an edit replaces a phrase of its first thought
- **THEN** the first thought's retake is released, and every other retake stays on its thought

### Requirement: An edit names each retake once

The report of an edit SHALL name each retake of a segment whose thoughts the edit changes once in the segment's entry: a kept retake under `retakes_moved` by its index after the edit, a released retake under `retakes_released` by its own index before the edit. A kept retake that the release of retakes that no longer bind their thought's speech then releases SHALL be named once, under `retakes_released` by its index before the edit, however alike two retakes are.

#### Scenario: The reproduction's report

- **WHEN** segment 05 says `甲句。` in both its thoughts, each with a retake of its own, and an edit replaces a phrase of 05.1
- **THEN** segment 05's entry names 05.2's retake under `retakes_moved` and 05.1's under `retakes_released`, each once, and the cast holds 05.2's alone

#### Scenario: Two retakes alike in every field

- **WHEN** a segment's two thoughts say one text, their retakes are alike in every field and record a spoken text that their thoughts no longer have, and an edit replaces a phrase of one of the segment's thoughts
- **THEN** both retakes are released, and the segment's entry names each once under `retakes_released`, by its own index before the edit

### Requirement: An edit reports the picture words it leaves behind

`filmkit edit`, on a dry run too, SHALL add `picture_words` to each changed segment's entry where any stands: each quoted one-line string of the film's picture modules below `picture/` whose units the old text says in sequence and the new text does not, each with its module, line and phrase. The report SHALL refuse nothing.

#### Scenario: A phrase left behind

- **WHEN** a picture module quotes `what the film says` and an edit replaces `says` in that segment with `shows`
- **THEN** the segment's entry lists the phrase with its module and line

#### Scenario: A phrase the new text still says

- **WHEN** the changed text still says the quoted phrase's units in sequence
- **THEN** the segment's entry names none of it

#### Scenario: A phrase the old text never said

- **WHEN** a picture module quotes a phrase the segment's old text did not say
- **THEN** the segment's entry names none of it

### Requirement: A picture word left behind is matched at word edges and outside comments

A quoted string SHALL be read from the picture's `.js`, `.mjs` and `.html` files outside comments and installed packages, its escapes resolved, and matched at word edges where the edition's language spaces words. A string of fewer than two units, or one token without a space or a Han character, SHALL be left out.

#### Scenario: A short string

- **WHEN** a picture module holds a string of fewer than two units, or one ASCII token without a Han character, that the old text said and the new text does not
- **THEN** the segment's entry names none of it

#### Scenario: Units inside longer words

- **WHEN** an English phrase's units stand only inside longer words of the old text
- **THEN** the segment's entry names none of it

#### Scenario: A phrase in a comment

- **WHEN** a picture module holds the phrase in a JavaScript or HTML comment
- **THEN** the segment's entry names none of it
