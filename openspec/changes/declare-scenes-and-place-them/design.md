## Context

Decision 6 of `faster-films-less-by-hand` states what the declared form, the contract and the trial
are; this Change builds the engine's part: the declared form, the kinds and the contract with both
placers. The film's trial (the DDWG film's chapter `boundaries`) runs in the film's own lane and
Change.

## Goals / Non-Goals

**Goals:** a scene declared as marks and relations, placed by one contract with two placers that
agree on the same tree, drawn through the library's primitives so the gates read it as they read a
hand-written scene, and running inside the composed script without an asynchronous module load.

**Non-Goals:** rewriting any scene, changing a gate, choosing the placer, and loading data-driven
marks (a film kind states its own measure and draw).

## Decisions

**The tree.** A node is a mark (`{id, kind, ...props}`), a `row` or a `column` with a `gap` and a
cross-axis `align` (`start`, `center`, `end`). A relation "attached below or before a mark" is a
row or column whose children are the mark and the attached one in order, which is how the film's
`layout.js` already names attaching: one structural law, no separate relation kind. The root is
centred on the frame's axis; its `y` is `top` (the top margin), `centre` or `bottom`. The frame
(`w`, `h`, `axis`, `centre`, `margins`) is the palette's `FRAME`, or the library's own when a film
declares none. A mark outside the frame's margins is refused by `place` for either placer.

**The kinds.** `defineKind(name, {measure, draw})`. `measure(props, {measure, width})` returns the
intrinsic `{w, h}` given the text measurer and the widest line the mark may take; `draw(props, box,
env)` paints into the placed box and never takes a coordinate. The `text` primitive records
`placed: true` and `whole`, so the name rules read a placed name as they read a hand-written one.

**The placers.** Yoga: each node a Yoga node with its measured width and height, rows and columns
as flex directions with `setGap`, a frame-sized wrapper holding the root at its absolute position,
`setPointScaleFactor(0)` so no position rounds. Its Wasm is compiled and instantiated through the
`instantiateWasm` hook from the base64 bytes the loader embeds, decoded by a small decoder because
the composition context holds no `atob`; the composer resolves the package's unmapped subpaths and
replaces the loader's `import.meta.url`. Kiwi: left and top as variables per node, sizes as
constants, and each row, column and root position a required linear equality.

**Links.** A link joins two placed marks, takes no room, and its box is the two marks' span.

## Risks / Trade-offs

Both placers compute the same positions by construction, so the trial judges the declared form and
the reading of the chapter, and the engine's ergonomics, more than the engines' tie-breaking. The
trial's `lines a thought needs` and `gates passed unaided` figures will show whether a placer's
own constraints are needed where the tree cannot say a relation.

## Migration

No existing file's behavior changes; the library gains new modules and the composer resolves two
packages from the engine's own `node_modules`. Films that do not import the layout modules compose
to the same bytes.
