# narration-retakes Specification

## Purpose

Keep each thought retake bound to the text and the speech it was auditioned on, so that a seed is never narrated against speech it was not chosen for.

## Requirements

### Requirement: A retake binds the speech it was auditioned on

A thought retake SHALL record the SHA-256 of the spoken text its audition narrated, beside the SHA-256 of its display text. Synthesis SHALL refuse a retake whose recorded spoken text differs from the thought's current spoken text, and name the segment and thought. A retake that records no spoken text SHALL bind by its display text alone.

#### Scenario: A reading changes after the audition

- **WHEN** a pronunciation change alters the spoken text of a retaken thought but not its display text
- **THEN** synthesis refuses that retake, names the thought and narrates nothing

#### Scenario: Unchanged speech narrates as before

- **WHEN** a thought's display text and spoken text both equal the ones its retake records
- **THEN** synthesis applies the retake's seed and run-on as before

#### Scenario: A retake bound before 0.6.0

- **WHEN** a retake records no spoken text and its display text matches the thought's
- **THEN** synthesis applies it as before

### Requirement: An audition's proposal binds the speech it narrated

Binding an audition's proposals, or the choices of a narration's convergence, SHALL record each proposed seed with the display text and the spoken text that the take was narrated from. It SHALL refuse a proposal that records no spoken text, whose spoken text is no longer the thought's current spoken text, or whose run-on is no run-on in form or not the spoken text that follows its thought in the current script.

#### Scenario: Proposals from a stale audition

- **WHEN** a proposal's spoken text differs from the thought's current spoken text
- **THEN** binding refuses, names the thought and leaves the cast unwritten

#### Scenario: A current proposal

- **WHEN** a proposal's display and spoken texts are the thought's current ones
- **THEN** binding records the seed with both texts' SHA-256

#### Scenario: A convergence's choice

- **WHEN** a convergence chooses a candidate of a refused thought
- **THEN** the cast's retakes hold that candidate's seed with both texts' SHA-256, and its run-on when the candidate was read on, in the form an audition's binding writes

#### Scenario: A proposal made before its neighbour was edited

- **WHEN** an audition proposed a seed of the Chinese 03.6 with a run-on into 03.7, and an edit changed 03.7 after it
- **THEN** binding the proposals refuses with `zh 03.6: the auditioned run-on is not the spoken text that follows the thought; audition the thought again`, and leaves the cast unwritten

#### Scenario: A run-on that still follows

- **WHEN** a proposal's run-on is the spoken text that follows its thought in the current script
- **THEN** binding records the seed with that run-on, both texts' SHA-256 and its cut

#### Scenario: A run-on in no run-on's form

- **WHEN** a proposal's run-on is the spoken text that follows its thought, with its cut at sample 0
- **THEN** binding refuses it in the words of a run-on that no longer follows, and leaves the cast unwritten

### Requirement: Binding an audition names the hearings it makes stale

Binding an audition's proposals, and its dry run, SHALL name each record of the owner's hearing of a thought to which it gives its proposed seed's take while the record names another take, one line each with the edition, the thought, the take and the seed, saying to remove the record or record the hearing of that take, or that one naming `reference` alone refuses nothing. A record of the bound take, or of a thought the binding leaves, SHALL stand unnamed.

#### Scenario: A hearing of the replaced take

- **WHEN** the film records the hearing of thought 02.8's selected take and an audition's proposal for 02.8 is bound
- **THEN** the binding names that record and the proposed seed, as its dry run does

#### Scenario: A hearing of the bound take

- **WHEN** the record names the take of the proposed seed
- **THEN** the binding names no record

#### Scenario: A hearing of a reference alone on the replaced take

- **WHEN** the film records the hearing of 03.7's selected take naming `reference` alone, and an audition's proposal for 03.7 is bound
- **THEN** the binding names that record and the proposed seed, says that it refuses nothing, and names its term reference to be heard on the bound take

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

### Requirement: Synthesis records a run-on take whose cut does not end it as refused

Where a run-on retake's recorded cut lies outside the take that synthesis makes at its seed, or that take does not end naturally before the cut, synthesis SHALL write no take of the thought, SHALL record its request as refused with the cut and the take's length, and the narration SHALL fail naming the thought. A narration that plans a thought whose request stands refused SHALL synthesize it again.

#### Scenario: A cut that the new bytes do not end

- **WHEN** 24.10's run-on retake records its cut at sample 202320 and the take that synthesis makes at its seed does not end naturally there
- **THEN** synthesis writes no take of 24.10, records its request as refused with the cut and the take's length, and the narration fails naming 24.10

#### Scenario: A cut past the take's end

- **WHEN** a run-on retake's cut lies past the end of the take that synthesis makes at its seed
- **THEN** synthesis records the request as refused, as for a cut inside the voice

#### Scenario: A cut that still holds

- **WHEN** 15.5's segment is made anew and its run-on take ends naturally before its cut at 211920
- **THEN** the take is kept up to its cut and its request is recorded as received

#### Scenario: A refused request planned again

- **WHEN** a narration plans a thought whose request stands refused
- **THEN** synthesis narrates the thought again and records its request anew

### Requirement: A retake states the tempo of the reference it was narrated from

A thought's retake narrated from a rate reference SHALL state that reference's tempo beside its seed, as the convergence's choice of such a candidate writes it. Synthesis SHALL narrate that thought from the cast's rate reference of that tempo, its request naming that recording's SHA-256; a retake that states no tempo SHALL narrate from the edition's reference.

#### Scenario: A choice from a rate reference

- **WHEN** a convergence chooses a candidate of 27.14 narrated at seed 4677 from the rate reference at tempo 0.92
- **THEN** the cast's retake of 27.14 holds seed 4677, tempo 0.92 and both texts' SHA-256, and the narration that follows makes 27.14 anew from that reference and reuses every other thought's take

#### Scenario: A retake without a tempo

- **WHEN** a thought's retake states a seed and no tempo
- **THEN** synthesis narrates it from the edition's reference, and its request is the one the release before this one made

### Requirement: A retake whose tempo the cast does not hold is refused

Synthesis SHALL refuse a retake whose tempo names no rate reference the cast holds, naming the edition, the segment and the thought, and SHALL narrate nothing.

#### Scenario: A tempo the cast no longer holds

- **WHEN** 27.14's retake states tempo 0.92 and the cast holds no rate reference at 0.92
- **THEN** synthesis refuses, naming `en`, segment 27 and thought 27.14, and narrates nothing
