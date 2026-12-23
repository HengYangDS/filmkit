## 1. The kept recordings

Evidence files named below are under `build/evidence/calibrate-the-sound-gates/`.

- [x] 1.1 Add `filmkit.soundtrack.calibration`: the table of lines over the sound gate's functions, the
      record's reading, and the comparison by equality. Done when tests show a named place missed, an
      unnamed place refused, a changed recording and a file without its pair each refused, and
      agreement passed.
- [x] 1.2 Ask `calibration` in `filmkit check`. Done when tests show its findings refuse the check, a
      passing verdict states the places named and caught, a film with no recording is named as not
      judged, and a changed set makes the check's node stale.

## 2. Keeping one

- [x] 2.1 Add the module command that cuts a thought with its record. Done when tests show a cut that
      agrees written and one that is judged otherwise refused with neither file written.

## 3. Real findings

- [x] 3.1 Keep the thoughts of `zh-R21-02` from the ETHOS soundtrack `16ccc3e4…` in a copy outside the
      film. Done when `onset` catches four of four named places and no line refuses another
      (`acceptance.md`).
- [x] 3.2 Show that the set refuses a weakened gate, and measure what the question costs. Done when a
      gate whose onset bound is raised to 0.5 s is refused on every one of the four, and
      `acceptance.md` states the seconds.

## 4. Documents and check

- [x] 4.1 State the question, the folder and the command in `docs/verbs.md` and `docs/film-layout.md`,
      record the Change under `Unreleased` in `CHANGELOG.md`, and state in the draft
      `let-narration-converge` what of its decision 7 stands. Done when
      `npm run format:markdown:check` passes.
- [ ] 4.2 Run `mise run check` on the lane head. Done when it passes.

## Workflow follow-up

- One independent review of the whole Change before its archive; then the full proof, land, closeout,
  publication, the hosted runs and the lane's retirement.
