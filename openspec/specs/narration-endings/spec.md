# narration-endings Specification

## Purpose

Keep each thought's spoken ending whole from its take to the delivered soundtrack, and measure delivered endings where a listener hears the voice stop.

## Requirements

### Requirement: A soundtrack never fades a thought that is still speaking

The assembly SHALL refuse an edition when a bound thought take does not end naturally, unless the film declares a release for that thought's join, and the refusal SHALL name every such thought. A take ends naturally when its final 30 ms are quiet, its final syllable dies away to heard quiet, and a voiced final syllable does not fall silent within 6 ms.

#### Scenario: A take that stops inside its last syllable refuses

- **WHEN** a bound thought take is still heard at its end and its join declares no release
- **THEN** the assembly refuses before it writes a soundtrack and names the thought

#### Scenario: A declared release is kept

- **WHEN** the film declares a release for that thought's join
- **THEN** the assembly proceeds and fades the thought over the declared seconds

#### Scenario: Natural endings assemble as before

- **WHEN** every bound thought take ends naturally
- **THEN** the assembly writes the same soundtrack bytes as before this requirement

### Requirement: Delivered endings are measured where the voice stops

The review's measurement of delivered endings SHALL take each thought's stop at the first run of digital silence after its last word begins, and SHALL judge a thought that the assembly released where its release begins.

#### Scenario: A voice that stops before its aligned end

- **WHEN** a thought's sound stops before the aligned end of its last word
- **THEN** the measurement judges the thought's ending at that stop, not at the aligned end

#### Scenario: A release that fades a voice at full level

- **WHEN** a released thought is voiced and within 6 dB of its speech median where its release begins
- **THEN** the measurement lists the thought as cut while voiced

### Requirement: A run-on reads into the next words with a word space

When the last character of a thought's spoken text that is no closing quote or bracket is neither a space nor wide, a wide character being a Han character or a CJK or full-width mark, and the following thought begins with a letter or a digit that is not wide, its run-on text SHALL begin with a space. One rule SHALL give the text that follows a thought, whether the edition's thoughts are read from a narration receipt or derived from its script through its pronunciation.

#### Scenario: An English thought that ends its segment

- **WHEN** an English thought that ends its segment is auditioned as a run-on
- **THEN** its run-on text begins with a space, so the thought's last word and the next thought's first word are separate words

#### Scenario: A Chinese thought

- **WHEN** a Chinese thought that ends in 。, or in 。”, is auditioned as a run-on into a thought that begins with a Latin letter
- **THEN** its run-on text is the following thought's spoken text unchanged

#### Scenario: An English thought that ends in a closing quote

- **WHEN** an English thought's spoken text ends in ” and the following thought begins with a letter
- **THEN** its run-on text begins with a space

#### Scenario: A Chinese thought that ends in a Latin word

- **WHEN** a Chinese thought's spoken text ends in Git” and the following thought begins with GitHub
- **THEN** its run-on text begins with a space

#### Scenario: One rule from a receipt and from a script

- **WHEN** a receipt holds each thought of the sample's Chinese and English scripts with the spoken text its pronunciation derives
- **THEN** the text that follows each thought, read from the receipt, equals the one derived from the script through the edition's pronunciation

### Requirement: A take's onset after digital silence is released at a thought join

At a complete-thought join, the assembly SHALL release to digital silence the sound that follows digital silence after the thought's last aligned word and lasts at most 0.1 seconds before the join's native quiet, so the join leaves its digital silence only into quiet, and SHALL record the samples it released. Speech, the aligned words, the designed quiet and every timing SHALL stay unchanged; a longer sound, or one an aligned word covers, keeps its samples.

#### Scenario: A take's onset between digital silence and the native quiet

- **WHEN** a take that follows digital silence opens with a 40 ms low-frequency onset from −30 dBFS before the join's native quiet
- **THEN** the assembly releases the onset and records its samples, the review's quiet edges find no edge above −45 dBFS where the join leaves its digital silence, and the speech samples are bit-identical

#### Scenario: Sound that is no onset

- **WHEN** the sound after the digital silence lasts longer than 0.1 seconds before the native quiet, or the thought's last aligned word still covers it
- **THEN** the join keeps every sample before its native quiet and records no released samples

#### Scenario: A join without digital silence

- **WHEN** no digital silence lies between the thought's last aligned word and the join's native quiet
- **THEN** the join keeps every sample before its native quiet

### Requirement: A take's onset where a join's digital silence ends its native quiet is released

Where a join's digital silence ends within 0.1 seconds of the end of its native quiet, the assembly SHALL release the sound the silence is left into when that sound meets heard quiet within 0.1 seconds and before the next thought's first aligned word, and SHALL record the samples. Speech, the aligned words, the designed quiet and every timing SHALL stay unchanged.

#### Scenario: A take's onset after the silence that ends the native quiet

- **WHEN** a join's native quiet ends with its digital silence and the next take opens with a 40 ms low-frequency onset from −30 dBFS that falls into heard quiet before the next word
- **THEN** the assembly releases the onset and records its samples, the review's quiet edges find no edge above −45 dBFS where the join leaves its digital silence, and the speech samples are bit-identical

#### Scenario: Sound after the silence that is no onset

- **WHEN** the next word begins at the silence, the sound after it lasts longer than 0.1 seconds before heard quiet, or the next word begins inside it
- **THEN** the join keeps that sound's samples and records no released samples

### Requirement: A clip heard from its first sample begins in its released onset

When a recording offers its clip no heard quiet before its first aligned word, the assembly SHALL release its sound before its first 10 ms heard as quiet if that sound lasts at most 0.1 seconds and ends by the first word, begin the clip there and record the samples, and refuse the recording otherwise. The audition SHALL propose a take that opens its recording only when the assembly would begin its clip in quiet, and record its first 10 ms level and whether its onset is releasable.

#### Scenario: A recording that opens on a take's onset

- **WHEN** a recording opens with a 40 ms onset that falls into heard quiet before its first word, 0.09 seconds in
- **THEN** the assembly releases the onset and begins the clip in it, and the audition accepts the take although its first 10 ms are heard

#### Scenario: Speech from the first sample

- **WHEN** a recording is heard from its first sample into its first word, or its sound before heard quiet lasts longer than 0.1 seconds
- **THEN** the assembly refuses it, and the audition does not propose the take

#### Scenario: A recording that begins in quiet

- **WHEN** a recording begins in heard quiet, or offers heard quiet before its first word after an onset
- **THEN** the assembly releases nothing and begins the clip where it began before

### Requirement: A fall is judged at the ending a listener hears

The measure of a stopped ending SHALL read the voicing where the judged fall begins, at the gain that gives that fall, as the median over every phase of the frame grid. A fall SHALL NOT count as the ending when the sound rises again after it and dies away: when the last sound loud at the greatest gain judged lies after the fall's stop and falls in 6 ms or more.

#### Scenario: The same sound on another phase of the frame grid

- **WHEN** one recording is measured again with any number of samples of silence before it
- **THEN** its fall, its voicing and its verdict are the same

#### Scenario: A closure before a heard release

- **WHEN** a voiced syllable closes in under 6 ms at the take's own level and a release follows that is loud only at the delivered level and dies away over 6 ms or more
- **THEN** the ending is judged at the release and does not stop

#### Scenario: A cut that only the delivered level shows

- **WHEN** a voice fades under the take-level bound, is then cut in under 6 ms and is voiced where that cut begins, though unvoiced sound precedes the fade
- **THEN** the ending stops

#### Scenario: A click after a cut

- **WHEN** a voiced syllable is cut in under 6 ms at the take's own level and a sound follows that is loud only at the delivered level and itself falls in under 6 ms
- **THEN** the ending stops

### Requirement: A word that starts in a pause's quiet moves with the quiet inserted there

Where the assembly inserts quiet into a pause, a word whose aligned start lies in that pause's native quiet before the insertion SHALL start later by the inserted quiet and keep its distance to its voice; a word's end there SHALL stay with the voice before it, and no word SHALL end before it starts.

#### Scenario: A start the aligner placed early

- **WHEN** a sentence end's pause is lengthened by 0.245 s at its middle, and the next word's aligned start lies in the pause's quiet before that middle
- **THEN** that word starts 0.245 s later, and the word before keeps its end

### Requirement: A frame's level and heard quiet are read in one place

The engine SHALL read the dBFS level of a window of 16-bit samples read alone (not a grid of windows read at every sample phase), and of their whole 10 ms frames from a first sample, each as 20·log10 of the RMS of their channel mean plus 1e-12, and the runs of frames at or under `HEARD_QUIET_DBFS`, through one public reading of `soundtrack/quiet.py`, with the frame's length and the line from its constants. Each reader SHALL keep its own window, least run and line.

#### Scenario: The answers on a seeded set

- **WHEN** the synthetic takes of a seeded set are asked of the phrase ends, the sound after the last word, the decay, the opening, the run-on cut, the longest heard quiet in a window, the 10 ms before a stop, and the review's frame levels of a soundtrack and its levels beside digital silence
- **THEN** each answer equals the one the same function gave before the reading was shared

#### Scenario: The review counts the soundtrack's frames by their length

- **WHEN** the review reads a soundtrack's frames of `FRAME_SECONDS`
- **THEN** it counts them at `round(1 / FRAME_SECONDS)` a second, in its runs of quiet and in each chapter's voiced level

#### Scenario: Whole frames only

- **WHEN** a window of a take ends 4 ms into a 10 ms frame
- **THEN** its frame levels hold the window's whole frames alone, and the part of a frame at its end is read by none of them

#### Scenario: The decay's last 10 ms

- **WHEN** a take's last 10 ms before its last sounded sample read -54.9 dBFS
- **THEN** its ending does not decay, since those 10 ms lie above `HEARD_QUIET_DBFS` and are heard

#### Scenario: A take sounded only within its first 10 ms

- **WHEN** a take's last sounded sample lies 6 ms into it
- **THEN** its decay reads the level of those 6 ms against `HEARD_QUIET_DBFS`, as a window shorter than a frame is read

#### Scenario: Each reader's least run

- **WHEN** a take holds a run of three frames at or under the line where a phrase end asks for eight
- **THEN** the run-on cut finds that run and the phrase end does not, each by its own least

### Requirement: The soundtrack's quiet module keeps its private names

No module of the engine outside `soundtrack/quiet.py` SHALL import a name of `soundtrack/quiet.py` that begins with `_`.

#### Scenario: A private name

- **WHEN** a module of the engine outside `soundtrack/quiet.py` imports a name of that module that begins with `_`
- **THEN** the engine's tests fail, naming the module and the name

### Requirement: The quiet that two pauses inside a thought share is one pause

Where the native quiet that the assembly finds for one pause inside a thought overlaps the quiet it finds for the next, and the word between them lies inside it, as a word aligned with no length does, the two SHALL be one pause: capped once at the larger of their caps and lengthened once to the larger of their floors. Where that word does not lie inside it, the longer run SHALL keep its own cap and floor. The recording SHALL lose or gain exactly the quiet its aligned times do.

#### Scenario: A word with no length inside a pause

- **WHEN** 300 ms of native quiet lie between two words, a third word is aligned with no length in its middle, and the cap is 0.12 s
- **THEN** one cut removes 0.18 s from the middle of the quiet, the recording is 0.18 s shorter, and the next word moves 0.18 s and is heard where it is aligned

#### Scenario: A chain of words with no length

- **WHEN** 500 ms of native quiet hold three words aligned with no length, and one of the four pauses is a comma's, capped at 0.2 s where the others are capped at 0.12 s
- **THEN** one cut leaves 0.2 s of the quiet

#### Scenario: Quiet that a window finds past a short voiced word

- **WHEN** a pause with no mark holds 400 ms of quiet before a voiced word of 60 ms, and the comma's pause after that word finds the last 5 ms of the same quiet through its window
- **THEN** the quiet before the word keeps the cap of its own pause

#### Scenario: Shared quiet below its floors

- **WHEN** 140 ms of quiet hold a word aligned with no length between a comma and a sentence end, with floors of 0.16 s and 0.32 s, in either order
- **THEN** the quiet is lengthened once, to 0.32 s

### Requirement: Two thought joins that share one quiet are refused

Where the native quiet that the assembly finds at one join between thoughts overlaps the quiet it finds at the next, the assembly SHALL refuse in one line that names both joins and says that the thought between them is aligned inside the quiet, since no pause can be designed at each.

#### Scenario: A thought aligned inside a quiet

- **WHEN** a thought's one word is aligned with no length inside 600 ms of quiet between two other thoughts
- **THEN** the assembly refuses with "Thought joins 1 and 2 share one native quiet: the thought between them is aligned inside it"
