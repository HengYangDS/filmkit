---
subject: filmkit:build-a-film
role: how-to
state: canonical
relations:
  projects:
    - ../openspec/specs/film-engine/spec.md
    - ../openspec/specs/build-time/spec.md
---

# Building a film

Film Kit narrates each script with a local speech model, assembles one soundtrack per edition, times the captions, draws the picture on a native canvas with and without its captions, packages a UHD master and a 1080p viewing film with FFmpeg, and verifies every film against the inputs it binds. After one supply step the build is offline.

## The steps

A build reads what `filmkit supply` places and checks, so it runs first: the documents of the pinned source at their commit, which `filmkit check` reads, the pinned browser build, dictionary and speech models, and the whole font of each font subset the film declares. A film is built by `filmkit check`, `filmkit narrate --edition all`, then `filmkit build all`. The narration is GPU work. `filmkit build all` first names the light build to run outside any host ticket, then each heavy invocation to run as the child of its own ticket; heavy nodes share one invocation once measured within 30 minutes. `filmkit verify --technical-only` then verifies the delivered films.

A film that declares font subsets cuts them with `filmkit subset` once its words are set, and again whenever they change: the check refuses a character the film draws that a subset does not map, and the cut takes each subset to the characters the film draws.

A film's hosted run checks its sources the same way and needs no model: `filmkit supply source` places the pinned source alone, `filmkit build compose-picture` composes the light, offline picture that the check's question `subsets` reads where the film declares a font subset, and `filmkit check --read-only` then asks every question and writes no file. The flag that 0.39.0 named for it, `filmkit supply --source-only`, is withdrawn: it refuses in one line, `filmkit supply --source-only is withdrawn: run filmkit supply source`, and exits 1, as every refusal does.

[The verbs](verbs.md) states what each verb does and what a target is.

## Rebuilding a release

A release is rebuilt from its tag in a clean clone, right after `filmkit release` records it and its tag stands on the forge, while the staged assets in `build/artifacts/release` are the release's one full set: the next `filmkit release` replaces them only with `--replace`. The rebuild is the film's own build, run by the tag's engine, and the comparison then holds it to the release under the reproduction standard. Each heavy command below runs as the child of a host ticket, which the engine does not take, and light work runs outside any ticket at nice 10 or more.

1. Clone the tag into an empty folder from the address of a forge that publishes it: `git clone --branch <tag> --depth 1 <address> <folder>`, with Git in the environment that the engine's Git runner gives it, which `src/filmkit/git.py` states for a clone made by hand. The clone is then the anonymous one any reader of the forge can make.
2. Run the film's bootstrap in the clone; it installs the tag's engine from its lock.
3. Where a checkout's supply has passed, copy its tool cache, `build/runtime/tool-cache/`, into the clone; then run `filmkit supply`. The clone gets its source as every checkout does: the supply fetches the repository that the tag's `content/source-manifest.json` names, at the commit it pins, and keeps a copied source only where its receipt names that repository, commit and members, and a copied tool only where it holds its pin, so a source repository that no longer answers is supplied offline.
4. Run `filmkit check`, then `filmkit narrate --edition all` under a host ticket of its own.
5. Run `filmkit verify --release <assets> --clean-clone` outside any ticket, `<assets>` the folder of step 7, and expect it to stop at the records' refusal, `refused: no record:` and the nodes not yet built: before the records it holds the checkout to every condition of a clean clone, in seconds. Where it refuses the checkout instead, stop: a changed path shows that the narration bound a take into the tracked cast, so the rebuild differs from the tag, and a file or a link it names below `build/` shows that something seeded the build. This is the cheapest place to find either, before the heavy build.
6. Read from `filmkit plan all`, run outside any ticket, what `filmkit build all` will do, and queue a ticket only for a command that will run. Where a light node is stale beside heavy work, first run `filmkit build` with those light nodes outside any ticket. Then, where the heavy work is of one kind, or every such node is measured and their seconds fit the one ticket's limit that [the steps](#the-steps) state, run `filmkit build all` as the child of one ticket; otherwise run `filmkit build` with each kind's nodes, in the table's order, each as the child of a ticket of its own.
7. Run `filmkit verify --release <assets> --clean-clone --report <file>` under one more ticket, `<assets>` the folder that holds the release's staged assets and `<file>` an absolute path outside the clone. Before any file is hashed, it refuses a checkout that is not a clean clone of the tag built in place, naming what fails; it does not catch a file placed in the build after the first run started, or a reflog or a run record edited by hand, so the report is the maintainer's own evidence. The report states the tag, the commit, the clone's time and address and each asset by its name and SHA-256.
8. Keep the report where the film keeps its release's evidence, and remove the clone.
