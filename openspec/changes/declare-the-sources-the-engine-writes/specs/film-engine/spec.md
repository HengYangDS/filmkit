## ADDED Requirements

### Requirement: The source check holds each source the engine writes to the form it writes

`filmkit check` SHALL ask `written`: each edition's script, cast and readings, and the release record, where they stand, SHALL hold the engine's bytes of the JSON object each holds: indented by two, non-ASCII characters as themselves, a final newline. Each finding of a file in another form SHALL name the file, its first line that differs, the declaration that `docs/film-layout.md` states and the command that writes it back, run in the film's folder. The question SHALL write nothing.

#### Scenario: Readings in another layout

- **WHEN** the sample's English readings hold on one line an array that the engine writes one item a line
- **THEN** `filmkit check --read-only` exits 1 and names under `written` that file, its first line that differs, the declaration in `.config/checks/format-selection/policy.toml` that the page states, and the command that writes it back

#### Scenario: Sources as the engine wrote them

- **WHEN** `filmkit edit` has written an edition's script, cast and readings, and `filmkit release` the release record
- **THEN** `written` finds nothing

#### Scenario: A release record that holds no object

- **WHEN** the release record does not parse as JSON, or holds `[]`
- **THEN** `written` names it once, with why it cannot be read as a JSON object

#### Scenario: The command writes the form back

- **WHEN** the command a finding names runs on the file it names
- **THEN** the file holds the engine's bytes of its value, and `written` finds nothing of it

## MODIFIED Requirements

### Requirement: One command checks a film's sources at once

`filmkit check` SHALL report at once every problem of the declaration as the loader reads it, every finding of the pinned source as supplied, every written source in another form, and, for every edition, every finding of the concept contract, the register, the readings, the caption terms, the references, the anchors and what the picture reads over its derived timeline. It SHALL refuse while one stands, reach its verdict where a script cannot be read, and name in a pass what it did not judge.

#### Scenario: Every finding at once

- **WHEN** the declaration names a missing cover and a thought holds 你们
- **THEN** one run names both and exits 1

#### Scenario: A picture that does not load

- **WHEN** an edition's composition throws as it loads and no question finds anything
- **THEN** the check reports that edition's picture reads as not judged and refuses nothing for them, exits 0, and its passing line names that edition's picture reads with the error

#### Scenario: Where no model is supplied

- **WHEN** `filmkit check --read-only` runs after `filmkit supply source`, where no speech model, browser or dictionary is supplied and no FFmpeg is installed
- **THEN** it runs to its verdict and writes no file

#### Scenario: A pass that judged everything

- **WHEN** every question judges and none finds anything
- **THEN** the passing line says that no question of the film's sources found anything

### Requirement: The loader names each misplaced, missing or retired file

The loader SHALL refuse each edition's file at an old place, with its destination and not as missing; each reference recording missing at its place; each file this release removes; an edition without its own pronunciation and a declaration without `[pronunciation]`; and each source it cannot read as the JSON object it holds, a pronunciation as JSON alone.

#### Scenario: A film that has not moved

- **WHEN** the declaration states `sources = "content"` for its Chinese edition, the Chinese script and cast stand in `content/`, the Chinese reference recording in `assets/audio/` and the Chinese cover without a code
- **THEN** one refusal at load names `editions.zh.sources` and each of those files with its destination

#### Scenario: A script at its old place

- **WHEN** the Chinese script stands at `content/film-script.json` and not at `content/zh/film-script.json`
- **THEN** the refusal names it with its destination, and not as missing

#### Scenario: A contract key removed without the split

- **WHEN** both scripts no longer declare `pronunciation_contract`, `content/voice-performance.json` still holds both languages and no edition holds `pronunciation.json`
- **THEN** the refusal names the common contract to split, each edition without its pronunciation and the declaration without `[pronunciation]`

#### Scenario: A reference the cast no longer names

- **WHEN** the Chinese cast no longer declares `reference_audio` and `assets/audio/zh/narration-reference.wav` does not exist
- **THEN** the refusal names the missing recording and its place

#### Scenario: A script that holds no object

- **WHEN** the English script holds `[]`, or does not parse as JSON
- **THEN** `filmkit check --read-only` names it once, under `declaration`, with why it cannot be read, and exits 1 with its verdict

#### Scenario: A cast or readings that hold no object

- **WHEN** the Chinese cast or the English readings hold `[]`
- **THEN** the check names that file once, under `declaration`, and `written` and `readings` name nothing of it

#### Scenario: A missing script

- **WHEN** the English script is missing
- **THEN** the check names it once, under `declaration`, as a missing file, and exits 1 with its verdict
