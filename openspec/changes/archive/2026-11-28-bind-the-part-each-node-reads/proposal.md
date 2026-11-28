## Why

Four findings met on filmkit 0.34.0 on 26 November 2026 cost the films work that changes nothing [S1, items 1, 5, 8 and 12]. Marking anchors in a script, with no word changed, makes the narration stale, because the narration binds the script whole; each preview of the fused film after an edit of marks then takes one GPU narration ticket an edition. Narrating one edition leaves every other edition's narration not ready until the source check runs again, because the check binds every cast whole and the convergence writes its chosen seeds into its own edition's cast; an edit of the picture holds the narration the same way. In each case a node depends on bytes it does not read. And one graph test was decided by the run records a build had left in the sample's ignored `build/`, so the release's check failed in a checkout where the sample had been built.

On 28 November 2026 the owner directed, in words relayed to the engine's maintainer, that every loop of the films' work be cut to its least time within the shared rules (item C-15 of the owner's record [S2]). The engine maintainer's triage of the same day put this Change first in the engine's queue [S3].

## What Changes

- **A node binds the part of a source its owner reads.** A named part of a JSON source is an input, stated at `<file>#<part>` by the SHA-256 of the part's canonical JSON, as a table of the declaration is bound today, which becomes one kind of part. The owner reads that source through the part's one function, so what a node binds and what its run reads are one statement.
- **The source check binds of each cast the part its loader reads:** its `derivation` and each key the engine has withdrawn from a cast, `reference_audio` among them. A seed bound into one edition's cast leaves the check fresh and every other edition's narration ready.
- **The narration, its convergence and the selection bind of each script the part they read:** its pause policy (`voice_performance`) and each segment's id, text, spoken text and thoughts. Marking anchors or retitling a chapter then asks for no narration. The assembly and the caption refresh, which read the marks and the chapters, keep the whole script.
- **A wait on the source check holds a node through what that node reads:** while the check's own reason is other than a changed input, or while the check is stale by an input the node reads anew. An edit of the picture holds the picture gate and the renders, and the narration stays ready.
- **The graph tests read the sample from an unbuilt copy of its tracked sources,** and a test that opens anything below a sample's `build/` fails (engine finding 12).

No film declares, runs or commits anything new, and no delivered byte changes. A film that adopts this release narrates less than before: its first plan calls `check`, `narrate` and `select` stale once, and its next narration reuses every take.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `run-records`: a part of a source bound as an input; the wait on the source check through what the waiting node reads; freshness and waiting stated for both.
- `narration-convergence`: "A narration asks the plan before any model loads", its retake scenario restated for a check that reads no retake and one scenario added; "The verb narrates a stale narration though no take is due", its chapter scenario restated and one scenario added.

## Impact

- **Base:** the engine at `ee03ad7` (0.36.0). `key-outputs-by-their-inputs` and `preview-a-stretch` take this Change as their base [S3].
- **Engine:** `graph/records.py` (`DeclarationTable` becomes one kind of `Part`), `graph/nodes.py`, `graph/bindings.py` (`checked`, `sources`, `authored`), `graph/chain.py` (the assembly and the caption refresh bind the authored script and cast), `graph/plan.py` (the wait on `check`), `graph/opens.py` (a read of a source a part of which the node declares), `declared_sources.py` (a cast read through its part), `narration/pronunciation.py` (the script's spoken part), and the narration's, the convergence's and the selection's readers of a script.
- **Tests:** `tests/graph/test_records.py`, `test_opens.py`, `test_plan.py`, `test_build_schedule.py`, `test_nodes.py`, `stand_ins.py` and `conftest.py`, and a comment in `tests/narration/test_converge.py`.
- **Release:** a minor release, since scenarios of `run-records` and `narration-convergence` change.

Owner: the engine's maintainer. Sources: [S1] the engine maintainer's record of the findings met on filmkit 0.34.0 (`engine-findings-0.34.0.md`, local evidence), items 1, 5, 8 and 12, each read against the engine at `ee03ad7` by task 1.1; [S2] `build/evidence/owner-words.md` in the engine maintainer's local evidence, item C-15; [S3] the engine maintainer's triage of filmkit's open engine work of 28 November 2026 (`triage-engine-drafts-2026-11-28.md`, local evidence), its queue's first rank.
