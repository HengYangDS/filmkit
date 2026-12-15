## ADDED Requirements

### Requirement: A file the engine writes whole is replaced from a sibling

The engine SHALL make a file whole by filling a sibling beside it and replacing the target with that sibling. It SHALL name that sibling in one function, `repository.partial_beside`, which `write_bytes` and `supply_pinned` use, removing a file of that name first and creating the sibling anew, so that a survivor an ended process left does not refuse the write and nothing standing at the name is written through.
#### Scenario: A sibling an ended process left

- **WHEN** a process writes a file and is ended after filling the sibling and before replacing the target, and a later process with the same number writes that file
- **THEN** the write succeeds, the sibling is gone, and the target holds the later process's bytes

#### Scenario: Something else stands at the sibling's name

- **WHEN** a symbolic link or an unrelated file stands at the sibling's name before a write
- **THEN** the write fills its own new file there and replaces the target, and the link's target is unchanged
