## Context

`mise run bootstrap` installs the frozen environments, then `check:dependencies` verifies them, then `sample:supply-for-checks` places the sample film's pinned source, the pinned CMUdict and the voice's pinned tokenizer below its tool cache. The gate `sample-sources` of the proof runs `filmkit check --read-only` in `examples/sample-film`, and the requirement on the bootstrap says every bootstrapped checkout holds what the whole check and the full proof read.

Change `compose-the-picture` (archived at `7efa92b3`, 20 December 2026) made the film's picture the output of the light, offline node `compose-picture` at `build/runtime/work/composition/film.js`, and made the check's question `subsets` read that composed file: a film declaring a font subset whose composition does not stand fails `subsets` with `No composed picture at build/runtime/work/composition/film.js; run filmkit build compose-picture` (its design, Risks / Trade-offs). The sample declares two font subsets. Nothing in the bootstrap or the gate composes the sample's picture. Two hosted runs on `7efa92b3` failed at `sample-sources` with that line, the other twelve gates passing, and the local proofs passed only because the lane held a composed picture from earlier work. The engine's own verification specification requires a clone with no remote, bootstrapped and then proven, to pass the full proof; such a clone fails the same gate.

A film's `filmkit check` without `--read-only` runs the node graph, which composes first; `--read-only` bypasses the graph, which is why the hosted run and the gate meet the gap. `filmkit subset` runs as no node and reads the same composed place.

## Goals / Non-Goals

**Goals:**

- Every bootstrapped checkout, a hosted runner's or a fresh clone's, holds the sample film's composed picture before the check and the proof run, so the gate `sample-sources` passes on a fresh checkout.
- The specifications and documents state what the check and the bootstrap read, without a statement that the check needs no build.

**Non-Goals:**

- Making `filmkit check --read-only` compose the picture itself or read a composition other than the standing one.
- The films' own repositories and their hosted runs; the engine's document states the step they take.
- The other sample tasks and the sample film's own supply.

## Decisions

1. **The bootstrap composes the sample film's picture through a new task, `sample:compose-for-checks`.**
   - **Rests on:** the requirement that every bootstrapped checkout holds what the check and the proof read; `compose-picture` is a light, offline node whose only input beyond the film's sources is the npm packages the bootstrap's `npm ci` installs; `sample:supply-for-checks` already sets the pattern of a sample task that prepares what the check and the proof read after `check:dependencies`.
   - **Considered:** (a) the gate `sample-sources` runs `filmkit build compose-picture` before `filmkit check --read-only`; (b) a bootstrap task `sample:compose-for-checks`, `filmkit build compose-picture` in the sample's folder, listed in the bootstrap's `depends_post`; (c) `filmkit check --read-only` composes in memory when the composed file is absent.
   - **Chosen because:** (a) breaks the gate's `writes_files = false` and repeats the composition in every proof; (b) keeps the gate a read-only check, matches the bootstrap's stated role and lets `mise run bootstrap` restore a checkout once, as it does for the source; (c) reverses the design of `compose-the-picture`, whose decision makes an absent composition a refusal that names the place and the command.
   - **Applies to:** `.config/mise/config.toml` (`[tasks."sample:compose-for-checks"]` and the bootstrap's `depends_post`), `tests/test_sample_tasks.py`.
   - **Reopened when:** the composed picture needs a supply that the bootstrap does not place; then the task joins `sample:supply-for-checks`'s inputs or the check's own supply list.
   - **Sources:** `openspec/changes/archive/2026-12-20-compose-the-picture/design.md` decisions 3 and Risks; hosted runs 50588864220 and 50589001261 of `HengYangDS/filmkit` at `7efa92b3`; `build/evidence/compose-the-picture/tickets.md`.
2. **The specification states what the check needs positively.**
   - **Rests on:** the sentence at `openspec/specs/film-engine/spec.md`, "What the check needs and what it writes", claiming the check needs "no … build", which `compose-the-picture` left unchanged; the check now reads the composed picture where a film declares a font subset.
   - **Considered:** (a) leave the sentence; (b) restate the requirement with the composed picture named and the read-only run's node boundary stated.
   - **Chosen because:** (b) is the positive contract; (a) would let a fresh checkout fail against a spec that promises the opposite.
   - **Applies to:** `openspec/specs/film-engine/spec.md`, `openspec/specs/engine-verification/spec.md` (the bootstrap requirement), `openspec/specs/font-subsets/spec.md` (a film's steps).
   - **Reopened when:** a second check question comes to read another node's output; then the requirement names that output too.
   - **Sources:** `src/filmkit/picture/subsets.py` (`drawn`, `check`); `src/filmkit/graph/cli.py` (`checked`).
3. **A film's hosted run composes its picture before `filmkit check --read-only`.**
   - **Rests on:** `docs/build-a-film.md` states a film's hosted run as `filmkit supply source` then `filmkit check --read-only`; a film declaring a font subset fails `subsets` in that run without the composed picture.
   - **Chosen because:** the engine's document must state the step a film's hosted run takes; the films make the change in their own repositories when they adopt the release.
   - **Applies to:** `docs/build-a-film.md`; `docs/film-tests.md`, `CONTRIBUTING.md`, **the comments of** `.config/mise/config.toml`, `.config/ci/pipeline.cue`, `.config/ci/verification.toml` and `system/gates.toml`.
   - **Reopened when:** a film's hosted run gains a bootstrap of its own that composes; the document names that task instead.
   - **Sources:** `docs/build-a-film.md`; `examples/sample-film/content/film.toml` (`[[picture.subsets]]`).

## Risks / Trade-offs

- A `filmkit build compose-picture` writes a run record and a key folder below the sample's `build/` during the bootstrap; they are ignored generated output, as the sample's other build output is. → `ethos lane retire landed` already names the lane's untracked caches; a lane clears them before retirement.
- `depends_post` of the bootstrap lists two sample tasks; mise may run them concurrently. Neither reads the other's output. → `sample:supply-for-checks` writes the tool cache and `sample:compose-for-checks` the composition; both depend on `check:dependencies` and on the bootstrap's own run completing.
- A checkout bootstrapped before this release fails `sample-sources` in its proof until `mise run bootstrap` runs once more. → Stated in `CHANGELOG.md` and `CONTRIBUTING.md`.

## Migration Plan

Engine checkout: run `mise run bootstrap` once more; it composes the sample's picture. Films: their hosted run adds `filmkit build compose-picture` before `filmkit check --read-only` where it declares font subsets. Rollback: none needed; the task writes ignored output under `build/`.

## Open Questions

None.
