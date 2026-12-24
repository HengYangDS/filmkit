/* The Yoga placer: the scene's tree as nested Yoga flex nodes, each node sized by the layout's own measure, so Yoga
 * only places them: a row lays its children left to right with its gap and cross-axis alignment, a column top to
 * bottom. Yoga's WASM is compiled and instantiated synchronously from the bytes its package embeds, since the
 * composed script cannot await a module load. */

import loadYogaImpl from "yoga-layout/dist/binaries/yoga-wasm-base64-esm.js";
import wrapAssembly from "yoga-layout/dist/src/wrapAssembly.js";

import { childrenOf, isGroup, rootTop } from "./place.js";

const ALIGN = { start: "ALIGN_FLEX_START", center: "ALIGN_CENTER", end: "ALIGN_FLEX_END" };
const WASM = /data:application\/octet-stream;base64,([A-Za-z0-9+/=]+)/;
const DIGITS = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";

/* Base64 to bytes without atob, which a composition's context does not hold. */
function bytesOf(text) {
  const table = new Uint8Array(128);
  for (let i = 0; i < DIGITS.length; i++) table[DIGITS.charCodeAt(i)] = i;
  const clean = text.replace(/=+$/, "");
  const out = new Uint8Array((clean.length * 3) >> 2);
  let bits = 0,
    acc = 0,
    at = 0;
  for (let i = 0; i < clean.length; i++) {
    acc = (acc << 6) | table[clean.charCodeAt(i)];
    bits += 6;
    if (bits >= 8) {
      bits -= 8;
      out[at++] = (acc >> bits) & 255;
    }
  }
  return out;
}

let yoga = null;
function engine() {
  if (yoga) return yoga;
  const found = WASM.exec(loadYogaImpl.toString());
  if (!found) throw new Error("The yoga-layout module holds no embedded WASM bytes");
  const bytes = bytesOf(found[1]);
  const config = {
    wasmBinary: bytes,
    instantiateWasm(imports, success) {
      const module = new WebAssembly.Module(bytes);
      const instance = new WebAssembly.Instance(module, imports);
      success(instance, module);
      return instance.exports;
    },
  };
  loadYogaImpl(config);
  yoga = wrapAssembly(config);
  return yoga;
}

function build(Yoga, node, sizes, config) {
  const size = sizes.get(node);
  const y = Yoga.Node.create(config);
  y.setWidth(size.w);
  y.setHeight(size.h);
  if (isGroup(node)) {
    y.setFlexDirection(node.row ? Yoga.FLEX_DIRECTION_ROW : Yoga.FLEX_DIRECTION_COLUMN);
    y.setAlignItems(Yoga[ALIGN[node.align ?? "center"]]);
    const gap = node.gap ?? 0;
    if (gap) y.setGap(node.row ? Yoga.GUTTER_COLUMN : Yoga.GUTTER_ROW, gap);
    childrenOf(node).forEach((child, index) =>
      y.insertChild(build(Yoga, child, sizes, config), index),
    );
  }
  return y;
}

function collect(node, placed, x, y, sizes, boxes) {
  const px = x + placed.getComputedLeft(),
    py = y + placed.getComputedTop();
  if (isGroup(node)) {
    const kids = childrenOf(node);
    for (let i = 0; i < kids.length; i++)
      collect(kids[i], placed.getChild(i), px, py, sizes, boxes);
  } else {
    const size = sizes.get(node);
    boxes[node.id] = { x: px, y: py, w: size.w, h: size.h };
  }
}

export function yogaPlace(root, { frame, sizes }) {
  const Yoga = engine();
  const config = Yoga.Config.create();
  config.setPointScaleFactor(0);
  const size = sizes.get(root);
  const content = build(Yoga, root, sizes, config);
  content.setPositionType(Yoga.POSITION_TYPE_ABSOLUTE);
  content.setPosition(Yoga.EDGE_LEFT, frame.axis - size.w / 2);
  content.setPosition(Yoga.EDGE_TOP, rootTop(root, frame, size));
  const wrapper = Yoga.Node.create(config);
  wrapper.setWidth(frame.w);
  wrapper.setHeight(frame.h);
  wrapper.insertChild(content, 0);
  wrapper.calculateLayout(frame.w, frame.h, Yoga.DIRECTION_LTR);
  const boxes = {};
  collect(root, content, 0, 0, sizes, boxes);
  wrapper.freeRecursive();
  config.free();
  return boxes;
}
