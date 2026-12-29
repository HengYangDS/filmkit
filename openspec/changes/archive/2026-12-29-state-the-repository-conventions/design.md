## Context

See [proposal.md](proposal.md). ETHOS's repository paradigm names `.config/checks/ruff/ruff.toml` the
repository's carrier for Ruff. Without it, the pre-commit `ruff format` check and the proof's
`source-format` gate read the shipped settings, whose width is 100, while a bare `ruff format` in
the checkout uses Ruff's default 88; the `native-static` gate runs `ruff check --isolated` with
`--line-length 100 --select E,F,B,I,UP`. `mise run check` runs `ethos prove --readiness --execute`,
then `npm test`, then the Python suite.

## Goals / Non-Goals

**Goals:**

- One declared Ruff configuration that the hook, the source-format gate and `mise run fix` read.
- A broken repository convention fails `mise run check` in seconds, before the suites.
- `CONTRIBUTING.md` names the exact release coordinates and the `tasks.md` follow-up rule.

**Non-Goals:**

- No change to the `native-static` gate's selection or to any engine behaviour.
- No change to `ruff` or `prettier` versions.

## Decisions

### D1. The repository's Ruff carrier

`.config/checks/ruff/ruff.toml` states `cache-dir` `build/runtime/tool-cache/ruff`,
`line-length = 100`, `target-version = "py314"`, the shipped `[format]` block (`quote-style`
double, `indent-style` space, `line-ending` lf, `skip-magic-trailing-comma` false,
`docstring-code-format` true) and `[lint] select = ["E", "F", "B", "I", "UP"]`, the selection the
`native-static` gate applies. The format block matches the shipped settings, so the `source-format`
gate's rendering under the repository carrier and under the shipped one agree on every tracked file.
`mise run fix` runs `uv run --python 3.14 --frozen --offline --group dev ruff format --config
.config/checks/ruff/ruff.toml src tests`.

The `source-format` gate lays a tree out at the target its carrier declares (`layout_option`) and
at the paradigm's default 3.12 where there is no carrier. The carrier's `py314` therefore moves
the engine's layout to its declared target and reflows nine files to 3.14 syntax (for example
`except (OSError, UnicodeDecodeError):` becomes `except OSError, UnicodeDecodeError:`). Settings
with `py312` would keep the old layout but state a target below the repository's `requires-python`.

### D2. The convention tests run right after readiness

`mise run check`'s `run` becomes, in order: `ethos prove --readiness --execute`; a pytest run of
`tests/test_surface.py`, `tests/test_film_layout.py` and `tests/test_gates_registry.py`; `npm test`;
the whole Python suite. Readiness stays first because it judges the committed head and the check's
spec says so; the convention tests then fail before either suite runs.

### D3. `CONTRIBUTING.md` states the coordinates and the follow-up rule

The Release paragraph names `--expect-head <accepted head>` and `--release-head <main head>`. The
Change-the-engine section states that a step that can only follow the archive — the full proof,
land, closeout, release and publication — is written as a plain bullet under `## Workflow
follow-up` in `tasks.md`, not as a numbered task. The Verify-a-change paragraph names the
convention tests and says `mise run fix` applies the Python and Markdown formatters.

## Risks / Trade-offs

- The `source-format` gate renders under both the shipped and the repository's Ruff settings and
  refuses a `native_formatter_policy_conflict` if they differ; D1 copies the shipped `[format]`
  block to avoid it.
- The nine reflowed files are a formatting change only; the engine's output is unchanged.
- The three convention tests run twice in `mise run check` (alone and in the whole suite); their
  runtime is seconds.
