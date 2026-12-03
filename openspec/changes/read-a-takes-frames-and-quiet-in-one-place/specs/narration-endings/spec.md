## ADDED Requirements

### Requirement: A frame's level and heard quiet are read in one place

The engine SHALL read the dBFS level of a window of 16-bit samples or of their whole 10 ms frames, each the RMS of the channel mean in double precision, and the runs of frames at or under `HEARD_QUIET_DBFS`, through one public reading of `soundtrack/quiet.py`, with the frame's length and the line from its constants. Each reader SHALL keep its own window, least run and line. No other module SHALL import a name of `soundtrack/quiet.py` that begins with `_`.

#### Scenario: The answers on a seeded set

- **WHEN** the takes of a seeded set, synthetic and real, are asked of the phrase ends, the sound after the last word, the decay, the opening, the run-on cut, the longest heard quiet in a window, the 10 ms before a stop, and the review's frame levels of a soundtrack and its levels beside digital silence
- **THEN** each answer equals the one the same function gave before the reading was shared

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

#### Scenario: A private name

- **WHEN** a module of the engine outside `soundtrack/quiet.py` imports a name of that module that begins with `_`
- **THEN** the engine's tests fail, naming the module and the name
