"""A retake is compared on the soundtrack with the previous edition's take (decision 7 of
decide-before-heavy-work)."""

import json

import numpy as np
import pytest
from pydantic import ValidationError

import filmkit.repository as repository
import filmkit.soundtrack.clarity as clarity
import filmkit.soundtrack.gates as sound_gates
from filmkit.film import FILM, Sound
from filmkit.production import Edition
from filmkit.soundtrack.assembly import AssemblyError

OLD, NEW, KEPT = "1" * 64, "2" * 64, "3" * 64
NATURAL = {
    "delivered": {
        "thoughts": 0,
        "natural": 0,
        "abrupt": [],
        "released": [],
        "cut_while_voiced": [],
    },
    "phrase_endings": {"heard": 0, "stopped": []},
}
ON_TIME = {"sentences": 0, "late": []}


def declaring(monkeypatch, **updates) -> None:
    sound = FILM.sound.model_copy(update=updates)
    monkeypatch.setattr(sound_gates, "FILM", FILM.model_copy(update={"sound": sound}))


def previous_file(root, rows: list[dict], name: str = "previous.json"):
    path = root / name
    path.write_text(json.dumps({"clarity": {"thoughts": rows}}))
    return path


def rows(**thoughts) -> list[dict]:
    return [{"id": name, **row} for name, row in thoughts.items()]


def measured(**thoughts) -> dict:
    return {
        "floor_db": None,
        "soundtrack": {"cpp_db": 18.0, "frames": 9000, "below_floor": None},
        "segments": [],
        "segments_below_floor": [],
        "thoughts": rows(**thoughts),
    }


@pytest.fixture
def edition(tmp_path, monkeypatch):
    """An edition whose soundtrack, timeline and assembly record exist, with its measures and
    selected takes replaceable."""
    monkeypatch.setattr(repository, "ROOT", tmp_path.resolve())
    edition = Edition("en")
    for path, text in (
        (edition.timeline, json.dumps({"segments": [], "captions": []})),
        (edition.audio_assembly, json.dumps({"program_level": {"gain_db": -1.5}})),
    ):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
    edition.soundtrack.write_bytes(b"RIFF")
    measures = {"clarity": measured(**{"01.1": {"cpp_db": 17.6, "take_sha256": NEW}})}
    monkeypatch.setattr(sound_gates.clarity, "voice_clarity", lambda *_: measures["clarity"])
    monkeypatch.setattr(sound_gates.endings, "endings", lambda *_: NATURAL)
    monkeypatch.setattr(sound_gates, "sentence_onsets", lambda *_: ON_TIME)
    monkeypatch.setattr(sound_gates, "selected_takes", lambda _: ({"01.1": NEW}, {"01.1"}))
    return edition, measures


def test_the_declaration_states_each_editions_previous_record_and_its_margin():
    with pytest.raises(ValidationError, match="sound.previous_margin_db needs sound.previous"):
        Sound(previous_margin_db=0.3)
    for margin in (-0.1, 6.1):
        with pytest.raises(ValidationError):
            Sound(previous={"en": "previous.json"}, previous_margin_db=margin)
    assert Sound().previous == {} and Sound().previous_margin_db is None
    declared = Sound(previous={"en": "en.json", "zh": "zh.json"})
    assert declared.previous == {"en": "en.json", "zh": "zh.json"}
    assert declared.previous_margin_db is None
    assert Sound(previous={"en": "en.json"}, previous_margin_db=0).previous_margin_db == 0


def test_a_previous_record_for_an_undeclared_edition_is_refused_at_load(tmp_path):
    from declaring import copied

    from filmkit import film

    root = copied(tmp_path)
    path = root / film.DECLARATION
    path.write_text(path.read_text() + '\n[sound.previous]\nfr = "fr.json"\n')
    with pytest.raises(film.FilmError, match="sound.previous names the edition fr"):
        film.load(root)


def test_a_thought_row_states_the_selected_take_the_soundtrack_holds():
    rate = clarity.RATE
    samples = np.sin(2 * np.pi * 150 * np.arange(rate) / rate).astype(np.float32)
    segment = {
        "id": "01",
        "start": 0.0,
        "end": 1.0,
        "text": "a b ",
        "utterance_groups": ["a b "],
        "words": [
            {"text": "a", "start": 0.1, "end": 0.4},
            {"text": "b", "start": 0.5, "end": 0.9},
        ],
    }
    held = clarity.report(samples, {"segments": [segment]}, None, None, {"01.1": NEW})
    assert (held["thoughts"][0]["id"], held["thoughts"][0]["take_sha256"]) == ("01.1", NEW)
    alone = clarity.report(samples, {"segments": [segment]}, None, None)
    assert "take_sha256" not in alone["thoughts"][0]


def test_a_retaken_thought_reading_lower_beyond_the_margin_is_refused(
    edition, monkeypatch, tmp_path
):
    edition, _ = edition
    path = previous_file(tmp_path, rows(**{"01.1": {"cpp_db": 18.0, "take_sha256": OLD}}))
    declaring(monkeypatch, previous={"en": path.name})
    with pytest.raises(AssemblyError) as refused:
        sound_gates.check_sound(edition)
    assert str(refused.value) == (
        "The en soundtrack has 1 gated finding: thought 01.1 reads 17.6 dB on the soundtrack, "
        "0.4 dB under the take it replaces (18.0 dB), more than the 0.3 dB margin; takes "
        f"{NEW} (now) and {OLD} (replaced)"
    )


@pytest.mark.parametrize(
    ("previous_db", "current_db", "margin"),
    [
        (18.0, 17.7, None),  # lower by exactly the default margin
        (18.0, 18.0, None),  # equal
        (18.0, 18.4, None),  # higher
        (18.0, 17.6, 0.5),  # lower by more than 0.3, within the declared margin
    ],
)
def test_a_retaken_thought_within_the_margin_is_no_finding(
    edition, monkeypatch, tmp_path, previous_db, current_db, margin
):
    edition, measures = edition
    measures["clarity"] = measured(**{"01.1": {"cpp_db": current_db, "take_sha256": NEW}})
    path = previous_file(tmp_path, rows(**{"01.1": {"cpp_db": previous_db, "take_sha256": OLD}}))
    declaring(monkeypatch, previous={"en": path.name}, previous_margin_db=margin)
    record = sound_gates.check_sound(edition)
    assert record["verdict"] == "pass" and record["gated_findings"] == []


def test_a_thought_whose_take_did_not_change_is_not_compared(edition, monkeypatch, tmp_path):
    edition, measures = edition
    measures["clarity"] = measured(**{"01.1": {"cpp_db": 16.0, "take_sha256": KEPT}})
    path = previous_file(tmp_path, rows(**{"01.1": {"cpp_db": 18.5, "take_sha256": KEPT}}))
    declaring(monkeypatch, previous={"en": path.name})
    assert sound_gates.check_sound(edition)["gated_findings"] == []


def test_a_thought_the_previous_record_lacks_or_without_a_take_is_not_compared(
    edition, monkeypatch, tmp_path
):
    edition, measures = edition
    measures["clarity"] = measured(
        **{
            "01.1": {"cpp_db": 16.0, "take_sha256": NEW},
            "01.2": {"cpp_db": 16.0, "take_sha256": NEW},
        }
    )
    path = previous_file(
        tmp_path, rows(**{"01.2": {"cpp_db": 18.5, "take_sha256": None}, "02.1": {"cpp_db": 18.5}})
    )
    declaring(monkeypatch, previous={"en": path.name})
    assert sound_gates.check_sound(edition)["gated_findings"] == []


def test_a_missing_or_malformed_previous_record_is_refused_in_one_line(
    edition, monkeypatch, tmp_path
):
    edition, _ = edition
    declaring(monkeypatch, previous={"en": "previous.json"})
    with pytest.raises(AssemblyError, match="previous edition's sound gate record .* is missing"):
        sound_gates.check_sound(edition)
    path = tmp_path / "previous.json"
    path.write_text("{not json")
    with pytest.raises(AssemblyError, match="cannot be read as JSON"):
        sound_gates.check_sound(edition)
    for record, problem in (
        ({"clarity": {"thoughts": "x"}}, "holds no clarity thoughts rows"),
        ({"clarity": []}, "holds no clarity thoughts rows"),
        ({"clarity": {"thoughts": [{"cpp_db": 1}]}}, "row without an id"),
        (
            {"clarity": {"thoughts": [{"id": "01.1", "cpp_db": "18.0", "take_sha256": OLD}]}},
            "states cpp_db of another form",
        ),
        ({"clarity": {"thoughts": [{"id": "01.1", "cpp_db": 1.0, "take_sha256": 3}]}}, "another"),
    ):
        path.write_text(json.dumps(record))
        with pytest.raises(AssemblyError, match=problem):
            sound_gates.check_sound(edition)


def test_a_film_without_a_previous_record_binds_none_and_records_no_take(edition):
    edition, measures = edition
    measures["clarity"] = measured(**{"01.1": {"cpp_db": 17.6}})
    assert "previous_sha256" not in sound_gates.bound_inputs(edition)
    record = sound_gates.check_sound(edition)
    assert "previous_sha256" not in record
    assert "take_sha256" not in record["clarity"]["thoughts"][0]


def test_a_declared_previous_record_is_bound_by_digest(edition, monkeypatch, tmp_path):
    edition, measures = edition
    measures["clarity"] = measured(**{"01.1": {"cpp_db": 18.0, "take_sha256": NEW}})
    path = previous_file(tmp_path, rows(**{"01.1": {"cpp_db": 18.0, "take_sha256": OLD}}))
    declaring(monkeypatch, previous={"en": path.name})
    assert sound_gates.bound_inputs(edition)["previous_sha256"] == path
    record = sound_gates.check_sound(edition)
    assert record["previous_sha256"] == repository.sha(path)
    assert record["verdict"] == "pass"


def test_an_absolute_previous_path_stands_for_its_own_edition(edition, monkeypatch, tmp_path):
    edition, measures = edition
    measures["clarity"] = measured(**{"01.1": {"cpp_db": 18.0, "take_sha256": NEW}})
    path = previous_file(tmp_path, rows(**{"01.1": {"cpp_db": 18.0, "take_sha256": OLD}}))
    declaring(monkeypatch, previous={"en": str(path), "zh": "zh-previous.json"})
    assert sound_gates.previous_path(Edition("en")) == path
    assert sound_gates.previous_path(Edition("zh")) == tmp_path.resolve() / "zh-previous.json"
    assert sound_gates.check_sound(edition)["verdict"] == "pass"


def test_two_retaken_thoughts_reading_lower_are_two_findings_and_a_zero_margin_refuses(
    edition, monkeypatch, tmp_path
):
    edition, measures = edition
    measures["clarity"] = measured(
        **{
            "01.1": {"cpp_db": 17.6, "take_sha256": NEW},
            "01.2": {"cpp_db": 17.9, "take_sha256": NEW},
        }
    )
    path = previous_file(
        tmp_path,
        rows(
            **{
                "01.1": {"cpp_db": 18.0, "take_sha256": OLD},
                "01.2": {"cpp_db": 18.0, "take_sha256": OLD},
            }
        ),
    )
    declaring(monkeypatch, previous={"en": path.name}, previous_margin_db=0.05)
    with pytest.raises(AssemblyError) as refused:
        sound_gates.check_sound(edition)
    assert "has 2 gated findings" in str(refused.value)
    assert "thought 01.1 reads 17.6 dB" in str(refused.value)
    assert "thought 01.2 reads 17.9 dB" in str(refused.value)


def test_check_sound_hands_the_gate_only_the_selected_takes_the_soundtrack_holds(
    edition, monkeypatch, tmp_path
):
    edition, measures = edition
    measures["clarity"] = measured(**{"01.1": {"cpp_db": 18.0, "take_sha256": NEW}})
    path = previous_file(tmp_path, rows(**{"01.1": {"cpp_db": 18.0, "take_sha256": OLD}}))
    declaring(monkeypatch, previous={"en": path.name})
    monkeypatch.setattr(
        sound_gates, "selected_takes", lambda _: ({"01.1": NEW, "01.2": KEPT}, {"01.1"})
    )
    seen = []
    monkeypatch.setattr(
        sound_gates.clarity,
        "voice_clarity",
        lambda *args: seen.append(args) or measures["clarity"],
    )
    sound_gates.check_sound(edition)
    assert seen[0][3] == {"01.1": NEW}


def test_the_check_sound_node_binds_the_previous_record(edition, monkeypatch, tmp_path):
    from filmkit.graph import chain

    edition, _ = edition
    path = previous_file(tmp_path, rows(**{"01.1": {"cpp_db": 18.0, "take_sha256": OLD}}))
    declaring(monkeypatch, previous={"en": path.name})
    node = chain.table().nodes["check-sound"]
    assert node.inputs(edition)["previous"] == path
