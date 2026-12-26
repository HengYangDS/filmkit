## Context

The engine Change `declare-scenes-and-place-them` added a declared scene form and a layout contract with two placers: `yoga-layout` 3.2.1, whose Wasm is compiled and instantiated synchronously in the composed script, and `@lume/kiwi` 0.4.4, a pure-JavaScript Cassowary solver. `faster-films-less-by-hand` decision 6 runs the DDWG film's `boundaries` chapter through the trial under both, and says that after the trial the chosen placer stays and the other goes. The owner chose the constraint solver (D-269, 26 December 2026); the film Change `declare-the-boundaries-chapter` passes its picture gates unaided under it. Yoga's only remaining jobs are being the default name and a second implementation the layout tests keep in agreement.

## Goals / Non-Goals

**Goals:** one placer in the library, the constraint solver; the default names it; no Yoga resolve, loader or package in the engine.

**Non-Goals:** changing the layout contract's function or its 0.01 px margin slack, changing `FILMKIT_PLACER`, changing any film or its `package.json`, and widening the declared form.

## Decisions

**The library holds one placer.** `placers` maps `kiwi` to `kiwiPlace`. The placer name stays an argument so a name the library does not hold is still refused, naming the name and the placers it holds; the error path and its test stand.

**The default is `kiwi`.** `place()`'s `placer` default and `declareScene`'s fallback both change from `"yoga"` to `"kiwi"`. A film that wrote `window.__placer || "yoga"` in its own `placer.js` names the placer itself; the film Change switches it to `"kiwi"` in its task 5.1.

**The slack stays where it is.** `MARGIN_SLACK = 1e-2` stays 0.01 px. The constraint solver computes in doubles with integer divisions; `sizesOf` also computes in doubles, so the slack guards only the floating-point remainder of a box that ends exactly on a margin. The comment and the spec state that reason in place of Yoga's 32-bit rounding.

**The composer and the test loader lose only Yoga's hooks.** The `YOGA` resolve and the `WASM_LOADER` load in `compose.mjs`, and the `YOGA` resolve in `testing.mjs`, go. `@lume/kiwi` resolves to its `dist/kiwi.js`, which needs no loader hook.

## Risks / Trade-offs

- A film that named `"yoga"` as its placer now gets a refusal naming the placers the library holds. That is the intended signal: the film must choose `"kiwi"`. The DDWG film is the only declared film and switches in its task 5.1.
- The composed script shrinks by Yoga's embedded Wasm; no output changes for a "kiwi" placement.

## Migration

A film that declares `scene.placer = "yoga"` or `palette.PLACER = "yoga"` sets `"kiwi"` or removes the name.
