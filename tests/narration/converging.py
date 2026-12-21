"""What the tests of a narration's convergence share: its thoughts, seeds, records and checks,
a stand-in for each take's clarity, and for the count of a settled edition the command, its
report and its one line of refusal.

The module loads the convergence and with it the speech runtime, so only the test modules
that are collected where that runtime loads import it; the fixtures that use it import it
when they are asked for (`conftest.py`: `studio`, `engine`).
"""

import contextlib
import io
import json

import pytest
from declaring import edition_values

import filmkit.film as film
import filmkit.narration.converge as narration_converge
import filmkit.narration.judgment as narration_judgment
import filmkit.repository as repository
from filmkit.graph import cli
from filmkit.production import Edition

RATE = 24000
THOUGHTS = ("First thought.", " Second thought.")
SEED = 1
# What the command's one line for an edition that the assembly refuses begins with.
REFUSED = "en: the settled narration is refused by the assembly: "


def seed_of(k: int) -> int:
    return SEED + k * narration_converge.STRIDE


def write_checks(code: str, records: list[dict], words) -> None:
    """Write the two checks' outputs of a receipt's recordings, the segment's words as placed."""
    paths = narration_converge.evidence_paths(code)
    rows = [
        {"id": record["id"], "wav_sha256": record["wav_sha256"], "path": record["path"]}
        for record in records
    ]
    items = [
        [{"text": text, "start_time": start, "end_time": end} for text, start, end in words(record)]
        for record in records
    ]
    aligned = [
        {**row, "text_sha256": record["text_sha256"], "items": placed}
        for row, record, placed in zip(rows, records, items, strict=True)
    ]
    repository.write(paths["alignment"], {"records": aligned})
    repository.write(paths["asr"], {"records": [{**row, "heard": ""} for row in rows]})


def placed(record: dict, *, gap: float = 0.0) -> list[tuple[str, float, float]]:
    """A segment's words, 0.4 s each from 0.15 s into each thought; `gap` parts the last two."""
    found = []
    for child in record["utterance_groups"]["records"]:
        start = child["start_sample"] / RATE + 0.15
        names = child["text"].replace(".", "").split()
        for number, word in enumerate(names):
            late = gap if number == len(names) - 1 and child["index"] == 2 else 0.0
            found.append((word, start + 0.4 * number + late, start + 0.4 * number + 0.4 + late))
    return found


def record_of(code: str = "en") -> dict:
    return repository.read(Edition(code).ear_first / narration_converge.RECORD)


def measured_of(code: str = "en") -> dict:
    """The measurement of the run that the edition's convergence record states."""
    return record_of(code)[narration_converge.MEASURED]


def unmeasured(record: dict) -> dict:
    """A convergence record without the measurement of its run, which differs from run to run."""
    return {key: value for key, value in record.items() if key != narration_converge.MEASURED}


def counts(capsys) -> dict:
    logged = [
        json.loads(line) for line in capsys.readouterr().err.splitlines() if line.startswith("{")
    ]
    return logged[-1]


def thought_of(index: int) -> dict:
    """A thought's record in the edition's receipt."""
    receipt = repository.read(narration_converge.evidence_paths("en")["receipt"])
    return receipt["records"][0]["utterance_groups"]["records"][index - 1]


def converge(*options: str) -> None:
    cli.main(["narrate", "--edition", "en", *options])


def refusal_lines(out: str) -> list[str]:
    """The lines of a refusal document on standard output: its title, then its evidence."""
    lines = out.splitlines()
    start = next(index for index, line in enumerate(lines) if line.startswith("{"))
    problem = json.loads("\n".join(lines[start:]))["problem"]
    evidence = problem["evidence"].splitlines() if problem["evidence"] else []
    return [*problem["title"].splitlines(), *evidence]


def refused_with(call) -> list[str]:
    """The lines of the refusal document that `call` writes on standard output, exiting 1."""
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        with pytest.raises(SystemExit) as error:
            call()
    assert error.value.code == 1
    return refusal_lines(out.getvalue())


def refused(*options: str) -> str:
    """The one line that the command is refused with."""
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        with pytest.raises(SystemExit) as error:
            converge(*options, "--json")
    assert error.value.code == 1
    title = json.loads(out.getvalue())["problem"]["title"]
    assert "\n" not in title
    return title


def clarity_by_take(monkeypatch, values: dict) -> None:
    """Declare an 18.0 dB floor and thought line, and read each take's clarity by its seed or
    its thought's place, `values` mapping either to dB, 18.4 for any other."""
    sound = film.FILM.sound.model_copy(update={"clarity_thought_margin_db": 0})
    floored = edition_values(
        narration_judgment.FILM, "clarity_minimum_db", {"zh": 18.0, "en": 18.0}
    )
    monkeypatch.setattr(narration_judgment, "FILM", floored.model_copy(update={"sound": sound}))

    def take_clarity(path, _lines):
        fields = path.stem.split("-")
        key = int(fields[-1]) if fields[0] == "26" else int(fields[0])
        value = values.get(key, 18.4)
        return {"cpp_db": value, "below_floor": value < 18.0}

    monkeypatch.setattr(narration_judgment, "take_clarity", take_clarity)
