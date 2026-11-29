## MODIFIED Requirements

### Requirement: The engine declares each language once and branches on none

The engine SHALL hold one declaration for each language it builds, with every value, choice and datum it owns: its tags and names, unit of speech, whether spaces delimit its words, how it marks number, the language it reads each other script in, captions, reading checks with their data, quotation marks, stemmer, lead words, register files and player words. Every step SHALL take a language's behaviour and data from it, and none SHALL choose a behaviour by a language's code, name, tag or script.

#### Scenario: Languages declared with others' values

- **WHEN** the engine's tests declare `xa` with Chinese's values and `xb` with English's, and a film whose one edition is each
- **THEN** the `xa` edition is captioned, measured, matched, checked and worded as Chinese's is and the `xb` edition as English's, under their own codes and tags

#### Scenario: A declaration that names an unknown kind

- **WHEN** a language declaration names a caption phrasing that the engine does not hold
- **THEN** the engine refuses it when it loads, naming the language and the kind

#### Scenario: A reading check declared without its data

- **WHEN** a language declaration names the reading check `pinyin-readings` and holds no watched characters for it
- **THEN** the engine refuses it when it loads, naming the language and the check

### Requirement: Script and punctuation classes are defined once

The engine SHALL define each class of script characters, the digits and each set of punctuation once, and from them, once each, a word of a script, a whole word's edges and a run of spoken letters; every Python and Node step that reads the letters, digits or words of a film's text, what its editions say and show a viewer, SHALL take its class or shape from them. A letter's case, and a letter of any script, SHALL be read as Unicode defines them.

#### Scenario: One class of Han characters

- **WHEN** a character of CJK Extension A stands in a Chinese thought
- **THEN** the flow, the recognition, the measurement, the spoken units, the pronunciation check, the register check and the frame audit each count it as a Han character

#### Scenario: One set of closing marks

- **WHEN** a wrapped label's line opens on 】 or on …
- **THEN** both of the frame audit's typography checks read it as opening on closing punctuation

#### Scenario: A Latin letter beyond ASCII

- **WHEN** a Chinese thought says Zoë and its pronunciation declares no embedded name for it
- **THEN** the readings check refuses the name Zoë whole, and the spoken units and the recognition each count ë as a Latin letter

#### Scenario: A Latin run beside Han characters

- **WHEN** a Chinese thought says AI模型
- **THEN** the timeline derived from the script holds AI, 模 and 型 as three words, and the spoken units count A, I, 模 and 型

#### Scenario: A word joined inside

- **WHEN** an English thought says "the agent's tools"
- **THEN** the flow counts agent's as one word of two syllables, as the readings check and the term check read it as one word

### Requirement: The loader refuses every withdrawn key wherever a source stands

Loading the declaration, the engine SHALL read each edition's script, cast and pronunciation where the declaration still names them, else at their derived places, and SHALL refuse each key, renamed key, withdrawn form or rule kind that its table of withdrawn keys names there, in one refusal with the declaration's other problems, each in a line saying what to write instead; a renamed key is judged under its new name unless that is declared too. No later step SHALL refuse what the loader refuses.

#### Scenario: A withdrawn key in a script not yet moved

- **WHEN** the declaration still names `content` as the Chinese edition's folder and `content/film-script.json` declares `duration`
- **THEN** the refusal names `content/film-script.json` and `duration` with what to do instead, beside `editions.zh.sources`

#### Scenario: A withdrawn form

- **WHEN** `[picture.wrapping]` declares `lead_words` as a list
- **THEN** the loader refuses it, naming `picture.wrapping` and `lead_words` as a list, and says to key the words by the code of the language they lead in; the same key keyed by code loads

#### Scenario: The withdrawn row flag

- **WHEN** a film declares `gate_row_gaps = true` in `[picture]`
- **THEN** the loader refuses it, naming `picture` and `gate_row_gaps`, and says to declare the row floor as `row` in `[picture.spacing]`, which `gate_row_gaps` applied at 1.5

#### Scenario: The withdrawn row flag set false

- **WHEN** a film declares `gate_row_gaps = false` in `[picture]`
- **THEN** the loader refuses it, naming `picture` and `gate_row_gaps`, and says to remove it, since no row gap is refused where `[picture.spacing]` declares no `row`

#### Scenario: A withdrawn value in a pronunciation

- **WHEN** the English pronunciation holds a normalization rule of kind `english-name`
- **THEN** the refusal names `content/en/pronunciation.json`, the rule's place, the kind `name` to write instead and `filmkit edit --successors`, beside the declaration's other problems

## ADDED Requirements

### Requirement: The edit writes each renamed key's successor

Where a film's sources hold a key or a value that the engine's table of withdrawn keys names a successor for, `filmkit edit --successors` SHALL write the successor in its place, every other byte kept, on a film that the loader refuses for those keys, and with `--dry-run` SHALL report each rename and write nothing.

#### Scenario: The edit's dry run

- **WHEN** `filmkit edit --successors --dry-run` runs on a film whose Chinese pronunciation states `embedded_english_targets`
- **THEN** it names the file, the place, `embedded_english_targets` and `embedded_names`, and no file changes

#### Scenario: An edition without a part

- **WHEN** the Chinese pronunciation states `embedded_english_targets`, the English edition holds no pronunciation part where the place rule derives it, and `filmkit edit --successors` runs
- **THEN** the Chinese part states `embedded_names` with every other byte as before, and the English edition is left as it stands

### Requirement: A renamed key carries its takes

The narration SHALL carry to the renamed part each take made under an earlier release's spelling of the part, undoing one release's renames at a time, newest first, whose request differs from the new one only by the part's digest and what derives from it: its audio unchanged, its files named by its new fingerprints, its receipts stating them with its former ones. Films built after the carry SHALL hold the same video and audio streams as before. No take SHALL be narrated again for a rename alone.

#### Scenario: A renamed key with its takes

- **WHEN** the Chinese pronunciation states `embedded_english_targets`, the Chinese edition holds a take of every segment, and the film runs `filmkit edit --successors`, `filmkit check` and `filmkit narrate`
- **THEN** the part states `embedded_names` with every other byte as before; after the edit the plan calls `narrate` stale and not ready, held by `check`, and after the check stale and ready; the narration carries every Chinese take, synthesizes none and loads no voice model; every recording keeps its bytes; each carried take's receipt names its former fingerprint; and the Chinese films built after it hold the same video and audio streams as before

#### Scenario: A part with a name rule

- **WHEN** the English pronunciation holds a normalization rule of kind `english-name`, the English edition holds a take of every segment, and the film runs the same three verbs
- **THEN** the rule's kind reads `name`, and the narration carries every English take and synthesizes none

#### Scenario: A take made before two releases' renames

- **WHEN** an edition's takes were made before two releases that each renamed a key of its part, and the film runs the same three verbs
- **THEN** the narration carries every take, found once the newer release's rename and then the older one's are undone, and synthesizes none

#### Scenario: A take whose words changed too

- **WHEN** a Chinese segment's spoken text has changed since its take was made, and the film runs the same three verbs
- **THEN** the narration carries every other Chinese take and makes that segment's take anew
