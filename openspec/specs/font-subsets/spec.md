# font-subsets Specification

## Purpose

How a film declares its font subsets and their whole fonts, which characters the subsets map, where the whole fonts come from, how the engine cuts the subsets and how its check holds them.

## Requirements

### Requirement: A film declares each subset with its whole font

A film SHALL declare each font subset as a table of `[[picture.subsets]]` with `font`, a path among `[picture] fonts`, and `whole`, the whole font's `https` address, its size in bytes and its SHA-256. The engine SHALL cut and ask of the declared subsets alone, and a film that declares none SHALL have nothing cut and nothing asked.

#### Scenario: The sample's subsets

- **WHEN** the sample declares its two Chinese subsets with the whole fonts of Noto Sans CJK SC 2.004 at the release tag
- **THEN** the declaration loads, and `filmkit check` asks `subsets` of both

#### Scenario: A whole font without its pin

- **WHEN** a table of `[[picture.subsets]]` gives `whole` without `sha256`, or with an address that is not `https`
- **THEN** the loader refuses the declaration in one line that names the field

#### Scenario: A film that declares no subset

- **WHEN** a film declares no `[[picture.subsets]]`
- **THEN** `filmkit subset` reports no entry and writes nothing, and the check's `subsets` finds nothing

### Requirement: The characters a film draws are read by one rule

The characters a film draws SHALL be every character of the composition the engine composed for the film, the ten digits and every character of every string of each edition's script as the picture sets it, line breaks and tabs aside. The cut, the check's question `subsets` and the engine's tests SHALL read this one rule.

#### Scenario: Quotation marks as the picture sets them

- **WHEN** a thought holds a quotation in straight double quotes
- **THEN** the characters drawn hold the left and right double quotation marks that the picture sets in their place

#### Scenario: The composition's own words

- **WHEN** a film's module under `picture/film/` holds a label whose characters no script holds, and the engine composes it
- **THEN** the characters drawn hold them

#### Scenario: The numbers the composition computes

- **WHEN** the composition computes the number of a step it draws, and its text writes one digit alone
- **THEN** the characters drawn hold the ten digits

### Requirement: The supply places each declared whole font

`filmkit supply` SHALL download each declared whole font into the tool cache below its SHA-256, check its size and SHA-256 before it moves the file into its place, and keep a file in place that holds the pin. The download SHALL send no credential and ask nothing, and a failed download SHALL be refused in one line that names the address and the place. No whole font SHALL be tracked.

#### Scenario: Placed, then kept

- **WHEN** `filmkit supply` runs twice for a copy of the sample whose whole font is a stand-in served on the loopback address
- **THEN** the first run places it and reports it, and the second reports it kept without a download

#### Scenario: Other bytes

- **WHEN** the address serves bytes of another SHA-256
- **THEN** the supply exits 1 in one line that names the address and the place, and nothing stands at the place

#### Scenario: A refused download

- **WHEN** the address answers 404, or 401 to a request that carries no credential
- **THEN** the supply exits 1 in one line that names the address and the place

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

### Requirement: The check refuses a subset that lacks a drawn character

`filmkit check` SHALL ask the question `subsets`: each declared subset that is not among `[picture] fonts`, and each that does not map a character the film draws, SHALL be a finding that names the subset and those characters. The question SHALL read the tracked subsets alone and need no whole font, and SHALL be marked not asked where the declaration does not load.

#### Scenario: A character a subset lacks

- **WHEN** a thought of a copy of the sample gains a character that its subsets do not map
- **THEN** `filmkit check` exits 1 with a finding of `subsets` for each subset, naming the character

#### Scenario: A subset outside the declared fonts

- **WHEN** a declared subset's `font` is not among `[picture] fonts`
- **THEN** the check refuses with a finding of `subsets` that names it, and its node binds the subsets among the fonts alone

#### Scenario: The sample

- **WHEN** `filmkit check` runs on the sample where no whole font is supplied
- **THEN** `subsets` is asked and finds nothing

#### Scenario: A character mapped and no longer drawn

- **WHEN** a subset maps a character that the film no longer draws
- **THEN** the check finds nothing of it
