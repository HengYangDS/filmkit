## ADDED Requirements

### Requirement: The sound gate's lines stand in the sound table and each edition's

A film MAY declare the line under its clarity floor that a single thought may read, `clarity_thought_margin_db`, and the thoughts it keeps between that line and the floor, `[[sound.clarity_exceptions]]`, each with its edition, thought and reason; where it declares them, they SHALL stand in `[sound]`, and each edition's floor in its own table. `check-sound` SHALL bind `[sound]` and its edition's floor in place of `[review]`, and the loader SHALL refuse both keys under `[review]`.

#### Scenario: A review dimension reworded

- **WHEN** the words of a dimension in `[review.dimensions]` change after a whole build
- **THEN** every `check-sound` is fresh, and no render waits on its account

#### Scenario: The keys under the review

- **WHEN** the declaration states `review.clarity_thought_margin_db`
- **THEN** the engine refuses when it loads, naming the key and `[sound]`, beside the declaration's other problems

## MODIFIED Requirements

### Requirement: The assembled soundtrack is judged before the picture follows it

The engine SHALL provide a production action, `check-sound`, that takes from an edition's assembled soundtrack and its timeline the engine's measures of voice clarity and of delivered endings, which `soundtrack/clarity.py` and `soundtrack/endings.py` hold and the review reads, and writes them with their verdict to the edition's sound gate record, bound to the SHA-256 of the soundtrack and of the timeline it judged.

#### Scenario: A soundtrack that holds every line passes

- **WHEN** no segment reads below the declared floor, every thought ends naturally and no phrase stops
- **THEN** the record's verdict is pass, it holds the measures and both digests, and the action succeeds

#### Scenario: A refused soundtrack keeps its record

- **WHEN** the action refuses
- **THEN** the record holds the verdict refuse and every gated finding, so the refusal can be read after the command ends
