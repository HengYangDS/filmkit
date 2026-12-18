## 1. Derive the lists

- [ ] 1.1 In `tests/graph/test_cli.py`, replace the hand-kept `VERBS` and `OPTIONS` with the table `stated(parser)` reads from `cli.arguments()` (leaving out a suppressed option and a `REMAINDER` positional), keep both tests' assertions, and name the listing test without a count.
- [ ] 1.2 Add the test that gives a parser from `cli.arguments()` a new verb with a positional, a stated option and a suppressed option, and asserts the derived table lists the positional and the stated option alone; it fails before 1.1 and passes after.

## 2. Acceptance

- [ ] 2.1 `tests/graph/test_cli.py` passes.
- [ ] 2.2 `openspec validate derive-cli-verb-lists --strict` passes.
- [ ] 2.3 The full proof passes under a host ticket on the head the lane takes to landing.
