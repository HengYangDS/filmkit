## Context

What a film's build did in the engine at `v0.23.0`; decision 3 states what of its checks still stands at `v0.51.0`. Read and measured on the released editions of the three films (DDWG film 1.3.1, ETHOS film 2.0.1, essentials film 1.0.2) on 18 November 2026. A mark such as [S4] names an entry under Sources at the end, where each record, script and page read is listed.

- A film's composition, `picture/film.js`, draws every frame on one Canvas 2D context. It touches 28 members of that context (paths, rectangles, arcs, text, transforms, alpha and dashes) and no DOM, style sheet, image, gradient or clip. The engine's audits already run it in Node on a stand-in canvas. [S2]
- A picture is captured from a headless browser by HyperFrames at 3840×2160 and 60 frames a second. The essentials film's captioned picture (36,000 frames) took 354.9 s at 8 workers on a quiet host. The build then derives the uncaptioned picture by a second encode with four proofs of the caption band (87 to 89 s), qualifies the renderer by a second render and an every-frame pair measure once a release, scans for one-frame faults and can repair them, and encodes the 1080p films from the UHD pictures. [S6]
- Composing is not the cost: 25.1 to 28.4 paints and 0.29 to 0.32 ms a frame, so the 90,000 frames of the DDWG film compose in 34.6 s in one process. Held frames are no lever either: 84 to 91 % of a film's frames are new pictures. [S5]
- 6,206 of the engine's 31,903 lines of Python and JavaScript stand in the twenty modules of that capture path and its proofs. [S4]

Spike N1 (18 November 2026, the essentials film's English edition, whole film, as one host ticket of 730 s): `@napi-rs/canvas` 1.1.1 (MIT, a Skia canvas for Node with a prebuilt binary for Apple silicon, published 12 November 2026) drew the unchanged composition. [S2] [S7]

| What                                     | Today                            | Native canvas, measured                                           |
| ---------------------------------------- | -------------------------------- | ----------------------------------------------------------------- |
| UHD captioned picture                    | 354.9 s, quiet host              | 135.5 s in 8 spans; 341.9 s in one process; 1-minute load 7 to 36 |
| UHD uncaptioned picture                  | derived, 87 to 89 s, four proofs | 139.9 s in 8 spans, drawn with no captions                        |
| 1080p picture                            | encoded from the UHD picture     | 112.4 s drawn at 1920×1080, one process                           |
| Two draws of 600 frames                  | a second render and a pair scan  | every frame's hash equal                                          |
| Against the released UHD picture, 36,000 | the floor of a rebuild is 45 dB  | average 54.10 dB, lowest 49.90 dB, no frame under 48 dB           |

Text agreed with the released picture to under 0.1 px in place and 0.4 % in ink, with the canvas's text renderer set to `system`. Its default, `portable`, drew the same labels 11 to 13 % lighter. The three lowest frames, looked at, differ in the antialiasing of long horizontal edges and in nothing else.

Spike N2 (18 November 2026, two host tickets of 432 s and 471 s): three more whole editions, their compositions unchanged, each UHD captioned picture drawn in four spans and compared with the released picture at every frame. [S3]

| Edition                  | Frames | Drawn in | 1-minute load | Mean     | Lowest   | Frames under 48 dB | Under 45 dB |
| ------------------------ | ------ | -------- | ------------- | -------- | -------- | ------------------ | ----------- |
| Essentials film, Chinese | 36,000 | 139 s    | 3 to 14       | 54.28 dB | 50.47 dB | 0                  | 0           |
| ETHOS film, English      | 54,000 | 205 s    | 14 to 16      | 58.67 dB | 50.05 dB | 0                  | 0           |
| DDWG film, English       | 90,000 | 350 s    | 15 to 16      | 54.20 dB | 47.25 dB | 31                 | 0           |

The DDWG film's lowest frames stand at 1,276.2 s, where one long horizontal rule is being drawn: the browser's rule carries a half-covered row under it and the canvas's edge is sharp. Looked at, no mark differs. Of the 216,000 frames of the four editions drawn in N1 and N2, none stands under the 45 dB floor of a rebuilt picture.

## Goals / Non-Goals

**Goals:**

- A film's pictures in a fraction of today's time, from the composition the film already has, with no step that exists to prove a capture.
- One drawing library, owned by the engine.
- A scene that states what stands where in relation to what, and is placed by a layout.
- A change that rebuilds its own span.

**Non-Goals:**

- A new look. Each slice is accepted against the released pictures, and a difference a viewer can see goes to the owner first.
- Rebuilding released editions. A release keeps its tag's engine and its bytes.
- Another review. The dimensions, the floors and the reviewers stay as they are.

## Decisions

Each decision states what it rests on, what was considered, why the option taken was chosen, where it applies, what would reopen it, and its sources.

1. **A picture is drawn by a native canvas that runs the film's composition unchanged.**
   - **Rests on:** spikes N1 and N2 above: four whole editions of three films, 216,000 frames, none under the floor of a rebuilt picture.
   - **Considered:** (a) the browser path, tuned further: 0.23.0 took its worker count, its derived picture and its qualification as far as measurements led, and the capture and its proofs remain; (b) Remotion: it renders through Chrome Headless Shell too, and its free licence is "for individuals and companies of up to 3 people"; (c) Motion Canvas: its latest stable release on npm is 3.17.2 of 14 December 2024; (d) Manim: animations are written in Python, so every scene would be written again; (e) `skia-canvas` 4.0.1, another Skia canvas for Node: not measured; (f) `@napi-rs/canvas`, which ran the three films' compositions as they are.
   - **Chosen because:** (f) keeps every scene and every audit a film has, removes the capture, and was measured on whole films. (e) stays the fallback if (f)'s supply fails a film.
   - **Applies to:** `picture/rendering.py` and what it starts; a render receipt names the canvas package, its version and its integrity in place of a browser. Three tools draw in the browser today beside the render: `geometry-check` and the cover's painting move to the canvas with the picture, and `whole-turns`, which answers a fault of that browser's arcs, is asked of the canvas once and then goes. `player-check players` keeps the browser, since it reads the delivered pages as a viewer's browser does; the pinned browser build and its driver stay in the supply for it.
   - **Reopened when:** a film's composition needs a canvas member the package lacks, a frame of a film stands under the floor of a rebuilt picture, or the package fails the engine's supply checks.
   - **Sources:** [S2] [S3] [S6] [S7] [S8] [S9] [S10] [S11] [S14].
2. **Text is drawn by the host's own renderer.**
   - **Rests on:** N1's text measurements; the package's README: `portable` draws text the same on every operating system under stated conditions, `system` draws it as Chrome does on each (CoreText on macOS).
   - **Considered:** (a) `portable`, the same pixels on every host and a visibly lighter face (11 to 13 % less ink on the labels measured); (b) `system`, the films' present look, which is the host's and may move with an update of the operating system, as the browser's did.
   - **Chosen because:** (b) changes nothing a viewer sees, which is this slice's aim.
   - **Applies to:** the renderer's one setting; the receipt states it and the operating system's version.
   - **Reopened when:** a film is to be built on another operating system, or an update of the operating system moves a frame under the floor.
   - **Sources:** [S2] [S7].
3. **Both pictures are drawn, and a renderer is qualified by frame hashes.**
   - **Rests on:** N1: the uncaptioned picture drawn in 139.9 s; two draws of 600 frames equal by hash; no browser raster left to draw a glyph wrong for one frame.
   - **Considered:** (a) keeping the derivation, its band audit, ground check, edge rows and scan; (b) drawing the uncaptioned picture with no captions and keeping the composition-level proof that captions change only their band.
   - **Chosen because:** (b) removes a second-generation encode and four proofs, and what is left proves the claim where it is made, in the paints.
   - **Applies to:** `picture/derivation.py`, `ground.py`, `band-audit.mjs`, `qualification.py`, `faults.py`, `repair.py` and the picture levels of `equivalence.py`, about 3,100 lines that go whole and parts of about 2,300 more; a floor against a reference stays for a rebuild.
   - **Built so far:** `draw-pictures-natively` (19 November 2026) draws on the canvas and states one digest of a render's drawn frames; `draw-both-pictures` (19 December 2026) draws both pictures, and the derivation and its ground check are gone; `judge-pictures-by-drawn-digests` (24 December 2026) states per-frame digests inside and outside the band, proves the captions before any render, draws the second time without an encoder, holds every frame's PSNR to the floor, and removes the pair scans, the sliver measure and the repair.
   - **What still stands, at `v0.51.0`:** the second render's pair scan, the every-frame comparison of the two pictures, the one-frame fault scan and the repair. In the last whole build of the DDWG film (0.49.1, 20 December 2026) they took 3,898 of its 7,017 s, 56 %: `qualify-renderer` 1,942 s, of which the second render 1,266 s, and `compare-pictures` 1,060 and 896 s, of which the composition's proof took 4 and 5 s. The fault they look for was the browser's: since pictures are drawn natively, the 35 distinct comparison records on this host, of engines 0.26.0 to 0.49.1, all pass, and no scan among them counts a fault frame [S17].
   - **The rest of the slice:** each draw states two digests of every frame, of the rows the captions cover and of the rows outside them, and nothing decodes a picture to compare it. The band comes from the composition's proof, which runs before any render.
     - The second draw of a stage runs without an encoder, in another count of spans, and its digests equal the first's.
     - An edition's two pictures state equal digests outside the band at every frame, so that a mark drawn wrong for one frame, or one that follows the captions, is refused to the pixel. Drawn from their own stages, 919 frames of the DDWG film's Chinese pictures differ only in rows 1914 to 1968, inside the band the proof reports [S18].
     - Inside the band, a frame that differs from both its neighbours while they are equal is refused, in each picture.
     - The encoder states each frame's luma PSNR while it encodes, held to today's floor of 45 dB at every frame in place of the sampled ones.
     - The pair scans, the sliver measure, the one-frame fault scan and the repair leave; a refusal names the command that draws the picture again.
   - **What it no longer sees:** an encoder that writes a small part of one frame wrong while the frame's PSNR hardly moves. None is known, and none was found.
   - **What it should save:** without an encoder four processes drew 162.5 frames a second and one process 92.0, against 59.0 for today's second render, on 6,000 frames at a 1-minute load of 18 [S18]. By that rate the last whole build would take about 3,770 s in place of 7,017. No whole film was built this way.
   - **Reopened when:** two draws of one stage differ on a host a film builds on.
   - **Sources:** [S2] (the module table at its end) [S4] [S17] [S18].
4. **The 1080p films stay scaled copies of the UHD pictures.**
   - **Rests on:** N1: a picture drawn at 1920×1080 is another picture than the scaled one (39.4 dB on average against the released 1080p film; text about 5 % heavier and crisper), drawn in 112.4 s.
   - **Considered:** (a) drawing 1080p directly, faster and a new look; (b) scaling as today.
   - **Chosen because:** (b). This slice's aim is a picture a viewer cannot tell from the release, and (a) changes the text's look.
   - **Applies to:** `delivery/packaging.py`, unchanged.
   - **Reopened when:** the owner prefers the directly drawn look; frames of both stand in N1's record for that comparison.
   - **Sources:** [S2] (`frames/1080p-pair-30.png`, `out/psnr-1080p.txt`).
5. **The engine owns the drawing library.**
   - **Rests on:** the films at their release tags: 22 to 29 library files and 2,482 to 2,844 non-blank lines in each film's `picture/film/` beside its scenes; of the 20 paths all three hold, one is byte-identical, five stand in two versions and fourteen in three.
   - **Considered:** (a) three copies kept in step by hand; (b) one module of the engine that a film's bundle imports, with a film's own marks and palette left in the film.
   - **Chosen because:** (b). A repair to a mark or a motion then reaches every film with the engine's release, and the audits and the picture read one definition.
   - **Applies to:** `film-engine`; each film's `picture/film/` loses what the engine holds.
   - **Reopened when:** a film needs a primitive whose behaviour must differ from the other films' and cannot be a parameter.
   - **Sources:** [S4].
6. **A scene is declared and a layout places it; the trial chooses the engine.**
   - **Rests on:** 38,874 non-blank lines of scene code in 160 files for the 263 thoughts of the English editions, 148 lines a thought, with 9,901 whole numbers of two to four digits; on 15 November 2026 four rendered pictures were voided by row gaps and pace findings that a gate had recorded and nothing had refused. In the DDWG film's chapter `boundaries` (segments 05, 06 and 07) eight files hold 1,392 non-blank lines and 586 such numbers for its 20 thoughts; scene 05 types the four rows' y, the names' and rules' x and the rails' extent, and its comments record four passes over them; the film's `layout.js` places scene 01 with no typed coordinate, and no other scene reads it [S19].
   - **Considered:** (a) the hand-set form with more gates; (b) a flexbox layout by Yoga (`yoga-layout` 3.2.1, MIT, "a portable layout engine targeting web standards"; its latest release on npm is of 13 December 2024); (c) a layout written for the films, which is the hand-written code this Change sets out to shed; (d) a constraint solver (`@lume/kiwi` 0.4.4, BSD-3-Clause, Cassowary in plain JavaScript, of 17 September 2024).
   - **Chosen because:** the declared form is what the films need whichever engine places it; the engine is chosen by a trial on one chapter, not by argument. Surveyed on 24 December 2026, no deployed skill, library package or installed tool lays out a film's scene from a declaration [S20].
   - **Applies to:** `scene-layout`; the engine's drawing library gains the declared form, the mark contract and one layout contract; hand-written scenes stay valid beside declared ones.
   - **The declaration.** A scene states its marks, their relations and their words; it types no x, y, width or height.
     - A mark is one kind with its content: a name, a note, a rule, a row or a list, a box or a frame, a link, a dot, a chart. The library holds the kinds, and a film registers its own (its charts, person marks, rails) with a measure and a draw.
     - A mark states its intrinsic box given the text measurer and the widest line it may take, and paints itself into the box the layout gives it. Its draw receives the box, never a coordinate.
     - A relation is one the film's `layout.js` already names: in a row or a column with a gap, attached beside an anchor at a side and a gap, under or before another mark, centred on the stage axis, within the frame's margins. The frame — 1920×1080, the stage axis, the margins — is declared once for the film, not per scene.
     - The words are the script's anchors: a mark or a stage arrives on `at(s, id)` or `saidAt(s, word, L(zh, en))`, as a scene names them today; a stage opens and closes by `stageIn` and `stageOut` on those anchors or a stage cut.
     - A mark placed by data states its relation to the data's scale, not a point: a bar's length and a point's place come from the scale the chart draws.
   - **The layout contract.** One function: given the scene's tree of marks with their relations, the film's frame and the text measurer, it returns a placed box `{x, y, w, h}` for every mark. A placer implements it; the declaration and the drawing are the same whichever placer runs. A placer places synchronously: a runtime whose module loads asynchronously (Yoga's WASM) is compiled and instantiated synchronously from its bytes.
   - **Where it runs.** In the composed script, at the first draw of a stage, and is kept for that stage and edition: the composed script already runs on the canvas that draws with the faces registered, and text is measured by the canvas that draws it (`measure` in `library/drawing/strokes.js`). A proof runs the same script; the width it measures with is the run's own, the canvas that draws or the faces' advance table (`readTextMetrics`). The composer's inputs do not change; the library is already one of them.
   - **What the gates see.** A declared scene draws through the same library calls (`text`, `stroke`, `fill`, `line`, `dot`, `box`), so the layout records are the same: a name the layout placed states its whole width, so the name rules read it as placed. No gate changes; the trial passes them with no exclusion and no override.
   - **Hand-written scenes.** The registry accepts a function as today or a declaration; the playback, the audits and the proofs do not tell them apart. A film may declare one scene and keep the next hand-written; no scene is rewritten for its own sake.
   - **The trial.** One chapter of one film: the DDWG film's `boundaries` (05, 06, 07), declared once and placed twice, by Yoga and by the constraint solver, on the same declaration and the same drawing.
     - It runs in the DDWG film's own lane on the engine's library before release: the engine Change adds the declared form, the kinds and the contract with both placers; the film Change declares the chapter and runs the film's gates. Nothing is released until the owner has seen the frames.
     - **Lines a thought needs:** non-blank lines of the chapter's declaration, and of any kind the film adds, over its 20 thoughts, against the 1,392 lines, 70 a thought, the chapter has today (the film, 140 a thought).
     - **Gates passed unaided:** the film's existing picture gates, name rules and review floors pass on the declared chapter with no exclusion, override or edit to a gate; a finding is a finding against the declaration or the placer.
     - **Frames against the release:** the declared chapter's frames at the same instants as the film's released picture (`v2.0.0`), with the lowest PSNR and the frames where it is lowest shown to the owner beside that picture. No pixel floor: the declared chapter is to read as well as the one it replaces, and the owner judges it.
     - **The choice:** the placer whose declared chapter passes the gates unaided and reads as well as the release; a placer that needs a typed position, an exclusion or an override has failed. If both pass, Yoga is kept, as the owner chose it on 4 December 2026 [S21].
     - **After the trial:** the chosen placer stays in the library and the other goes; the declared form stays as an addition, and films may declare scenes one at a time.
   - **Reopened when:** the trial chooses the placer; after that, when a scene cannot be declared without typing a position, or a film's kind cannot state its box.
   - **Sources:** [S4] [S12] [S19] [S20] [S21]; the draft `decide-before-heavy-work`, `design.md`, Context.
7. **A build addresses its stages by the content of their inputs.**
   - **Rests on:** a native draw is deterministic and joins spans by stream copy at whole groups of frames (N1: eight spans joined to 36,000 frames on the single process's keyframe grid; N2: four spans, each film's frame count whole). In the whole-edition trial of 19 November 2026 both pictures of both editions were drawn again, hours apart, to the same bytes, and the edition's package was still void: the comparison record binds each render receipt by SHA-256, and a receipt holds its run's times (the trial's finding 19). A stage addressed by its content needs records that hold no run time wherever another record binds them, as a duration record already does. [S16]
   - **Considered:** (a) whole-film renders after every change; (b) spans keyed by the digest of the composition, the timeline's part and the faces, drawn again only when the key moves.
   - **Chosen because:** (b), after decision 1 stands; with a browser capture a span was not reproducible enough to cache.
   - **Applies to:** `incremental-build`; the kit's scripts that order a build, about 2,400 files outside any repository, become tasks of the engine or go.
   - **Reopened when:** a film joined from spans differs in a drawn frame from the film drawn whole.
   - **Sources:** [S2] [S3] [S4] (`kit-scripts.txt`).
8. **The narration's fit to the runtime is solved by a narration that converges by itself, in a Change of its own.**
   - **Rests on:** the owner's words of 18 November 2026: the voice needs a systematic solution, not tuning by hand. Today a thought that a gate refuses is named in a targets file, narrated from other seeds, picked and bound by hand, and the runtime is fitted by pause limits.
   - **Considered:** (a) the hand-kept auditions, ranked better; (b) a speech model that takes a requested duration, which the installed `mlx-audio` carries for other models than the films' (Qwen3-TTS documents its own `speed` as not supported) and which changes the voice; (c) a narration that generates candidates, scores each by the film's declared gates and escalates by itself, with the speech model behind one interface.
   - **Chosen because:** (c): it removes the hand-kept inputs whatever the model is, and (b) becomes one engine behind that interface, measured like any other.
   - **Applies to:** the draft `let-narration-converge`; nothing in this Change.
   - **Reopened when:** not applicable here; see that draft.
   - **Sources:** [S1] [S13].

## Risks / Trade-offs

- `system` text is the operating system's. → The receipt states the version; a rebuild proof compares against the release with its floor; `portable` is there if a host must not matter.
- The canvas package was six days old on the day of the spike, and its Skia revision and advisories were not read. → The engine's release-age rule holds it like any supply; `skia-canvas` is the fallback.
- Edge antialiasing differs from the browser's on long horizontal edges. → Measured at 47.25 dB in the lowest of 216,000 frames; the owner was shown the spikes' lowest frames in a comparison page on 18 November 2026, and a film's edition drawn natively is released only after the owner has looked at that edition's lowest frames (the Change `draw-pictures-natively`, task 5.2).
- The work 0.23.0 put into the capture path (the derived picture, the qualification, the ending of a renderer's process group) is removed by the first slice. → It serves the released editions' rebuilds until then, and the handling of requests to end stays for the narration's processes.
- Declared scenes may not express every scene a film has. → Both forms stand side by side; no scene is rewritten for its own sake.

## Open Questions

- Not measured: the Chinese editions of the DDWG and ETHOS films; another host, operating-system version or the x64 build; the engine's gates, the still scan and the packaging on a native picture; the cover and the stills; span counts other than 1, 4 and 8; whether two encodes of equal frames are equal bytes, which would let a file's digest stand for its frames.
- Whether the audits take their text metrics from the canvas that draws the picture, which would retire the advance tables.
- Whether hardware encoding or a read-back without a copy moves the one-process rate, which the encoder bounds today.
- Which unit a film pins: the engine's release as today, or the engine with its canvas package's integrity in the film's lock.
- Whether a draft drawn at the film's own size reads as the film does. A draft at 1920×1080 does not where text stands on half a draft pixel: both renderers set text on whole pixels, and in one released edition both drafts end a still run that the film holds over the limit [S15]. A native draft could be every sixth frame of the picture itself, drawn as the picture is; what that costs on a whole edition, and whether its scan then equals the film's, is not measured.

## Sources

Read or measured on 18 November 2026 unless a date is given. Paths under `build/evidence/` are the canonical checkout's local evidence.

- **[S1] The owner, 18 November 2026:** asked for a better design, faster and better with less written by hand, breaking changes allowed, and agreed to the direction; asked that a decision name its sources; asked for the voice's systematic solution rather than tuning by hand.
- **[S14] Where the engine starts a browser:** at `v0.23.0`, `src/filmkit/picture/headless-browser.mjs` and its three importers, `picture/geometry-check.mjs`, `picture/whole-turns.mjs` and `delivery/player-check.mjs`, beside the renderer that `picture/rendering.py` starts.
- **[S2] Spike N1:** `build/evidence/faster-films-less-by-hand/n1/report.md` with `render.mjs`, `ticket.sh`, `spans.sh`, `tickets.txt`, `timeline.txt`, `out/members.json`, `out/psnr-*.txt`, `out/hash-sys-*.txt`, `frames/` and the lock of the canvas package. Subject: `ddwg-essentials-film` at `v1.0.2`. One host ticket of 730 s, the 1-minute load from 6.7 to 35.8.
- **[S3] Spike N2:** `build/evidence/faster-films-less-by-hand/n2/report.md` with `ticket.sh`, `spans.sh`, `tickets.txt`, `timeline.txt`, `out/psnr-*.txt`, `probe-*.txt`, `low/`. Subjects: `ddwg-essentials-film` at `v1.0.2`, `ethos-film` at `v2.0.1`, `ddwg-film` at `v1.3.1`. Two host tickets of 432 s and 471 s, the 1-minute load from 3.4 to 16.4.
- **[S4] Counts of code:** `build/evidence/faster-films-less-by-hand/figures/figures.py` with its output `figures.json` and `figures.txt`, run on `filmkit` at `v0.23.0` and the three films at the tags above; `kit-scripts.txt` beside them, with its command.
- **[S5] What composing costs:** `build/evidence/faster-films-less-by-hand/unique-frames.mjs` and `unique-frames.txt`: each film's English timeline composed in one Node process.
- **[S6] Today's render and derivation times:** the archived Change `2026-11-17-shorten-the-build`, `design.md`: Context (the film trial, the essentials film at 1.0.2) and decision 2 (bench5: 354.9 s with 8 workers, 17 November 2026, other processes using 3.1 to 3.7 cores).
- **[S7] `@napi-rs/canvas`:** [its npm registry entry](https://registry.npmjs.org/@napi-rs/canvas) (latest 1.1.1, MIT) and [its README](https://github.com/Brooooooklyn/canvas) (the text renderers `portable` and `system`; the Skia badge reads `chrome/m157`).
- **[S8] Remotion:** [License and pricing](https://www.remotion.dev/docs/license/pricing) ("For individuals and companies of up to 3 people.") and [Chrome Headless Shell](https://www.remotion.dev/docs/miscellaneous/chrome-headless-shell) ("Remotion downloads "Chrome Headless Shell" into your `node_modules` to render videos.").
- **[S9] Motion Canvas:** [the npm registry entry of `@motion-canvas/core`](https://registry.npmjs.org/@motion-canvas/core) (latest 3.17.2, published 14 December 2024).
- **[S10] Manim:** [Manim Community's documentation](https://docs.manim.community/en/stable/) (v0.22.1; "Manim relies on Python's simplicity to generate animations programmatically").
- **[S11] `skia-canvas`:** [its npm registry entry](https://registry.npmjs.org/skia-canvas) (latest 4.0.1, MIT). Not installed and not measured.
- **[S12] Yoga:** [the npm registry entry of `yoga-layout`](https://registry.npmjs.org/yoga-layout) (latest 3.2.1, MIT, published 13 December 2024) and [its site](https://www.yogalayout.dev/). Not installed and not measured.
- **[S13] Speech models with a duration or a speed:** `build/evidence/faster-films-less-by-hand/figures/mlx-audio-duration-parameters.txt`, a search of the installed `mlx-audio` 0.6.6 for such parameters. No model was run.
- **[S15] A draft against its film:** `build/evidence/draw-pictures-natively/drafts/label-step.md` and `report.md` beside it (18 November 2026): the ETHOS film's Chinese edition at `v2.0.1`, its drafts by the browser and by the native canvas and its released films at both sizes, one label's place read every 0.2 s from 844.8 to 846.4 s.
- **[S16] A redraw to the same bytes:** the whole-edition trial's report, `build/evidence/faster-films-less-by-hand/whole-edition-trial/report.md`, finding 19 (19 November 2026); `src/filmkit/picture/equivalence.py` (`picture_bindings`: a picture's file and its receipt by SHA-256) and `src/filmkit/delivery/packaging.py` (`film_inputs`: the comparison record by SHA-256) at `db7a837`.
- **[S17] What the pair checks cost and found:** the run records of `ddwg-film` below `build/evidence/records/` (engine 0.49.1, 20 December 2026, the 1-minute load from 11 to 31), summed by node; and the `caption-equivalence.json` records written since 19 November 2026 below `ddwg-film/build/evidence`, its open lane, `ethos-film/build/evidence` and this repository's `build/runtime/work`. Read on 24 December 2026. 18 of the 35 records hold the every-frame scan's count; the others state a passing verdict without one.
- **[S18] Drawing without an encoder, and the rows captions touch:** `build/evidence/faster-films-less-by-hand/frames-digest-2026-12-24/`, 24 December 2026: `README.md`, `measure.mjs` with `result.json` (one host ticket of 205 s) and `band.mjs` with `band.json`. Subjects: staged pictures of the DDWG film's Chinese edition from its open lane. The encoder's PSNR was tried on a two-second test pattern only.
- **[S19] The film's layout primitive and the trial chapter's scenes:** `ddwg-film` at its `dev` of 24 December 2026: `picture/film/layout.js`, `picture/film/scenes/f01/{scene,four,work}.js`, `picture/film/scenes/f05/scene.js`, `f06/scene.js` and `f07/*.js`, `content/film.toml` and `content/en/film-script.json`; counted by a script over those eight files: 1,392 non-blank lines, 586 whole numbers of two to four digits, 20 utterance groups. The released picture for comparison is `v2.0.0`.
- **[S20] What was surveyed and the candidates:** `build/evidence/faster-films-less-by-hand/scene-layout-2026-12-24/survey.txt` (`tool-survey`, 24 December 2026: no deployed skill, library package or installed tool covers a film's declared scene layout); the npm registry entries of `yoga-layout` 3.2.1 (MIT, 13 December 2024; an ES module whose WASM loads asynchronously) and `@lume/kiwi` 0.4.4 (BSD-3-Clause, 17 September 2024; plain JavaScript, no dependencies).
- **[S21] The first Yoga trial and the owner's choice of Yoga:** `build/evidence/retrospectives/2026-12-04.md` (4 December 2026: a table computed by Yoga at build time drove the composed stage in a copy and drew film time 41.5 within 1.04 % of the frame cut from the film; only scene 01 read the table); the owner's words of 4 December 2026 14:04:04 「全局性地，禁止手动坐标」 and 14:22:26 「按 1 做，先出那一帧」, in `build/evidence/owner-words.md`.
