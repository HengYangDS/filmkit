## Context

`filmkit.graph.cli.arguments()` builds the `argparse` parser of the `filmkit` console command: one subparser for each verb, in the order its help lists them, with the verb's positionals and options; `review`'s command takes `REVIEW_COMMANDS` as its choices, and the options in `WITHDRAWN` are added with `help=argparse.SUPPRESS` so that they stand in no help and are refused in one line. `filmkit --help` and `filmkit <verb> --help` print that parser's help.

`tests/graph/test_cli.py` holds the help to `VERBS` (fourteen verb names) and `OPTIONS` (each verb's words), written by hand from the design decisions. `adopt` was the one verb added without them: the listing test failed and `adopt`'s options were checked only after `d91a5049` added the verb to both lists.

## Goals / Non-Goals

**Goals:**

- A verb or option the parser gains is covered by the help-listing tests with no second list to edit.

**Non-Goals:**

- Any change to `cli.py`, the command's help text or its options.
- The main spec's "twelve verbs" (`openspec/specs/film-engine/spec.md`, "The preview among the verbs" and "The subset among the verbs"). It has been stale since `adopt` and `publish` were added; it is requirement text, not a test list, and is reported to the owner rather than changed here.

## Decisions

1. **The parser is the one source; the test derives its table from it.** A function `stated(parser)` in `tests/graph/test_cli.py` walks the parser's subparsers in their defined order and, for each verb, its actions in order: an option's names (`--edits`, ...); a positional's choices as argparse prints them (`{prepare,record}`); otherwise a positional's metavar (`TAG`, `TARGET`, `CODE`, `PART`) or its destination in capitals. An action whose help is `argparse.SUPPRESS` and the parser's own `-h`/`--help` action are left out, as a `REMAINDER` positional is. `OPTIONS` is that table read once from `cli.arguments()`, and `VERBS` its keys.
   - **Considered:** (a) a public `cli.verbs()` returning the table; (b) a declarative table in `cli.py` from which both the parser and the test are built; (c) the function in the test.
   - **Chosen because:** (c) leaves the product module's surface as it is and adds no product code that only tests call; (b) rewrites the construction of fourteen verbs' parsers for a test concern; (a) gives the product a public name that no caller in it uses.
   - **Applies to:** `tests/graph/test_cli.py`.
   - **Reopened when:** a consumer in the product needs the same table.
2. **The assertions stay as they were.** The listing test still asserts that `filmkit --help` names the verbs, each at the start of its own line, in the parser's order; the option test still asserts that each verb's help states every derived word and, among `--` words, exactly the derived options besides `--help`. Only where the expected words come from changes.
3. **A test shows a gained verb needs no edit.** It adds to a parser from `cli.arguments()` a verb with a positional, a stated option and a suppressed option, and asserts the derived table lists the verb with the positional and the stated option alone. Before this change the table was a hand list, so the test fails on the old file and passes on the new.

## Risks / Trade-offs

- The derivation reads `argparse`'s own attributes (`parser._actions`, `argparse._SubParsersAction`, `argparse._HelpAction`, a subparser's `_actions`), because `argparse` exposes no public iterator over subparsers. → The repository's locked Python 3.14 has them; a Python that dropped them fails the test at once rather than letting it pass.
- Expected words now come from the parser that prints the help, so the test checks what help renders, not what the design decisions intend. → Intent stays with the specs and `docs/verbs.md`, which this test never held; in practice the hand copy missed a verb, and the derived one cannot.
