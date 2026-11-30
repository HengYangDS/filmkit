## MODIFIED Requirements

### Requirement: The sound gate judges each thought against the film's thought line

A film MAY declare a margin of zero or more under its clarity floor. `check-sound` SHALL then refuse a thought the sound gate reads under the floor less that margin, and one between that line and the floor the film does not declare by name with a reason, unless the owner heard its selected take clear; and it SHALL refuse a declared thought reading at or over the floor. With a margin of zero no thought MAY be declared. Without a margin it SHALL refuse no thought.

#### Scenario: A thought under the thought line

- **WHEN** the floor is 18 dB, the margin 1.0 dB and a thought reads 16.9 dB
- **THEN** the gate refuses, naming the thought, its reading and the line of 17.0 dB, whether or not the thought is declared

#### Scenario: A thought between the two lines

- **WHEN** a thought reads 17.62 dB and the film declares it with a reason
- **THEN** the gate refuses nothing for it; undeclared, the gate names it and the declaration that would keep it

#### Scenario: A declared thought that reads at the floor again

- **WHEN** a declared thought reads 18.4 dB after a retake
- **THEN** the gate refuses the declaration as stale

#### Scenario: A margin of zero

- **WHEN** the floor is 18 dB and the margin 0
- **THEN** a thought that reads 18.0 dB passes, a thought that reads 17.99 dB is refused as under the floor to which the film holds every thought, and a declaration that names a thought to keep beside that margin is refused when it loads

#### Scenario: A film without a thought line

- **WHEN** a film declares no margin and one of its thoughts reads under the floor
- **THEN** the gate's record holds that thought's reading without marking it against the floor and lists no thought under the floor, and the gate refuses nothing for it
