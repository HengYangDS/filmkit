## Why

An independent read-only review of `declare-scenes-and-place-them` (landed at `87dbe12c`, not released)
found defects that the Change's own tests did not exercise. It was taken after the archive, against the
rule that a code Change is reviewed before it is archived; this Change repairs what it found.

- Yoga computes in 32-bit floats while `sizesOf`, `rootTop` and the margin check use doubles with a
  `1e-6` tolerance: a mark that ends exactly on a margin is refused by Yoga and accepted by kiwi, and the
  two placers' boxes differ by about `2e-5` px on fractional sizes.
- A declared scene keeps its boxes per stage index in a map that ignores which drawing context measured
  them: a measuring pass (fixed width estimates) drawn first fixes the boxes for every later frame, and a
  scene whose stage list changes with `t` reuses another stage's boxes.
- `declareScene` returns `(s, t)` and ignores the playback's third argument, the scene's fade alpha, so a
  declared scene pops at full opacity where a hand-written scene fades.
- `frameOf` fills a missing margin side with the library's default instead of refusing it, against the
  spec's "a frame with a missing or negative margin SHALL be refused".
- `placers` and `kinds` are plain objects and `gap` passes a loose `>= 0`: `placer: "toString"`,
  `kind: "toString"`, `defineKind("__proto__", …)` and `gap: "5"` are accepted or fail with wrong errors,
  and `gap: "5"` makes the two placers disagree.
- Links: a group as an endpoint gives a misleading "unknown marks" error; a link id equal to a mark id
  overwrites the mark's box; duplicate mark ids overwrite silently; an unregistered link kind throws a
  bare `TypeError`.
- `tests/picture/layout.test.mjs` resolves Yoga from `../../../../node_modules` which is wrong for an
  installed engine, `openModules` has no `@lume/kiwi` hook, and the composer's engine fallback names a
  directory an installed engine does not have.
- `design.md`, `proposal.md` and `CHANGELOG.md` say the placers "agree" without the tolerance, and the
  design says the composer resolves the packages from the engine's `node_modules` where the code prefers
  the film's.

## What Changes

- `src/filmkit/picture/library/layout/place.js`: margin tolerance `1e-2` px with the reason stated; gap
  must be a finite number at least 0; duplicate mark ids refused; link endpoints must be placed leaves
  and a group endpoint is named as such; a link id that names a mark or another link is refused; the
  placer registry is a null-prototype map.
- `src/filmkit/picture/library/layout/kinds.js`: the kinds registry is a null-prototype map.
- `src/filmkit/picture/library/layout/frame.js`: a frame the film declares must state every side of its
  margins and a number for its centre; a missing or negative side is refused. A film that declares no
  frame gets the library's own.
- `src/filmkit/picture/library/layout/declared.js`: the scene takes the playback's third argument
  (`alpha`, default 1) and multiplies every stage's `q` by it; boxes are kept per drawing context
  (a `WeakMap` keyed by the context object), so a measuring pass never fixes the drawn frames' boxes; a
  link of an unregistered kind is refused with the mark-kind message.
- `src/filmkit/picture/testing.mjs`: `@lume/kiwi` resolves from the film's `node_modules` in `openModules`;
  Yoga's engine fallback is used only where that directory exists.
- `src/filmkit/picture/compose.mjs`: the engine fallback for a package is used only where it exists and a
  film without the package is told to install it.
- `tests/picture/layout.test.mjs`: tests for fractional sizes and a bottom root under both placers, a
  declared scene drawn in a measuring pass and then with real widths, the scene alpha, frame refusal,
  registry and gap refusals, link and id refusals, and a film kind resolved from the film's own packages.
- `openspec/specs/scene-layout/spec.md` (through this Change's delta): the agreement is stated as within
  `0.01` px; the frame and link refusals are stated; the scene's fade and the measuring pass are stated.
- `CHANGELOG.md` under `[Unreleased]`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `scene-layout`: the margin tolerance, link and id refusals, the frame's sides, the scene's fade alpha and
  the measuring pass's boxes.

## Impact

- Declared scenes and the layout contract only; hand-written scenes and any film that does not import the
  layout modules compose to the same bytes.
- No package or version changes. The film trial's engine, taken from this repository's accepted tree,
  picks the repair up without a new release.
