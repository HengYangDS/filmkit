"""The recordings a film keeps to hold its sound gate to (`filmkit.soundtrack.calibration`): the
set judged one place to one, and the command that keeps one."""

import json
import shutil
import wave

import numpy as np
import pytest

import filmkit.places as places
import filmkit.repository as repository
import filmkit.soundtrack.calibration as calibration
import filmkit.soundtrack.endings as endings
import filmkit.soundtrack.gates as sound_gates
from filmkit.production import Edition

RATE = 24000
GAIN_DB = 6.0
# Four thoughts in two segments. In 05.2 'Two' is aligned at 2.5 s, where a murmur that only the
# program gain lifts to a heard level begins, and is spoken from 2.95 s. In 05.3 the voice stops
# dead at 'Four,' and at 'five.'.
SEGMENTS = {
    "05": {
        "Zero then.": [("Zero", 0.5, 0.8), ("then", 0.8, 1.2)],
        " One. Two three.": [("One", 2.0, 2.3), ("Two", 2.5, 3.1), ("three", 3.1, 3.4)],
        " Four, five.": [("Four", 4.2, 4.6), ("five", 4.9, 5.3)],
    },
    "06": {"Six.": [("Six", 6.2, 6.6)]},
}
DYING = [(0.5, 1.2), (2.0, 2.3), (2.95, 3.4), (6.2, 6.6)]
STOPPING = [(4.2, 4.6), (4.9, 5.3)]
MURMUR = (2.5, 2.95)
NOTE = "review finding zh-R21-02"
NONE = {"onset": [], "ending": [], "phrase": []}


def tone(seconds: float) -> np.ndarray:
    time = np.arange(round(seconds * RATE)) / RATE
    return 0.3 * np.sin(2 * np.pi * 150 * time) + 0.1 * np.sin(2 * np.pi * 300 * time)


def write(path, signal: np.ndarray) -> None:
    pcm = np.round(signal * 32767).astype("<i2")
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as out:
        out.setnchannels(2)
        out.setsampwidth(2)
        out.setframerate(RATE)
        out.writeframes(np.repeat(pcm, 2).tobytes())


@pytest.fixture
def edition(tmp_path, monkeypatch):
    """An edition assembled below a scratch root, with a late sentence and two dead stops."""
    monkeypatch.setattr(repository, "ROOT", tmp_path)
    signal = np.zeros(round(7.5 * RATE))
    for start, end in (*DYING, *STOPPING):
        first, voice = round(start * RATE), tone(end - start)
        if (start, end) in DYING:
            voice = voice * np.minimum(1, np.arange(len(voice))[::-1] / (0.1 * RATE)) ** 3
        signal[first : first + len(voice)] = voice
    first, last = (round(at * RATE) for at in MURMUR)
    signal[first:last] = np.random.default_rng(7).normal(0, 10 ** (-52 / 20), last - first)
    found = Edition("en")
    write(found.soundtrack, signal)
    segments = [
        {
            "id": name,
            "text": "".join(thoughts),
            "utterance_groups": list(thoughts),
            "words": [
                {"text": text, "start": start, "end": end}
                for words in thoughts.values()
                for text, start, end in words
            ],
        }
        for name, thoughts in SEGMENTS.items()
    ]
    repository.write(found.timeline, {"segments": segments})
    repository.write(found.audio_assembly, {"program_level": {"gain_db": GAIN_DB}})
    return found


@pytest.fixture
def folder(tmp_path):
    return tmp_path / places.CALIBRATION


@pytest.fixture
def late(edition, folder):
    """The folder that holds 05.2, kept with the late sentence its finding names."""
    calibration.keep(edition, "05.2", {"onset": ["Two"]}, NOTE)
    return folder


@pytest.fixture
def stopped(edition, folder):
    """The folder that holds 05.3, kept with the two stops its finding names."""
    calibration.keep(edition, "05.3", {"ending": ["five"], "phrase": ["Four,"]}, NOTE)
    return folder


def record_of(folder, name: str) -> dict:
    return json.loads((folder / f"{name}.json").read_text())


def findings() -> list[str]:
    return calibration.check(repository.ROOT)[0]


def test_a_late_sentence_is_kept_and_caught(edition, late):
    assert sorted(path.name for path in late.iterdir()) == ["en-05.2.json", "en-05.2.wav"]
    record = record_of(late, "en-05.2")
    # The cut begins 0.2 s before the thought's first word, and ends one aligner step before the
    # next thought's.
    assert record["cut_from"] == {
        "edition": "en",
        "soundtrack_sha256": repository.sha(edition.soundtrack),
        "start": 1.8,
    }
    assert record["refused"] == NONE | {"onset": [["Two", 0.7]]}
    assert (record["thought"], record["named_by"]) == ("05.2", NOTE)
    with wave.open(str(late / "en-05.2.wav")) as audio:
        assert (audio.getnchannels(), audio.getframerate()) == (1, RATE)
        assert audio.getnframes() == round((4.2 - 0.08) * RATE) - round(1.8 * RATE)
    held = {"recordings": 1, "named": {"onset": 1, "ending": 0, "phrase": 0}}
    assert calibration.check(repository.ROOT) == ([], held)


def test_an_abrupt_ending_and_a_stopped_phrase_are_kept_and_caught(stopped):
    # The cut begins at 4.0 s.
    refused = NONE | {"ending": [["five", 1.3]], "phrase": [["Four,", 0.6]]}
    assert record_of(stopped, "en-05.3")["refused"] == refused
    held = {"recordings": 1, "named": {"onset": 0, "ending": 1, "phrase": 1}}
    assert calibration.check(repository.ROOT) == ([], held)


@pytest.mark.parametrize("thought", ["05.1", "06.1"])
def test_the_first_and_the_last_thought_are_kept_with_nothing_to_refuse(edition, folder, thought):
    calibration.keep(edition, thought, {}, NOTE)
    assert record_of(folder, f"en-{thought}")["refused"] == NONE
    assert findings() == []


def test_a_gate_that_no_longer_catches_a_named_place_is_refused(late, stopped, monkeypatch):
    monkeypatch.setattr(sound_gates, "ONSET_SECONDS", 0.5)
    monkeypatch.setattr(endings, "delivered_endings", lambda *_: {"abrupt": []})
    monkeypatch.setattr(endings, "phrase_endings", lambda *_: {"stopped": []})
    assert findings() == [
        "en-05.2: onset does not refuse 'Two' at 0.7 s, which its record names",
        "en-05.3: ending does not refuse 'five' at 1.3 s, which its record names",
        "en-05.3: phrase does not refuse 'Four,' at 0.6 s, which its record names",
    ]


def test_a_gate_that_refuses_a_place_nobody_named_is_refused(late, monkeypatch):
    monkeypatch.setattr(sound_gates, "ONSET_SECONDS", -0.01)
    assert findings() == ["en-05.2: onset refuses 'One' at 0.2 s, which its record does not name"]


def test_a_place_named_twice_is_caught_once(late):
    record = record_of(late, "en-05.2")
    record["refused"]["onset"] *= 2
    (late / "en-05.2.json").write_text(json.dumps(record))
    assert findings() == ["en-05.2: onset does not refuse 'Two' at 0.7 s, which its record names"]


def test_a_recording_is_judged_with_its_program_gain_taken_out(late):
    # At the program's level the murmur before 'Two' is heard, and the sentence begins on time.
    record = record_of(late, "en-05.2") | {"program_gain_db": 0.0}
    (late / "en-05.2.json").write_text(json.dumps(record))
    assert findings() == ["en-05.2: onset does not refuse 'Two' at 0.7 s, which its record names"]


def test_a_recording_that_changed_is_named_with_both_digests(late):
    recording = late / "en-05.2.wav"
    stated = repository.sha(recording)
    write(recording, tone(0.5))
    assert findings() == [
        f"en-05.2: the recording's SHA-256 is {repository.sha(recording)}, and its record states "
        f"{stated}"
    ]


def test_a_file_without_its_pair_and_a_file_of_another_kind_are_named(late):
    shutil.copy(late / "en-05.2.wav", late / "alone.wav")
    (late / "en-05.2.wav").rename(late / "OTHER.WAV")
    (late / "more").mkdir()
    (late / ".DS_Store").touch()
    kind = "is neither a recording (.wav) nor its record (.json)"
    assert findings() == [
        f"OTHER.WAV {kind}",
        "alone.wav stands without alone.json",
        "en-05.2.json stands without en-05.2.wav",
        f"more {kind}",
    ]


def test_a_record_that_does_not_read_is_one_finding_that_names_its_fields(late):
    record = record_of(late, "en-05.2")
    record["refused"] = {"onset": [["Two", float("nan")]]}
    (late / "en-05.2.json").write_text(json.dumps(record))
    (finding,) = findings()
    assert finding.startswith("en-05.2.json: refused.onset.0.1: ")
    assert "refused.ending: Field required; refused.phrase: Field required" in finding
    (late / "en-05.2.json").write_text("{")
    (finding,) = findings()
    assert finding.startswith("en-05.2.json: the file: Invalid JSON")


def test_a_word_past_the_recording_and_a_recording_that_is_none_are_findings(late):
    record = record_of(late, "en-05.2")
    record["words"][-1] |= {"start": 26.0, "end": 26.3}
    (late / "en-05.2.json").write_text(json.dumps(record))
    (finding,) = findings()
    assert finding.startswith("en-05.2 cannot be judged: ")
    (late / "en-05.2.wav").write_bytes(b"no sound")
    record["recording_sha256"] = repository.sha(late / "en-05.2.wav")
    (late / "en-05.2.json").write_text(json.dumps(record))
    (finding,) = findings()
    assert finding.startswith("en-05.2 cannot be judged: ")


def test_a_film_that_keeps_none_has_nothing_to_judge(tmp_path):
    none = {"recordings": 0, "named": {"onset": 0, "ending": 0, "phrase": 0}}
    assert calibration.check(tmp_path) == ([], none)


def test_a_place_the_gate_does_not_refuse_cannot_be_kept_as_named(edition, folder):
    with pytest.raises(calibration.CalibrationError) as refused:
        calibration.keep(edition, "05.2", {"phrase": ["One."]}, NOTE)
    assert str(refused.value).splitlines() == [
        "en 05.2: onset refuses 'Two' at 0.7 s, which is not named",
        "en 05.2: phrase does not refuse 'One.', which is named",
    ]
    assert not folder.exists()


def test_a_time_on_half_a_millisecond_is_one_place_on_the_cut_and_on_the_whole(edition, folder):
    # 2.4375 s is stated 2.438 on the whole soundtrack, 0.638 s into the cut, and 0.637 on the cut.
    timeline = repository.read(edition.timeline)
    timeline["segments"][0]["words"][3]["start"] = 2.4375
    repository.write(edition.timeline, timeline)
    calibration.keep(edition, "05.2", {"onset": ["Two"]}, NOTE)
    assert record_of(folder, "en-05.2")["refused"]["onset"] == [["Two", 0.637]]
    assert findings() == []


def test_a_cut_judged_otherwise_than_the_whole_is_not_kept(edition, folder, monkeypatch):
    judged = calibration.places_refused

    def shifted(recording, timeline, gain):
        found = judged(recording, timeline, gain)
        if recording != edition.soundtrack:
            next(iter(found.values()))["ending"].append(("three", 1.6))
        return found

    monkeypatch.setattr(calibration, "places_refused", shifted)
    with pytest.raises(calibration.CalibrationError) as refused:
        calibration.keep(edition, "05.2", {"onset": ["Two"]}, NOTE)
    assert str(refused.value) == (
        "en 05.2: ending refuses 'three' at 1.6 s on the cut and not on the whole soundtrack"
    )
    assert not folder.exists()


@pytest.mark.parametrize("left", ["en-05.2.wav", "en-05.2.json"])
def test_a_thought_kept_already_is_not_replaced(edition, late, left):
    for path in late.iterdir():
        if path.name != left:
            path.unlink()
    stood = (late / left).read_bytes()
    with pytest.raises(calibration.CalibrationError, match=f"{left} stands; remove it"):
        calibration.keep(edition, "05.2", {"onset": ["Two"]}, "another round")
    assert (late / left).read_bytes() == stood
    assert [path.name for path in late.iterdir()] == [left]


def test_an_edition_that_is_not_assembled_is_named_with_the_command(edition, folder):
    edition.timeline.unlink()
    with pytest.raises(calibration.CalibrationError) as refused:
        calibration.keep(edition, "05.2", {}, NOTE)
    missing = repository.relative(edition.timeline)
    assert str(refused.value) == (
        f"en 05.2: {missing} is missing; run {calibration.target('assemble', 'en')} first"
    )


def test_a_thought_the_edition_does_not_hold_is_named(edition):
    with pytest.raises(calibration.CalibrationError, match=r"en holds no thought 05\.4"):
        calibration.keep(edition, "05.4", {}, NOTE)


def asked_to_keep(*named: str, by: str = NOTE) -> list[str]:
    options = ["--language", "en", "--thought", "05.2", "--named-by", by]
    return [*options, *(part for word in named for part in ("--named", word))]


def test_the_command_keeps_a_thought_and_says_where(edition, tmp_path, capsys):
    calibration.main(asked_to_keep("onset=Two"))
    said = json.loads(capsys.readouterr().out)
    assert said["kept"] == f"{places.CALIBRATION}/en-05.2.json"
    assert (tmp_path / said["kept"]).is_file()


def test_the_command_refuses_in_words_and_exits_1(edition, folder, capsys):
    with pytest.raises(SystemExit) as refused:
        calibration.main(asked_to_keep())
    assert refused.value.code == 1
    said = capsys.readouterr()
    assert "onset refuses 'Two' at 0.7 s, which is not named" in said.out + said.err
    assert not folder.exists()


@pytest.mark.parametrize(
    ("call", "said"),
    [
        (asked_to_keep("Two"), "is not <line>=<word>"),
        (asked_to_keep("onset=Two", by="  "), "it names nobody"),
    ],
)
def test_a_wrong_call_is_refused_before_anything_is_read(edition, folder, capsys, call, said):
    with pytest.raises(SystemExit) as refused:
        calibration.main(call)
    assert refused.value.code == 2
    assert said in capsys.readouterr().err
    assert not folder.exists()
