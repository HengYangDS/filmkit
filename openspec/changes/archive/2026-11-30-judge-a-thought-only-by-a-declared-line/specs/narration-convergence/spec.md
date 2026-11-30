## MODIFIED Requirements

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
