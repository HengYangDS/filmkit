/* The sample film's four scenes: a film's sources, the build's steps, the rest of the steps, and the
 * check of the films. */
import { word } from "filmkit/timeline.js";
import { cue, card, line, outline, shown, tag, text } from "./drawing.js";
import { LABEL, NOTE, P } from "./palette.js";

/* The middle source stands with the scene and the two beside it arrive together on a word of the film's first
 * sentence, so the row opens from its centre and stays centred, and the picture moves under that sentence: three
 * cards that stood from the scene's start left it still for the whole of it. Each card is tagged with its kind of
 * file; the three light as one when the narration names them, and each is named, then explained, as its words are
 * said. */
const SOURCES = [
  [
    word("sources.script"),
    "script",
    word("sources.script-note"),
    "what-is-said",
    ".json",
  ],
  [
    word("sources.reference"),
    "reference",
    word("sources.reference-note"),
    "voice",
    ".wav",
  ],
  [
    word("sources.composition"),
    "composition",
    word("sources.composition-note"),
    "every-frame",
    ".js",
  ],
];

function sourcesScene(s, t, alpha) {
  text(word("sources.title"), 960, 382, {
    size: NOTE,
    color: P.muted,
    alpha,
  });
  const lit = alpha * shown(t, cue(s, "sources"));
  SOURCES.forEach(([name, nameId, note, noteId, kind], i) => {
    const x = 350 + i * 440;
    const here = alpha * (i === 1 ? 1 : shown(t, cue(s, "film")));
    card(x, 472, 340, 170, here);
    outline(x, 472, 340, 170, lit, P.accent);
    const named = shown(t, cue(s, nameId));
    tag(kind, x, 472, here * (1 - named));
    text(name, x + 170, 547, { size: LABEL, alpha: alpha * named });
    text(note, x + 170, 602, {
      size: NOTE,
      color: P.muted,
      alpha: alpha * shown(t, cue(s, noteId)),
    });
  });
}

const STAGES = [
  [word("stages.narration"), "narration"],
  [word("stages.soundtrack"), "soundtrack"],
  [word("stages.captions"), "captions"],
  [word("stages.picture"), "picture"],
  [word("stages.films"), "films"],
];

/* The build's five stages stand in a row from its first scene, each tagged with its step; the stages before `from` are
 * named already, those up to `to` are named as the narration names them, and the rest are named in the next scene. The
 * first scene shows what keeps a rebuild's voice the same, the second that the build stays offline. */
function buildScene(s, t, alpha, from, to) {
  text(word("build.title"), 960, 382, { size: NOTE, color: P.muted, alpha });
  STAGES.forEach(([name, id], i) => {
    const x = 206 + i * 312;
    card(x, 492, 260, 140, alpha);
    const named = i < from ? 1 : i < to ? shown(t, cue(s, id)) : 0;
    tag(`${word("build.step")} ${i + 1}`, x, 492, alpha * (1 - named));
    text(name, x + 130, 576, { size: LABEL, alpha: alpha * named });
  });
  if (from === 0) {
    const seed = alpha * shown(t, cue(s, "fixed-seed"));
    text(word("build.seed"), 336, 682, { size: NOTE, color: P.muted, alpha: seed });
    const same = alpha * shown(t, cue(s, "same-voice"));
    text(word("build.voice"), 336, 732, { size: NOTE, color: P.done, alpha: same });
    return;
  }
  const offline = alpha * shown(t, cue(s, "offline"));
  // The dashed frame and the name that stands on it are painted as one group: the name captions the frame.
  window.__paintGroup = "offline";
  line(
    [
      [176, 452],
      [1744, 452],
      [1744, 672],
      [176, 672],
      [176, 452],
    ],
    offline,
    { color: P.accent, width: 2, dash: [14, 10] },
  );
  text(word("build.offline"), 960, 437, { size: NOTE, color: P.accent, alpha: offline });
  window.__paintGroup = null;
  const kept = alpha * shown(t, cue(s, "build-folder"));
  text(word("build.kept"), 960, 732, {
    size: NOTE,
    color: P.muted,
    alpha: kept,
  });
}

/* What the check covers, as the narration lists it. */
const CHECKED = [
  [word("check.recordings"), "recordings"],
  [word("stages.soundtrack"), "soundtrack"],
  [word("stages.captions"), "captions"],
  [word("stages.picture"), "picture"],
  [word("check.packages"), "packages"],
];
/* Each check stands from x 870 to 898, and its item starts one gap after it, so the items share one left edge. */
const CHECK_LEFT = 870;
const CHECK_RIGHT = 898;
const ITEM_LEFT = CHECK_RIGHT + 26;

/* Each film beside its sources, and between them what the check covers; each item is marked as it is said to match,
 * and the check completes when everything does. */
function checkScene(s, t, alpha) {
  text(word("check.title"), 960, 382, { size: NOTE, color: P.muted, alpha });
  const complete = alpha * shown(t, cue(s, "everything"));
  for (const [x, kind, name, id] of [
    [330, ".mp4", word("stages.films"), "film"],
    [1290, ".json .wav .js", word("check.sources"), "sources"],
  ]) {
    card(x, 477, 300, 170, alpha);
    outline(x, 477, 300, 170, complete, P.done);
    const named = shown(t, cue(s, id));
    tag(kind, x, 477, alpha * (1 - named));
    text(name, x + 150, 575, { size: LABEL, alpha: alpha * named });
  }
  const matched = alpha * shown(t, cue(s, "match"));
  CHECKED.forEach(([name, id], i) => {
    const y = 492 + i * 45;
    text(name, ITEM_LEFT, y, {
      size: NOTE,
      align: "left",
      alpha: alpha * shown(t, cue(s, id)),
    });
    line(
      [
        [CHECK_LEFT, y - 12],
        [CHECK_LEFT + 10, y - 2],
        [CHECK_RIGHT, y - 22],
      ],
      matched,
      { color: P.done, width: 4 },
    );
  });
  text(word("check.complete"), 960, 752, {
    size: LABEL,
    color: P.done,
    alpha: alpha * shown(t, cue(s, "complete")),
  });
}

export const scenes = {
  "01": sourcesScene,
  "02": (s, t, alpha) => buildScene(s, t, alpha, 0, 3),
  "03": (s, t, alpha) => buildScene(s, t, alpha, 3, 5),
  "04": checkScene,
};
