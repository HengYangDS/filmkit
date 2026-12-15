## ADDED Requirements

### Requirement: A file the engine writes whole is replaced from a sibling

The engine SHALL make a file whole by filling a sibling beside it and replacing the target with that sibling, and SHALL name that sibling in one function, `repository.partial_beside`, which every such writer uses. A file of that name SHALL be removed before the sibling is filled, so that a sibling an ended process left under a reused process number does not refuse the write, and the sibling SHALL be created anew, so that nothing standing at its name is written through.

#### Scenario: A sibling an ended process left

- **WHEN** a process writes a file and is ended after filling the sibling and before replacing the target, and a later process with the same number writes that file
- **THEN** the write succeeds, the sibling is gone, and the target holds the later process's bytes

#### Scenario: Something else stands at the sibling's name

- **WHEN** a symbolic link or an unrelated file stands at the sibling's name before a write
- **THEN** the write fills its own new file there and replaces the target, and the link's target is unchanged
