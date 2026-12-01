"""The verifier's reading of the narration's content and the caption contract."""

import json

import pytest

import filmkit.delivery.verification as delivery_verification
import filmkit.repository as repository
from filmkit.delivery.verification import VerificationError


def cue(start: float, end: float, text: str = "数据先行。", **extra) -> dict:
    return {"start": start, "end": end, "text": text, **extra}


def short(captions: list[dict]) -> dict:
    """A timeline of a film of two seconds, whose last second is credits, with these captions."""
    return {"duration": 2, "credits_duration": 1, "captions": captions}


# The short films' captions must end by their credits at one second.
@pytest.mark.parametrize(
    "captions",
    [
        [cue(-0.1, 0.5)],
        [cue(0.5, 0.5)],
        [cue(0.5, 1.01)],
        [cue(0.0, 0.6), cue(0.4, 0.8)],
        [cue(0.0, 0.5, "数据\n先行。")],
        [cue(0.0, 0.5, "数" * 34)],
        [cue(0.0, 0.5, display_text="交付先行。")],
        [cue(0.0, 0.5, display_text="数据\n先行。")],
        [cue(0.0, 0.5, "The film's data.")],
        [cue(0.0, 0.5, 'It says "Done."')],
        [cue(0.0, 0.5, "The film's data.", display_text="The film’s data.")],
    ],
    ids=[
        "before-start",
        "empty",
        "into-credits",
        "overlap",
        "two-lines",
        "too-long",
        "other-words",
        "display-two-lines",
        "straight-apostrophe",
        "straight-quotes",
        "straight-text-beside-its-display-copy",
    ],
)
def test_captions_outside_the_caption_contract_are_refused(captions):
    with pytest.raises(VerificationError, match="caption contract"):
        delivery_verification.verify_captions(short(captions), "zh")


def test_single_line_captions_within_their_limit_and_before_the_credits_pass():
    captions = [cue(0.0, 0.5, "数" * 33), cue(0.35, 1.0, display_text="数据，先行。")]
    assert delivery_verification.verify_captions(short(captions), "zh") == 2


def test_typeset_english_captions_pass():
    captions = [cue(0.0, 0.5, "The film’s data. "), cue(0.5, 1.0, "It says “Done.”")]
    assert delivery_verification.verify_captions(short(captions), "en") == 2


def test_captions_end_by_the_credits_of_the_runtime_their_timeline_states():
    # A runtime of 1477 s, an odd number of seconds, whose last second is credits.
    timeline = {"duration": 1477, "credits_duration": 1, "captions": [cue(1470.0, 1476.0)]}
    assert delivery_verification.verify_captions(timeline, "zh") == 1
    timeline["captions"] = [cue(1470.0, 1476.01)]
    with pytest.raises(VerificationError, match="caption contract"):
        delivery_verification.verify_captions(timeline, "zh")


def test_current_narration_passes_and_validates_every_selected_recording(inputs):
    edition = inputs.edition
    # The script is the narration's one copy: the edition's folder holds no narration text.
    assert not (inputs.root / edition.sources / "narration.md").exists()
    assert delivery_verification.verify_narration(edition) == {
        "segments": 2,
        "captions": 2,
        "soundtrack_sha256": repository.sha(edition.soundtrack),
        "program_level": {"integrated_lufs": -16.6, "true_peak_dbtp": -1.2},
    }
    cast = json.loads((inputs.root / edition.cast).read_text())
    # Each recording is bound to the edition's reference recording at its derived place.
    reference = edition.places.reference
    assert inputs.checked == [
        ("groups", "01", inputs.root),
        ("voice", "01", cast, reference),
        ("groups", "02", inputs.root),
        ("voice", "02", cast, reference),
    ]


def test_a_selection_of_an_earlier_script_passes(inputs):
    # A change of the script's anchors alone leaves the part of it that the selection binds as it
    # was: the selection does not run again and states the earlier script's SHA-256, while the
    # assembly, run again, states the current one. Their run records bind both, so the verifier
    # compares no digest of them (design decision 5 of key-outputs-by-their-inputs).
    edition = inputs.edition
    script = inputs.root / edition.script
    earlier = repository.sha(script)
    inputs.change(script, "segments", "0", "anchored_groups", value=["{a}数据{/a}先行。"])
    inputs.change(edition.audio_assembly, "script_sha256", value=repository.sha(script))
    assert repository.read(edition.narration_selected)["script_sha256"] == earlier
    assert delivery_verification.verify_narration(edition)["segments"] == 2


def no_wave(inputs):
    inputs.edition.soundtrack.write_bytes(b"no wave")


def recording_changed(inputs):
    (inputs.edition.ear_first / "recordings/02.wav").write_text("another take")


def selected(*keys, value):
    return lambda inputs: inputs.change(inputs.edition.narration_selected, *keys, value=value)


def assembly(*keys, value):
    return lambda inputs: inputs.change(inputs.edition.audio_assembly, *keys, value=value)


def timeline(*keys, value):
    return lambda inputs: inputs.change(inputs.edition.timeline, *keys, value=value)


@pytest.mark.parametrize(
    ("damage", "message"),
    [
        (no_wave, "exact 48 kHz stereo"),
        (lambda inputs: inputs.soundtrack(2 * 44100, rate=44100), "exact 48 kHz stereo"),
        (lambda inputs: inputs.soundtrack(2 * 48000, channels=1), "exact 48 kHz stereo"),
        (lambda inputs: inputs.soundtrack(3 * 48000), "exact 48 kHz stereo"),
        (assembly("program_level", "policy", value={}), "declared program level"),
        (
            assembly("program_level", "after", "integrated_lufs", value=-17.1),
            "declared program level",
        ),
        (assembly("program_level", "after", "true_peak_dbtp", value=-0.9), "program level"),
        (assembly("program_level", value={}), "declared program level"),
        (timeline("segments", "1", "id", value="03"), "differ in segment order"),
        (selected("records", "1", "id", value="03"), "differ in segment order"),
        (selected("records", "1", "text", value="交付。"), "Selected recording differs: 02"),
        (recording_changed, "Selected recording differs: 02"),
        # A caption that ends inside the credits, the last second of the 8 s runtime.
        (timeline("captions", "1", "end", value=7.5), "caption contract"),
    ],
)
def test_narration_content_refusals(inputs, damage, message):
    damage(inputs)
    with pytest.raises(VerificationError, match=message):
        delivery_verification.verify_narration(inputs.edition)
