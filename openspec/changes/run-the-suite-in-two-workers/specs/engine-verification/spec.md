## ADDED Requirements

### Requirement: The Python suite runs in two workers wherever the engine is checked

The whole check (`mise run check`) and the proof's behaviour gate SHALL run the engine's Python suite in two pytest workers, each test file's tests in one worker, from one pytest configuration that both read, with every warning an error. The proof's coverage SHALL be one report over both workers. The summary of a run SHALL name each test that a host's missing tool skipped, whichever worker ran it.

#### Scenario: Two workers, each file in one

- **WHEN** the whole check or the proof's behaviour gate runs the Python suite
- **THEN** two workers run its tests, every test of one file runs in the same worker, and the proof's gate reads one coverage report of what both workers executed

#### Scenario: A warning in a worker

- **WHEN** a test raises a warning in either worker, in the whole check or in the proof
- **THEN** that test fails

#### Scenario: A test that a missing tool skipped

- **WHEN** a host lacks a tool that marked tests need, and the suite runs in two workers
- **THEN** the run's summary names each of those tests, and its header names the absent tool
