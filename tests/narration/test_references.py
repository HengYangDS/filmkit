"""Each edition's reference recording bound to its cast, and each cast's derivation read as the
chain from the identity recording (`filmkit.narration.references`), on stand-in recordings and
casts below a test's own root."""

import json
from pathlib import Path

import pytest

import filmkit.narration.jobs as jobs
import filmkit.narration.references as references
import filmkit.places as places
import filmkit.repository as repository
from filmkit.places import IDENTITY
from filmkit.production import Edition

ZH, EN = Edition("zh"), Edition("en")
IDENTITY_BYTES, REFERENCE_BYTES = b"the identity recording", b"the Chinese reference"
TEXT = "我们以证据连接人的判断与智能体的行动。"
REQUEST = {"mode": "icl", "text": TEXT, "seed": 55847, "temperature": 0.46}


@pytest.fixture
def root(tmp_path, monkeypatch):
    """A film's root holding the Chinese reference recording, and the identity recording."""
    monkeypatch.setattr(repository, "ROOT", tmp_path)
    for place, data in ((ZH.places.reference, REFERENCE_BYTES), (IDENTITY, IDENTITY_BYTES)):
        (tmp_path / place).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / place).write_bytes(data)
    return tmp_path


def cast(*steps: dict, **keys) -> dict:
    """A Chinese cast whose derivation chains from the identity recording through `steps`, by
    default one request and a last recorded step that made the reference."""
    last = {
        "recorded": "approved by the owner",
        "made_sha256": repository.content_sha(REFERENCE_BYTES),
    }
    return {
        "reference_sha256": repository.content_sha(REFERENCE_BYTES),
        "reference_text": TEXT,
        "derivation": {
            "identity_root": {"path": IDENTITY, "sha256": repository.content_sha(IDENTITY_BYTES)},
            "steps": list(steps) or [{**REQUEST, "mode": "speaker-embedding"}, last],
            "scope": "history for a person",
        },
        **keys,
    }


def found(value: dict) -> list[str]:
    """What the check's question finds of the Chinese edition with `value` as its cast."""
    repository.write(ZH.cast, value)
    try:
        references.check("zh")
    except references.BindingError as error:
        return str(error).splitlines()
    return []


def test_the_chain_s_form_stands(root):
    # The first step states its request and no made_sha256, the last where its recording was
    # approved and the reference's SHA-256; the scope beside them is history.
    assert found(cast()) == []


def test_a_reference_with_other_bytes_is_refused_naming_the_recording_and_both_digests(root):
    (root / ZH.places.reference).write_bytes(REFERENCE_BYTES + b"!")
    held = repository.content_sha(REFERENCE_BYTES + b"!")
    stated = repository.content_sha(REFERENCE_BYTES)
    assert found(cast()) == [
        f"{ZH.places.reference} holds SHA-256 {held}, not {ZH.cast}'s {stated}"
    ]


def test_a_cast_that_states_no_reference_sha256_is_refused_in_those_words(root):
    # The review's P5 and P6: a cast without the key or with null states none, and one whose key
    # holds no SHA-256 as the engine writes it, upper case among them, is refused as a step's
    # made_sha256 is; the derivation's last step is not compared with any of them.
    value = cast()
    del value["reference_sha256"]
    assert found(value) == [f"{ZH.cast} states no reference_sha256"]
    assert found(cast(reference_sha256=None)) == [f"{ZH.cast} states no reference_sha256"]
    upper = repository.content_sha(REFERENCE_BYTES).upper()
    for stated in (upper, 7):
        assert found(cast(reference_sha256=stated)) == [
            f"{ZH.cast} states a reference_sha256 that is no SHA-256: {json.dumps(stated)}"
        ]


def test_a_film_without_the_identity_recording_compares_each_reference_and_reads_no_chain(root):
    # No file stands at the identity recording's place and no derivation cites one, so the film
    # holds none (`declared_sources.holds_identity`) and no chain is read.
    (root / IDENTITY).unlink()
    value = cast({"note": "no request and nothing recorded"})
    del value["derivation"]["identity_root"]
    assert found(value) == []
    (root / ZH.places.reference).write_bytes(b"another voice")
    assert found(value) == [
        f"{ZH.places.reference} holds SHA-256 {repository.content_sha(b'another voice')}, "
        f"not {ZH.cast}'s {repository.content_sha(REFERENCE_BYTES)}"
    ]


@pytest.mark.parametrize("cited", [IDENTITY, "assets/audio/narration-reference.wav"])
def test_a_film_that_holds_the_identity_recording_only_by_a_citation_is_refused(root, cited):
    # The review's P8 as the check finds it: the loader holds that the film holds the identity
    # recording, since a derivation cites it, here or at a former place, and no file stands at
    # its place, so no chain can be read; the refusal names the place and the citing cast.
    (root / IDENTITY).unlink()
    value = cast()
    value["derivation"]["identity_root"]["path"] = cited
    assert found(value) == [
        f"no identity recording stands at {IDENTITY}, though {ZH.cast} derivation cites "
        f"{cited}; put the identity recording there"
    ]


def test_an_edition_whose_cast_cites_nothing_is_refused_naming_the_casts_that_do(root):
    # The second reading's Q1 and Q4: the English cast's derivation cites the identity recording,
    # the Chinese cast's nothing, and no file stands at its place; the Chinese line names the
    # English cast, and both where both cite it.
    (root / IDENTITY).unlink()
    repository.write(EN.cast, cast())
    value = cast()
    del value["derivation"]["identity_root"]
    assert found(value) == [
        f"no identity recording stands at {IDENTITY}, though {EN.cast} derivation cites "
        f"{IDENTITY}; put the identity recording there"
    ]
    assert found(cast()) == [
        f"no identity recording stands at {IDENTITY}, though {ZH.cast} derivation cites "
        f"{IDENTITY} and {EN.cast} derivation cites {IDENTITY}; put the identity recording there"
    ]


def test_a_chain_that_ends_at_another_recording_is_refused_naming_the_step_and_both_digests(root):
    other = repository.content_sha(b"an earlier recording")
    assert found(cast(REQUEST, {"recorded": "approved", "made_sha256": other})) == [
        f"{ZH.cast}: derivation step 2, the last, made SHA-256 {other}, not the reference's "
        f"{repository.content_sha(REFERENCE_BYTES)}"
    ]


def test_a_last_request_whose_text_is_not_the_transcript_is_refused_naming_the_step(root):
    made = repository.content_sha(REFERENCE_BYTES)
    last = {**REQUEST, "text": "另一段话。", "made_sha256": made}
    assert found(cast(last)) == [
        f"{ZH.cast}: derivation step 1, the last, asked for a text that is not the cast's "
        "reference_text"
    ]
    assert found(cast({**REQUEST, "made_sha256": made})) == []


def test_a_step_without_its_making_is_refused_naming_the_step(root):
    made = repository.content_sha(REFERENCE_BYTES)
    steps = ({"made": "a recording, its request lost"}, {"recorded": "  ", "made_sha256": made})
    assert found(cast(*steps)) == [
        f"{ZH.cast}: derivation step {n} states neither its request (mode, text, seed) nor recorded"
        for n in (1, 2)
    ]


def test_a_last_step_without_its_digest_is_refused_though_its_prose_names_it(root):
    made = repository.content_sha(REFERENCE_BYTES)
    last = {"recorded": f"take-03.1, SHA-256 {made}, approved by the owner"}
    assert found(cast(REQUEST, last)) == [
        f"{ZH.cast}: derivation step 2, the last, states no made_sha256, the reference's "
        f"SHA-256 {made}"
    ]


def test_a_made_sha256_that_is_no_digest_is_refused(root):
    made = repository.content_sha(REFERENCE_BYTES)
    first = {**REQUEST, "made_sha256": made[:12]}
    assert found(cast(first, {"recorded": "approved", "made_sha256": made})) == [
        f'{ZH.cast}: derivation step 1 states a made_sha256 that is no SHA-256: "{made[:12]}"'
    ]


def test_an_identity_root_of_another_recording_is_refused(root):
    value = cast()
    value["derivation"]["identity_root"]["sha256"] = repository.content_sha(b"another identity")
    assert found(value) == [
        f"{ZH.cast}: derivation.identity_root states no path {IDENTITY} with sha256 "
        f"{repository.content_sha(IDENTITY_BYTES)}, the identity recording's"
    ]


def test_a_treatment_that_is_not_its_record_s_is_refused_naming_both(root):
    assert found(cast(reference_treatment="trimmed")) == [
        f"{ZH.cast}: derivation step 2, the last, and the cast state other reference_treatment "
        'values: "trimmed" and null'
    ]
    made = repository.content_sha(REFERENCE_BYTES)
    last = {"recorded": "approved", "made_sha256": made, "reference_treatment": "trimmed"}
    assert found(cast(REQUEST, last, reference_treatment="trimmed")) == []


def test_no_treatment_finds_nothing_of_the_treatment(root):
    value = cast()
    assert "reference_treatment" not in value
    assert "reference_treatment" not in value["derivation"]["steps"][-1]
    assert found(value) == []


SLOWED = b"the English reference at tempo 0.92"
STRETCH = {"tool": "rubberband", "version": "4.0.0", "options": ["-3", "-F", "-q"]}


def rated(tempo: float = 0.92, data: bytes = SLOWED, **step) -> dict:
    """A rate reference at `tempo` of a recording holding `data`: the cast's derivation and a last
    step of Rubber Band's stretch that made it, with `step`'s keys over that step's."""
    reference = cast()["derivation"]
    last = {**STRETCH, "tempo": tempo, "made_sha256": repository.content_sha(data), **step}
    derivation = {**reference, "steps": [*reference["steps"], last]}
    return {
        "tempo": tempo,
        "reference_sha256": repository.content_sha(data),
        "derivation": derivation,
    }


@pytest.fixture
def english(root):
    """The English reference, the Chinese one's bytes, and its rate reference at tempo 0.92."""
    for place, data in ((EN.places.reference, REFERENCE_BYTES), (rate_reference(0.92), SLOWED)):
        (root / place).parent.mkdir(parents=True, exist_ok=True)
        (root / place).write_bytes(data)
    return root


def rate_reference(tempo: float) -> str:
    return places.rate_reference(EN.places.reference, tempo)


def english_found(*rates: dict) -> list[str]:
    """What the check finds of the English edition whose cast holds `rates`."""
    repository.write(EN.cast, cast(rate_references=list(rates)))
    try:
        references.check("en")
    except references.BindingError as error:
        return str(error).splitlines()
    return []


def test_a_cast_whose_reference_recording_is_absent_is_refused_naming_it(root):
    assert not (root / EN.places.reference).exists()
    named = f"reference recording {EN.places.reference} cannot be read"
    with pytest.raises(RuntimeError, match=named):
        jobs.check_cast(cast(), EN.places.reference)


def test_a_rate_reference_bound_by_its_tempo_digest_and_stretch_passes(english):
    # The cast binds it by its tempo, its SHA-256, and the reference's chain with one step more,
    # which names Rubber Band 4.0.0, its options, the tempo and that SHA-256.
    assert rate_reference(0.92) == "assets/audio/en/narration-reference-tempo-0.92.wav"
    assert english_found(rated()) == []
    jobs.check_cast(cast(rate_references=[rated()]), EN.places.reference)


def test_a_rate_reference_whose_bytes_changed_is_refused_naming_its_tempo_and_both_digests(english):
    (english / rate_reference(0.92)).write_bytes(SLOWED + b"!")
    held, stated = repository.content_sha(SLOWED + b"!"), repository.content_sha(SLOWED)
    assert english_found(rated()) == [
        f"{rate_reference(0.92)} holds SHA-256 {held}, not {EN.cast}: rate reference at tempo "
        f"0.92's {stated}"
    ]
    # Narration that reads the cast refuses it too, before it narrates anything.
    with pytest.raises(RuntimeError, match=f"rate reference at tempo 0.92's {stated}"):
        jobs.check_cast(cast(rate_references=[rated()]), EN.places.reference)


def test_a_rate_references_last_step_that_names_no_tool_is_refused(english):
    unnamed = rated()
    for key in STRETCH:
        del unnamed["derivation"]["steps"][-1][key]
    # One that states them empty names none either.
    empty = rated(tool="", version="", options=[])
    for rate in (unnamed, empty):
        assert english_found(rate) == [
            f"{EN.cast}: rate reference at tempo 0.92: its derivation's last step states no tool, "
            "version, options"
        ]


def test_a_rate_reference_of_another_derivation_or_its_own_stretch_is_refused(english):
    other = rated()
    other["derivation"]["steps"][0]["seed"] = 1
    stretched, made = rated(tempo=0.85), repository.content_sha(b"another stretch")
    stretched["tempo"] = 0.92
    assert english_found(other) == [
        f"{EN.cast}: rate reference at tempo 0.92: its derivation is not the reference's and one "
        "step more"
    ]
    assert english_found(rated(made_sha256=made)) == [
        f"{EN.cast}: rate reference at tempo 0.92: its derivation's last step made SHA-256 {made}, "
        f"not the rate reference's {repository.content_sha(SLOWED)}"
    ]
    assert english_found(stretched) == [
        f"{EN.cast}: rate reference at tempo 0.92: its derivation's last step stretched to tempo "
        "0.85"
    ]


def test_a_tempo_held_twice_or_out_of_range_is_refused_naming_it(english):
    assert english_found(rated(), rated()) == [
        f"{EN.cast}: rate reference at tempo 0.92 is held twice"
    ]
    for tempo in (1.05, 0, "0.92"):
        assert english_found(rated(), rated(tempo=tempo)) == [
            f"{EN.cast}: rate reference at tempo {json.dumps(tempo)} is out of range: a rate "
            "reference is slower than its reference, a tempo above 0 and below 1"
        ]


def test_a_rate_reference_whose_recording_is_missing_is_refused_naming_its_place(english):
    (english / rate_reference(0.92)).unlink()
    assert english_found(rated()) == [
        f"{EN.cast}: rate reference at tempo 0.92: no recording stands at {rate_reference(0.92)}"
    ]


def test_narration_refuses_a_retake_whose_tempo_the_cast_does_not_hold(english):
    retake = {"seed": 4677, "text_sha256": "0" * 64, "tempo": 0.85}
    value = cast(rate_references=[rated()], retakes={"27": {"groups": {"14": retake}}})
    with pytest.raises(RuntimeError, match=r"thought 27\.14 of segment 27: .* tempo 0\.85"):
        jobs.check_cast(value, EN.places.reference)


def test_a_cast_whose_derivation_is_no_object_is_refused_as_a_finding(english):
    # A cast's derivation that is no object is still refused by the rate reference's comparison,
    # as the chain's reading refuses it, rather than failing on a string's missing key.
    repository.write(EN.cast, cast(derivation="history", rate_references=[rated()]))
    with pytest.raises(references.BindingError, match="derivation is not the reference's"):
        references.check("en")


def test_a_reference_binding_releases_only_the_tempos_of_rate_references_it_can_read(english):
    # A malformed entry in the cast's rate_references is skipped when the binding reports the
    # tempos it releases, rather than failing on a string's or an entry's missing key.
    record = {
        "reference_sha256": repository.content_sha(REFERENCE_BYTES),
        "reference_text": TEXT,
        "derivation": cast()["derivation"],
    }
    (english / "record.json").write_text(json.dumps(record), encoding="utf-8")
    current = cast()
    current["derivation"] = {**current["derivation"], "note": "another chain"}
    current["rate_references"] = [{"tempo": 0.92}, "not a rate", {"notempo": True}]
    _, _, entry = references.bind("en", [["record.json", EN.places.reference]], current)
    assert entry["released_rate_references"] == [0.92]


@pytest.mark.parametrize("derivation", ["history", {"steps": "no list"}])
def test_a_rate_reference_made_from_a_malformed_derivation_holds_only_its_stretch(
    english, monkeypatch, derivation
):
    # A cast whose derivation is no object, or whose steps are no list, leaves the stretch as the
    # rate reference's only step, rather than failing on a string or splitting one into letters.
    monkeypatch.setattr(references, "stretched", lambda argv: Path(argv[-1]).write_bytes(SLOWED))
    monkeypatch.setattr(references, "version", lambda: "4.0.0")
    bound, _, _ = references.make("en", 0.92, cast(derivation=derivation))
    (rate,) = bound["rate_references"]
    assert [step["tempo"] for step in rate["derivation"]["steps"]] == [0.92]
