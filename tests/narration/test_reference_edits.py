"""The kind `reference` of an edits file (`filmkit.narration.references.bind`), on the one copy of
the sample a test takes, with a stand-in identity recording that every record's chain starts from
and the record of a voice and its recording in another film, outside the copy's root."""

import json

import pytest

import filmkit.film as film
import filmkit.narration.references as references
import filmkit.repository as repository
from filmkit.graph import cli
from filmkit.places import IDENTITY
from filmkit.production import Edition

ZH, EN = Edition("zh"), Edition("en")
IDENTITY_BYTES, VOICE_BYTES = b"a stand-in identity recording", b"another film's Chinese reference"
TEXT = "我们以证据连接人的判断与智能体的行动。"
TREATMENT = {"trim_end_seconds": 0.05}
TAKE = "a" * 64


@pytest.fixture
def root(copied):
    """The copy of the sample, holding a stand-in identity recording."""
    (copied / IDENTITY).parent.mkdir(parents=True, exist_ok=True)
    (copied / IDENTITY).write_bytes(IDENTITY_BYTES)
    return copied


@pytest.fixture
def heard(monkeypatch):
    """The film records the owner's hearing of a Chinese take and of an English one, and the
    Chinese edition declares a term's reference occurrence: the lines a new Chinese voice names."""

    def of(edition: str) -> film.Heard:
        return film.Heard(
            edition=edition,
            thought="01.1",
            take=TAKE,
            lines=("units",),
            listener=film.FILM.author,
            date="2026-11-30",
            note="Heard on the clip.",
        )

    term = film.NarrationTerm(
        term="Agent",
        spoken="Agent",
        ipa="ˈeɪdʒənt",
        reference={"zh": film.TermReference(thought="04.2", index=0)},
    )
    update = {"heard": (of("zh"), of("en")), "terms": (term,)}
    narration = film.FILM.narration.model_copy(update=update)
    declared = film.FILM.model_copy(update={"narration": narration})
    monkeypatch.setattr(references, "FILM", declared)
    return [
        f"narration.heard zh 01.1 {TAKE}: the edition's voice changes, so its narration makes "
        "this take anew; remove the record or record the hearing of the new take"
    ], [
        "narration.terms Agent reference zh 04.2 [0]: a person heard it on a take of the former "
        "voice; remove it or record it again on the new take"
    ]


def voice(root, data: bytes, text: str, code: str = "zh", **keys) -> list[str]:
    """Another film's cast of an edition, outside the copy's root, and the recording it names, by
    their paths from the copy's root: its derivation chains from the identity recording through a
    request to a last step recorded with the recording's SHA-256, beside keys no binding reads."""
    other = root.parent / "other-film"
    digest = repository.content_sha(data)
    last = {"recorded": "approved by its owner", "made_sha256": digest}
    if "reference_treatment" in keys:
        last["reference_treatment"] = keys["reference_treatment"]
    cast = {
        "reference_sha256": digest,
        "reference_text": text,
        **keys,
        "derivation": {
            "identity_root": {"path": IDENTITY, "sha256": repository.content_sha(IDENTITY_BYTES)},
            "steps": [{"mode": "voice-design", "text": text, "seed": 55849}, last],
        },
        "retakes": {"02": {"groups": {"1": {"seed": 7, "text_sha256": "0" * 64}}}},
        "full_narration_seed": 1,
    }
    paths = [f"content/{code}/voice-reference.json", f"assets/audio/{code}/reference.wav"]
    for path in paths:
        (other / path).parent.mkdir(parents=True, exist_ok=True)
    (other / paths[0]).write_text(json.dumps(cast, ensure_ascii=False), encoding="utf-8")
    (other / paths[1]).write_bytes(data)
    return [f"../other-film/{path}" for path in paths]


def edit(root, capsys, edits: dict, *options: str) -> dict:
    """`filmkit edit` run on an edits file beside the copy, and its report."""
    path = root.parent / "edits.json"
    path.write_text(json.dumps(edits, ensure_ascii=False), encoding="utf-8")
    cli.main(["edit", "--edits", str(path), *options])
    return json.loads(capsys.readouterr().out)


def refused(root, edits: dict) -> str:
    """The refusal of `filmkit edit` on an edits file beside the copy."""
    path = root.parent / "edits.json"
    path.write_text(json.dumps(edits, ensure_ascii=False), encoding="utf-8")
    with pytest.raises(SystemExit) as refusal:
        cli.main(["edit", "--edits", str(path)])
    return str(refusal.value.code)


def held(root) -> dict[str, str]:
    """Every file of the copy by its path, with its SHA-256."""
    return {
        str(path.relative_to(root)): repository.content_sha(path.read_bytes())
        for path in sorted(root.rglob("*"))
        if path.is_file() and "node_modules" not in path.relative_to(root).parts
    }


def seeded(cast: dict) -> dict[str, int]:
    """Each thought retake of a cast by its thought, with its seed."""
    return {
        f"{segment}.{index}": take["seed"]
        for segment, retake in cast["retakes"].items()
        for index, take in retake.get("groups", {}).items()
    }


def present(root) -> tuple[bytes, str]:
    """The Chinese edition's present reference recording and transcript."""
    return (root / ZH.places.reference).read_bytes(), repository.read(ZH.cast)["reference_text"]


def test_a_voice_is_bound_from_another_film_s_cast_outside_the_root(root, capsys):
    before = repository.read(ZH.cast)
    english = held(root)[EN.cast]
    paths = voice(root, VOICE_BYTES, TEXT, reference_treatment=TREATMENT)
    record = json.loads((root / paths[0]).read_text(encoding="utf-8"))
    digest = repository.content_sha(VOICE_BYTES)
    report = edit(root, capsys, {"reference": {"zh": [paths]}})
    assert repository.sha(ZH.places.reference) == digest
    stated = {key: record[key] for key in ("derivation", "reference_sha256", "reference_text")}
    assert repository.read(ZH.cast) == before | stated | {
        "reference_treatment": TREATMENT,
        "retakes": {},
    }
    assert held(root)[EN.cast] == english
    entry = report["references"]["zh"]
    assert entry["record"] == {"path": paths[0], "sha256": repository.sha(paths[0])}
    assert entry["recording"] == {"path": paths[1], "sha256": digest}
    assert entry["reference_sha256"] == {"before": before["reference_sha256"], "after": digest}
    assert list(report["references"]) == ["zh"]


def test_the_same_voice_with_its_chain_writes_the_derivation_and_keeps_every_retake(
    root, capsys, heard
):
    before = repository.read(ZH.cast)
    data, text = present(root)
    paths = voice(root, data, text)
    record = json.loads((root / paths[0]).read_text(encoding="utf-8"))
    report = edit(root, capsys, {"reference": {"zh": [paths]}})
    assert repository.read(ZH.cast) == before | {"derivation": record["derivation"]}
    assert seeded(before)
    entry = report["references"]["zh"]
    assert (entry["retakes_released"], entry["hearings"], entry["term_references"]) == ({}, [], [])
    assert repository.sha(ZH.places.reference) == repository.content_sha(data)


def test_another_treatment_releases_every_retake_with_its_seed(root, capsys):
    before = repository.read(ZH.cast)
    data, text = present(root)
    report = edit(
        root,
        capsys,
        {"reference": {"zh": [voice(root, data, text, reference_treatment=TREATMENT)]}},
    )
    after = repository.read(ZH.cast)
    assert (after["reference_treatment"], after["retakes"]) == (TREATMENT, {})
    assert report["references"]["zh"]["retakes_released"] == seeded(before) != {}


def test_two_bindings_of_one_edition_are_refused_in_one_line_naming_it(root):
    paths = voice(root, VOICE_BYTES, TEXT)
    files = held(root)
    refusal = refused(root, {"reference": {"zh": [paths, paths]}})
    assert refusal.startswith("filmkit edit: zh: a reference edit binds the edition from one ")
    assert len(refusal.splitlines()) == 1
    assert held(root) == files


def test_a_recording_that_is_not_the_record_s_is_refused_naming_both_digests(root):
    paths = voice(root, VOICE_BYTES, TEXT)
    (root / paths[1]).write_bytes(b"another recording")
    files = held(root)
    refusal = refused(root, {"reference": {"zh": [paths]}})
    assert repository.content_sha(VOICE_BYTES) in refusal
    assert repository.content_sha(b"another recording") in refusal
    assert held(root) == files


def test_a_new_voice_names_the_hearings_term_references_and_retakes_it_replaces(
    root, capsys, heard
):
    before = repository.read(ZH.cast)
    report = edit(root, capsys, {"reference": {"zh": [voice(root, VOICE_BYTES, TEXT)]}})
    entry = report["references"]["zh"]
    assert (entry["hearings"], entry["term_references"]) == heard
    assert entry["retakes_released"] == seeded(before) != {}


def test_a_dry_run_reports_the_same_binding_and_writes_nothing(root, capsys, heard):
    edits = {"reference": {"zh": [voice(root, VOICE_BYTES, TEXT)]}}
    files = held(root)
    planned = edit(root, capsys, edits, "--dry-run")
    assert held(root) == files
    report = edit(root, capsys, edits)
    assert (planned["dry_run"], report["dry_run"]) == (True, False)
    assert planned["references"] == report["references"]
    assert held(root) != files


def test_a_refused_binding_beside_valid_edits_leaves_every_file_as_it_was(root):
    # The Chinese binding and replacement apply, and the English binding's record states no
    # chain from the identity recording, so nothing is written, the recording among them.
    english = voice(root, b"another film's English reference", "Evidence.", code="en")
    cast = json.loads((root / english[0]).read_text(encoding="utf-8"))
    del cast["derivation"]["identity_root"]
    (root / english[0]).write_text(json.dumps(cast), encoding="utf-8")
    edits = {
        "replace": {"zh": [["02.1", "构建时", "构建的时候"]]},
        "reference": {"zh": [voice(root, VOICE_BYTES, TEXT)], "en": [english]},
    }
    files = held(root)
    refusal = refused(root, edits)
    assert f"en: {english[0]}: derivation.identity_root states no path {IDENTITY}" in refusal
    assert held(root) == files
