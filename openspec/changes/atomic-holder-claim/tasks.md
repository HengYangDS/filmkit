## 1. Two processes cannot both take a stale holder

- [x] 1.1 Red: in `tests/test_repository.py`, `test_two_processes_finding_a_stale_holder_let_one_take_it` runs two processes against one stale holder with one delayed after reading it; exactly one takes the holder and the other is refused.
- [x] 1.2 Link-created holder and `flock`-serialized examination in `hold` in `src/filmkit/repository.py`; 1.1 passes and the existing repository tests pass unchanged.

## 2. A delayed writer is not overtaken

- [x] 2.1 Red: in `tests/test_repository.py`, `test_a_writer_delayed_before_its_holder_is_readable_is_not_overtaken` has one process stall a second before its holder's text is readable while another calls `hold`; the reader takes the holder and the stalled writer is refused.
- [x] 2.2 Holder text is written to a temporary file and linked into place in `hold`; 2.1 passes.

## 3. One `held` entry holds and releases a folder

- [x] 3.1 Red: in `tests/test_repository.py`, `test_held_removes_the_holder_when_the_outermost_block_ends` shows `repository.held` sharing a nested block's holder and removing it after the outer block; in `tests/narration/test_processes.py`, `test_a_holder_whose_process_ended_does_not_refuse` expects `clear_work` to leave no holder behind.
- [x] 3.2 `repository.held` context manager with in-process nesting; `graph.build` uses it via `ExitStack`, `clear_work` uses it, and `narration.synthesis.narrate` holds the receipt's work folder for its run; 3.1 and the related tests pass.
