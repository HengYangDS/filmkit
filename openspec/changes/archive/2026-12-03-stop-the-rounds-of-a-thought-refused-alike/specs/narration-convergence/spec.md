## ADDED Requirements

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

## MODIFIED Requirements

### Requirement: A refused thought gets candidates without a person's input

`filmkit narrate` SHALL, for each thought a line refuses, generate a round's candidates at the audition's seeds, counted on across rounds, and judge each by the same lines, except a thought refused alike after its first round, which gets no candidate in a later plain round. It SHALL take no targets file, phrase or seed. It SHALL bind each choice into the cast's retakes, narrate and judge again, for the rounds asked for or until no thought is refused.

#### Scenario: One refused thought of two

- **WHEN** the second thought's take ends abruptly and the second of three candidates ends naturally
- **THEN** three candidates of that thought alone are generated, the second one's seed is bound, and the narration that follows is accepted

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
