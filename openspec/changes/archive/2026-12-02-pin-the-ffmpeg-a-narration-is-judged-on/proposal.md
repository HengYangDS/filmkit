## Why

`filmkit narrate` judges each take on FFmpeg's decode, and the narration's run records state no FFmpeg. Since `judge-a-takes-phrase-ends-as-the-assembly-decodes-it`, landed in this release's lane, every take's phrase ends rest on FFmpeg's decode, as, before it, a take's caption cues where its language declares a reading rate, and its clarity: the convergence judges the phrase ends, and those caption cues, on the take as the assembly decodes it, through FFmpeg's resampler, and the clarity on FFmpeg's decode to 16 kHz. The node `narrate` declares no tools, so its records pin its model snapshots alone, while `assemble` and `check-sound` declare FFmpeg and ffprobe and pin both. After an upgrade of the host's FFmpeg the plan therefore calls the assembly and the sound gate stale and the narration fresh: `filmkit build` assembles and gates the sound on the new decode, while each take's verdicts stand on the former one, and the gate may refuse a take that the narration settled. That reopens, for every upgrade, the gap the phrase Change closed for one decode. Its independent review found it (finding 7), its design names it among its risks, and the engine's queue holds it as row 6ag [S1], [S2], [S3].

A pin stands for the verdicts where a judgment follows the narration that writes it. The narration run by hand, without the convergence, writes the node's whole record and judges nothing, and the engine lets it run while the plan calls the narration ready and stale, whatever makes it stale, the engine's version among them. The second reading of this draft found that door [S7].

## What Changes

- **The narration pins the FFmpeg its takes are judged on.** `narrate` names `MEDIA`, the engine's FFmpeg and ffprobe, among its tools, as every node of the table that reads FFmpeg's output does. Its run record then states both versions beside its model snapshots, and another version makes `narrate` of each edition stale, naming both, by the engine's one rule for tools. No function changes for it: the pins, the plan's reasons, the run's key, the build's search for missing host programs and the check of each run's opens already read every node's tools.
- **A whole narration by hand refuses a stale narration.** The narration `python -m filmkit.narration.narrate` run with no `--ids`, no `--dry-run` and no `--converging` refuses before any step while the plan calls `narrate:<code>` ready and stale, naming `filmkit narrate --edition <code>`, whose convergence judges every take after each narration it runs. A narration of chosen segments, whose partial record never makes the node fresh, and a dry run ask the plan as before.
- **What an FFmpeg upgrade then asks of a film.** `filmkit build` of a closure that holds an edition's narration refuses before any node runs and names `filmkit narrate --edition <code>`, as after an engine release. That command narrates once, reusing every take whose request is unchanged, and judges every take again on the new decode; a thought that a line now refuses gets candidates, as any refused thought does. The sound chain then builds on the decode the verdicts were taken on.
- **The plan names a missing FFmpeg before a narration's ticket.** A stale narration is GPU work, so `filmkit plan` names FFmpeg's Homebrew install for FFmpeg and for ffprobe where the host lacks them, before a ticket is taken for `filmkit narrate`, whose judgment starts FFmpeg.
- **The descriptions say what a node's tools are**: `Node`'s, that they are the host tools whose versions its records pin, those its run starts and, for the narration, those its verb judges its takes with; `runs.pins`', that it pins each encoder among the node's tools; and `build.missing_tools`', that it names each program the heavy work's tools name, as `build`'s, the build module's and `filmkit plan`'s descriptions then say too.
- **Tests first**, failing on the lane's base and passing after.
- **Breaking:** these outcomes change from what the engine at `6ef0ef0b` gives:
  - After the host's FFmpeg or ffprobe changes, `filmkit plan` calls `narrate` of each edition stale, naming both versions, where it called it fresh, and `filmkit build` of a closure that holds that narration runs no node and exits 1, naming `filmkit narrate --edition <code>` for each such edition. Before, `filmkit build sound:<code>` assembled and gated the sound, and `filmkit build narrate:<code>` and `select:<code>` found every node fresh and exited 0; `filmkit build all` exited 1 before as well, naming the light work to run first.
  - On a host without FFmpeg, a stale narration's FFmpeg and ffprobe count among the programs that heavy work names. For a closure whose other heavy work starts no FFmpeg, `narrate:<code>` and `sound:<code>` among them, `filmkit plan` names their two install lines where it named none, and `filmkit build` exits 2 with them beside the narration's line, where it exited 1 with that line alone.
  - A whole narration by hand, `python -m filmkit.narration.narrate --language <code>`, exits 1 before any step while the plan calls `narrate:<code>` ready and stale, naming `filmkit narrate --edition <code>`, where it narrated the edition and made the node fresh with no take judged.

On an unchanged FFmpeg, no take, receipt, alignment, transcript, selection, soundtrack, picture or film changes a byte, and no verdict changes: the decode is the same and no judging code changes. The narration's run record states two more pins, and so the next narration's run key differs and its receipt, alignment and transcript stand in another key's folder, as after every engine release, whose version the key also holds.

Out of scope: the convergence as a node of the table; an FFmpeg version in `convergence.json`; a convergence that a request to end or a fault stops between its narration and its judgment, which leaves the narration fresh on pins no judgment saw (the design's decision 7 and Risks, a queue row of its own); `filmkit narrate` naming a missing FFmpeg before its first model loads (the design's open question); the host's FFmpeg in the locked toolchain.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `run-records`: the requirement that a node that encodes binds the host's encoders also binds the narration to the FFmpeg its takes are judged on, and the requirement that heavy work's host programs are found before any ticket names each program that the heavy work's tools name, the narration's among them, where it named each program the heavy work starts.
- `narration-convergence`: one requirement added, that a whole narration by hand refuses a stale narration.

## Impact

- **Engine:** `graph/chain.py` (one node's tools and its comment), `graph/nodes.py` (the description of `Node.tools`), `graph/runs.py` (one phrase of `pins`' description), `graph/build.py` (the phrase that names the heavy work's programs, in `missing_tools`', `build`'s and the module's descriptions), `graph/cli.py` (the same phrase in `plan`'s description) and `narration/narrate.py` (`main` and its docstring). Sizes in the design's decision 6.
- **Tests:** `tests/graph/test_run_records.py`, `tests/graph/test_build_schedule.py` and `tests/narration/test_narrate.py`.
- **Films:** no output byte and no verdict on an unchanged FFmpeg; two more pins in each narration's run record, which every engine release narrates again in any case. After the next FFmpeg upgrade, one `filmkit narrate` of each edition, GPU work in a ticket of its own, before the sound builds again: for the ETHOS film's December Chinese edition, a convergence that narrated reusing every take took 89.4 s at 0.41.0, before this release's judgment decodes each take once more, and takes about 102 s at 0.42.0 (est., not measured; the design's Context) [S2], [S4]. The three films whose `film:narrate` task runs the narration by hand pin engine v0.22.3 and meet the refusal only when they adopt 0.42.0; a film that adopts it narrates through `filmkit narrate`, as the ETHOS film's December lane, which holds no such task, does at 0.41.0 [S8]. The outcomes the **Breaking:** statement names.
- **Documentation:** `CHANGELOG.md`, its entry marked **Breaking:**.
- **Release:** filmkit 0.42.0, landed on the lane's head after the code of `run-the-browser-tools-as-the-engine-tools-run`, before the lane's one landing check, where the lane has room by 4 December 2026; else the release after (the design's decision 5).

Owner of the Change: the engine's maintainer.

## Sources

Numbered as in the design.
