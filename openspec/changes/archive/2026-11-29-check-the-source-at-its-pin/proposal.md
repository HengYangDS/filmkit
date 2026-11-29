## Why

A film explains a source that its manifest pins: a repository, one commit and each cited document's SHA-256 at that commit. At 0.37.1 the engine reads that source only where `FILM_SOURCE_CHECKOUT` names a local clone. Without one, `filmkit check` leaves every concept quotation `not_checked` and passes without naming them; the manifest's digests are read only by the delivery verifier, after a build, and again only with a clone named; and no code asks whether the headings that each segment's `source_sections` names stand in their documents, a field read only to bind the shot plan [S4]. A hosted runner holds no clone, so there the source is never read.

The ETHOS film's December edition moves its manifest from ETHOS `v0.2.0-beta.1` to `v0.2.0-beta.12`, where 13 of its 17 digests change and one of its 23 quotations is gone [S8]. Its draft waits on this Change for the step that proves the move, locally and on hosted runs (its tasks 2.7, 3.5, 3.6 and 4.3), since the owner's goal is an edition built by the engine's commands alone [S1; S2; S3; S5].

## What Changes

- **`filmkit supply` fetches the pinned source,** the one step that reaches the network: with Git, from the repository the manifest names, over https, http or file alone, the trees of the commit it pins and each member document at that commit, reading none of the host's Git configuration or credential files and asking no askpass program or prompt, so that a repository asking for a credential ends the supply in one line; it places each document at its path below `build/runtime/tool-cache/source/<commit>/` with a receipt of what it fetched, and keeps a placed source that still holds the receipt's bytes, as it keeps the dictionary. `filmkit supply --source-only` supplies the source alone, for a hosted run.
- **`filmkit check` reads the source as the supply placed it,** in a new question, `source`, asked right after the declaration: each member's SHA-256 against the manifest, and each `source_sections` name of every edition's script against its document's headings at the pinned commit. It refuses while the source is not supplied for the manifest's commit, naming `filmkit supply`; a pass therefore means that every document, name and quotation was read at the pin.
- **A section name has one form:** `<document>:<heading>`, the document named by its file name without its suffix, the heading one of its headings, or `opening`, its text before its first heading, or before its second where the first is of level one. Every name in the three films and the sample stands under it [S8].
- **The concept quotations are read from the supplied source,** as before compared as plain text.
- **One owner of the source's verdict:** the delivery verifier no longer reads the source, since `filmkit verify` holds the source check fresh and passed; a reviewer's prompt names the supplied folder as the read-only source.
- **`FILM_SOURCE_CHECKOUT` is withdrawn:** every reader of the source reads the folder the supply placed.
- **The engine's hosted runs supply the sample's source,** by a task `sample:supply-source` after the bootstrap on both forges, and the gate `sample-sources` joins `default` and `full`, its first hosted runs being this Change's proposal's [S6; S7].
- **Out of scope:** a credentialed fetch, which the Change whose film pins a source that needs one adds; a host that needs its Git configuration for a proxy or a certificate authority, since the fetch reads none and takes a proxy from the environment; a forge that refuses a fetch by object id; a heading written otherwise than as an ATX heading, as a setext one; and each film's own adoption, in its own lane.

**Breaking:** `filmkit check` refuses where no source is supplied. A film runs `filmkit supply`, or `filmkit supply --source-only`, before the check, adds the source-only supply after its bootstrap to its hosted supply checks where `film-sources` is in its proof sets, and drops `FILM_SOURCE_CHECKOUT` from any script that sets it. No delivered byte changes; the check's verdict gains the question `source`.

## Capabilities

### New Capabilities

- `pinned-source`: the supply fetches the pinned source at its commit and keeps it below the tool cache; the source check holds each document to its digest and each section name to a heading; every reader reads the source as supplied.

### Modified Capabilities

- `concept-contract`: quotations are read from the supplied source, and an absent source refuses the check.
- `film-engine`: the one command that checks a film's sources asks the pinned source too, and needs it supplied.
- `engine-verification`: both forges supply the sample's source after the bootstrap, the source supply is the one step of a hosted run besides the bootstrap that reaches a remote, and a checkout without remotes supplies its sample's source before its proof.

## Impact

- **Engine:** `sources.py` (the supplied folder, its receipt, the digests and the section names); `supply.py` (the source's fetch, `--source-only`); `check.py` (the question `source`); `concepts.py` (quotations from the supplied folder); `graph/cli.py` (the option); `delivery/verification.py` (the source no longer read).
- **Tests:** a new helper, `tests/sourced.py`, which serves a stand-in source from a temporary Git repository over `file://`; `tests/test_sources.py`, `tests/test_supply.py`, `tests/test_check.py`, `tests/test_concepts.py`, `tests/review/test_prompts.py`, `tests/review/test_levels.py`, `tests/delivery/conftest.py`, `tests/delivery/test_verification.py`, `tests/graph/test_cli.py`, `tests/test_sample_tasks.py` and `tests/test_gates_registry.py`.
- **Repository:** `.config/mise/config.toml` (`sample:supply-source`); `.config/ci/verification.toml` and the two CI files ETHOS projects from it; `.config/ci/pipeline.cue` and `system/gates.toml` (their comments; `sample-sources` in both proof sets).
- **Documentation:** `docs/verbs.md`, `docs/install.md`, `docs/build-a-film.md`, `docs/film-layout.md` (the section names), `docs/film-tests.md`; `CHANGELOG.md`.
- **Another draft:** `key-outputs-by-their-inputs` hands the gate `sample-sources` in the proof sets to this Change [S7].
- **Films:** the check ran on its real consumers before the release (task 7.4). The fused DDWG film's two trial copies, supplied at their pin, passed every question once their manifests pinned the root's `README.md` in place of `docs/README.md`, which no segment cites: the one finding there was that wrong member, which the film's maintainer fixes in the film. The ETHOS film's December lane found nothing on the source or the quotations, its other findings being its round's own. The full DDWG film stands at 0.22.3's forms and takes the check at its own adoption; the essentials film stands there too, and retires at the fused DDWG film's first release and adopts nothing [S1]. The ETHOS film's December edition pins the release that carries this Change (its task 2.6), runs the source-only supply on its hosted runs (task 2.7) and moves its manifest under this check (tasks 3.5 and 3.6).
- **Time:** about 3 s of network in a film's supply where the source is not yet placed (ETHOS 2.4 to 3.3 s and the sample 2.2 to 2.7 s, each in four runs [S8]); none where it is; the check reads files only.
- **Release:** 0.39.0, a minor release with this Change marked **Breaking:** in the Changelog, built on `keep-the-release-record-in-content`, the Change before it in 0.39.0.

Owner: the engine's maintainer.

## Sources

Numbered as in the design.
