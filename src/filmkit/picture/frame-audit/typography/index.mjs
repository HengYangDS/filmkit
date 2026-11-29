/* The frame audit's text-layout measures: how the settled names and marks of each voiced frame line up, and how the
 * wrapped labels of every frame break their lines.
 *
 * layout.mjs reads a frame's settled text and marks into lines, names, containers, blocks and columns, and
 * measures.mjs finds its ragged rows and columns, crammed lines, names off their card's centre, uneven pitch and
 * touching marks; case.mjs finds the sets and rows of names that begin in both cases. Each measure's findings are joined over consecutive voiced frames into runs per scene and texts, and
 * a run of 1 s or more is kept with its start, its end, its texts and the offsets of its worst frame. Every measure
 * rests on exact anchors, sizes and baselines and on the widths the canvas stand-in measures, which are the film's own
 * when the audit is given its faces; a text's height keeps the estimate. breaks.mjs reads each frame's layout records
 * into wrapped labels and judges each one's lines once, when it first stands at rest. */
import { sampledRuns } from "../../rules/runs.mjs";
import { mixedCase } from "./case.mjs";
import { frameLayout } from "./layout.mjs";
import {
  crammedLines,
  offCardCentre,
  raggedColumns,
  raggedRows,
  touchingMarks,
  unevenPitch,
} from "./measures.mjs";

export {
  labelBreaks,
  leadWords,
  readWrapping,
  WRAPPING,
  wrapLayout,
  wrappedLabels,
} from "./breaks.mjs";

/* A run must last this long, so a passing build-up or a fade is not a defect. */
const RUN_SECONDS = 1;

/** The text-layout findings of one frame's paints, each with its measure, scene, texts, severity and offsets; touching
 * marks where `touching` holds, as for a film that declares no `mark` floor (frame-audit/spacing.mjs). */
export function frameFindings(paints, { touching = true } = {}) {
  const layout = frameLayout(paints);
  return [
    ...raggedRows(layout),
    ...raggedColumns(layout),
    ...crammedLines(layout),
    ...offCardCentre(layout),
    ...unevenPitch(layout),
    ...(touching ? touchingMarks(layout) : []),
    ...mixedCase(layout),
  ];
}

/** The measures the frame audit reports, in its order. */
export const TEXT_LAYOUT = [
  "ragged_rows",
  "ragged_columns",
  "crammed_lines",
  "off_card_centre",
  "uneven_pitch",
  "touching_marks",
  "mixed_case",
];

/** Joins each voiced frame's findings, sampled every `step` seconds, into runs. `frame(f)` reads the frame audit's
 * frame: its time, whether it is voiced and its paints; a frame without speech ends every run. `finish()` returns, for
 * each measure, its runs of 1 s or more, each with its scene, start, end, texts and the offsets of its worst frame. */
export function textLayout(step, { touching = true } = {}) {
  const open = new Map(),
    runs = Object.fromEntries(TEXT_LAYOUT.map((kind) => [kind, []])),
    sampled = sampledRuns(step);
  const close = (id) => {
    const run = open.get(id);
    open.delete(id);
    if (sampled.lasts(run, RUN_SECONDS)) runs[run.kind].push(run);
  };
  return {
    frame(f) {
      const seen = new Set();
      for (const v of f.speaking ? frameFindings(f.paints, { touching }) : []) {
        const id = [v.kind, v.scene, v.detail.edge ?? "", ...v.texts].join("\u0000"),
          run = open.get(id);
        if (seen.has(id)) {
          if (v.severity > run.severity)
            Object.assign(run, { severity: v.severity, detail: v.detail });
          continue;
        }
        seen.add(id);
        if (sampled.follows(run, f.t)) {
          sampled.extend(run, f.t);
          if (v.severity > run.severity)
            Object.assign(run, { severity: v.severity, detail: v.detail });
          continue;
        }
        if (run) close(id);
        open.set(id, sampled.open(f.t, v));
      }
      for (const id of [...open.keys()]) if (!seen.has(id)) close(id);
    },
    finish() {
      for (const id of [...open.keys()]) close(id);
      for (const list of Object.values(runs))
        list.sort((a, b) => a.start - b.start || a.texts.join().localeCompare(b.texts.join()));
      return runs;
    },
  };
}
