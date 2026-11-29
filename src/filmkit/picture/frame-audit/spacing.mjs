/* The space around a label at rest (design decisions 2, 4 and 8 of read-the-space-around-a-label): the frame audit
 * reads, in the frames it draws, each relation whose floor the film declares (`[picture.spacing]`, passed as the file
 * FILMKIT_SPACING names), and keeps each pair under its floor with its runs at rest of a second or more. */
import { readFileSync } from "node:fs";

import { railsOf } from "../detail-audit/rails.mjs";
import { sampledRuns } from "../rules/runs.mjs";
import { spanOf } from "./marks.mjs";
import { segmentToBox } from "./typography/measures.mjs";

/** The four relations and the measure each floor is declared in: em of the smaller face for `row` and `stack`, em
 * of the name's own face for `mark`, and for `column` a ratio to the line clear of the wrapped label. */
export const SPACING = Object.freeze(["row", "stack", "column", "mark"]);

/** The floors a film declares, read from the file that `FILMKIT_SPACING` names: each a positive number, each optional;
 * no file declares none. */
export function readSpacing(path = process.env.FILMKIT_SPACING) {
  if (!path) return {};
  const declared = JSON.parse(readFileSync(path, "utf8"));
  for (const [kind, floor] of Object.entries(declared))
    if (!SPACING.includes(kind) || !(typeof floor === "number" && floor > 0))
      throw RangeError(`${kind} is not a spacing floor of ${SPACING.join(", ")}: ${floor}`);
  return declared;
}

/** The reading, as the geometry check judged a row before it and the reviews behind it measure the space.
 *
 * A name is a scene's label whose whole holds a letter, at LEGIBLE:1 or more; each painted run of it is read, in em of
 * its face on the screen (`shown`, or its `size`). Two runs, or a run and a mark, belong together when they share a
 * registered whole or a group their paints declare (window.__paintGroup); every other two are a pair. A pair is judged
 * while both stand at rest: each edge moving under REST px/s since the frame before, a mark lit at ink INK or more. It
 * is kept with each run of a second or more at rest under its floor (rules/runs.mjs) and its tightest frame. A name's
 * run follows its whole; a mark's follows the earlier mark it matched at rest, whose key it carries, so a mark that
 * moves slower than REST keeps one run as its box to the pixel changes.
 *
 * `row`: a run's nearest name to its right on its row (box middles within LEVEL em, faces within FACE, at least JOIN
 * em apart, the first ending in no joining mark, no lit mark or text that is no name between), by the gap across.
 * `stack`: its nearest name below, off its row, overlapping it across, the left, right and centre edges of their two
 * labels, each the span of its whole's runs in the frame, each more than ALIGN px apart, nothing lit between, by the
 * clear down. `column`: the same pair where the labels share an edge within ALIGN px and one of the two is painted on
 * two or more lines, by the clear down over that label's line
 * clear, the least clear between its consecutive lines that stand within LINE_REACH line heights. `mark`: each lit
 * stroke or fill of the run's scene, by the distance from its path (a fill's outline, closed) to the run's box less
 * half its width, a path that enters the box measuring below zero; a mark whose fill or closed path holds the run's
 * centre is its container. Boxes that meet are the overlap rule's, a mark the frame's collisions name crossing the
 * run is the collision rules', and two names of a list that `railsOf` reports as a rail are the rail rule's.
 *
 * `frame(f, collisions)` reads one frame and the collisions the frame rule found in it; `finish()` returns the floors
 * read and each pair: its kind, scene, wholes (`texts`, top or left first), the mark's box for a mark, its tightest
 * px and em (for `column` the ratio and the line clear), when it first stood at rest and how many frames show it. */
export function labelSpacing(level, contrast, rules, step) {
  const JOIN = 0.5,
    LEVEL = 0.25,
    FACE = 0.05,
    LEGIBLE = 3,
    INK = 40,
    REST = 1.5,
    STAND = 1,
    ALIGN = 3,
    LINE_REACH = 1.6;
  const floors = Object.fromEntries(SPACING.filter((k) => rules[k]).map((k) => [k, rules[k]])),
    sampled = sampledRuns(step),
    pairs = new Map(),
    open = new Map();
  let before = [],
    beforeMarks = [],
    followed = new Map(),
    last = null;
  const face = (v) => v.shown ?? v.size;
  const whole = (v) => v.whole ?? v.text;
  const together = (a, b) => whole(a) === whole(b) || (a.group != null && a.group === b.group);
  const middle = (b) => (b[1] + b[3]) / 2;
  const continues = (v) => /\p{L}.*[、，,;；]\s*$/u.test(v.text);
  const meets = (a, b) => a[0] < b[2] && b[0] < a[2] && a[1] < b[3] && b[1] < a[3];
  const boxOf = (g) => g.box ?? spanOf(g.subs.flat());
  const pathsOf = (g) =>
    g.subs.map((sub) => (g.kind === "fill" && sub.length > 2 ? [...sub, sub[0]] : sub));
  const closed = (sub) =>
    sub.length > 2 && Math.hypot(sub[0][0] - sub.at(-1)[0], sub[0][1] - sub.at(-1)[1]) <= 2;
  const inside = (sub, [x, y]) => {
    let hit = false;
    for (let i = 0, j = sub.length - 1; i < sub.length; j = i++) {
      const [xi, yi] = sub[i],
        [xj, yj] = sub[j];
      if (yi > y !== yj > y && x < ((xj - xi) * (y - yi)) / (yj - yi) + xi) hit = !hit;
    }
    return hit;
  };
  // The distance from a mark's path to a box: 0 where the path enters it.
  const distance = (g, box) =>
    Math.min(
      ...pathsOf(g).flatMap((path) =>
        path.length === 1
          ? [segmentToBox(path[0], path[0], box)]
          : path.slice(1).map((p, k) => segmentToBox(path[k], p, box)),
      ),
    );
  // Whether a lit mark, or a lit text that is no name, stands in the zone between two names.
  const marked = (zone, lit, textMarks) =>
    textMarks.some((v) => meets(v.bounds, zone)) ||
    lit.some((g) =>
      g.kind === "fill"
        ? meets(g.box, zone)
        : pathsOf(g).some((path) =>
            path.some((p, k) => k > 0 && segmentToBox(path[k - 1], p, zone) === 0),
          ),
    );
  // Whether the frame's collisions name a name and a mark: the name by its box, a fill by its box, a stroke by the
  // segment the rule found crossing.
  const collided = (collisions, n, g) =>
    collisions.some(
      (c) =>
        c.bounds === n.bounds &&
        (g.kind === "fill"
          ? c.graphic === g.box
          : g.subs.some((sub) =>
              sub.some(
                (p, k) => k > 0 && [...sub[k - 1], ...p].every((x, i) => x === c.graphic[i]),
              ),
            )),
    );
  // The least clear between consecutive lines of a label painted on two or more lines, or null.
  const lineClear = (x, names) => {
    if (whole(x) === x.text) return null;
    const lines = names
      .filter((v) => v.scene === x.scene && whole(v) === whole(x) && whole(v) !== v.text)
      .sort((u, v) => u.bounds[1] - v.bounds[1]);
    const clears = lines
      .slice(1)
      .map((v, k) => [v.bounds[1] - lines[k].bounds[3], lines[k].bounds[3] - lines[k].bounds[1]])
      .filter(([c, height]) => c >= 0 && c <= LINE_REACH * height)
      .map(([c]) => c);
    return clears.length ? Math.min(...clears) : null;
  };
  // A frame's measure of a pair, keeping the tightest when one pair is measured twice in a frame.
  const measure = (seen, key, entry) => {
    const held = seen.get(key);
    if (!held || entry.tight < held.tight) seen.set(key, entry);
  };
  function judge(seen, t) {
    for (const [key, entry] of seen) {
      let run = open.get(key);
      if (sampled.follows(run, t)) sampled.extend(run, t);
      else {
        if (run) close(key);
        run = { ...sampled.open(t), start: last, entry };
        open.set(key, run);
      }
      if (entry.tight < run.entry.tight) run.entry = entry;
    }
    for (const key of [...open.keys()]) if (!seen.has(key)) close(key);
  }
  function close(key) {
    const run = open.get(key);
    open.delete(key);
    if (!sampled.lasts(run, STAND)) return;
    const found = pairs.get(key);
    if (!found) pairs.set(key, { ...run.entry, start: run.start, frames: run.samples + 1 });
    else {
      found.frames += run.samples + 1;
      if (run.entry.tight < found.tight) Object.assign(found, run.entry, { start: found.start });
    }
  }
  const round = (v, n) => Math.round(v * 10 ** n) / 10 ** n;
  return {
    frame(f, collisions = []) {
      if (!Object.keys(floors).length) return;
      const t = f.t,
        reach = last === null ? -1 : REST * (t - last) + 0.01,
        near = (box, u) => u.every((x, k) => Math.abs(x - box[k]) <= reach);
      const still = (v) =>
        before.some((u) => u.scene === v.scene && u.text === v.text && near(v.bounds, u.bounds));
      const labels = f.layout.texts.filter((v) => v.scene && v.role === "label"),
        named = (v) => /\p{L}/u.test(whole(v)),
        names = labels.filter((v) => named(v) && contrast(v.color, v.alpha) >= LEGIBLE),
        textMarks = labels.filter((v) => !named(v) && level(v.color, v.alpha) >= INK),
        lit = f.graphics.filter((g) => level(g.color, g.alpha) >= INK),
        marks = lit.filter((g) => g.scene),
        stillMark = (g) =>
          beforeMarks.some(
            (u) => u.scene === g.scene && u.kind === g.kind && near(boxOf(g), boxOf(u)),
          ),
        rails = new Set(railsOf(f.layout.texts).map((r) => `${r.scene}\u0000${r.set}`)),
        railed = (a, b) => a.set && a.set === b.set && rails.has(`${a.scene}\u0000${a.set}`),
        extents = new Map(),
        seen = new Map(),
        keys = new Map();
      // The key a mark's pairs carry: that of the mark of the frame before it matched at rest, else its box to the
      // pixel in the first frame it is measured.
      const keyOf = (g) => {
        if (!keys.has(g)) {
          const earlier = [...followed].find(
            ([u]) => u.scene === g.scene && u.kind === g.kind && near(boxOf(g), boxOf(u)),
          );
          keys.set(g, earlier?.[1] ?? boxOf(g).map(Math.round).join(","));
        }
        return keys.get(g);
      };
      // Each label's extent in the frame, the span of its whole's runs, whose edges a stacked pair shares or not.
      for (const v of names) {
        const key = `${v.scene}\u0000${whole(v)}`,
          [x0, y0, x1, y1] = extents.get(key) ?? v.bounds;
        extents.set(key, [
          Math.min(x0, v.bounds[0]),
          Math.min(y0, v.bounds[1]),
          Math.max(x1, v.bounds[2]),
          Math.max(y1, v.bounds[3]),
        ]);
      }
      const extent = (v) => extents.get(`${v.scene}\u0000${whole(v)}`);
      for (const a of names) {
        const em = (b) => Math.min(face(a), face(b));
        const onRow = (b) => Math.abs(middle(b.bounds) - middle(a.bounds)) <= LEVEL * em(b);
        if (floors.row) {
          const gapTo = (v) => v.bounds[0] - a.bounds[2];
          const b = names
            .filter((v) => v !== a && v.scene === a.scene && gapTo(v) >= 0 && onRow(v))
            .sort((u, v) => gapTo(u) - gapTo(v))[0];
          const gap = b && gapTo(b);
          if (
            b &&
            !together(a, b) &&
            !continues(a) &&
            !railed(a, b) &&
            Math.abs(face(a) - face(b)) <= FACE * em(b) &&
            gap >= JOIN * em(b) &&
            gap < floors.row * em(b) &&
            still(a) &&
            still(b)
          ) {
            const zone = [
              a.bounds[2],
              Math.max(a.bounds[1], b.bounds[1]),
              b.bounds[0],
              Math.min(a.bounds[3], b.bounds[3]),
            ];
            if (!marked(zone, lit, textMarks))
              measure(seen, ["row", a.scene, whole(a), whole(b)].join("\u0000"), {
                kind: "row",
                scene: a.scene,
                texts: [whole(a), whole(b)],
                px: gap,
                em: gap / em(b),
                tight: gap / em(b),
              });
          }
        }
        if (!floors.stack && !floors.column) continue;
        let below = null;
        for (const b of names) {
          if (b.scene !== a.scene || together(a, b) || onRow(b)) continue;
          const across = Math.min(a.bounds[2], b.bounds[2]) - Math.max(a.bounds[0], b.bounds[0]),
            clear = b.bounds[1] - a.bounds[3];
          if (
            middle(b.bounds) > middle(a.bounds) &&
            across > 0 &&
            clear >= 0 &&
            !(below?.clear <= clear)
          )
            below = { b, clear };
        }
        if (!below || railed(a, below.b) || !still(a) || !still(below.b)) continue;
        const { b, clear } = below,
          [p, q] = [extent(a), extent(b)],
          shared =
            Math.abs(p[0] - q[0]) <= ALIGN ||
            Math.abs(p[2] - q[2]) <= ALIGN ||
            Math.abs(p[0] + p[2] - q[0] - q[2]) / 2 <= ALIGN;
        const zone = [
          Math.max(a.bounds[0], b.bounds[0]),
          a.bounds[3],
          Math.min(a.bounds[2], b.bounds[2]),
          b.bounds[1],
        ];
        if (marked(zone, lit, textMarks)) continue;
        const key = (kind) => [kind, a.scene, whole(a), whole(b)].join("\u0000"),
          texts = [whole(a), whole(b)];
        if (!shared && floors.stack && clear < floors.stack * em(b))
          measure(seen, key("stack"), {
            kind: "stack",
            scene: a.scene,
            texts,
            px: clear,
            em: clear / em(b),
            tight: clear / em(b),
          });
        const clears = [lineClear(a, names), lineClear(b, names)].filter((v) => v !== null);
        if (shared && floors.column && clears.length) {
          const within = Math.min(...clears),
            ratio = clear / within;
          if (ratio < floors.column)
            measure(seen, key("column"), {
              kind: "column",
              scene: a.scene,
              texts,
              px: clear,
              line_clear: within,
              ratio,
              tight: ratio,
            });
        }
      }
      if (floors.mark)
        for (const n of names.filter(still)) {
          const box = n.bounds,
            centre = [(box[0] + box[2]) / 2, (box[1] + box[3]) / 2];
          for (const g of marks) {
            if (g.scene !== n.scene || (n.group != null && n.group === g.group)) continue;
            if (
              g.subs.some(
                (sub) =>
                  (g.kind === "fill" || closed(sub)) && sub.length > 2 && inside(sub, centre),
              )
            )
              continue;
            const clear = distance(g, box) - (g.width ?? 0) / 2;
            if (!(clear < floors.mark * face(n)) || !stillMark(g) || collided(collisions, n, g))
              continue;
            const markBox = boxOf(g).map(Math.round);
            measure(seen, ["mark", n.scene, whole(n), keyOf(g)].join("\u0000"), {
              kind: "mark",
              scene: n.scene,
              texts: [whole(n)],
              box: markBox,
              px: clear,
              em: clear / face(n),
              tight: clear / face(n),
            });
          }
        }
      judge(seen, t);
      before = f.layout.texts;
      beforeMarks = marks;
      followed = keys;
      last = t;
    },
    finish() {
      for (const key of [...open.keys()]) close(key);
      return {
        floors,
        pairs: [...pairs.values()].map((v) => ({
          kind: v.kind,
          scene: v.scene,
          texts: v.texts,
          ...(v.box ? { box: v.box } : {}),
          px: round(v.px, 1),
          ...(v.kind === "column"
            ? { line_clear: round(v.line_clear, 1), ratio: round(v.ratio, 2) }
            : { em: round(v.em, 2) }),
          start: round(v.start, 2),
          frames: v.frames,
        })),
      };
    },
  };
}
