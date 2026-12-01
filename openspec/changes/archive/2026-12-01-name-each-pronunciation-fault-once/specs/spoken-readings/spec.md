## ADDED Requirements

### Requirement: An edition's pronunciation holds the form its readers read

Wherever an edition's pronunciation is read, the engine SHALL refuse it, naming the file and every fault at once, where it is no object, states no `normalization` list or states `sources`, `targets` or `embedded_names` as no list, or where a source's `id`, a target's `term` or an embedded name is empty or no text, a target's `kind` is no text, its `target_reading` is no text where stated or absent in a language read by pinyin, or a citation is neither a source's id nor a list of them.

#### Scenario: Two entries of another form

- **WHEN** the Chinese pronunciation holds a target without its reading and a source without its id
- **THEN** one refusal names both, with the file

#### Scenario: A pronunciation that states its normalization alone

- **WHEN** the English pronunciation states an empty normalization and no sources, targets or embedded names
- **THEN** it is read as holding none of them, and no refusal names it

#### Scenario: Targets stated as no list

- **WHEN** the English pronunciation states its `targets` as one object
- **THEN** the refusal names the file and `targets`

#### Scenario: A citation that is no source's id

- **WHEN** an English target cites the source as an object, `{"id": "cmudict"}`
- **THEN** the refusal names the file and that target's citation

### Requirement: A normalization rule holds the form narration applies

Wherever an edition's pronunciation is read, the engine SHALL refuse each normalization rule that lacks a `display` or a `spoken` form of one or more characters, is of a kind other than `homophone` or `name`, or is a homophone that does not respell two or more characters one for one, naming the file and the rule's place, with every other fault of the pronunciation, at once.

#### Scenario: A homophone that is not one for one

- **WHEN** a Chinese homophone rule respells 重建 as 虫
- **THEN** the readings check refuses before narration, naming the file and the rule's place

#### Scenario: A rule with an empty form

- **WHEN** an English name rule respells OpenSpec as an empty spoken form
- **THEN** the refusal names the file and the rule's place

#### Scenario: A rule without its spoken form

- **WHEN** an English rule states a display form and no spoken form
- **THEN** the refusal names the file and the rule's place

### Requirement: Each fault of an edition's pronunciation is named once

In `filmkit check`, a pronunciation that is missing or cannot be read as JSON SHALL be named once, under `declaration` alone; every other fault of a pronunciation SHALL be named once, under its own edition's `readings`; and the check SHALL reach its verdict, but for a target's `lexical_stress` of another inner form, which the stress check reads as before.

#### Scenario: A rule that is no object

- **WHEN** the Chinese pronunciation's normalization holds an entry that is no object
- **THEN** the question `readings` names `content/zh/pronunciation.json` and `normalization.0` once, under `zh`, the question `declaration` names nothing of it, and the check reaches its verdict

#### Scenario: A missing pronunciation

- **WHEN** `content/zh/pronunciation.json` does not exist
- **THEN** the question `declaration` names the missing file, and the question `readings` names nothing of it

#### Scenario: A pronunciation that is not JSON

- **WHEN** `content/zh/pronunciation.json` is not JSON
- **THEN** the question `declaration` names the file that cannot be read, the question `readings` names nothing of it, and the check reaches its verdict

#### Scenario: A pronunciation that cannot be opened

- **WHEN** a folder stands at `content/zh/pronunciation.json`, or a file that the check cannot open
- **THEN** the question `declaration` names it once, the question `readings` names nothing of it, and the check reaches its verdict

## MODIFIED Requirements

### Requirement: Every language speaks a declared term by its declared form

Before any speech model loads, the readings check SHALL refuse when a language's normalization in the pronunciation contract gives a declared term a spoken form other than the declared one, or none, naming the language, the term, the contract's form and the declared form, under that language's own edition alone.

#### Scenario: One spelling per language

- **WHEN** ETHOS is declared with the spoken form Eethos, and the contract normalizes it to Eethos in Chinese and to `Ethos` in English
- **THEN** the readings check refuses before narration and names English, ETHOS, `Ethos` and Eethos

#### Scenario: The same spoken form everywhere

- **WHEN** every language normalizes ETHOS to Eethos
- **THEN** the check passes

#### Scenario: A term that one edition's normalization does not give

- **WHEN** the film declares a term, and the Chinese normalization gives its spoken form and the English one does not
- **THEN** `filmkit check`'s question `readings` names `content/en/pronunciation.json` once, under `en`, and nothing under `zh`
