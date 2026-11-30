## MODIFIED Requirements

### Requirement: An English caption read too fast is joined, held or recorded

An English cue read faster than 25 characters per second SHALL join an adjacent cue of its segment when no sentence ends between them, they stand under 0.25 s apart and the joined line fits 66 characters; otherwise it SHALL hold into the quiet after it until it reads at that rate, never past the next cue's start. A cue still above the rate SHALL be recorded with its rate. Cue words and starts SHALL stay their own; Chinese cues SHALL not be held to a rate.

#### Scenario: A fast cue joins its neighbour

- **WHEN** the cue "The inference is that the vendor" of 32 characters is shown for 1.12 s, and its sentence continues in the next cue 0.05 s later with 30 characters
- **THEN** the two become one cue of 62 characters from the first cue's start to the second's end

#### Scenario: A fast cue at a sentence end

- **WHEN** a cue of 26 characters ends its sentence after 0.9 s and the next cue starts 0.8 s later
- **THEN** it keeps its text and start and ends 1.04 s after it starts

#### Scenario: A cue within the rate

- **WHEN** a cue of 40 characters is shown for 2 s and the next cue starts half a second or more after it
- **THEN** it is unchanged

#### Scenario: A fast cue that can neither join nor hold

- **WHEN** an authored line of 32 characters is shown for 1.12 s, joining it with the next cue of its sentence would make a line of 69 characters, and the next cue starts as it ends
- **THEN** it keeps its text and times, and the edition's caption record lists it at 28.6 characters per second

## ADDED Requirements

### Requirement: A language's reading rate chooses its caption lines

In a language with a reading rate, a sentence its segment does not author SHALL keep its phrasing's lines unless lines splitting no more declared terms, broken only where those break or at a phrase boundary, leave fewer shown under the longer of one second and their characters over the rate, then SHALL take those leaving the fewest, as its phrasing prefers. A line's time SHALL be the timing's before the lead, joins, holds and gap rule, a thought's last line ending with the least quiet after it.

#### Scenario: A line read too fast is broken elsewhere

- **WHEN** the English sentence "Whether the result goes into the internal report is the head of research's own decision." is phrased by grammar as "Whether the result goes into the internal report is the head " and "of research's own decision.", the second line would be shown for 0.9 s, and a break before "is the head" shows each line for at least its reading time
- **THEN** its cues read "Whether the result goes into the internal report " and "is the head of research’s own decision."

#### Scenario: A sentence read in time keeps its lines

- **WHEN** every line that the grammar chooses for an English sentence is shown for at least its reading time
- **THEN** its cues hold those lines

#### Scenario: A declared term outweighs the rate

- **WHEN** the only break that shows every line of a sentence for its reading time splits a declared caption term
- **THEN** the term stays on one line, and the line read too fast is joined, held or recorded

#### Scenario: No break inside a phrase for the rate

- **WHEN** the only lines that show every line of a sentence for its reading time break inside a phrase
- **THEN** the sentence keeps its phrasing's lines, and the line read too fast is joined, held or recorded

#### Scenario: No line across a thought's edge for the rate

- **WHEN** a thought ends inside a caption sentence, its last line reads too fast, and only a line across the thought's edge would show every line for its reading time
- **THEN** the sentence keeps its phrasing's lines, since no cue crosses a thought, and the line read too fast is joined, held or recorded

#### Scenario: A thought's last line measured to the least quiet after it

- **WHEN** a thought's last line reads within the rate up to the next thought's first word, but not up to the end of the least quiet the layout gives after the thought
- **THEN** its sentence's lines are chosen as if that line were shown to that end, in the edition as on the thought's own timeline

#### Scenario: A language without a rate

- **WHEN** a Chinese segment is timed
- **THEN** its cues hold the lines that the Chinese phrasing chooses from its text

### Requirement: Authored caption lines stay at timing

A segment's authored caption lines SHALL be its cues' lines whatever its language's reading rate; a cue of them read too fast SHALL be joined, held or recorded as any other cue.

#### Scenario: An authored line read too fast

- **WHEN** an English segment authors the lines "Reading the guidelines, " and "or watching this film, proves no adoption; ", and the first would be shown for 0.8 s
- **THEN** its cues hold exactly those two lines

### Requirement: The caption record names the lines the times or a list decided

An edition's caption record SHALL list each caption sentence whose timed lines differ from the lines its phrasing chooses from the text alone, with both; every cue that ends at an enumeration mark inside a list, authored lines included; and each pair of cues left touching because two frames would put the earlier above its rate or under 4/5 s, with that bound. The assembly and the refreshing of captions SHALL write the same lists, and none SHALL refuse a build.

#### Scenario: A sentence the rate broke again

- **WHEN** the reading rate gives a sentence other lines than its phrasing chooses from the text
- **THEN** the edition's caption record lists the sentence with its lines from the text and its timed lines, and the assembly succeeds

#### Scenario: A list longer than a line

- **WHEN** a Chinese sentence's list is too long for any line within the limits to hold it whole
- **THEN** its lines end inside the list at the fewest places, and the edition's caption record lists each cue that ends there

#### Scenario: The same record from both commands

- **WHEN** an edition is assembled, and its captions are then refreshed with no change
- **THEN** the caption record holds the same three lists after each

### Requirement: A Chinese caption line ends inside no list that other lines avoid

The Chinese caption phrasing SHALL keep a sentence's lines unless one of them ends at an enumeration mark the language declares while its list goes on and other lines within the limits end fewer; it SHALL then choose, among the lines with the fewest such ends, the lines its other preferences rank first. The lines SHALL still hold the sentence's exact text in order.

#### Scenario: A list kept whole after a brief opening

- **WHEN** a segment reads 第二，守边界：不越过对象、时间、专业能力、权限、数据、安全、合规和行动的限度。
- **THEN** its lines are 第二，守边界： and 不越过对象、时间、专业能力、权限、数据、安全、合规和行动的限度。

#### Scenario: A list kept whole before a brief close

- **WHEN** a segment reads 没人用的、失去适用对象的、重复事实来源的、成本高过收益的规则，就废止。
- **THEN** its lines are 没人用的、失去适用对象的、重复事实来源的、成本高过收益的规则， and 就废止。

#### Scenario: A sentence that ends no line inside a list

- **WHEN** a segment reads 改动之前，核对实际的目标、版本、环境、现状、并行的工作和恢复路径。
- **THEN** it stays one line

### Requirement: Each gap between cues under half a second is two frames unless that costs the rate or the least duration

Between consecutive cues of an edition, a gap under half a second SHALL become two of the film's frames: a wider gap by extending the earlier cue; a narrower one, a zero gap included, by ending the earlier cue sooner, unless the earlier cue would then read above its language's rate or be shown under 4/5 s, when it SHALL end where the next begins. A gap of half a second or more SHALL stay, no cue's start SHALL move for a gap, and the rule SHALL hold in every language and between segments.

#### Scenario: A short pause closed

- **WHEN** two Chinese cues stand 0.31 s apart
- **THEN** the earlier ends two frames, 1/30 s, before the later starts, and the later starts on its first word

#### Scenario: Abutting cues opened

- **WHEN** two English cues of one segment abut, and the earlier, of 30 characters, is shown for 1.5 s
- **THEN** the earlier ends two frames before the later starts

#### Scenario: Abutting cues kept touching for the rate

- **WHEN** two English cues of one segment abut, and the earlier, of 30 characters, is shown for 1.2 s, 25.0 characters per second, which two frames would make 25.7
- **THEN** the earlier still ends where the later starts, and the edition's caption record lists the pair

#### Scenario: Abutting cues kept touching for the least duration

- **WHEN** two Chinese cues of one segment abut, and the earlier is shown for 0.8 s
- **THEN** the earlier still ends where the later starts, and the edition's caption record lists the pair

#### Scenario: A long pause kept

- **WHEN** two cues stand 0.6 s apart
- **THEN** both keep their times

#### Scenario: Between segments

- **WHEN** the last cue of one segment ends 0.2 s before the first cue of the next
- **THEN** it ends two frames before that cue starts
