## ADDED Requirements

### Requirement: The source check's pass names what it did not judge

Where `filmkit check` passes, its one line SHALL name each part of a question that it did not judge or compare, each with its question and reason: an edition's picture that does not load, a scene that threw, and a pin that was not compared. A pass with no such part SHALL say that no question of the film's sources found anything. A part not judged SHALL refuse nothing.

#### Scenario: A pass over a picture that does not load

- **WHEN** the English composition throws as it loads and no question finds anything
- **THEN** the check exits 0, and its line names the English picture reads as not judged with the error

#### Scenario: A pass that judged everything

- **WHEN** every question judges and none finds anything
- **THEN** the line says that no question of the film's sources found anything

### Requirement: The table of withdrawn keys holds renamed keys and withdrawn forms

The engine's one table of withdrawn keys SHALL hold each key that was renamed, whose value the loader reads under its new name where that is not declared too, and each form of a key that was withdrawn while the key stands in another, so that the loader refuses each beside every other withdrawn key, in one line that says what to write instead.

#### Scenario: A withdrawn form

- **WHEN** `[picture.wrapping]` declares `lead_words` as a list
- **THEN** the loader refuses it, naming `picture.wrapping` and `lead_words` as a list, and says to key the words by the code of the language they lead in; the same key keyed by code loads

#### Scenario: A renamed key

- **WHEN** a declaration names `documents_folder` and no `delivery_folder`
- **THEN** the loader refuses it, naming `delivery_folder`, and judges the declaration's other fields as if it named `delivery_folder`
