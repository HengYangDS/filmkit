/* The mark kinds a declared scene draws: the drawing library's own, and those a film registers with a measure and a
 * draw. A kind's measure states the mark's intrinsic box given the text measurer and the widest line it may take;
 * its draw paints the mark into the box the layout gave it, never at a coordinate of its own. */

import { LABEL, P } from "film/palette.js";
import {
  box as drawBox,
  dot as drawDot,
  labelSize,
  line,
  text,
  typeset,
} from "../drawing/strokes.js";

// A null prototype, so a name such as "toString" is not a kind.
export const kinds = Object.create(null);

export function defineKind(name, kind) {
  if (Object.hasOwn(kinds, name)) throw new Error(`The mark kind "${name}" is already registered`);
  if (typeof kind?.measure !== "function" || typeof kind?.draw !== "function")
    throw new Error(`The mark kind "${name}" must state a measure and a draw`);
  kinds[name] = kind;
}

/* The line box of a run of text: the face's labelled size over the leading every name is set with. */
export const LEADING = 1.3;
const boxOf = (measure, v, size, bold, role) => ({
  w: measure(v, size, bold, role),
  h: (role === "label" ? labelSize(size) : size) * LEADING,
});

const drawnText = (props, box, env, { role, color, size }) => {
  const v = typeset(props.text ?? "");
  const x = box.x + (props.align === "right" ? box.w : props.align === "center" ? box.w / 2 : 0);
  return text(v, x, box.y + box.h / 2, size, {
    color: props.color ?? color,
    alpha: (props.alpha ?? 1) * env.q,
    align: props.align ?? "left",
    bold: props.bold ?? false,
    role,
    tracking: props.tracking ?? 0,
    group: props.group ?? null,
    set: props.set ?? null,
    whole: v,
  });
};

/* A name: a label set on its own line. */
defineKind("name", {
  measure: (props, { measure, width }) => {
    const box = boxOf(
      measure,
      typeset(props.text ?? ""),
      props.size ?? LABEL,
      props.bold ?? false,
      "label",
    );
    if (box.w > width)
      throw new Error(
        `The name "${props.text}" is ${Math.round(box.w)} px wide, wider than ${width} px`,
      );
    return box;
  },
  draw: (props, box, env) =>
    drawnText(props, box, env, { role: "label", color: P.ink, size: props.size ?? LABEL }),
});

/* A note: a label set at the note's own size, muted unless it names its colour. */
defineKind("note", {
  measure: (props, { measure }) =>
    boxOf(measure, typeset(props.text ?? ""), props.size ?? LABEL, props.bold ?? false, "note"),
  draw: (props, box, env) =>
    drawnText(props, box, env, { role: "note", color: P.muted, size: props.size ?? LABEL }),
});

/* A rule: a straight line across the box. */
defineKind("rule", {
  measure: (props) => ({ w: props.w ?? 0, h: props.thickness ?? 2 }),
  draw: (props, box, env) => {
    const y = box.y + box.h / 2;
    line(box.x, y, box.x + box.w, y, {
      color: props.color ?? P.line,
      width: props.thickness ?? 2,
      alpha: (props.alpha ?? 1) * env.q,
    });
  },
});

/* A box or a frame: a rectangle, filled or stroked. */
defineKind("box", {
  measure: (props) => ({ w: props.w ?? 0, h: props.h ?? 0 }),
  draw: (props, box, env) =>
    drawBox(box.x, box.y, box.w, box.h, {
      fill: props.fill ?? null,
      stroke: props.stroke ?? null,
      width: props.width ?? 2,
      alpha: (props.alpha ?? 1) * env.q,
      radius: props.radius ?? 8,
      dash: props.dash ?? null,
    }),
});

/* A dot: a filled or hollow circle, its box its diameter. */
defineKind("dot", {
  measure: (props) => ({ w: 2 * (props.r ?? 6), h: 2 * (props.r ?? 6) }),
  draw: (props, box, env) =>
    drawDot(box.x + box.w / 2, box.y + box.h / 2, props.r ?? 6, {
      color: props.color ?? P.evidence,
      alpha: (props.alpha ?? 1) * env.q,
      hollow: props.hollow ?? false,
      width: props.width ?? 2,
    }),
});

/* A link: a line between two marks, which take no room in the layout; its box is the two marks' span. */
defineKind("link", {
  measure: () => ({ w: 0, h: 0 }),
  draw: (props, box, env) => {
    const [a, b] = linkEnds(props, env);
    line(a.x, a.y, b.x, b.y, {
      color: props.color ?? P.line,
      width: props.width ?? 2,
      alpha: (props.alpha ?? 1) * env.q,
      dash: props.dash ?? null,
    });
  },
});

/* The two ends of a link drawn between the centres of two placed marks. */
export function linkEnds(props, env) {
  const from = env.boxes[props.from],
    to = env.boxes[props.to];
  if (!from || !to)
    throw new Error(`The link "${props.id}" joins unknown marks ${props.from} and ${props.to}`);
  return [
    { x: from.x + from.w / 2, y: from.y + from.h / 2 },
    { x: to.x + to.w / 2, y: to.y + to.h / 2 },
  ];
}
