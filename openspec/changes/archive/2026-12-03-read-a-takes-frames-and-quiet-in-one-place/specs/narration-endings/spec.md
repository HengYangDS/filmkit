## ADDED Requirements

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
