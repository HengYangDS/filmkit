## Context

The Change repairs the findings of an independent review of `declare-scenes-and-place-them` (archived and
landed at `87dbe12c`). The review is recorded in the filmkit evidence folder
`build/evidence/declare-scenes-and-place-them/state.md`; the findings are summarised in `proposal.md`.

## Goals / Non-Goals

**Goals:** the layout contract's refusals hold for every input the spec names; the two placers place the
same tree within the precision of Yoga's 32-bit arithmetic; a declared scene draws as a hand-written one
under the playback (scene fade, measuring pass); package resolution names what it needs and fails with a
clear message.

**Non-Goals:** changing the layout contract's design, the mark kinds, the placer algorithms, any film's
source, or the package set.

## Decisions

**Tolerance.** Yoga's boxes are float32 sums of positions near 1000 px: an error of 1e-4 to 1e-3 px.
`place` checks the margins with `1e-2` px (`MARGIN_SLACK`), documented as Yoga's rounding; a mark truly
outside by a hundredth of a pixel or more is still refused. The test's `near` becomes `1e-2` too, and a
test places fractional sizes at the bottom margin under both placers. The spec states the agreement as
"within 0.01 px".

**The stage cache.** `declareScene` keeps boxes per drawing context: a `WeakMap` keyed by the context
object (`canvas.ctx`), then by `layout.scene`, then by stage index. A measuring pass swaps in its own
context object (`measuringContext()`), so its boxes die with it; a real frame places with the real
context. The stage list and each stage's tree are the same at every `t` (only anchors, times and
appearance depend on `t`); the spec states this.

**The scene's fade.** `declareScene`'s returned scene takes `(s, t, alpha = 1)` like a hand-written scene
and multiplies each stage's `q` by it.

**The frame.** `frameOf(undefined)` keeps the library's frame. A frame the film declares must state
`w`, `h`, `axis`, `centre` and all four sides of its margins, each a finite number, and the margins at
least 0; a missing or negative side is refused. A film frame that omits a field is refused, not filled.

**Registries.** `kinds` and `placers` are null-prototype objects (`Object.create(null)`), so a name like
`toString` is not found; `defineKind` checks `Object.hasOwn`. `gap` must be `typeof === "number"`,
finite and at least 0. `align` and the root's `y` are checked against their sets as today.

**Links and ids.** `sizesOf` records the ids it meets and refuses a second mark with the same id.
`place` refuses a link whose endpoint is not a placed mark, naming a group's id as a group; refuses a
link id that equals a mark id or an earlier link id; `declared.js` refuses a link whose `kind` is not
registered with the mark-kind message.

**Package resolution.** `compose.mjs` and `testing.mjs` try the film's `node_modules` first; the engine's
own is used only where that directory exists (a source checkout). A missing package names it. `openModules`
gains a `@lume/kiwi` hook to the film's `node_modules/@lume/kiwi/dist/kiwi.js`.

**Documents.** The archived Change's design and the CHANGELOG are history and are not edited; this
Change's `CHANGELOG.md` entry under `[Unreleased]` states the repair. The spec delta below states the
agreement with its tolerance and the two new refusals.

## Risks / Trade-offs

- `1e-2` px accepts a mark that is outside a margin by less than a hundredth of a pixel; no renderer
  draws at that precision.
- Caching per context object means a real frame's boxes are placed once on the first real draw, as before,
  and once per measuring pass, as the measuring pass needs.
