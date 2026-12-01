## ADDED Requirements

### Requirement: One rule names a retake that no longer binds its thought's speech

A retake of a segment the edition's thoughts hold SHALL no longer bind its thought's speech where its key names no thought of its segment, where it records a spoken text other than the one the edition's pronunciation derives from its thought's text, or where it reads on and no thought follows its own, its run-on is no run-on in form, or its run-on is not the spoken text that follows its thought. A retake that records no spoken text SHALL be held to the rest.

#### Scenario: A retake whose own speech a pronunciation changed

- **WHEN** a retake of 02.3 records the spoken text 02.3 had before a rule of the edition's pronunciation respelled one of its words
- **THEN** an edit of the edition, or a convergence before it narrates, releases 02.3's retake

#### Scenario: A retake that records no spoken text

- **WHEN** a retake of 04.3 records its text and no spoken text, and the same rule respells one of its words
- **THEN** an edit of the edition, or a convergence before it narrates, keeps 04.3's retake

#### Scenario: A plain retake keyed to no thought

- **WHEN** a retake that does not read on is keyed to 02.4, and segment 02 has three thoughts
- **THEN** an edit of the edition, or a convergence before it narrates, releases it

#### Scenario: A retake that still binds

- **WHEN** a retake records its thought's current spoken text and reads on into the spoken text that follows its thought
- **THEN** an edit of the edition, or a convergence before it narrates, keeps it
