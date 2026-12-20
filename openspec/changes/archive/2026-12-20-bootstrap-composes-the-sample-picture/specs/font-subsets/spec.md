# font-subsets Delta

## MODIFIED Requirements

### Requirement: One verb cuts the declared subsets

`filmkit subset` SHALL cut each declared subset from its supplied whole font to the characters the film draws, with fontTools' subsetter at its defaults, recalculated bounds, OpenType's table order, the layout tables packed by fontTools alone and the whole font's time, and write it in place unless its bytes are unchanged. It SHALL report each subset's characters added and dropped, its bytes, its SHA-256 and whether it was written; `--dry-run` SHALL write nothing. It SHALL run as no node.

#### Scenario: A cut that drops a character, then one that adds it

- **WHEN** a thought of a copy of the sample loses the only use of a character and `filmkit subset` runs, and the thought then gains it back and the verb runs again from the same whole font
- **THEN** after the first cut each subset does not map the character and the report names it dropped, and after the second each maps it and the report names it added

#### Scenario: A film's steps

- **WHEN** a film declares its subsets, runs `filmkit supply`, builds its picture with `filmkit build compose-picture` and then runs `filmkit subset`
- **THEN** `filmkit check --read-only` finds nothing under `subsets`

#### Scenario: A film whose picture does not stand

- **WHEN** `filmkit subset` runs in a film whose composed picture does not stand
- **THEN** it exits 1 in one line that names the composed place and `filmkit build compose-picture`, and writes nothing

#### Scenario: The same cut again

- **WHEN** `filmkit subset` runs again with nothing changed
- **THEN** it writes no file and reports each subset not written, with the same SHA-256

#### Scenario: A dry run

- **WHEN** `filmkit subset --dry-run` runs where a cut would add a character
- **THEN** no file changes, and the report names the character

#### Scenario: HarfBuzz importable

- **WHEN** HarfBuzz's Python binding imports where the verb runs
- **THEN** the cut writes the bytes it writes without it

#### Scenario: What a cut keeps

- **WHEN** the verb cuts a subset to fewer characters of its whole font
- **THEN** every character it keeps has the outline and the advance it has in the whole font

#### Scenario: A whole font that is not supplied

- **WHEN** a declared whole font is absent from the tool cache, or holds other bytes than its pin
- **THEN** the verb exits 1 in one line that names the font and `filmkit supply`

#### Scenario: A character the whole font lacks

- **WHEN** the film draws a character that the whole font does not map
- **THEN** the verb exits 1 in one line that names the subset and the character, and writes nothing

#### Scenario: A later subset refused

- **WHEN** the verb would write the first subset and the second's whole font is absent
- **THEN** it exits 1 naming the second, and every subset stands as it stood

#### Scenario: A subset outside the declared fonts

- **WHEN** a subset's `font` is not among `[picture] fonts`
- **THEN** the verb exits 1 in one line that names it
