/** The planned draw of a picture: the groups of a picture whose keyed store holds the rest, the runs of the groups
 * to draw, one process each up to `--spans`, and the join of every group's encoded file in frame order.
 * See `filmkit.picture.renderer` and the spec `incremental-build`. */
import { spawn } from "node:child_process";
import { createHash } from "node:crypto";
import { mkdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { StageError } from "./stage-contract.mjs";
import {
  SPAN_THREADS,
  clearSpans,
  drawSpan,
  loadedLibrary,
  openPicture,
} from "./native-canvas.mjs";

const RENDERER = fileURLToPath(new URL("./native-canvas.mjs", import.meta.url));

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

/** The canvas a group's record names: the library's package, version and SHA-256, with no path of the
 * checkout that loaded it. */
function binaryOf(loaded) {
  return { package: loaded.package, version: loaded.version, sha256: loaded.sha256 };
}

/** Draw a run of groups in `--runs` mode: each group in its own encoder, into the store by its key, with its
 * digests and its record. */
export async function drawRun(stage, options, groups) {
  if (options.encoder === null || !options.store)
    throw new StageError("--runs draws into a store with an encoder");
  const picture = openPicture(stage, options.textRenderer);
  const { width, height } = picture.record;
  const scratch = `${options.work}-tmp`;
  mkdirSync(scratch, { recursive: true });
  for (const { key, first, last } of groups) {
    const pictureFile = join(options.store, `${key}.mp4`);
    const digestsFile = join(options.store, `${key}.digests`);
    const drawn = await drawSpan(picture, {
      first,
      last,
      fps: options.fps,
      encoder: options.encoder,
      threads: SPAN_THREADS,
      faststart: false,
      output: pictureFile,
      band: options.band,
      vstats: join(scratch, `${key}.vstats`),
    });
    writeFileSync(digestsFile, drawn.digests);
    let lowest = Infinity,
      at = null;
    drawn.psnr.forEach((value, frame) => {
      if (value < lowest) [lowest, at] = [value, first + frame];
    });
    const record = {
      key,
      first,
      last,
      frames: last - first,
      width,
      height,
      digests_sha256: createHash("sha256").update(drawn.digests).digest("hex"),
      mp4_sha256: createHash("sha256").update(readFileSync(pictureFile)).digest("hex"),
      lowest_psnr_db: at === null ? null : lowest,
      lowest_psnr_frame: at,
      text_renderer: options.textRenderer,
      binary: binaryOf(loadedLibrary()),
    };
    writeFileSync(join(options.store, `${key}.json`), JSON.stringify(record, null, 2) + "\n");
  }
}

/** Draw a planned picture: the groups marked `draw` make runs, each run a process of the renderer up to `--spans`
 * at once, written into the store by key; every group's encoded file is joined in frame order into the output. */
export async function renderPlan(options, record) {
  const plan = JSON.parse(readFileSync(options.plan, "utf8"));
  const groups = plan.groups;
  if (!Array.isArray(groups) || !groups.length) throw new StageError("--plan names no groups");
  if (options.encoder === null || !plan.store)
    throw new StageError("--plan draws into a store with an encoder");
  const store = resolve(plan.store);
  mkdirSync(store, { recursive: true });
  let at = 0;
  for (const group of groups) {
    if (group.first !== at || group.last <= group.first || group.last - group.first > options.group)
      throw new StageError(
        `--plan names the group ${group.first}-${group.last} out of the film's order`,
      );
    at = group.last;
  }
  const frames = Math.round(record.duration * options.fps);
  if (at !== frames) throw new StageError(`--plan ends at frame ${at}, not the film's ${frames}`);
  clearSpans(options.work);
  mkdirSync(options.work, { recursive: true });
  if (options.output) rmSync(options.output, { force: true });
  // Up to `--spans` processes at once, each drawing its share of the groups that must be drawn.
  const drawn = groups.filter((group) => group.draw);
  const workers = Math.min(options.spans, drawn.length);
  let failed = null;
  const children = [];
  for (let index = 0; index < workers; index++) {
    const mine = drawn.filter((_, at) => at % workers === index);
    children.push(
      spawn(
        process.execPath,
        [
          ...[RENDERER, "render", options.stage],
          ...["--runs", JSON.stringify(mine)],
          ...[
            "--fps",
            String(options.fps),
            "--group",
            String(options.group),
            "--band",
            options.band.join("-"),
          ],
          ...[
            "--text-renderer",
            options.textRenderer,
            "--encoder",
            JSON.stringify(options.encoder),
          ],
          ...["--store", store, "--work", options.work],
        ],
        { stdio: ["ignore", "inherit", "inherit"] },
      ),
    );
  }
  await Promise.all(
    children.map((child, index) =>
      ended(child, (status) => {
        if (status === 0 || failed !== null) return;
        failed = { index, status };
        for (const other of children) if (other !== child) other.kill();
      }),
    ),
  );
  rmSync(`${options.work}-tmp`, { recursive: true, force: true });
  if (failed !== null) {
    const words = `Run ${failed.index + 1} of ${children.length} ended with ${failed.status}`;
    throw failed.status === 1 ? new StageError(words) : Error(words);
  }
  const stated = groups.map((group) =>
    JSON.parse(readFileSync(join(store, `${group.key}.json`), "utf8")),
  );
  const alike = (fact) => new Set(stated.map((group) => JSON.stringify(fact(group)))).size === 1;
  const canvas = (group) => [group.text_renderer, binaryOf(group.binary)];
  if (!alike(canvas)) throw Error("The groups did not run one canvas with one text renderer");
  const list = join(options.work, "groups.txt");
  writeFileSync(
    list,
    groups.map((group) => `file '${join(store, `${group.key}.mp4`)}'\n`).join(""),
  );
  const joining = spawn(
    "ffmpeg",
    [
      ...["-hide_banner", "-loglevel", "error", "-nostdin", "-y"],
      ...["-f", "concat", "-safe", "0", "-i", list],
      ...["-c", "copy", "-movflags", "+faststart", options.output],
    ],
    { stdio: ["ignore", "inherit", "inherit"] },
  );
  if ((await ended(joining)) !== 0) throw Error(`The join of ${groups.length} groups failed`);
  clearSpans(options.work);
  const digests = Buffer.concat(
    groups.map((group) => readFileSync(join(store, `${group.key}.digests`))),
  );
  let lowest = Infinity,
    lowestAt = null;
  for (const group of stated) {
    if (group.lowest_psnr_frame === null || group.lowest_psnr_frame === undefined) continue;
    if (group.lowest_psnr_db < lowest)
      [lowest, lowestAt] = [group.lowest_psnr_db, group.lowest_psnr_frame];
  }
  return {
    frames: digests.length / 8,
    spans: children.length,
    groups: groups.map((group) => ({
      key: group.key,
      first: group.first,
      last: group.last,
      reused: !group.draw,
    })),
    band_rows: options.band,
    text_renderer: stated[0].text_renderer,
    binary: stated[0].binary,
    digests_sha256: createHash("sha256").update(digests).digest("hex"),
    lowest_psnr_db: lowestAt === null ? null : lowest,
    lowest_psnr_frame: lowestAt,
    digests,
  };
}
