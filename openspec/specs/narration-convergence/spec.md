# narration-convergence Specification

## Purpose

Let an edition's narration settle by itself: judge every take by the lines the film already holds for a take, generate and choose candidates for what a line refuses, and name what cannot be settled as a question of the text.

## Requirements

### Requirement: Han characters are compared by reading

Where a transcript is compared with a take's text, two Han characters with the same reading, tone kept, SHALL count as the same unit. A character's reading SHALL be that of the declared word it stands in, a character that a `homophone` rule respells taking that of the declared word written at its place, and otherwise the dictionary's in its context. 的, 地 and 得 SHALL count as one only where the text says a particle. A take's record SHALL state its differing units by reading beside those by unit.

#### Scenario: A homophone in the transcript

- **WHEN** a Chinese take's text holds 在 and its transcript holds 再 at that place
- **THEN** the take differs by one unit and by no unit by reading

#### Scenario: Another tone

- **WHEN** a take's text holds 买 and its transcript holds 卖
- **THEN** the take differs by one unit by reading

#### Scenario: A character that is no particle

- **WHEN** a take's text holds 土地 and its transcript holds 土的
- **THEN** the take differs by one unit by reading

#### Scenario: A respelled word written in its own characters

- **WHEN** the film declares 去重 as qùchóng, the contract respells 去重 as 去虫, the take's spoken text holds 去虫 and its transcript holds 去重
- **THEN** the take differs by no unit by reading

#### Scenario: A respelled word where the text holds the reading respelled against

- **WHEN** the film declares 去重 as qùchóng, the contract respells 去重 as 去虫, the take's text holds 去众 and its transcript holds 去重
- **THEN** the take differs by one unit by reading

### Requirement: Latin units are compared by their letters and digits

Two units of Latin letters or digits SHALL count as the same by reading when their letters and digits are the same, and adjacent Latin units SHALL be joined where the other side writes them as one. A Latin unit and a Han character SHALL never count as the same. A number said and its digits SHALL stay different.

#### Scenario: The recognizer's spelling

- **WHEN** an English take's text holds "checks" and "backtest" and its transcript holds "check's" and "back test"
- **THEN** the take differs by units and by no unit by reading

#### Scenario: Another word

- **WHEN** a take's text holds "and" and its transcript holds "in"
- **THEN** the take differs by one unit by reading

#### Scenario: A number

- **WHEN** a take's text holds "ten" and its transcript holds "10"
- **THEN** the take differs by one unit by reading

### Requirement: An audition qualifies a take by the judgment's lines

An audition SHALL propose only a take that no line of the judgment refuses, a take above its clarity line before one for the ear, and SHALL name a proposed take for the ear as such; it SHALL record each take's lines and its counts by unit and by reading. The required phrase and the preference for an ending or a length SHALL order the qualified takes within each of those two kinds and qualify none.

#### Scenario: A take that a line refuses

- **WHEN** one take ends most quietly and differs from its text by one unit by reading, and another passes every line
- **THEN** the audition proposes the other take

#### Scenario: The required phrase

- **WHEN** two takes pass every line and only one transcript holds the required phrase
- **THEN** the audition proposes that take, and proposes the other when it is the only one

#### Scenario: A clearer take and one for the ear

- **WHEN** one take passes every line and reads 18.3 dB, and another holds the required phrase, ends more quietly and reads 17.6 dB under its 18.0 dB line
- **THEN** the audition proposes the first; when the second is the only take no line refuses, it proposes the second and names it for the ear

### Requirement: A take is judged by every line the film holds for a take

The engine SHALL judge a take of a thought by its length, its ending, its phrase ends, the sound after its last word, its opening, its unmarked pauses, the declared terms it says, its units, the reading rate of its captions and its speaking rate, and SHALL name every failing line at once. Each limit but those of the units and of the sound after the last word SHALL be the film's declaration or the constant of the engine's gate for that line, read from the function that gate asks.

#### Scenario: A take that fails two lines

- **WHEN** a thought that opens its recording begins in sound and ends abruptly with no declared release
- **THEN** its verdict names the opening line and the ending line together

#### Scenario: A declared release

- **WHEN** a take ends abruptly and the film's pause contract declares a release for its join
- **THEN** the ending line passes, as the assembly keeps that ending

#### Scenario: A thought that does not open its recording

- **WHEN** the second thought of a segment begins in sound
- **THEN** the opening line is recorded as not judged for it

#### Scenario: A take of one second or less

- **WHEN** a take is 0.8 s long
- **THEN** the length line fails, as the engine refuses such a recording

#### Scenario: A take the voice never ended

- **WHEN** a take holds under 4 s of speech and then quiet until it fills the 2,100 tokens its cast allows, 168.0 s
- **THEN** the length line fails, whatever its other lines say

#### Scenario: A take that ends abruptly and reads too fast

- **WHEN** an English take ends abruptly with no declared release and a cue of it reads at 26.7 characters per second
- **THEN** its verdict names the ending line and the `rate` line together

#### Scenario: A take that ends abruptly and is spoken too fast

- **WHEN** an English take ends abruptly with no declared release and reads 7.06 syllables a second against its edition's line of 6.90
- **THEN** its verdict names the ending line and the `speaking_rate` line together

### Requirement: A take is held to its words

A take SHALL be refused when a unit of its transcript differs from its text by reading, unless the owner's hearing settles its words. The limit SHALL be a constant of the judgment, stated in every judgment's record.

#### Scenario: A take whose transcript holds another word

- **WHEN** a take passes every other line and its transcript differs from its text by one unit by reading
- **THEN** the units line fails and the take is refused

#### Scenario: A take whose transcript is spelled otherwise

- **WHEN** a take's transcript differs from its text by three units and by none by reading
- **THEN** the units line passes

### Requirement: A take's clarity is judged only by a line the film declares for a single thought

Where a film declares a clarity floor and a thought margin, a take that reads under the floor, or under the floor less the margin for a thought the film declares as kept, SHALL be named for the ear and not refused for its clarity, unless the owner's hearing settles its clarity. Where a film declares a floor and no margin, a take's clarity SHALL be recorded and not judged, and the record SHALL say so. Without a floor, clarity SHALL NOT be measured. The rule SHALL be the one the sound gate asks.

#### Scenario: A film with a floor and no thought line

- **WHEN** a film declares a floor of 17.0 dB for an edition and no thought margin, and a take reads 15.0 dB
- **THEN** the take's record states 15.0 dB with no verdict against the floor and that a single thought has no line, and the clarity line refuses nothing

#### Scenario: A kept thought above its line

- **WHEN** a film declares a floor of 17.0 dB and a margin of 1.0 dB, keeps one thought, and that thought's take reads 16.5 dB
- **THEN** the clarity line passes for it, and a take of any other thought that reads 16.5 dB is named for the ear

#### Scenario: A thought under the line, heard by no one

- **WHEN** a thought's take passes every other line and reads 17.4 dB under an 18.0 dB thought line, and no record of hearing names it
- **THEN** the convergence generates no candidate for it, names it for the ear with its take's path, audio SHA-256, 17.4 dB and 18.0 dB, and exits 1, and the thought is not settled

#### Scenario: A thought under the line, heard on this take

- **WHEN** the film then records the owner's hearing of that take settling `clarity`
- **THEN** the thought is settled, and the judgment names nothing for the ear

#### Scenario: A thought under the line, heard on another take

- **WHEN** the film records a hearing settling `clarity` of another take of that thought
- **THEN** the thought is still named for the ear and is not settled

#### Scenario: A thought under the line that another line refuses

- **WHEN** a take reads under its thought line and also ends abruptly with no declared release
- **THEN** the take is refused by its ending line and its thought gets candidates, among which the convergence chooses by its margins as before

### Requirement: An edition's narration is judged as a whole

`python -m filmkit.narration.judge` SHALL judge every thought of the receipt the edition's cast declares and write one record of each thought's measures, lines and verdict, bound to the receipt, the script and the cast by their digests. It SHALL refuse, before any model loads, a receipt that does not hold exactly the script's thoughts. It SHALL exit 1 and name each refused thought with every failing line. It SHALL generate nothing, and judging unchanged takes again SHALL write the same record.

#### Scenario: Two refused thoughts

- **WHEN** one thought of a receipt opens its recording in sound and another ends abruptly
- **THEN** the command exits 1, names both thoughts with their lines, and its record lists both

#### Scenario: An accepted narration

- **WHEN** no line refuses a thought and no thought is for the ear
- **THEN** the command exits 0 and its record lists no refused thought

#### Scenario: A receipt that lacks a segment

- **WHEN** the script holds a segment the receipt does not
- **THEN** the command refuses and names the thoughts the receipt lacks

### Requirement: The selection's gates are asked about the narration

Where the narration's alignment of the receipt's recordings stands beside the receipt, a judgment SHALL ask the selection's own measure about each segment's pauses and declared terms, SHALL time its cues as the sound gate will, and SHALL refuse a thought whose pause, declared term or caption rate they refuse, naming the gate. Where no such alignment stands, the record SHALL say that the gates were not asked. In a convergence such a thought SHALL get candidates like any refused thought.

#### Scenario: A pause only the segment's alignment shows

- **WHEN** a take alone is fluent and the segment's alignment places its words either side of 0.9 s of quiet with no mark
- **THEN** the thought is refused by the gate's pause, gets a candidate, and is settled when the narration that follows passes the gate

#### Scenario: A cue only the segment's alignment shows fast

- **WHEN** a take alone reads each cue within the rate and the segment's alignment shows one of its cues, 32 characters, for 1.25 s
- **THEN** the thought is refused by `gate-rate` at 25.6 characters per second and gets candidates in the next round

### Requirement: A refused thought gets candidates without a person's input

`filmkit narrate` SHALL, for each thought a line refuses, generate a round's candidates at the audition's seeds, counted on across rounds, and judge each by the same lines, except a thought refused alike after its first round, which gets no candidate in a later plain round. It SHALL take no targets file, phrase or seed. It SHALL bind each choice into the cast's retakes, narrate and judge again, for the rounds asked for or until no thought is refused.

#### Scenario: One refused thought of two

- **WHEN** the second thought's take ends abruptly and the second of three candidates ends naturally
- **THEN** three candidates of that thought alone are generated, the second one's seed is bound, and the narration that follows is accepted

### Requirement: A choice takes the widest margin

Among the candidates no line refuses, the convergence SHALL choose the one with the widest margin from the lines that have one: its clarity above its line or floor, its unmarked pause nearest its limit below that limit, and its fastest undeclared caption cue below its language's reading rate, and its speaking rate below its edition's line, each as a share of that line; then the quietest ending, then the lowest seed.

#### Scenario: Two accepted candidates

- **WHEN** two accepted candidates read 1.8 dB and 0.9 dB above an 18.0 dB line
- **THEN** the candidate 1.8 dB above the line is chosen, whichever was generated first

#### Scenario: A short pause near its limit

- **WHEN** a take holds an unmarked pause of 0.19 s under a limit of 0.2 s and one of 0.25 s under 0.4 s
- **THEN** its margin is taken from the first pause

#### Scenario: A calmer take

- **WHEN** two accepted candidates of an English thought each read 1.8 dB above an 18.0 dB line, and their fastest cues read at 24.5 and 22.5 characters per second
- **THEN** the candidate at 22.5 is chosen, its margin 0.10 against the other's 0.02

#### Scenario: A slower take

- **WHEN** two accepted candidates of an English thought each read 1.8 dB above an 18.0 dB line, and their speaking rates read 6.60 and 6.85 against a line of 6.90
- **THEN** the candidate at 6.60 is chosen, its margin 0.043 against the other's 0.007

### Requirement: A thought that stays refused ends as a question of its text

After its rounds, the convergence SHALL try run-on takes for each thought still refused that another thought follows. A thought then still refused after its candidates, and not waiting for the owner's ear, SHALL be recorded as not narratable as written, one first refused when no round is left as refused with no candidate tried; the command SHALL exit 1 naming each with what each candidate failed and each later refusal its entry names. No line SHALL be lowered and no exception written for it.

#### Scenario: Candidates that all end abruptly

- **WHEN** every candidate of a thought ends abruptly and a take read on into the next thought ends naturally where it is cut
- **THEN** the run-on take's seed and run-on are bound and the thought is settled

#### Scenario: Nothing settles a thought

- **WHEN** every candidate of the film's last thought fails the ending line
- **THEN** the command exits 1, names the thought as not narratable as written and lists each candidate with its failing line, and the cast is unchanged

#### Scenario: A thought first refused by the last narration

- **WHEN** the narration after the last round makes another thought fail a line
- **THEN** that thought is named as refused with no candidate tried, not as not narratable, and the record holds its entry

#### Scenario: A thought first refused by `units` in the last narration

- **WHEN** the narration after the last round makes another thought fail `units` alone
- **THEN** that thought is named as refused with no candidate tried, and not for the owner's ear

#### Scenario: A choice the narration refuses, with no round left

- **WHEN** the one round's choice of the film's last thought passes every line alone and the selection's gate refuses its pause on the narration that follows
- **THEN** the command exits 1, names the thought as not narratable as written, its candidate as accepted when judged, `the run-on round was taken for take <seed>, which fails gate-pause` with the choice's seed, and that no thought follows it to read on into

#### Scenario: Refused by `units` and by another line

- **WHEN** a thought is refused alike and its take and each of its candidates fail another line beside `units`
- **THEN** the command exits 1 and names it as not narratable as written, its entry naming the places heard otherwise

### Requirement: A convergence keeps a record and repeats nothing

The convergence SHALL write a record that binds the receipt, the script and the cast by their digests, states the rounds and takes asked for, and holds, for each refused thought, the take it had, every candidate with its request's fingerprint and failing lines, every choice and the take it has now. A run with nothing missing and nothing refused SHALL generate nothing and leave the cast and the record as they are. A recording an earlier run left SHALL be judged again only under the same request.

#### Scenario: A second run

- **WHEN** the convergence runs again on an edition it settled
- **THEN** no take is generated, no narration runs, and the cast and the record are byte for byte the same

#### Scenario: A second run on an unsettled thought

- **WHEN** the convergence runs again after it named a thought as not narratable
- **THEN** it judges the candidates it left, generates none, and writes the same record

### Requirement: A convergence narrates what is due into the cast's receipt

The convergence SHALL narrate before it judges only when the receipt lacks a recording the cast asks for, or when a check's output is not of the receipt's recordings. It SHALL refuse a cast that declares another receipt than the narration writes. The narration from a bound seed SHALL give the candidate that was judged.

#### Scenario: A check's output of the recordings before

- **WHEN** the receipt holds every recording and the alignment beside it names another recording's digest
- **THEN** a narration is due

#### Scenario: The narration after a choice

- **WHEN** a candidate's seed is bound and its segment is narrated again
- **THEN** the thought's recording has the candidate's digest

### Requirement: A convergence that is asked to end leaves what it found

A request to end SHALL end the running narration first, by the engine's rules for a command with children. The record SHALL say that a run is under way from the run's first effect on, hold the candidates judged so far, and name no thought as unsettled. A next run SHALL narrate what the cast holds and go on. Where a narration was ended inside a thought and left its request started, the next run SHALL start nothing and SHALL name that file with the engine's refusal.

#### Scenario: Asked to end while it narrates

- **WHEN** the convergence is asked to end during the narration that follows a round
- **THEN** it ends that narration, says what asked, and its record holds the round's candidates and states that the run did not end

#### Scenario: Asked to end in its first narration

- **WHEN** a former record names a thought as not narratable and a new run is asked to end before it has judged
- **THEN** the record says that a run is under way and names no thought

#### Scenario: A request left started

- **WHEN** a narration was ended while it said a thought, and the convergence runs again
- **THEN** it exits 1 before any narration, names the thought's request file, and goes on once that file is removed

### Requirement: What the count refuses is the edition's refusal

What the selection, the binding or the decoding of the count refuses SHALL end the command with exit 1 and one line that names the refusal, after the record is written as ended with it. With a thought unsettled the count SHALL NOT be asked. An edition whose cast declares no performance recording with its alignment, or whose script declares no pause policy, SHALL NOT be asked either, and the command's exit SHALL be as without the asking. The record SHALL say why the count was not asked.

#### Scenario: A recording changed since its receipt

- **WHEN** the binding refuses a recording whose waveform differs from its record
- **THEN** the command exits 1 with one line that names it, and the record is ended with that refusal

#### Scenario: The selection refuses two thoughts

- **WHEN** the selection's gates refuse two thoughts
- **THEN** the command's one line holds both refusals

#### Scenario: A recording that FFmpeg cannot decode

- **WHEN** FFmpeg ends with an error for a selected recording, whatever caused it
- **THEN** the record's fit says `refused`, and the command's one line names the command that failed and holds the last line of the error that FFmpeg wrote

#### Scenario: An error line that holds control characters

- **WHEN** the last line that FFmpeg wrote holds an escape, a bell or a tab
- **THEN** the command's one line holds a blank for each

#### Scenario: A thought unsettled

- **WHEN** a thought is still refused after its rounds and waits for no ear
- **THEN** the count is not asked and the record says that thoughts are unsettled

#### Scenario: Nothing declared to count

- **WHEN** the cast declares no performance recording
- **THEN** the count is not asked, the record says so, and the command exits 0

### Requirement: A fault of the count ends the record and keeps its traceback

A fault of the count that is no refusal of the selection or the assembly SHALL be raised with its traceback, after the record is written as ended with the verdict `failed` and the fault's words. An error of the system that names no file by an absolute path, such as a decoder that is not installed, SHALL be such a fault. One that names a file by an absolute path, below the film's root or outside it, and a recording that is no WAV, SHALL be the edition's refusal, in one line.

#### Scenario: A record that lacks a segment

- **WHEN** the count ends in a `KeyError` for a segment that a record lacks
- **THEN** the command ends with that fault's traceback, and the record is ended with the fit `failed` and the fault's words

#### Scenario: A decoder that is not installed

- **WHEN** FFmpeg is not on the PATH when the recordings are decoded
- **THEN** the command ends with that fault's traceback, and the record's fit says `failed` and not `refused`

#### Scenario: A recording missing below the film's root

- **WHEN** a selected recording below the film's root is missing
- **THEN** the command exits 1 with one line that names the file, and the record's fit says `refused`

#### Scenario: A file named outside the film's root

- **WHEN** a recording or a receipt that the edition names by an absolute path outside the film's root is missing
- **THEN** the command exits 1 with one line that names the file, and the record's fit says `refused`

#### Scenario: A recording that is no WAV

- **WHEN** the selection reads a recording that is no WAV, or one that ends inside its header
- **THEN** the command exits 1 with one line, and the record's fit says `refused`

### Requirement: A declared term is one unit under both its forms

Where a transcript is compared with a take's text, a Latin unit whose whole word says a term the film declares, its display form or its spoken form in any case, SHALL count as that term, its possessive kept, in every edition; inside a compound its letters SHALL be compared as any other unit's. A Latin unit in other letters SHALL still differ in the English edition.

#### Scenario: A declared term in its display form

- **WHEN** a film declares the term NAME with the spoken form Naim, an English take's text holds "Naim's" and its transcript holds "Name's"
- **THEN** the take differs by one unit and by no unit by reading

#### Scenario: A declared term in other letters in English

- **WHEN** the same film's English take's text holds "Naim" and its transcript holds "Nime"
- **THEN** the take differs by one unit by reading

### Requirement: In Chinese speech one Latin unit of other letters may stand for a declared term

In the Chinese edition a declared term SHALL also count as the same as one Latin unit of other letters that holds a letter, says no declared term and is no other Latin unit of the edition's script. Two or more units, digits alone, a Han character and another Latin unit of the script SHALL still differ. The take's record SHALL name each unit that stood for a term, with its term.

#### Scenario: A declared term in other letters in Chinese speech

- **WHEN** the film's Chinese take's text holds "Naim 走的是另一条路。", its script's other Latin units are agent and git, and its transcript holds "Nime走的是另一条路。"
- **THEN** the take differs by no unit by reading, and its record names nime for NAME

#### Scenario: What still differs in Chinese speech

- **WHEN** that Chinese transcript holds, in the term's place, "Agent", "2024", "内姆", "Nime Nime", "Nime OK" or nothing
- **THEN** the take differs by at least one unit by reading

### Requirement: A reference that gives no first vowel stops the command in one line

Where a declared term's reference occurrence shows no two formants on its take, or shows none or does not stand as the selection aligns its segment, `judge`, `converge` and `audition` SHALL stop before they judge a thought against it or ask a candidate, with one line that names the reference and says to declare another occurrence, and with no traceback.

#### Scenario: On its take

- **WHEN** a film's reference occurrence 26.1 #0 of NAME shows no two formants on the receipt's take
- **THEN** `judge` exits with the one line "en: the NAME reference 26.1 #0 shows no two formants on its take; declare another occurrence of NAME as its en reference in [[narration.terms]]"

#### Scenario: In its segment

- **WHEN** the take alone shows two formants and the segment's alignment beside the receipt shows none at the reference
- **THEN** `judge` exits with one line that names the reference, says that the selection aligns its segment, and says to declare another occurrence, and writes no judgment record

#### Scenario: Not in its segment

- **WHEN** the take alone holds the reference and the segment's alignment places no word that says the term there
- **THEN** `judge` exits with one line that names the reference as not in the narration as the selection aligns its segment, says to declare another occurrence, and writes no judgment record

### Requirement: A settled edition is counted for its runtime

When its rounds end with no thought refused, the convergence SHALL count the edition by the functions of the node `select` and of the assembly's dry run, and the record's fit SHALL state, as counted, the runtime the assembly would give and the seconds of the rounding's fraction that the gaps and the credits take. An edition whose allocation the assembly accepts SHALL be recorded as `fits`, with exit 0. No count SHALL be said as a miss, nor a thought pause named to reach a runtime.

#### Scenario: An edition counted

- **WHEN** no thought is refused and the speech with its designed thought pauses, its designed gaps and its closing quiet comes to 1472.14 s, with 3 s of credits
- **THEN** the command exits 0, and the record's fit states `fits`, a runtime of 1476 s and 0.86 s taken by the gaps

#### Scenario: A long narration

- **WHEN** a settled edition's speech alone comes to 1590.79 s
- **THEN** the command exits 0, and the record's fit states the runtime its count gives, with no seconds missing and no thought pause named

#### Scenario: A fraction the gaps cannot take

- **WHEN** every gap with a weight already stands at the top of its range and the rounding leaves 0.40 s
- **THEN** the command exits 0, and the record's fit states `fits`, the runtime in whole seconds, no seconds taken by the gaps and 0.40 s by the credits

### Requirement: An edition that the assembly refuses is refused

An edition whose clips or gaps cannot be designed under the script's pause policy SHALL end the command with exit 1 and one line that names that refusal, after the record is written as ended with the verdict `refused`.

#### Scenario: Clips that cannot be designed

- **WHEN** the edition's clips cannot be designed for their thought levels
- **THEN** the command exits 1 with one line that names the design's refusal, and the record's fit says `refused`

### Requirement: The count changes nothing and keeps nothing

The count SHALL replace no take, change no pause policy and write no tracked file. Below `build/` it SHALL write only what the node `select` and the assembly's dry run write for the edition: the selection's two records and the assembly's decode work files. A run SHALL keep nothing of the count for the next: a second run SHALL say the same lines and write the same record. The dry run SHALL print and refuse as the runtime fit states.

#### Scenario: The files written

- **WHEN** a settled edition is counted
- **THEN** the cast, the script and every recording are byte for byte as they were, and the files written, run records apart, are the judgment's and the convergence's records, the selection's two records and the decode work files

#### Scenario: A second run on a counted edition

- **WHEN** the convergence runs again on an edition it counted, with nothing changed
- **THEN** it counts again, says the same line and writes the same record

#### Scenario: A run killed while it counts

- **WHEN** a run is killed between the selection and the end of the count
- **THEN** the record says that a run is under way and holds no fit, and the next run selects and counts again

### Requirement: A declaration the count does not take is refused before the run's first effect

The convergence SHALL refuse in one line, before it writes its record or narrates, a cast that declares `runtime_fit`, which nothing reads since an edition lasts as long as its narration, and a script whose pause policy the assembly refuses.

#### Scenario: A cast that still declares a reserve

- **WHEN** the cast declares `runtime_fit` with `reserve_seconds` of 0.5 s, or with no field
- **THEN** the command exits 1 naming the declaration, and no record is written

#### Scenario: A script that declares no thought range

- **WHEN** the script's pause policy declares no `thought_pause_range`
- **THEN** the command exits 1 with the policy's refusal in one line, and nothing has run

### Requirement: English words are also compared by their pronunciation

In an edition whose language declares that its Latin-script words are heard by CMUdict's pronunciations, a text's Latin unit that says no declared term SHALL also count as the same by reading as a transcript's unit when the transcript unit's first pronunciation in the engine's pinned CMUdict is one of the text unit's own readings: those the edition's pronunciation declares for that word, else CMUdict's first. A word it declares by letter names SHALL be compared by its letters only.

#### Scenario: Another spelling of the same word

- **WHEN** an English take's text holds "labelled" and its transcript holds "labeled"
- **THEN** the take differs by one unit and by no unit by reading

#### Scenario: A spelling that has the text's sound only as a later pronunciation

- **WHEN** an English take's text holds "half tiers" and its transcript holds "half tears", whose first pronunciation CMUdict gives as the verb "tear"
- **THEN** the take differs by one unit by reading

#### Scenario: A homophone

- **WHEN** an English take's text holds "their" and its transcript holds "there"
- **THEN** the take differs by one unit and by no unit by reading

#### Scenario: A word of another sound

- **WHEN** an English take's text holds "an" and its transcript holds "and"
- **THEN** the take differs by one unit by reading

#### Scenario: Another word's weak form

- **WHEN** an English take's text holds "or" and its transcript holds "are", which shares only its weak form with "or"
- **THEN** the take differs by one unit by reading

#### Scenario: A declared reading

- **WHEN** the edition's pronunciation declares "read" by its present-tense reading alone and a take's text holds "read" where its transcript holds "red"
- **THEN** the take differs by one unit by reading, and with no declaration it differs by none, since CMUdict lists the past tense first

#### Scenario: A word declared by letter names

- **WHEN** the edition's pronunciation declares "AI" by its letter names and a take's text holds "AI" where its transcript holds "I", or "eye"
- **THEN** the take differs by one unit by reading, though CMUdict lists "ai" first as the word "eye"

#### Scenario: Letter names heard as letters

- **WHEN** the same text holds "AI" and its transcript holds "A I"
- **THEN** the take differs by no unit by reading

#### Scenario: A language that hears its Latin words by their letters

- **WHEN** Chinese declares that its Latin-script words are heard by their letters, and a Chinese take's text holds "their" where its transcript holds "there"
- **THEN** the take differs by one unit by reading

### Requirement: Pronunciations are compared with primary stress, secondary stress read as none

Two pronunciations SHALL be the same when their phones and primary stresses are, with secondary stress read as none.

#### Scenario: Secondary stress against none

- **WHEN** an English take's text holds "catalogue" and its transcript holds "catalog"
- **THEN** the take differs by one unit and by no unit by reading

#### Scenario: Primary stress kept

- **WHEN** an English take's text holds "a" and its transcript holds "uh", which CMUdict stresses where "a" is weak
- **THEN** the take differs by one unit by reading

### Requirement: A word the dictionary does not hold, and a declared term, are compared as before

A Latin unit SHALL be looked up in the dictionary as it is written and then by its letters alone. A unit that the dictionary does not hold SHALL be compared by its letters and digits only, and a unit that says a declared term SHALL be compared as that term and by its letters only.

#### Scenario: A word the dictionary does not hold

- **WHEN** an English take's text holds "delivery's" and its transcript holds "delivery"
- **THEN** the take differs by one unit by reading

#### Scenario: A declared term

- **WHEN** a film declares the term Git, an English take's text holds "Git" and its transcript holds "get", which CMUdict also pronounces as it pronounces git
- **THEN** the take differs by one unit by reading

### Requirement: A judgment reads only the pinned dictionary

For an edition whose language declares its Latin-script words heard by CMUdict's pronunciations, a judgment SHALL read only the dictionary file the supply step placed, at the pinned SHA-256; where it is missing or differs, `judge`, `converge` and `audition` SHALL stop before any model loads, with one line that names the supply step. Its record SHALL name the dictionary's source and SHA-256 and the pronunciation's SHA-256. An edition of another language SHALL read no dictionary.

#### Scenario: No dictionary in place

- **WHEN** the supplied dictionary file is missing, or holds other bytes than its pinned SHA-256, and `judge` is asked about an English edition
- **THEN** the command exits 1 before any model loads, with one line that names `filmkit supply`

#### Scenario: A language that reads no dictionary

- **WHEN** no dictionary file is in place and `judge` is asked about the Chinese edition
- **THEN** the judgment runs as before and its record names no dictionary

#### Scenario: The record names the dictionary

- **WHEN** `judge` judges an English edition
- **THEN** its record names the dictionary's URL at its commit and its SHA-256, and the edition's pronunciation's SHA-256

### Requirement: The owner's hearing settles the lines it names for one take

A film MAY record in its declaration, outside each edition's pronunciation and cast, that its owner, the author it declares, heard one take of a thought, by the edition, the thought, the take's audio SHA-256, the lines settled (`units`, `clarity`), the listener, the date and a note. The judgment SHALL pass those lines of that take alone, judge every other line and take as before, keep the measures and name the listener and date; a line passed without the record SHALL record it as not needed.

#### Scenario: A take heard to say its words

- **WHEN** a take's transcript differs from its text by one unit by reading and the film records that the owner heard the take whose audio has that SHA-256, settling `units`
- **THEN** the units line passes, its record names the listener and the date, and the take's record still states one differing unit by reading

#### Scenario: A take heard clear

- **WHEN** a take reads 17.4 dB under an 18.0 dB thought line and the film records the owner's hearing of that take settling `clarity`
- **THEN** the clarity line passes, naming the listener and the date, and the take's record still states 17.4 dB

#### Scenario: A hearing of the words alone

- **WHEN** a heard take settles `units` alone and reads under its thought line
- **THEN** its units line passes and its clarity line names it for the ear

#### Scenario: A heard take that cuts a phrase end

- **WHEN** a take heard for its words and its clarity also cuts a phrase end
- **THEN** the take is refused by the phrase line alone

#### Scenario: Another take of the heard thought

- **WHEN** a convergence judges a candidate of a heard thought whose audio has another SHA-256
- **THEN** its units and clarity lines are judged as if no record stood

#### Scenario: A record the take does not need

- **WHEN** the film records a hearing that settles `units` for a take that differs from its text by no unit by reading
- **THEN** the take passes, and the units line's record says that the hearing was not needed

### Requirement: A malformed or stale record of hearing is refused

The loader SHALL refuse a record of an edition the film does not declare, a take that is no SHA-256, lines that are empty or name anything but `units`, `clarity`, `reference` or `readings`, a listener other than the film's declared author, and a second record of one take. The selection SHALL refuse, before it writes anything, each record that settles a line and whose take is not its thought's selected take, naming it. No convergence SHALL write a record.

#### Scenario: A listener who is not the owner

- **WHEN** a record names a listener other than the author the film declares
- **THEN** the loader refuses the declaration, naming the record and the author it expects

#### Scenario: A record that names no audio or no line

- **WHEN** a record's take is not 64 hexadecimal digits, its lines are empty or name `pause`, or a second record names the same take
- **THEN** the loader refuses the declaration, naming the record

#### Scenario: A record of another take at selection

- **WHEN** the film records a hearing of a thought whose selected take has another audio SHA-256
- **THEN** the selection exits 1, naming the record's edition, thought and take, and writes nothing

#### Scenario: A record of no thought

- **WHEN** the film records a hearing of the thought 14.9 and the edition's script holds no such thought
- **THEN** the selection exits 1, naming the record, and writes nothing

### Requirement: What judges a take binds no take's request

The pronunciations a judgment reads and the records of the owner's hearing SHALL enter no take's request, so every request and its fingerprint SHALL stay as they were before either existed.

#### Scenario: The sample's requests with both in place

- **WHEN** the engine plans every request of both sample editions with the dictionary in place and a record of hearing declared for one of the sample's thoughts
- **THEN** each segment's fingerprint and speech settings equal those recorded in the engine's golden requests, and a candidate's request SHA-256 equals the one planned without them

### Requirement: A thought for the ear waits for the owner's hearing

A thought for the ear by its clarity SHALL get no candidate, and one for the ear by `units` no candidate beyond the rounds and takes it was given; each SHALL wait for the owner's hearing. `converge` SHALL exit 1 while one waits, and `judge` while one waits by its clarity, naming it apart from the refused thoughts with the lines that hold it, its take's path and audio SHA-256, its clarity and line for `clarity`, and its transcript and places for `units`.

#### Scenario: A thought for the ear in a judgment

- **WHEN** `judge` judges an edition in which no line refuses a thought and one take, heard by no one, reads under its thought line
- **THEN** the command exits 1 and names that thought for the ear, apart from the refused thoughts, with the line `clarity`, its take's path, audio SHA-256, clarity and line

#### Scenario: A thought for the ear in a convergence

- **WHEN** the convergence ends with one thought under its clarity line and another that only `units` keeps refused
- **THEN** its record names both under `for_the_ear`, the first with the line `clarity` and the second with the line `units`, neither under `unsettled`, the count's reason is that a thought waits for the ear, and the command exits 1

#### Scenario: A thought for the ear beside an unsettled one

- **WHEN** the convergence ends with a thought for the ear by `units` and another whose every candidate fails the ending line
- **THEN** the count's reason is that a thought is unsettled, and the record names each under its own key

#### Scenario: A judgment of a take that `units` alone refuses

- **WHEN** `judge` judges an edition whose take of one thought `units` alone refuses, at one word
- **THEN** the command exits 1, names the thought refused by `units`, and names that word with its window in the take

### Requirement: A narration asks the plan before any model loads

`filmkit narrate`, and the narration `python -m filmkit.narration.narrate` run to narrate, SHALL refuse before any model loads while the plan calls the edition's narration not ready, naming each node before it that is not fresh with the verb that builds it. The narrations that the convergence of `filmkit narrate` runs SHALL not ask again.

#### Scenario: A retake before the source check

- **WHEN** the words of a thought of the Chinese script are edited for a retake and `python -m filmkit.narration.narrate --language zh --ids 24` runs before the source check has run again
- **THEN** it exits 1 before any step, in one line that names `check` and `filmkit build check`

#### Scenario: A seed bound into one edition leaves the others ready

- **WHEN** a seed is bound into the Chinese cast's retakes after the source check and both narrations ran, and the plan is asked whether the English narration is ready
- **THEN** it answers ready and fresh, so `filmkit narrate --edition en` is not refused on the source check's account

### Requirement: The verb narrates a stale narration though no take is due

Where the plan calls `narrate:<code>` stale, `filmkit narrate` SHALL narrate the edition once, reusing every take whose request is unchanged, so that the node is fresh after it, even where every take the cast asks for stands.

#### Scenario: The next engine

- **WHEN** a build made by one engine version is read by the next, every take standing
- **THEN** the plan calls each narration stale, no take's request has changed, and once `filmkit narrate` has narrated with every take reused, the narration is fresh

#### Scenario: A chapter's title

- **WHEN** the title of a chapter of the Chinese script is edited after a whole build
- **THEN** the plan calls the Chinese narration fresh, since a chapter's title is outside the part of the script that the narration reads

#### Scenario: A pause policy

- **WHEN** the pause policy of the Chinese script is edited after a whole build
- **THEN** the plan calls the Chinese narration stale, no take's request has changed, and once `filmkit narrate` has narrated with every take reused, the narration is fresh

### Requirement: A convergence releases a retake that no longer binds its thought's speech before it narrates

Before it first narrates, a convergence SHALL release each retake that `filmkit edit` would release over the current script and pronunciation, by the same rule; synthesis SHALL NOT refuse such a retake, for its spoken text or its run-on's words. Its record SHALL name under `retakes_released` the retakes its own run released, none where it released none; that key is exempt from "A convergence keeps a record and repeats nothing", so a run that repeats nothing after a release writes it empty.

#### Scenario: A neighbour changed by the pronunciation alone

- **WHEN** a change of the Chinese pronunciation changes the spoken text of 03.7, the source check has passed on that pronunciation, and 03.6's retake reads on into the former text
- **THEN** `filmkit narrate` releases 03.6's retake before it narrates, names it in its record, and narrates 03.6 at its segment's seed

#### Scenario: A thought the pronunciation alone respelled

- **WHEN** a change of the English pronunciation respells a word of 26.1, the source check has passed on that pronunciation, and 26.1's retake records the spoken text 26.1 had before
- **THEN** `filmkit narrate` releases 26.1's retake before it narrates, names it in its record, and narrates 26.1 at its segment's seed

#### Scenario: A run-on that still follows

- **WHEN** every retake of the edition records its thought's current spoken text, where it records one, every run-on retake reads on into the spoken text that follows its thought, and no run-on retake's current request stands refused
- **THEN** the convergence releases nothing, and its record names no released retake

#### Scenario: A run that repeats nothing after a release

- **WHEN** the convergence runs again on an edition it settled in a run that released 03.6's retake
- **THEN** no take is generated and no narration runs, the cast is byte for byte the same, and the record names no released retake and differs from the one before in that key alone, beside the measurement of its run

### Requirement: Each term reference is named heard or to be heard

`judge`'s and the convergence's records SHALL hold an entry `term_references`: each reference the edition declares, its take by path and audio SHA-256, and the hearing of that take naming `reference`, with listener and date, or that it is to be heard. Each record and `judge`'s summary SHALL count those to be heard. An assembled edition's listening plan SHALL say the same, a reference heard only where its soundtrack holds that take. This SHALL change no exit status, line, candidate or proposal.

#### Scenario: A reference no one has heard

- **WHEN** `judge` judges an edition whose 03.7 take holds the ETHOS reference, whose film declares a clarity floor and no per-thought line, no line refuses any thought, and no record of hearing names `reference` for that take
- **THEN** its record names the reference to be heard with the take's path and audio SHA-256, its summary counts one reference to be heard, and it exits 0

#### Scenario: A reference heard on its take

- **WHEN** the film records the owner's hearing of that take, by its audio SHA-256, naming `reference`
- **THEN** the record names the reference heard, with the listener and the date, and the take's terms line keeps the verdict its measures give

#### Scenario: Another take of the reference's thought

- **WHEN** a retake gives 03.7 a take whose audio has another SHA-256
- **THEN** the reference is named to be heard on the new take, and nothing is refused for the former record

#### Scenario: A convergence with a reference to be heard

- **WHEN** a convergence's edition holds no refused thought and no thought for the ear, and its reference is to be heard
- **THEN** the convergence settles the edition and exits 0, and its record names and counts the reference to be heard

#### Scenario: The listening plan

- **WHEN** the listening plan is derived for an assembled edition whose soundtrack holds a reference's selected take, and no record of hearing names that take
- **THEN** it names the reference to be heard beside the occurrences it lists

#### Scenario: A heard take the soundtrack does not hold

- **WHEN** a record names `reference` for the selected take of 03.7, and the soundtrack was assembled from another selection of segment 03
- **THEN** the listening plan names the reference to be heard

### Requirement: A hearing of a term reference settles no line and refuses nothing once stale

A record of hearing MAY name `reference` in its lines: the owner's hearing of the term reference its take holds, which settles none. The loader SHALL refuse it on a thought that holds no term reference of its edition. A record naming `reference` alone whose take is not its thought's selected take SHALL refuse nothing: the selection, an audition's binding and a new voice SHALL name it stale, and its reference to be heard on the take that replaces it.

#### Scenario: A hearing of a reference

- **WHEN** the film records the owner's hearing of the take that holds the ETHOS reference, naming `reference`
- **THEN** no line of that take passes or refuses by the record, and its terms line keeps the verdict its measures give

#### Scenario: A hearing of a reference where none stands

- **WHEN** a record names `reference` for the thought 05.1 and no term declares a reference in 05.1 of the record's edition
- **THEN** the loader refuses the declaration, naming the record

#### Scenario: A stale hearing of a reference

- **WHEN** a record names `reference` alone for 03.7's former take, and a retake gives 03.7 a take whose audio has another SHA-256
- **THEN** the selection writes its selection and exits 0, and its summary names the record stale and the reference to be heard on the new take

#### Scenario: A stale hearing that also settles a line

- **WHEN** a record of 03.7's former take names `units` and `reference`
- **THEN** the selection exits 1, naming the record, and writes nothing

### Requirement: A take is held to its language's reading rate

For an edition whose language declares a reading rate, the judgment SHALL refuse a take by the line `rate` when a caption cue of its thought reads above that rate, naming the cue and its rate, unless the film declares the cue's shown text for the edition in `[[captions.rate_exceptions]]`. Where the language declares no rate, or the edition's script declares no caption timing or no pause contract, the line SHALL be recorded as not judged. No record of the owner's hearing SHALL settle the line.

#### Scenario: A cue read too fast

- **WHEN** a take's cue "There is a market-data pipeline", 31 characters, starts on its first word and the next cue starts 1.20 s later
- **THEN** the take fails `rate`, and its verdict names the cue at 25.8 characters per second

#### Scenario: A declared cue

- **WHEN** the film declares that cue's text for the English edition with a reason
- **THEN** the line passes, and its record names the cue as declared

#### Scenario: A language without a rate

- **WHEN** a Chinese take is judged
- **THEN** its `rate` line is recorded as not judged, since the language declares no reading rate

#### Scenario: A script without caption timing or a pause contract

- **WHEN** an English take is judged and its edition's script declares no `caption_timing`, or no `voice_performance`
- **THEN** its `rate` line is recorded as not judged, since the script declares no caption timing or no pause contract

#### Scenario: A heard take with a fast cue

- **WHEN** the owner's hearing of a take settles `units` and `clarity` and one of its cues reads at 25.8 characters per second
- **THEN** the take is refused by `rate`

#### Scenario: No take reads in time

- **WHEN** every candidate of a thought, the run-on takes among them, reads a cue above the rate
- **THEN** the thought is named not narratable as written, each candidate listed with its failing `rate`, and no exception is written

### Requirement: A take's cues are timed as the sound gate will time them

The line SHALL time a thought's cues by the function that times the edition's cues, on the caption lines its segment authors in the thought or else those that function chooses from the thought's own words, as its segment's display copy sets them, each quote mark in the role the whole segment gives it, the take's words aligned with the thought's display text, and its pauses inside the thought shaped as the assembly shapes them. A take whose words the timing cannot place SHALL fail the line.

#### Scenario: Authored lines

- **WHEN** a segment authors its caption lines
- **THEN** each thought's cues are timed on the authored lines that fall in it

#### Scenario: Lines the reading rate chooses

- **WHEN** a segment authors no caption lines, a thought's last sentence has the grammar's lines A and B, together over 66 characters, B reads within the rate up to the next thought's first word but not up to the end of the least quiet after the thought, and the next thought's brief first line starts early
- **THEN** the thought's cues hold the lines that the edition's cues of the thought hold

#### Scenario: A quotation that closes in the next thought

- **WHEN** a straight quote opens in one thought and closes after a sentence's end in the next, whose last cue, "And so it went on and on and on to the end.", reads at 25.8 characters per second
- **THEN** that cue joins no cue before it, and the take fails `rate`, as the sound gate refuses the cue

#### Scenario: A pause inside a cue above its cap

- **WHEN** a pause with no mark inside a cue is longer than the script's inner pause cap
- **THEN** the cue is timed with that pause at the cap, as the assembly lays it out

#### Scenario: A respelled name

- **WHEN** a thought's spoken text respells a name that its display text writes otherwise
- **THEN** its cues are timed on the take aligned with the display text

#### Scenario: An alignment that misses its text

- **WHEN** the take's alignment with its display text misses a word
- **THEN** the take fails `rate`

### Requirement: A thought's last cue is held only by the least quiet after it

The line SHALL hold a thought's last cue past its last word only by the layout's least quiet: at a join, its least designed pause less two join margins of 0.065 s, less the declared lead where the next thought's first caption line, as the timing or, for a take alone, the phrasing chooses it, ends a sentence or at a semicolon, never under zero; at a segment's end, the tail guard or the recording's end if sooner, plus 0.4 of the next segment kind's least gap, or the closing pause after the last.

#### Scenario: A join inside a segment

- **WHEN** a thought's last cue of 49 characters runs 1.76 s from its first word to the end of its last, the thought range begins at 0.36 s, the declared lead is 0.1 s and the next thought's first caption line ends at no sentence's end or semicolon
- **THEN** the cue is held 0.23 s and reads at 24.6 characters per second, and the take passes `rate`

#### Scenario: A next line that ends a sentence

- **WHEN** a thought's last cue of 49 characters runs 1.76 s from its first word to the end of its last, the thought range begins at 0.36 s, the declared lead is 0.1 s and the next thought's first caption line ends a sentence
- **THEN** the cue is held 0.13 s and reads at 25.9 characters per second, and the take fails `rate`

#### Scenario: A thought that ends its segment

- **WHEN** a segment's last thought's recording runs 0.40 s past its last word, the tail guard is 0.30 s and a paragraph gap follows, whose range begins at 0.9 s
- **THEN** its last cue is held 0.66 s past its last word, whatever the clip's end waits for the voice

#### Scenario: A recording that ends within the guard

- **WHEN** a segment's last thought's recording runs 0.20 s past its last word, the tail guard is 0.30 s and a paragraph gap follows, whose range begins at 0.9 s
- **THEN** its last cue is held 0.56 s past its last word

#### Scenario: A next first line the reading rate breaks

- **WHEN** the segment's words are aligned, and the timing breaks the next thought's first sentence otherwise than the grammar, so that its first line ends at a semicolon or a sentence's end under one choice and not under the other
- **THEN** the thought's last cue is held by the least quiet that the timing's first line gives

### Requirement: A thought's last cue is counted from its first word

Where the timing starts a thought's last cue before its first word on the thought's own timeline, the line SHALL count that cue from its first word, and SHALL keep the cue before it ending where that early start ended it.

#### Scenario: A last cue that the bound makes brief

- **WHEN** a thought's last cue "And the last of it said.", 24 characters, runs from its first word at 1.00 s to the end of its last at 1.80 s, the thought range begins at 0.36 s, the declared lead is 0.1 s, the tail is 0.25 s and the next thought's first caption line ends a sentence
- **THEN** the cue is counted from 1.00 s to 1.93 s and reads at 25.8 characters per second, as the sound gate times it, and the take fails `rate`

### Requirement: A segment's cues are timed as the line times a take's

The gate `gate-rate` SHALL time each thought's cues on its segment's recording, decoded and shaped as the assembly does it, by the line `rate`'s function and bound, and SHALL shorten a thought's first cue by the quiet the design may remove before it, reading each join on the thoughts as the assembly levels them, and a segment's recording past its last word before a join's design moves that word, so that the sound gate refuses no cue of an edition the judgment accepts but a declared one.

#### Scenario: A first word inside the join's quiet

- **WHEN** a thought's first word is aligned before the middle of a heard quiet of 0.10 s at its join, and the design may remove that quiet
- **THEN** the thought's first cue is timed 0.10 s shorter

#### Scenario: A join that the levelling makes quiet

- **WHEN** a thought 6 dB louder than the next is levelled 2.27 dB down, so that the noise before the gain's change falls under the quiet's peak and the join's native quiet grows from 0.235 s to 0.405 s, past the thought range's 0.3 s, and the next thought's first word is aligned before the middle of the join's heard quiet of 0.10 s
- **THEN** the next thought's first cue is timed 0.10 s shorter

#### Scenario: A segment's last cue after a shortened join

- **WHEN** a segment's recording ends 0.15 s after its last word, the tail guard is 0.30 s, the closing pause is 2.6 s, and the design removes 0.10 s at a join before that word
- **THEN** the segment's last cue is held 2.75 s past its last word, as the layout holds it

#### Scenario: The sound gate refuses nothing the line passed

- **WHEN** the assembly lays out an English edition with a statement join at the thought range's low end, a question join and a segment's end
- **THEN** every thought with a cue that the sound gate finds above the rate and the film does not declare is refused by `gate-rate`

### Requirement: A convergence record names each later refusal once

A convergence's record SHALL name in a refused thought's entry, under `later_refusals`, each take the thought held when a later round began, a later run's round 1 among them, with that round and the lines that refused it, and each take the run's last narration refused after its last round, with no round. Each take and its lines SHALL be named once, by the entry's `first`, its first refusal, or by one item; an entry that names no later refusal SHALL hold no `later_refusals`.

#### Scenario: A choice the narration refuses

- **WHEN** round 1's choice of a thought passes every line alone, the selection's gate refuses its pause on round 1's narration, and round 2's choice settles the thought
- **THEN** the thought's entry names under `later_refusals` round 1's choice with round 2 and `gate-pause`, beside both choices and the take it has now

#### Scenario: A take refused again by the lines already named

- **WHEN** every round-1 candidate of a thought fails a line alone, so that it takes round 2 on its first take, refused by the same lines
- **THEN** its entry holds no `later_refusals`

#### Scenario: A choice the last narration refuses

- **WHEN** the run-on round's choice of a thought passes every line alone, and the narration after that round refuses it by `gate-pause`
- **THEN** the thought's entry names that choice under `later_refusals` with `gate-pause` and no `round` key, and the command names the thought as not narratable as written

#### Scenario: A second run after a later refusal

- **WHEN** the convergence runs again after a run whose last narration refused the run-on round's choice by `gate-pause`, and its judgment refuses the same take by the same lines
- **THEN** the entry's `later_refusals` is as the run before wrote it, and the run writes the same record

#### Scenario: A refusal a later run meets first

- **WHEN** a later run's round 1 takes up a thought whose take is refused by lines that neither its `first` nor an item names
- **THEN** the entry gains one item with round 1, that take and those lines

### Requirement: A thought's cues show the edition's cues of that thought

On the words the edition lays out, a thought's cues as the line times them SHALL show the edition's text of that thought in the edition's lines, except that the timing MAY join them otherwise than the edition does where the thought's own timeline times a line differently: it starts at the thought's first word, without the early start that the word before may give the first line, and ends at the least quiet after the thought, which the last cue's early start may carry to the cue before.

#### Scenario: A line that carries the next thought's dash

- **WHEN** a thought ends inside a quotation, its authored line She said "Stop. — carries the dash that opens the next thought, and that line reads at 30.4 characters per second in the edition and at 51.1 on the thought's own timeline
- **THEN** the edition and the line name the same cue, She said “Stop. —, and the film's one declaration of that text for the edition settles both

#### Scenario: A thought's last two lines joined on its own timeline

- **WHEN** a thought's last two lines, and the second part of it and came next., read at 24.6 and 9.0 characters per second in the edition, and on the thought's own timeline its last cue ends 0.13 s after its last word, the least quiet after the thought, so that came next. is shown under a second
- **THEN** there the two become one cue from 1.00 to 2.98 s at 18.2 characters per second, and the line passes the thought, as the sound gate passes both cues

#### Scenario: A thought's first two lines joined on its own timeline

- **WHEN** a thought's first line Then it waits; is shown 0.9 s from its first word, the edition starts it 0.1 s early, after the word before it, and the thought's next line follows it directly
- **THEN** on the thought's own timeline the two become one cue from 1.65 s, while the edition shows Then it waits; alone from 1.55 s, and the sound gate and the line pass every cue

#### Scenario: The cue before the last joined to the first on its own timeline

- **WHEN** a thought's lines are It reads the record;, then waits; and the film follows., the next thought's first line ends at a semicolon and is not started early in the edition, and the least quiet after the thought, less the lead that line may take, makes the last line brief on the thought's own timeline, whose early start ends then waits; under a second
- **THEN** on the thought's own timeline then waits; joins It reads the record;, while the edition shows the three lines apart

#### Scenario: A thought's last two lines joined in the edition

- **WHEN** the next thought's brief first line starts 0.1 s early and so ends a thought's last line every value. 0.99 s after its first word, and on the thought's own timeline that line, ended at the least quiet after the thought, starts early to a second where the joins are read
- **THEN** the edition joins it to the line before, The owner checks, every value., the thought's own timeline keeps the two apart, and the sound gate and the line pass every cue

### Requirement: A take's phrase ends are judged on the take as the assembly decodes it

The judgment SHALL judge a take's phrase ends on the take decoded as the assembly decodes a recording, by the function the assembly decodes with, on its first channel at the film's rate, and SHALL time the take's cues for the line `rate` on the same decoded samples, decoding each take once. A stop it records SHALL count its samples at the film's rate. The take's other lines SHALL keep their own samples.

#### Scenario: A phrase end that the decode cuts

- **WHEN** a take's phrase end falls in 6.5 ms on the take at 24 kHz and in 5.0 ms on the take decoded at 48 kHz, voiced where the fall begins
- **THEN** the line `phrase` fails and records that phrase end's stop, as the sound gate refuses it

#### Scenario: A phrase end that the decode holds

- **WHEN** a take's phrase end falls in 5.0 ms on the take at 24 kHz and in 8.0 ms on the take decoded at 48 kHz
- **THEN** the line `phrase` passes

#### Scenario: A take whose line `rate` is judged

- **WHEN** an English take is judged and its language declares a reading rate
- **THEN** the take is decoded once, and its phrase ends and its cues are measured on those samples

#### Scenario: A take whose line `rate` is not judged

- **WHEN** a Chinese take is judged and its language declares no reading rate
- **THEN** the take is decoded once for its phrase ends, and the line `rate` is recorded as not judged

#### Scenario: A line that keeps its own samples

- **WHEN** a take is judged
- **THEN** its ending, opening, pauses, terms and length are measured on the take at its own rate, its units on the recognizer's reading of the take and its clarity on the clarity measure's decode of it

### Requirement: A convergence releases a run-on retake whose cut no longer holds

Before it first narrates, and after a narration that fails, a convergence SHALL release each run-on retake of the cast whose thought's current request stands refused, write the cast, name each released retake once under `retakes_released` and in a `release` line of its report, and narrate again, the thought at its segment's seed. A narration that fails with no such request SHALL end the run with its failure, and the convergence SHALL release nothing for it.

#### Scenario: A cut refused in the run

- **WHEN** the convergence's narration makes segment 24 anew and synthesis refuses 24.10's run-on take
- **THEN** the convergence releases 24.10's retake, names it once in its record and its report, narrates again and judges the take of 24.10 made at its segment's seed

#### Scenario: A refusal that an earlier narration left

- **WHEN** a narration outside the convergence left 24.10's current request refused
- **THEN** `filmkit narrate` releases 24.10's retake before it first narrates and names it once

#### Scenario: A narration that fails for another cause

- **WHEN** a narration fails and no current request of a run-on retake of the cast stands refused
- **THEN** the convergence releases nothing and ends with the narration's failure

#### Scenario: A released thought that stays refused

- **WHEN** the take made at 24.10's segment's seed fails a line and a round remains
- **THEN** 24.10 gets candidates in that round, as any refused thought does

### Requirement: A take that holds a sound after its last word is refused

From the end of a take's last aligned item to the take's end, read on the take at its own rate, once the voice has held 0.2 seconds of heard quiet, a take that holds any frame heard above the heard line, voiced or not, SHALL fail the `tail` line, and the convergence SHALL retake its thought. The heard line SHALL be the one the assembly designs a join's quiet by. A take with no aligned item SHALL have the line recorded as not judged. No hearing SHALL settle the line.

#### Scenario: A breath after the last word

- **WHEN** 0.7 seconds after a take's last word and before its end, an unvoiced sound is heard for 0.6 seconds at about -50 dBFS
- **THEN** the `tail` line fails, the take is refused and its thought gets candidates

#### Scenario: A click after the last word

- **WHEN** a burst of 5 ms is heard above the heard line 0.4 seconds after the take's last word has decayed into quiet
- **THEN** the `tail` line fails

#### Scenario: A late consonant

- **WHEN** a stop's release is heard after a closure of 0.12 seconds that follows the take's last aligned item
- **THEN** the `tail` line passes

#### Scenario: A soft last syllable

- **WHEN** the last syllable reads -45 dBFS and the aligner ends the last item 0.2 seconds before the syllable ends
- **THEN** the `tail` line passes

#### Scenario: A voice that only decays

- **WHEN** nothing is heard after the take's last word until its end
- **THEN** the `tail` line passes

#### Scenario: A take with no aligned item

- **WHEN** the aligner places no item of a take
- **THEN** the `tail` line is recorded as not judged, with its reason

### Requirement: A whole narration by hand refuses a stale narration

A whole narration, `python -m filmkit.narration.narrate` with no `--ids` and no `--dry-run`, that the convergence of `filmkit narrate` does not run SHALL refuse before any model loads while the plan calls `narrate:<code>` ready and stale, in one line that names `filmkit narrate --edition <code>`. A narration of chosen segments and a dry run SHALL not refuse on that account.

#### Scenario: A whole narration by hand of a stale narration

- **WHEN** the plan calls `narrate:zh` ready and stale, as after an upgrade of the host's FFmpeg, and `python -m filmkit.narration.narrate --language zh` runs
- **THEN** it exits 1 before any step, in one line that names `filmkit narrate --edition zh`, and writes no record of `narrate:zh`

#### Scenario: A retake by hand of a stale narration

- **WHEN** the plan calls `narrate:zh` ready and stale and `python -m filmkit.narration.narrate --language zh --ids 06,07` runs
- **THEN** it narrates segments 06 and 07 into a partial record and writes no whole record of `narrate:zh`

### Requirement: A hearing of the readings settles no line and refuses nothing once stale

A record of hearing MAY name `readings` in its lines: the owner's hearing that its take says as declared each occurrence of its thought that the readings to hear list, which settles no line. A record whose lines are `reference`, `readings` or both, and whose take is not its thought's selected take, SHALL refuse nothing: the selection, an audition's binding and a new voice SHALL name it stale, and its occurrences to be heard on the take that replaces it.

#### Scenario: A hearing of the readings

- **WHEN** the film records the owner's hearing of 02.5's take, naming `readings` with the digest that the listening plan gives of 02.5's listed readings
- **THEN** no line of that take passes or refuses by the record

#### Scenario: A stale hearing of the readings

- **WHEN** a record names `readings` alone for 02.5's former take, and a retake gives 02.5 a take whose audio has another SHA-256
- **THEN** the selection writes its selection and exits 0, and its summary names the record stale and its occurrences to be heard on the new take

#### Scenario: A stale hearing that also settles a line

- **WHEN** a record of 02.5's former take names `units` and `readings`
- **THEN** the selection exits 1, naming the record, and writes nothing

### Requirement: A hearing of the readings binds the readings it heard

A record of hearing that names `readings` SHALL state `readings_sha256`, the digest that the listening plan gives of its thought's listed readings, and the loader SHALL refuse one that names `readings` without it or states it without naming `readings`. Where those readings no longer give it, the listening plan and the delivery SHALL name the record stale and the occurrences to be heard again on its take. A record's other lines SHALL NOT lapse when a declared reading changes.

#### Scenario: A hearing of the readings that states no digest

- **WHEN** a record names `readings` and states no `readings_sha256`, or states one and names only `units`
- **THEN** the loader refuses the declaration, naming the record and `readings_sha256`

### Requirement: A narration meets every refusal its inputs hold before its first effect

`filmkit narrate` SHALL refuse, before any edition asked writes its record or cast, with each line that each edition's inputs refuse where every run, or its first narration, reads them: the plan's readiness, the convergence's checks, the cast, each segment's recording, the recognizer and the aligner, the voice where the first narration generates a segment, and the count of processes where it narrates. It SHALL exit 1 with those lines and converge no edition while any edition asked is refused.

#### Scenario: A model not supplied

- **WHEN** the recognizer's folder holds no weights and `filmkit narrate --edition zh` runs
- **THEN** it exits 1, naming the recognizer and `filmkit supply models`, and writes no record and no cast

#### Scenario: The voice not supplied, every segment reused

- **WHEN** the voice's folder holds no weights, every segment's recording stands for the cast as it stands, and `filmkit narrate --edition zh` runs
- **THEN** no refusal names the voice, and the narration converges as it does today

#### Scenario: A recording left unresolved

- **WHEN** a segment's recording stands without its receipt and `filmkit narrate --edition zh` runs
- **THEN** it exits 1 naming the segment, writes no record and releases no retake into the cast

#### Scenario: A count that is no count

- **WHEN** `FILMKIT_NARRATION_PROCESSES` names no count, a segment is to be narrated, and `filmkit narrate --edition zh` runs
- **THEN** it exits 1 naming the count, and writes no record and no cast

#### Scenario: Every edition asked first

- **WHEN** an English narration left a request started and `filmkit narrate --edition all` runs
- **THEN** it exits 1 naming that file before the Chinese edition converges, no edition converges, and no model loads

#### Scenario: Weights placed with other bytes

- **WHEN** the voice's weights stand in its folder at the pinned revision with other bytes than the pin
- **THEN** no refusal before the first effect names them, and where a take is generated the narration fails as it loads the voice, exit 2

### Requirement: The plan names each record of hearing that the next selection refuses or whose take the next narration makes anew

For each edition whose narration it judges and calls ready, `filmkit plan` SHALL name, by the selection's own comparison and with no model loaded, as `refused`, each record of hearing that the selection would refuse, of a thought the script no longer holds or of a take that does not stand, and as `made anew`, each other record not named `kept` that settles a line of a thought in a segment that the next narration generates; under `--json`, each under `hearings` with its edition and its state.

#### Scenario: A record in a segment made anew

- **WHEN** the Chinese cast no longer holds the retake of a thought whose take a record of hearing settles for `units`, and `filmkit plan narrate:zh --json` runs
- **THEN** `hearings` names that record for zh as made anew, saying that the selection refuses it unless the new take has the same audio, and names no record of a thought outside that thought's segment

#### Scenario: After the narration

- **WHEN** the narration has made a thought's take anew with other audio, and a record of hearing that settles `units` still names the earlier take
- **THEN** the plan names the record for zh as refused, with the line the selection refuses it with

#### Scenario: A record of a thought the script does not hold

- **WHEN** a record of hearing names a thought that the Chinese script no longer holds, in a segment that the script no longer holds or in one that the next narration generates
- **THEN** the plan names it for zh as refused, with the line the selection refuses it with

#### Scenario: A record of a term reference alone

- **WHEN** a record names `reference` alone, for a take that is not the selected take of a thought the script holds
- **THEN** the plan does not name it, since it refuses nothing

#### Scenario: A fresh narration

- **WHEN** the Chinese narration is fresh and each record of hearing names its thought's selected take
- **THEN** `hearings` names no record of zh

### Requirement: A thought the recognizer refuses alike gets no further plain round

After its first round, the convergence SHALL hold a thought refused alike when its take and each plain candidate of that round, at least two, fail `units` with one place of its text heard otherwise in each, as the comparison by reading names places on its cheapest alignment, a unit added apart from any unit of the text. Such a thought SHALL get no candidate in a later plain round and SHALL keep its run-on round.

#### Scenario: One place heard otherwise in every take

- **WHEN** the recognizer hears the third word of a thought as another word in its take and in each candidate of round 1
- **THEN** no candidate of round 2 is generated for it and its run-on candidates are

#### Scenario: Refusals that differ

- **WHEN** the recognizer hears a thought's second unit otherwise in its take and the first candidate of round 1, and its fifth unit otherwise in the other two
- **THEN** the thought gets its candidates in round 2 as any refused thought does

#### Scenario: A unit added beside a unit replaced

- **WHEN** one take of a thought holds a word added before its fifth word, and its other takes of round 1 hold its fifth word replaced
- **THEN** the takes share no place, and the thought gets its candidates in round 2

#### Scenario: One candidate a round

- **WHEN** `--takes 1` is asked and the recognizer hears one word of a thought otherwise in its take and in its one candidate of round 1
- **THEN** the thought is not refused alike and gets its candidate of round 2

### Requirement: A take records each place heard otherwise with its window

A judged take whose transcript differs from its text by reading SHALL record each place heard otherwise, with the text's unit, or the heard unit where one is added, and its window: the start and end seconds in the take of the aligned items that hold it, or the gap between them for a unit added. A place whose take's alignment does not cover the text SHALL be recorded without a window, and the judgment SHALL go on. `judge` SHALL name each place with its window beside a refusal by `units`.

#### Scenario: A word heard otherwise

- **WHEN** a take's transcript holds another word for the third word of its text
- **THEN** its record names the third word heard otherwise with the start and end, in the take, of the aligned items that hold it

#### Scenario: A take the alignment does not cover

- **WHEN** a take's aligned items do not cover its spoken text and its transcript differs from it at one word
- **THEN** its record names that word heard otherwise with no window, and every other thought of the edition is judged

### Requirement: A thought that only `units` keeps refused waits for the owner's ear

After its last round, a thought still refused whose take and every candidate the run judged `units` refuses, and of which one take or more no other line refuses, SHALL wait for the owner's ear with the take the convergence would choose among those that `units` alone refuses, the cast left as it is. Once a record of hearing names that take with `units`, the next run SHALL bind it as a choice of its kind is bound, generating no candidate.

#### Scenario: The ear after the run-on round

- **WHEN** the recognizer hears one word of a thought otherwise in its take and in every candidate, run-on candidates included, and each fails `units` alone
- **THEN** the command exits 1 naming the thought for the owner's ear with its take's path, audio SHA-256 and transcript, and the word with its window in the take, and the cast is unchanged

#### Scenario: Takes refused at different places

- **WHEN** every take of a thought fails `units` alone, at its second word in some takes and at its seventh in others
- **THEN** after its rounds it waits for the owner's ear, with each place of its take named

#### Scenario: A run-on candidate that passes

- **WHEN** a thought is refused alike after round 1 and one of its run-on candidates passes every line
- **THEN** that candidate is bound and the thought is settled, as a run-on choice is

#### Scenario: The film's last thought

- **WHEN** the film's last thought is refused alike after round 1, and no thought follows it to read on into
- **THEN** it gets no further candidate and waits for the owner's ear

#### Scenario: A candidate heard by the owner

- **WHEN** a record of the owner's hearing names the candidate the convergence named for the ear, with the line `units`, and the convergence runs again
- **THEN** it binds that candidate, generates no candidate, and the thought passes `units` with that record and is settled

#### Scenario: Candidates a former run left

- **WHEN** a thought's entry holds candidates of round 2 that a former run left, and this run finds the thought refused alike after round 1
- **THEN** the take named for the ear is the thought's take or a candidate this run judged, and a record of hearing of it binds it on the next run

### Requirement: A take for the ear by `units` names its clarity line too

Where the take named for the owner's ear by `units` also reads under its clarity line with no hearing that settles its clarity, its entry under `for_the_ear` and the command's line for it SHALL name both lines, with its clarity and line beside its transcript and places, so that one record of hearing settles both.

#### Scenario: A take for the ear under its clarity line too

- **WHEN** the take named for the ear by `units` also reads under its clarity line with no hearing that settles its clarity
- **THEN** its entry and the command's line for it name `units` and `clarity`, with its transcript, places, clarity and line, and one record of hearing of both lines settles the thought

### Requirement: A narration keeps a heard take whose own request stands

When a narration makes a segment anew, a thought whose take a record of the owner's hearing names SHALL keep that take's bytes where its own request equals the take's but for the segment's fingerprint and the pronunciation part's digest, and the take's recording stands with the record's audio SHA-256. The narration SHALL reuse it and make the segment's other thoughts, and its dry run SHALL name each thought it keeps. A thought whose own request changed SHALL be made anew.

#### Scenario: Another thought of the segment retaken

- **WHEN** records of hearing settle `units` for the takes of a segment's second and third thoughts, the cast releases the retake of its first thought, and the narration makes the segment anew
- **THEN** the second and third thoughts keep their recordings' bytes at their new names, each receipt stating the new request and the former fingerprint, the selection settles `units` for each by its record, and no record of the segment is refused

#### Scenario: The thought's own request changed

- **WHEN** a record of hearing settles `clarity` for a thought's take and the cast's reference recording changes
- **THEN** the thought is made anew, and the selection refuses its record as naming another take than the selected one

#### Scenario: A recording that is not the heard audio

- **WHEN** a record names a take of a thought whose own request stands, and the recording at that receipt's path hashes to another SHA-256
- **THEN** the thought is made anew

#### Scenario: A record of the readings heard

- **WHEN** a record names `readings` for a heard take whose segment the narration makes anew, and the thought's own request stands
- **THEN** the thought keeps its take's bytes, and the record stands or lapses as it would on that take left standing

#### Scenario: The dry run

- **WHEN** the narration's dry run plans a segment anew with records of hearing of two of its thoughts whose own requests stand
- **THEN** it names the segment to be generated, keeping those two thoughts

### Requirement: The plan names each record of hearing whose take the next narration keeps

For each edition whose narration it judges and calls ready, `filmkit plan` SHALL name as `kept` each record of hearing that settles a line of a thought in a segment that the next narration generates and whose take the narration keeps for that thought, as a narration keeps a heard take whose own request stands; under `--json`, each under `hearings` with its edition and its state.

#### Scenario: A record whose take the narration keeps

- **WHEN** the Chinese cast no longer holds the retake of one thought of a segment, a record of hearing settles `units` for the take of another thought of that segment that the receipt holds, that thought's own request is unchanged, and `filmkit plan narrate:zh --json` runs
- **THEN** `hearings` names that record for zh as kept

### Requirement: A thought spoken too fast gets its candidates from the rate references

A thought that the `speaking_rate` line refuses SHALL get its candidates from its edition's rate references, the tempo nearest 1 first, whichever round first refuses it. It SHALL move to the next tempo only where that line refuses every candidate the run judged at the present one, and past the last tempo it SHALL stay there at new seeds.

#### Scenario: A thought spoken too fast

- **WHEN** 27.14 is refused by `speaking_rate` alone and the cast holds rate references at tempo 0.97 and 0.92
- **THEN** its first round's candidates are narrated from the 0.97 reference, and only where none of them is accepted does a later round narrate them from the 0.92 reference

#### Scenario: A candidate slow enough that another line refuses

- **WHEN** 28.5's three candidates at tempo 0.92 read 6.15, 6.62 and 6.30 against a line of 6.90, each refused by `units` alone, and the cast also holds tempo 0.85
- **THEN** the next round narrates it at tempo 0.92 again, at new seeds

### Requirement: A refused thought keeps the reference it was narrated from

A thought already narrated from a rate reference SHALL get its candidates from that tempo, or from a slower one where its speaking rate is refused; every other thought that the `speaking_rate` line does not refuse SHALL get them from the edition's reference. A candidate SHALL be left out only where the thought's take was narrated at its seed from the same reference.

#### Scenario: A slowed take that another line refuses

- **WHEN** 27.14's take, narrated at tempo 0.92, reads under its line and is refused by `ending`
- **THEN** its candidates are narrated at tempo 0.92

#### Scenario: The seed of the take the thought had

- **WHEN** 17.4's take was narrated at seed 99722 from the edition's reference and a round narrates it at tempo 0.92
- **THEN** the round narrates its candidate at seed 99722 too

#### Scenario: A thought refused for its ending alone

- **WHEN** a thought's take ends abruptly and its speaking rate is under its line
- **THEN** its candidates are narrated from the edition's reference

### Requirement: An alignment's timeline is ordered

For every item of an alignment in order, the selection SHALL require a finite start and end, an end not before
its start, a start not before the previous item's start, and a start not before the previous item's end. It
SHALL refuse an alignment that breaks one of these, naming the item and the property, before the soundtrack
places the take or the captions time the cues. A span whose start and end are equal SHALL stand.

#### Scenario: A timeline that runs backwards

- **WHEN** an alignment's third item starts before its second item's start
- **THEN** the selection refuses it, naming item 3 and the start that precedes the previous start

#### Scenario: A span that begins before the previous item ends

- **WHEN** an alignment's fifth item starts before its fourth item's end
- **THEN** the selection refuses it, naming item 5 and the overlap

#### Scenario: A span that ends before it starts

- **WHEN** an alignment's item ends before it starts
- **THEN** the selection refuses it, naming the item

#### Scenario: A time that is not finite

- **WHEN** an alignment's item holds a start or end that is not a finite number
- **THEN** the selection refuses it, naming the item and the field

#### Scenario: A zero-length span stands

- **WHEN** an alignment's item for a word the aligner could not place has its start and end equal, as 3,884
  items of the three films' caches do
- **THEN** the selection passes the alignment, since no consumer reads a word's own width

#### Scenario: The films' caches pass

- **WHEN** the selection checks the 1,269 alignment records the three films' caches hold
- **THEN** every one passes and no film's output changes

### Requirement: A receipt's work folder is named after its whole path

A receipt's work folder SHALL stand below `build/runtime/work/narration-processes/`, named by the receipt's path from the film's root with its suffix taken off and its separators joined, followed by a short digest of that path, so that two receipts whose paths differ are given two folders. Clearing a receipt's work SHALL remove its own folder and no other.

#### Scenario: Two receipts whose paths differ only by a separator

- **WHEN** one receipt stands at `…/zh-ear-first/…` and another at `…/zh/ear-first/…`
- **THEN** the two are given different work folders, and clearing the first leaves the second

#### Scenario: One receipt narrated twice

- **WHEN** the same receipt is narrated again
- **THEN** its work folder has the name it had, and the run clears it before it starts

### Requirement: A narration holds the work folder of its receipt

A narration SHALL hold its receipt's work folder for the run: it SHALL refuse to start while another run holds that folder, in one line naming the run and its process, and SHALL remove nothing that run left. A folder whose holder has ended SHALL NOT refuse a later run.

#### Scenario: Two runs of one receipt

- **WHEN** a narration of a receipt runs while another narration of the same receipt holds its work folder
- **THEN** the second refuses in one line naming the first's process, and the first's work folder is unchanged

#### Scenario: A holder that has ended

- **WHEN** a run was killed and left its work folder's holder behind
- **THEN** the next run of that receipt starts and clears the folder

### Requirement: A refused retained recording is one line

A narration whose retained recording, its receipt, request file or joins differ from what binds them SHALL exit 1 with one line that begins with the edition's code and names the difference, as it does for a refused cut or a refused process.

#### Scenario: A retained take that does not bind

- **WHEN** a retained take's request file differs from the recording's
- **THEN** the command exits 1 with one line that begins with the edition's code and names the difference, and prints no traceback
