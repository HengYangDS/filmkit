## 1. The bootstrap's composition task

- [x] 1.1 Red: in `tests/test_sample_tasks.py`, the sample's tasks hold `sample:compose-for-checks`, which runs `filmkit build compose-picture` in the sample's folder, and the bootstrap's `depends_post` lists it after `check:dependencies`; the test fails on the task list as it stands.
- [x] 1.2 `.config/mise/config.toml` declares `sample:compose-for-checks` and lists it in the bootstrap's `depends_post`, and its comment, `.config/ci/pipeline.cue`, `.config/ci/verification.toml` and the comment on the gate `sample-sources` in `system/gates.toml` state the composed picture among what the bootstrap places; 1.1 passes.
- [x] 1.3 On a fresh clone with no composed picture, `mise run bootstrap` composes the sample film's picture at `build/runtime/work/composition/film.js`, and the gate's command `filmkit check --read-only` in `examples/sample-film` passes; the second bootstrap reaches no network and leaves the composed picture standing.

## 2. Documents and Change

- [x] 2.1 `CONTRIBUTING.md`, `docs/film-tests.md` and `docs/build-a-film.md` state that the bootstrap composes the sample's picture and that a film's hosted run runs `filmkit build compose-picture` before `filmkit check --read-only`; `CHANGELOG.md` records the change under `[Unreleased]` with the bootstrap rerun it asks of a checkout.
- [x] 2.2 `openspec validate bootstrap-composes-the-sample-picture --strict` passes and the Change's deltas (`specs/engine-verification/spec.md`, `specs/film-engine/spec.md`, `specs/font-subsets/spec.md`) restate each modified requirement complete.

## 3. Proof and hosted run

- [ ] 3.1 The full proof passes on the archived head from a lane whose bootstrap ran with no composed picture beforehand, its gate `sample-sources` passing.
- [ ] 3.2 The hosted GitHub run on the published head passes its job `verify (macos-latest)`.
