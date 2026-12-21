"""The Screen Surface contract (OpenSpec Change conform-to-the-screen-surface): the one module that
writes filmkit's standard output and standard error.

A command result is one value with two renderings: `document` writes the machine document (one
JSON object, two-space indent, `schema_version` then `ok` or a closed `verdict`) and `frame`
writes the human frame (command and state first, labelled rows aligned in one column and wrapped
to the display width, then reasons, then the next command). A refusal is one `Problem`, written to
standard error as a frame and, under `--json`, to standard output as the refusal document. `log`
writes structured records to standard error through `logging`, configured once here: human on a
terminal, one JSON object per line otherwise, `LOG_FORMAT` overriding. `say` writes a command's
last line to standard error when it is ending and flushes standard output without waiting for a
reader."""

from __future__ import annotations

import contextlib
import json
import logging
import os
import select
import stat
import sys
import unicodedata
from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, NoReturn, TextIO

SCHEMA_VERSION = 1

_LEVELS = {
    "debug": logging.DEBUG,
    "info": logging.INFO,
    "warn": logging.WARNING,
    "error": logging.ERROR,
}
_LEVEL_NAMES = {
    logging.DEBUG: "debug",
    logging.INFO: "info",
    logging.WARNING: "warn",
    logging.ERROR: "error",
}
_STATE_COLOURS = {
    "pass": "32",
    "ok": "32",
    "done": "32",
    "refused": "31",
    "fail": "31",
    "failed": "31",
    "held": "33",
    "waiting": "33",
}


@dataclass(frozen=True)
class Problem:
    """One refusal: what went wrong, the evidence, its impact, and the fix."""

    title: str
    evidence: str = ""
    impact: str = ""
    fix: str = ""

    def document(self) -> dict[str, Any]:
        return {
            "schema_version": SCHEMA_VERSION,
            "ok": False,
            "problem": {
                "title": self.title,
                "evidence": self.evidence,
                "impact": self.impact,
                "fix": self.fix,
            },
        }


def document(fields: Mapping[str, Any], *, ok: bool = True, stream: TextIO | None = None) -> None:
    """Write one machine document: `schema_version`, then `ok` or the closed `verdict`, then the
    caller's fields in declared order."""
    for reserved in ("schema_version", "ok"):
        if reserved in fields:
            raise ValueError(f"a document's caller does not name {reserved!r}")
    if "verdict" in fields:
        if ok is not True:
            raise ValueError("a document carries a verdict or ok, not both")
        head = {"schema_version": SCHEMA_VERSION, "verdict": fields["verdict"]}
        rest = {key: value for key, value in fields.items() if key != "verdict"}
    else:
        head = {"schema_version": SCHEMA_VERSION, "ok": bool(ok)}
        rest = dict(fields)
    payload = json.dumps({**head, **rest}, indent=2, ensure_ascii=False) + "\n"
    (stream or sys.stdout).write(payload)


def frame(
    command: str,
    state: str,
    *,
    rows: Iterable[tuple[str, Any]] = (),
    reasons: Iterable[Any] = (),
    next_step: Any = None,
    waiting: Any = None,
    stream: TextIO | None = None,
) -> None:
    """Write the human frame: command and state, labelled rows, reasons, waiting, next."""
    out = stream or sys.stdout
    coloured = _coloured(out)
    width = _width(out)
    row_list = [(label, str(value)) for label, value in rows]
    labels = [label for label, _ in row_list]
    reason_list = [str(reason) for reason in reasons]
    labels += ["why"] * len(reason_list)
    if waiting:
        labels.append("waiting")
    if next_step:
        labels.append("next")
    column = max(max([_cells(label) for label in labels] + [0]) + 2, 9)
    indent = "  "
    available = max(width - len(indent) - column, 1)
    lines = [_title(command, state, coloured)]
    pad = indent + " " * column

    def add(label: str, value: str) -> None:
        chunks = _wrap(value, available)
        lines.append(f"{indent}{label}{' ' * (column - _cells(label))}{chunks[0]}")
        lines.extend(pad + chunk for chunk in chunks[1:])

    for label, value in row_list:
        add(label, value)
    for reason in reason_list:
        add("why", reason)
    if waiting:
        add("waiting", str(waiting))
    if next_step:
        add("next", str(next_step))
    out.write("\n".join(lines) + "\n")


def problem(
    refusal: Problem, *, command: str = "filmkit", as_json: bool = False, status: int = 1
) -> NoReturn:
    """Write a refusal as the problem frame on standard error, and under `--json` as the refusal
    document on standard output, then end the process with `status`."""
    rows = [("problem", refusal.title)]
    for at, line in enumerate(refusal.evidence.splitlines()):
        rows.append(("evidence" if at == 0 else "", line))
    if refusal.impact:
        rows.append(("impact", refusal.impact))
    if refusal.fix:
        rows.append(("fix", refusal.fix))
    frame(command, "refused", rows=rows, stream=sys.stderr)
    if as_json:
        sys.stdout.write(json.dumps(refusal.document(), indent=2, ensure_ascii=False) + "\n")
    raise SystemExit(status)


def text(value: str, *, stream: TextIO | None = None) -> None:
    """Write a product stream that is not a document, such as a composed script."""
    (stream or sys.stdout).write(value)


# Seconds a command's last line waits for a stream that takes no write, before it is dropped.
SAY_SECONDS = 1


def _takes_a_write(stream: object) -> bool:
    """Whether a stream's descriptor takes a write within `SAY_SECONDS`. A stream that has no
    descriptor, or whose descriptor cannot be asked, is written as it is."""
    try:
        return bool(select.select([], [stream.fileno()], [], SAY_SECONDS)[1])
    except OSError, ValueError, AttributeError:
        return True


def _waiting_pipe(stream: object) -> int | None:
    """The descriptor of a stream that is a pipe or a socket and waits on a write it has no
    room for; None for a stream of another kind, for one that does not wait, and for one that
    has no descriptor or whose descriptor cannot be asked."""
    try:
        descriptor = stream.fileno()
        mode = os.fstat(descriptor).st_mode
        waits = (stat.S_ISFIFO(mode) or stat.S_ISSOCK(mode)) and os.get_blocking(descriptor)
    except OSError, ValueError, AttributeError:
        return None
    return descriptor if waits else None


def say(line: str) -> None:
    """Write a command's last line to standard error and flush what standard output holds,
    without waiting for a reader: the command is ending. A
    stream the command was started without is passed over. A stream that takes no write within
    `SAY_SECONDS`, as a full pipe that nobody reads, or that cannot be written, as one on a
    terminal that has hung up, is pointed at the null device, so that what it still holds
    drains there, and the flush that the interpreter makes of the stream at exit (which a
    command ended by a signal skips: `leave` ends it by `os._exit`) neither waits nor fails and
    changes the exit status; the line to such a stream is dropped. A pipe or a socket is written
    without waiting, and set to wait again at once, since the setting is shared with whoever
    else holds it: one with less room than the stream holds takes what fits, and the rest is
    dropped the same way. One case remains: a stream of another kind that takes a write and has
    less room than it holds waits."""
    for stream, text in ((sys.stderr, f"{line}\n"), (sys.stdout, "")):
        if stream is None:
            continue
        try:
            if not _takes_a_write(stream):
                raise BlockingIOError
            pipe = _waiting_pipe(stream)
            if pipe is not None:
                os.set_blocking(pipe, False)
            try:
                stream.write(text)
                stream.flush()
            finally:
                if pipe is not None:
                    os.set_blocking(pipe, True)
        except OSError, ValueError:
            with contextlib.suppress(OSError, ValueError, AttributeError):
                descriptor = stream.fileno()
                null = os.open(os.devnull, os.O_WRONLY)
                # Where the stream's own descriptor was closed, the null device was given its
                # number and is the stream's by that; closing it would close the stream again.
                if null != descriptor:
                    try:
                        os.dup2(null, descriptor)
                    finally:
                        os.close(null)
                stream.flush()


def tool(main: Callable[[], Any], name: str) -> NoReturn:
    """Run an engine tool: a `SystemExit` carrying a message becomes a refusal document on standard
    output and its frame on standard error, with status 1; every other status is kept."""
    try:
        result = main()
    except SystemExit as stopped:
        if isinstance(stopped.code, str):
            problem(Problem(title=stopped.code), command=name, as_json=True, status=1)
        raise SystemExit(0 if stopped.code is None else stopped.code)
    raise SystemExit(0 if result is None else result)


def log(event: str, *, level: str = "info", **attributes: Any) -> None:
    """Write one diagnostic record on standard error."""
    if level not in _LEVELS:
        raise ValueError(f"unknown log level {level!r}")
    if level == "debug" and os.environ.get("FILMKIT_LOG_LEVEL") != "debug":
        return
    _LOGGER.log(_LEVELS[level], event, extra={"event": event, "attributes": attributes})


class _StderrHandler(logging.Handler):
    def emit(self, record: logging.LogRecord) -> None:
        try:
            sys.stderr.write(self.format(record) + "\n")
        except OSError:
            pass


class _RecordFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        level = _LEVEL_NAMES.get(record.levelno, record.levelname.lower())
        event = getattr(record, "event", record.getMessage())
        attributes = getattr(record, "attributes", {}) or {}
        mode = os.environ.get("LOG_FORMAT") or ("human" if _isatty(sys.stderr) else "json")
        if mode == "human":
            parts = [f"filmkit {level} {event}"]
            parts += [f"{key}={_shown(value)}" for key, value in attributes.items()]
            return " ".join(parts)
        payload = {
            "time": datetime.now(timezone.utc)
            .isoformat(timespec="milliseconds")
            .replace("+00:00", "Z"),
            "level": level,
            "event": event,
            **attributes,
        }
        return json.dumps(payload, ensure_ascii=False, default=str, separators=(",", ":"))


_LOGGER = logging.getLogger("filmkit")
_LOGGER.propagate = False
_LOGGER.setLevel(logging.DEBUG)
if not any(isinstance(handler, _StderrHandler) for handler in _LOGGER.handlers):
    _handler = _StderrHandler()
    _handler.setFormatter(_RecordFormatter())
    _LOGGER.addHandler(_handler)


def _isatty(stream: TextIO) -> bool:
    try:
        return bool(stream.isatty())
    except AttributeError, ValueError, OSError:
        return False


def _coloured(stream: TextIO) -> bool:
    return _isatty(stream) and not os.environ.get("NO_COLOR") and os.environ.get("TERM") != "dumb"


def _width(stream: TextIO) -> int:
    if _isatty(stream):
        try:
            columns = os.get_terminal_size(stream.fileno()).columns
        except AttributeError, ValueError, OSError:
            columns = 0
        if columns > 0:
            return columns
    declared = os.environ.get("COLUMNS", "")
    if declared.isdigit() and int(declared) > 0:
        return int(declared)
    return 80


def _title(command: str, state: str, coloured: bool) -> str:
    if not coloured:
        return f"{command}: {state}"
    code = _STATE_COLOURS.get(state)
    shown = f"\x1b[{code}m{state}\x1b[0m" if code else state
    return f"\x1b[1m{command}\x1b[0m: {shown}"


def _wide(char: str) -> bool:
    return unicodedata.east_asian_width(char) in ("W", "F")


def _cells(text: str) -> int:
    return sum(2 if _wide(char) else 1 for char in text)


def _wrap(text: str, width: int) -> list[str]:
    """Break text to lines of at most `width` cells, at spaces and between wide characters, never
    dropping a character."""
    tokens: list[tuple[str, bool]] = []
    for char in text:
        wide = _wide(char)
        if char.isspace():
            if tokens and tokens[-1][1]:
                tokens[-1] = (tokens[-1][0] + char, True)
            else:
                tokens.append((char, True))
        elif not wide and tokens and not tokens[-1][1] and not _wide(tokens[-1][0][-1]):
            tokens[-1] = (tokens[-1][0] + char, False)
        else:
            tokens.append((char, False))
    lines: list[str] = []
    line = ""
    used = 0
    for token, space in tokens:
        if space:
            if line and used + 1 <= width:
                line += " "
                used += 1
            elif line:
                lines.append(line)
                line = ""
                used = 0
            continue
        size = _cells(token)
        if used + size <= width:
            line += token
            used += size
            continue
        if line:
            lines.append(line)
            line = ""
            used = 0
        if size <= width:
            line = token
            used = size
            continue
        for char in token:
            char_size = _cells(char)
            if used + char_size > width and line:
                lines.append(line)
                line = ""
                used = 0
            line += char
            used += char_size
    if line or not lines:
        lines.append(line)
    return lines


def _shown(value: Any) -> str:
    if isinstance(value, str):
        return (
            value
            if value and not any(char.isspace() for char in value)
            else json.dumps(value, ensure_ascii=False)
        )
    return json.dumps(value, ensure_ascii=False, default=str)
