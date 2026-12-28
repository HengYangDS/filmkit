/** What the picture tests share: the sample film's folder, a timeline staged from its scripts, a stage for the
 * renderer and scratch folders. */
import { after } from "node:test";
import { execFileSync } from "node:child_process";
import { existsSync, mkdirSync, readFileSync, renameSync, writeFileSync } from "node:fs";
import { cp, mkdir, mkdtemp, readFile, rm, writeFile } from "node:fs/promises";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

import { characterClass } from "../../src/filmkit/languages/scripts.mjs";
import { RECORD } from "../../src/filmkit/picture/stage-contract.mjs";

// The headless runtime reads the composed script below the folder it runs in, as the audits run below their film.
export const SAMPLE = fileURLToPath(new URL("../../examples/sample-film/", import.meta.url));
// The composed place below a film root: the output of the node compose-picture.
export const COMPOSITION = "build/runtime/work/composition/film.js";
const COMPOSER = fileURLToPath(new URL("../../src/filmkit/picture/compose.mjs", import.meta.url));
const LIBRARY = fileURLToPath(new URL("../../src/filmkit/picture/library/", import.meta.url));
process.chdir(SAMPLE);

/* The sample's composed script: its picture/film/ modules bundled with the engine's library. */
let composed;
export function sampleComposition() {
  composed ??= execFileSync(process.execPath, [COMPOSER, SAMPLE, LIBRARY], {
    encoding: "utf8",
    stdio: ["ignore", "pipe", "inherit"],
  });
  return composed;
}

// The sample's composed script at its place, as `compose-picture` writes it before the audits run.
const samplePlace = join(SAMPLE, COMPOSITION);
if (!existsSync(samplePlace) || readFileSync(samplePlace, "utf8") !== sampleComposition()) {
  mkdirSync(dirname(samplePlace), { recursive: true });
  const partial = `${samplePlace}.${process.pid}`;
  writeFileSync(partial, sampleComposition());
  renameSync(partial, samplePlace);
}

/* Put a composition at the composed place below a film root. */
export async function putComposition(root, source) {
  const path = join(root, COMPOSITION);
  await mkdir(dirname(path), { recursive: true });
  await writeFile(path, source);
  return path;
}

// Each folder a test writes its inputs and outputs into is removed once the file's tests have run.
const folders = [];
after(() => Promise.all(folders.map((folder) => rm(folder, { recursive: true, force: true }))));
export async function scratchFolder() {
  const folder = await mkdtemp(join(tmpdir(), "filmkit-picture-"));
  folders.push(folder);
  return folder;
}

/* A program of the engine's Python, run with an edition's code and given `input`: what it prints. */
const PYTHON = ["run", "--frozen", "--offline", "--no-sync", "python", "-I", "-B", "-c"];
function engine(program, code, input = "") {
  return execFileSync("uv", [...PYTHON, program, code], {
    cwd: SAMPLE,
    input,
    encoding: "utf8",
    stdio: ["pipe", "pipe", "inherit"],
  });
}

/* The engine's own placing of the anchors a timeline of other words takes from them (filmkit.api.place_anchors): the
 * marks are read and resolved there alone. Each edition's placed timeline is kept for the file's tests. */
const PLACE =
  "import json, sys; from filmkit import api; " +
  "print(json.dumps(api.place_anchors(json.load(sys.stdin), sys.argv[1]), ensure_ascii=False))";
const placed = new Map();
async function withAnchors(timeline, code) {
  if (!placed.has(code)) placed.set(code, engine(PLACE, code, JSON.stringify(timeline)));
  return JSON.parse(placed.get(code));
}

/* An edition's script as the engine's readers read it, joined with the film's order (filmkit.script.read). */
const READ =
  "import json, sys; import filmkit.script as script; " +
  "print(json.dumps(script.read(sys.argv[1]), ensure_ascii=False))";

/* The picture's values for an edition as staging hands them to the page (filmkit.picture.rendering.picture_values). */
const PICTURE =
  "import json, sys; from filmkit.picture.rendering import picture_values; " +
  "from filmkit.production import Edition; " +
  "print(json.dumps(picture_values(Edition(sys.argv[1])), ensure_ascii=False))";

/* A Chinese text's words: each Han character, and each run of Latin letters and digits, joined inside by the marks
 * that join a word. */
const LETTERS = characterClass("latin") + characterClass("digits");
const CHINESE_TOKEN = new RegExp(
  `[${characterClass("han")}]|[${LETTERS}][${LETTERS}${characterClass("word-joiners")}]*`,
  "gu",
);

/* A timeline as staging builds it from a script: each word 0.2 s after the last, a chapter's first segment after a
 * longer pause, one caption over each segment's voice, the credits the film's declaration states, and each segment's
 * anchors on its words, as the engine places them, with the author, the frame rate and each segment's chapter values
 * that the engine derives for every timeline. */
export async function authoredTimeline(code) {
  const script = JSON.parse(engine(READ, code));
  const declaration = await readFile(join(SAMPLE, "content/film.toml"), "utf8");
  const credits = Number(declaration.match(/^credits_duration = (\d+)$/m)[1]);
  let cursor = 3;
  const segments = script.segments.map((segment, index) => {
    if (index) cursor += script.segments[index - 1].chapter === segment.chapter ? 1.8 : 3.6;
    const tokens =
      code === "zh" ? segment.text.match(CHINESE_TOKEN) : segment.text.split(/\s+/).filter(Boolean);
    const voiceStart = cursor;
    const words = tokens.map((text) => {
      const word = { text, start: cursor, end: cursor + 0.18 };
      cursor += 0.2;
      return word;
    });
    return { ...segment, voice_start: voiceStart, voice_end: cursor, words };
  });
  segments.forEach((segment, index) => {
    segment.start = index
      ? segment.voice_start - 0.6 * (segment.voice_start - segments[index - 1].voice_end)
      : 0;
  });
  const duration = cursor + 6;
  segments.forEach((segment, index) => {
    segment.end = segments[index + 1]?.start ?? duration - credits;
  });
  const captions = segments.map((segment) => ({
    start: segment.voice_start,
    end: segment.voice_end,
    text: segment.words
      .slice(0, 8)
      .map((v) => v.text)
      .join(code === "zh" ? "" : " "),
  }));
  const timeline = {
    ...script,
    segments,
    captions,
    duration,
    credits_duration: credits,
    edition: code,
    render_offset: 0,
    picture: JSON.parse(engine(PICTURE, code)),
  };
  return withAnchors(timeline, code);
}

// The sample film's faces as a stage record names them.
export const FACES = [
  { family: "Sample", path: "fonts/noto-sans-cjk-sc-subset-regular.otf" },
  { family: "SampleBold", path: "fonts/noto-sans-cjk-sc-subset-bold.otf" },
  { family: "SampleLatin", path: "fonts/ibm-plex-sans-regular.ttf" },
  { family: "SampleLatinBold", path: "fonts/ibm-plex-sans-bold.ttf" },
];

/* A stage as the engine writes it for the renderer, of the sample film's composition and an authored timeline: two
 * seconds at 1920x1080, with the record's faces and language. `record` changes the record, `script` the composition. */
export async function stage(code, { record = {}, script = null } = {}) {
  const folder = join(await scratchFolder(), "stage");
  await mkdir(join(folder, "fonts"), { recursive: true });
  await writeFile(join(folder, "film.js"), script ?? sampleComposition());
  // A stage holds the declared fonts and nothing beside them.
  for (const { path } of FACES) await cp(join(SAMPLE, "assets", path), join(folder, path));
  await writeFile(join(folder, "film.json"), JSON.stringify(await authoredTimeline(code)));
  const language = code === "en" ? "en" : "zh-CN";
  const whole = { duration: 2, fps: 30, width: 1920, height: 1080, edition: code, language };
  await writeFile(join(folder, RECORD), JSON.stringify({ ...whole, faces: FACES, ...record }));
  return folder;
}
