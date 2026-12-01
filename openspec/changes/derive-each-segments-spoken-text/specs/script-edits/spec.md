## MODIFIED Requirements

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
