## ADDED Requirements

### Requirement: A stale holder is claimed by one process at a time

`repository.hold` SHALL write a folder's holder text whole before the holder's name appears and
SHALL examine a standing holder under an exclusive lock, so two processes that find the same
stale holder examine it one at a time and only one of them removes it and takes the folder;
the other SHALL be refused in one line naming the taking process. A holder whose text is
unreadable while its writer is delayed SHALL NOT be unlinked and replaced.

#### Scenario: Two processes find one stale holder

- **WHEN** two processes call `repository.hold` on a folder whose standing holder names an ended process
- **THEN** one takes the holder, the other is refused with `HeldError` naming the taking process, and only one holder exists

#### Scenario: A writer stalls before its holder is readable

- **WHEN** one process is delayed a second before its holder's text is readable while another calls `repository.hold`
- **THEN** the reader takes the holder and the stalled writer is refused

### Requirement: A folder's holder is removed when its run ends

`repository.held(folder)` SHALL be the entry that holds a folder for a `with` block and
removes its holder when the outermost block ends; a build, a narration's work folder and
`narration.processes.clear_work` SHALL use it, and a narration SHALL hold its receipt's work
folder for its whole run.

#### Scenario: A held block ends

- **WHEN** a `with repository.held(folder)` block ends, nested blocks included
- **THEN** the holder stands during the outer block and is gone after it

#### Scenario: Clearing a receipt's work leaves no holder

- **WHEN** `narration.processes.clear_work` clears a receipt's work folder
- **THEN** the folder and its holder are gone
