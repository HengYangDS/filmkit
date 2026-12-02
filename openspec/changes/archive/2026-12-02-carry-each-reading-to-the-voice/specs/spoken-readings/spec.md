## ADDED Requirements

### Requirement: Each watched occurrence is read through the voice's own tokenizer

Before any speech model loads, the readings check SHALL divide what the voice is given for each thought with the voice's own tokenizer, and SHALL refuse a watched occurrence whose token reads it otherwise, unless a reason or a hearing admits it. A token reads an occurrence where pypinyin's segmenter finds, in the token's Han characters, a phrase-dictionary word of two or more characters that holds it; a neutral tone, and 一 and 不, SHALL compare by the bare syllable.

#### Scenario: A word the token reads otherwise

- **WHEN** a thought says 逐步形成长期习惯。, the edition declares 长期 as chángqī, and the voice's tokens are 逐步 | 形 | 成长 | 期 | 习惯 | 。
- **THEN** the check refuses before narration and names the occurrence of 长, its token 成长 and the token's reading zhǎng

#### Scenario: A word the token holds whole

- **WHEN** a thought says 这是长期计划。, the edition declares 长期 as chángqī, and the voice's tokens are 这是 | 长期 | 计划 | 。
- **THEN** the check passes the occurrence and its plan states the token 长期 and the reading cháng

#### Scenario: A particle the token joins to a word

- **WHEN** a thought says 列出条目的名称。, the edition declares 条目的 with 的 as de, and the voice's tokens are 列出 | 条 | 目的 | 名称 | 。
- **THEN** the check refuses and names the occurrence of 的, its token 目的 and the token's reading dì

#### Scenario: A neutral tone the token does not show

- **WHEN** the edition declares 值得 as zhídé and the voice's token 值得 reads zhí de
- **THEN** the check passes the occurrence

#### Scenario: A character the voice is given alone

- **WHEN** a thought says 全部对得上。 and the voice's tokens are 全部 | 对 | 得 | 上 | 。
- **THEN** the check refuses nothing for 得, and its plan names the occurrence unseen, in a token of one character

### Requirement: A disagreeing occurrence is admitted by a reason or a hearing

An occurrence whose token reads it otherwise SHALL pass where its declared word of two or more characters records `token_disagreement`, or where a record of hearing of its thought names `readings`; a respelling admits nothing of itself. The check SHALL refuse a `token_disagreement` that no occurrence needs or that a declared single character records, and a record naming `readings` for a thought that holds no occurrence the readings to hear would list.

#### Scenario: A reason the token's reading needs

- **WHEN** 长期 is declared as chángqī with a `token_disagreement`, and a thought's tokens are 形 | 成长 | 期
- **THEN** the check passes the occurrence, and its plan names the reason as what admits it

#### Scenario: A reason no occurrence needs

- **WHEN** 长期 records a `token_disagreement` and every token that holds 长期 reads it cháng
- **THEN** the check refuses and names the word

#### Scenario: A hearing of the readings

- **WHEN** the voice's token reads 02.5's 长 as zhǎng, and a record of hearing of 02.5's take names `readings`
- **THEN** the check passes the occurrence, and its plan names the record as what admits it

#### Scenario: A hearing of the readings where nothing is listed

- **WHEN** a record of hearing names `readings` for 05.1, in which every watched occurrence's token reads it as declared, or cannot read it and its declared reading is its character's first
- **THEN** the check refuses and names the record

### Requirement: A respelling carries its word's declared reading

Each Han character that a `homophone` rule changes SHALL lie, at each place the rule applies, in a declared word, and the dictionary SHALL read the spoken character in its spoken thought as that word's declared reading, compared as a token's reading is; the voice's token SHALL then read that character as it reads every other occurrence. A rule SHALL change the voice's input alone: each thought's text, its captions and the script stay as written.

#### Scenario: A respelling no declared word covers

- **WHEN** a rule respells 去重 as 去虫 and no declared word covers 去重 where a thought says it
- **THEN** the check refuses and names the occurrence of 重, the rule and the thought

#### Scenario: A respelling that reads its declared word

- **WHEN** the edition declares 去重 as qùchóng with a `dictionary_disagreement`, and a rule respells 去重 as 去虫
- **THEN** the check passes, since the dictionary reads the spoken 虫 as chóng

#### Scenario: A respelling that reads otherwise

- **WHEN** the edition declares 长期 as chángqī, and a rule respells 长期 as 张期
- **THEN** the check refuses and names the rule, the spoken 张, its reading zhāng and the declared cháng

#### Scenario: A respelling the token reads otherwise

- **WHEN** the edition declares 条目地 with 地 as de, a rule respells 目地 as 目的, and the voice is given 列出条目的名称。, whose token 目的 holds the 的 given for 地
- **THEN** the check refuses and names the occurrence of 地, the 的 the voice is given, the token 目的 and its reading dì

#### Scenario: A respelling changes the voice's input alone

- **WHEN** a rule respells 成长期 as 成常期
- **THEN** the thought's spoken text says 成常期, and its text, its captions and the script's bytes are as before

### Requirement: The check needs the voice's tokenizer

The readings check SHALL read the voice's tokenizer from its three files, each pinned by SHA-256 beside the voice's weights. Where an edition's language declares `pinyin-readings`, its narration holds a watched occurrence, and a file is missing or differs from its pin, the check SHALL name the edition under `readings` in one line that names the file and `filmkit supply tokenizer`, beside every other finding of its readings that needs no token.

#### Scenario: A tokenizer that is not supplied

- **WHEN** `filmkit check` runs on a film with a Chinese edition whose voice's folder holds no `vocab.json`, and a Chinese thought says 还 outside every declared word
- **THEN** its question `readings` names `zh`, the file and `filmkit supply tokenizer`, and the occurrence of 还, and the check reaches its verdict

#### Scenario: A tokenizer file that differs from its pin

- **WHEN** the voice's `merges.txt` holds bytes other than its pin
- **THEN** its question `readings` names `zh`, the file and `filmkit supply tokenizer`

### Requirement: The listening plan and the delivery read the voice's tokenizer

The listening plan and `filmkit deliver` SHALL read the voice's tokenizer as the check does, for an assembled edition whose narration holds a watched occurrence, and SHALL refuse where a file is missing or differs from its pin, in one line that names the file and `filmkit supply tokenizer`.

#### Scenario: A delivery without the tokenizer

- **WHEN** `filmkit deliver --dry-run` runs for an assembled Chinese edition whose voice's folder holds no `vocab.json`
- **THEN** it exits 1 in one line that names the file and `filmkit supply tokenizer`, and nothing is delivered

### Requirement: The readings the voice's token disputes or cannot read are listed for the owner's ear

For each assembled edition, the listening plan SHALL list under `readings_to_hear` as `disputed` each occurrence the voice's token reads otherwise that a reason or a hearing admits, and as `unread` each the token cannot read whose declared reading differs from the first dictionary reading of the character the voice is given: each with its token, take, window in seconds on the soundtrack, and that take's hearing naming `readings` or that it is to be heard; and SHALL count those to be heard.

#### Scenario: A disputed reading to hear

- **WHEN** the listening plan is derived for an assembled edition whose 02.5 says 长期, admitted by a `token_disagreement`, and no record of hearing names `readings` for its selected take
- **THEN** it lists the occurrence under `disputed`, to be heard, with its window on the soundtrack, and counts one to be heard

#### Scenario: A reading heard on its take

- **WHEN** a record of hearing of 02.5's selected take names `readings`, and the soundtrack holds that take
- **THEN** the list names the occurrence heard, with the listener and the date, and counts none to be heard

#### Scenario: A heard take the soundtrack does not hold

- **WHEN** a record names `readings` for 02.5's selected take, and the soundtrack was assembled from another take of segment 02
- **THEN** the list names the occurrence to be heard

#### Scenario: A reading the token cannot read

- **WHEN** a thought says 以指南原文为准。, the edition declares 为准 as wéizhǔn, and the voice's token 为准 holds no phrase-dictionary word
- **THEN** the plan lists the occurrence of 为 under `unread`, to be heard, and the check refuses nothing for it

#### Scenario: A respelled reading

- **WHEN** a rule respells that 为准 as 维准
- **THEN** the plan lists nothing for it, since the first dictionary reading of the 维 the voice is given is the declared wéi

#### Scenario: A window of no length

- **WHEN** the aligner gives the 的 of 条目的名称 no length, at 1.4 s, between 条目 from 1.0 s and 名称 to 1.9 s
- **THEN** the window of that 的 runs from 1.0 to 1.9 s

### Requirement: The delivery waits for the hearing of each disputed reading

`filmkit deliver` SHALL refuse an edition, before it changes anything and in a dry run too, while an occurrence of its `disputed` readings is to be heard on the take its soundtrack holds, naming each with its thought, characters, take and window, and any stale record of its hearing: one of another take, or one that heard other declared readings. The `unread` readings SHALL hold no delivery.

#### Scenario: A reason and no hearing

- **WHEN** an edition's 02.5 says 长期, admitted by a `token_disagreement`, and no record of hearing names `readings` for the take its soundtrack holds
- **THEN** `filmkit deliver` exits 1 naming 02.5, 长, the take and its window, and the delivery folder is unchanged

#### Scenario: The disputed reading heard

- **WHEN** a record of hearing of that take names `readings`
- **THEN** the delivery is not refused for it

#### Scenario: A retake after the hearing

- **WHEN** a retake gives 02.5 a take whose audio has another SHA-256, and the soundtrack is assembled again from it
- **THEN** `filmkit deliver` refuses again, naming the record stale and 02.5 to be heard on the new take

#### Scenario: A declared reading changed after its hearing

- **WHEN** a record of hearing names `readings` for 01.1's take with the digest of its readings while 条目的 declared its 的 de, and the edition then declares that 的 dí and keeps the take
- **THEN** `filmkit deliver` refuses, naming 01.1's 的 to be heard on that take and the record stale, as one that heard other declared readings

#### Scenario: An unread reading to be heard

- **WHEN** an edition's `unread` list holds an occurrence to be heard and its `disputed` list none
- **THEN** the delivery is not refused for it

## MODIFIED Requirements

### Requirement: Every watched character resolves to a declared reading

For a pronunciation contract of schema version 2, in each edition whose language declares the reading check `pinyin-readings`, every occurrence in the narration as written of a character on the watch list that the language's declaration holds for that check SHALL resolve to the reading of the longest declared word that covers it. An occurrence that does not resolve SHALL be refused with its segment, thought, position and surrounding text, and all such occurrences SHALL be reported together.

#### Scenario: An undeclared single character

- **WHEN** 还 occurs outside every declared word and the film does not declare 还
- **THEN** the check refuses and names the segment, thought, position and the text around it

#### Scenario: A version 1 contract

- **WHEN** the pronunciation contract declares schema version 1
- **THEN** no watched character's reading is checked, and narration proceeds as before

#### Scenario: A test language's own watch list

- **WHEN** the engine's tests declare `xa` with Chinese's values but a watch list without 还, and an `xa` thought says 还 outside every declared word
- **THEN** the check accepts the `xa` thought, while a Chinese thought that says 还 so is refused

#### Scenario: A respelled occurrence

- **WHEN** a rule respells 去重 as 去虫, so that the voice is given 虫, and no declared word covers 重 in 去重
- **THEN** the check refuses and names the occurrence of 重 as written

### Requirement: The resolved readings are written for review

The readings check SHALL write the occurrence plan of each edition it checks: every watched occurrence with its thought, position, character class, covering word, declared reading, the dictionary's contextual reading and the text around it, and the character the voice is given, its token, the token's reading or why it shows none, and what admits the occurrence where the two differ. The plan SHALL be derived on every check and never read as a declaration.

#### Scenario: A passing check

- **WHEN** every watched occurrence resolves
- **THEN** the plan lists each occurrence with its covering word, its declared reading, the dictionary's reading, the text around it, its token and the token's reading or why it shows none

### Requirement: Proposed declarations help an author declare

On request, the readings check SHALL write a proposed declaration for each watched occurrence in the Chinese narration as written that no declaration resolves: the dictionary's word around it, widened to two characters for a word character, with the dictionary's contextual reading, grouped by word with its occurrences and where they are said. Proposing SHALL NOT change the pronunciation contract.

#### Scenario: Proposals for an undeclared narration

- **WHEN** an author requests proposals and 去重 is said twice with no declared word covering 重
- **THEN** the proposals list 去重 with the dictionary's reading, two occurrences and the thoughts that say it, and the contract is unchanged

#### Scenario: Proposals for a respelled word

- **WHEN** a rule respells 去重 as 去虫, and no declared word covers 重 where a thought says 去重
- **THEN** the proposals list 去重 as written, with the dictionary's reading of the written thought, and not 去虫

### Requirement: A pronunciation states nothing the engine derives

An edition's pronunciation SHALL NOT state its language, which its folder's code states, no pronunciation SHALL hold an occurrence plan, which the readings check derives under `build/`, and no normalization rule SHALL state a `reading`, which its declared word holds. The engine SHALL refuse each before any speech model loads, naming the file and the key and saying to remove it, a rule's `reading` once the word is declared with that reading.

#### Scenario: A part that states its language

- **WHEN** `content/zh/pronunciation.json` states `"language": "Chinese"`
- **THEN** narration refuses before any speech model loads, naming the file and `language`

#### Scenario: A tracked occurrence plan

- **WHEN** an edition's pronunciation holds `occurrence_plan`
- **THEN** narration refuses before any speech model loads, naming the file and `occurrence_plan`

#### Scenario: A rule that states its reading

- **WHEN** a Chinese `homophone` rule that respells 行情 as 航情 states `"reading": "háng qíng"`
- **THEN** narration refuses before any speech model loads, naming the file, the rule's place and `reading`, and saying to declare 行情 with that reading and then remove the key
