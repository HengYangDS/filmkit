## ADDED Requirements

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

## MODIFIED Requirements

### Requirement: A thought that stays refused ends as a question of its text

After its rounds, the convergence SHALL try run-on takes for each thought still refused that another thought follows. A thought that is then still refused after its candidates SHALL be recorded as not narratable as written, and one first refused when no round is left as refused with no candidate tried; the command SHALL exit 1 and name each with what each candidate failed and with each later refusal its entry names. No line SHALL be lowered and no exception written for it.

#### Scenario: Candidates that all end abruptly

- **WHEN** every candidate of a thought ends abruptly and a take read on into the next thought ends naturally where it is cut
- **THEN** the run-on take's seed and run-on are bound and the thought is settled

#### Scenario: Nothing settles a thought

- **WHEN** every candidate of the film's last thought fails the ending line
- **THEN** the command exits 1, names the thought as not narratable as written and lists each candidate with its failing line, and the cast is unchanged

#### Scenario: A thought first refused by the last narration

- **WHEN** the narration after the last round makes another thought fail a line
- **THEN** that thought is named as refused with no candidate tried, not as not narratable, and the record holds its entry

#### Scenario: A choice the narration refuses, with no round left

- **WHEN** the one round's choice of the film's last thought passes every line alone and the selection's gate refuses its pause on the narration that follows
- **THEN** the command exits 1, names the thought as not narratable as written, its candidate as accepted when judged, `the run-on round was taken for take <seed>, which fails gate-pause` with the choice's seed, and that no thought follows it to read on into
