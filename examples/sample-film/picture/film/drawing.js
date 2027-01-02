/* The sample film's own drawing helpers: a painted text that records its bounds for the checks, a
 * card with its outline, a straight line, and a name shown as the narration names it. */
import { ramp } from "filmkit/timing/easing.js";
import { P } from "filmkit/palette.js";
import { NOTE, TAG } from "./values.js";

const canvas = document.getElementById("picture");
export const ctx = canvas.getContext("2d", { alpha: false });
export const resolution = Number(document.getElementById("film").dataset.width) / 1920;

/* What the frame shows, published for the checks: one record per painted text, in paint order. */
let layout = { texts: [] };
let sceneId = null;

export function beginFrame(time) {
  layout = time === undefined ? { texts: [] } : { texts: [], time };
}

export function enterScene(id) {
  sceneId = id;
  window.__sceneId = id;
}

export function frameTexts() {
  return layout.texts;
}

/* Any text with a Chinese character is set in Noto Sans CJK SC, Latin-only text in IBM Plex Sans. */
const CHINESE = /[\u3000-\u303f\u3400-\u9fff\uf900-\ufaff\uff00-\uffef]/u;
const family = (value, bold) =>
  CHINESE.test(value) ? (bold ? "SampleBold" : "Sample") : bold ? "SampleLatinBold" : "SampleLatin";

/* Paint one text and record its bounds, colour, opacity, role and scene. `align` starts the text at x, centres it on
 * x or ends it there. */
export function text(
  value,
  x,
  y,
  { size, bold = false, color = P.ink, alpha = 1, role = "label", align = "center" },
) {
  if (alpha <= 0) return;
  ctx.font = `${bold ? "700 " : ""}${size}px ${family(value, bold)}`;
  ctx.textAlign = align;
  ctx.textBaseline = "alphabetic";
  const metrics = ctx.measureText(value);
  const left = align === "left" ? x : align === "right" ? x - metrics.width : x - metrics.width / 2;
  ctx.globalAlpha = alpha;
  ctx.fillStyle = color;
  ctx.fillText(value, x, y);
  ctx.globalAlpha = 1;
  layout.texts.push({
    text: value,
    bounds: [
      left - 2,
      y - metrics.actualBoundingBoxAscent - 2,
      left + metrics.width + 2,
      y + metrics.actualBoundingBoxDescent + 2,
    ],
    color,
    alpha,
    role,
    scene: sceneId,
    placed: true,
    size,
  });
}

/* A card: a filled panel with an outline. */
export function card(x, y, width, height, alpha, outline = P.line) {
  if (alpha <= 0) return;
  ctx.globalAlpha = alpha;
  ctx.fillStyle = P.row;
  ctx.beginPath();
  ctx.roundRect(x, y, width, height, 12);
  ctx.fill();
  ctx.strokeStyle = outline;
  ctx.lineWidth = 4;
  ctx.beginPath();
  ctx.roundRect(x, y, width, height, 12);
  ctx.stroke();
  ctx.globalAlpha = 1;
}

/* A straight line, dashed when `dash` is given. */
export function line(points, alpha, { color = P.line, width = 3, dash = [] } = {}) {
  if (alpha <= 0) return;
  ctx.globalAlpha = alpha;
  ctx.strokeStyle = color;
  ctx.lineWidth = width;
  ctx.setLineDash(dash);
  ctx.beginPath();
  ctx.moveTo(...points[0]);
  for (const point of points.slice(1)) ctx.lineTo(...point);
  ctx.stroke();
  ctx.setLineDash([]);
  ctx.globalAlpha = 1;
}

/* A card's outline alone, as the narration lights or marks it. */
export function outline(x, y, width, height, alpha, color) {
  if (alpha <= 0) return;
  ctx.globalAlpha = alpha;
  ctx.strokeStyle = color;
  ctx.lineWidth = 4;
  ctx.beginPath();
  ctx.roundRect(x, y, width, height, 12);
  ctx.stroke();
  ctx.globalAlpha = 1;
}

/* When a segment's voice says the words that its script marks as the anchor `id`: the start of the first of them.
 * Each anchor is read from the segment's own `anchors` (filmkit.narration.anchors); an id the script does not mark
 * there is refused. */
export function cue(s, id) {
  const anchor = s.anchors?.[id];
  if (!anchor) throw Error(`Segment ${s.id} marks no anchor ${id}`);
  return anchor.start;
}

/* Something named appears as the narration names it. */
export const shown = (t, at) => ramp(t, at, 0.35);

export function tag(value, x, y, alpha) {
  text(value, x + TAG.dx, y + TAG.dy, { size: NOTE, color: P.muted, alpha, align: "left" });
}
