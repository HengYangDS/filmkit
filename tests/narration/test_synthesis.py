"""The narration entry point: its model snapshot, buffers, requests, reuse and refusals."""

import hashlib
import json
import re
import shutil
import wave
from pathlib import Path
from types import SimpleNamespace

import mlx.core as mx
import numpy as np
import pytest

import filmkit.film as film
import filmkit.narration.group_generation as narration_group_generation
import filmkit.narration.jobs as narration_jobs
import filmkit.narration.synthesis as narration_synthesis
import filmkit.narration.thought_groups as narration_thought_groups
import filmkit.repository as repository
from filmkit.narration.voice_model import MODEL, NATIVE_DECODER, REVISION
from filmkit.production import CODES, Edition

RATE = 24000
GROUPS = ["先核验实际工作。", "再说明结论和限度。"]
ARGUMENTS = ["--language", "zh", "--script", "script.json", "--cast", "cast.json"]
# The Chinese edition's reference recording, at the place its code derives: no cast names it.
REFERENCE = "assets/audio/zh/narration-reference.wav"
ARGUMENTS += ["--folder", "audio"]
ARGUMENTS += ["--receipt", "receipt.json"]
GOLDEN = json.loads((Path(__file__).parent / "golden/receipts.json").read_text())


def sha256(data: bytes | str) -> str:
    return hashlib.sha256(data.encode() if isinstance(data, str) else data).hexdigest()


def write_sources(root, segments, code="zh", **cast_changes) -> dict:
    """Write a script of grouped segments, the pronunciation and the reference of the edition
    `code` at their places, and its cast."""
    reference = root / Edition(code).places.reference
    reference.parent.mkdir(parents=True, exist_ok=True)
    reference.write_bytes(b"approved synthetic reference")
    repository.write(root / Edition(code).places.pronunciation, {"normalization": []})
    script = {
        "segments": [
            {"id": sid, "text": "".join(groups), "utterance_groups": groups}
            for sid, groups in segments.items()
        ],
    }
    repository.write(root / "script.json", script)
    cast = {
        "reference_sha256": sha256(reference.read_bytes()),
        "reference_text": "看清事实，作出判断。",
        "full_narration_seed": 4677,
        **cast_changes,
    }
    repository.write(root / "cast.json", cast)
    return cast


class Voice:
    """A model double that yields one take per thought and records each request."""

    sample_rate = RATE

    def __init__(self) -> None:
        self.calls = []

    def generate(self, **request):
        self.calls.append(request)
        yield SimpleNamespace(audio=np.full(2 * RATE, 0.11 * len(self.calls), dtype=np.float32))


@pytest.fixture
def voice(tmp_path, monkeypatch):
    """Load a voice double from its checked snapshot and record what reaches the vendor."""
    model = Voice()
    model.snapshots = []
    snapshot = SimpleNamespace(
        folder="voice-snapshot", verify=lambda: model.snapshots.append("verified")
    )

    def load_model(path):
        assert path == str(tmp_path / "voice-snapshot")
        return model

    monkeypatch.setattr(repository, "ROOT", tmp_path)
    monkeypatch.setattr(narration_group_generation, "VOICE", snapshot)
    monkeypatch.setattr(narration_group_generation, "load_model", load_model)
    previous = mx.set_cache_limit(0)
    mx.set_cache_limit(previous)
    yield model
    mx.set_cache_limit(previous)
    mx.clear_cache()


def files(root) -> dict:
    return {path: path.read_bytes() for path in root.rglob("*") if path.is_file()}


@pytest.mark.metal
def test_local_narration_bounds_retained_gpu_buffer_cache(tmp_path, voice, monkeypatch):
    write_sources(tmp_path, {"01": ["判断要有依据。", "证据先行。"]})
    retained = []

    def generate(**request):
        voice.calls.append(request)
        # A long decode frees many distinctly sized buffers before it yields.
        for megabytes in range(64, 256, 8):
            block = mx.zeros((megabytes << 20,), dtype=mx.uint8)
            mx.eval(block)
            retained.append(mx.get_cache_memory())
            del block
        yield SimpleNamespace(audio=np.full(2 * RATE, 0.1, dtype=np.float32))

    monkeypatch.setattr(voice, "generate", generate)
    narration_synthesis.main(ARGUMENTS)
    # MLX may recycle one freed block before the next allocation reclaims it.
    assert max(retained) <= (2 << 30) + (248 << 20)
    assert voice.snapshots == ["verified"]


def test_complete_thought_narration_preserves_source_native_tails_and_provenance(tmp_path, voice):
    """Dense narration can reset by thought without isolated cuts or hidden drift."""
    write_sources(tmp_path, {"26": GROUPS})
    narration_synthesis.main(ARGUMENTS)
    record = repository.read("receipt.json")["records"][0]
    assert [call["text"] for call in voice.calls] == GROUPS
    assert [call["stream"] for call in voice.calls] == [False, False]
    assert [call["ref_audio"] for call in voice.calls] == [str(tmp_path / REFERENCE)] * 2
    assert record["reference_audio"] == REFERENCE
    assert record["reference_text_sha256"] == sha256("看清事实，作出判断。")
    assert record["text"] == "".join(GROUPS)
    assert record["spoken_text"] == "".join(GROUPS)
    assert record["duration"] == 4.3
    assert record["post_pitch_transform"] is False
    assert record["post_tempo_transform"] is False
    assert record["utterance_groups"]["listening_accepted"] is False
    with wave.open(str(tmp_path / record["path"])) as audio:
        joined = np.frombuffer(audio.readframes(audio.getnframes()), dtype="<i2")
    for child in record["utterance_groups"]["records"]:
        with wave.open(str(tmp_path / child["path"])) as audio:
            source = np.frombuffer(audio.readframes(audio.getnframes()), dtype="<i2")
        start = child["start_sample"]
        assert np.array_equal(joined[start : start + len(source)], source)
    # Reuse verifies children and does not ask the model to repeat recordings.
    narration_synthesis.main(ARGUMENTS)
    assert len(voice.calls) == 2
    child_path = tmp_path / record["utterance_groups"]["records"][0]["path"]
    child_path.write_bytes(b"changed retained recording")
    with pytest.raises(SystemExit, match="^zh: Retained utterance input changed"):
        narration_synthesis.main(ARGUMENTS)
    assert len(voice.calls) == 2


@pytest.mark.usefixtures("voice")
def test_a_written_receipt_keeps_the_retained_key_order(tmp_path):
    write_sources(tmp_path, {"26": GROUPS}, icl_repetition_penalty=None)
    narration_synthesis.main(ARGUMENTS)
    record = repository.read("receipt.json")["records"][0]
    golden = GOLDEN["en"]["record"]
    assert list(record) == list(golden)
    assert list(record["utterance_groups"]) == list(golden["utterance_groups"])
    assert [list(child) for child in record["utterance_groups"]["records"]] == [
        list(child) for child in golden["utterance_groups"]["records"][:2]
    ]
    assert repository.read(Path(record["path"]).with_suffix(".json")) == record
    assert repository.read(Path(record["path"]).with_suffix(".request.json")) == {
        "id": "26",
        "state": "received",
        "fingerprint": record["fingerprint"],
        "wav_sha256": record["wav_sha256"],
    }


def test_narration_entrypoint_preserves_vendor_decoder(tmp_path, voice, capsys):
    """Exercise the supported native call and its retained input/output binding."""
    write_sources(
        tmp_path,
        {"26": ["A complete spoken thought.", " Another complete thought."]},
        code="en",
        reference_text="A retained reference thought.",
    )

    class Tokenizer:
        def decode(self, _codes):
            msg = "Vendor decoder must remain untouched"
            raise AssertionError(msg)

    voice.speech_tokenizer = Tokenizer()
    english = ["--language", "en", *ARGUMENTS[2:]]
    narration_synthesis.main([*english, "--dry-run"])
    plan = json.loads(capsys.readouterr().out)
    assert plan["decoder"] == NATIVE_DECODER
    assert plan["stream"] is False
    assert set(plan) == set(
        "id state fingerprint path text spoken_text reference reference_sha256 "
        "reference_text_sha256 decoder stream language pronunciation_contract "
        "pronunciation_contract_sha256 seed temperature folder receipt utterance_plan".split()
    )
    narration_synthesis.main(english)
    result = repository.read("receipt.json")["records"][0]
    assert [call["ref_text"] for call in voice.calls] == ["A retained reference thought."] * 2
    call_keys = set(
        "text ref_audio ref_text lang_code temperature top_p max_tokens stream verbose".split()
    )
    assert all(set(call) == call_keys for call in voice.calls)
    assert result["duration"] == 4.3
    assert result["decoder"] == plan["decoder"]
    assert result["stream"] is False
    assert set(result) == set(
        "id path text spoken_text text_sha256 model revision reference_sha256 reference_mode "
        "duration sample_rate elapsed wav_sha256 scope fingerprint decoder stream chunks seed "
        "temperature reference_text_sha256 language reference_audio pronunciation_contract "
        "pronunciation_contract_sha256 reference_treatment post_pitch_transform "
        "post_tempo_transform utterance_groups".split()
    )
    assert result["chunks"] == 2
    assert result["wav_sha256"] == sha256((tmp_path / result["path"]).read_bytes())
    assert voice.speech_tokenizer.decode.__func__ is Tokenizer.decode


def test_declared_penalty_and_thought_retakes_bind_through_reuse(tmp_path, voice, monkeypatch):
    """A declared penalty and a text-bound retake seed reach the vendor generator."""
    retakes = {"26": {"groups": {"2": {"seed": 9999, "text_sha256": sha256(GROUPS[1])}}}}
    write_sources(tmp_path, {"26": GROUPS}, icl_repetition_penalty=1.05, retakes=retakes)
    calls, seeds, references = [], [], []

    def generate(**_):
        msg = "A declared penalty must not pass through the floor"
        raise AssertionError(msg)

    def generate_icl(**request):
        calls.append(request)
        yield SimpleNamespace(audio=np.full(2 * RATE, 0.11 * len(calls), dtype=np.float32))

    def load_audio(path, *, sample_rate):
        references.append((path, sample_rate))
        return np.zeros(8)

    monkeypatch.setattr(voice, "generate", generate)
    monkeypatch.setattr(voice, "_generate_icl", generate_icl, raising=False)
    monkeypatch.setattr(narration_group_generation, "load_audio", load_audio)
    monkeypatch.setattr(narration_group_generation.mx.random, "seed", seeds.append)
    narration_synthesis.main(ARGUMENTS)
    record = repository.read("receipt.json")["records"][0]
    assert [call["text"] for call in calls] == GROUPS
    assert [call["repetition_penalty"] for call in calls] == [1.05, 1.05]
    assert [call["language"] for call in calls] == ["Chinese", "Chinese"]
    assert references == [(str(tmp_path / REFERENCE), RATE)] * 2
    assert seeds == [4677 + 26, 9999]
    children = record["utterance_groups"]["records"]
    assert [child["seed"] for child in children] == [4677 + 26, 9999]
    assert record["icl_repetition_penalty"] == 1.05
    script = repository.read("script.json")
    narration_thought_groups.validate_group_inputs(
        record, root=tmp_path, section=script["segments"][0]
    )
    narration_synthesis.main(ARGUMENTS)
    assert len(calls) == 2
    receipt = tmp_path / children[1]["receipt"]
    retained = json.loads(receipt.read_text())
    receipt.write_text(json.dumps({**retained, "seed": 4677 + 26}))
    with pytest.raises(RuntimeError, match="Retained utterance"):
        narration_thought_groups.validate_group_inputs(record, root=tmp_path)


@pytest.mark.parametrize(
    ("cast_changes", "error", "message"),
    [
        ({"icl_repetition_penalty": 1.5}, ValueError, "ICL repetition penalty"),
        ({"icl_repetition_penalty": 0.9}, ValueError, "ICL repetition penalty"),
        ({"icl_repetition_penalty": 1}, ValueError, "ICL repetition penalty"),
        ({"reference_sha256": "0" * 64}, RuntimeError, "not the cast's " + "0" * 64),
        ({"reference_sha256": None}, RuntimeError, "^the cast states no reference_sha256$"),
        ({"reference_text": ""}, ValueError, "on its reference transcript"),
    ],
)
def test_a_cast_is_refused_before_any_effect(tmp_path, voice, cast_changes, error, message):
    write_sources(tmp_path, {"01": GROUPS}, **cast_changes)
    before = files(tmp_path)
    with pytest.raises(error, match=message):
        narration_synthesis.main(ARGUMENTS)
    assert files(tmp_path) == before
    assert voice.snapshots == []


def test_the_local_mlx_provider_is_admitted(tmp_path, voice):
    write_sources(tmp_path, {"01": GROUPS}, provider="mlx")
    narration_synthesis.main(ARGUMENTS)
    assert len(voice.calls) == 2


def test_an_unknown_segment_id_is_refused(tmp_path, voice):
    write_sources(tmp_path, {"01": GROUPS})
    with pytest.raises(ValueError, match="Unknown section ID"):
        narration_synthesis.main([*ARGUMENTS, "--ids", "01,99"])
    assert voice.calls == []


@pytest.mark.parametrize(
    "arguments",
    [ARGUMENTS[2:], ARGUMENTS[:2] + ARGUMENTS[4:], ARGUMENTS[:4] + ARGUMENTS[6:], ARGUMENTS[:6]],
    ids=["no-script", "no-cast", "no-folder", "no-receipt"],
)
def test_every_source_and_destination_is_named(tmp_path, voice, arguments):
    write_sources(tmp_path, {"01": GROUPS})
    with pytest.raises(SystemExit):
        narration_synthesis.main(arguments)
    assert voice.calls == []


@pytest.mark.parametrize("option", ["--folder", "--receipt"])
@pytest.mark.parametrize("place", ["{outside}/{name}", "../{leaf}/{name}"], ids=["absolute", "up"])
@pytest.mark.parametrize("mode", [[], ["--dry-run"]], ids=["run", "dry-run"])
def test_a_folder_or_receipt_outside_the_films_root_is_refused_before_any_effect(
    tmp_path, voice, option, place, mode
):
    write_sources(tmp_path, {"01": GROUPS})
    outside = tmp_path.parent / f"outside-{tmp_path.name}"
    name = "audio" if option == "--folder" else "receipt.json"
    named = place.format(outside=outside, leaf=outside.name, name=name)
    arguments = list(ARGUMENTS)
    arguments[arguments.index(option) + 1] = named
    with pytest.raises(ValueError, match=f"{option} names .*{name}, which lies outside the film"):
        narration_synthesis.main([*arguments, *mode])
    # Nothing was generated and nothing written, there or below the root.
    assert voice.calls == []
    assert not outside.exists()
    assert not (tmp_path / "audio").exists() and not (tmp_path / "receipt.json").exists()


@pytest.mark.parametrize(
    ("option", "named", "refusal"),
    [
        ("--receipt", ".", r"--receipt names '\.', which is the film's root itself, not a file"),
        ("--receipt", "", "--receipt names '', which is the film's root itself, not a file"),
        ("--receipt", "audio/..", "--receipt names 'audio/..', which is the film's root itself"),
        ("--receipt", "records/", "--receipt names records/, which is a folder; the receipt is"),
        ("--receipt", "taken", "--receipt names taken, which is a folder; the receipt is a file"),
        ("--folder", ".", r"--folder names '\.', which is the film's root itself, not a folder"),
        ("--folder", "cast.json", "--folder names cast.json, which is a file; the recordings"),
    ],
)
@pytest.mark.parametrize("mode", [[], ["--dry-run"]], ids=["run", "dry-run"])
def test_a_receipt_that_is_no_file_and_a_folder_that_is_none_are_refused_in_words(
    tmp_path, voice, option, named, refusal, mode
):
    write_sources(tmp_path, {"01": GROUPS})
    (tmp_path / "taken").mkdir()
    before = sorted(path.relative_to(tmp_path) for path in tmp_path.rglob("*"))
    arguments = list(ARGUMENTS)
    arguments[arguments.index(option) + 1] = named
    with pytest.raises(ValueError, match=refusal):
        narration_synthesis.main([*arguments, *mode])
    assert voice.calls == []
    assert sorted(path.relative_to(tmp_path) for path in tmp_path.rglob("*")) == before


def test_a_place_below_the_root_is_inside_however_the_root_or_the_place_is_spelled(
    tmp_path, voice, monkeypatch
):
    """An absolute path that spells the root another way, as /tmp does /private/tmp on macOS,
    and a folder that is linked into the root from outside it, both lie below the root."""
    root, alias, elsewhere = tmp_path / "film", tmp_path / "alias", tmp_path / "elsewhere"
    root.mkdir()
    elsewhere.mkdir()
    alias.symlink_to(root)
    (root / "build").symlink_to(elsewhere)
    monkeypatch.setattr(repository, "ROOT", root)
    spelled = narration_synthesis.below_root("--receipt", f"{alias}/records/zh.json", file=True)
    assert spelled == root / "records/zh.json"
    linked = narration_synthesis.below_root("--folder", "build/audio")
    assert linked == root / "build/audio"
    # The work of a narration's processes is filed by the receipt's path from the root.
    named = narration_synthesis.processes.work_folder(spelled)
    assert re.fullmatch(r"records-zh-[0-9a-f]{8}", named.name)
    # A path that only passes through the root's other spelling lies outside.
    with pytest.raises(ValueError, match="which lies outside the film's root"):
        narration_synthesis.below_root("--folder", f"{alias}/../elsewhere/audio")


def dry_run(capsys, arguments=ARGUMENTS) -> list[dict]:
    capsys.readouterr()
    narration_synthesis.main([*arguments, "--dry-run"])
    return [json.loads(line) for line in capsys.readouterr().out.splitlines()]


def test_named_segments_replace_theirs_in_the_receipt(tmp_path, voice, capsys):
    write_sources(tmp_path, {"01": GROUPS, "02": ["只改这一段。", "其余照旧。"], "03": GROUPS})
    previous = [{"id": "01", "kept": True}, {"id": "02", "kept": False}, {"id": "03", "kept": True}]
    repository.write("receipt.json", {"records": previous})
    narration_synthesis.main([*ARGUMENTS, "--ids", "02"])
    capsys.readouterr()
    records = repository.read("receipt.json")["records"]
    assert [record["id"] for record in records] == ["01", "02", "03"]
    assert [records[0], records[2]] == [previous[0], previous[2]]
    assert records[1]["text"] == "只改这一段。其余照旧。"
    assert [call["text"] for call in voice.calls] == ["只改这一段。", "其余照旧。"]


def test_an_attempt_that_started_and_wrote_nothing_is_generated_again(tmp_path, voice, capsys):
    write_sources(tmp_path, {"01": GROUPS})
    (plan,) = dry_run(capsys)
    assert plan["state"] == "generate"
    attempt = (tmp_path / plan["path"]).with_suffix(".request.json")
    repository.write(attempt, {"id": "01", "state": "started", "fingerprint": plan["fingerprint"]})
    narration_synthesis.main(ARGUMENTS)
    assert [call["text"] for call in voice.calls] == GROUPS
    assert repository.read(attempt)["state"] == "received"
    assert dry_run(capsys)[0]["state"] == "reuse"


def test_a_jobs_state_is_the_one_its_dry_run_prints(tmp_path, voice, capsys):
    # Design decision 2 of state-each-refusal-in-the-plan: one function gives a job's state and its
    # refusal (`jobs.state`), which the dry run prints and the convergence asks before its first
    # effect. 01's take is carried across a declared word, 02's recording stands without its
    # receipt, 03 was narrated under the word and 04 never was.
    write_sources(tmp_path, {segment: GROUPS for segment in ("01", "02", "03", "04")})
    narration_synthesis.main([*ARGUMENTS, "--ids", "01"])
    word = {"kind": "contextual-mandarin-word", "term": "核验", "target_reading": "hé yàn"}
    part = {"normalization": [], "targets": [word]}
    repository.write(tmp_path / Edition("zh").places.pronunciation, part)
    narration_synthesis.main([*ARGUMENTS, "--ids", "03"])
    request = narration_jobs.load_request(ARGUMENTS)
    planned = narration_jobs.speech_plan(request)
    planned[1].path.parent.mkdir(parents=True, exist_ok=True)
    planned[1].path.write_bytes(b"RIFF")
    found = [narration_jobs.state(job, request)[:2] for job in planned]
    printed = [(plan["state"], plan.get("refusal")) for plan in dry_run(capsys)]
    unresolved = "An unresolved recording exists; inspect its exact effect before replay"
    states = [("carry", None), ("refuse", unresolved), ("reuse", None), ("generate", None)]
    assert found == printed == states


@pytest.mark.parametrize(
    "leftover",
    [
        lambda path, _plan: path.write_bytes(b"orphaned recording"),
        lambda path, _plan: path.with_suffix(".json").write_text("{}"),
        lambda path, plan: path.with_suffix(".request.json").write_text(
            json.dumps({"state": "received", "fingerprint": plan["fingerprint"]})
        ),
        lambda path, _plan: path.with_suffix(".request.json").write_text(
            json.dumps({"state": "started", "fingerprint": "0" * 64})
        ),
    ],
    ids=["recording", "receipt", "received-attempt", "foreign-attempt"],
)
def test_an_unresolved_recording_is_refused_before_any_effect(tmp_path, voice, capsys, leftover):
    write_sources(tmp_path, {"01": GROUPS})
    (plan,) = dry_run(capsys)
    path = tmp_path / plan["path"]
    path.parent.mkdir(parents=True, exist_ok=True)
    leftover(path, plan)
    before = files(tmp_path)
    (refused,) = dry_run(capsys)
    assert refused["state"] == "refuse"
    assert refused["refusal"].startswith("An unresolved recording exists")
    with pytest.raises(SystemExit, match="^zh: An unresolved recording exists"):
        narration_synthesis.main(ARGUMENTS)
    # A refusal before any narration leaves no holder or temporary holder behind and changes
    # nothing else.
    assert files(tmp_path) == before
    assert voice.calls == []
    assert voice.snapshots == []


def test_a_changed_reference_treatment_refuses_reuse(tmp_path, voice, capsys):
    write_sources(tmp_path, {"01": GROUPS})
    narration_synthesis.main(ARGUMENTS)
    cast = repository.read("cast.json")
    repository.write("cast.json", {**cast, "reference_treatment": {"pitch_shift": 0}})
    with pytest.raises(SystemExit, match="^zh: Reference treatment differs from retained receipt"):
        narration_synthesis.main(ARGUMENTS)
    assert dry_run(capsys)[0]["refusal"] == "Reference treatment differs from retained receipt"
    assert len(voice.calls) == 2


def test_a_retained_take_whose_request_differs_refuses_in_one_line_naming_the_edition(
    tmp_path, voice
):
    # A retained take whose request no longer matches its job refuses the narration in one line,
    # beginning with the edition's code, and no model loads (narration, finding 11).
    write_sources(tmp_path, {"01": GROUPS})
    narration_synthesis.main(ARGUMENTS)
    (record,) = repository.read("receipt.json")["records"]
    take = (tmp_path / record["path"]).with_suffix(".json")
    repository.write(take, {**repository.read(take), "text_sha256": "0" * 64})
    with pytest.raises(SystemExit) as ended:
        narration_synthesis.main(ARGUMENTS)
    assert str(ended.value) == "zh: Existing audio does not match retained input"
    assert len(voice.calls) == 2


@pytest.mark.parametrize("code", sorted(GOLDEN))
def test_the_speech_plan_reproduces_the_retained_requests(code):
    golden = GOLDEN[code]
    segment = golden["segment"]
    request = narration_synthesis.Request(
        cast=golden["cast"],
        reference=Edition(code).places.reference,
        language=golden["language"],
        contract={"normalization": golden["normalization"]},
        contract_path=golden["pronunciation_contract"],
        contract_sha256=golden["pronunciation_contract_sha256"],
        segments=[segment],
        folder=repository.ROOT / Path(golden["record"]["path"]).parent,
        receipt=repository.ROOT / "receipt.json",
        merge=False,
        dry_run=True,
    )
    (job,) = narration_synthesis.speech_plan(request)
    assert job.fingerprint == golden["record"]["fingerprint"]
    assert job.path == repository.ROOT / golden["record"]["path"]
    assert [thought.get("seed") for thought in job.plan] == [
        child["seed"] if child["seed"] != golden["record"]["seed"] else None
        for child in golden["record"]["utterance_groups"]["records"]
    ]


# Each sample edition's requests as the engine plans them: each segment's fingerprint and speech
# settings. They were captured before the language came from the edition's declaration, and again
# when each edition's pronunciation came to stand in its folder, which changed each request's
# pronunciation digest, and so its fingerprint, and nothing else; the Chinese requests' were
# written again when a key of the Chinese part was renamed, which changed them alike.
SAMPLE_REQUESTS = json.loads((Path(__file__).parent / "golden/sample-requests.json").read_text())


def planned(code: str) -> list[dict]:
    """Each segment's fingerprint and speech settings, as the edition's dry run plans them."""
    edition = Edition(code)
    argv = ["--language", code, "--script", edition.script, "--cast", edition.cast]
    argv += ["--folder", "build/requests", "--receipt", "build/requests/receipt.json", "--dry-run"]
    return [
        {"segment": job.segment["id"], "fingerprint": job.fingerprint, "speech": job.speech}
        for job in narration_synthesis.speech_plan(narration_synthesis.load_request(argv))
    ]


@pytest.mark.parametrize("code", CODES)
def test_every_request_of_the_sample_keeps_its_speech_settings_and_fingerprint(code):
    assert planned(code) == SAMPLE_REQUESTS["editions"][code]
    # Its model and revision are the engine's pins, which no cast restates, and its mode the
    # engine's ICL, as every receipt records it.
    assert {(r["speech"]["model"], r["speech"]["revision"]) for r in planned(code)} == {
        (MODEL, REVISION)
    }
    digest = repository.sha(Edition(code).places.pronunciation)
    speech = [request["speech"] for request in planned(code)]
    assert {settings["pronunciation_contract_sha256"] for settings in speech} == {digest}


def test_an_english_pronunciation_edit_leaves_every_chinese_request_unchanged(
    tmp_path, monkeypatch
):
    for folder in ("content", "assets/audio"):
        shutil.copytree(repository.ROOT / folder, tmp_path / folder)
    monkeypatch.setattr(repository, "ROOT", tmp_path)
    before = {code: planned(code) for code in CODES}
    part = Edition("en").places.pronunciation
    target = {"term": "record", "kind": "contextual-homograph", "lexical_stress": {}}
    repository.write(part, {**repository.read(part), "targets": [target]})
    after = planned("en")
    assert planned("zh") == before["zh"]
    assert [request["fingerprint"] for request in after] != [
        request["fingerprint"] for request in before["en"]
    ]
    # What every edition shares binds no request.
    shared = film.FILM.pronunciation.model_copy(update={"acceptance": ("Listen to each.",)})
    monkeypatch.setattr(film, "FILM", film.FILM.model_copy(update={"pronunciation": shared}))
    assert (planned("zh"), planned("en")) == (before["zh"], after)


def test_a_narration_names_its_edition():
    with pytest.raises(SystemExit) as refusal:
        narration_synthesis.load_request(ARGUMENTS[2:])
    assert refusal.value.code == 2


# The golden files as they stood before the hearing of takes and the pinned CMUdict existed
# (hear-a-take-as-a-listener-does, task 1.2), the requests as the renamed key of the Chinese part
# changed them (let-each-language-own-its-forms, task 5.2), and again as the sample's accepted
# Chinese retake of section 02 changed its fingerprint (make-packaging-digest-stable, task 3.2).
GOLDEN_SHA256 = {
    "sample-requests.json": "94416e34cbf8aea5f5296ab1fd86bc49304205879a4092ee62a7bdffd0c9c7dd",
    "receipts.json": "ad83f6409cef00a9d6749ee895e44313752fd4c5a8f8a1c049bd4b8c9e87570f",
}


def test_what_judges_a_take_binds_no_request(tmp_path, monkeypatch):
    import pronounced

    import filmkit.narration.candidates as narration_candidates

    for folder in ("content", "assets/audio"):
        shutil.copytree(repository.ROOT / folder, tmp_path / folder)
    monkeypatch.setattr(repository, "ROOT", tmp_path)
    child = GOLDEN["en"]["record"]["utterance_groups"]["records"][0]
    before = narration_candidates.request_sha256(child, child["seed"] + 7919, None)
    # The fixture lines of CMUdict stand where the supply step places the pinned file, and the
    # film records the owner's hearing of the golden English take.
    pronounced.supplied(monkeypatch)
    heard = film.Heard(
        edition="en",
        thought=f"{GOLDEN['en']['record']['id']}.{child['index']}",
        take=child["wav_sha256"],
        lines=("units", "clarity"),
        listener=film.FILM.author,
        date="2026-11-24",
        note="Heard on the clip.",
    )
    narration = film.FILM.narration.model_copy(update={"heard": (heard,)})
    monkeypatch.setattr(film, "FILM", film.FILM.model_copy(update={"narration": narration}))
    assert {code: planned(code) for code in CODES} == SAMPLE_REQUESTS["editions"]
    assert narration_candidates.request_sha256(child, child["seed"] + 7919, None) == before
    golden = Path(__file__).parent / "golden"
    assert {name: repository.sha(golden / name) for name in GOLDEN_SHA256} == GOLDEN_SHA256
