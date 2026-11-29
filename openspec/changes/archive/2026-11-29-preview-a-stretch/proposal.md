## Why

A film's picture is seen first at the end of its build: the one verb that draws a picture renders the edition's UHD master, behind every gate of both editions [S1, item 6]. On 26 November 2026 the engine's maintainer previewed chapters 1 to 5 of the fused DDWG film at 1080p by calling the engine's functions by hand from a shell script [S2]. Its frame audit ran only inside the heavy picture gate, though over a whole edition it took 8 to 10 s at about 1.1 cores [S1, item 7]. And the hand preview judged its frames otherwise than the gate does: its log kept the wrapped labels whose breaks it notes, 9 in Chinese and 23 in English, among the findings that do not refuse a picture, where the gate refuses each unless the film declares it an exception [S2, S3].

## What Changes

- **A verb, `filmkit preview <code>`,** stages a stretch of an edition at 1920 × 1080, a chapter by its number or a span by its whole seconds, judges its frames, draws it at 60 fps and muxes the soundtrack's stretch, into a folder of its own below `build/runtime/work/preview/`. It is the engine's eleventh verb; its folder is work that the caller reads.
- **`--audit-only`** stages and judges the stretch, or the whole edition, and ends after the judgement; the preview runs the gate's four audits one after another, so that the step stays light, which the sample's acceptance measures.
- **The preview judges its frames as the picture gate does,** through the gate's own two functions, which `read-the-space-around-a-label` makes of `check_picture` [S6]: every finding `check-picture` gates, the mass audit, the far runs, the text measures and the label spacing among them, over the stretch's frames. It draws the picture whatever it finds and exits 1 where any finding stands.
- **The preview asks the plan first,** as the narration does: it refuses while something it reads is stale, as a wait on the source check holds a node through what the node reads [S7], naming each node and the verb that runs it.
- **A chapter's stretch is the engine's own:** the bounds the delivered chapter metadata states, taken as the whole seconds that contain them.
- **The stretch's sound** is muxed with the audio arguments the film package uses, stated once for both, and its picture is scanned for still runs with the stretch's start given to the scan (findings item 8).
- **The verb prints what it measured:** the CPU time of its own process and its children over its wall time, for its audits and for its draw, as the host rules measure light work; and before it stages it names each host program it would start that the host lacks, as `filmkit build` names them.

Every node, gate, record and delivered byte stays as it is; a film may retire a hand preview script of its own.

## Capabilities

### New Capabilities

- `picture-preview`: a stretch of an edition previewed at 1080p with its sound, the plan asked first, its frames judged as the picture gate judges them, an audit-only preview, a still scan in the stretch's own times, and what the preview measured.

### Modified Capabilities

- `film-engine`: the one command offers eleven verbs, `preview` among them.

## Impact

- **Engine:** `graph/cli.py` (the verb); a new `picture/preview.py`; `picture/gates.py`, `picture/detail_gates.py` and `picture/spacing_gates.py` (the stretch in the two functions of `read-the-space-around-a-label`); `picture/sync_audit.py` and `picture/text_trace.py` (a stretch's thoughts and texts, and the lead-in of its first scene); `graph/plan.py` (the holds of what a caller that keeps no record reads); `graph/verify.py` (a node not fresh named with the verb that runs it, one function, which `narration/narrate.py` calls too); `graph/build.py` (the lookup of missing host programs, one function); `captions/documents.py` (a chapter's bounds, one function); `delivery/packaging.py` (the audio arguments, one function); `picture/still_scan.py` (the stretch's start); `picture/renderer.py` and `picture/rendering.py` are called as they stand.
- **Tests:** new `tests/graph/test_preview.py` and `tests/picture/test_gates_stretch.py`; cases added to `tests/captions/test_documents.py`, `tests/picture/test_still_scan.py`, `tests/picture/test_sync_audit.py` and `tests/picture/test_text_trace.py`; `tests/graph/test_cli.py` names the verb; the gate's tests, `tests/graph/test_plan.py`, `tests/delivery/test_packaging.py` and `tests/graph/test_build_schedule.py` pass with their scenarios unchanged.
- **Documentation:** `docs/verbs.md` (the verb's row); `CHANGELOG.md`.
- **Films:** a film needs nothing; the time a preview saves the fused film is measured by the engine's maintainer at that film's first render on 0.38.0, before its release, and the engine's release notes cite it or say it is not yet taken (design decision 8).
- **Base:** `read-the-space-around-a-label` at its head, in release 0.38.0 after 0.37.0 (`c3209cc`).

Owner: the engine's maintainer.

## Sources

Numbered as in the design.
