## MODIFIED Requirements

### Requirement: One presentation module per language owns filmkit's screen streams

filmkit SHALL write to standard output or standard error from `src/filmkit/surface.py` and
`src/filmkit/surface.mjs` alone; no other authored Python or Node source file of the engine SHALL
write to either stream directly. The two modules SHALL be named as that complete set under
`[screen] modules` in `.ethos/profile.toml`.

#### Scenario: The paradigm reports no gap outside the presentation modules

- **WHEN** the repository paradigm scans filmkit at the Change's head
- **THEN** no authored file other than `src/filmkit/surface.py` and `src/filmkit/surface.mjs` has
  a `screen-output` or a `structured-logging` gap, and the declared modules make the scan report
  no gap at all

#### Scenario: A write outside the declared modules is reported

- **WHEN** an authored source file other than the two presentation modules writes to standard
  output or standard error
- **THEN** the paradigm reports that file as `screen-output` or `structured-logging`
