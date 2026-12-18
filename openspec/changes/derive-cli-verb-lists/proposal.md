## Why

`tests/graph/test_cli.py` keeps its own list of the console command's verbs (`VERBS`) and of each verb's words (`OPTIONS`), beside the parser that `filmkit.graph.cli.arguments()` builds and whose printout is the command's help. The same table is held twice. When `adopt` was added, neither list gained it in the same commit: the listing test failed, and `adopt`'s options went unchecked until `d91a5049` added the verb to both lists by hand. Each new verb or option needs a second edit in the test, and until that edit the tests name a set the command no longer has.

## What Changes

- `tests/graph/test_cli.py` reads each verb and its words from the parser `cli.arguments()` returns: in order, each positional's metavar or choices and each option's names; an option the parser suppresses from help (a withdrawn one, such as `supply --source-only`) and a `REMAINDER` positional (printed as `...`) are left out. The hand-kept `VERBS` and `OPTIONS` go.
- A new test adds a verb to a parser made by `cli.arguments()` and asserts the derived table lists it with only its stated words.
- The listing test's name and the module docstring drop the count "fourteen", which the parser's table now decides.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. No requirement speaks of a test file's lists, so `.openspec.yaml` sets `skip_specs: true`.

## Impact

`tests/graph/test_cli.py` alone. No requirement, gate, record, command or byte of a film changes, and the Changelog gains no entry.
