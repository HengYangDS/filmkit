## ADDED Requirements

### Requirement: The Python suite runs in two workers wherever the engine is checked

The whole check (`mise run check`) and the proof's behaviour gate SHALL run the engine's Python suite in two pytest workers, each test file's tests in one worker, from one pytest configuration that both read, with every warning an error. The two workers SHALL pass and skip the tests that one process passes and skips, and the proof's coverage SHALL be one report over both.

#### Scenario: Two workers, each file in one

- **WHEN** the whole check or the proof's behaviour gate runs the Python suite
- **THEN** two workers run its tests, every test of one file runs in the same worker, and the proof's gate reads one coverage report of what both workers executed

#### Scenario: The same tests as one process

- **WHEN** the suite runs at one head on one host as the check runs it, and again with `--numprocesses=0`
- **THEN** both runs pass the same tests and skip the same tests

#### Scenario: A warning in a worker

- **WHEN** a test raises a warning in either worker, in the whole check or in the proof
- **THEN** that test fails

### Requirement: A run names the tests that a missing host tool skipped

The header of every run of the Python suite SHALL name each host tool that is absent, and its summary SHALL name each test that the absence skipped, under each absent tool the test runs, whichever worker ran it.

#### Scenario: A test that two missing tools skipped

- **WHEN** a host lacks two tools that one marked test runs, and the suite runs in two workers
- **THEN** the run's header names both tools, and its summary names the test under each of them
