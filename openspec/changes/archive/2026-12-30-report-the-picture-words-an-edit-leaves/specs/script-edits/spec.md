## ADDED Requirements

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
