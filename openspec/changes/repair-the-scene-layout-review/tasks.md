# Tasks: repair the scene-layout review

## 1. The placement contract

- [x] 1.1 `layout/place.js`: margin slack `1e-2` px with its reason; `gap` a finite number at least 0; duplicate mark ids refused; link endpoints must be placed leaves (a group named as such); a link id equal to a mark id or another link id refused; `placers` a null-prototype object. Done when `tests/picture/layout.test.mjs` covers each refusal, fractional sizes at the bottom margin under both placers, and `toString` as a placer name.
- [x] 1.2 `layout/kinds.js`: `kinds` a null-prototype object and `defineKind` checks `Object.hasOwn`. Done when `kind: "toString"` is refused as unknown and `defineKind("__proto__", …)` is accepted as an ordinary name without touching the prototype.

## 2. The frame, the kinds and the declared scene

- [x] 2.1 `layout/frame.js`: a frame a film declares must state each field and each margin side; a missing or negative side is refused; no frame declared keeps the library's own. Done when a test refuses a frame with a missing margin and accepts the library frame.
- [x] 2.2 `layout/declared.js`: the scene takes the playback's scene alpha as its third argument and multiplies `q` by it; boxes are kept per drawing context (a `WeakMap` keyed by the context object); an unregistered link kind is refused with the mark-kind message. Done when tests draw a stage in a measuring context and then with real widths, and draw with a scene alpha.

## 3. Package resolution

- [x] 3.1 `picture/testing.mjs` and `picture/compose.mjs`: the engine fallback for `yoga-layout` and `@lume/kiwi` is used only where it exists; a missing package is named; `openModules` resolves `@lume/kiwi` to the film's copy. Done when a film kind imported by a layout module runs from the film's own `node_modules` in `openModules`, and a film without the package gets the named error.

## 4. Record and acceptance

- [x] 4.1 `CHANGELOG.md` under `[Unreleased]` records the repair; `openspec validate repair-the-scene-layout-review --strict` passes and the Markdown check passes.
- [ ] 4.2 A full proof passes under one host ticket at the Change's head; its record is kept under `build/evidence/repair-the-scene-layout-review/`.
