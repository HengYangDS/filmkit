## Why

`mise run bootstrap` prepares the sample film for the check and the proof: it installs the frozen environments, then `sample:supply-for-checks` places the sample's pinned source, the pinned CMUdict and the voice's pinned tokenizer, and the gate `sample-sources` runs `filmkit check --read-only`. Since the engine composes a film's picture from its `picture/film/` modules (OpenSpec Change `compose-the-picture`), the check's question `subsets` reads the composed picture at `build/runtime/work/composition/film.js` and refuses when it does not stand, naming `filmkit build compose-picture`. Nothing composes the sample's picture before the proof starts. On 20 December 2026 the two hosted runs on `7efa92b3` failed at `sample-sources` with `subsets: No composed picture at build/runtime/work/composition/film.js; run filmkit build compose-picture`, while the other twelve gates passed; the local proofs passed only because the lane already held a composed picture. A checkout that follows the verification specification — a clone with no remote, bootstrapped once, then the whole check and the full proof — fails the same gate.

## What Changes

- **The bootstrap composes the sample film's picture.** `mise run bootstrap` ends with the new task `sample:compose-for-checks`, `filmkit build compose-picture` in the sample's folder, beside `sample:supply-for-checks` and after the dependency check. The node is light and offline and reads esbuild from the npm packages that the bootstrap installs.
- **The specs state what the check reads.** The requirement on the bootstrap names the composed picture among what every bootstrapped checkout holds for the check and the proof. The requirement on what `filmkit check` needs names the composed picture that a film declaring a font subset holds, in place of its claim that the check needs no build, and the font-subsets requirement on `filmkit subset` has the film build its picture before it cuts.
- **Documents and comments follow.** `CONTRIBUTING.md`, `docs/film-tests.md`, the CI declarations and the comment on the `sample-sources` gate state the composed picture as what the bootstrap places; `docs/build-a-film.md` adds the composing step to a film's hosted run before `filmkit check --read-only`; `CHANGELOG.md` records the change under `[Unreleased]`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `engine-verification`: the bootstrap composes the sample film's picture as well as supplying its source, CMUdict and tokenizer.
- `film-engine`: what `filmkit check` needs names the composed picture that a film declaring a font subset holds.
- `font-subsets`: a film's steps build its picture before `filmkit subset` cuts its subsets.

## Impact

- `.config/mise/config.toml` adds `sample:compose-for-checks` and lists it in the bootstrap's `depends_post`; `tests/test_sample_tasks.py` holds it. No engine source changes and no film's output bytes change.
- A checkout bootstrapped before this release runs `mise run bootstrap` once more before its proof passes `sample-sources`.
- Out of scope: changing the check to compose the picture itself, the sample film's other tasks, and the films' repositories.
