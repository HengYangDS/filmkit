## Why

On the browser build that the engine pins, `filmkit deliver` refuses players that keep the film on the screen. Its players' check watches each switch of a player through a screencast and judges the frames before and after the click; it sets the click on Node's clock and places each frame by the time that the browser stamps on it. Chrome Headless Shell 158.0.8127.88, the checks' browser since 0.39.0, stamps its frames up to 11 ms ahead of Node's clock (a still page's frame 7.5 to 9.1 ms), where 152.0.7977.30 stamped them up to 3.4 ms behind. So the one frame that a still page sends before the click reads as sent after it, no frame stands before the switch, and the switch reads "was not watched: no frames were read around it". The sample's delivery at 0.41.0 failed so on 9 of its 10 switches, and every film's last delivery, of 16 November, ran on 152. No proof or release ran the check on 158, so the fault stood unseen from 0.39.0 to 0.41.0. `filmkit review prepare` runs the same check. The December edition delivers with 0.42.0, so every film's delivery waits on this Change; the engine's queue holds it as row 6ah [S1] to [S4].

## What Changes

- **The players' check reads a switch's frames in the order in which they reach it.** The watch sets apart the frames it received before it makes the click as the frames before the switch, and every frame it receives afterwards as a frame after it. It makes the click itself, `watch.click(selector)`, so that the moment of the click, the split and the click stand in one place, in that order. A frame that the check received before it made the click left the browser before the browser had the click, so on every build it shows the film as it stood before the switch.
- **Each frame is timed by its arrival on the check's own clock.** A frame of the cover or of one flat colour is named with the milliseconds from the click to its arrival, on Node's monotonic clock, `performance.now()`, which also times the switch's `elapsed`. The frame was painted no later than that.
- **The judgment stays as it is**: the same frames around the switch, the same distances and bounds, the same problems in the same words, and the same fields in the receipt.
- **Tests first**: a stand-in browser that stamps its frames 8 ms ahead of the check's clock, 1 ms behind it, or from another origin, each switch read, whose first case fails on the lane's head as the sample's delivery failed; the screencast's test, which times each frame on a clock that its stand-in advances; and a test that calls `watchedSwitch` itself on the stand-in, which reads the switch and times it on that clock.
- **A guard drives the watch in the real browser.** A test watches four switches of a still page in the browser build supplied below the sample, each to be read; where no build is supplied, it is skipped and names why. On 158 it fails on the lane's head and passes with the Change. The lane's landing check runs it on the pinned build; the hosted jobs, which supply no browser, skip it.

Not breaking: no field, command, status or problem's wording changes. The outcome that changes is the one the Change fixes, recorded under `Fixed`: on 158, a switch whose page keeps the film on the screen is judged and passes where it was refused as not watched.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `film-package`: a requirement added, "The readback places a switch's frames by their arrival": how the check tells the frames before a click from those after it, and on which clock it times them, beside the requirement that it watch what each switch paints.

## Impact

- **Engine:** `delivery/player-frames.mjs` (`paintedFrames`, `watchScreen`) and `delivery/player-read.mjs` (`watchedSwitch`, two lines, exported for its test). Sizes in the design's decision 8.
- **Tests:** `tests/delivery/player-frames.test.mjs`: the stand-in's tests, the test of `watchedSwitch` and the guard, which launches the browser build supplied below the sample through the engine's launcher, about 3.6 s for each run, names the build it ran on, and is skipped, naming why, where none is supplied (design decisions 5 and 9).
- **The lane:** the pinned browser build placed below the lane's sample with no download, an APFS clone of a verified supply checked against the engine's pins, in an ignored folder, so that the lane's landing check runs the guard (task 1.2).
- **Films:** no output byte and no delivered member changes. The players' receipt, `player-check.json`, keeps its fields; each switch's `painted` times and `elapsed` are read on the check's clock. A film adopts the Change with 0.42.0 and changes nothing in its sources; its next `filmkit deliver` and `filmkit review prepare` run the check on the pinned build.
- **Documentation:** `CHANGELOG.md` under `Unreleased`, `Fixed`; the specification through the delta.
- **Release:** filmkit 0.42.0, on its critical path.

Owner of the Change: the engine's maintainer.

## Sources

Numbered as in the design.
