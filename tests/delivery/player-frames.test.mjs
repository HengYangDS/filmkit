/** Exercise how the readback judges what a player paints through a switch: the grid it samples over the film's box,
 * the frames that paint the cover or one flat colour, a switch whose frames were not read, the screencast it watches
 * the switch with and the watched switch itself, on a stand-in page, and the watch in the browser build supplied below
 * the sample film. */
import test from "node:test";
import assert from "node:assert/strict";
import { constants } from "node:fs";
import { access } from "node:fs/promises";
import { fileURLToPath } from "node:url";
import { crc32, deflateSync } from "node:zlib";

import {
  coverSamples,
  distance,
  flat,
  paintedFrames,
  samplesOf,
  watchScreen,
} from "../../src/filmkit/delivery/player-frames.mjs";
import { watchedSwitch } from "../../src/filmkit/delivery/player-read.mjs";
import { browserPath, launchBrowser } from "../../src/filmkit/picture/headless-browser.mjs";

/* An image of one colour with a block of another, as decoded RGBA pixels. */
function image(width, height, ground, block = null) {
  const data = new Uint8Array(width * height * 4);
  for (let y = 0; y < height; y++)
    for (let x = 0; x < width; x++) {
      const { x: bx, y: by, w, h, color } = block ?? {};
      const inside = block && x >= bx && x < bx + w && y >= by && y < by + h;
      data.set([...(inside ? color : ground), 255], (y * width + x) * 4);
    }
  return { width, height, data };
}
const GROUND = [15, 21, 25],
  INK = [201, 120, 92];
/* A film's frame, the ground with a mark on a tenth of it, and the cover, a bright card over its upper half, each the
 * size of the film's box. */
const filmFrame = (shift = 0) =>
  image(80, 45, GROUND, { x: 10 + shift, y: 10, w: 24, h: 15, color: INK });
const COVER = image(80, 45, GROUND, { x: 0, y: 0, w: 80, h: 22, color: [236, 230, 218] });
const BOX = [0, 0, 80, 45];
const frame = (at, picture) => ({ at, samples: samplesOf(picture, BOX) });
/* A switch's frames as the check holds them: those it received before the click, written here with a time before it,
 * and those it received after. */
const around = (frames) => ({
  before: frames.filter((f) => f.at < 0),
  after: frames.filter((f) => f.at >= 0),
});

test("the grid samples the box above the controls, and a sample outside the image is not compared", () => {
  const samples = samplesOf(filmFrame(), BOX);
  assert.equal(samples.length, 64 * 36);
  assert.deepEqual(samples[0], GROUND);
  // The box's bottom 15% holds the browser's controls, so the grid stops short of it.
  const controls = image(10, 100, GROUND, { x: 0, y: 86, w: 10, h: 14, color: INK });
  assert.ok(samplesOf(controls, [0, 0, 10, 100]).every((p) => p.join() === GROUND.join()));
  const half = samplesOf(filmFrame(), [40, 0, 80, 45]);
  assert.equal(half.filter((p) => p === null).length, 32 * 36);
  assert.ok(Number.isFinite(distance(half, samplesOf(filmFrame(), BOX))));
  assert.equal(distance([null], [GROUND]), Infinity);
});

test("a frame is flat when nearly all its samples lie near one colour", () => {
  assert.equal(flat(samplesOf(image(80, 45, GROUND), BOX)), true);
  assert.equal(flat(samplesOf(image(80, 45, [0, 0, 0]), BOX)), true);
  assert.equal(flat(samplesOf(filmFrame(), BOX)), false);
  assert.equal(flat([null, null]), false);
});

test("a switch that keeps the film on the screen paints neither the cover nor a flat frame", () => {
  const frames = [frame(-30, filmFrame()), frame(10, filmFrame()), frame(40, filmFrame(1))];
  frames.push(frame(300, filmFrame(1)));
  assert.deepEqual(paintedFrames(around(frames), coverSamples(COVER)), {
    frames: 4,
    cover: [],
    flat: [],
  });
});

test("a switch that shows the poster or bare ground is caught with each frame's time", () => {
  const frames = [
    frame(-30, filmFrame()),
    frame(17, COVER),
    frame(34, COVER),
    frame(51, image(80, 45, GROUND)),
    frame(68, image(80, 45, [0, 0, 0])),
    frame(300, filmFrame()),
  ];
  assert.deepEqual(paintedFrames(around(frames), coverSamples(COVER)), {
    frames: 6,
    cover: [17, 34],
    flat: [51, 68],
  });
});

test("a film that shows its own title card or bare ground at the switch is not taken for a flash", () => {
  // The film's own title card is the cover's picture: the frames around the switch are as near to it.
  const titled = [frame(-30, COVER), frame(20, COVER), frame(300, COVER)];
  assert.deepEqual(paintedFrames(around(titled), coverSamples(COVER)).cover, []);
  // A film that stands on bare ground at the switch keeps doing so.
  const bare = image(80, 45, GROUND);
  const quiet = [frame(-30, bare), frame(20, bare), frame(300, filmFrame())];
  assert.deepEqual(paintedFrames(around(quiet), coverSamples(COVER)).flat, []);
});

test("a switch whose frames were not read around it is not judged as clean", () => {
  assert.equal(paintedFrames(around([frame(10, filmFrame())]), coverSamples(COVER)).unread, true);
  assert.equal(paintedFrames(around([frame(-10, filmFrame())]), coverSamples(COVER)).unread, true);
  assert.equal(paintedFrames(around([]), coverSamples(COVER)).unread, true);
});

/* A PNG of decoded RGBA pixels, every scanline unfiltered. */
function png({ width, height, data }) {
  const chunk = (type, body) => {
    const head = Buffer.alloc(8),
      tail = Buffer.alloc(4);
    head.writeUInt32BE(body.length);
    head.write(type, 4, "latin1");
    tail.writeUInt32BE(crc32(Buffer.concat([head.subarray(4), body])));
    return Buffer.concat([head, body, tail]);
  };
  const header = Buffer.alloc(13);
  header.writeUInt32BE(width);
  header.writeUInt32BE(height, 4);
  header.set([8, 6, 0, 0, 0], 8);
  const row = (y) => [
    Buffer.from([0]),
    Buffer.from(data.subarray(y * width * 4, (y + 1) * width * 4)),
  ];
  const rows = Buffer.concat(Array.from({ length: height }, (_, y) => row(y)).flat());
  return Buffer.concat([
    Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]),
    chunk("IHDR", header),
    chunk("IDAT", deflateSync(rows)),
    chunk("IEND", Buffer.alloc(0)),
  ]);
}

/* A 160 x 90 cast of a page whose film's box stands at (20, 15), showing a picture there, scrolled down `scroll`. */
function castOf(picture, scroll) {
  const cast = image(160, 90, [0, 0, 255]);
  for (let y = 0; y < 45; y++)
    for (let x = 0; x < 80; x++) {
      const from = (y * 80 + x) * 4;
      cast.data.set(picture.data.subarray(from, from + 4), ((15 - scroll + y) * 160 + 20 + x) * 4);
    }
  return cast;
}

test("the screencast is read in the film's box at each frame's scroll and timed from the click", async () => {
  const sent = [],
    listeners = {},
    realClock = globalThis.performance;
  // The check's clock as the stand-in advances it: the check clicks at 1000 ms, and each frame reaches it `at` ms
  // from the click. The browser's own stamp, on the epoch's clock, is not read.
  const CLICK = 1000;
  let now = 0;
  const cast = (at, picture, scrollOffsetY) => {
    now = CLICK + at;
    listeners["Page.screencastFrame"]({
      data: png(castOf(picture, scrollOffsetY)).toString("base64"),
      metadata: {
        deviceWidth: 160,
        offsetTop: 0,
        scrollOffsetX: 0,
        scrollOffsetY,
        timestamp: Date.now() / 1000,
      },
      sessionId: at,
    });
  };
  const client = {
    on: (type, listener) => (listeners[type] = listener),
    send: async (method, params) => {
      sent.push(method);
      if (method !== "Page.startScreencast") return;
      assert.deepEqual(params, { format: "png", everyNthFrame: 1, maxWidth: 800, maxHeight: 500 });
      cast(-40, filmFrame(), 0);
    },
    detach: async () => sent.push("detach"),
  };
  const page = {
    createCDPSession: async () => client,
    $eval: async (selector, read) => {
      assert.equal(selector, "#film");
      return read({ getBoundingClientRect: () => ({ x: 20, y: 15, width: 80, height: 45 }) });
    },
    // The page scrolls down 10 px after the first frame, so the box rises in the cast.
    click: async (selector) => {
      assert.equal(selector, "#captions");
      cast(20, COVER, 10);
      cast(200, filmFrame(), 10);
    },
  };
  globalThis.window = { scrollX: 0, scrollY: 0 };
  globalThis.performance = { now: () => now };
  try {
    const watch = await watchScreen(page, coverSamples(COVER));
    // The film's frame came 40 ms before the click.
    now = CLICK;
    await watch.click("#captions");
    assert.deepEqual(await watch.stop(), { frames: 3, cover: [20], flat: [] });
    assert.deepEqual(sent, [
      "Page.startScreencast",
      "Page.screencastFrameAck",
      "Page.screencastFrameAck",
      "Page.screencastFrameAck",
      "Page.stopScreencast",
      "detach",
    ]);
  } finally {
    delete globalThis.window;
    globalThis.performance = realClock;
  }
});

/* A stand-in browser whose screencast stamps each frame `stamp(now)`, `now` being the check's Date.now() as the frame is
 * sent. Its page sends the film's frame when the screencast starts, as a still page does, and on the click a frame of
 * the cover and one of the film, and the chosen film, its paused viewing film without captions, then shows. Given a
 * `clock`, the page also moves the check's clock: the film's frame arrives at 960 ms, the cover's at 980, the film's
 * next at 1160, and the chosen film shows at 1210. */
function stampingBrowser(stamp, clock = null) {
  const listeners = {};
  const at = (ms) => clock && (clock.now = ms);
  const cast = (picture) =>
    listeners["Page.screencastFrame"]({
      data: png(castOf(picture, 0)).toString("base64"),
      metadata: {
        deviceWidth: 160,
        offsetTop: 0,
        scrollOffsetX: 0,
        scrollOffsetY: 0,
        timestamp: stamp(Date.now()) / 1000,
      },
      sessionId: 0,
    });
  const client = {
    on: (type, listener) => (listeners[type] = listener),
    send: async (method) => {
      if (method !== "Page.startScreencast") return;
      at(960);
      cast(filmFrame());
    },
    detach: async () => {},
  };
  const film = {
    currentSrc: "file:///delivery/zh/reel-zh-1080p-uncaptioned.mp4",
    currentTime: 12,
    paused: true,
    textTracks: [{ mode: "hidden" }],
    scrollIntoView: () => {},
    getBoundingClientRect: () => ({ x: 20, y: 15, width: 80, height: 45 }),
  };
  return {
    createCDPSession: async () => client,
    $eval: async (_, read) => read(film),
    click: async () => {
      at(980);
      cast(COVER);
      at(1160);
      cast(filmFrame(1));
    },
    waitForFunction: async () => at(1210),
  };
}

test("a switch is read by the order of its frames and its click, whatever time the browser stamps on them", async () => {
  // Chrome Headless Shell 158.0.8127.88 stamps its frames up to 11 ms ahead of the check's clock and 152.0.7977.30
  // up to 3.4 ms behind it; a stamp may also count from another origin, here the process's start.
  const stamps = {
    ahead: (now) => now + 8,
    behind: (now) => now - 1,
    elsewhere: () => performance.now(),
  };
  globalThis.window = { scrollX: 0, scrollY: 0 };
  try {
    for (const [name, stamp] of Object.entries(stamps)) {
      const page = stampingBrowser(stamp),
        watch = await watchScreen(page, coverSamples(COVER));
      await watch.click("#captions");
      const painted = await watch.stop();
      assert.equal(painted.unread, undefined, `${name}: the switch was not watched`);
      assert.deepEqual([painted.frames, painted.cover.length, painted.flat], [3, 1, []], name);
      assert.ok(Number.isInteger(painted.cover[0]) && painted.cover[0] >= 0, name);
    }
  } finally {
    delete globalThis.window;
  }
});

test("a watched switch clicks through its watch and is timed on the check's clock", async () => {
  // The captions control turns the captions off on the paused viewing film, on a browser that stamps ahead as 158
  // does; the stand-in moves the check's clock, so the switch's elapsed seconds and the cover's time are exact.
  const clock = { now: 0 },
    realClock = globalThis.performance;
  globalThis.window = { scrollX: 0, scrollY: 0 };
  globalThis.document = { getElementById: () => ({ getAttribute: () => "false" }) };
  globalThis.performance = { now: () => clock.now };
  try {
    const page = stampingBrowser((now) => now + 8, clock);
    const read = await watchedSwitch(
      page,
      "#captions",
      "-1080p-uncaptioned.mp4",
      false,
      coverSamples(COVER),
    );
    assert.deepEqual(read.painted, { frames: 3, cover: [20], flat: [] }, "what the switch painted");
    assert.equal(read.elapsed, 0.25, "the seconds from the click until the chosen film showed");
    assert.deepEqual(read, {
      from: 12,
      src: "reel-zh-1080p-uncaptioned.mp4",
      time: 12,
      paused: true,
      tracks: 1,
      mode: "hidden",
      captions: "false",
      elapsed: 0.25,
      painted: { frames: 3, cover: [20], flat: [] },
    });
  } finally {
    delete globalThis.window;
    delete globalThis.document;
    globalThis.performance = realClock;
  }
});

/* The sample film, below whose root `filmkit supply browser` installs the pinned browser build. */
const SAMPLE = fileURLToPath(new URL("../../examples/sample-film/", import.meta.url));

/* Run with the sample's root as the folder a check runs in, where the engine's checks find their browser. */
async function atSample(run) {
  const before = process.cwd();
  process.chdir(SAMPLE);
  try {
    return await run();
  } finally {
    process.chdir(before);
  }
}

/* The browser the engine's launcher chooses at the sample's root: FILM_CHROMIUM_PATH, or else the newest build supplied
 * below it, the pinned one where the supply placed it; and whether an executable stands there. */
const chosen = await atSample(browserPath).catch(() => null);
const supplied = await access(chosen, constants.X_OK)
  .then(() => true)
  .catch(() => false);
/* Why the guard does not run: the path FILM_CHROMIUM_PATH names, where it is set, or else the build the sample lacks. */
const absent = process.env.FILM_CHROMIUM_PATH
  ? `FILM_CHROMIUM_PATH names ${process.env.FILM_CHROMIUM_PATH}, where no browser executable stands`
  : "no browser build is supplied below the sample film; filmkit supply browser there supplies the pinned one";

/* A still page whose film, the stand-in's film frame at eight times its size below a spacer, moves its mark when the
 * captions control is clicked, as a player keeps its film on the screen through a switch. */
const STILL = `<body style="margin:0;background:#234"><div style="height:1200px"></div>
<div id="film" style="position:relative;width:640px;height:360px;background:rgb(${GROUND})">
<div id="mark" style="position:absolute;left:80px;top:80px;width:192px;height:120px;background:rgb(${INK})"></div>
</div><button id="captions">captions</button>
<script>document.getElementById("captions").onclick = () =>
  (document.getElementById("mark").style.left = "88px");</script></body>`;

test(
  "in the browser build supplied below the sample, each switch of a still page is read around its click",
  { skip: !supplied && absent },
  async (t) => {
    const browser = await atSample(() =>
      launchBrowser({ defaultViewport: { width: 1600, height: 1000, deviceScaleFactor: 1 } }),
    );
    const build = await browser.version();
    t.diagnostic(`the browser: ${build}, ${chosen}`);
    try {
      for (let n = 1; n <= 4; n++) {
        const page = await browser.newPage();
        await page.setContent(STILL);
        // As watchedSwitch does: the film scrolled into view, the watch started, the film read once more, the click.
        await page.$eval("#film", (film) => film.scrollIntoView({ block: "start" }));
        const watch = await watchScreen(page, coverSamples(COVER));
        await page.$eval("#film", (film) => film.offsetTop);
        await watch.click("#captions");
        await new Promise((resolve) => setTimeout(resolve, 300));
        const painted = await watch.stop();
        await page.close();
        assert.equal(
          painted.unread,
          undefined,
          `${build}, switch ${n}: the switch was not watched`,
        );
        assert.deepEqual([painted.cover, painted.flat], [[], []], `${build}, switch ${n}`);
      }
    } finally {
      await browser.close();
    }
  },
);
