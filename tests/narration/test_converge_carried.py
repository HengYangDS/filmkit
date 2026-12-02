"""The convergence judges a carried take again: an edit of the pronunciation that changes no
spoken text keeps the take (`filmkit.narration.carry`), and the judgment the convergence runs at
each run (`filmkit.narration.converge.Session.judge`) reads the pronunciation as edited."""

from test_synthesis import sha256, voice

import filmkit.narration.converge as narration_converge
import filmkit.narration.synthesis as synthesis
import filmkit.repository as repository
from filmkit.narration.narrate import evidence_paths
from filmkit.production import Edition

# The fixture that stands in for the voice model, as the synthesis's tests use it.
voice = voice
# The Chinese edition's thoughts, and what the recognizer hears: 常 for 长 in 长期.
THOUGHTS = ("这是长期计划。", "证据先行。")
HEARD = ("这是常期计划。", "证据先行。")


def declaring(reading: str) -> dict:
    """The Chinese edition's pronunciation, which declares 长期 by `reading`."""
    word = {"kind": "contextual-mandarin-word", "term": "长期", "target_reading": reading}
    return {"normalization": [], "targets": [word]}


def write_edition(root) -> None:
    """Write the Chinese edition's reference recording, pronunciation, script and cast."""
    edition = Edition("zh")
    reference = root / edition.places.reference
    reference.parent.mkdir(parents=True, exist_ok=True)
    reference.write_bytes(b"approved synthetic reference")
    repository.write(edition.places.pronunciation, declaring("cháng qī"))
    segment = {"id": "01", "text": "".join(THOUGHTS), "utterance_groups": list(THOUGHTS)}
    repository.write(edition.script, {"segments": [segment]})
    cast = {
        "reference_sha256": sha256(reference.read_bytes()),
        "reference_text": "看清事实，作出判断。",
        "full_narration_seed": 4677,
    }
    repository.write(edition.cast, cast)


def narrated() -> dict:
    """Narrate the Chinese edition where the convergence reads its receipt; its one record."""
    edition, paths = Edition("zh"), evidence_paths("zh")
    sources = ["--language", "zh", "--script", edition.script, "--cast", edition.cast]
    synthesis.main([*sources, "--folder", paths["folder"], "--receipt", paths["receipt"]])
    (record,) = repository.read(paths["receipt"])["records"]
    return record


def judged_first() -> dict:
    """The first thought's row, as the convergence judges the receipt at each run."""
    _records, rows, _bench, _held = narration_converge.Session("zh").judge()
    return rows[0]


def test_a_carried_take_is_judged_again_by_the_edited_pronunciation(
    tmp_path, voice, stand_ins, declared
):
    declared(clarity_minimum_db=None)
    write_edition(tmp_path)
    stand_ins.recognizer.thoughts = list(HEARD)
    take = narrated()
    # Declared cháng qī, 长期 reads as the transcript's 常期 does: no unit differs by reading.
    first = judged_first()
    assert (first["differing_units_by_reading"], first["lines"]["units"]["passes"]) == (0, True)
    # The edit declares 长期 zhǎng qī and changes no spoken text: the take is carried, its audio
    # kept, and no voice is asked for it.
    repository.write(Edition("zh").places.pronunciation, declaring("zhǎng qī"))
    calls = len(voice.calls)
    carried = narrated()
    assert carried["carried_from"] == [take["fingerprint"]]
    assert (carried["wav_sha256"], len(voice.calls)) == (take["wav_sha256"], calls)
    # Judged again, the carried take holds one unit that differs by reading, and its units line
    # refuses it, as it refuses a take made under the edited pronunciation.
    first = judged_first()
    assert first["differing_units_by_reading"] == 1
    assert first["lines"]["units"]["passes"] is False
    assert "units" in first["failed"]
