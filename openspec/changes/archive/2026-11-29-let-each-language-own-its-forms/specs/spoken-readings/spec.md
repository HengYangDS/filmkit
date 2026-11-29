## RENAMED Requirements

- FROM: `### Requirement: Every watched Chinese character resolves to a declared reading`
- TO: `### Requirement: Every watched character resolves to a declared reading`

## MODIFIED Requirements

### Requirement: Every watched character resolves to a declared reading

For a pronunciation contract of schema version 2, in each edition whose language declares the reading check `pinyin-readings`, every occurrence in the narration of a character on the watch list that the language's declaration holds for that check SHALL resolve to the reading of the longest declared word that covers it. An occurrence that does not resolve SHALL be refused with its segment, thought, position and surrounding text, and all such occurrences SHALL be reported together.

#### Scenario: An undeclared single character

- **WHEN** 还 occurs outside every declared word and the film does not declare 还
- **THEN** the check refuses and names the segment, thought, position and the text around it

#### Scenario: A version 1 contract

- **WHEN** the pronunciation contract declares schema version 1
- **THEN** the readings check does not apply and narration proceeds as before

#### Scenario: A test language's own watch list

- **WHEN** the engine's tests declare `xa` with Chinese's values but a watch list without 还, and an `xa` thought says 还 outside every declared word
- **THEN** the check accepts the `xa` thought, while a Chinese thought that says 还 so is refused

### Requirement: Every name has one declared spoken form

For a pronunciation contract of schema version 2, every narration word of a script that the edition's language reads as another language SHALL be declared among its pronunciation's embedded names, and every narration word of a script that the language writes, written with two or more capital letters, SHALL be declared among its targets.

#### Scenario: An undeclared name in the Chinese narration

- **WHEN** the Chinese narration says ETHOS and no embedded name of the Chinese pronunciation declares it
- **THEN** the check refuses and names the word and its segments

#### Scenario: An undeclared name in the English narration

- **WHEN** the English narration says OpenSpec and no English target declares it
- **THEN** the check refuses and names the word and its segments

## ADDED Requirements

### Requirement: A pronunciation names its names and its name rules by what they hold

An edition's pronunciation SHALL state the names it says in a script its language reads as another language as `embedded_names`, and a normalization rule that respells a name as a whole word, in any letter case, SHALL be of kind `name`. The loader SHALL refuse a pronunciation that states `embedded_english_targets`, naming `embedded_names` as what to write instead.

#### Scenario: A pronunciation's embedded names

- **WHEN** the Chinese pronunciation's `embedded_names` lists ETHOS and the Chinese narration says ETHOS
- **THEN** the readings check accepts the name

#### Scenario: The former key

- **WHEN** the Chinese pronunciation states `embedded_english_targets`
- **THEN** the loader refuses it in one line that names the file, `embedded_names` and `filmkit edit --successors`, beside the declaration's other problems

#### Scenario: A name respelled as a whole word

- **WHEN** the English pronunciation holds a rule of kind `name` that respells ETHOS as Eethos, one thought says ETHOS's and another PROMETHOS
- **THEN** the first thought's spoken text says Eethos's and the second's keeps PROMETHOS

#### Scenario: A name before a digit

- **WHEN** the English pronunciation holds a rule of kind `name` that respells ETHOS as Eethos, and a thought says ETHOS2
- **THEN** the thought's spoken text says Eethos2, the name and then the number

### Requirement: A pronunciation's former name is read under its successor until it is written

Until `filmkit edit --successors` writes a pronunciation's successors, every reader of the pronunciation but the loader SHALL read each former key or kind it states under its successor, keeping the successor's own value where the pronunciation states both, so that `filmkit check` names the migration by its `declaration` question alone.

#### Scenario: The former key read under its successor

- **WHEN** the Chinese pronunciation lists ETHOS under `embedded_english_targets` alone, the Chinese narration says ETHOS, and `filmkit check --read-only` runs
- **THEN** its `declaration` question names the former key, and its `readings` question accepts the name
