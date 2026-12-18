# folder-holder Specification

## Purpose

Hold a folder for one run at a time: a holder's claim is atomic, a stale holder is taken by
one process, and a held folder's holder is removed when its run ends.

## Requirements

### Requirement: A stale holder is claimed by one process at a time

`repository.hold` SHALL write a folder's holder text whole before the holder's name appears and
SHALL examine a standing holder under an exclusive lock, reading its text through the locked
file and confirming the name still stands for it. Of two processes that find the same stale
holder, one SHALL take it and the other SHALL be refused in one line naming the taking process.

#### Scenario: Two processes find one stale holder

- **WHEN** two processes call `repository.hold` on a folder whose standing holder names an ended process
- **THEN** one takes the holder, the other is refused with `HeldError` naming the taking process, and only one holder exists

#### Scenario: A writer stalls before its holder is readable

- **WHEN** one process is delayed a second before its holder's text is readable while another calls `repository.hold`
- **THEN** the reader takes the holder and the stalled writer is refused

#### Scenario: A holder stays unreadable

- **WHEN** a standing holder stays unreadable through `HOLDER_READS` reads
- **THEN** it is taken as one whose writer ended and may be removed

### Requirement: A folder's holder is removed when its run ends

`repository.held(folder)` SHALL be the entry that holds a folder for a `with` block and
removes its holder when the outermost block ends, only if the holder still names this process;
a build, a narration's work folder and `narration.processes.clear_work` SHALL use it, and a
narration SHALL hold its receipt's work folder for its whole run.

#### Scenario: A held block ends

- **WHEN** a `with repository.held(folder)` block ends, nested blocks included
- **THEN** the holder stands during the outer block and is gone after it

#### Scenario: Clearing a receipt's work leaves no holder

- **WHEN** `narration.processes.clear_work` clears a receipt's work folder
- **THEN** the folder and its holder are gone
