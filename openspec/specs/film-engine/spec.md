# film-engine Specification

## Purpose

Build any film from its own declaration and content: the engine finds the film it runs in and takes every film-specific value from that film, never from itself.

## Requirements

### Requirement: The engine finds the film it builds

The engine SHALL build the film whose declaration `content/film.toml` lies in the folder that `FILMKIT_ROOT` names or, when it is unset, in the nearest folder at or above the working directory. It SHALL find the film's npm packages in the nearest `node_modules` folder at or above the film. It SHALL refuse to start when no declaration is found, naming the folder where the search began.

#### Scenario: A film is found from a folder below it

- **WHEN** an engine command runs in a folder below a film's root and `FILMKIT_ROOT` is unset
- **THEN** it reads that film's sources and writes only below that film's `build/`

#### Scenario: Outside any film the engine refuses

- **WHEN** an engine command runs in a folder with no declaration at or above it and `FILMKIT_ROOT` is unset
- **THEN** it refuses before any work and names the folder where the search began

### Requirement: A film declares its parameters

A film SHALL declare, in one declaration, its file prefix, author, delivery folder, entry page, source manifest, its editions with each one's summary and caption terms, its picture's fonts, the pronunciation provenance its editions share, and its review prompt, floors and scored dimensions. The engine SHALL refuse an invalid or incomplete declaration before any work, naming each failing field with any key an earlier release renamed or withdrew; a cover may be absent until the engine paints it.

#### Scenario: An invalid declaration refuses before work

- **WHEN** the declaration names no edition, names a font or another file that is missing other than a cover, gives a malformed file prefix or a review floor outside 0 to 100
- **THEN** the engine refuses when it loads, before any synthesis, and names each failing field

#### Scenario: Two problems of different kinds

- **WHEN** the declaration still names its delivery folder by the key an earlier release used and gives a malformed file prefix
- **THEN** one refusal names the renamed key and the file prefix, and the folder the renamed key carries is not reported as missing

#### Scenario: Missing files and a player page together

- **WHEN** a declaration whose fields load leaves an edition's script missing from its folder, and an edition's folder still holds a player page
- **THEN** one refusal names both

#### Scenario: The declared fonts are staged in their declared order

- **WHEN** the engine stages a film's picture
- **THEN** the stage holds each declared font, and no other font, below `fonts/` in the declared order

#### Scenario: The listening plan takes the film's own readings

- **WHEN** the listening plan is derived for an edition whose folder holds its readings
- **THEN** each English heteronym occurrence takes the part of speech the edition's readings record for it
- **AND** an occurrence the readings record no part of speech for, or a recorded one that names no heteronym occurrence, refuses the plan, which names every gap of every edition at once, before it writes

### Requirement: Each script declares its edition

Each edition's script SHALL declare the edition's title and its words, and SHALL NOT declare `language`, at its top or in a segment, `pronunciation_contract`, `duration`, `credits_duration`, `author` or `fps`, which the code, the folder, the narration, the declaration and the engine state. The engine SHALL take the author from the declaration, render 60 fps, and refuse before any work a script that strays from the skeleton or declares any of those keys. The editions MAY differ in length.

#### Scenario: Scripts that disagree refuse before work

- **WHEN** a script lacks a segment of the declaration's skeleton, or declares `author` or `fps`
- **THEN** the engine refuses when it loads and names the segment's id or the key, the key with what to do instead

#### Scenario: A script that declares a duration

- **WHEN** a script declares `duration`
- **THEN** the engine refuses when it loads with one line that names the script and the key and says to remove it, since an edition lasts as long as its narration

#### Scenario: A script that declares the credits

- **WHEN** a script declares `credits_duration`
- **THEN** the engine refuses when it loads with one line that names the script and the key and says to state the credits in the film's declaration instead

#### Scenario: Editions of different lengths

- **WHEN** the Chinese edition's narration gives a runtime of 1636 s and the English edition's 1476 s
- **THEN** the engine refuses neither edition for the difference

#### Scenario: A script that states its language or its contract

- **WHEN** a script declares `language`, at its top or in a segment, or `pronunciation_contract`
- **THEN** the engine refuses when it loads with one line that names the script and the key and says to remove it, since the edition's code and folder state them

### Requirement: The engine carries no film's content

The engine SHALL NOT contain any film's title, identity, script, voice, source, player prose, review policy or picture composition. It SHALL take them from the film it builds; the player's structure and interface text are the engine's own.

#### Scenario: The engine names no film

- **WHEN** the engine's sources are scanned for the sample film's file prefix, delivery folder, source repository, titles, author and chapter titles
- **THEN** none is found

### Requirement: The Node tools run with the film's packages

The engine SHALL run its Node tools for a film from its nodes and checks, resolving the browser automation package from the film's npm packages, wherever the engine is installed. The engine SHALL refuse to stage, render or check a picture with a renderer whose installed version differs from the version the engine supports, naming both versions.

#### Scenario: A Node tool runs from an installed engine

- **WHEN** `filmkit build geometry-check:zh` runs with the engine installed outside the film
- **THEN** the check runs with the film's npm packages and writes its report where its node declares

#### Scenario: Another renderer version refuses

- **WHEN** the film's installed renderer reports a version other than the one the engine supports
- **THEN** the engine refuses before the renderer runs and names both versions

### Requirement: A film paints its covers from its picture

The engine SHALL paint each edition's cover from the edition's staged picture and compare it with the tracked cover at `assets/cover/<slug>-cover-<code>.png`. A film MAY be without its covers before it paints them; packaging SHALL refuse an edition whose cover is missing, naming the cover's path. A painted cover with no tracked cover to compare SHALL be written and reported as uncompared, and SHALL NOT pass the cover check.

#### Scenario: A new film narrates before it paints its covers

- **WHEN** a film's covers do not exist yet
- **THEN** the engine loads the declaration, narrates and stages the picture
- **AND** packaging refuses each edition whose cover is missing and names the cover's path

#### Scenario: A first cover is painted with nothing to compare

- **WHEN** the cover check paints an edition's cover and the tracked cover does not exist
- **THEN** it writes the painted cover and reports that no tracked cover was compared
- **AND** it fails until the painted cover is tracked and identical to a new painting

### Requirement: The delivery folder is declared by its name

A film SHALL declare its delivery folder as `delivery_folder`: the name of a folder, and no path of a host. A declaration that names the earlier key `documents_folder`, with or without the new key beside it, SHALL be refused when it loads, before any work, by a message that names `delivery_folder`.

#### Scenario: The earlier key

- **WHEN** a declaration names `documents_folder`
- **THEN** the engine refuses when it loads and names `delivery_folder`

#### Scenario: Both keys

- **WHEN** a declaration names `documents_folder` and `delivery_folder`
- **THEN** the engine refuses in the same way, and reads neither as the other

### Requirement: The cover check paints at the frame of the stage's record

The cover check SHALL paint a stage's cover at the width and height that the stage's record, `stage.json`, states. Before it opens a browser it SHALL refuse, with status 1, one line that names the file, what is wrong with it and `stage-picture`, and no painting, a stage whose record is absent, holds no JSON or lacks a whole positive width, height, seconds or frames a second, whose page is absent or holds no film element, or whose page states another width, height or seconds than its record.

#### Scenario: A stage the engine writes

- **WHEN** the check is handed the UHD stage that `stage-picture` wrote
- **THEN** it paints the cover at 3840 by 2160 and compares it with the tracked cover

#### Scenario: A folder without a stage's record

- **WHEN** the folder holds a page and no `stage.json`, or a record that states no frames a second
- **THEN** the check exits 1 with one line that names the record and `stage-picture`, opens no browser and writes no painting

#### Scenario: A page with no film element

- **WHEN** the stage's record is whole and its page holds no film element
- **THEN** the check exits 1 with one line that names the page and `stage-picture`, and writes no painting

#### Scenario: A page and a record that disagree

- **WHEN** the stage's page states a width of 1920 and its record a width of 3840
- **THEN** the check exits 1, naming both figures and `stage-picture`, and writes no painting

### Requirement: The film's declaration states the credits' length once

The film's declaration SHALL state `credits_duration`, the length of the credits in whole seconds, once for every edition, and the engine SHALL take the credits' length from it alone. A declaration that omits it, or states no whole number of seconds, SHALL be refused with the field named.

#### Scenario: A declaration without the credits

- **WHEN** `content/film.toml` states no `credits_duration`
- **THEN** the engine refuses the declaration, naming `credits_duration`

#### Scenario: Both editions take the declared credits

- **WHEN** the declaration states `credits_duration = 3`
- **THEN** each edition's assembly lays out its credits from 3 s

### Requirement: A film's editions are the languages it declares, in its order

The film's declaration SHALL name its editions as `[editions.<code>]` tables, one or more, and the engine SHALL take the set of a film's languages and their order from those tables alone, in the order the file gives them, wherever it covers several editions. The engine SHALL refuse at load, before any work, a declaration that names no edition, or a code for which neither the engine nor the film holds a language declaration, naming the languages it declares.

#### Scenario: A film of one edition

- **WHEN** a declaration names `[editions.en]` alone
- **THEN** the engine loads the film and builds its one edition

#### Scenario: An edition the engine does not declare

- **WHEN** a declaration names `[editions.xq]` and neither the engine nor the film holds a declaration for `xq`
- **THEN** the engine refuses at load in one line that names `xq` and the languages it declares

#### Scenario: The declared order

- **WHEN** the declaration names `[editions.en]` before `[editions.zh]`
- **THEN** every command that covers both editions takes English first, and every page and record that lists them lists English first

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

### Requirement: Each edition's files stand in the folder of its code

Each edition's script, cast and pronunciation, and its readings where the film records any, SHALL stand in `content/<code>/`; its reference recording SHALL stand at `assets/audio/<code>/narration-reference.wav` and its cover at `assets/cover/<slug>-cover-<code>.png`. The engine SHALL derive each place from the edition's code and SHALL read no folder or cover that a film declares.

#### Scenario: An edition's places

- **WHEN** the engine builds the Chinese edition of a film whose file prefix is `sample-reel`
- **THEN** it reads `content/zh/film-script.json`, `content/zh/voice-reference.json`, `content/zh/pronunciation.json` and the reference recording `assets/audio/zh/narration-reference.wav`, and packages the cover `assets/cover/sample-reel-cover-zh.png`

#### Scenario: Shared files stay shared

- **WHEN** the film's concept contract, entry page, source manifest and review prompt stand in `content/`
- **THEN** every edition reads them from there

### Requirement: A declaration names no place that the engine derives

A declaration that names `editions.<code>.sources`, `editions.<code>.cover` or `review.readings` SHALL be refused at load, each in one line that says what to do instead, beside the declaration's other problems.

#### Scenario: A declared sources folder

- **WHEN** the declaration states `sources = "content"` for its Chinese edition
- **THEN** the engine refuses at load in one line that names `editions.zh.sources` and says that the edition's files stand in `content/zh/`

#### Scenario: A withdrawn key beside another problem

- **WHEN** the declaration names `review.readings` and gives a malformed file prefix
- **THEN** one refusal names both, `review.readings` with the folder where each edition's readings stand

### Requirement: A cast states only what the engine does not derive

An edition's cast SHALL NOT declare `narration_language`, `language`, `reference_language`, `provider`, `reference_audio`, `reference_text_sha256` or `performance_recording`, which the engine derives from the edition, its layout, its transcript or its one provider. The engine SHALL refuse a cast that declares any of them at load, in one line that names the cast and the key and says what to do instead.

#### Scenario: A cast that states its language

- **WHEN** the English cast declares `"language": "English"`
- **THEN** the engine refuses in one line that names `content/en/voice-reference.json` and `language` and says to remove it

#### Scenario: Derived evidence

- **WHEN** the Chinese edition's recordings are selected
- **THEN** its narration receipt and alignment are read from `build/evidence/editions/zh/ear-first/`

### Requirement: A cast states none of the engine's pins and keeps its reference's history in its derivation

An edition's cast SHALL NOT declare `model`, `revision` or `reference_mode`, which restate the engine's pins, nor `scope`, whose history belongs in the cast's `derivation`; the engine SHALL refuse each at load in one line that names the cast and the key and says what to do instead. Beside its chain, the derivation is history for a person; the loader still reads each recording it cites (the requirement "The loader names a cast's derivation that cites the identity recording elsewhere").

#### Scenario: A cast that states the engine's pins

- **WHEN** the Chinese cast declares `model`, `revision` or `reference_mode`
- **THEN** the engine refuses at load, naming the cast and each key, and every request takes the engine's pinned model, revision and mode

#### Scenario: A cast that records its reference's history in scope

- **WHEN** the English cast declares `scope` with the history of its reference recording
- **THEN** the engine refuses at load in one line that names the cast and `scope` and says to move its text into the cast's `derivation` as `derivation.scope`

### Requirement: No copy of a script's narration is kept beside it

The engine SHALL neither write nor read a narration text kept beside an edition's script; every step that needs the narration SHALL read it from the script. A film that still keeps `content/<code>/narration.md` SHALL be refused at load and told to remove it.

#### Scenario: A script edited

- **WHEN** `filmkit edit` applies an edit to the Chinese script
- **THEN** it writes the Chinese sources that the edit changes, among the script, the cast, the readings, the declaration and the reference recording, and no narration text beside the script

#### Scenario: A narration verified

- **WHEN** the verifier binds an edition's narration
- **THEN** it reads the script's texts and compares no file of narration text with them

### Requirement: A take is bound to its reference recording by its content

Every step that binds a take to its edition's reference recording, or opens that recording for a take, SHALL take the recording at the edition's place and compare its SHA-256, its transcript and its treatment with those the take recorded, and SHALL NOT open or compare the path the take recorded.

#### Scenario: A reference moved with its bytes

- **WHEN** the Chinese reference recording moves from `assets/audio/narration-reference-clear.wav` to `assets/audio/zh/narration-reference.wav` with the same bytes
- **THEN** every kept Chinese take is still selected, and an audition of a kept take generates its candidates from the moved recording

#### Scenario: A reference with other bytes

- **WHEN** the recording at the edition's place holds other bytes than a take recorded
- **THEN** the selection refuses the take, naming it and the reference

### Requirement: An edition's text holds only the scripts its language reads

Narration SHALL refuse, before any speech model loads, an edition whose text holds a character of a script that its language neither writes nor reads as another language's, or whose reference transcript holds none of its language's own script.

#### Scenario: A text in a script its language does not write

- **WHEN** the English script's text holds a Han character
- **THEN** narration refuses before any speech model loads, naming the segment and the character's script

#### Scenario: English words in a Chinese text

- **WHEN** the Chinese script's text holds the Latin-script word Agent
- **THEN** narration accepts it, since Chinese reads Latin script as English

#### Scenario: A reference transcript in another script

- **WHEN** the Chinese cast's reference transcript holds no Han character
- **THEN** narration refuses before any speech model loads, naming the cast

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

### Requirement: The loader names a cast's derivation that cites the identity recording elsewhere

The loader SHALL refuse each recording that a cast's derivation cites outside `assets/audio/narrator-identity.wav`, with that destination, and each cast without a derivation that names it where the film holds one.

#### Scenario: The identity recording at its old place

- **WHEN** the Chinese cast's derivation cites `assets/audio/narration-reference.wav` as the recording every reference derives from, and the English cast's derivation names none
- **THEN** the refusal names it with its destination `assets/audio/narrator-identity.wav`
- **AND** the same refusal names the English cast as without a derivation that names it

### Requirement: The loader refuses a prompt's former fields and an entry page that breaks its rule

The loader SHALL refuse each line of the review prompt that names an edition's file, or a place below `build/artifacts` or `build/evidence`, by path, `{other}` or `{other_language}`, or groups the declared codes in braces, and an entry page that the entry page's rule refuses.

#### Scenario: A prompt of the former fields

- **WHEN** the review prompt names `ROOT/content/en/film-script.json` and `{{zh,en}}` in one line and cites `{other_language}` in another
- **THEN** the refusal names each line with its number and the field to use instead

#### Scenario: An entry page with a root language

- **WHEN** the entry page opens with `<html lang="zh-CN">`
- **THEN** the refusal names the page's root language with `mul`

#### Scenario: A prompt that names an output's place

- **WHEN** the review prompt names `ROOT/build/evidence/editions/{code}/audio-assembly.json`
- **THEN** the refusal names the line with its number and `{outputs}`

### Requirement: A segment takes its chapter from where it stands

A segment's chapter SHALL be the chapter of the declaration's skeleton that it stands in, and a script's segment SHALL NOT declare `chapter`, `chapter_index` or `chapter_title`. The engine SHALL derive the chapter's id, index and title from the skeleton and the edition's script, write them into each timeline segment, and refuse at load a segment that declares any of the three, saying what to do instead.

#### Scenario: A segment's chapter derived

- **WHEN** a segment stands in the chapter `build`, the second of the declaration's chapters, whose title the Chinese script gives
- **THEN** its Chinese timeline segment holds `chapter` `build`, `chapter_index` 1 and that title, and the picture and the documents read them there

#### Scenario: A segment that states its chapter's title

- **WHEN** a segment declares `chapter_title`
- **THEN** the engine refuses at load in one line that names the script, the segment and the key and says to remove it, since its place in the skeleton names the chapter

#### Scenario: A segment that names its chapter

- **WHEN** a segment of a script declares `chapter`
- **THEN** the engine refuses at load in one line that names the script, the segment and the key and says to move the segment into its chapter's `[[chapters.segments]]`

### Requirement: A script's pause policy holds no prose that no step reads

A script's `voice_performance` SHALL NOT declare `performance_intent`, `energy_curve`, `pacing_profile` or `provider_notes`. The engine SHALL refuse each at load, saying to remove it and to move any words that record how the voice, its reference or its takes were made or approved into the edition's cast `derivation`.

#### Scenario: Prose of the pause policy

- **WHEN** a script's `voice_performance` declares `pacing_profile`
- **THEN** the engine refuses when it loads with one line that names the script and the key and says to remove it and to move any words that record an approval into the cast's `derivation`

### Requirement: A language declares how a transcript's Latin-script words are heard

Each language's declaration SHALL state how a transcript's Latin-script words are heard, by their letters or by CMUdict's pronunciations; the engine SHALL refuse a declaration that states another way or none when it loads, naming the language and the field.

#### Scenario: How a language hears a transcript's Latin-script words

- **WHEN** the engine's tests declare `xb` with English's values, and its take's text holds "labelled" where the transcript holds "labeled"
- **THEN** the take differs by no unit by reading, as an English take does, and in `xa`, declared with Chinese's values, it differs by one

#### Scenario: A declaration that states no way of hearing them

- **WHEN** a language declaration names no way of hearing a transcript's Latin-script words, or one the engine does not hold
- **THEN** the engine refuses it when it loads, naming the language and the field

### Requirement: A film is built through one command of fifteen verbs

The engine SHALL offer a film one console command, `filmkit`, with the verbs `supply`, `check`, `adopt`, `edit`, `subset`, `narrate`, `qualify`, `plan`, `build`, `preview`, `verify`, `review`, `deliver`, `release` and `publish`, and no other command that a film's tasks or gates run. A refusal SHALL be one line on standard error with exit status 1, and a refusal that names a step to run SHALL name it as the verb that runs it.

#### Scenario: The surface

- **WHEN** the installed engine's commands are listed
- **THEN** `filmkit` is its one console command, and `python -m` runs no command of `filmkit.produce`, `filmkit.tools`, `filmkit.durations`, `filmkit.adoption`, `filmkit.supply`, `filmkit.delivery.verification`, `filmkit.delivery.reproduction`, `filmkit.delivery.release`, `filmkit.delivery.folder` or `filmkit.review.round`

#### Scenario: A refusal names its verb

- **WHEN** `stage-picture` is asked of an edition whose soundtrack is not assembled
- **THEN** it refuses in one line that names `filmkit build assemble:<code>`

#### Scenario: The preview among the verbs

- **WHEN** `filmkit --help` runs
- **THEN** its listing names the fifteen verbs, `preview` among them, and `filmkit preview --help` states `--chapter`, `--span` and `--audit-only`

#### Scenario: The subset among the verbs

- **WHEN** `filmkit subset --help` runs
- **THEN** it states `--dry-run`, and `filmkit --help` names `subset` among the fifteen verbs

### Requirement: A command's exit status tells a refusal from a failure to finish

Every verb SHALL exit 0 where it did what it was asked; 1 where the film or a gate said no, in one line on standard error, a declaration that the loader refuses among them; and 2 where it could not finish, an owner's exception with its traceback and a tool the host lacks in one line that names it. A command that a request ended SHALL exit with the status that names the request. A node's failure SHALL never count as its refusal.

#### Scenario: Done

- **WHEN** `filmkit supply` finds every supply as its pins state
- **THEN** it exits 0

#### Scenario: A refusal

- **WHEN** the dictionary that `filmkit supply` finds differs from its pinned SHA-256
- **THEN** it exits 1 with that one line

#### Scenario: A declaration the loader refuses

- **WHEN** a film still holds `content/voice-performance.json`, which the loader refuses, and `filmkit plan`, `filmkit build check`, `filmkit verify` or `filmkit check` runs
- **THEN** it exits 1 with the loader's problems in one line, `check` after printing each finding as its read-only mode does, and no record is written

#### Scenario: An exception

- **WHEN** an owner that a verb calls raises an exception that is no refusal of its own
- **THEN** the verb prints the traceback and exits 2

#### Scenario: A missing tool

- **WHEN** a verb or a node it runs needs a tool the host lacks: no `node`, `ffmpeg`, `ffprobe`, `exiftool` or Vale on the path, no rsync 3, no browser build where a tool drives the browser, or another canvas build than the engine draws with in the film's npm packages
- **THEN** it names the tool in one line and exits 2

#### Scenario: Outside any film

- **WHEN** a verb runs where no film's declaration stands, as with `FILMKIT_ROOT` naming an empty folder
- **THEN** it says so in one line and exits 2: no film was read, so nothing is refused

#### Scenario: A tool that crashes

- **WHEN** an engine tool of `tools.TOOLS` that a node runs, as the geometry check's, or the renderer that a render runs, ends with an error that nothing catches, or a signal ends it
- **THEN** it exits 2 or by the signal, the node's run is a failure with the outcome `error`, never its refusal, and `filmkit build` exits 2

#### Scenario: A render that does not finish

- **WHEN** the renderer that `render-picture` runs passes its deadline, a signal ends it, or it ends with a status other than 0 or 1
- **THEN** the render's receipt is written and states the exit, the node's run is a failure with the outcome `error`, and `filmkit build` exits 2, as `filmkit preview` does on such a render

#### Scenario: A players' check that cannot read

- **WHEN** the browser of the delivery's players' check does not launch, its read meets its deadline, or the browser ends while it reads
- **THEN** the check writes its receipt, which states why it did not finish, and exits 2; `filmkit deliver` delivers nothing and exits 2, and a page that fails its read stays the check's finding, with status 1

#### Scenario: A node that fails

- **WHEN** a node's owner raises an exception that is no refusal during `filmkit build all`
- **THEN** the node's record states the outcome `error`, no node downstream of it runs, the other edition's nodes do, and the command exits 2

#### Scenario: A request to end a render

- **WHEN** `filmkit build` is sent SIGTERM while a node runs a render
- **THEN** it ends the renderer, says so in one line and exits 143

#### Scenario: A request to end a light node

- **WHEN** `filmkit build` is sent SIGTERM while a node runs that holds no renderer, no narration process and no step of `narrate`
- **THEN** SIGTERM ends the command by its default action, which a shell reports as 143, with no line and no run record written for the node

### Requirement: One command checks a film's sources at once

`filmkit check` SHALL report at once every problem of the declaration as the loader reads it, every finding of the pinned source as supplied, every written source in another form, and, for every edition, every finding of the concept contract, the register, the readings, the caption terms, the references, the anchors and what the picture reads over its derived timeline. It SHALL refuse while one stands, reach its verdict where a script cannot be read, and name in a pass what it did not judge.

#### Scenario: Every finding at once

- **WHEN** the declaration names a missing cover and a thought holds 你们
- **THEN** one run names both and exits 1

#### Scenario: A picture that does not load

- **WHEN** an edition's composition throws as it loads and no question finds anything
- **THEN** the check reports that edition's picture reads as not judged and refuses nothing for them, exits 0, and its passing line names that edition's picture reads with the error

#### Scenario: Where no model is supplied

- **WHEN** `filmkit check --read-only` runs after `filmkit supply source tokenizer`, where no speech model's weights, browser or dictionary is supplied and no FFmpeg is installed
- **THEN** it runs to its verdict and writes no file

#### Scenario: A pass that judged everything

- **WHEN** every question judges and none finds anything
- **THEN** the passing line says that no question of the film's sources found anything

### Requirement: The source check holds the film's pins and pages to the engine's record

`filmkit check` SHALL also report every difference of the film's npm lock and Python lock from the engine's record of what it was released on, and every line of a review prompt that cites the runtime without "This edition".

#### Scenario: Another canvas in the film's lock

- **WHEN** the film's npm lock holds the canvas package at another version than the engine's record states
- **THEN** the check names both versions and refuses

#### Scenario: A prompt line that cites the runtime

- **WHEN** a review prompt's line cites `{duration}` and does not say "This edition"
- **THEN** the check names the line

### Requirement: A film's tests reach the engine through one interface

The engine SHALL offer a film's tests the module `filmkit.api` and one Node entry, `filmkit/picture/testing.mjs`, found through `filmkit.api.TEST_ENTRY`, which SHALL export `openComposition`, `openModules` and `derivedTimeline`; the last SHALL give the timeline `filmkit.api.derived_timeline` gives. `openComposition` SHALL compose the film's modules first; `openModules` SHALL resolve `filmkit/` and `film/` likewise. A release that changes a name of either SHALL say in its note what a film does.

#### Scenario: A film's composition test

- **WHEN** a film's Node test imports the entry, takes `derivedTimeline("zh")` and opens the composition on it
- **THEN** the composition draws the edition's scenes as the source check draws them

#### Scenario: A module edited in a copy

- **WHEN** a film's test opens its composition and a module under `picture/film/` is edited in the film's copy
- **THEN** the next open draws what the edited module draws

#### Scenario: A film's module test

- **WHEN** a film's Node test opens its unbundled modules through `openModules` and renders a time, the entry importing both `filmkit/<path>` and `film/palette.js`
- **THEN** each paint reaches the test's callback with its scene, and the film's modules are covered as they run

#### Scenario: An internal function of the composition

- **WHEN** a film's test evaluates `wrapName(“证据”, 230, 26)` through the handle of `openComposition`
- **THEN** it receives the lines the composition's own function returns

#### Scenario: The engine's own tests

- **WHEN** the engine's tests of the sample open a composition
- **THEN** they import the entry and no other module of the picture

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

### Requirement: What the check needs and what it writes

`filmkit check` SHALL need the pinned source supplied, the voice's pinned tokenizer for an edition whose language declares `pinyin-readings` and whose narration holds a watched occurrence, and, where the picture declares a font subset, the composed picture at its place; it SHALL need no model's weights, browser, dictionary or FFmpeg, and `--read-only` SHALL run no node of the build. It SHALL write only its record, verdict and occurrence plans below `build/`, none with `--read-only`.

#### Scenario: What a check writes

- **WHEN** `filmkit check` runs without `--read-only` on a film whose source, voice's tokenizer and, where its picture declares a font subset, composed picture are in place
- **THEN** it writes its record, its verdict and its occurrence plans below `build/` and no other file

#### Scenario: A font subset whose composition does not stand

- **WHEN** `filmkit check --read-only` runs in a film that declares a font subset and whose composed picture does not stand
- **THEN** it exits 1 and names under `subsets` the composed place and `filmkit build compose-picture`

### Requirement: The check binds each reference recording to its cast and to the identity recording

`filmkit check` SHALL refuse an edition's reference recording whose SHA-256 differs from its cast's. Where the film holds the identity recording, it SHALL refuse a cast whose derivation does not state the identity's SHA-256 and a chain of steps to the reference, as the requirement on a cast's chain states it. The source check SHALL bind each reference, the identity recording and each cast's digest, transcript and treatment, so that a change of any holds the narration until the check passes.

#### Scenario: A reference with other bytes

- **WHEN** the Chinese reference recording differs by one byte from the digest its cast states
- **THEN** `filmkit check` refuses at `references`, naming the edition, the recording and both digests, before any narration is asked

#### Scenario: A chain that ends at another recording

- **WHEN** the film holds the identity recording and the Chinese cast's last step states a `made_sha256` other than its `reference_sha256`
- **THEN** the check refuses, naming the cast, the step and both digests

#### Scenario: A transcript that its request did not say

- **WHEN** the last step states its request and its `text` differs from the cast's `reference_text`
- **THEN** the check refuses, naming the cast and the step

#### Scenario: A film without the identity recording

- **WHEN** the sample, which holds no identity recording, is checked
- **THEN** each reference's digest is compared with its cast's, and no chain is read

#### Scenario: A new voice holds the narration

- **WHEN** an edition's reference recording and its cast's digest change together
- **THEN** the plan calls the source check stale and the edition's narration not ready until `filmkit check` passes

### Requirement: One reading says whether the film holds the identity recording

Whether a film holds the identity recording SHALL have one reading, the loader's: a file at `assets/audio/narrator-identity.wav`, or a recording outside the editions' references that a cast's derivation cites (the requirement "The loader names a cast's derivation that cites the identity recording elsewhere"). The check, the edit and the source check SHALL ask it; where the film holds it only by such a citation, the check and the edit SHALL refuse, naming that place and each such citation.

#### Scenario: An identity recording held only by a citation

- **WHEN** the Chinese cast's derivation cites `assets/audio/narrator-identity.wav` and no file stands there
- **THEN** the check refuses at `references`, naming that place as the one to put the identity recording, and the Chinese cast with what it cites

#### Scenario: An edition whose cast cites nothing

- **WHEN** the English cast's derivation cites `assets/audio/narrator-identity.wav`, the Chinese cast's cites no recording, and no file stands there
- **THEN** the check refuses the Chinese edition at `references`, naming that place and the English cast with what it cites

### Requirement: A cast's derivation chains from the identity recording to its reference

Where the film holds the identity recording, a cast's derivation SHALL state the recording's `path` and `sha256` under `identity_root`, and one or more `steps` in order, each with its request (`mode`, `text`, `seed`) or `recorded`, and possibly `made_sha256`; the last SHALL state the cast's `reference_sha256` as `made_sha256`, its `reference_text` as `text` where it states a request, and its `reference_treatment`, or neither does. Of the rest, `references` reads only the recordings it cites.

#### Scenario: The chain's form

- **WHEN** the Chinese derivation's `identity_root` states the identity recording's `path` and `sha256`, its first step states `mode`, `text` and `seed` with its other settings, and its last step `recorded`, where its recording was approved, and `made_sha256`, the reference's digest
- **THEN** the chain stands

#### Scenario: A step without its making

- **WHEN** a step states neither a request nor `recorded`
- **THEN** the check refuses, naming the cast and the step

#### Scenario: A last step without its digest

- **WHEN** the last step states its request or `recorded` and no `made_sha256`, its prose naming the reference's digest
- **THEN** the check refuses, naming the cast, the step and `made_sha256`

### Requirement: A bound reference's treatment is its record's

Where the film holds the identity recording, `filmkit check` SHALL refuse a cast whose `reference_treatment` differs from the one its derivation's last step states, the two stating a treatment together or not at all, so that a shared voice makes the same requests in every film that binds it.

#### Scenario: A treatment that is not its record's

- **WHEN** the film holds the identity recording and the Chinese cast states a `reference_treatment` that its derivation's last step does not state
- **THEN** the check refuses at `references`, naming the cast and both treatments

#### Scenario: No treatment

- **WHEN** neither the Chinese cast nor its derivation's last step states a treatment
- **THEN** the check finds nothing of the treatment, and every take's request carries none

### Requirement: The supply supplies the parts that a run names

`filmkit supply` SHALL name its parts as its report does, in its order: `source`, `browser`, `dictionary`, `tokenizer`, `fonts` and `models`. It SHALL supply the parts named after the verb alone, in that order, or every part where none is named, and its report SHALL hold the supplied parts' entries alone. A word that names no part SHALL be refused in one line that names the six parts, before any part is supplied.

#### Scenario: Two parts named

- **WHEN** `filmkit supply dictionary source` runs for a film whose source and dictionary are served as pinned
- **THEN** it places the source and then the dictionary, its report holds the entries `source` and `dictionary` alone, and no browser build, tokenizer, whole font or model is installed

#### Scenario: The tokenizer alone

- **WHEN** `filmkit supply tokenizer` runs
- **THEN** it places the voice's `vocab.json`, `merges.txt` and `tokenizer_config.json` in the voice's folder, each holding its pin, its report holds the entry `tokenizer` alone, and no weights are downloaded

#### Scenario: No part named

- **WHEN** `filmkit supply` runs
- **THEN** it supplies the source, the browser build, the dictionary, the voice's tokenizer, the whole fonts and the models in that order, and its report holds the six entries

#### Scenario: A word that names no part

- **WHEN** `filmkit supply source dictionaries` runs
- **THEN** the verb exits 1 in one line that names the six parts, and nothing is supplied

### Requirement: The withdrawn source-only flag names its replacement

`filmkit supply --source-only` SHALL be refused, wherever it stands among the verb's words, in one line that names `filmkit supply source`, with exit status 1 and before any part is supplied. The flag SHALL stand in no help of the verb.

#### Scenario: The flag alone or beside a part

- **WHEN** `filmkit supply --source-only`, `filmkit supply source --source-only` or `filmkit supply source --source-only dictionary` runs
- **THEN** the verb exits 1 in one line that names `filmkit supply source`, and nothing is supplied

### Requirement: The picture reads draw each edition whose anchors keep their rules

Where `filmkit check` asks the picture reads, they SHALL draw each edition whose script keeps its anchors' rules and whose pronunciation reads, and judge each such edition whose picture loads, and SHALL record each other edition as not loaded, with the reason that the question `anchors` names it, whatever rule its script breaks, or that the question `declaration` or `readings` names its pronunciation; `picture_reads` SHALL name nothing that `anchors` names.

#### Scenario: A mark that opens and does not close

- **WHEN** an English anchored thought opens a mark that it does not close
- **THEN** the question `anchors` names the mark, `picture_reads` names nothing, the English picture reads are recorded as not loaded with that reason, and the Chinese picture is drawn and judged

#### Scenario: A pronunciation that does not read

- **WHEN** the Chinese pronunciation is missing, cannot be read, or is not an edition's pronunciation
- **THEN** the question `declaration` names it once where it is missing or cannot be read, and `readings` where it is not an edition's pronunciation, no other question names anything, the Chinese picture reads are recorded as not loaded with the reason that its pronunciation does not read, and the English picture is drawn

### Requirement: Every other question reads such a segment as one place

Where a segment's thoughts do not read, every question that reads a segment's words SHALL judge its words as one place named by the segment, or as none where it states no text, and SHALL read an exception that names one of its thoughts at that place; no question but the one that names the segment SHALL name anything of its thoughts.

#### Scenario: A counterexample in a segment whose thoughts do not read

- **WHEN** a segment whose thoughts do not read holds a concept's counterexample in its text
- **THEN** the concept check names it at the segment's place, as `en 01`, and names nothing of its thoughts

#### Scenario: An exception at a thought of a segment whose thoughts do not read

- **WHEN** a register exception at `en 01.2` keeps a form that the English segment 01's text holds, and that segment's thoughts do not read
- **THEN** the register names neither the form nor the exception, and the segment is named once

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

### Requirement: The edit removes each withdrawn key its table marks for removal

Where a source the engine writes whole holds a key that the engine's table of withdrawn keys marks for removal, `filmkit edit --successors` SHALL remove it and write that source in the engine's form, on a film that the loader refuses for those keys, and with `--dry-run` SHALL report each removal and write nothing; the loader's refusal of such a key SHALL name the verb.

#### Scenario: The removal's dry run

- **WHEN** `filmkit edit --successors --dry-run` runs on a film whose English script states `spoken_text` in each segment
- **THEN** it names the script, each segment and `spoken_text`, and no file changes

#### Scenario: The removal

- **WHEN** the same film runs `filmkit edit --successors`
- **THEN** no segment of the script states `spoken_text`, the script holds every other field as before in the engine's form, and the film loads

### Requirement: The check names once a segment whose thoughts do not read

`filmkit check` SHALL name once each segment whose text is not two or more complete thoughts joined, a missing text included: under `anchors` where the segment marks anchors whose plain thoughts or text it does not hold, and else under its edition's `readings`; and the check SHALL reach its verdict.

#### Scenario: A text edited by hand in an anchored segment

- **WHEN** the English segment 01's text holds " recording" after its last thought, and its anchored and plain thoughts do not
- **THEN** the question `anchors` names `en 01` once, no other question names it, the English picture reads are recorded as not loaded with that reason, and the check reaches its verdict

#### Scenario: A thought that ends no sentence

- **WHEN** the English segment 01's last thought ends without its full stop, in its anchored thoughts, its plain thoughts and its text alike
- **THEN** the question `readings` names `en`, segment 01 and its thought 2 once, and the check reaches its verdict

#### Scenario: A rule added to a normalization

- **WHEN** the English normalization gains a rule that respells "soundtrack", and no script is written
- **THEN** the question `readings` names no segment, and the check reaches its verdict

#### Scenario: A segment that states no text

- **WHEN** the English segment 01 states no text, no thoughts and no anchored thoughts
- **THEN** the question `readings` names `en`, segment 01 and that it states no text once, no question gives it a place, and the check reaches its verdict

### Requirement: An edit of the pronunciation keeps each take whose request differs only by the pronunciation's digest

For a segment that has no take under its request, the narration SHALL carry a standing take of the segment whose request differs from it only by the pronunciation's digest that the take's receipt states: its audio unchanged, its files named by its new fingerprints, its receipts stating them with its former ones. A carried take SHALL be judged again, as every take is. A segment whose spoken text the edit changes SHALL be narrated anew, and the dry run SHALL name each segment carried or generated.

#### Scenario: A declared word added

- **WHEN** the Chinese pronunciation gains a declared word that changes no spoken text, the Chinese edition holds a take of every segment, and the film runs `filmkit check` and `filmkit narrate`
- **THEN** the narration carries every Chinese take, synthesizes none and loads no voice model, and every recording keeps its bytes

#### Scenario: A respelling of one segment

- **WHEN** a new `homophone` rule changes the spoken text of segment 02 alone
- **THEN** the narration carries every other Chinese take and makes segment 02's take anew

#### Scenario: A dry run after an edit of the pronunciation

- **WHEN** the narration's dry run plans the Chinese edition after a new rule changes the spoken text of segment 02 alone
- **THEN** it names segment 02 to be generated and every other segment to be carried

#### Scenario: A carried take is judged again

- **WHEN** a take's text holds 长期 and its transcript 常期, and an edit that changes no spoken text declares 长期 as zhǎngqī in place of chángqī
- **THEN** the narration carries the take, and its judgment counts one unit by reading and its units line refuses it, as for a take made under the edited pronunciation

### Requirement: The assembly record names each recording by its segment and its audio

The assembly record SHALL name each recording it lays out by its segment and the SHA-256 of the take's audio, and by no file whose name a request gives, so that an edit that leaves every take's bytes leaves the record's bytes, and every node that reads the record, as they were.

#### Scenario: A declared word added

- **WHEN** the Chinese pronunciation gains a declared word that changes no spoken text, the narration carries every Chinese take, and the film is built again
- **THEN** the assembly runs again and its soundtrack, timeline, captions and record keep their bytes, and no stage, picture check, render, comparison, film package or film scan runs

#### Scenario: A recording renamed with its bytes kept

- **WHEN** every selected recording of an edition stands under another name with its bytes kept, the selection names it there, and the edition is assembled again
- **THEN** the assembly record keeps its bytes

#### Scenario: A respelling of one segment

- **WHEN** a new rule changes the spoken text of segment 02 alone and the narration makes its take anew
- **THEN** the assembly record names segment 02's new take by its SHA-256, and the stages and every node after them run again

### Requirement: A file the engine writes whole is replaced from a sibling

The engine SHALL make a file whole by filling a sibling beside it and replacing the target with that sibling. It SHALL name that sibling in one function, `repository.partial_beside`, which `write_bytes` and `supply_pinned` use, removing a file of that name first and creating the sibling anew, so that a survivor an ended process left does not refuse the write and nothing standing at the name is written through.

#### Scenario: A sibling an ended process left

- **WHEN** a process writes a file and is ended after filling the sibling and before replacing the target, and a later process with the same number writes that file
- **THEN** the write succeeds, the sibling is gone, and the target holds the later process's bytes

#### Scenario: Something else stands at the sibling's name

- **WHEN** a symbolic link or an unrelated file stands at the sibling's name before a write
- **THEN** the write fills its own new file there and replaces the target, and the link's target is unchanged

### Requirement: The film's skeleton is declared once

The film's declaration SHALL hold its chapters in order as `[[chapters]]`, each with its `id` and its segments in order as `[[chapters.segments]]`, each with its `id`, one or more `source_sections` and the `concepts` it states, if any. Chapter ids and segment ids SHALL each be unique in the film, and a declaration SHALL hold one chapter or more. The engine SHALL take the order of chapters and segments and each segment's chapter, source sections and concepts from the declaration alone.

#### Scenario: A film's skeleton

- **WHEN** the declaration holds three chapters and four segments, the second segment stating no concepts
- **THEN** every edition's script, as the engine reads it, lists those chapters and segments in that order, each segment with its chapter, and the concept check and the source check take each segment's concepts and source sections from the declaration

#### Scenario: A segment id given twice

- **WHEN** two segments of the declaration bear the id `03`
- **THEN** the engine refuses when it loads, naming `03` and both chapters

#### Scenario: A declaration without chapters

- **WHEN** the declaration holds no `[[chapters]]` and the scripts list their chapters and segments
- **THEN** the engine refuses when it loads, naming the declaration and the scripts whose skeleton it would hold

### Requirement: A script holds its edition's words by the skeleton's ids

An edition's script SHALL hold `chapters`, from each chapter's id to its title, and `segments`, from each segment's id to its title and its words. The loader SHALL refuse a script that lacks an id of the skeleton or holds another, naming each, one whose `chapters` or `segments` is a list, and a segment that declares `chapter`, `source_sections` or `concepts`, which the skeleton holds, or `source` or `timing_state`, which `filmkit edit --successors` removes.

#### Scenario: Ids that differ from the skeleton

- **WHEN** the English script holds no segment `05`, which the declaration holds, and holds a segment `05b`, which it does not
- **THEN** the engine refuses when it loads, beside the declaration's other problems, naming `05` as missing and `05b` as extra

#### Scenario: A script in the former form

- **WHEN** a script lists its segments, each with its `id`, `chapter`, `source_sections` and `concepts`
- **THEN** one refusal names the list with the form keyed by id, and each segment key with its place in `[[chapters.segments]]`

#### Scenario: A key the engine removes

- **WHEN** a script declares `source` or `timing_state`
- **THEN** the engine refuses when it loads, naming the script and the key, and says that `filmkit edit --successors` removes it

### Requirement: An edition's table holds its four own values

An edition's `summary`, `caption_terms`, `clarity_minimum_db` and `speaking_rate_limit` SHALL stand in its table, `[editions.<code>]`, and in no other table of the declaration. The loader SHALL refuse `[narration.flow] speaking_rate_limit`, naming the editions' tables where each line stands now.

#### Scenario: An edition added

- **WHEN** a film declares a third edition
- **THEN** its summary, its caption terms, its clarity floor, and its speaking-rate line where it states one, stand in its table and in no other

#### Scenario: A speaking-rate line under the flow

- **WHEN** the declaration states `[narration.flow] speaking_rate_limit = { en = 6.90 }`
- **THEN** the engine refuses when it loads, naming the key and `speaking_rate_limit` in `[editions.en]`, beside the declaration's other problems

#### Scenario: A key of the uncaptioned picture's way

- **WHEN** an edition's table states `uncaptioned_picture`, or `[picture]` states `capture` or `native_uncaptioned`
- **THEN** the engine refuses when it loads, naming each key and saying to remove it, since both pictures of an edition are drawn from their own stages

### Requirement: The source check holds each document's stated versions to the film's pins

`filmkit check` SHALL also report each version a document at the film's root (`NOTICE`,
`README.md`, `CONTRIBUTING.md`) states for a package that the film's `package.json` manifest or
`uv.lock` holds, where the stated version differs from the version the manifest or lock holds. It
SHALL name the document, the line, the package, the stated version and the held version, and
SHALL report nothing for a name the film holds in neither.

#### Scenario: A document naming another version

- **WHEN** the film's `NOTICE` states a version beside a package the film's manifest pins at another version
- **THEN** the check names the document, the line, the package, the stated version and the held version, and refuses

#### Scenario: A document that states the held versions

- **WHEN** every version a root document states for the film's packages equals the version the manifest or lock holds
- **THEN** the check finds nothing in the document and its outcome is unchanged

#### Scenario: A name the film does not hold

- **WHEN** a root document states a version beside a name that neither the film's manifest nor its lock holds
- **THEN** the check reports nothing for it

#### Scenario: A film without root documents

- **WHEN** the film holds none of `NOTICE`, `README.md` and `CONTRIBUTING.md` at its root
- **THEN** the check reports nothing for the documents

### Requirement: Each edition declares its picture words and caption size

Each edition SHALL declare its picture's words and caption size in `content/<code>/picture.json`, derived by the place rule: `words`, an object from a word id to its text, and `caption_size`, a positive whole number. The stage SHALL hand the edition's words and caption size, with its language's `picture` values, to the page as `film.picture`. A file that cannot be read, holds no `words` object of texts or no positive whole `caption_size` SHALL be refused naming the file.

#### Scenario: An edition's words reach its picture

- **WHEN** an edition declares `words` with the id `title` and a text, and its picture draws the word `title`
- **THEN** the picture draws that text and no other language's

#### Scenario: A word id the edition does not declare

- **WHEN** the picture asks for a word id the edition's `picture.json` does not hold
- **THEN** the draw is refused naming the id

#### Scenario: A third language declares its words in its folder

- **WHEN** a film declares a third edition and its `content/<code>/picture.json` holds its words
- **THEN** that edition's picture draws the third language's words with no change to engine code

### Requirement: A language declares its picture values

Each language declaration SHALL state its picture values under `[picture]`: the word the library draws on its illustrative chip (`illustrative`) and the size of a chapter title (`chapter_size`), a positive whole number. A declaration that holds no `[picture]` or lacks a field SHALL be refused when it loads, naming the language and the field.

#### Scenario: The illustrative chip's word

- **WHEN** the library draws the illustrative chip for an edition of language `en`
- **THEN** the chip's text is the `en` declaration's `illustrative` word

#### Scenario: A language declaration without its picture values

- **WHEN** a language declaration holds no `[picture]`
- **THEN** the engine refuses it when it loads, naming the language and `[picture]`

### Requirement: The headless picture tools open the composition with the edition's picture values

`caption-equivalence`, `frame-audit`, `motion-audit` and `detail-audit` SHALL set the edition's picture values as `film.picture` on the timeline they open the composition with, when it holds none, from the file `FILMKIT_PICTURE` names (`filmkit.picture.values.written`). The caption proof and picture gate records SHALL bind the edition's `content/<code>/picture.json` as `picture_values_sha256`.

#### Scenario: A tool opens a film whose assembled timeline holds no picture

- **WHEN** `caption-equivalence` or any of the three audits opens the assembled timeline of a film whose picture code reads `film.picture` and calls `word(id)`, and the edition's picture values file is named by `FILMKIT_PICTURE`
- **THEN** it draws the film's edition with its picture words and caption size

#### Scenario: The edition's picture file changes

- **WHEN** `content/<code>/picture.json` changes after a caption proof or a picture gate record was written
- **THEN** the record no longer passes its binding check

### Requirement: A film declares its picture values

A film's `[picture]` declaration SHALL state `title`; `palette`, its colours by role, stating the roles the library reads — `ground`, `row`, `line`, `ink`, `muted` and `evidence` — and its own; `faces`, the family names `latin`, `latinBold`, `cjk` and `cjkBold`; `camera`, the scene ids of `push`, `reveal` and `drift`; `head_ink`; `label` and `type`; and `chapter_hold`, in seconds from 0.2 to 5, 1.0 where the declaration names none. The engine SHALL hand them to the page as `film.picture`.

#### Scenario: A film without chapter_hold

- **WHEN** a film's `[picture]` names no `chapter_hold`
- **THEN** its films declare `film.picture.chapter_hold` 1.0

#### Scenario: A palette without a role the library reads

- **WHEN** a film's `[picture] palette` names no `ink`
- **THEN** the loader refuses it, naming the role

#### Scenario: Declared values reach the page

- **WHEN** a film declares its palette, faces, camera and ink
- **THEN** `film.picture` holds them, and `filmkit/palette.js` exports them

### Requirement: A chapter's first segment starts its picture where the card's hold needs it

The timeline SHALL start the picture of a segment whose gap kind is `chapter` `lead = max(0,
min(gap − 0.5, max(0.6 × gap, chapter_hold + 0.85)))` seconds before its voice, so that the
outgoing scene keeps its 0.5 s fade tail and the picture never starts after its voice. A segment
with any other gap kind SHALL start `0.6 × gap` before its voice, as before.

#### Scenario: A chapter gap that affords the hold

- **WHEN** the chapter gap is 2.5 s and the film declares `chapter_hold = 1.0`
- **THEN** the chapter's first segment starts 1.85 s before its first word, the card is fully
  opaque for 1.0 s, and the first scene begins 0.1 s after the card starts to leave

### Requirement: The check refuses a chapter pause that cannot afford the card's hold

`filmkit check` SHALL ask the question `chapter-pause`: for each edition with more than one
chapter whose script loads, a `designed_pauses.chapter` shorter than `chapter_hold + 1.35`
seconds SHALL be a finding that names the edition, the declared pause, the declared hold and the
least chapter pause. An edition of one chapter has no chapter boundary to pause at and SHALL
report no finding.

#### Scenario: A chapter pause under the least pause

- **WHEN** a film declares `chapter_hold = 1.0` and a chapter pause of 2.0 s
- **THEN** `filmkit check` exits 1 with a finding of `chapter-pause` naming the edition, 2.0, 1.0
  and 2.35 s

#### Scenario: The sample film

- **WHEN** `filmkit check` runs on the sample film, which declares `chapter_hold = 0.6` s
  and chapter pauses of 2.0 s and 2.5 s
- **THEN** `chapter-pause` reports no finding

### Requirement: A film declares a language the engine does not hold

A film SHALL declare a language the engine does not hold in one file `languages/<code>.toml` at its root, in the same form and with the same refusals as the engine's declarations. The engine SHALL admit a film's declarations when it reads the film, before it judges the film's editions, and SHALL refuse a declaration for a code the engine already holds, one whose code no edition of the film names, and one that does not load, each naming the file and leaving the language table as it was.

#### Scenario: A third language declared by the film

- **WHEN** a film declares editions `en`, `zh` and `xc`, holds `languages/xc.toml`, and no engine code changes
- **THEN** the film loads with three editions as equals in the declared order, each edition's places derived from its code

#### Scenario: A declaration for an engine-held language

- **WHEN** a film holds `languages/en.toml`
- **THEN** the engine refuses it, naming the file and that the engine declares `en`

#### Scenario: A declaration no edition names

- **WHEN** a film holds `languages/xc.toml` and no `[editions.xc]` table
- **THEN** the engine refuses it, naming the file and that no edition names `xc`

#### Scenario: A declaration that names an unknown rule

- **WHEN** a film's declaration names a register rule file the engine does not hold
- **THEN** the engine refuses the film when it loads, naming the file and the rules the engine holds

#### Scenario: A refused declaration leaves the language table as it was

- **WHEN** a film's declaration is refused
- **THEN** the engine's language table holds the same languages it held before the film was read

### Requirement: A film declares that its narration requires a passed text review

A film's declaration MAY hold `[text_review]` with `required`, a boolean false where absent. When it is true, the engine SHALL refuse a narration that loads a model, before any step, unless `content/review/text-review.json` holds an entry for the edition reading `pass` whose `script_sha256` equals the edition's script's SHA-256 now.

#### Scenario: A film that does not declare it

- **WHEN** a film whose declaration holds no `[text_review]` table narrates an edition with no record
- **THEN** the narration runs as before

#### Scenario: A passing record for the current script

- **WHEN** a film declares `[text_review] required = true` and the record's entry for the edition reads `pass` with the script's SHA-256 now
- **THEN** the narration runs

#### Scenario: A record without a passing verdict for the edition

- **WHEN** the film declares the requirement and the record is missing, has no entry for the edition, or reads `fail`
- **THEN** the narration is refused before any model loads, in one line naming the record and the edition

#### Scenario: A record made for another script

- **WHEN** the film declares the requirement and the edition's script changed after the record was made
- **THEN** the narration is refused before any model loads, naming both the recorded SHA-256 and the script's SHA-256 now

#### Scenario: A dry run

- **WHEN** the film declares the requirement with no passing record and the narration is a dry run
- **THEN** the plan is printed and the run is not refused

### Requirement: The text review record's form

When a film declares `[text_review] required = true`, the record at `content/review/text-review.json` SHALL be a JSON object holding `schema_version` 1 and `editions`, keyed by the film's declared edition codes, each entry holding exactly `script_sha256`, 64 lowercase hexadecimal digits, and `verdict`, `pass` or `fail`. The engine SHALL refuse a record of another form, naming an undeclared edition, or unreadable, in one line naming the record and the problem.

#### Scenario: A record for an undeclared edition

- **WHEN** the record holds an entry for an edition the film does not declare
- **THEN** the engine refuses it, naming the record and the edition

#### Scenario: An unknown key or another verdict

- **WHEN** an entry holds a key other than `script_sha256` and `verdict`, or a verdict other than `pass` and `fail`
- **THEN** the engine refuses the record, naming the record and the entry

### Requirement: The test entry exports the shared picture test kit

The Node entry SHALL also export `openEdition`, `registerFilmHooks`, `scenesThatPaint`, `emptySpeech`, `LIBRARY` and `PLAYBACK`. `openEdition(code)` SHALL open the film's modules from `PLAYBACK` on the code's derived timeline; `registerFilmHooks(root)` SHALL resolve `filmkit/` and `film/` for a direct import; the two picture assertions SHALL behave as the scenarios state.

#### Scenario: The picture assertions both films share

- **WHEN** a film's test calls `scenesThatPaint(composition, film)` and `emptySpeech(composition, film)` on an opened edition
- **THEN** `scenesThatPaint` returns the scenes drawn while each segment's voice runs and `emptySpeech` returns each run of speech longer than 0.5 s over an empty frame as `<segment>@<start>`

#### Scenario: An edition opened and a module imported directly

- **WHEN** a film's test calls `openEdition("zh")`, or calls `registerFilmHooks()` before importing a film module
- **THEN** the modules resolve `filmkit/` to `LIBRARY` and `film/` to `picture/film/`, and `openEdition` opens them from `PLAYBACK`

### Requirement: The film interface exports the listening plan

`filmkit.api` SHALL export `listening_plan`, the function `filmkit.review.listening_plan.listening_plan` gives: it writes the plan to the path it is given and returns the summary.

#### Scenario: The listening plan through the interface

- **WHEN** a film calls `filmkit.api.listening_plan(path)`
- **THEN** the plan is written to the path and the call returns its summary

### Requirement: The check holds each edition's folder to its declared places

`filmkit check` SHALL ask the question `edition-folder`: each entry in an edition's folder
`content/<code>/` that is none of `film-script.json`, `voice-reference.json`,
`pronunciation.json`, `readings.json` and `picture.json` SHALL be a finding naming the edition and
the entry's path below the film's root. A place that is missing SHALL NOT be reported here; the
declaration's question names it.

#### Scenario: A copy left in an edition's folder

- **WHEN** `content/en/player.html` stands beside the English edition's places
- **THEN** `filmkit check` exits 1 with a finding of `edition-folder` naming `en` and
  `content/en/player.html`

#### Scenario: A folder of its declared places

- **WHEN** each edition's folder holds only its places and nothing else
- **THEN** `edition-folder` reports no finding

### Requirement: The check holds the release's picture modules to the ones the composition reaches

Where a film's `[release] sources` is not empty, `filmkit check` SHALL ask the question
`picture-modules`: the `picture/film/**/*.js` modules `[release] sources` lists SHALL be exactly
the modules reachable from `picture/film/playback.js` through relative imports; each difference
and each relative import of a reached module that names no module under `picture/film/` SHALL be
a finding. A film whose `[release] sources` is empty SHALL report no finding.

#### Scenario: A module reached but not listed

- **WHEN** a module under `picture/film/` imports `./part.js` and `[release] sources` does not
  list it
- **THEN** `filmkit check` exits 1 with a finding of `picture-modules` naming that module

#### Scenario: A listed module no import reaches

- **WHEN** `[release] sources` lists a `picture/film/` module that no import from the entry
  reaches
- **THEN** `filmkit check` exits 1 with a finding of `picture-modules` naming it

#### Scenario: The sample film

- **WHEN** `filmkit check` runs on the sample film, whose `[release] sources` is empty
- **THEN** `picture-modules` reports no finding

### Requirement: The check reads each edition's summary in the edition's language

`filmkit check` SHALL ask the question `summary-language`: an edition whose summary holds a script
its language neither writes nor reads in another language SHALL be a finding naming the edition
and the script, an edition whose summary holds no character of a script its language writes SHALL
be a finding naming the edition, and one whose summary is written in another language its
language reads a script in SHALL be a finding naming the edition and that language.

#### Scenario: A summary in another script

- **WHEN** the Chinese edition's summary is written in English letters only
- **THEN** `filmkit check` exits 1 with a finding of `summary-language` naming `zh` and `en`

#### Scenario: A summary of no script

- **WHEN** an edition's summary holds only digits
- **THEN** `summary-language` names the edition

#### Scenario: A summary holding a script its language does not read

- **WHEN** the English edition's summary holds a Chinese character
- **THEN** `filmkit check` exits 1 with a finding of `summary-language` naming `en` and `han`

### Requirement: The engine renders the picture page from the film's declaration

The engine SHALL render each edition's picture page from the film's declaration: its title, its language tag, the frame's width and height, the duration and the font loads of the four declared faces. A film SHALL carry no `picture/index.html` page and no `picture/film/canvas.js` copy; the loader SHALL name `picture/index.html`, `picture/film/canvas.js` and `picture/film/palette.js` where a film still holds one, and `filmkit check` SHALL ask no `template` question.

#### Scenario: A staged page

- **WHEN** an edition's page is staged
- **THEN** it holds its title, language tag, frame, duration and the font loads of its four faces, and inlines the stylesheet and the composed script

#### Scenario: A page a film still carries

- **WHEN** a film holds `picture/index.html`
- **THEN** the loader names it as a removed file
