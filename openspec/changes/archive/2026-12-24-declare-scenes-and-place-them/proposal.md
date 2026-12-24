## Why

Decision 6 of the draft `faster-films-less-by-hand` was approved by the owner on 24 December 2026
(「照这个设计做」). In the DDWG film's chapter `boundaries` (segments 05, 06 and 07) eight files
hold 1,392 non-blank lines and 586 whole numbers of two to four digits for its 20 thoughts: the
scenes type the rows' y, the names' and rules' x and the rails' extent by hand. The engine's drawing
library can draw a scene but cannot place one from a declaration, and the choice of a layout engine
is settled by a trial on that chapter, not by argument.

## What Changes

- **The declared form**: a scene states its marks, their relations and their words; it types no
  x, y, width or height. A mark is a kind with its content; the library holds the kinds `name`,
  `note`, `rule`, `box`, `dot` and `link`, and a film registers its own with a measure and a draw.
- **The layout contract**: one function places a scene's tree of marks with the film's frame and
  the text measurer and returns `{x, y, w, h}` for every mark. Two placers implement it — Yoga
  (`yoga-layout` 3.2.1) and a constraint solver (`@lume/kiwi` 0.4.4) — and both place the same
  tree alike. Yoga's Wasm is compiled and instantiated synchronously from the bytes its package
  embeds.
- **Where it runs**: the registry accepts a declared scene as it accepts a hand-written one; the
  layout runs in the composed script at the first draw of a stage and is kept for that stage and
  edition; marks draw through the library's own primitives, so the gates read the same layout
  records and no gate changes. Hand-written scenes stay valid beside declared ones.

Out of scope: declaring a film's scenes (each film does that in its own Change), and dropping the
placer the trial does not choose.

## Capabilities

### New Capabilities

- `scene-layout`: the declared scene, its mark kinds and relations, the layout contract and its
  two placers.

### Modified Capabilities

None.

## Impact

`src/filmkit/picture/library/layout/` (new), `src/filmkit/picture/compose.mjs`,
`src/filmkit/picture/testing.mjs`, `package.json` and `package-lock.json` (`yoga-layout` 3.2.1,
`@lume/kiwi` 0.4.4), `src/filmkit/released.json`, `tests/picture/layout.test.mjs`. No existing
scene, drawing record or picture byte changes.
