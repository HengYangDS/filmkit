"""The recordings a film keeps to hold its sound gate to (`filmkit.soundtrack.calibration`): the
set judged by equality, and the command that keeps one."""

import json
import shutil
import wave

import numpy as np
import pytest

import filmkit.places as places
import filmkit.repository as repository
import filmkit.soundtrack.calibration as calibration
import filmkit.soundtrack.gates as sound_gates
from filmkit.production import Edition

RATE = 8000
# Two thoughts of one segment. In the second, 'Two' is aligned at 2.5 s and heard at 2.95 s.
GROUPS = ["Zero then.", " One. Two three."]
WORDS = [
    ("Zero", 0.5, 0.8),
    ("then", 0.8, 1.2),
    ("One", 2.0, 2.3),
    ("Two", 2.5, 3.1),
    ("three", 3.1, 3.4),
]
VOICED = [(0.5, 1.2), (2.0, 2.3), (2.95, 3.4)]
NOTE = "review finding zh-R21-02"


def voiced(path, spans, seconds):
    """A stereo soundtrack of noise that dies away at each span's end, and digital quiet else."""
    pcm = np.zeros(round(seconds * RATE))
    noise = np.random.default_rng(7).normal(0, 3000, len(pcm))
    for start, end in spans:
        first, last = round(start * RATE), round(end * RATE)
        fall = np.minimum(1, np.arange(last - first)[::-1] / (0.08 * RATE)) ** 3
        pcm[first:last] = noise[first:last] * fall
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as out:
        out.setnchannels(2)
        out.setsampwidth(2)
        out.setframerate(RATE)
        out.writeframes(np.repeat(pcm.astype("<i2"), 2).tobytes())


@pytest.fixture
def edition(tmp_path, monkeypatch):
    """An edition assembled below a scratch root, whose second thought holds a late sentence."""
    monkeypatch.setattr(repository, "ROOT", tmp_path)
    found = Edition("en")
    voiced(found.soundtrack, VOICED, 4.5)
    words = [{"text": text, "start": start, "end": end} for text, start, end in WORDS]
    segment = {"id": "05", "text": "".join(GROUPS), "utterance_groups": GROUPS, "words": words}
    repository.write(found.timeline, {"segments": [segment]})
    repository.write(found.audio_assembly, {"program_level": {"gain_db": 1.5}})
    return found


@pytest.fixture
def kept(edition, tmp_path):
    """The folder that holds the late thought, kept with the place its finding names."""
    calibration.keep(edition, "05.2", {"onset": ["Two"]}, NOTE)
    return tmp_path / places.CALIBRATION


def test_a_thought_is_kept_with_every_place_its_lines_refuse(edition, kept):
    assert sorted(path.name for path in kept.iterdir()) == ["en-05.2.json", "en-05.2.wav"]
    record = json.loads((kept / "en-05.2.json").read_text())
    # The cut begins 0.2 s before the thought's first word and holds one channel.
    assert record["cut_from"] == {
        "edition": "en",
        "soundtrack_sha256": repository.sha(edition.soundtrack),
        "start": 1.8,
    }
    assert record["refused"] == {"onset": [["Two", 0.7]], "ending": [], "phrase": []}
    assert (record["thought"], record["named_by"]) == ("05.2", NOTE)
    with wave.open(str(kept / "en-05.2.wav")) as audio:
        assert (audio.getnchannels(), audio.getframerate()) == (1, RATE)
    assert calibration.check(repository.ROOT) == (
        [],
        {"recordings": 1, "named": {"onset": 1, "ending": 0, "phrase": 0}},
    )


def test_a_gate_that_no_longer_catches_a_named_place_is_refused(kept, monkeypatch):
    monkeypatch.setattr(sound_gates, "ONSET_SECONDS", 0.5)
    findings, _ = calibration.check(repository.ROOT)
    assert findings == ["en-05.2: onset does not refuse 'Two' at 0.7 s, which its record names"]


def test_a_gate_that_refuses_a_place_nobody_named_is_refused(kept, monkeypatch):
    monkeypatch.setattr(sound_gates, "ONSET_SECONDS", -0.01)
    findings, _ = calibration.check(repository.ROOT)
    assert findings == ["en-05.2: onset refuses 'One' at 0.2 s, which its record does not name"]


def test_a_recording_that_changed_is_named_with_both_digests(kept):
    recording = kept / "en-05.2.wav"
    stated = repository.sha(recording)
    voiced(recording, [(0.2, 0.5)], 2.0)
    findings, _ = calibration.check(repository.ROOT)
    assert findings == [
        f"en-05.2: the recording's SHA-256 is {repository.sha(recording)}, and its record states "
        f"{stated}"
    ]


def test_a_file_without_its_pair_is_named(kept):
    shutil.copy(kept / "en-05.2.wav", kept / "alone.wav")
    (kept / "en-05.2.wav").rename(kept / "other.wav")
    findings, _ = calibration.check(repository.ROOT)
    assert findings == [
        "alone.wav stands without alone.json",
        "en-05.2.json stands without en-05.2.wav",
        "other.wav stands without other.json",
    ]


def test_a_record_that_does_not_read_is_one_finding(kept):
    record = kept / "en-05.2.json"
    record.write_text(json.dumps(json.loads(record.read_text()) | {"refused": {"onset": []}}))
    (finding,), _ = calibration.check(repository.ROOT)
    assert finding.startswith("en-05.2: its record does not read: ")
    assert "refused.ending" in finding and "refused.phrase" in finding


def test_a_film_that_keeps_none_has_nothing_to_judge(tmp_path):
    none = {"recordings": 0, "named": {"onset": 0, "ending": 0, "phrase": 0}}
    assert calibration.check(tmp_path) == ([], none)


def test_a_place_the_gate_does_not_refuse_cannot_be_kept_as_named(edition, tmp_path):
    with pytest.raises(calibration.CalibrationError) as refused:
        calibration.keep(edition, "05.2", {"phrase": ["One."]}, NOTE)
    assert str(refused.value).splitlines() == [
        "en 05.2: onset refuses 'Two' at 0.7 s, which is not named",
        "en 05.2: phrase does not refuse 'One.', which is named",
    ]
    assert not (tmp_path / places.CALIBRATION).exists()


def test_a_cut_judged_otherwise_than_the_whole_is_not_kept(edition, tmp_path, monkeypatch):
    judged = calibration.places_refused

    def shifted(recording, segment, gain):
        found = judged(recording, segment, gain)
        return found if recording == edition.soundtrack else found | {"ending": [["three", 1.6]]}

    monkeypatch.setattr(calibration, "places_refused", shifted)
    with pytest.raises(calibration.CalibrationError, match="ending") as refused:
        calibration.keep(edition, "05.2", {"onset": ["Two"]}, NOTE)
    assert str(refused.value) == (
        "en 05.2: ending refuses 'three' at 1.6 s on the cut and not on the whole soundtrack"
    )
    assert not (tmp_path / places.CALIBRATION).exists()


def test_a_thought_the_edition_does_not_hold_is_named(edition):
    with pytest.raises(calibration.CalibrationError, match=r"en holds no thought 05\.3"):
        calibration.keep(edition, "05.3", {}, NOTE)


def asked_to_keep(*named: str) -> list[str]:
    options = ["--language", "en", "--thought", "05.2", "--named-by", NOTE]
    return [*options, *(part for word in named for part in ("--named", word))]


def test_the_command_keeps_a_thought_and_says_where(edition, tmp_path, capsys):
    calibration.main(asked_to_keep("onset=Two"))
    said = json.loads(capsys.readouterr().out)
    assert said["kept"] == f"{places.CALIBRATION}/en-05.2.json"
    assert (tmp_path / said["kept"]).is_file()


def test_the_command_refuses_in_words_and_exits_1(edition, tmp_path, capsys):
    with pytest.raises(SystemExit) as refused:
        calibration.main(asked_to_keep())
    assert refused.value.code == 1
    said = capsys.readouterr()
    assert "onset refuses 'Two' at 0.7 s, which is not named" in said.out + said.err
    assert not (tmp_path / places.CALIBRATION).exists()


def test_a_named_place_without_a_line_is_a_wrong_call(edition, capsys):
    with pytest.raises(SystemExit) as refused:
        calibration.main(asked_to_keep("Two"))
    assert refused.value.code == 2
    assert "is not <line>=<word>" in capsys.readouterr().err
