## MODIFIED Requirements

### Requirement: A cue's text is its typeset display copy

Each caption cue the engine writes into a timeline SHALL hold as its text its phrase as the segment's typeset text sets it, with no separate display copy, so a segment's cues join into its typeset narration. The segment's narration, thoughts and aligned words SHALL stay as the script and the aligner wrote them, and verification SHALL refuse a cue that holds a straight apostrophe or a straight double quotation mark.

#### Scenario: A contraction, a possessive and a quotation

- **WHEN** a segment reads They don't guess at the film's state. It says "Done. All tests pass."
- **THEN** its cues read They don’t guess at the film’s state. and It says “Done. All tests pass.”, at the times and with the subtitle lines they had before
- **AND** the segment's text and words are unchanged

#### Scenario: A timeline built before

- **WHEN** an English timeline's cue reads the film's data beside the display copy the film’s data
- **THEN** verification refuses it until `assemble` runs again and rewrites the cue as the film’s data

### Requirement: A value the chapter metadata cannot keep is refused

The engine SHALL refuse a film whose title, author, comment or chapter title ends in a backslash, before it writes the
edition's subtitle documents, naming the file that holds the value, the field and the value, and SHALL NOT change the
value: FFmpeg reads the line after such a value into it, whatever is written. It SHALL judge each chapter's title as
the chapter metadata would hold it.

#### Scenario: A title that ends in a backslash

- **WHEN** an edition whose title ends in a backslash is assembled
- **THEN** the assembly refuses in one line that names the script it read the title from, the field and the value, and the edition's timeline, receipt and documents stay as they were

#### Scenario: A chapter that returns

- **WHEN** a film's segments stand in the chapters a, b and a again, and the chapter title of the segment where a
  returns ends in a backslash
- **THEN** the engine refuses and names that segment's chapter title, the one the third chapter would be written with

#### Scenario: A script corrected after the assembly

- **WHEN** an edition's assembly refused a title that ends in a backslash, and its script is then corrected
- **THEN** `filmkit build` runs `assemble` again, and it passes

### Requirement: The caption record names the lines the times or a list decided

An edition's caption record SHALL list each caption sentence whose timed lines differ from the lines its phrasing chooses from the text alone, with both; every cue that ends at an enumeration mark inside a list, authored lines included; and each pair of cues left touching because two frames would put the earlier above its rate or under 4/5 s, with that bound. The assembly SHALL write them, and none SHALL refuse a build.

#### Scenario: A sentence the rate broke again

- **WHEN** the reading rate gives a sentence other lines than its phrasing chooses from the text
- **THEN** the edition's caption record lists the sentence with its lines from the text and its timed lines, and the assembly succeeds

#### Scenario: A list longer than a line

- **WHEN** a Chinese sentence's list is too long for any line within the limits to hold it whole
- **THEN** its lines end inside the list at the fewest places, and the edition's caption record lists each cue that ends there

#### Scenario: The same record from both commands

- **WHEN** an edition is assembled, and assembled again with nothing changed
- **THEN** the caption record holds the same three lists after each
