## 1. The release

- [x] 1.1 Open `AGENTS.md` with the paradigm's agent entry, word for word. Done when `ethos status` reports no
      `agents-entry` and the Markdown check passes.
- [x] 1.2 Turn `Unreleased` into the section of 0.45.0, dated the day of the release, with its compare link; set
      `VERSION` to 0.45.0 and the tag in `docs/install.md` to v0.45.0. Done when the release commit touches those three
      files only and `git diff --check` finds nothing.
- [x] 1.3 Run `mise run bootstrap` on the lane under a host ticket, then `npm run format:markdown:check`. Done when both
      pass.
- [x] 1.4 Compare an edition that declares no speaking-rate line with the one 0.44.1 made (design decision 3). Done when
      every compared file is named with its two SHA-256 values in the evidence. (Made on 11 December on the engine
      the release carries: 16 of 16 outputs of the DDWG film's Chinese edition the same,
      `control-the-speaking-rate/compare-zh-no-line.txt`.)
