## MODIFIED Requirements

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
