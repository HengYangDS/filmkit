"""The Screen Surface contract (OpenSpec Change conform-to-the-screen-surface): one presentation
module writes the machine document, the human frame and the structured logs, and the exit status
tells success from failure."""

import json
import unicodedata

import pytest

from filmkit import surface

ESCAPE = "\x1b"


def cells(text: str) -> int:
    return sum(2 if unicodedata.east_asian_width(char) in ("W", "F") else 1 for char in text)


def test_a_document_opens_with_schema_version_then_ok_in_declared_order(capsys):
    surface.document({"edition": "en", "seconds": 1.5})
    out = capsys.readouterr().out
    assert out == (
        '{\n  "schema_version": 1,\n  "ok": true,\n  "edition": "en",\n  "seconds": 1.5\n}\n'
    )


def test_a_closed_verdict_is_the_outcome_in_place_of_ok(capsys):
    surface.document({"verdict": "pass", "frames_checked": 3})
    out = capsys.readouterr().out
    assert out == '{\n  "schema_version": 1,\n  "verdict": "pass",\n  "frames_checked": 3\n}\n'


def test_a_document_refuses_the_header_keys_from_its_caller():
    for field in ("schema_version", "ok"):
        with pytest.raises(ValueError):
            surface.document({field: 1, "edition": "en"})


def test_a_refusal_is_one_problem_document_and_its_frame(capsys):
    refusal = surface.Problem(
        title="no film is declared",
        evidence="film.toml is absent",
        impact="nothing was built",
        fix="filmkit adopt",
    )
    with pytest.raises(SystemExit) as stopped:
        surface.problem(refusal, as_json=True)
    assert stopped.value.code == 1
    captured = capsys.readouterr()
    assert json.loads(captured.out) == {
        "schema_version": 1,
        "ok": False,
        "problem": {
            "title": "no film is declared",
            "evidence": "film.toml is absent",
            "impact": "nothing was built",
            "fix": "filmkit adopt",
        },
    }
    assert captured.out.endswith("\n")
    lines = captured.err.splitlines()
    assert lines[0] == "filmkit: refused"
    assert any("no film is declared" in line for line in lines)
    assert any("film.toml is absent" in line for line in lines)
    assert any("nothing was built" in line for line in lines)
    assert any("filmkit adopt" in line for line in lines)


def test_a_problem_without_json_leaves_standard_output_empty(capsys):
    with pytest.raises(SystemExit) as stopped:
        surface.problem(surface.Problem("refused"), status=2)
    assert stopped.value.code == 2
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err.splitlines()[0] == "filmkit: refused"


def test_frame_rows_align_in_one_label_column_and_wrap_without_loss(monkeypatch, capsys):
    monkeypatch.setenv("COLUMNS", "40")
    value = " ".join(f"word{n}" for n in range(1, 16))
    surface.frame(
        "filmkit plan",
        "ok",
        rows=[("edition", "en"), ("findings", value)],
        reasons=["two tools are absent"],
        next_step="filmkit supply",
    )
    lines = capsys.readouterr().out.splitlines()
    assert lines[0] == "filmkit plan: ok"
    edition = next(line for line in lines if line.startswith("  edition"))
    column = edition.index("en")
    findings = lines[lines.index(edition) + 1]
    assert findings[:column].rstrip().endswith("findings") and findings[column] != " "
    body = []
    for line in lines[lines.index(findings) :]:
        if line.strip().startswith("why"):
            break
        body.append(line[column:])
    assert " ".join(part.strip() for part in body).split() == value.split()
    assert all(cells(line) <= 40 for line in lines)
    assert any(line.strip().startswith("why") and "two tools are absent" in line for line in lines)
    assert any(line.strip().startswith("next") and "filmkit supply" in line for line in lines)


def test_frame_keeps_a_label_column_of_at_least_nine_cells(monkeypatch, capsys):
    monkeypatch.setenv("COLUMNS", "40")
    surface.frame("filmkit plan", "ok", rows=[("a", "b")])
    lines = capsys.readouterr().out.splitlines()
    assert lines[1] == "  a" + " " * 8 + "b"


def test_frame_wraps_east_asian_wide_text_to_display_width(monkeypatch, capsys):
    monkeypatch.setenv("COLUMNS", "20")
    text = "这是一段很长的中文说明文字需要按显示宽度换行并且一个字符都不能丢"
    surface.frame("filmkit review", "held", rows=[("说明", text)])
    lines = capsys.readouterr().out.splitlines()
    assert all(cells(line) <= 20 for line in lines)
    row = next(line for line in lines[1:] if line.strip().startswith("说明"))
    column = row.index(text[0])
    first = row[column:]
    rest = [line.strip() for line in lines[lines.index(row) + 1 :] if line.strip()]
    assert first + "".join(rest) == text


def test_non_terminal_frame_has_no_ansi_escape(monkeypatch, capsys):
    monkeypatch.delenv("NO_COLOR", raising=False)
    monkeypatch.setenv("TERM", "xterm-256color")
    surface.frame("filmkit adopt", "pass", rows=[("film", "sample")])
    assert ESCAPE not in capsys.readouterr().out


class _Terminal:
    def __init__(self):
        self.text = ""

    def isatty(self):
        return True

    def write(self, text):
        self.text += text

    def flush(self):
        pass


def test_colour_only_on_a_terminal_without_no_color_and_not_dumb(monkeypatch):
    monkeypatch.delenv("COLUMNS", raising=False)
    monkeypatch.delenv("NO_COLOR", raising=False)
    monkeypatch.setenv("TERM", "xterm-256color")
    terminal = _Terminal()
    surface.frame("filmkit adopt", "pass", rows=[("film", "sample")], stream=terminal)
    assert ESCAPE in terminal.text
    monkeypatch.setenv("NO_COLOR", "1")
    plain = _Terminal()
    surface.frame("filmkit adopt", "pass", rows=[("film", "sample")], stream=plain)
    assert ESCAPE not in plain.text
    monkeypatch.delenv("NO_COLOR")
    monkeypatch.setenv("TERM", "dumb")
    dumb = _Terminal()
    surface.frame("filmkit adopt", "refused", rows=[], stream=dumb)
    assert ESCAPE not in dumb.text


def test_a_waiting_frame_says_it_waits_for_a_person(monkeypatch, capsys):
    monkeypatch.setenv("COLUMNS", "80")
    surface.frame("filmkit review", "waiting", waiting="the owner listens to three takes")
    out = capsys.readouterr().out
    assert "waiting" in out and "the owner listens to three takes" in out


def test_logs_are_one_json_object_per_line_when_stderr_is_not_a_terminal(monkeypatch, capsys):
    monkeypatch.delenv("LOG_FORMAT", raising=False)
    surface.log("step.done", edition="en", seconds=1.2)
    err = capsys.readouterr().err
    (line,) = err.splitlines()
    record = json.loads(line)
    assert list(record)[:3] == ["time", "level", "event"]
    assert record["level"] == "info"
    assert record["event"] == "step.done"
    assert record["edition"] == "en"
    assert record["seconds"] == 1.2


def test_log_format_human_gives_the_human_record(monkeypatch, capsys):
    monkeypatch.setenv("LOG_FORMAT", "human")
    surface.log("step.done", edition="en", seconds=1.2)
    assert capsys.readouterr().err == "filmkit info step.done edition=en seconds=1.2\n"


def test_debug_is_off_unless_filkit_log_level_asks(monkeypatch, capsys):
    monkeypatch.setenv("LOG_FORMAT", "json")
    monkeypatch.delenv("FILMKIT_LOG_LEVEL", raising=False)
    surface.log("detail", level="debug", count=1)
    assert capsys.readouterr().err == ""
    monkeypatch.setenv("FILMKIT_LOG_LEVEL", "debug")
    surface.log("detail", level="debug", count=1)
    record = json.loads(capsys.readouterr().err)
    assert record["level"] == "debug" and record["event"] == "detail"


def test_logs_never_touch_standard_output(monkeypatch, capsys):
    monkeypatch.delenv("LOG_FORMAT", raising=False)
    surface.log("step.done", edition="en")
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err


def test_tool_turns_a_refusal_message_into_a_problem_document(capsys):
    def main():
        raise SystemExit("alignment refused: no words")

    with pytest.raises(SystemExit) as stopped:
        surface.tool(main, "alignment")
    assert stopped.value.code == 1
    captured = capsys.readouterr()
    document = json.loads(captured.out)
    assert document["schema_version"] == 1
    assert document["ok"] is False
    assert document["problem"]["title"] == "alignment refused: no words"
    assert "alignment: refused" in captured.err


def test_tool_keeps_the_status_of_a_main_that_returns_or_exits():
    with pytest.raises(SystemExit) as stopped:
        surface.tool(lambda: 2, "alignment")
    assert stopped.value.code == 2
    with pytest.raises(SystemExit) as stopped:
        surface.tool(lambda: None, "alignment")
    assert stopped.value.code == 0


def test_text_writes_the_product_unchanged(capsys):
    surface.text("const x = 1;\n")
    assert capsys.readouterr().out == "const x = 1;\n"
