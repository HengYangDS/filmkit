"""Each edition's reference recording bound to its cast, and each cast's derivation read as the
chain from the identity recording (`filmkit.narration.references`), on stand-in recordings and
casts below a test's own root."""

import json

import pytest

import filmkit.narration.references as references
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
            "scope": "history for a person, which no rule reads",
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


def test_the_chain_s_form_stands_and_no_other_key_of_the_derivation_is_read(root):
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


def test_a_film_without_the_identity_recording_compares_each_reference_and_reads_no_derivation(
    root,
):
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
