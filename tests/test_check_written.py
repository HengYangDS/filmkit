"""`filmkit check`'s question `written` on the supplied copy of the sample: each source the engine
writes whole, each edition's script, cast and readings and the release record, held to the form the
engine writes it in (`filmkit.repository.serialized`); one in another form named once, with its
first line that differs, the declaration that keeps ETHOS's formatter from it and the command that
writes it back (design decision 3 of declare-the-sources-the-engine-writes)."""

import json
import os
import shlex
import subprocess
import sys

import pytest

import filmkit.check as check
import filmkit.delivery.release as release
import filmkit.repository as repository
from filmkit.delivery.reproduction import Release
from filmkit.graph import bindings, chain, opens
from filmkit.places import WRITTEN
from filmkit.production import CODES, Edition

# The sample's English readings as ETHOS's Prettier writes them: their `weak` list on one line,
# where the engine writes one item a line (design [S5], `readings-reformatted.diff`).
READINGS = Edition("en").places.readings
ONE_ITEM_A_LINE = '"weak": [\n          1,\n          3\n        ]'
PRETTIER = '"weak": [1, 3]'
# What a finding asks of a file in another form, after the first line that differs.
REMEDY = (
    "declare it in .config/checks/format-selection/policy.toml as docs/film-layout.md states, so "
    "that ETHOS's format gate leaves it, and write it back with python -m json.tool --indent 2 "
    "--no-ensure-ascii {path} {path}"
)
# A release record of both editions, as `filmkit release` writes one.
RECORD = Release.model_validate(
    {
        "version": "1.2.3",
        "editions": {
            code: {"soundtrack_sha256": "a" * 64, "stage_sha256": "b" * 64} for code in CODES
        },
        "sources": {Edition("zh").script: "c" * 64},
        "assets": [{"name": "sample.mp4", "bytes": 1, "sha256": "d" * 64}],
    }
)


# A form of the engine's and the ways a text can first differ from it that no other case meets: in
# its ending alone, at a line past the form's end, and on a line longer than a finding quotes.
FORM = repository.serialized({"text": "x" * 80})
ONE_LINE = json.dumps({"text": "x" * 80}) + "\n"


def findings(**found) -> dict:
    """The findings of a verdict in which only the questions named found anything."""
    return {**dict.fromkeys(check.QUESTIONS, []), **found}


def laid_out_by_prettier(copied) -> bytes:
    """Write the English readings of the copy as ETHOS's Prettier lays them out; the engine's
    bytes they held."""
    engine = (copied / READINGS).read_bytes()
    assert engine.decode().count(ONE_ITEM_A_LINE) == 1
    (copied / READINGS).write_bytes(engine.decode().replace(ONE_ITEM_A_LINE, PRETTIER).encode())
    return engine


def test_readings_in_another_layout_are_named_with_the_declaration_and_the_command(copied):
    laid_out_by_prettier(copied)
    verdict = check.asked(repository.ROOT, write=False)
    said = (
        f"{READINGS} stands in another form than the engine writes: from its line 7, "
        "'        \"weak\": [1, 3]', where the engine writes '        \"weak\": ['; "
        + REMEDY.format(path=READINGS)
    )
    assert verdict["findings"] == findings(written=[said])
    assert verdict["outcome"] == "refuse"


def test_the_command_a_finding_names_writes_the_engine_s_bytes_back(copied):
    engine = laid_out_by_prettier(copied)
    (said,) = check.asked(repository.ROOT, write=False)["findings"]["written"]
    command = shlex.split(said.rpartition(" write it back with ")[2])
    assert command[:3] == ["python", "-m", "json.tool"]
    subprocess.run([sys.executable, "-I", *command[1:]], cwd=copied, check=True, timeout=60)
    assert (copied / READINGS).read_bytes() == engine
    assert check.asked(repository.ROOT, write=False)["findings"] == findings()


def test_sources_as_the_engine_wrote_them_leave_nothing_to_name(copied):
    # `filmkit edit` writes each edition's script, cast and readings, and the binding of a
    # convergence's choices the cast, through `repository.write`; `filmkit release` writes the
    # record. The Chinese script holds characters outside ASCII, which the form keeps as such.
    written = [getattr(Edition(code).places, field) for code in CODES for field in WRITTEN]
    for path in (path for path in written if (copied / path).is_file()):
        repository.write(path, repository.read(path))
    repository.write_text(repository.RELEASE_RECORD, release.serialized(RECORD))
    assert "，" in (copied / Edition("zh").script).read_text(encoding="utf-8")
    assert check.asked(repository.ROOT, write=False)["findings"] == findings()


@pytest.mark.parametrize(
    ("text", "said"),
    [
        (FORM[:-1], "from its line 3, '}', where the engine writes '}\\n'"),
        (FORM.replace("\n", "\r\n"), "from its line 1, '{\\r', where the engine writes '{'"),
        (FORM + "\n", "from its line 4, '', where the engine writes no line"),
        (ONE_LINE, f"from its line 1, {ONE_LINE[:71] + '…'!r}, where the engine writes '{{'"),
    ],
    ids=["no-final-newline", "carriage-returns", "a-line-past-the-end", "a-line-cut"],
)
def test_the_first_line_that_differs_is_quoted_as_it_stands(text, said):
    assert check.first_difference(text, FORM) == said


@pytest.mark.parametrize(
    ("path", "text", "why"),
    [
        (repository.RELEASE_RECORD, "[]\n", "it holds no JSON object"),
        (repository.RELEASE_RECORD, "released\n", "Expecting value: line 1 column 1 (char 0)"),
        (Edition("zh").cast, "[]\n", "it holds no JSON object"),
    ],
    ids=["record-array", "record-not-json", "cast-array"],
)
def test_a_written_source_that_holds_no_object_is_named_once_with_why(copied, path, text, why):
    (copied / path).write_text(text, encoding="utf-8")
    verdict = check.asked(repository.ROOT, write=False)
    said = f"{path} cannot be read as the object the engine writes: {why}"
    assert verdict["findings"] == findings(written=[said])


def test_an_edition_s_source_that_does_not_parse_is_the_loader_s_alone(copied):
    (copied / READINGS).write_text("{\n", encoding="utf-8")
    found = check.asked(repository.ROOT, write=False)["findings"]
    assert found["written"] == []
    (named,) = found["declaration"]
    assert named.startswith(f"{READINGS} cannot be read: ")


def test_the_check_reads_the_release_record_aside_and_binds_it_not(copied, tmp_path):
    # `filmkit release` writes the record after the check it runs: bound as an input, it would
    # leave the check stale after every release. The check's run reads it aside, which the check
    # of each run's opens reports, and names what it binds as before.
    repository.write_text(repository.RELEASE_RECORD, release.serialized(RECORD))
    log = tmp_path / "opens.jsonl"
    environment = {
        **os.environ,
        repository.ROOT_VARIABLE: str(copied),
        opens.VARIABLE: str(log),
        opens.NODE: "check",
    }
    code = "import filmkit.check as c, filmkit.repository as r; print(c.written(r.ROOT))"
    ran = subprocess.run(
        [sys.executable, "-I", "-B", "-c", code],
        env=environment,
        cwd=copied,
        capture_output=True,
        text=True,
        timeout=60,
        check=True,
    )
    assert ran.stdout == "[]\n"
    report = opens.check(log)
    assert (report.findings, report.seen) == ([], {"check"})
    assert report.exempted[f"aside: {chain.ASIDE['check'][0]}"] == {"check"}
    bound = {str(place) for place in bindings.checked(None).values()}
    assert str(copied / repository.RELEASE_RECORD) not in bound
