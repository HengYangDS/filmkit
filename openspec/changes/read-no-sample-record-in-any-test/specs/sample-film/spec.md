## MODIFIED Requirements

### Requirement: The engine's tests load only the sample film

The engine's tests SHALL load the sample film as the film the engine builds, and no test SHALL read another
film's sources. The test session SHALL read no standing record at the sample film's root, from before any test
module is collected, so that every test reads each of the sample film's places as the place of today and none
depends on a standing record that a build of the sample film left on the machine. A test that moves the root
to a folder of its own SHALL read the records it writes there.

#### Scenario: The suites run without another film

- **WHEN** the engine's Python and Node suites run in a checkout of this repository alone
- **THEN** every test that loads a film loads the sample film, and the suites pass

#### Scenario: The suites run after a build of the sample film

- **WHEN** the sample film has been built in this checkout, leaving its records under
  `examples/sample-film/build/evidence/records`, and the engine's suites run
- **THEN** the same tests pass at the same commit, each reading its place as the place of today

#### Scenario: A record at the sample's root is not read

- **WHEN** a keyed standing record stands at a node's place and the test session reads it through
  `place_rule.standing`
- **THEN** it reads no record where the root is the sample film's, and reads that record where the root is a
  folder of the test's own
