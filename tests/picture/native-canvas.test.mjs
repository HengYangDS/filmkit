/** Exercise the engine's renderer: how a film is divided into spans, the encoder's arguments, and real renders of the
 * sample film's composition in one process and in several: what they draw, state and write, and how they fail. The
 * tests that render run the host's FFmpeg and FFprobe from PATH, as a film's build does, and fail where they are
 * absent, naming `ffmpeg` (design decision 4 of one-proof-per-head). */
import test from "node:test";
import assert from "node:assert/strict";
import { execFile, execFileSync, spawnSync } from "node:child_process";
import { createHash } from "node:crypto";
import { chmod, mkdir, readdir, readFile, writeFile } from "node:fs/promises";
import { existsSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";
import { promisify } from "node:util";

import { encoderArguments, planSpans } from "../../src/filmkit/picture/native-canvas.mjs";
import { FACES, scratchFolder, stage } from "./sample-film.mjs";

const run = promisify(execFile);
const MODULE = fileURLToPath(
  new URL("../../src/filmkit/picture/native-canvas.mjs", import.meta.url),
);
// The module that ends an engine Node program with 2 where it cannot finish: the engine starts the renderer after it,
// and the renderer's spans inherit it (design decision 1 of run-the-browser-tools-as-the-engine-tools-run).
const ENDING = new URL("../../src/filmkit/unfinished.mjs", import.meta.url).href;
/* The variables the engine starts the renderer with, the folder `bin` first on the PATH where one is named. */
const started = (bin = null) => ({
  env: {
    ...process.env,
    NODE_OPTIONS: `--import=${ENDING}`,
    ...(bin ? { PATH: `${bin}:${process.env.PATH}` } : {}),
  },
});
// The pictures' encoding as the engine's command gives it at 30 frames a second with a keyframe every 15.
const ENCODER = [
  ...["-c:v", "libx264", "-preset", "veryfast", "-crf", "12", "-g", "15", "-keyint_min", "15"],
  ...["-sc_threshold", "0", "-bf", "0", "-pix_fmt", "yuv420p"],
];
test("a film is divided into contiguous spans of whole groups, the longer first", () => {
  assert.deepEqual(planSpans(3600, 120, 4), [
    [0, 960],
    [960, 1920],
    [1920, 2760],
    [2760, 3600],
  ]);
  assert.deepEqual(planSpans(600, 20, 1), [[0, 600]]);
  // No more spans than the film has groups, and a last group that is not whole ends the film.
  assert.deepEqual(planSpans(240, 120, 8), [
    [0, 120],
    [120, 240],
  ]);
  assert.deepEqual(planSpans(250, 120, 2), [
    [0, 240],
    [240, 250],
  ]);
});

test("the encoder takes raw frames, converts them to BT.709 and encodes by the options it is given", () => {
  const settings = {
    width: 3840,
    height: 2160,
    fps: 60,
    encoder: ENCODER,
    output: "film.mp4",
    vstats: "film.vstats",
  };
  const whole = encoderArguments({ ...settings, threads: null, faststart: true });
  const flag = (args, name) => args[args.indexOf(name) + 1];
  assert.deepEqual(
    ["-f", "-pix_fmt", "-s", "-r", "-i"].map((name) => flag(whole, name)),
    ["rawvideo", "rgba", "3840x2160", "60", "-"],
  );
  // The conversion states the range, the matrix, the chroma, the primaries and the transfer on every frame.
  assert.equal(
    flag(whole, "-vf"),
    "scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709",
  );
  // The encoding is the one given, whole and in its order, after the conversion; the module holds none of its own.
  const at = whole.indexOf("-c:v");
  assert.deepEqual(whole.slice(at, at + ENCODER.length), ENCODER);
  assert.ok(whole.indexOf("-vf") < at && !whole.includes("-color_primaries"));
  // Each frame's luma PSNR is stated by the encoder itself into its vstats file.
  assert.deepEqual(whole.slice(at + ENCODER.length, at + ENCODER.length + 4), [
    "-flags",
    "+psnr",
    "-vstats_file",
    "film.vstats",
  ]);
  assert.ok(
    !whole.includes("-threads") && whole.includes("+faststart") && whole.at(-1) === "film.mp4",
  );
  // A span of several has its own thread count and is not finished for streaming: the join is.
  const span = encoderArguments({ ...settings, threads: 2, faststart: false });
  assert.ok(flag(span, "-threads") === "2" && !span.includes("+faststart"));
});

const settings = (output, ...more) => [
  ...["--output", output, "--fps", "30", "--group", "15", "--band", "200-400"],
  ...["--digests", output.replace(/\.mp4$/, ".digests")],
  ...["--encoder", JSON.stringify(ENCODER), "--text-renderer", "system", ...more],
];

async function render(folder, name, spans, options = {}) {
  const output = join(folder, "..", `${name}.mp4`);
  const digests = join(folder, "..", `${name}.digests`);
  const { stdout, stderr } = await run(
    process.execPath,
    [
      ...[MODULE, "render", folder],
      ...settings(output, "--spans", String(spans), ...(options.args ?? [])),
    ],
    options.run ?? {},
  );
  const probe = ["-v", "error", "-select_streams", "v:0", "-of", "csv=p=0"];
  const packets = (await run("ffprobe", [...probe, "-show_entries", "packet=flags", output])).stdout
    .trim()
    .split("\n");
  const keyframes = packets.flatMap((flags, index) => (flags.startsWith("K") ? [index] : []));
  return {
    report: JSON.parse(stdout),
    stderr,
    frames: packets.length,
    keyframes,
    output,
    digests: await readFile(digests),
  };
}

test("one process and three spans draw the same frames and write the same keyframes", async () => {
  const folder = await stage("zh");
  const whole = await render(folder, "whole", 1),
    joined = await render(folder, "joined", 3);
  assert.deepEqual([whole.report.frames, whole.report.spans, whole.frames], [60, 1, 60]);
  assert.deepEqual([joined.report.frames, joined.report.spans, joined.frames], [60, 3, 60]);
  assert.match(whole.report.digests_sha256, /^[0-9a-f]{64}$/);
  assert.equal(joined.report.digests_sha256, whole.report.digests_sha256);
  assert.deepEqual(whole.report.band_rows, [200, 400]);
  assert.equal(whole.digests.length, 60 * 8);
  assert.ok(whole.report.lowest_psnr_db >= 45 && whole.report.lowest_psnr_frame >= 0);
  assert.deepEqual(whole.keyframes, [0, 15, 30, 45]);
  assert.deepEqual(joined.keyframes, [0, 15, 30, 45]);
  // Each report states what its drawing processes ran: the text renderer, and the native library by the path it
  // was loaded from, its SHA-256 and the package that holds it. The spans state the same as one process.
  const library = whole.report.binary;
  assert.equal(whole.report.text_renderer, "system");
  assert.match(library.package, /^@napi-rs\/canvas-/);
  assert.equal(dirname(library.path).endsWith(library.package), true);
  assert.equal(
    library.sha256,
    createHash("sha256")
      .update(await readFile(library.path))
      .digest("hex"),
  );
  assert.deepEqual(joined.report.binary, library);
  assert.equal(joined.report.text_renderer, "system");
  // A render that passes writes no line at FFmpeg's error level: not the one about its input's size either.
  assert.equal(whole.stderr + joined.stderr, "");
  // The spans' folder is removed once they are joined.
  assert.deepEqual((await readdir(join(folder, ".."))).sort(), [
    "joined.digests",
    "joined.mp4",
    "stage",
    "whole.digests",
    "whole.mp4",
  ]);
  // The encoded picture is 4:2:0 in limited range and states BT.709 as its matrix, primaries and transfer.
  const entries = "stream=pix_fmt,color_range,color_space,color_primaries,color_transfer";
  const probed = await run("ffprobe", [
    ...["-v", "error", "-select_streams", "v:0", "-show_entries", entries],
    ...["-of", "default=nw=1:nk=1", whole.output],
  ]);
  assert.deepEqual(probed.stdout.trim().split("\n"), ["yuv420p", "tv", "bt709", "bt709", "bt709"]);
});

test("the English edition draws other frames than the Chinese one", async () => {
  const zh = await render(await stage("zh"), "zh", 1),
    en = await render(await stage("en"), "en", 1);
  assert.notEqual(zh.report.digests_sha256, en.report.digests_sha256);
});

/* A composition of two rails and a name, the rails stroked under the frame role when `declared`, and the rails and
 * the name painted under one group when `grouped`. */
const railed = (
  declared,
  grouped = false,
) => `const ctx = document.getElementById("picture").getContext("2d", { alpha: false });
window.renderFrame = (t) => {
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.fillStyle = "#0F1519";
  ctx.fillRect(0, 0, 1920, 1080);
  window.__sceneId = "01";
  window.__paintGroup = ${grouped ? '"sources"' : "null"};
  window.__paintRole = ${declared ? '"frame"' : "null"};
  ctx.strokeStyle = "#63758B";
  ctx.lineWidth = 4;
  for (const x of [200, 1720]) {
    ctx.beginPath();
    ctx.moveTo(x, 120);
    ctx.lineTo(x, 120 + 400 * t);
    ctx.stroke();
  }
  window.__paintRole = null;
  ctx.fillStyle = "#ECE8DF";
  ctx.font = "38px SampleLatin";
  ctx.fillText("Sources", 810, 500);
  window.__paintGroup = null;
  window.__sceneId = null;
};`;

test("a stage draws the same frames with its rails declared as frames and without", async () => {
  const declared = await render(await stage("en", { script: railed(true) }), "declared", 1),
    undeclared = await render(await stage("en", { script: railed(false) }), "undeclared", 1);
  assert.match(declared.report.digests_sha256, /^[0-9a-f]{64}$/);
  assert.equal(declared.report.digests_sha256, undeclared.report.digests_sha256);
});

test("a stage draws the same frames with its groups declared and without", async () => {
  const grouped = await render(await stage("en", { script: railed(false, true) }), "grouped", 1),
    ungrouped = await render(await stage("en", { script: railed(false) }), "ungrouped", 1);
  assert.match(grouped.report.digests_sha256, /^[0-9a-f]{64}$/);
  assert.equal(grouped.report.digests_sha256, ungrouped.report.digests_sha256);
});

test("a known colour is encoded as BT.709 in limited range", async () => {
  const script = `window.renderFrame = () => {
    const picture = document.getElementById("picture").getContext("2d");
    picture.fillStyle = "#ff0000";
    picture.fillRect(0, 0, 1920, 1080);
  };`;
  const { output } = await render(await stage("zh", { script }), "red", 1);
  // The first frame's first luma sample and the first sample of each chroma plane: red is (63, 102, 240).
  const raw = [
    "-v",
    "error",
    "-i",
    output,
    "-frames:v",
    "1",
    "-f",
    "rawvideo",
    "-pix_fmt",
    "yuv420p",
    "-",
  ];
  const frame = execFileSync("ffmpeg", raw, { maxBuffer: 1 << 23 });
  const [luma, blue, red] = [0, 1920 * 1080, 1920 * 1080 + 960 * 540].map((at) => frame[at]);
  assert.ok(Math.abs(luma - 63) <= 2 && Math.abs(blue - 102) <= 2 && Math.abs(red - 240) <= 2);
});

test("an invocation that names no render is refused with the usage's status", async () => {
  for (const args of [
    [],
    ["render"],
    ["render", "stage"],
    ["render", "stage", ...settings("o.mp4").slice(0, 2), "--fps", "0"],
    ["render", "stage", "--output", "o.mp4", "--fps", "30", "--group", "15"],
    ["render", "stage", ...settings("o.mp4").slice(0, 6), "--encoder", "not json"],
    ["render", "stage", ...settings("o.mp4").slice(0, 8)],
    ["render", "stage", ...settings("o.mp4"), "--unknown"],
    ["render", "stage", ...settings("o.mp4").slice(0, 2), "--fps", "30", "--group", "15"],
    ["render", "stage", "--encoder", JSON.stringify(ENCODER), "--fps", "30", "--group", "15"],
    [
      "render",
      "stage",
      ...settings("o.mp4").map((word) => (word === "200-400" ? "400-200" : word)),
    ],
  ]) {
    await assert.rejects(run(process.execPath, [MODULE, ...args]), (error) => error.code === 2);
  }
});

test("the renderer's usage says how it is run: Node on the module", async () => {
  await assert.rejects(run(process.execPath, [MODULE]), (error) => {
    assert.equal(error.code, 2);
    const record = JSON.parse(error.stderr.trim().split("\n").at(-1));
    assert.equal(record.event, "usage");
    assert.ok(
      record.problem.startsWith("Usage: node native-canvas.mjs render <stage> "),
      error.stderr,
    );
    return true;
  });
});

test("a face that does not register fails the render", async () => {
  const folder = await stage("zh");
  await writeFile(join(folder, "fonts/ibm-plex-sans-bold.ttf"), "no font");
  await assert.rejects(
    run(
      process.execPath,
      [MODULE, "render", folder, ...settings(join(folder, "..", "o.mp4"))],
      started(),
    ),
    (error) => error.code === 1 && /SampleLatinBold did not register/.test(error.stderr),
  );
});

test("a stage is drawn with the faces its record names, all of them, and with no other", async () => {
  const output = (folder) => settings(join(folder, "..", "o.mp4"));
  // A record that names no faces, as a stage of an earlier engine, is refused: the module reads no stylesheet.
  const unnamed = await stage("zh", { record: { faces: undefined } });
  await assert.rejects(
    run(process.execPath, [MODULE, "render", unnamed, ...output(unnamed)], started()),
    (error) =>
      error.code === 1 &&
      /names no faces or no language; stage the picture again/.test(error.stderr),
  );
  // A font that the stage holds and no face registers is refused by its name.
  const more = await stage("zh", { record: { faces: FACES.slice(0, 3) } });
  await assert.rejects(
    run(process.execPath, [MODULE, "render", more, ...output(more)], started()),
    (error) =>
      error.code === 1 &&
      /holds fonts\/ibm-plex-sans-bold\.ttf, which no face registers/.test(error.stderr),
  );
});

/* A composition that draws two frames and then fails as a scene would: by a TypeError, or with `range` by a
 * RangeError, which is no wrong invocation. */
const failing = (range = false) => `window.renderFrame = (seconds) => {
  const picture = document.getElementById("picture").getContext("2d");
  picture.fillRect(0, 0, 8, 8);
  if (seconds > 0.05) ${range ? "new Array(-1)" : "picture.noSuchCall()"};
};`;

/* A stand-in for FFmpeg in a folder beside the stage, which it returns: it reads `frames` frames of the stage, or all
 * its input where none are named, writes its output and exits 0. */
async function encoderStandIn(folder, frames = null, { value = "50.00", short = 0 } = {}) {
  const bin = join(folder, "..", "bin");
  await mkdir(bin, { recursive: true });
  const reads = frames === null ? "cat" : `head -c ${1920 * 1080 * 4 * frames}`;
  const standIn = `#!/bin/sh
vstats=""
prev=""
for arg in "$@"; do
  [ "$prev" = "-vstats_file" ] && vstats="$arg"
  prev="$arg"
  output="$arg"
done
${reads} > "$vstats.in"
bytes=$(wc -c < "$vstats.in" | tr -d ' ')
rm -f "$vstats.in"
count=$((bytes / ${1920 * 1080 * 4}))
: > "$vstats"
i=0
while [ "$i" -lt $((count - ${short})) ]; do echo "frame=$i PSNR= ${value}" >> "$vstats"; i=$((i + 1)); done
echo "a span" > "$output"
exit 0
`;
  await writeFile(join(bin, "ffmpeg"), standIn);
  await chmod(join(bin, "ffmpeg"), 0o755);
  return bin;
}

test("a render whose encoder takes fewer frames than its span did not finish, though the encoder exits 0", async () => {
  const folder = await stage("zh");
  const bin = await encoderStandIn(folder, 1);
  await assert.rejects(
    run(
      process.execPath,
      [MODULE, "render", folder, ...settings(join(folder, "..", "o.mp4"))],
      started(bin),
    ),
    (error) => error.code === 2 && /The encoder took \d+ of 60 frames/.test(error.stderr),
  );
});

test("a render whose encoder states fewer frames of PSNR than its span did not finish", async () => {
  const folder = await stage("zh");
  const bin = await encoderStandIn(folder, null, { short: 1 });
  await assert.rejects(
    run(
      process.execPath,
      [MODULE, "render", folder, ...settings(join(folder, "..", "o.mp4"))],
      started(bin),
    ),
    (error) => error.code === 2 && /The encoder stated 59 of 60 frames of PSNR/.test(error.stderr),
  );
});

test("a render whose every frame is lossless states no finite PSNR and still finishes", async () => {
  const folder = await stage("zh");
  const bin = await encoderStandIn(folder, null, { value: "inf" });
  const { stdout } = await run(
    process.execPath,
    [MODULE, "render", folder, ...settings(join(folder, "..", "o.mp4"))],
    started(bin),
  );
  const report = JSON.parse(stdout);
  assert.equal(report.lowest_psnr_db, null);
  assert.equal(report.lowest_psnr_frame, null);
});

test("a render that cannot write its report did not finish", async () => {
  // A stage of six frames.
  const folder = await stage("zh", { record: { duration: 0.2 } });
  const bin = await encoderStandIn(folder);
  const report = join(folder, "..", "no-such-folder", "report.json");
  await assert.rejects(
    run(
      process.execPath,
      [MODULE, "render", folder, ...settings(join(folder, "..", "o.mp4"), "--report", report)],
      started(bin),
    ),
    (error) => error.code === 2 && /ENOENT.*report\.json/.test(error.stderr),
  );
});

test("a draw that fails midway is refused at once, naming the time at which the composition failed", async () => {
  // In two spans of 30 frames each span fails, at its third frame or at its first.
  const failed =
    /The composition failed at (0\.067 s, frame 2|1 s, frame 30): .*(noSuchCall|Invalid array length)/;
  for (const [spans, script] of [
    [1, failing()],
    [2, failing()],
    [1, failing(true)],
  ]) {
    const folder = await stage("zh", { script });
    const bin = await encoderStandIn(folder);
    const began = Date.now();
    await assert.rejects(
      run(
        process.execPath,
        [
          ...[MODULE, "render", folder],
          ...settings(join(folder, "..", "o.mp4"), "--spans", String(spans)),
        ],
        started(bin),
      ),
      // The status is a refusal's, also for a RangeError of the composition; a span's refusal is named.
      (error) =>
        error.code === 1 &&
        (spans === 1 || /Span [12] of 2 ended with 1/.test(error.stderr)) &&
        failed.test(error.stderr),
    );
    // It ended by itself, well before any deadline, and left no encoder and no span of this stage running.
    assert.ok(Date.now() - began < 20000);
    const left = spawnSync("pgrep", ["-f", folder], { encoding: "utf8" }).stdout.trim();
    assert.equal(left, "");
  }
});

test("the spans' folder holds nothing but spans, and one that holds anything else is refused", async () => {
  const folder = await stage("zh");
  const work = join(folder, "..", "kept");
  await mkdir(work);
  await writeFile(join(work, "notes.txt"), "a film's build");
  await assert.rejects(
    run(
      process.execPath,
      [
        ...[MODULE, "render", folder],
        ...settings(join(folder, "..", "o.mp4"), "--spans", "2", "--work", work),
      ],
      started(),
    ),
    (error) => error.code === 1 && /holds notes\.txt, which no render wrote/.test(error.stderr),
  );
  assert.equal(await readFile(join(work, "notes.txt"), "utf8"), "a film's build");
});

test("a draw without an encoder writes digests equal to an encoded draw's and starts no encoder", async () => {
  const folder = await stage("zh");
  const encoded = await render(folder, "encoded", 1);
  // A stand-in FFmpeg that would fail the draw if it were started at all.
  const bin = await scratchFolder();
  const failing = join(bin, "ffmpeg");
  await writeFile(failing, "#!/bin/sh\necho started >&2\nexit 3\n");
  await chmod(failing, 0o755);
  const output = join(folder, "..", "drawn.mp4");
  const digests = join(folder, "..", "drawn.digests");
  const drawn = await run(
    process.execPath,
    [
      ...[MODULE, "render", folder, "--fps", "30", "--group", "15", "--band", "200-400"],
      ...["--digests", digests, "--text-renderer", "system", "--spans", "2"],
    ],
    started(bin),
  );
  const report = JSON.parse(drawn.stdout);
  assert.equal(report.digests_sha256, encoded.report.digests_sha256);
  assert.equal(report.spans, 2);
  assert.equal(report.lowest_psnr_db, undefined);
  assert.deepEqual(await readFile(digests), encoded.digests);
  assert.equal(existsSync(output), false);
});

test("a draw without an encoder yields each frame, so its pixel copies are collected", async () => {
  const folder = await stage("zh");
  // 400 frames at 1080p: canvas.data() copies 8.3 MB a frame, so a loop that never yields holds 3.3 GB of copies
  // (ethos-film's UHD qualification was killed at about 9.8 GB in 300 frames, 24 December 2026).
  const scratch = await scratchFolder(),
    peak = join(scratch, "peak"),
    probe = join(scratch, "peak.mjs");
  await writeFile(
    probe,
    `import { writeFileSync } from "node:fs";\nprocess.on("exit", () => writeFileSync(${JSON.stringify(peak)}, String(process.resourceUsage().maxRSS)));\n`,
  );
  const runOptions = started();
  runOptions.env.NODE_OPTIONS = `${runOptions.env.NODE_OPTIONS} --import=${pathToFileURL(probe).href}`;
  await run(
    process.execPath,
    [
      ...[MODULE, "render", folder, "--fps", "30", "--group", "15", "--band", "200-400"],
      ...[
        "--digests",
        join(scratch, "drawn.digests"),
        "--text-renderer",
        "system",
        "--span",
        "0-400",
      ],
    ],
    runOptions,
  );
  const kilobytes = Number(await readFile(peak, "utf8"));
  assert.ok(kilobytes < 1.5 * 1024 * 1024, `peak RSS ${kilobytes} KB`);
});

test("a band that is missing or malformed is a wrong invocation, refused before drawing", async () => {
  const folder = await stage("zh");
  const base = [
    ...[MODULE, "render", folder],
    ...["--output", join(folder, "..", "no-band.mp4"), "--fps", "30", "--group", "15"],
    ...["--digests", join(folder, "..", "no-band.digests"), "--encoder", JSON.stringify(ENCODER)],
    ...["--text-renderer", "system"],
  ];
  for (const extra of [[], ["--band", "20-10"], ["--band", "a-b"], ["--band", "20"]]) {
    await assert.rejects(
      run(process.execPath, [...base, ...extra], started()),
      (error) => error.code === 2 && /--band names rows as <top>-<bottom>/.test(error.stderr),
    );
  }
});

test("the band divides the frame's digests", async () => {
  const folder = await stage("zh");
  const banded = await render(folder, "banded", 1);
  const whole = await render(folder, "whole-band", 1, {
    args: ["--band", "0-0"],
  });
  assert.notEqual(banded.report.digests_sha256, whole.report.digests_sha256);
  // A band past the picture's rows is a wrong invocation, refused before drawing.
  await assert.rejects(
    render(folder, "past", 1, { args: ["--band", "0-2000"] }),
    (error) => error.code === 2 && /past the picture's 1080 rows/.test(error.stderr),
  );
  // With no band every frame's inside digest is the empty CRC and its outside the whole frame's.
  for (let at = 0; at < whole.digests.length; at += 8)
    assert.equal(whole.digests.readUInt32BE(at + 4), 0);
});
