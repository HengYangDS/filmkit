"""The kind `reference` of an edits file (`filmkit.narration.references.bind`), on the one copy of
the sample a test takes, with a stand-in identity recording that every record's chain starts from
and the record of a voice and its recording in another film, outside the copy's root."""

import json
from pathlib import Path

import pytest

import filmkit.child_processes as child_processes
import filmkit.film as film
import filmkit.graph.bindings as bindings
import filmkit.narration.jobs as jobs
import filmkit.narration.references as references
import filmkit.places as places
import filmkit.repository as repository
from filmkit.graph import cli
from filmkit.places import IDENTITY
from filmkit.production import Edition

ZH, EN = Edition("zh"), Edition("en")
IDENTITY_BYTES, VOICE_BYTES = (
    b"a stand-in identity recording",
    b"another film's Chinese reference",
)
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
    # The owner's hearing of the take that holds the reference, which names `reference` alone.
    of_reference = of("zh").model_copy(update={"thought": "04.2", "take": "b" * 64})
    of_reference = of_reference.model_copy(update={"lines": ("reference",)})
    update = {"heard": (of("zh"), of("en"), of_reference), "terms": (term,)}
    narration = film.FILM.narration.model_copy(update=update)
    declared = film.FILM.model_copy(update={"narration": narration})
    monkeypatch.setattr(references, "FILM", declared)
    anew = "the edition's voice changes, so its narration makes this take anew"
    return [
        f"narration.heard zh 01.1 {TAKE}: {anew}; remove the record or record the hearing of the "
        "new take",
        f"narration.heard zh 04.2 {'b' * 64}: {anew}; it names reference alone and refuses "
        "nothing, and its term reference is to be heard on the new take",
    ], [
        "narration.terms Agent reference zh 04.2 [0]: the edition's voice changes, so its "
        "narration makes the take that holds it anew, to be heard; nothing to remove"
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
    assert (entry["released_retakes"], entry["hearings"], entry["term_references"]) == ({}, [], [])
    assert repository.sha(ZH.places.reference) == repository.content_sha(data)


def test_another_treatment_releases_every_retake_with_its_seed(root, capsys):
    # The review's P3 beside the thoughts' retakes: segment 02's retake states its temperature
    # and no seed, and is named by its segment, its seed null.
    before = repository.read(ZH.cast)
    before["retakes"]["02"] = {"temperature": 0.5}
    repository.write(ZH.cast, before)
    data, text = present(root)
    report = edit(
        root,
        capsys,
        {"reference": {"zh": [voice(root, data, text, reference_treatment=TREATMENT)]}},
    )
    after = repository.read(ZH.cast)
    assert (after["reference_treatment"], after["retakes"]) == (TREATMENT, {})
    released = report["references"]["zh"]["released_retakes"]
    assert released == seeded(before) | {"02": None} != {"02": None}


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


def test_a_record_whose_digest_is_in_another_form_is_refused_naming_its_value(root):
    # The second reading's Q3: the record states its recording's SHA-256 in upper case.
    paths = voice(root, VOICE_BYTES, TEXT)
    record = json.loads((root / paths[0]).read_text(encoding="utf-8"))
    upper = record["reference_sha256"].upper()
    record["reference_sha256"] = upper
    (root / paths[0]).write_text(json.dumps(record, ensure_ascii=False), encoding="utf-8")
    files = held(root)
    assert refused(root, {"reference": {"zh": [paths]}}) == (
        f'filmkit edit: zh: {paths[0]} states a reference_sha256 that is no SHA-256: "{upper}"'
    )
    assert held(root) == files


def test_a_new_voice_names_the_hearings_term_references_and_retakes_it_replaces(
    root, capsys, heard
):
    before = repository.read(ZH.cast)
    report = edit(root, capsys, {"reference": {"zh": [voice(root, VOICE_BYTES, TEXT)]}})
    entry = report["references"]["zh"]
    assert (entry["hearings"], entry["term_references"]) == heard
    assert entry["released_retakes"] == seeded(before) != {}


def test_a_dry_run_reports_the_same_binding_and_writes_nothing(root, capsys, heard):
    edits = {"reference": {"zh": [voice(root, VOICE_BYTES, TEXT)]}}
    files = held(root)
    planned = edit(root, capsys, edits, "--dry-run")
    assert held(root) == files
    report = edit(root, capsys, edits)
    assert (planned["dry_run"], report["dry_run"]) == (True, False)
    assert planned["references"] == report["references"]
    assert held(root) != files


def test_a_record_that_cites_the_identity_where_the_film_holds_none_is_refused(copied):
    # The review's P7: the sample holds no identity recording, and a shared voice's record
    # starts its chain at the identity recording, as every such record does.
    paths = voice(copied, VOICE_BYTES, TEXT)
    files = held(copied)
    assert refused(copied, {"reference": {"zh": [paths]}}) == (
        f"filmkit edit: zh: {paths[0]} derivation cites {IDENTITY}, where the film holds no "
        "recording; put the identity recording there first"
    )
    assert held(copied) == files


def test_two_records_that_cite_the_identity_where_the_film_holds_none_are_refused(copied):
    # The review's P8: both editions bound from records citing the identity recording, the
    # English record's chain broken; the film holds no identity recording to read it from.
    english = voice(copied, b"another film's English reference", "Evidence.", code="en")
    record = json.loads((copied / english[0]).read_text(encoding="utf-8"))
    record["derivation"]["identity_root"]["sha256"] = "0" * 64
    record["derivation"]["steps"][-1]["made_sha256"] = "1" * 64
    (copied / english[0]).write_text(json.dumps(record), encoding="utf-8")
    files = held(copied)
    refusal = refused(
        copied, {"reference": {"zh": [voice(copied, VOICE_BYTES, TEXT)], "en": [english]}}
    )
    assert f"derivation cites {IDENTITY}, where the film holds no recording" in refusal
    assert len(refusal.splitlines()) == 1
    assert held(copied) == files


SLOWED, RUBBER_BAND = (
    b"the English reference stretched to tempo 0.92",
    {
        "tool": "rubberband",
        "version": "4.0.0",
        "options": ["-3", "-F", "-q", "-T"],
    },
)


@pytest.fixture
def stretch(monkeypatch):
    """Rubber Band stood in for by a tool of the test's, which writes `SLOWED` of any source at
    its tempo, and the version it prints."""
    calls: list[list[str]] = []

    def stretches(argv: list[str]) -> None:
        calls.append(argv)
        Path(argv[-1]).write_bytes(SLOWED)

    monkeypatch.setattr(references, "stretched", stretches)
    monkeypatch.setattr(references, "version", lambda: "4.0.0")
    return calls


def tempo(edits: dict, code: str = "en") -> dict:
    return {"rate_reference": {code: [["0.92"]]}}


def chained(root) -> None:
    """The sample's English cast, its derivation the chain from the identity recording that `root`
    holds: a request and a last step that made its reference recording."""
    cast = repository.read(EN.cast)
    cast["derivation"] |= {
        "identity_root": {"path": IDENTITY, "sha256": repository.sha(IDENTITY)},
        "steps": [
            {"mode": "voice-design", "text": cast["reference_text"], "seed": 1},
            {
                "recorded": "approved by the owner",
                "made_sha256": repository.sha(EN.places.reference),
            },
        ],
    }
    repository.write(EN.cast, cast)


def test_the_engine_makes_and_binds_a_rate_reference(root, capsys, stretch):
    # The sample's English cast, its chain from the identity recording and a step more that names
    # the stretch; the recording at the edition's place for its tempo.
    chained(root)
    before = repository.read(EN.cast)
    report = edit(root, capsys, tempo({}))
    (call,) = stretch
    place = places.rate_reference(EN.places.reference, 0.92)
    assert (root / place).read_bytes() == SLOWED
    made = repository.content_sha(SLOWED)
    (rate,) = repository.read(EN.cast)["rate_references"]
    assert {key: rate[key] for key in ("tempo", "reference_sha256")} == {
        "tempo": 0.92,
        "reference_sha256": made,
    }
    assert rate["derivation"] == {
        **before["derivation"],
        "steps": [
            *before["derivation"].get("steps", []),
            {**RUBBER_BAND, "tempo": 0.92, "made_sha256": made},
        ],
    }
    (source, target), options = (call[-2], call[-1]), call[1:-2]
    assert (call[0], options) == ("rubberband", [*RUBBER_BAND["options"], "0.92"])
    assert (Path(source).name, Path(target).name) == ("reference.wav", "rate-reference.wav")
    assert report["rate_references"]["en"] == {
        "tempo": 0.92,
        "recording": {"path": place, "sha256": made},
    }
    # The check passes the cast the edit left, and so does the narration that reads it.
    references.check("en")
    jobs.check_cast(repository.read(EN.cast), EN.places.reference)


def test_the_same_rate_reference_again_writes_nothing(root, capsys, stretch):
    edit(root, capsys, tempo({}))

    def again(argv: list[str]) -> None:
        Path(argv[-1]).write_bytes(SLOWED)

    stretch.clear()
    files = held(root)
    edit(root, capsys, tempo({}))
    assert len(stretch) == 1
    assert held(root) == files


def test_a_bound_rate_reference_whose_recording_is_lost_or_changed_is_written_again(
    root, capsys, stretch
):
    edit(root, capsys, tempo({}))
    files, place = held(root), root / places.rate_reference(EN.places.reference, 0.92)
    for spoil in (place.unlink, lambda: place.write_bytes(b"damaged")):
        spoil()
        edit(root, capsys, tempo({}))
        assert held(root) == files


def test_a_stretch_of_a_recording_the_cast_does_not_bind_is_refused(root, stretch):
    # The recording on the disk is another than the cast's: its stretch is another voice's.
    (root / EN.places.reference).write_bytes(b"another voice")
    files, bound = held(root), repository.read(EN.cast)["reference_sha256"]
    refusal = refused(root, tempo({}))
    assert repository.content_sha(b"another voice") in refusal and bound in refusal
    assert (stretch, held(root)) == ([], files)


def test_a_new_voice_releases_the_rate_references_and_the_same_edits_stretch_the_new_one(
    copied, capsys, monkeypatch
):
    sources = []

    def stretches(argv: list[str]) -> None:
        sources.append(Path(argv[-2]).read_bytes())
        Path(argv[-1]).write_bytes(SLOWED + sources[-1])

    monkeypatch.setattr(references, "stretched", stretches)
    monkeypatch.setattr(references, "version", lambda: "4.0.0")
    paths = voice(copied, VOICE_BYTES, TEXT)
    (copied / IDENTITY).parent.mkdir(parents=True, exist_ok=True)
    (copied / IDENTITY).write_bytes(IDENTITY_BYTES)
    edit(copied, capsys, {"rate_reference": {"zh": [["0.85"]]}})
    report = edit(
        copied, capsys, {"reference": {"zh": [paths]}, "rate_reference": {"zh": [["0.92"]]}}
    )
    # The former voice's 0.85 goes with it, named; the 0.92 made beside it is the new voice's.
    assert report["references"]["zh"]["released_rate_references"] == [0.85]
    assert sources[-1] == VOICE_BYTES
    assert [rate["tempo"] for rate in repository.read(ZH.cast)["rate_references"]] == [0.92]
    references.check("zh")


def test_the_tools_version_is_read_where_it_prints_it_and_none_is_refused(monkeypatch, tmp_path):
    # Rubber Band 4.0.0 prints its version to its standard error.
    tool = tmp_path / "rubberband"
    monkeypatch.setattr(references, "required", lambda _name: str(tool))
    for line, said in (("echo 4.0.0 >&2", "4.0.0"), ("true", None)):
        tool.write_text(f"#!/bin/sh\n{line}\n", encoding="utf-8")
        tool.chmod(0o755)
        if said:
            assert references.version() == said
        else:
            with pytest.raises(references.BindingError, match="prints no version"):
                references.version()


def test_a_stretch_that_gives_other_bytes_is_refused_naming_both_and_the_cast_stands(
    root, capsys, stretch, monkeypatch
):
    edit(root, capsys, tempo({}))
    bound = repository.read(EN.cast)
    files = held(root)
    monkeypatch.setattr(references, "stretched", lambda argv: Path(argv[-1]).write_bytes(b"!"))
    refusal = refused(root, tempo({}))
    other = repository.content_sha(b"!")
    assert other in refusal and bound["rate_references"][0]["reference_sha256"] in refusal
    assert "tempo 0.92" in refusal
    assert held(root) == files
    assert repository.read(EN.cast) == bound


def test_a_host_without_the_tool_is_refused_naming_it_and_how_to_install_it(
    root, capsys, monkeypatch
):
    # A tool the host lacks is no refusal of the edit's: the command cannot finish, and names it
    # with how Homebrew installs it, on stderr, as a build names FFmpeg.
    import shutil

    monkeypatch.setattr(shutil, "which", lambda tool: None)
    files = held(root)
    assert refused(root, tempo({})) == str(child_processes.UNFINISHED)
    assert capsys.readouterr().err == (
        "No rubberband on the path; install it as Homebrew does: brew install rubberband\n"
    )
    assert held(root) == files


def test_a_rate_reference_of_an_edition_whose_reference_is_missing_is_refused(
    root, capsys, stretch
):
    (root / EN.places.reference).unlink()
    refusal = refused(root, tempo({}))
    assert refusal.startswith("filmkit edit: en: no reference recording stands at ")
    assert stretch == []


@pytest.mark.parametrize("cites", [False, True], ids=["Q2", "R1"])
def test_a_binding_where_the_film_holds_the_identity_only_by_a_citation_is_refused(copied, cites):
    # The second reading's Q2 and Q4 and the third reading's R1: both casts' derivations cite the
    # identity recording and no file stands there, and the record cites nothing or starts its chain
    # there, as a shared voice's record does; the refusal names the place and each cast that cites
    # it, as the check does, and nothing is written.
    for code in ("zh", "en"):
        cast = repository.read(Edition(code).cast)
        cast["derivation"]["identity_root"] = {"path": IDENTITY, "sha256": "0" * 64}
        repository.write(Edition(code).cast, cast)
    paths = voice(copied, VOICE_BYTES, TEXT)
    if not cites:
        record = json.loads((copied / paths[0]).read_text(encoding="utf-8"))
        del record["derivation"]["identity_root"]
        (copied / paths[0]).write_text(json.dumps(record, ensure_ascii=False), encoding="utf-8")
    files = held(copied)
    assert refused(copied, {"reference": {"zh": [paths]}}) == (
        f"filmkit edit: zh: no identity recording stands at {IDENTITY}, though {ZH.cast} "
        f"derivation cites {IDENTITY} and {EN.cast} derivation cites {IDENTITY}; put the identity "
        "recording there"
    )
    assert held(copied) == files


@pytest.mark.parametrize("placed", [True, False], ids=["P2", "P1"])
def test_a_record_whose_derivation_cites_another_recording_is_refused_in_one_line(copied, placed):
    # The review's P2, in a film that holds the identity recording at its place, and P1, in one
    # that holds none: a step's prose names a recording other than the identity recording and
    # the editions' references, which the loader would refuse in the cast.
    if placed:
        (copied / IDENTITY).parent.mkdir(parents=True, exist_ok=True)
        (copied / IDENTITY).write_bytes(IDENTITY_BYTES)
    paths = voice(copied, VOICE_BYTES, TEXT)
    stray = "assets/audio/narration-reference.wav" if placed else "assets/audio/zh/former-take.wav"
    record = json.loads((copied / paths[0]).read_text(encoding="utf-8"))
    record["derivation"]["steps"][0]["made"] = f"the take kept at {stray}"
    (copied / paths[0]).write_text(json.dumps(record, ensure_ascii=False), encoding="utf-8")
    files = held(copied)
    assert refused(copied, {"reference": {"zh": [paths]}}) == (
        f"filmkit edit: zh: {paths[0]} derivation cites {stray}, which is neither {IDENTITY} "
        "nor an edition's reference recording"
    )
    assert held(copied) == files


def test_a_record_s_chain_refusal_is_one_line_naming_each_finding(root):
    # The review's P4: a record with neither an identity_root nor a step, in a film that holds
    # the identity recording, is refused in one line, its findings joined by "; ".
    paths = voice(root, VOICE_BYTES, TEXT)
    record = json.loads((root / paths[0]).read_text(encoding="utf-8"))
    record["derivation"] = {"scope": "history alone"}
    (root / paths[0]).write_text(json.dumps(record, ensure_ascii=False), encoding="utf-8")
    assert refused(root, {"reference": {"zh": [paths]}}) == (
        f"filmkit edit: zh: {paths[0]}: derivation.identity_root states no path {IDENTITY} with "
        f"sha256 {repository.content_sha(IDENTITY_BYTES)}, the identity recording's; "
        f"{paths[0]}: derivation.steps states no step from {IDENTITY} to the reference"
    )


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


def test_a_rate_references_recording_is_an_input_of_the_check_and_the_narration(
    root, capsys, stretch
):
    # Its bytes decide what a thought is narrated from, so a change of them is a change of inputs.
    place = root / places.rate_reference(EN.places.reference, 0.92)
    for bound in (lambda: bindings.checked(None), lambda: bindings.sources(EN)):
        assert place not in bound().values()
    edit(root, capsys, tempo({}))
    for bound in (lambda: bindings.checked(None), lambda: bindings.sources(EN)):
        assert place in bound().values()
