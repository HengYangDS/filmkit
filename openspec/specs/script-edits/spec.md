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
- **THEN** the segment authors `first` and `second` in place of `line`, and its text and spoken text stay as they were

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
