# spoken-readings Specification

## Purpose

Give each word of a film's narration the reading its language's checks hold it to, as each ambiguous Chinese character one declared reading at each occurrence and each stressed English word its CMUdict stress, and every name one declared spoken form, before any speech is synthesized.

## Requirements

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

### Requirement: A word character resolves only inside a declared word

An occurrence of a character in the watch list's word class SHALL be covered by a declared word of two or more characters. An occurrence of a character in its single-character class MAY be covered by the character's own declaration.

#### Scenario: A word character outside any declared word

- **WHEN** 重 occurs in 去重 and no declared word covers that occurrence
- **THEN** the check refuses and names the occurrence

#### Scenario: A word character covered only by its own declaration

- **WHEN** 重 is declared as a single character and occurs in 去重, which no declared word covers
- **THEN** the check refuses and names the occurrence

### Requirement: Declared readings are dictionary readings

Each declared word's reading SHALL divide into one dictionary reading per character, written with or without spaces between syllables; after a word's first character, the reading MAY be in the neutral tone. Where the dictionary's contextual reading of an occurrence differs from its declared reading, the declaring word SHALL record a reason. A declared single character SHALL NOT record a reason, so it never resolves an occurrence the dictionary reads otherwise.

#### Scenario: A reading the dictionary does not hold

- **WHEN** a declared word gives a character a reading that is not among its dictionary readings
- **THEN** the check refuses and names the word and its reading

#### Scenario: A neutral tone after the first character

- **WHEN** a word declares 还是 as háishi, with 是 in the neutral tone
- **THEN** the declaration divides into hái and shi and is accepted

#### Scenario: A declared reading the dictionary contradicts

- **WHEN** an occurrence's declared reading differs from the dictionary's contextual reading and its word records no reason
- **THEN** the check refuses and names the occurrence, the declared reading and the dictionary's reading

#### Scenario: A single character that the context overrides

- **WHEN** a declared single character covers an occurrence that the dictionary reads otherwise in context
- **THEN** the check refuses and names the occurrence, so the word that reads otherwise is declared

### Requirement: Declarations stay current

The check SHALL refuse a Chinese word declared more than once, a declared word that the Chinese narration never says, and a recorded reason that no occurrence needs, naming each.

#### Scenario: A declaration the narration no longer needs

- **WHEN** a script edit removes the last occurrence of a declared word
- **THEN** the check refuses and names the word as declared but never said

#### Scenario: A reason no occurrence needs

- **WHEN** a declared word records a dictionary disagreement and every occurrence it covers agrees with the dictionary
- **THEN** the check refuses and names the word

### Requirement: Every name has one declared spoken form

For a pronunciation contract of schema version 2, every narration word of a script that the edition's language reads as another language SHALL be declared among its pronunciation's embedded names, and every narration word of a script that the language writes, written with two or more capital letters, SHALL be declared among its targets.

#### Scenario: An undeclared name in the Chinese narration

- **WHEN** the Chinese narration says ETHOS and no embedded name of the Chinese pronunciation declares it
- **THEN** the check refuses and names the word and its segments

#### Scenario: An undeclared name in the English narration

- **WHEN** the English narration says OpenSpec and no English target declares it
- **THEN** the check refuses and names the word and its segments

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

### Requirement: Narration refuses unresolved readings

Narration SHALL run the readings check before any speech model loads and SHALL refuse when it refuses.

#### Scenario: Narrating with an unresolved reading

- **WHEN** narration is requested, with or without a dry run, and the readings check refuses
- **THEN** narration stops before synthesis and reports the check's refusals

### Requirement: A film declares how its Latin-script terms are said

A film MAY declare terms in its declaration, outside each edition's pronunciation, whose hash binds that edition's recordings. Each holds the term, the spoken form that every language gives it, its pronunciation in IPA and, for each edition that says it, a reference occurrence by thought and occurrence index, against which every other is measured and whose hearing is a record of its take. A reference the edition's narration does not hold SHALL be refused.

#### Scenario: A stale reference

- **WHEN** the declared reference occurrence is not in the edition's narration
- **THEN** the check refuses and names the stale reference

#### Scenario: A declaration that re-records nothing

- **WHEN** a film adds a term declaration and changes nothing else
- **THEN** every recording's request, and so its fingerprint, is unchanged

#### Scenario: A reference before any narration

- **WHEN** an edition says ETHOS, no take of it exists, and the film declares the second ETHOS of 03.7 as its reference
- **THEN** the readings check passes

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

### Requirement: Every occurrence of a declared term is said like its reference

An occurrence's first vowel is the median F1 and F2 of its voiced frames up to 32 % into its aligned word, from up to one aligner frame (80 ms) before its aligned start but not before the previous word's end. At selection and on an assembled soundtrack, an occurrence whose F1 exceeds 1.5 times the reference's, or whose F2 falls below 0.85 times, SHALL be refused, named with both ratios. An audition SHALL NOT propose a failing take while a qualifying one passes.

#### Scenario: An occurrence said with another vowel

- **WHEN** ETHOS is declared as /ˈiːθɒs/ with a reference whose first vowel measures F1 252 Hz and F2 2795 Hz, and one occurrence measures F1 707 Hz and F2 2042 Hz
- **THEN** the check refuses and names that occurrence with both ratios

#### Scenario: A correct occurrence with a higher first formant

- **WHEN** an occurrence measures F1 327 Hz and F2 2810 Hz against a reference of F1 243 Hz and F2 2842 Hz
- **THEN** the check passes it and records both ratios

### Requirement: A Latin name respelled in other letters is a declared term

Where an edition says a name that its normalization respells as one Latin recognition unit of other letters, the film SHALL declare it as a term. Whatever the contract's schema version, the readings check SHALL refuse such a name that no term names, in one line naming the name, its spoken form and the thoughts that say it as a word of their own. A rule that only spaces or recases a name, or whose display or spoken form is more than one recognition unit, SHALL ask for no term.

#### Scenario: A respelled name and no term

- **WHEN** the contract respells HyperFrames as Hyperfraims in every language, the Chinese narration says it in 03.1 and the film declares no term
- **THEN** the readings check refuses with "zh: the normalization respells HyperFrames as Hyperfraims, said in 03.1; declare HyperFrames in [[narration.terms]]"

#### Scenario: The term declared

- **WHEN** the film declares HyperFrames with the spoken form Hyperfraims and a Chinese reference occurrence in 03.1
- **THEN** the readings check passes

#### Scenario: A name of several units

- **WHEN** the contract respells Node.js as Noad.js and the film declares no term
- **THEN** the readings check asks for no term

#### Scenario: A name only inside a compound

- **WHEN** the narration says the respelled NAME only inside "Naim-based" and the film declares no term
- **THEN** the readings check asks for no term, and a declaration of the term finds no occurrence there either

#### Scenario: A name only spaced

- **WHEN** the contract respells HyperFrames as Hyper Frames and the film declares no term
- **THEN** the readings check asks for no term

### Requirement: A command that judges a take asks for the term first

`judge`, `converge` and `audition` SHALL refuse a name that their receipt's thoughts say and that the readings check would refuse for want of a term, with the same line, before any speech model loads.

#### Scenario: A complete receipt

- **WHEN** a receipt holds every recording, so that nothing is narrated, and the film respells a name it says and declares no term
- **THEN** `judge` refuses with the readings check's line before any speech model loads

### Requirement: Each edition's pronunciation stands in its folder and binds only its own recordings

Each edition's pronunciation SHALL stand in `content/<code>/pronunciation.json`, with its normalization, its targets, the sources that it alone cites and its status, and its analyst readings, where the film records any, in `content/<code>/readings.json`. A recording's request SHALL bind the SHA-256 of its own edition's pronunciation and of no other. Narration SHALL refuse an edition without its pronunciation before any speech model loads, naming the file.

#### Scenario: One language's targets edited

- **WHEN** the English pronunciation gains a target and nothing else changes
- **THEN** every Chinese recording's request, and so its fingerprint, is unchanged

#### Scenario: A missing pronunciation

- **WHEN** `content/en/pronunciation.json` does not exist
- **THEN** narration refuses before any speech model loads and names it

#### Scenario: A take recorded before the split

- **WHEN** a take recorded under the digest of the whole former contract is selected after the split, its spoken text unchanged
- **THEN** the selection keeps it

### Requirement: The declaration holds the pronunciation provenance that every edition shares

The schema version, the control boundary, the acceptance criteria and each source that more than one edition cites SHALL stand once, in the declaration's `[pronunciation]` table, and SHALL bind no recording. The source that a target or a normalization rule cites SHALL be found in its own edition's pronunciation or in that table, or the pronunciation SHALL be refused, naming each such target and rule with its source at once, and the readings check SHALL name the refusal under that edition alone.

#### Scenario: The shared provenance edited

- **WHEN** the acceptance criteria in the declaration's `[pronunciation]` table change
- **THEN** no recording's request changes

#### Scenario: A source cited by no list

- **WHEN** an English target cites `cmudict` and neither the English pronunciation nor the declaration's table lists it
- **THEN** the readings check refuses before narration, naming the target and the source

#### Scenario: A rule's source cited by no list

- **WHEN** the Chinese pronunciation's homophone rule that respells 去重 as 去虫 cites `measured-misreading`, and neither the Chinese pronunciation nor the declaration's table lists it
- **THEN** the readings check refuses before narration, naming the file, 去重, 去虫 and `measured-misreading`

#### Scenario: A rule's source in the shared table

- **WHEN** the Chinese rule that respells 行情 as 航情 cites `previous-film-normalization`, which the declaration's table lists and the Chinese pronunciation does not
- **THEN** the readings check accepts the rule

#### Scenario: A target and a rule cited by no list

- **WHEN** the Chinese pronunciation holds a target and a rule that each cite a source that no list holds
- **THEN** one refusal names both, the target first, each with its source

#### Scenario: A refused pronunciation in a film that declares terms

- **WHEN** the film declares a term in `[[narration.terms]]`, and a Chinese rule cites a source that no list holds
- **THEN** the check's question `readings` names the refusal once, under `zh`, and the check reaches its verdict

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

### Requirement: The readings check holds each heteronym occurrence to its recorded part of speech

Whatever the pronunciation's schema version, for every edition, the readings check SHALL read the listening plan's derivation of its occurrences and SHALL name at once, in the script's order, each heteronym occurrence whose part of speech the readings leave out or record as one the heteronym does not read, each recorded key that names no heteronym occurrence, and readings of another form. The readings check SHALL name nothing of a readings file that the loader cannot read.

#### Scenario: An occurrence an edit adds

- **WHEN** `filmkit edit` adds to the English segment 01 a second occurrence of `recording`, which the English readings read as a heteronym, and the readings record no part of speech for it
- **THEN** `filmkit check --read-only` refuses, its question `readings` naming `en`, `recording` and the key that the edit's report names to record

#### Scenario: An occurrence without its part of speech

- **WHEN** the English readings no longer record the part of speech of `recording` at `01:105`
- **THEN** the check's question `readings` names `en`, `recording`, `01:105`, the part `noun` that `recording` reads and the field `grammar.recording`

#### Scenario: A version 1 contract

- **WHEN** the pronunciation declares schema version 1 and the English readings no longer record the part of speech of `recording` at `01:105`
- **THEN** the check's question `readings` names `en`, `recording` and `01:105`

#### Scenario: A key that names no current occurrence

- **WHEN** the English readings record a part of speech for `recording` at `01:140`, where no `recording` stands
- **THEN** the check's question `readings` names `en`, `recording` and `01:140`

#### Scenario: A key at an occurrence that a lexical target reads

- **WHEN** the English pronunciation declares `recording` as a lexical target and the English readings record its part of speech at `01:105`
- **THEN** the check's question `readings` names `en`, `recording`, `01:105` and the lexical target, and says to remove the key or to drop the target so that its heteronym reading applies

#### Scenario: A part of speech the heteronym does not read

- **WHEN** the English readings record `verb` for `recording` at `01:105`, and the heteronym `recording` reads only as a noun
- **THEN** the check's question `readings` names `en`, the key and the part of speech the heteronym reads

#### Scenario: Every gap at once

- **WHEN** one heteronym occurrence has no recorded part of speech and one recorded key names no current occurrence
- **THEN** one run of the check names both under `readings`, in the script's order

#### Scenario: Readings of another form

- **WHEN** an edition's readings hold a field that the readings' form does not
- **THEN** the question `readings` names the readings file and the field, and the check's other questions are asked
- **AND** `filmkit edit` refuses an edit of that edition's script in the same words

#### Scenario: Readings that are not JSON

- **WHEN** an edition's readings file is not JSON
- **THEN** the check's question `declaration` names the file once, and the question `readings` names nothing of it

#### Scenario: Readings that hold no object

- **WHEN** an edition's readings file holds `[]`
- **THEN** the check's question `declaration` names the file once, and the questions `readings` and `written` name nothing of it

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

### Requirement: A reference is said like its edition's other occurrences

At selection, on an assembled soundtrack, in `judge`'s gates and in each take's judgment, a reference occurrence whose F1 exceeds 1.5 times the median F1 of its edition's other occurrences of the term that show two formants, or whose F2 is under 0.85 times their median F2, SHALL be refused, named with its vowel, the median, both ratios and the count of occurrences. An edition saying the term once, or whose other occurrences show no two formants and so are refused, SHALL ask nothing more of it.

#### Scenario: A reference said more openly than the others

- **WHEN** a reference measures F1 420 Hz and F2 2200 Hz, and the median of the edition's 22 other occurrences is F1 264 Hz and F2 2718 Hz
- **THEN** the selection refuses, naming the reference, the ratios 1.59 and 0.81 and the 22 occurrences

#### Scenario: A reference like the others

- **WHEN** a reference measures F1 252 Hz and F2 2656 Hz, and the median of the edition's 22 other occurrences is F1 264 Hz and F2 2717.5 Hz
- **THEN** the reference passes, and its record states the ratios 0.955 and 0.977

#### Scenario: A term said once

- **WHEN** an edition says a declared term at its reference alone
- **THEN** nothing more is asked of the reference, and the term's record names no median

#### Scenario: A reference the gates refuse in a judgment

- **WHEN** `judge` judges an edition whose reference its gates refuse against the median
- **THEN** the judgment names the reference's thought refused by `gate-terms` and exits 1

#### Scenario: Other occurrences that show no two formants

- **WHEN** an edition says a declared term four times, and none of its three occurrences other than the reference shows two formants
- **THEN** each of the three is refused as showing no two formants, and nothing more is asked of the reference

#### Scenario: A candidate of the reference's thought

- **WHEN** a convergence judges two candidates of the reference's thought, and one's reference occurrence measures F1 1.6 times the median F1 of the other occurrences on the receipt's takes
- **THEN** that candidate's terms line refuses it, and the convergence chooses the other

### Requirement: An audition holds a reference to the median of its receipt's judgment

An audition SHALL hold each take's own term reference occurrence to the median of the edition's other occurrences in `judge`'s record made from the audition's receipt, as the judgment of each take holds it. Its summary SHALL name under `references_not_held` each term reference of its target thoughts that it holds to no median: where no record of that receipt stands, or the record gives the term no median, as for a term declared after it.

#### Scenario: An audition after the judgment of its receipt

- **WHEN** `judge`'s record of the audition's receipt stands, and one take of the reference's thought says the reference with F1 more than 1.5 times the median F1 of the record's other occurrences
- **THEN** that take's terms line refuses it

#### Scenario: An audition with no judgment of its receipt

- **WHEN** no record of `judge` stands of the audition's receipt, or the record stands of another receipt
- **THEN** each take's reference is held to no median, and the audition's summary names the reference under `references_not_held`

#### Scenario: An audition whose receipt's judgment predates a term

- **WHEN** `judge`'s record of the audition's receipt stands and holds no occurrence of a term the film declared after it
- **THEN** that term's reference is held to no median, and the audition's summary names it under `references_not_held`

### Requirement: A segment's spoken text is derived where it is read

Every reader of a segment's spoken text SHALL derive it from the segment's text through its edition's pronunciation, and no script SHALL state it. Every timeline SHALL hold each segment's spoken text right after its text.

#### Scenario: A rule added to a pronunciation alone

- **WHEN** the English pronunciation gains the name rule that respells "rebuild" as "re-build", a word of segments 02 and 04, and no script is written
- **THEN** the narration's plan gives segments 02 and 04 the respelled spoken text and refuses no segment

#### Scenario: A script that states a spoken text

- **WHEN** segment 02 of `content/en/film-script.json` states `spoken_text`
- **THEN** the loader refuses it, naming the script, segment 02, `spoken_text` and `filmkit edit --successors`, beside the declaration's other problems

#### Scenario: The timeline after the stated texts are removed

- **WHEN** a film whose scripts state each segment's current spoken text runs `filmkit edit --successors` and assembles an edition again from the same takes
- **THEN** each timeline segment holds `spoken_text` right after `text`, and the timeline keeps its bytes

#### Scenario: The timeline the checks derive

- **WHEN** the checks derive the English timeline after the rule that respells "rebuild"
- **THEN** segments 02 and 04 hold the respelled spoken text right after their text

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

### Requirement: A formant is a resonance narrower than 400 Hz

A resonance of a frame's linear-prediction model, a root of radius r at frequency f of a model of rate fs, SHALL count as a formant when f lies between 200 and 4000 Hz and its −3 dB bandwidth, −fs/π·ln r, is under 400 Hz.

#### Scenario: A narrow and a wide resonance

- **WHEN** a frame's model has a resonance at 1000 Hz, 300 Hz wide, and one at 2000 Hz, 600 Hz wide
- **THEN** the frame shows one formant, at 1000 Hz
