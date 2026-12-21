/** The Screen Surface contract for the Node tools (OpenSpec Change conform-to-the-screen-surface):
 * the one module that writes their standard output and standard error.
 *
 * `document` writes the machine document (one JSON object, two-space indent, `schema_version` then
 * `ok` or a closed `verdict`), `frame` the human frame, `problem` a refusal as its problem document
 * and frame, `text` a product stream that is not a document, and `log` a structured record on
 * standard error: human on a terminal, one JSON object per line otherwise, `LOG_FORMAT` overriding. */

export const SCHEMA_VERSION = 1;

const LEVELS = new Set(["debug", "info", "warn", "error"]);
const STATE_COLOURS = {
  pass: "32",
  ok: "32",
  done: "32",
  refused: "31",
  fail: "31",
  failed: "31",
  held: "33",
  waiting: "33",
};

function isatty(stream) {
  return Boolean(stream?.isTTY);
}

function coloured(stream) {
  return isatty(stream) && !process.env.NO_COLOR && process.env.TERM !== "dumb";
}

function width(stream) {
  if (isatty(stream) && stream.columns > 0) return stream.columns;
  const declared = process.env.COLUMNS ?? "";
  if (/^[0-9]+$/.test(declared) && Number(declared) > 0) return Number(declared);
  return 80;
}

const WIDE =
  /[\u1100-\u115f\u2e80-\u303e\u3041-\u33ff\u3400-\u4dbf\u4e00-\u9fff\ua000-\ua4cf\uac00-\ud7a3\uf900-\ufaff\ufe30-\ufe4f\uff00-\uff60\uffe0-\uffe6]|[\u{20000}-\u{3fffd}]/u;

function wide(char) {
  return WIDE.test(char);
}

function cells(text) {
  let total = 0;
  for (const char of text) total += wide(char) ? 2 : 1;
  return total;
}

function wrap(text, room) {
  const tokens = [];
  for (const char of text) {
    const last = tokens.at(-1);
    if (/\s/.test(char)) {
      if (last?.space) last.text += char;
      else tokens.push({ text: char, space: true });
    } else if (!wide(char) && last && !last.space && !wide(last.text.at(-1))) {
      last.text += char;
    } else {
      tokens.push({ text: char, space: false });
    }
  }
  const lines = [];
  let line = "";
  let used = 0;
  for (const token of tokens) {
    if (token.space) {
      if (line && used + 1 <= room) {
        line += " ";
        used += 1;
      } else if (line) {
        lines.push(line);
        line = "";
        used = 0;
      }
      continue;
    }
    const size = cells(token.text);
    if (used + size <= room) {
      line += token.text;
      used += size;
      continue;
    }
    if (line) {
      lines.push(line);
      line = "";
      used = 0;
    }
    if (size <= room) {
      line = token.text;
      used = size;
      continue;
    }
    for (const char of token.text) {
      const charSize = cells(char);
      if (used + charSize > room && line) {
        lines.push(line);
        line = "";
        used = 0;
      }
      line += char;
      used += charSize;
    }
  }
  if (line || lines.length === 0) lines.push(line);
  return lines;
}

function frameText(command, state, rows, reasons, nextStep, waiting, stream) {
  const labels = rows.map(([label]) => label);
  labels.push(...reasons.map(() => "why"));
  if (waiting) labels.push("waiting");
  if (nextStep) labels.push("next");
  const column = Math.max(Math.max(0, ...labels.map((label) => cells(label))) + 2, 9);
  const indent = "  ";
  const room = Math.max(width(stream) - indent.length - column, 1);
  let title = `${command}: ${state}`;
  if (coloured(stream)) {
    const code = STATE_COLOURS[state];
    title = `\x1b[1m${command}\x1b[0m: ${code ? `\x1b[${code}m${state}\x1b[0m` : state}`;
  }
  const lines = [title];
  const pad = indent + " ".repeat(column);
  const add = (label, value) => {
    const chunks = wrap(String(value), room);
    lines.push(`${indent}${label}${" ".repeat(column - cells(label))}${chunks[0]}`);
    for (const chunk of chunks.slice(1)) lines.push(pad + chunk);
  };
  for (const [label, value] of rows) add(label, value);
  for (const reason of reasons) add("why", reason);
  if (waiting) add("waiting", waiting);
  if (nextStep) add("next", nextStep);
  return lines.join("\n") + "\n";
}

export function document(fields, { ok = true } = {}) {
  for (const reserved of ["schema_version", "ok"]) {
    if (reserved in fields) throw new Error(`a document's caller does not name ${reserved}`);
  }
  let head;
  let rest;
  if ("verdict" in fields) {
    if (ok !== true) throw new Error("a document carries a verdict or ok, not both");
    const { verdict, ...others } = fields;
    head = { schema_version: SCHEMA_VERSION, verdict };
    rest = others;
  } else {
    head = { schema_version: SCHEMA_VERSION, ok: Boolean(ok) };
    rest = fields;
  }
  process.stdout.write(JSON.stringify({ ...head, ...rest }, null, 2) + "\n");
}

export function frame(
  command,
  state,
  { rows = [], reasons = [], nextStep, waiting, stream = process.stdout } = {},
) {
  stream.write(frameText(command, state, rows, reasons, nextStep, waiting, stream));
}

export function problem(refusal, { command = "filmkit", status = 1 } = {}) {
  const { title = "", evidence = "", impact = "", fix = "" } = refusal;
  const rows = [["problem", title]];
  if (evidence) {
    const lines = String(evidence).split(/\r\n|\r|\n/);
    if (lines.at(-1) === "") lines.pop();
    lines.forEach((line, at) => rows.push([at === 0 ? "evidence" : "", line]));
  }
  if (impact) rows.push(["impact", impact]);
  if (fix) rows.push(["fix", fix]);
  process.stderr.write(
    frameText(command, "refused", rows, [], undefined, undefined, process.stderr),
  );
  process.stdout.write(
    JSON.stringify(
      { schema_version: SCHEMA_VERSION, ok: false, problem: { title, evidence, impact, fix } },
      null,
      2,
    ) + "\n",
  );
  return status;
}

export function text(value, stream = process.stdout) {
  stream.write(value);
}

function shown(value) {
  return typeof value === "string" && value && !/\s/.test(value) ? value : JSON.stringify(value);
}

export function exit(status = 0) {
  // Flush both streams, then end the process by its status, whatever a failed render left running.
  let pending = 2;
  const done = () => {
    if (--pending === 0) process.exit(status);
  };
  process.stdout.write("", done);
  process.stderr.write("", done);
}

export function log(event, attributes = {}, level = "info") {
  if (!LEVELS.has(level)) throw new Error(`unknown log level ${level}`);
  if (level === "debug" && process.env.FILMKIT_LOG_LEVEL !== "debug") return;
  const mode = process.env.LOG_FORMAT || (isatty(process.stderr) ? "human" : "json");
  if (mode === "human") {
    const parts = [`filmkit ${level} ${event}`];
    for (const [key, value] of Object.entries(attributes)) parts.push(`${key}=${shown(value)}`);
    process.stderr.write(parts.join(" ") + "\n");
    return;
  }
  const record = { time: new Date().toISOString(), level, event, ...attributes };
  process.stderr.write(JSON.stringify(record) + "\n");
}
