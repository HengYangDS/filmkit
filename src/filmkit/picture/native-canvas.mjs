/** Draw a staged picture on a native canvas and encode it: the engine's renderer (`filmkit.picture.renderer`).
 *
 * Its usage is `USAGE`, which it prints when it is invoked wrongly.
 *
 * The stage (`filmkit.picture.rendering.stage_picture`) holds stage.json (the frame, the duration, the language and
 * the faces), film.json (the picture's data, `window.FILM`), the composition film.js and the fonts. The composition
 * runs unchanged in a vm context, as the audits run it and on the same document (headless-composition.mjs), on a
 * canvas of `@napi-rs/canvas` whose text renderer is the one `--text-renderer` names. The faces are the ones the
 * stage's record names, each family with its file: this module reads no stylesheet, and a stage that holds a font
 * its record does not register is refused. No browser runs.
 *
 * Each frame's RGBA pixels go to one FFmpeg child, which converts them to BT.709 in limited range and encodes them
 * with the options `--encoder` gives, the pictures' encoding (`filmkit.picture.encoding`): a keyframe at every
 * `--group` frames and nowhere else. With `--spans` above 1 the film is drawn in that many contiguous spans of whole
 * groups, one process of this module and one encoder of SPAN_THREADS threads each, all at once, and the spans are
 * joined by stream copy, so the film holds the keyframes one process would write. A span that fails, by its draw or
 * by its encoder, ends the others. The spans' folder, `--work` or <output>.spans, holds nothing but what a render
 * writes there; a folder that holds anything else is refused, and the spans are removed before a run and after a join.
 *
 * The report states what ran, as each drawing process read it of itself: the frames given to the encoders, the
 * spans, the band's rows, the text renderer, the native library the canvas loaded (its path, its SHA-256 and the
 * package that holds it) and `digests_sha256`, the SHA-256 of the digests file: for every drawn frame in the film's
 * order, eight bytes big-endian, the CRC-32 of the rows outside the caption band (`--band <top>-<bottom>`, in the
 * picture's rows) and then of the rows inside it. A CRC-32 costs 1 ms a UHD frame in this thread where a SHA-256
 * costs 10 ms, which is more than drawing the frame. With `--output` and `--encoder` together the render encodes;
 * with neither it draws and digests only, starting no encoder and writing no picture, and the report states no PSNR.
 * An encoder runs with `-flags +psnr` and states each frame's luma PSNR in its `vstats_file`; the report states
 * `lowest_psnr_db` and the frame it belongs to, read in frame order across the spans.
 *
 * It ends as the engine's tools end (design decision 19 of build-a-film-by-its-verbs): with 1 for what it refuses,
 * a `StageError` of the stage's contract, and with 2 for a wrong invocation. A stage it refuses is a record that names
 * no faces or no language, a face that does not register, a font no face registers, a composition that throws as it
 * draws, named with its time and frame, and a spans' folder that holds what no render wrote; a span that ends with 1
 * refuses the render. Any other error is thrown on: the engine starts the module after `unfinished.mjs`
 * (`filmkit.child_processes.node_environment`), which ends it with 2, as an encoder that fails or takes fewer frames
 * than its span, a join that fails, spans that ran two canvases, a count of frames that differs, a report it cannot
 * write, and a span that ends otherwise or by a signal.
 *
 * The module handles no signal: the command that starts it gives it a session of its own and ends that process
 * group, the span processes and the encoders with it (`filmkit.picture.renderer.run_renderer`). */
import { spawn } from "node:child_process";
import { createHash } from "node:crypto";
import { once } from "node:events";
import {
  existsSync,
  mkdirSync,
  mkdtempSync,
  readdirSync,
  readFileSync,
  realpathSync,
  rmdirSync,
  rmSync,
  writeFileSync,
} from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { parseArgs } from "node:util";
import vm from "node:vm";
import { crc32 } from "node:zlib";
import { createCanvas, getTextRenderer, GlobalFonts, setTextRenderer } from "@napi-rs/canvas";
import { compositionScope, placerOf } from "./headless-composition.mjs";
import { RECORD, SCRIPT, StageError } from "./stage-contract.mjs";
import { drawRun, renderPlan } from "./native-plan.mjs";
import * as surface from "../surface.mjs";

// The encoder threads of each span of a film drawn in several: the count the whole-film measurements ran with.
export const SPAN_THREADS = 2;
const SELF = fileURLToPath(import.meta.url);
const USAGE =
  "Usage: node native-canvas.mjs render <stage> --fps <n> --group <frames> --band <top>-<bottom> --digests <file> --text-renderer <name> [--output <picture.mp4> --encoder <json>] [--spans <n>] [--plan <plan.json>] [--runs <json> --store <folder>] [--work <folder>] [--report <report.json>]";
// The pixels' conversion: full-range RGBA to BT.709 in limited range, 4:2:0, with the primaries and the transfer
// stated on each frame, since FFmpeg takes neither from an output option once a filter has made the frames.
const CONVERSION =
  "scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709";
// What a render writes in its spans' folder.
const SPAN_FILE = /^(span-\d+\.(mp4|vstats|digests|json)|spans\.txt|groups\.txt)$/;
// The PSNR FFmpeg states at the end of each line of a vstats file, in dB of the luma plane.
const PSNR_LINE = /PSNR=\s*(\S+)/;
// Node hands a child its input as a socket, whose size FFmpeg reads as its input's size, so every encoder prints
// this one line at its error level before its first frame and then reads every frame whole. From a shell's pipe
// the same input prints nothing (18 November 2026, FFmpeg 9.0.2, frames of 8.3 MB).
const INPUT_SIZE_LINE = /^Truncating packet of size \d+ to \d+$/;

/** An invocation that names no render: the usage's exit status. */
class UsageError extends Error {}

/** The contiguous frame ranges, first to last exclusive, of `spans` spans of whole groups over a film: as even as
 * the groups divide, the longer spans first, and no more spans than the film has groups. */
export function planSpans(frames, group, spans) {
  const groups = Math.ceil(frames / group),
    count = Math.max(1, Math.min(spans, groups)),
    plan = [];
  for (let index = 0, at = 0; index < count; index++) {
    const held = Math.floor(groups / count) + (index < groups % count ? 1 : 0);
    plan.push([at * group, Math.min((at + held) * group, frames)]);
    at += held;
  }
  return plan;
}

/** FFmpeg's arguments for the frames of one process: raw RGBA in, converted, and encoded by the options given,
 * with each frame's luma PSNR stated in the `vstats` file. */
export function encoderArguments({
  width,
  height,
  fps,
  encoder,
  threads,
  faststart,
  output,
  vstats,
}) {
  return [
    ...["-hide_banner", "-loglevel", "error", "-nostdin", "-y"],
    ...["-f", "rawvideo", "-pix_fmt", "rgba", "-s", `${width}x${height}`, "-r", String(fps)],
    ...["-i", "-", "-vf", CONVERSION],
    ...encoder,
    ...["-flags", "+psnr", "-vstats_file", vstats],
    ...(threads ? ["-threads", String(threads)] : []),
    ...(faststart ? ["-movflags", "+faststart"] : []),
    output,
  ];
}

/** The luma PSNR values FFmpeg's vstats file states, one per frame, in the order it wrote them. */
function statedPsnr(vstats) {
  return readFileSync(vstats, "utf8")
    .split("\n")
    .filter((line) => line.trim())
    .map((line) => {
      const found = PSNR_LINE.exec(line);
      if (!found) throw Error(`The encoder's vstats file states no PSNR in a line: ${line}`);
      return found[1] === "inf" ? Infinity : Number(found[1]);
    });
}

/** One frame's digests: the CRC-32 of the rows outside the caption band, then of the rows inside it. */
function digestFrame(pixels, width, band) {
  const row = width * 4,
    top = band[0] * row,
    bottom = band[1] * row;
  return [
    crc32(pixels.subarray(bottom), crc32(pixels.subarray(0, top))),
    crc32(pixels.subarray(top, bottom)),
  ];
}

/** The native library this process loaded for the canvas: its path, its SHA-256, and the package that holds it by
 * the manifest beside it, which is none where the loader was pointed at a bare file. */
export function loadedLibrary() {
  const loaded = process.report.getReport().sharedObjects.filter((path) => path.endsWith(".node"));
  if (loaded.length !== 1)
    throw Error(`This process loaded ${loaded.length} native libraries, not the canvas's one`);
  let manifest = {};
  try {
    manifest = JSON.parse(readFileSync(join(dirname(loaded[0]), "package.json"), "utf8"));
  } catch {
    // A library that stands beside no manifest belongs to no package.
  }
  return {
    path: loaded[0],
    sha256: createHash("sha256").update(readFileSync(loaded[0])).digest("hex"),
    package: manifest.name ?? null,
    version: manifest.version ?? null,
  };
}

/** Open a stage's picture: its record, its canvas, the composition's `window` and its `renderFrame`. The canvas is
 * `width` wide, the record's own width unless another is given, and as tall as the record's ratio makes it; the
 * composition scales its picture by that width, as it does in a browser. The mass audit opens a stage at 1920
 * (mass-audit.mjs). */
export function openPicture(stage, textRenderer, width = null) {
  const record = JSON.parse(readFileSync(join(stage, RECORD), "utf8"));
  if (!Array.isArray(record.faces) || typeof record.language !== "string")
    throw new StageError(
      `The record of ${stage} names no faces or no language; stage the picture again`,
    );
  for (const { family, path } of record.faces) {
    if (!GlobalFonts.registerFromPath(resolve(stage, path), family))
      throw new StageError(`The face ${family} did not register from ${path} in ${stage}`);
  }
  // A font the stage holds and no face registers would be left out of the picture without a word.
  const fonts = join(stage, "fonts");
  const held = existsSync(fonts) ? readdirSync(fonts).map((name) => `fonts/${name}`) : [];
  const unregistered = held.filter((path) => !record.faces.some((face) => face.path === path));
  if (unregistered.length)
    throw new StageError(
      `The stage ${stage} holds ${unregistered.join(", ")}, which no face registers`,
    );
  // The text renderer is set once, before any canvas exists.
  setTextRenderer(textRenderer);
  const wide = width ?? record.width;
  const canvas = createCanvas(wide, Math.round((wide * record.height) / record.width));
  const context = canvas.getContext("2d", { alpha: false });
  // The language is the staged document's; the canvas's default follows the host's.
  context.lang = record.language;
  const placer = placerOf();
  const window = {
    FILM: JSON.parse(readFileSync(join(stage, "film.json"), "utf8")),
    ...(placer ? { __placer: placer } : {}),
  };
  const composition = join(stage, "film.js");
  vm.runInContext(readFileSync(composition, "utf8"), compositionScope(window, context, wide), {
    filename: SCRIPT,
  });
  return { record, canvas, window, renderFrame: (seconds) => window.renderFrame(seconds) };
}

/** A child's end: its exit status, the signal that ended it, or why it could not start. */
function ended(child, onEnd = () => {}) {
  return new Promise((done) => {
    const end = (status) => {
      onEnd(status);
      done(status);
    };
    child.once("error", (error) => end(error.message));
    child.once("close", (code, signal) => end(code ?? signal));
  });
}

/** Pass an encoder's error lines on, but for the one line about its input's size. */
function passErrors(stream) {
  let pending = "",
    dropped = false;
  const pass = (line) => {
    if (!dropped && INPUT_SIZE_LINE.test(line)) dropped = true;
    else surface.log("renderer.encoder", { line }, "error");
  };
  stream.setEncoding("utf8");
  stream.on("data", (text) => {
    const lines = (pending + text).split("\n");
    pending = lines.pop();
    lines.forEach(pass);
  });
  stream.on("end", () => pending && pass(pending));
}

/** Draw one frame of the composition: a composition that throws as it draws is refused, named with the time and the
 * frame at which it failed. */
function drawFrame(picture, frame, fps) {
  try {
    picture.renderFrame(frame / fps);
  } catch (error) {
    const seconds = +(frame / fps).toFixed(3);
    throw new StageError(
      `The composition failed at ${seconds} s, frame ${frame}: ${error?.message ?? error}`,
    );
  }
}

/** Draw the frames first to last exclusive, into one encoder where encoding and into nothing where not; the frames'
 * digests, eight bytes each, and the luma PSNR of each frame where encoded. A draw that fails ends the encoder before
 * the failure goes on, and an encoder that takes fewer frames than the span fails it. */
export async function drawSpan(
  picture,
  { first, last, fps, encoder, threads, faststart, output, band, vstats },
) {
  const { width, height } = picture.record;
  const digests = Buffer.alloc((last - first) * 8);
  const write = (pixels, given) => {
    const [outside, inside] = digestFrame(pixels, width, band);
    digests.writeUInt32BE(outside, given * 8);
    digests.writeUInt32BE(inside, given * 8 + 4);
  };
  if (encoder === null) {
    for (let frame = first, given = 0; frame < last; frame++, given++) {
      drawFrame(picture, frame, fps);
      write(picture.canvas.data(), given);
      // canvas.data() copies the whole picture (33 MB at UHD); a tight loop never lets the collector run, and the
      // copies pile up until the process is killed (ethos-film, 24 December 2026: 9.8 GB at 300 frames).
      await new Promise((resolve) => setImmediate(resolve));
    }
    return { digests, psnr: null };
  }
  const settings = { width, height, fps, encoder, threads, faststart, output, vstats };
  const child = spawn("ffmpeg", encoderArguments(settings), {
    stdio: ["pipe", "inherit", "pipe"],
  });
  passErrors(child.stderr);
  let status = null,
    given = 0;
  const closed = ended(child, (ending) => (status = ending));
  // An encoder that ends early is read from its status, not from the closed pipe.
  child.stdin.on("error", () => {});
  try {
    for (let frame = first; frame < last && status === null; frame++, given++) {
      drawFrame(picture, frame, fps);
      const pixels = picture.canvas.data();
      write(pixels, given);
      if (!child.stdin.write(pixels))
        await Promise.race([once(child.stdin, "drain").catch(() => {}), closed]);
    }
  } catch (error) {
    // FFmpeg asked once to end still waits for its input, so the input is closed and the encoder killed: what
    // it has written of an unfinished picture is of no use.
    child.stdin.destroy();
    child.kill("SIGKILL");
    await closed;
    throw error;
  }
  child.stdin.end();
  if ((await closed) !== 0) throw Error(`The encoder ended with ${status} at ${output}`);
  if (given !== last - first)
    throw Error(`The encoder took ${given} of ${last - first} frames at ${output}`);
  const psnr = statedPsnr(vstats);
  if (psnr.length !== given)
    throw Error(`The encoder stated ${psnr.length} of ${given} frames of PSNR at ${output}`);
  return { digests, psnr };
}

/** Draw a film in several spans, each a process of this module, and join them where encoding; every frame's digests
 * in order, every frame's luma PSNR where encoded, and what the spans state of themselves. */
async function drawInSpans(options, plan) {
  const { stage, work, band, fps, group, encode } = options;
  mkdirSync(work, { recursive: true });
  const spans = plan.map(([first, last], index) => ({ name: `span-${index}`, first, last }));
  let failed = null;
  const children = spans.map((span) => {
    const output = encode ? join(work, `${span.name}.mp4`) : null;
    return spawn(
      process.execPath,
      [
        ...[SELF, "render", stage, "--digests", join(work, `${span.name}.digests`)],
        ...["--fps", String(fps), "--group", String(group), "--band", band.join("-")],
        ...["--text-renderer", options.textRenderer],
        ...(encode ? ["--encoder", JSON.stringify(options.encoder), "--output", output] : []),
        ...["--vstats", join(work, `${span.name}.vstats`)],
        ...["--span", `${span.first}-${span.last}`],
      ],
      { stdio: ["ignore", "inherit", "inherit"] },
    );
  });
  await Promise.all(
    children.map((child, index) =>
      ended(child, (status) => {
        if (status === 0 || failed !== null) return;
        // The film cannot be joined without this span, so the others end now.
        failed = { index, status };
        for (const other of children) if (other !== child) other.kill();
      }),
    ),
  );
  if (failed !== null) {
    // A span that refused refuses the render; any other end is the span's failure to finish.
    const ended = `Span ${failed.index + 1} of ${spans.length} ended with ${failed.status}`;
    throw failed.status === 1 ? new StageError(ended) : Error(ended);
  }
  if (encode) {
    // The list names the spans beside it, in the film's order.
    writeFileSync(
      join(work, "spans.txt"),
      spans.map((span) => `file '${span.name}.mp4'\n`).join(""),
    );
    const joining = spawn(
      "ffmpeg",
      [
        ...["-hide_banner", "-loglevel", "error", "-nostdin", "-y"],
        ...["-f", "concat", "-i", join(work, "spans.txt")],
        ...["-c", "copy", "-movflags", "+faststart", options.output],
      ],
      { stdio: ["ignore", "inherit", "inherit"] },
    );
    const joined = await ended(joining);
    if (joined !== 0) throw Error(`The join of ${spans.length} spans ended with ${joined}`);
  }
  const stated = spans.map((span) => JSON.parse(readFileSync(join(work, `${span.name}.json`))));
  const alike = (fact) => new Set(stated.map((span) => JSON.stringify(fact(span)))).size === 1;
  if (!alike((span) => [span.text_renderer, span.binary]))
    throw Error("The spans did not run one canvas with one text renderer");
  return {
    digests: Buffer.concat(spans.map((span) => readFileSync(join(work, `${span.name}.digests`)))),
    psnr: encode ? spans.flatMap((span) => statedPsnr(join(work, `${span.name}.vstats`))) : null,
    ran: { text_renderer: stated[0].text_renderer, binary: stated[0].binary },
  };
}

/** Remove what an earlier render left in the spans' folder, and the folder; refuse one that holds anything else. */
export function clearSpans(work) {
  if (!existsSync(work)) return;
  const names = readdirSync(work),
    other = names.filter((name) => !SPAN_FILE.test(name));
  if (other.length)
    throw new StageError(
      `${work} holds ${other[0]}, which no render wrote; name a folder for the spans alone`,
    );
  for (const name of names) rmSync(join(work, name));
  rmdirSync(work);
}

/** A whole number an option must name, at least `least`. */
function whole(values, name, least) {
  const value = Number(values[name]);
  if (!Number.isInteger(value) || value < least)
    throw new UsageError(`--${name} names no whole number from ${least}`);
  return value;
}

function readArguments(args) {
  const text = { type: "string" };
  let parsed, encoder, band;
  try {
    parsed = parseArgs({
      args,
      allowPositionals: true,
      options: {
        ...{ fps: text, group: text, output: text, encoder: text, "text-renderer": text },
        ...{ spans: text, work: text, report: text, span: text, digests: text, band: text },
        ...{ vstats: text, plan: text, runs: text, store: text },
      },
    });
    encoder = parsed.values.encoder === undefined ? null : JSON.parse(parsed.values.encoder);
    band = (parsed.values.band ?? "").split("-").map(Number);
  } catch (error) {
    throw new UsageError(`${error.message}\n${USAGE}`);
  }
  const { values, positionals } = parsed;
  if (positionals.length !== 2 || positionals[0] !== "render") throw new UsageError(USAGE);
  if ((values.output === undefined) !== (encoder === null) && values.runs === undefined)
    throw new UsageError("--output and --encoder are given together or neither");
  if (
    encoder !== null &&
    !(Array.isArray(encoder) && encoder.every((word) => typeof word === "string"))
  )
    throw new UsageError("--encoder names no JSON list of FFmpeg's options");
  if (!values["text-renderer"]) throw new UsageError("--text-renderer names no text renderer");
  if (!values.digests && values.runs === undefined)
    throw new UsageError("--digests names no digests file");
  if (
    band.length !== 2 ||
    !band.every((row) => Number.isInteger(row) && row >= 0) ||
    band[0] > band[1]
  )
    throw new UsageError("--band names rows as <top>-<bottom>, whole and top at most bottom");
  const options = {
    stage: resolve(positionals[1]),
    output: values.output === undefined ? null : resolve(values.output),
    encoder,
    fps: whole(values, "fps", 1),
    group: whole(values, "group", 1),
    band,
    digests: values.digests === undefined ? null : resolve(values.digests),
    textRenderer: values["text-renderer"],
    spans: values.spans === undefined ? 1 : whole(values, "spans", 1),
    report: values.report,
    work: resolve(values.work ?? `${values.output ?? values.digests}.spans`),
    vstats: values.vstats ?? null,
    plan: values.plan === undefined ? null : resolve(values.plan),
    runs: values.runs ?? null,
    store: values.store === undefined ? null : resolve(values.store),
  };
  if (values.span === undefined) return options;
  const [first, last] = values.span.split("-").map(Number);
  if (!Number.isInteger(first) || !Number.isInteger(last) || first < 0 || first >= last)
    throw new UsageError("--span names frames as <first>-<last>");
  return { ...options, span: { first, last } };
}

/** Render a stage as the arguments ask; the report, or for one span of a film nothing. */
async function render(args) {
  const options = readArguments(args);
  const { stage, output, fps, group, encoder, textRenderer, work, band, digests } = options;
  const record = JSON.parse(readFileSync(join(stage, RECORD), "utf8"));
  if (band[1] > record.height)
    throw new UsageError(`--band names rows past the picture's ${record.height} rows`);
  const encode = encoder !== null;
  // What this process ran, read once it has drawn: the text renderer the canvas holds and the library it loaded.
  const ran = () => ({ text_renderer: getTextRenderer(), binary: loadedLibrary() });
  if (options.runs) {
    await drawRun(stage, options, JSON.parse(options.runs));
    return null;
  }
  if (options.span) {
    const { first, last } = options.span;
    const settings = {
      first,
      last,
      fps,
      encoder,
      threads: SPAN_THREADS,
      faststart: false,
      output,
      band,
      vstats: options.vstats,
    };
    const drawn = await drawSpan(openPicture(stage, textRenderer), settings);
    writeFileSync(digests, drawn.digests);
    writeFileSync(digests.replace(/\.digests$/, "") + ".json", JSON.stringify(ran()));
    return null;
  }
  if (options.plan) {
    const planned = await renderPlan(options, record);
    writeFileSync(digests, planned.digests);
    delete planned.digests;
    const report = {
      ...planned,
      frames: planned.frames,
      band_rows: band,
      digests_sha256: planned.digests_sha256,
    };
    if (options.report) writeFileSync(options.report, JSON.stringify(report, null, 2) + "\n");
    return report;
  }
  const frames = Math.round(record.duration * fps),
    plan = planSpans(frames, group, options.spans);
  clearSpans(work);
  if (output) rmSync(output, { force: true });
  let drawn;
  if (plan.length === 1) {
    const scratch = mkdtempSync(join(tmpdir(), "filmkit-render-"));
    try {
      drawn = await drawSpan(openPicture(stage, textRenderer), {
        first: 0,
        last: frames,
        fps,
        encoder,
        threads: null,
        faststart: encode,
        output,
        band,
        vstats: join(scratch, "vstats.log"),
      });
    } finally {
      rmSync(scratch, { recursive: true, force: true });
    }
    drawn.ran = ran();
  } else {
    drawn = await drawInSpans({ ...options, encode }, plan);
    clearSpans(work);
  }
  writeFileSync(digests, drawn.digests);
  const report = {
    frames: drawn.digests.length / 8,
    spans: plan.length,
    band_rows: band,
    ...drawn.ran,
    digests_sha256: createHash("sha256").update(drawn.digests).digest("hex"),
  };
  if (drawn.psnr !== null) {
    let lowest = Infinity,
      at = null;
    drawn.psnr.forEach((value, frame) => {
      if (value < lowest) [lowest, at] = [value, frame];
    });
    report.lowest_psnr_db = at === null ? null : lowest;
    report.lowest_psnr_frame = at;
  }
  if (report.frames !== frames) throw Error(`The spans drew ${report.frames} frames of ${frames}`);
  if (options.report) writeFileSync(options.report, JSON.stringify(report, null, 2) + "\n");
  return report;
}

if (process.argv[1] && realpathSync(process.argv[1]) === SELF) {
  try {
    const report = await render(process.argv.slice(2));
    if (report) surface.document(report);
  } catch (error) {
    // Any other error is thrown on, for `unfinished.mjs` to end with 2.
    if (!(error instanceof StageError || error instanceof UsageError)) throw error;
    // The process ends by its status once its words are written, whatever a failed render left running.
    if (error instanceof UsageError) {
      surface.log("usage", { problem: error.message }, "error");
      surface.exit(2);
    } else {
      surface.exit(
        surface.problem({ title: error.message }, { command: "native-canvas", status: 1 }),
      );
    }
  }
}
