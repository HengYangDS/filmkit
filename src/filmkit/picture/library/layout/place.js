/* The layout contract: given a scene's tree of marks with their relations, the film's frame and the text measurer, it
 * returns a placed box {x, y, w, h} for every mark. A placer implements it (yoga.js, kiwi.js); the declaration and the
 * drawing are the same whichever placer runs.
 *
 * A tree node is one of:
 *   mark     { id, kind, ...props }                        a leaf, sized by its kind's measure
 *   row      { id?, row: [nodes], gap = 0, align }         left to right with `gap` between; align is start, center or end
 *   column   { id?, column: [nodes], gap = 0, align }      top to bottom with `gap` between
 * The root is centred on the frame's axis; its `y` is top (the top margin, the default), centre or bottom. Every mark
 * stays within the frame's margins. A link joins two placed marks and takes no room; its box is their span. */

import { measure as canvasMeasure } from "../drawing/strokes.js";
import { frameOf } from "./frame.js";
import { kinds } from "./kinds.js";
import { kiwiPlace } from "./kiwi.js";
import { yogaPlace } from "./yoga.js";

// A null prototype, so a name such as "toString" is not a placer.
export const placers = Object.assign(Object.create(null), { yoga: yogaPlace, kiwi: kiwiPlace });
/* Yoga places in 32-bit floats and sizesOf in doubles: a box that ends exactly on a margin can read a few
 * ten-thousandths of a pixel beyond it. */
export const MARGIN_SLACK = 1e-2;
export const ALIGN = new Set(["start", "center", "end"]);
export const ROOT_Y = new Set(["top", "centre", "bottom"]);

export const isGroup = (node) => Array.isArray(node.row) || Array.isArray(node.column);

export function childrenOf(node) {
  return node.row ?? node.column ?? [];
}

/* The intrinsic size of every node, bottom-up: a leaf from its kind's measure, a row or a column from its children. */
export function sizesOf(root, { frame, measure }) {
  const sizes = new Map(),
    named = new Set();
  const available = frame.w - frame.margins.left - frame.margins.right;
  const walk = (node, room) => {
    let size;
    if (isGroup(node)) {
      if (node.id !== undefined && named.has(node.id))
        throw new Error(`Two marks or groups are named "${node.id}"`);
      if (
        node.gap !== undefined &&
        !(typeof node.gap === "number" && Number.isFinite(node.gap) && node.gap >= 0)
      )
        throw new Error(
          `The ${node.row ? "row" : "column"} ${node.id ?? ""} names a gap that is not a number at least 0`,
        );
      if (node.id !== undefined) named.add(node.id);
      const align = node.align ?? "center";
      if (!ALIGN.has(align))
        throw new Error(
          `The ${node.row ? "row" : "column"} ${node.id ?? ""} aligns to "${align}", not start, center or end`,
        );
      const kids = childrenOf(node).map((child) => walk(child, node.width ?? room));
      const gap = node.gap ?? 0;
      if (node.row)
        size = {
          w: kids.reduce((a, s) => a + s.w, 0) + gap * Math.max(0, kids.length - 1),
          h: Math.max(0, ...kids.map((s) => s.h)),
        };
      else
        size = {
          w: Math.max(0, ...kids.map((s) => s.w)),
          h: kids.reduce((a, s) => a + s.h, 0) + gap * Math.max(0, kids.length - 1),
        };
    } else {
      const kind = kinds[node.kind];
      if (!kind)
        throw new Error(
          `The mark "${node.id}" is of kind "${node.kind}", which no module registered`,
        );
      if (!node.id) throw new Error(`A mark of kind "${node.kind}" names no id`);
      if (named.has(node.id)) throw new Error(`Two marks are named "${node.id}"`);
      named.add(node.id);
      size = kind.measure(node, { measure, width: node.width ?? room });
      if (!(Number.isFinite(size?.w) && Number.isFinite(size?.h) && size.w >= 0 && size.h >= 0))
        throw new Error(`The mark "${node.id}" measured to ${JSON.stringify(size)}`);
    }
    sizes.set(node, size);
    return size;
  };
  walk(root, available);
  return sizes;
}

/* The top of the root box within the frame's margins. */
export function rootTop(root, frame, size) {
  const y = root.y ?? "top";
  if (!ROOT_Y.has(y))
    throw new Error(`The scene's root stands at "${y}", not top, centre or bottom`);
  if (y === "top") return frame.margins.top;
  if (y === "centre") return frame.centre - size.h / 2;
  return frame.h - frame.margins.bottom - size.h;
}

/* The union box of two placed boxes. */
const span = (a, b) => ({
  x: Math.min(a.x, b.x),
  y: Math.min(a.y, b.y),
  w: Math.max(a.x + a.w, b.x + b.w) - Math.min(a.x, b.x),
  h: Math.max(a.y + a.h, b.y + b.h) - Math.min(a.y, b.y),
});

export function place(
  root,
  { frame = frameOf(), measure = canvasMeasure, placer = "yoga", links = [] } = {},
) {
  const drawFrame = frameOf(frame);
  const sizes = sizesOf(root, { frame: drawFrame, measure });
  const run = placers[placer];
  if (!run)
    throw new Error(
      `No placer is named "${placer}"; the library holds ${Object.keys(placers).join(", ")}`,
    );
  const boxes = run(root, { frame: drawFrame, sizes });
  const groups = new Set();
  const nameGroups = (node) => {
    if (!isGroup(node)) return;
    if (node.id !== undefined) groups.add(node.id);
    childrenOf(node).forEach(nameGroups);
  };
  nameGroups(root);
  for (const link of links) {
    for (const end of [link.from, link.to]) {
      if (groups.has(end))
        throw new Error(`The link "${link.id}" joins the group "${end}", which has no box`);
      if (!Object.hasOwn(boxes, end))
        throw new Error(`The link "${link.id}" joins the unknown mark "${end}"`);
    }
    if (Object.hasOwn(boxes, link.id))
      throw new Error(
        `The link "${link.id}" names an id that a mark or an earlier link already holds`,
      );
    boxes[link.id] = span(boxes[link.from], boxes[link.to]);
  }
  const { margins, w, h } = drawFrame,
    e = MARGIN_SLACK;
  for (const [id, box] of Object.entries(boxes)) {
    if (
      box.x < margins.left - e ||
      box.y < margins.top - e ||
      box.x + box.w > w - margins.right + e ||
      box.y + box.h > h - margins.bottom + e
    )
      throw new Error(
        `The mark "${id}" stands outside the frame's margins: ${JSON.stringify(Object.fromEntries(Object.entries(box).map(([k, v]) => [k, Math.round(v * 100) / 100])))}`,
      );
  }
  return boxes;
}
