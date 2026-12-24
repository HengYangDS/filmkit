## 1. The declared form and the layout contract

- [x] 1.1 The frame (`layout/frame.js`), the kinds registry with the built-in `name`, `note`, `rule`, `box`, `dot` and `link` kinds (`layout/kinds.js`), and `place` with `sizesOf` (`layout/place.js`): `tests/picture/layout.test.mjs` places a row-and-column tree with both placers, refuses a mark outside the margins, an unknown kind, a gap below 0, an unknown alignment and an unknown placer.
- [x] 1.2 The Yoga placer (`layout/yoga.js`) and the constraint-solver placer (`layout/kiwi.js`): `tests/picture/layout.test.mjs` asserts both place the same tree alike at top, centre and foot.
- [x] 1.3 The declared scene (`layout/declared.js`): the registry accepts it; it places each stage at its first draw and keeps the boxes; a film registers its own kind; a link's box is its marks' span. `tests/picture/layout.test.mjs` covers all four.
- [x] 1.4 The composer and the test loader resolve `yoga-layout`'s unmapped files, from the film's own `node_modules` where it stands (the engine installed in a film's environment carries none), and the composer strips the loader's `import.meta.url`; `tests/picture/layout.test.mjs` composes a film with a declared scene and draws it in the headless composition, and `tests/picture/test_library.py` lists the six `layout/` modules with their exports.

## 2. Supply and record

- [x] 2.1 `yoga-layout` 3.2.1 and `@lume/kiwi` 0.4.4 are declared in `package.json`, locked in `package-lock.json`, and `src/filmkit/released.json` is written by `mise run fix`.
- [x] 2.2 `CHANGELOG.md` records this Change under `[Unreleased]`.

## 3. Acceptance

- [x] 3.1 `openspec validate declare-scenes-and-place-them --strict` passes, the Markdown check passes, and the layout tests and the picture tests pass.
- [x] 3.2 A full proof passes under one host ticket at the Change's head; its record is kept under `build/evidence/declare-scenes-and-place-them/`.
