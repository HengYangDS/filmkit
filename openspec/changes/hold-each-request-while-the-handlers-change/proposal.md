## Why

At 0.44.0's landing of row 6ad, `tests/test_ending.py::test_two_different_requests_end_the_command_once_by_the_one_it_acted_on` failed once in 309 tests [S2]. The run's output was not kept; the engine's queue, which holds the case as row 6an, recalls a traceback that ends in `signal.py` line 58 [S1]. Looped alone, the case passed 40 of 40 times. A seeded probe whose second request is sent again and again, 1 µs after each send, gave a traceback that ends there in 8 of 450 trials at `e5d19f14`, tag `v0.44.0` [S3]: CPython's own report that a request arrived in the instant the command, already ending, replaced its handler by "ignore" (`OSError: Signal 2 ignored due to race condition`), written at the command's next look at its signals, before the command's own line and status, which are right. The landing's failure is identified with that report by inference: the path the row read from the code ends its chained traceback in `receive` (`child_processes.py:222`) [S4]. Two cases that need no timing show that path and one more, at the other two changes of the handlers: a request that arrives while a block takes the requests ends the command by its default action, with no line, and two that arrive together while a block puts the handlers back end it with a traceback and status 1 [S4].

## What Changes

The end state: a request to end that arrives while a command changes its handlers is taken by the handler that stands once the change is done, so the command ends as `build-time` says, in its one line, with nothing of CPython's before it.

- **A block's two changes of the request handlers hold the requests back while they run.** A new `held_back()` in `child_processes` holds the interrupt, SIGTERM and the hang-up back from the main thread (`signal.pthread_sigmask`) around a block taking the requests and around a block putting back the handlers that stood before. A request that arrives meanwhile waits in the process and is handed over when the change is done, to the handler that then stands.
- **An ending command drops every further request it does not ignore and ends without the interpreter's shutdown.** `leave` sets a Python handler that drops each further request where it set "ignore", and after a request ends by `os._exit` with its status once its line is written, as an interrupt already ends by the interrupt itself. It makes each of its changes inside `held_back()`, as a block does, so that a request that arrives between two of them, where an interrupt reached the command outside any block, is dropped and does not meet the default action of a request that `leave` has not yet changed. So `leave` changes no handler to "ignore", the change at which a request taken by another thread gave CPython's report and, once, an end by SIGBUS.
- **The engine's own threads whose children end by themselves hold the requests back for their life.** The host sampler of a node's run and the two decode deadlines are started inside `held_back()`, so each is born holding the requests back and a request goes to the main thread, or waits for it. The pools whose threads run tools start as today, so that their tools take a terminal's interrupt as they do now.
- **MLX's threads start holding the requests back, and the tokenizers start no pool.** MLX starts threads of its own at its first work in a process, and a fast tokenizer starts a pool at its first encoding; in each, at least one thread takes a request that the main thread holds back, so that a narration command would meet the race beside it. A new module, `narration/model_runtime.py`, owns both: the four model loads call mlx-audio's loader through its `loaded`, which once a process sets `TOKENIZERS_PARALLELISM=false`, keeps tqdm from starting a monitor thread and from creating a multiprocessing lock, and makes MLX's first work inside `held_back()`, the load of a small file, about 10 ms, and the voice's tokenizer makes the tokenizers' setting through it before it loads.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `build-time`: a request to end that arrives while a command changes its handlers is taken by the handler that stands once the change is done; an ending command drops every further request it does not ignore and ends without the interpreter's shutdown; the engine's threads whose children end by themselves, and MLX's threads, hold the requests back for their life, and the tokenizers and tqdm start no pool or thread.

## Impact

- **Engine:** `src/filmkit/child_processes.py` (`held_back`, `terminable`, `_put_back`, `leave` with its handler that drops further requests, set with the requests held back, and the module's docstring); `src/filmkit/graph/host.py` (`Meter`); `src/filmkit/graph/runs.py` (the sampler started before the run's names); `src/filmkit/picture/equivalence.py` and `src/filmkit/picture/faults.py` (the decode deadlines); a new `src/filmkit/narration/model_runtime.py` (`loaded`, `serial_tokenizers`, `without_progress_threads`), through which the four model loads in `narration/group_generation.py`, `transcription.py`, `judgment.py` and `alignment.py` call mlx-audio's loader and `narration/voice_tokens.py` makes the tokenizers' setting.
- **Tests:** a new `tests/test_request_swaps.py` (each of a block's changes made with the requests held back and `leave` setting no request to "ignore", the two cases of [S4], MLX's threads and a tokenizer's after a model load, a block cut short at its entry, a progress bar after a model load, the tokenizers' setting made by the runtime, requests sent again and again to an ending command, a hang-up sent to a command that an interrupt outside any block ends, as `leave` changes its handlers, and a block cut short as it lets the requests go); `tests/graph/test_host.py` (the sampler is born holding the requests back); `tests/graph/test_runs.py` (the sampler starts before the run sets its names); `tests/picture/test_decode_deadline.py` (each deadline is started so); `tests/narration/test_voice_tokens.py` (the voice's tokenizer starts no thread that takes a request).
- **Documentation:** `CHANGELOG.md` under `Unreleased`, `Fixed`.
- **Films** (design decision 5): no node's inputs and no output change; adoption runs each node once, as every release does.
- **Release:** in 0.45.0, beside `keep-each-picture-a-pronunciation-edit-leaves`, with which it shares only `CHANGELOG.md` (design decision 6); not breaking.

Owner: the engine's maintainer.

## Sources

Numbered as in the design.
