# Tasks

## 1. The declared release date

- [ ] 1.1 Refuse a release block without `date`, naming the script and the key, before any encode begins. Done when `tests/delivery/test_packaging_date.py::test_a_release_without_its_date_refuses_to_package` passes and names both.
- [ ] 1.2 Write the declared date at 00:00:00Z into `creation_time` and QuickTime `CreationDate`. Done when `tests/delivery/test_packaging.py::test_the_commands_carry_the_release_metadata` expects the declared value and passes.
- [ ] 1.3 Prove the clock does not enter the film. Done when `tests/delivery/test_packaging_date.py::test_packaging_ignores_the_clock` packages the same content under two different clocks and gets the same commands and the same members' digests.

## 2. The sample film states its date

- [ ] 2.1 Both sample scripts declare `release.date`. Done when `filmkit check` passes on the sample and neither script's `release` block lacks the key.
- [ ] 2.2 The sample's packaging and verification pass with the declared date. Done when each heavy invocation of `sample:build` and `sample:verify` run as the child of a host ticket and the verified films carry the declared date.

## 3. Acceptance

- [ ] 3.1 Packaging the same content twice writes byte-identical films. Done when, in the sample film's build, the films of two runs under different clocks compare equal by `sha256sum` and each carries the declared date.
- [ ] 3.2 The repository's own gates pass on the head. Done when `ethos prove --full` reports every gate pass.
