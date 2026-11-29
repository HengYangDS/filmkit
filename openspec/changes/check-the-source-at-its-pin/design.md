## Context

The engine at `c718953` (tag `v0.37.1`), read through Git on 29 November 2026 [S4]. Paths are below `src/filmkit/` unless named otherwise, and lines are at `c718953`. Of the files cited here, the 0.38.0 lane at `8e49316` changes only `graph/chain.py`, whose lines cited below stand two lines earlier there, and `docs/film-layout.md`, whose table of the declaration it rewrites [S4]. Read again on 29 November 2026 at this Change's base, the head of `keep-the-release-record-in-content` (task 1.1), every site stands as cited but these, whose lines moved: `concepts.py:277-303` (`quotations`) and `:283-285`; `graph/cli.py:93-96` (the supply's parser) and `:258-267` (`supplied`); `graph/chain.py:175-187`; `tests/test_check.py:228-267`.

- **The source is read through a named clone.** `sources.py` holds the manifest (`manifest`, `:28-34`) and reads each member with `git show <commit>:<path>` in the clone that `FILM_SOURCE_CHECKOUT` names (`CHECKOUT`, `:20-21`; `verify`, `:44-64`); without one it reports the documents `not_checked` (`:52-54`). `concepts.quotations` does the same for each quotation and returns `not_checked` with no failure where no clone is named (`concepts.py:281-307`, `:287-289`).
- **The check passes without naming the unread source.** `filmkit check` asks ten questions (`check.py:54-65`); the concept question is `concepts.check` (`:301`), and the passing line names only what `not_judged` gathers, the picture reads and the pins not compared (`:361-379`), so unread quotations pass unnamed. The check needs "no model, no browser, no dictionary, no FFmpeg and no build" (`:30-31`).
- **The digests are read after a build.** The delivery verifier's bound inputs start with `verify_sources`, which calls `sources.verify` (`delivery/verification.py:61-63`, `:476`), and a `SourceError` is one of its refusals (`:522`). It runs in `filmkit verify --technical-only` and in `filmkit deliver`, after the build.
- **No code reads a section name against its document.** `source_sections` is read only as part of a segment's identity when the shot plan is bound to the script (`delivery/packaging.py:181`).
- **A reviewer is told where the source is.** The review prompt's `{source}` is `sources.location()`, the clone's path or `<repository>/tree/<commit>` (`sources.py:37-41`; `review/prompts.py:308`, `:316`).
- **The supply is the one step that reaches the network.** `filmkit supply` installs the browser build, the CMUdict and the three model snapshots, each checked against its pin, so that the build reads only checked inputs offline (`supply.py:1-15`, `:114-119`); installing again keeps what is in place, as the dictionary whose bytes hold the pin (`:10-11`, `:66-91`). Each lands below `build/runtime/tool-cache/` (`narration/cmudict.py:30`; `picture/browser.py:17`). The verb takes no option (`graph/cli.py:80-83`, `:224-233`).
- **A node may read the tool cache unbound.** The check of each run's opens lets every read below `build/runtime/` through as bounded work and tool copies (`graph/opens.py:60-61`, `:74-76`); the check node binds the manifest, the concepts and every script (`graph/bindings.py:117-126`).
- **`filmkit verify` holds the check.** It refuses unless every node of the table is fresh and passed (`graph/verify.py:1-12`); `check` is a node of the table, which every heavy node waits for (`graph/chain.py:177-188`).
- **The sample's gate stands outside the proof sets.** `sample-sources` runs `filmkit check --read-only` in the sample (`system/gates.toml:61-91`); the proof sets hold three other gates (`:5-9`), and `tests/test_gates_registry.py:13-20` holds it outside them. Its maintainer's rule: a gate joins `default` and `full` in the proposal that adds it, whose hosted runs are its first [S6]; the draft `key-outputs-by-their-inputs` hands that step to this Change [S7]. Both forges run `mise run bootstrap` and then the full proof (`.config/ci/verification.toml:9-11`); the sample's build "runs only locally" (`.config/ci/pipeline.cue:3-5`).
- **What the films pin and cite,** measured on 29 November 2026 with a probe that reads each document at its pin from the local clones [S8]: the ETHOS film pins 17 documents and names 41 sections over 9 segments an edition; the full DDWG film 7 and 57 over 30; the essentials film 9 and 28 over 8; the sample 1 and 2 over 4. Every name stands under decision 5's rule, every segment names at least one, no file name stands for two members, and each digest and quotation holds at each film's pin. At ETHOS `v0.2.0-beta.12` the ETHOS film's names all stand, 4 of its 17 digests hold and 22 of its 23 quotations are found. Every pinned repository answers an anonymous `git ls-remote`.
- **Who sets the variable.** Only the maintainer's kit sets `FILM_SOURCE_CHECKOUT` (its `edition.sh:41`); none of the three films' tracked trees names it [S9].

## Goals / Non-Goals

**Goals:**

- `filmkit check` reads a film's pinned source at its commit, every document's digest, every section name and every quotation, on a hosted run as on the host, and refuses where it cannot.
- The source is fetched by the supply, the one step that reaches the network, and read by every reader from the one place the supply fills.
- Each fact of the source has one owner: the manifest its pin, the supply what the commit holds, the check its verdict.

**Left to their owners:**

- **A film's own hosted step and its manifest's move:** each film's lane, the ETHOS film's December tasks 2.7, 3.5 and 3.6 among them [S2].
- **A fault found in a source:** the source's owner, by the owner's item C-5 [S1]; the check finds it at the pin, and the film follows the repaired source.

## Decisions

### 1. The supply fetches the source; the check reads what it placed

- **Options:** (a) keep the named clone and refuse where none is named, as the queue's row first read [S5; S3, second reading, new finding 1(B)]; (b) the check fetches the source itself; (c) the supply fetches the source at the manifest's commit, and the check reads what the supply placed.
- **Chosen because:** (c). (a) needs a clone on every host and every hosted runner, kept by hand at the right commit, and the clone's working tree, which a reviewer was pointed to, is whatever is checked out, not the pinned commit. (b) puts the network inside the check, which runs as the light node `check` and as offline gates (`network_policy = "offline"`, `system/gates.toml:61-91`). The supply already holds the rule (c) needs: the one step that reaches the network, whose every input is checked so that the build after it reads offline.
- **Decided by:** the engine's maintainer, 29 November 2026, choosing one of the two mechanisms that the December draft's second reading found stated side by side [S3].

### 2. Git fetches the commit's trees, then the members alone

- **Options:** (a) a clone or a fetch of the whole commit at depth 1; (b) the forge's raw file address for each member; (c) `git archive --remote`; (d) a fetch of the commit's trees at depth 1 with `--filter=blob:none`, then one fetch of the members' blobs by their object ids (`git fetch --stdin`), as Git's own partial clone fetches what it lacks.
- **Chosen because:** (d). Measured on 29 November 2026 [S8]: the ETHOS film's 17 members at `v0.2.0-beta.12` took 2.4 to 3.3 s in four runs, trees and members together, 340 KB in all, where the commit's tree holds 3,453 files of 18.8 MB; the sample's one member took 2.2 to 2.7 s in four runs and 52 KB, where its commit's tree holds 40.5 MB of files, 33.4 MB of them OpenType fonts, each the sum of the tree's file sizes; no other blob was fetched. (b) is one forge's address form, and a manifest may name any forge. GitHub refuses (c) over HTTPS, measured the same day. Git checks every object it fetches by its id, so the bytes placed are the commit's.
- **Applies to:** the supply runs Git as it was measured: with no credential helper (`-c credential.helper=`, which empties every helper the host's configuration names, those named for one address among them), no askpass program (`GIT_ASKPASS` set and empty), `GIT_TERMINAL_PROMPT=0`, standard input closed or carrying the object ids alone, and the supply's deadline on each call. A repository that asks for a credential, as GitHub does for one that is missing or private, ends the supply in one line, and no keychain, stored token or window is asked. Measured [S8]: against a server on the loopback address that answers 401, Git under these settings exits 128 with one line, runs neither the helper for every address nor the one for the server's address that a Git configuration names, and sends no credential; with the helpers configured, it runs both; with an askpass program named in `GIT_ASKPASS`, it runs it; with one named in the configuration (`core.askPass`), it runs it only where `GIT_ASKPASS` is unset, and the supply sets it empty. Every source pinned today answers anonymously [S8]; a credentialed fetch, with its consumer and identity, is added by the Change whose film pins a source that needs one. The fetch runs in a temporary bare repository below the tool cache, removed once the documents are placed. A commit the repository does not give, a member the commit does not hold, and a member path that is absolute or climbs out of its folder are refused in one line, which names the repository, the commit and the path. Over `file://` the same two fetches run offline from a local repository that allows filters and any object id [S8], which is how the tests serve a stand-in source (decision 9).
- **Decided by:** the engine's maintainer, 29 November 2026.

### 3. The supplied source: the documents at their paths and the receipt

- **Chosen:** the supply writes each member, as Git gave it, to its path below `build/runtime/tool-cache/source/<commit>/`, staged beside and renamed into place, and then, last, the receipt `build/runtime/tool-cache/source/<commit>.json`: the repository, the commit and each member's SHA-256 as fetched. It removes every other commit's folder and receipt there. A supply finds the source in place, and reaches no network for it, where the receipt names the manifest's repository, commit and every member and each document holds the receipt's SHA-256, as the dictionary is kept (`supply.py:10-11`). `filmkit supply` supplies the source first and then the browser build, the dictionary and the models; `filmkit supply --source-only` supplies the source alone, needs no npm package, model or browser, and prints the same report's `source` part.
- **Rests on:** every reader reads plain files: the check, the concept quotations and a reviewer, who is pointed to a folder that holds exactly the pinned documents; none of them runs Git. The receipt is the supply's statement of what the commit held, which lets the check tell a commit that differs from the manifest from a file altered after the supply.
- **Decided by:** the engine's maintainer, 29 November 2026.

### 4. The check's question `source`

- **Chosen:** `filmkit check` asks a question `source` after `declaration` and before `concepts`, of the film it loads. Its findings, each in one line:
  - the source not supplied for the manifest's commit, or a member missing from the supplied folder: one line that names the repository, the commit and `filmkit supply`;
  - a document whose bytes differ from the receipt: altered since the supply, with the same verb named;
  - a document whose receipt SHA-256 differs from the manifest's: the path, the commit and both digests;
  - each section name that does not stand (decision 5), with the edition and the segment that name it.

  The concept question compares each quotation with its document in the supplied folder and compares none where the question `source` finds the source not supplied, so that an absent source is named once. No question leaves the source unread, so a pass means that every document, name and quotation was read at the pin. The verdict gains the key `source`, which states, where the questions `source` and `concepts` pass, the commit and how many documents, section names, each counted once, and quotations the check read there, and the passing line prints it; the check still needs no model, browser, dictionary, FFmpeg or build, and it now needs the supplied source.

- **Rests on:** the December draft asks that a check read every member, heading and quotation at the pin and refuse none, and report what it checked (its tasks 3.5 and 3.6) [S2]; the counts report it without a digest or a time, which would change the verdict where nothing the check reads changed; the reading found the present check passing with them unread [S3, finding 1].
- **Decided by:** the engine's maintainer, 29 November 2026.

### 5. A section name and the headings it is read against

- **Options:** (a) a CommonMark parser, which the engine does not depend on and which reads the closing `---` of a document's YAML front matter, under its last line, as a heading; (b) the engine's own reading of the headings that the films' sources write.
- **Chosen:** (b). A name is `<document>:<heading>`. `<document>` is a member's file name without its last suffix, the name the review prompt already gives each document (`review/prompts.py:317`), read by both through one function of `sources.py`, and it names exactly one member; `<heading>` is one of that document's headings at the pinned commit, compared as quotations are (`concepts.plain`), or `opening`, in lower case, which names the document's text before its first heading, or before its second where the first is of level one, and stands where that text holds a line that is neither blank nor a heading. A heading is an ATX heading, `#` to `######` after at most three spaces, read without a closing run of `#`, outside fenced code, after any YAML front matter that opens the document; the probe reads these rules [S8]. Every segment of every edition's script names at least one section.
- **Rests on:** the three films' and the sample's 128 names, their 51 segments an edition and their 34 documents, measured under this rule on 29 November 2026: every name stands, every segment names one, no file name stands for two members, and no cited document holds a setext heading once its front matter is set aside [S8]. A heading written another way refuses with its name, which shows its film's maintainer the form to add.
- **Decided by:** the engine's maintainer, 29 November 2026.

### 6. One owner of the source's verdict

- **Chosen:** the delivery verifier no longer reads the source: `verify_sources` and its `sources` entry leave its bound inputs, and `SourceError` leaves its refusals. `filmkit verify`, which `filmkit deliver`, `filmkit release` and a review round's preparation ask first, refuses unless the node `check` is fresh and passed, and its record binds the manifest and every script, so the verdict that the check gave on the manifest's commit stands for the build it verifies. The verifier's printed report loses `sources`; nothing reads it.
- **Rests on:** each fact has one source; a second reading of the same documents after the build was the one place the digests were read at 0.37.1 [S4].
- **Decided by:** the engine's maintainer, 29 November 2026.

### 7. `FILM_SOURCE_CHECKOUT` withdrawn

- **Chosen:** the engine reads no variable for the source. `sources.location()` names the supplied folder where it stands for the manifest's commit, and otherwise `<repository>/tree/<commit>`, as before; a review prompt's `{source}` therefore points a reviewer to the pinned documents. The second form stays as an address a person opens, where the supply has not run: no command fetches it, and every source pinned today is on GitHub, whose form it is [S8]; decision 2 sets one forge's form aside only for the fetch. The kit's `edition.sh`, the one setter [S9], retires with the kit; nothing refuses a variable that is still set, since nothing reads it.
- **Decided by:** the engine's maintainer, 29 November 2026, as the queue's row asks [S5].

### 8. The engine's hosted runs supply the sample's source

- **Chosen:** a task `sample:supply-source` runs `filmkit supply --source-only` in the sample's folder, as `sample:supply` runs the whole supply; both forges' supply checks run it after `mise run bootstrap` (`.config/ci/verification.toml:9-11`), through ETHOS's projection of the two CI files; and `sample-sources` joins `default` and `full`. The proposal of this Change is then the gate's first hosted run on each forge, and it stays in both sets once those runs pass, the rule its maintainer set for it [S6]. The draft `key-outputs-by-their-inputs` hands this step to this Change [S7]. The requirement that no gate of a proof set contacts a remote stands; the sample's source supply is a supply check, like the bootstrap, and may reach the source's repository.
- **Rests on:** a film's hosted step is the same supply before the same check (the December draft's task 2.7 [S2]); the engine proves it on its own sample first, on both forges' runners.
- **Decided by:** the engine's maintainer, 29 November 2026.

### 9. The tests serve a stand-in source

- **Chosen:** a helper, `tests/sourced.py`, builds a Git repository below the test's own temporary folder with documents the test writes, allows filters and any object id in it, and returns its `file://` address and commit, with a manifest that pins it, as `tests/test_sources.py:16-43` builds a clone today. The supply's real Git path runs against it offline. For a repository that asks for a credential, the helper also serves a stand-in on the loopback address that answers 401, with a credential helper and an askpass program named in the test's own Git configuration, each writing a marker. A test that asks the check of the sample supplies a copy of it from a stand-in whose README holds the sample's two section headings and two quotations; the two tests that ask it of the sample itself, `test_the_sample_passes_every_question` (`tests/test_check.py:49-54`) and `test_the_check_s_record_names_every_source_it_read_and_what_it_wrote` (`:228-270`), move onto such a copy. No test reaches past the loopback address, and no test reads another film's source: the sample's pinned README is read only by the gate `sample-sources`, after the supply.
- **Decided by:** the engine's maintainer, 29 November 2026.

### 10. The release and what a film does

- **Chosen:** 0.39.0, a minor release, this Change marked **Breaking:** under `Changed`. A film runs `filmkit supply`, or `--source-only`, before `filmkit check`; where its proof sets hold `film-sources`, it adds the source-only supply after its bootstrap to its supply checks, through ETHOS's projection; and it drops `FILM_SOURCE_CHECKOUT` from any script that sets it. No delivered byte changes. The check's verdict gains `source`, so each film's `check` runs once more on adoption, as it does for any engine release.
- **Decided by:** the engine's maintainer, 29 November 2026.

### 11. The release's checks and each file's room

- **Rests on:** 0.37.0's archived Changes name the release's checks as the engine and ETHOS run them, the focused tests at nice 15 in each task and the whole suite in the release's ticket; ETHOS's pre-commit hook refuses a staged file of more than 500 effective lines.
- **Measured:** each file this Change edits, at `c718953`, by ETHOS `0.2.0-beta.12`'s counter (`ethos.measure.effective_code_lines_for_source`, the paradigm's `python-syntax` measure) on a `git show` copy, on 29 November 2026 (effective lines, then room under 500) [S8]: `delivery/verification.py` 440 (60), `review/prompts.py` 404 (96), `concepts.py` 372 (128), `graph/cli.py` 281 (219), `check.py` 271 (229), `supply.py` 79 (421), `sources.py` 40 (460); among the tests, `tests/review/test_prompts.py` 480 (20), `tests/delivery/conftest.py` 433 (67), `tests/test_concepts.py` 415 (85), `tests/conftest.py` 410 (90), `tests/graph/test_cli.py` 227 (273), `tests/review/test_levels.py` 223 (277), `tests/test_check.py` 211 (289), `tests/delivery/test_verification.py` 175 (325), `tests/test_supply.py` 127 (373), `tests/test_sources.py` 52 (448), `tests/test_sample_tasks.py` 19 (481), `tests/test_gates_registry.py` 12 (488).
- **At this Change's base** (task 1.1), by the same counter on 29 November 2026: `concepts.py` 373 (127), `graph/cli.py` 323 (177), `tests/test_concepts.py` 428 (72), `tests/graph/test_cli.py` 280 (220), `tests/review/test_levels.py` 224 (276); every other file as at `c718953`.
- **Chosen:** no file is split. The source's reading goes to `sources.py`, an estimated 90 effective lines, near 130; the fetch to `supply.py`, an estimated 60, near 140; `check.py`, `concepts.py`, `graph/cli.py` and `delivery/verification.py` change by a few lines each, the last two shorter. `tests/review/test_prompts.py` replaces each setting of the variable by a stand-in of `sources.location` in as many lines. Task 1.1 measures each file again at the lane's base, the head of `keep-the-release-record-in-content`, which lands in 0.39.0 after `let-each-language-own-its-forms` and `edit-from-an-approved-sheet`: the first two edit `graph/cli.py`, and `edit-from-an-approved-sheet` also `concepts.py`; each task that edits a file is done only where the hook's counter holds it at 500 or fewer.
- **Decided by:** the engine's maintainer, 29 November 2026.

## Risks / Trade-offs

- [A forge refuses a fetch by object id] → GitHub answers it, measured [S8], and every film pins a GitHub repository today; the supply's refusal names the repository and the commit; a film that pins a forge that refuses would need the whole commit fetched at depth 1, 18.8 MB of files for ETHOS at its pin, which a later Change adds when a film needs it.
- [A film pins a source that asks for a credential] → the supply refuses in one line and asks no keychain, stored token or window (decision 2); the Change whose film needs it adds a credentialed fetch, naming its consumer and identity.
- [A hosted runner cannot reach the source's forge] → the source supply fails in one line before the proof starts, which tells it from a finding of the check; the proposal's hosted runs on both forges show it (the workflow follow-up).
- [The sample's gate meets something else on its first hosted run] → it joins the sets in this proposal, whose hosted runs are read before landing; a finding is answered in the lane, as the rule for a gate's first hosted run expects [S6].
- [A film's source writes a heading in another form] → its name refuses with the heading, at the check, before narration; a form is added to decision 5 when a source uses one.
- [A host reaches the source's forge before its first check] → the supply reaches the network already, for the models; a host that has run `filmkit supply` since the manifest last moved checks offline.

## Migration Plan

Built in its own Work Lane on the head of `keep-the-release-record-in-content`, the Change before it in 0.39.0, which is built on `edit-from-an-approved-sheet` and `let-each-language-own-its-forms` after 0.38.0, and released in 0.39.0. `cut-a-films-font-subsets` is built on this Change's head and lands after it in 0.39.0, since the font cut reads the words a viewer sees and the supply step that this Change changes; the order is the engine's maintainer's. A Change that lands after this one and asks the check of a copy of the sample supplies that copy's source first, as the draft `bind-a-reference-recording` does in its tasks 3.1, 3.2 and 6.1. Each commit runs the hook and its task's focused tests; the whole suite runs at landing and the archived head is proved once, each under a ticket. A film adopts in its own lane: it pins 0.39.0 or later, runs the supply, and adds the source-only supply to its hosted runs where its proof sets hold `film-sources`. To roll back, a film pins 0.38.x and the engine's proof sets drop `sample-sources`.

## Open Questions

None.

## Sources

- **[S1]** `build/evidence/owner-words.md`, items G-1 (the program ends when an edition is produced by the engine's commands alone), C-5 (a fault of a film's source is repaired at the source first, and the film follows) and D-72 (the essentials film retires at the fused DDWG film's first release).
- **[S2]** The ETHOS film's December draft, as copied on 29 November 2026 to `build/evidence/check-the-source-at-its-pin/sources/ethos-film-december-edition/`: design decision 3 and its table; tasks 2.6, 2.7, 3.5, 3.6 and 4.3; the requirement "The sources are pinned" of its `film-production` delta.
- **[S3]** Its reading, `build/evidence/check-the-source-at-its-pin/sources/reading-ethos-film-december.md` (finding 1; second reading, new finding 1), and its fixes, `build/evidence/check-the-source-at-its-pin/sources/fix-ethos-film-december-notes.md` (second pass, item 3; third pass, item 1).
- **[S4]** The engine at `c718953` (tag `v0.37.1`), read through Git on 29 November 2026; the 0.38.0 lane's commit `8e49316`, an ancestor of the tag `v0.38.0`.
- **[S5]** The engine's queue of 28 November 2026, `build/evidence/check-the-source-at-its-pin/sources/triage-engine-drafts-2026-11-28.md`, "The queue", row 6f.
- **[S6]** `openspec/changes/archive/2026-11-25-build-a-film-by-its-verbs/design.md:105` at `c718953`.
- **[S7]** The draft Change `key-outputs-by-their-inputs`, `build/evidence/check-the-source-at-its-pin/sources/key-outputs-by-their-inputs/tasks.md:59`, which names this Change as the carrier of the gate `sample-sources` in both proof sets.
- **[S8]** This Change's measures of 29 November 2026, `build/evidence/check-the-source-at-its-pin/measure/results.txt`, by the scripts beside it: `sections.py` and `segments.py` on each film's dev head (the ETHOS film `65a7519`, the full DDWG film `221d75e`, the essentials film `1020151`) and the sample at `c718953`, reading the sources from their local clones; `fetch.sh` against GitHub, in four runs a source, and `file-fetch.sh` against a local stand-in, with Git 2.56.1; `auth_refusal.py` against a server on the loopback address that answers 401; `room.py` with ETHOS `0.2.0-beta.12`'s counter.
- **[S9]** The maintainer's kit's `edition.sh:41`, as copied on 29 November 2026 to `build/evidence/check-the-source-at-its-pin/sources/kit/edition.sh`; `git grep FILM_SOURCE_CHECKOUT` at the three films' dev heads finds nothing.
