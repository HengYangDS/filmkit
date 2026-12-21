/** Exercise the Screen Surface module the Node tools share: one JSON document on standard output,
 * a refusal as a problem document and frame, and structured log lines on standard error. */
import test from "node:test";
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";

const MODULE = fileURLToPath(new URL("../src/filmkit/surface.mjs", import.meta.url));

function ran(body, env = {}) {
  const code = `import * as surface from ${JSON.stringify(MODULE)};\n${body}`;
  const done = spawnSync(process.execPath, ["--input-type=module", "-e", code], {
    encoding: "utf8",
    env: { ...process.env, LOG_FORMAT: "", FILMKIT_LOG_LEVEL: "", ...env },
  });
  return { status: done.status, out: done.stdout, err: done.stderr };
}

test("a document opens with schema_version then ok and keeps declared order", () => {
  const { status, out } = ran('surface.document({ frames_checked: 3, verdict: "pass" });');
  assert.equal(status, 0);
  assert.equal(out, '{\n  "schema_version": 1,\n  "verdict": "pass",\n  "frames_checked": 3\n}\n');
});

test("a document without a verdict carries ok true", () => {
  const { out } = ran("surface.document({ pages: [1, 2] });");
  assert.equal(
    out,
    '{\n  "schema_version": 1,\n  "ok": true,\n  "pages": [\n    1,\n    2\n  ]\n}\n',
  );
});

test("a refusal is one problem document and its frame", () => {
  const { status, out, err } = ran(
    'process.exit(surface.problem({ title: "player refused", evidence: "page 2", impact: "no check", fix: "fix page 2" }, { command: "player-check" }));',
  );
  assert.equal(status, 1);
  assert.deepEqual(JSON.parse(out), {
    schema_version: 1,
    ok: false,
    problem: { title: "player refused", evidence: "page 2", impact: "no check", fix: "fix page 2" },
  });
  assert.match(err, /player-check: refused/);
  assert.match(err, /player refused/);
  assert.match(err, /fix page 2/);
});

test("a frame keeps a label column of at least nine cells", () => {
  const { out } = ran('surface.frame("filmkit plan", "ok", { rows: [["a", "b"]] });');
  assert.equal(out, "filmkit plan: ok\n  a        b\n");
});

test("a refusal's evidence keeps its line breaks in the frame", () => {
  const { err } = ran(
    'process.exit(surface.problem({ title: "player refused", evidence: "first\\nsecond\\n", impact: "no check", fix: "fix page 2" }, { command: "player-check" }));',
  );
  const lines = err.split("\n");
  assert.equal(lines[1], "  problem   player refused");
  assert.equal(lines[2], "  evidence  first");
  assert.equal(lines[3], "            second");
  assert.equal(lines[4], "  impact    no check");
});

test("logs are json lines on standard error when it is not a terminal", () => {
  const { out, err } = ran('surface.log("step.done", { edition: "en", seconds: 1.2 });');
  assert.equal(out, "");
  const lines = err.trim().split("\n");
  assert.equal(lines.length, 1);
  const record = JSON.parse(lines[0]);
  assert.deepEqual(Object.keys(record).slice(0, 3), ["time", "level", "event"]);
  assert.equal(record.level, "info");
  assert.equal(record.event, "step.done");
  assert.equal(record.edition, "en");
  assert.equal(record.seconds, 1.2);
});

test("LOG_FORMAT=human gives the human record", () => {
  const { err } = ran('surface.log("step.done", { edition: "en", seconds: 1.2 });', {
    LOG_FORMAT: "human",
  });
  assert.equal(err, "filmkit info step.done edition=en seconds=1.2\n");
});

test("debug is off unless FILMKIT_LOG_LEVEL asks", () => {
  const off = ran('surface.log("detail", { count: 1 }, "debug");', { LOG_FORMAT: "json" });
  assert.equal(off.err, "");
  const on = ran('surface.log("detail", { count: 1 }, "debug");', {
    LOG_FORMAT: "json",
    FILMKIT_LOG_LEVEL: "debug",
  });
  assert.equal(JSON.parse(on.err).level, "debug");
});

test("text writes the product unchanged", () => {
  const { out } = ran('surface.text("const x = 1;\\n");');
  assert.equal(out, "const x = 1;\n");
});
