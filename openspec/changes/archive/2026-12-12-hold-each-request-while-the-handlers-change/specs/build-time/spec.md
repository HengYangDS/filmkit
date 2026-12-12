## ADDED Requirements

### Requirement: A request to end that arrives while a command changes its handlers is taken whole

Each change that a block or an ending command makes to the handlers of requests to end SHALL be made with the interrupt, SIGTERM and the hang-up held back from the thread that makes it, so that a request arriving meanwhile is taken by the handler standing once the change is done. An ending command SHALL take every further request it does not ignore with a handler that drops it, and after a request SHALL end with its status without the interpreter's shutdown.

#### Scenario: A request while a block takes the requests

- **WHEN** a command enters a block that takes the requests and is sent SIGTERM once the block has taken the interrupt, before it has taken SIGTERM
- **THEN** the block raises the request, and the command writes its one line that names a request to end and exits with 143

#### Scenario: Two requests while a block puts the handlers back

- **WHEN** a block ends with no request acted on, and an interrupt and SIGTERM arrive together once it has put back the interrupt's handler
- **THEN** the command ends by SIGTERM's default action, with nothing on standard error

#### Scenario: Requests while an ending command drops them

- **WHEN** a command that acted on one request is sent another again and again, 1 µs after each send, while it ends, with a thread beside its main one that takes requests or none
- **THEN** its standard error holds its one line alone, and it ends with the status of the request it acted on

#### Scenario: A request while an ending command sets its handlers

- **WHEN** an interrupt reaches a command outside any block, and a hang-up is sent once the command's ending has changed the first of its handlers
- **THEN** the hang-up is dropped, and the command writes its one line that names an interrupt and ends by the interrupt

#### Scenario: A handler that raises while a block takes or lets go the requests

- **WHEN** a handler raises as the interpreter looks for requests that arrived, on either change of the mask that a block's hold makes
- **THEN** the mask stands as it stood before the block

### Requirement: The engine's threads whose children end by themselves, and MLX's, hold the requests back, and the tokenizers start no pool

A thread the engine starts SHALL hold the interrupt, SIGTERM and the hang-up back for its whole life where every child it starts ends by itself; a pool's thread that runs a tool takes them, so that its tool takes a terminal's interrupt. MLX's first work in a process SHALL be made with the three held back, so that every thread MLX starts there holds them back, and no tokenizer that the engine's processes load SHALL start a pool of threads, nor a progress bar of tqdm a thread or a lock.

#### Scenario: The engine's own threads

- **WHEN** a node's run starts its host sampler, or a decode starts its deadline
- **THEN** that thread holds the interrupt, SIGTERM and the hang-up back from its start, and the main thread holds back what it held before

#### Scenario: MLX's threads and a tokenizer's after a model load

- **WHEN** a command has loaded a model with MLX, used it and encoded a text with a fast tokenizer, its main thread holds the three back, and SIGTERM is sent to the process
- **THEN** no thread takes the request until the main thread lets it go

#### Scenario: A progress bar after a model load

- **WHEN** a command has loaded a model through the engine's runtime and made a progress bar of tqdm, and it is sent SIGTERM while a block takes the requests
- **THEN** no thread stands beside its main one, and its standard error holds its one line alone
