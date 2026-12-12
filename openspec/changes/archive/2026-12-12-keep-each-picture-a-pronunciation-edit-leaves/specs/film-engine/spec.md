## ADDED Requirements

### Requirement: The assembly record names each recording by its segment and its audio

The assembly record SHALL name each recording it lays out by its segment and the SHA-256 of the take's audio, and by no file whose name a request gives, so that an edit that leaves every take's bytes leaves the record's bytes, and every node that reads the record, as they were.

#### Scenario: A declared word added

- **WHEN** the Chinese pronunciation gains a declared word that changes no spoken text, the narration carries every Chinese take, and the film is built again
- **THEN** the assembly runs again and its soundtrack, timeline, captions and record keep their bytes, and no stage, picture check, render, comparison, film package or film scan runs

#### Scenario: A recording renamed with its bytes kept

- **WHEN** every selected recording of an edition stands under another name with its bytes kept, the selection names it there, and the edition is assembled again
- **THEN** the assembly record keeps its bytes

#### Scenario: A respelling of one segment

- **WHEN** a new rule changes the spoken text of segment 02 alone and the narration makes its take anew
- **THEN** the assembly record names segment 02's new take by its SHA-256, and the stages and every node after them run again
