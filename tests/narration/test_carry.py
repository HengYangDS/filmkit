"""The narration carries a take made under a former spelling of its edition's part to the part
as `filmkit edit --successors` renamed it, its audio kept, and narrates nothing for a rename
alone; likewise a take whose request an edit of the part leaves but for the part's digest
(`filmkit.narration.carry`)."""

import dataclasses
import json
from pathlib import Path

import pytest
from test_synthesis import sha256, voice

import filmkit.narration.carry as carry
import filmkit.narration.jobs as jobs
import filmkit.narration.narrate as narrate
import filmkit.narration.processes as processes
import filmkit.narration.pronunciation as pronunciation
import filmkit.narration.synthesis as synthesis
import filmkit.repository as repository
import filmkit.withdrawn as withdrawn
from filmkit.graph import opens
from filmkit.graph import places as place_rule
from filmkit.graph import records as run_records
from filmkit.narration.thought_groups import PLACED_KEYS, RetainedUtteranceError
from filmkit.production import Edition

# The fixture that stands in for the voice model, as the synthesis's tests use it.
voice = voice
# Each edition's segments, of two thoughts each, and its cast's reference transcript.
SEGMENTS = {
    "zh": {
        "01": ["先核验实际工作。", "再说明结论和限度。"],
        "02": ["判断要有依据。", "证据先行。"],
    },
    "en": {
        "01": ["Check the work first.", "Then state what holds."],
        "02": ["Read Zoe.", "Decide."],
    },
}
REFERENCE_TEXT = {"zh": "看清事实，作出判断。", "en": "Read the facts, then judge."}
# Each edition's part as the release before the renames read it, and the spelling the edit
# writes in place of its former one.
FORMER = {
    "zh": ({"normalization": [], "embedded_english_targets": []}, "embedded_english_targets"),
    "en": (
        {"normalization": [{"display": "Zoe", "spoken": "Zoey", "kind": "english-name"}]},
        '"kind": "english-name"',
    ),
}
SUCCESSOR = {"zh": "embedded_names", "en": '"kind": "name"'}


def arguments(code: str, *more: str) -> list[str]:
    """The synthesis's command line for an edition of the test's root."""
    named = ["--language", code, "--script", f"script-{code}.json", "--cast", f"cast-{code}.json"]
    return [*named, "--folder", f"audio-{code}", "--receipt", f"receipt-{code}.json", *more]


def sources(root: Path, code: str, part: dict) -> None:
    """Write an edition's script, cast, reference recording and part."""
    reference = root / Edition(code).places.reference
    reference.parent.mkdir(parents=True, exist_ok=True)
    reference.write_bytes(b"approved synthetic reference")
    repository.write(root / Edition(code).places.pronunciation, part)
    segments = [
        {"id": sid, "text": "".join(groups), "utterance_groups": groups}
        for sid, groups in SEGMENTS[code].items()
    ]
    repository.write(root / f"script-{code}.json", {"segments": segments})
    cast = {"reference_sha256": sha256(reference.read_bytes()), "full_narration_seed": 4677}
    repository.write(root / f"cast-{code}.json", {**cast, "reference_text": REFERENCE_TEXT[code]})


def made(root: Path, monkeypatch, code: str = "zh") -> dict[str, dict]:
    """Narrate both editions, the edition `code` under its former part, a rule of the former kind
    respelling a name as the kind `name` now does, and the other under its part as the edit
    writes it; each edition's records by segment."""
    reading = pronunciation._normalized

    def normalized(text: str, rule: dict) -> str:
        kind = "name" if rule["kind"] == "english-name" else rule["kind"]
        return reading(text, {**rule, "kind": kind})

    with monkeypatch.context() as former:
        former.setattr(pronunciation, "_normalized", normalized)
        for each, (part, spelled) in FORMER.items():
            sources(root, each, part)
            if each != code:
                renamed(root, each, spelled, SUCCESSOR[each])
            synthesis.main(arguments(each))
    return {each: records(each) for each in FORMER}


def records(code: str) -> dict[str, dict]:
    """An edition's receipt's records, by segment."""
    return {record["id"]: record for record in repository.read(f"receipt-{code}.json")["records"]}


def renamed(root: Path, code: str, former: str, successor: str) -> None:
    """Write a successor where an edition's part writes its former spelling, as the edit does."""
    part = root / Edition(code).places.pronunciation
    part.write_bytes(part.read_bytes().replace(former.encode(), successor.encode()))


def audio(root: Path) -> dict[str, bytes]:
    """Every recording below a root, by its path from it, with its bytes."""
    return {path.relative_to(root).as_posix(): path.read_bytes() for path in root.rglob("*.wav")}


def files(folder: Path) -> dict[str, bytes]:
    """Every file below a folder, by its path, with its bytes."""
    return {path.as_posix(): path.read_bytes() for path in folder.rglob("*") if path.is_file()}


def states(capsys) -> dict[str, str | None]:
    """What a synthesis reports of each segment: its dry-run plans or its log records."""
    captured = capsys.readouterr()
    plans = json.loads(captured.out).get("plans") if captured.out.strip() else None
    if plans is not None:
        return {plan["id"]: plan["state"] for plan in plans}
    return {
        line["id"]: line.get("state")
        for line in map(json.loads, captured.err.splitlines())
        if line.get("event") == "narrate.segment"
    }


def handed(*_args, **_kwargs):
    raise AssertionError("a take was handed to the narration's processes")


@pytest.mark.parametrize("code", ["zh", "en"])
def test_a_renamed_part_carries_every_take_and_narrates_none(
    tmp_path, voice, monkeypatch, capsys, code
):
    before, recorded = made(tmp_path, monkeypatch, code), audio(tmp_path)
    calls, loaded = len(voice.calls), list(voice.snapshots)
    renamed(tmp_path, code, FORMER[code][1], SUCCESSOR[code])
    request = synthesis.load_request(arguments(code))
    (former,) = carry.former_requests(request)
    assert dataclasses.replace(former, contract_sha256=request.contract_sha256) == request
    capsys.readouterr()
    synthesis.main(arguments(code, "--dry-run"))
    assert states(capsys) == {"01": "carry", "02": "carry"}
    monkeypatch.setattr(processes, "count", lambda: 2)
    monkeypatch.setattr(processes, "narrate", handed)
    synthesis.main(arguments(code))
    assert states(capsys) == {"01": "carried", "02": "carried"}
    assert (len(voice.calls), voice.snapshots) == (calls, loaded)
    after = records(code)
    for job in synthesis.speech_plan(request):
        record, take = after[job.segment["id"]], before[code][job.segment["id"]]
        assert record["path"] == f"audio-{code}/{job.segment['id']}-{job.fingerprint[:12]}.wav"
        assert (record["fingerprint"], record["carried_from"]) == (
            job.fingerprint,
            [take["fingerprint"]],
        )
        assert (tmp_path / record["path"]).read_bytes() == recorded[take["path"]]
        pairs = zip(
            record["utterance_groups"]["records"], take["utterance_groups"]["records"], strict=True
        )
        for child, former_child in pairs:
            assert child["path"] != former_child["path"]
            assert (tmp_path / child["path"]).read_bytes() == recorded[former_child["path"]]
            own = {key: value for key, value in child.items() if key not in PLACED_KEYS}
            assert repository.read(child["receipt"]) == own
            assert child["receipt_sha256"] == repository.sha(child["receipt"])
        assert not (tmp_path / take["path"]).exists()
        assert synthesis.reuse_or_refuse(job) == record
    # The other edition's part kept its bytes, and its takes are reused as before.
    other = "en" if code == "zh" else "zh"
    synthesis.main(arguments(other))
    assert states(capsys) == {"01": "reused", "02": "reused"}
    assert records(other) == before[other]


def test_a_take_made_before_two_releases_renames_is_found_by_the_second_former_job(
    tmp_path, voice, monkeypatch, capsys
):
    groups = [("first_former", "first_name"), ("second_former", "second_name")]
    rows = tuple((withdrawn.Withdrawn("part", key, "", renamed=new),) for key, new in groups)
    monkeypatch.setattr(withdrawn, "GROUPS", rows)
    sources(tmp_path, "zh", {"normalization": [], "first_former": [], "second_former": []})
    synthesis.main(arguments("zh"))
    before, calls = records("zh"), len(voice.calls)
    for former, successor in groups:
        renamed(tmp_path, "zh", f'"{former}"', f'"{successor}"')
    request = synthesis.load_request(arguments("zh"))
    first, second = carry.former_requests(request)
    job = synthesis.speech_plan(request)[0]
    alone = [job.segment]
    (unfound,) = synthesis.speech_plan(dataclasses.replace(first, segments=alone))
    assert synthesis.reuse_or_refuse(unfound) is None
    found, record = carry.found(request, job)
    assert found == synthesis.speech_plan(dataclasses.replace(second, segments=alone))[0]
    assert record == before["01"]
    capsys.readouterr()
    synthesis.main(arguments("zh"))
    assert states(capsys) == {"01": "carried", "02": "carried"}
    assert len(voice.calls) == calls
    carried = [record["carried_from"] for record in records("zh").values()]
    assert carried == [[record["fingerprint"]] for record in before.values()]


def test_a_take_whose_words_changed_is_made_anew_beside_the_carried_one(
    tmp_path, voice, monkeypatch
):
    before = made(tmp_path, monkeypatch)["zh"]
    renamed(tmp_path, "zh", FORMER["zh"][1], SUCCESSOR["zh"])
    script = repository.read("script-zh.json")
    script["segments"][1] = {
        **script["segments"][1],
        "utterance_groups": ["判断要有依据。", "先看证据。"],
    }
    script["segments"][1]["text"] = "".join(script["segments"][1]["utterance_groups"])
    repository.write("script-zh.json", script)
    calls = len(voice.calls)
    synthesis.main(arguments("zh"))
    after = records("zh")
    assert after["01"]["carried_from"] == [before["01"]["fingerprint"]]
    assert "carried_from" not in after["02"]
    assert len(voice.calls) == calls + 2


def test_a_carried_take_its_job_does_not_reuse_is_refused_with_its_former_files_left(
    tmp_path, voice, monkeypatch
):
    before = made(tmp_path, monkeypatch)["zh"]
    renamed(tmp_path, "zh", FORMER["zh"][1], SUCCESSOR["zh"])
    takes, reuse = {record["fingerprint"] for record in before.values()}, synthesis.reuse_or_refuse

    def refusing(job):
        record = reuse(job)
        if record is not None and job.fingerprint not in takes:
            raise RetainedUtteranceError("Retained utterance receipt differs")
        return record

    monkeypatch.setattr(jobs, "reuse_or_refuse", refusing)
    kept = files(tmp_path / "audio-zh")
    former = before["01"]["fingerprint"][:12]
    refusal = (
        f"^zh: 01: the take carried from {former} is not reused by its job: Retained utterance"
    )
    with pytest.raises(SystemExit, match=refusal):
        synthesis.main(arguments("zh"))
    assert files(tmp_path / "audio-zh") == kept


def test_a_renamed_former_take_left_without_its_recording_refuses_the_narration(
    tmp_path, voice, monkeypatch, capsys
):
    # A renamed former job's files are checked before any replay: 01's take lost its recording
    # and kept its receipt, so the narration is refused, nothing is narrated and every file stays.
    before = made(tmp_path, monkeypatch)["zh"]
    renamed(tmp_path, "zh", FORMER["zh"][1], SUCCESSOR["zh"])
    (tmp_path / before["01"]["path"]).unlink()
    kept, calls = files(tmp_path / "audio-zh"), len(voice.calls)
    capsys.readouterr()
    synthesis.main(arguments("zh", "--dry-run"))
    assert states(capsys) == {"01": "refuse", "02": "carry"}
    with pytest.raises(SystemExit, match="^zh: An unresolved recording exists"):
        synthesis.main(arguments("zh"))
    assert (files(tmp_path / "audio-zh"), len(voice.calls)) == (kept, calls)


# A rule that respells words of the Chinese segment 02 alone.
RESPELLED = {"display": "证据", "spoken": "正据", "kind": "homophone"}


def word(term: str, reading: str) -> dict:
    """A declared Chinese word, which changes no spoken text."""
    return {"kind": "contextual-mandarin-word", "term": term, "target_reading": reading}


def edited(root: Path, **part: list) -> None:
    """Write the Chinese edition's part as an edit leaves it, of no rule unless `part` says."""
    repository.write(root / Edition("zh").places.pronunciation, {"normalization": [], **part})


def narrated(root: Path) -> tuple[dict[str, dict], dict[str, bytes]]:
    """Narrate the Chinese edition under a part of no rule: its records and its recordings."""
    sources(root, "zh", {"normalization": []})
    synthesis.main(arguments("zh"))
    return records("zh"), audio(root)


def test_a_declared_word_carries_every_take_and_narrates_none(tmp_path, voice, monkeypatch, capsys):
    before, recorded = narrated(tmp_path)
    calls, loaded = len(voice.calls), list(voice.snapshots)
    edited(tmp_path, targets=[word("核验", "hé yàn")])
    request = synthesis.load_request(arguments("zh"))
    (former,) = carry.former_requests(request)
    assert former.contract_sha256 == before["01"]["pronunciation_contract_sha256"]
    capsys.readouterr()
    monkeypatch.setattr(processes, "count", lambda: 2)
    monkeypatch.setattr(processes, "narrate", handed)
    synthesis.main(arguments("zh"))
    assert states(capsys) == {"01": "carried", "02": "carried"}
    assert (len(voice.calls), voice.snapshots) == (calls, loaded)
    for segment, record in records("zh").items():
        take = before[segment]
        assert record["carried_from"] == [take["fingerprint"]]
        assert record["pronunciation_contract_sha256"] == request.contract_sha256
        assert (tmp_path / record["path"]).read_bytes() == recorded[take["path"]]
        pairs = zip(
            record["utterance_groups"]["records"], take["utterance_groups"]["records"], strict=True
        )
        for child, former_child in pairs:
            assert (tmp_path / child["path"]).read_bytes() == recorded[former_child["path"]]
        assert not (tmp_path / take["path"]).exists()


def test_a_respelling_of_one_segment_carries_the_others_and_makes_its_take_anew(tmp_path, voice):
    before, recorded = narrated(tmp_path)
    calls = len(voice.calls)
    edited(tmp_path, normalization=[RESPELLED])
    synthesis.main(arguments("zh"))
    after = records("zh")
    assert after["01"]["carried_from"] == [before["01"]["fingerprint"]]
    assert (tmp_path / after["01"]["path"]).read_bytes() == recorded[before["01"]["path"]]
    assert "carried_from" not in after["02"] and "正据先行" in after["02"]["spoken_text"]
    assert len(voice.calls) == calls + 2


def test_a_dry_run_after_an_edit_of_the_pronunciation_names_what_it_carries(
    tmp_path, voice, capsys
):
    narrated(tmp_path)
    edited(tmp_path, normalization=[RESPELLED])
    kept, calls = files(tmp_path / "audio-zh"), len(voice.calls)
    capsys.readouterr()
    synthesis.main(arguments("zh", "--dry-run"))
    assert states(capsys) == {"01": "carry", "02": "generate"}
    assert (files(tmp_path / "audio-zh"), len(voice.calls)) == (kept, calls)


def test_a_file_named_as_a_receipt_that_cannot_be_read_states_no_digest(tmp_path, voice, capsys):
    # A damaged or foreign file named as a take's receipt adds no refusal: the edit carries every
    # take as where the file is absent, narrates nothing and leaves the file as it stands.
    narrated(tmp_path)
    damaged = tmp_path / "audio-zh" / "01-0123456789ab.json"
    damaged.write_text('{"truncated": ')
    edited(tmp_path, targets=[word("核验", "hé yàn")])
    calls = len(voice.calls)
    capsys.readouterr()
    synthesis.main(arguments("zh"))
    assert states(capsys) == {"01": "carried", "02": "carried"}
    assert (len(voice.calls), damaged.read_text()) == (calls, '{"truncated": ')


def test_of_two_former_takes_of_a_segment_the_one_its_receipt_names_is_carried(
    tmp_path, voice, monkeypatch
):
    # Each segment keeps two takes under two former digests, as an engine that narrated every
    # edit anew left them, and the edition's receipt names the later one: it is carried, though
    # its digest sorts after the other's.
    sources(tmp_path, "zh", {"normalization": []})

    def digest(part: dict) -> str:
        edited(tmp_path, **part)
        return synthesis.load_request(arguments("zh")).contract_sha256

    parts = [{"targets": [word("核验", "hé yàn")]}, {"targets": [word("证据", "zhèng jù")]}]
    earlier, later = sorted(parts, key=digest)
    edited(tmp_path, **earlier)
    synthesis.main(arguments("zh"))
    with monkeypatch.context() as anew:
        anew.setattr(carry, "found", lambda _request, _job: None)
        edited(tmp_path, **later)
        synthesis.main(arguments("zh"))
    named, calls = records("zh"), len(voice.calls)
    edited(tmp_path, targets=[word("限度", "xiàn dù")])
    synthesis.main(arguments("zh"))
    assert len(voice.calls) == calls
    for segment, record in records("zh").items():
        assert record["carried_from"] == [named[segment]["fingerprint"]]


def test_a_keyed_run_reads_the_edition_receipt_where_it_stands(tmp_path, voice, monkeypatch):
    # Under the narration's run the receipt the run writes stands in its key folder; the receipt
    # the edition was last narrated with stands where the previous run left it. The digest that
    # receipt states is tried first, so its take is carried, and not the take of an older digest
    # that sorts before it.
    sources(tmp_path, "zh", {"normalization": []})

    def digest(part: dict) -> str:
        edited(tmp_path, **part)
        return synthesis.load_request(arguments("zh")).contract_sha256

    parts = [{"targets": [word("核验", "hé yàn")]}, {"targets": [word("证据", "zhèng jù")]}]
    earlier, later = sorted(parts, key=digest)
    edited(tmp_path, **earlier)
    synthesis.main(arguments("zh"))
    with monkeypatch.context() as anew:
        anew.setattr(carry, "found", lambda _request, _job: None)
        edited(tmp_path, **later)
        synthesis.main(arguments("zh"))
    named, calls = records("zh"), len(voice.calls)
    # The edition's receipt stands where the previous run left it; the run's own place is empty.
    with place_rule.today():
        edition_receipt = repository.ROOT / narrate.evidence_paths("zh")["receipt"]
    edition_receipt.parent.mkdir(parents=True, exist_ok=True)
    edition_receipt.write_bytes((repository.ROOT / "receipt-zh.json").read_bytes())
    monkeypatch.setenv(opens.NODE, "narrate:zh")
    monkeypatch.setenv(place_rule.KEY, "0123456789abcdef")
    keyed = place_rule.resolve(edition_receipt)
    assert keyed.parent == edition_receipt.parent / "narrate" / "0123456789abcdef"
    assert not keyed.exists()
    edited(tmp_path, targets=[word("限度", "xiàn dù")])
    request = synthesis.load_request(
        [
            "--language",
            "zh",
            "--script",
            "script-zh.json",
            "--cast",
            "cast-zh.json",
            "--folder",
            "audio-zh",
            "--receipt",
            narrate.evidence_paths("zh")["receipt"],
        ]
    )
    assert request.receipt == keyed
    assert carry.kept_digests(request) == {named["01"]["pronunciation_contract_sha256"]}
    # Once a keyed run has written its receipt in the key folder, the narrate node's standing
    # record states it there; the digest is found through that record too, not only at the place
    # of today.
    keyed.parent.mkdir(parents=True, exist_ok=True)
    keyed.write_bytes(edition_receipt.read_bytes())
    run_records.write(
        run_records.RunRecord(
            node="narrate",
            edition="zh",
            engine=run_records.Engine(version="0.44.0", released_sha256="0" * 64, pins={}),
            inputs={},
            outputs={"receipt": run_records.state(keyed)},
            outcome="pass",
            refusal=None,
            started_at="2026-12-06T00:00:00.000+00:00",
            seconds=1.0,
            load_1m={"start": None, "end": None},
            phases={},
            settings={},
            measured=run_records.Measured(cpu_seconds=0.0, cpu_per_wall=0.0, samples=0, above=0),
            host_class="gpu",
            key="0123456789abcdef",
        )
    )
    assert carry.kept_digests(request) == {named["01"]["pronunciation_contract_sha256"]}
    planned = synthesis.speech_plan(request)
    _, carried_from = carry.carried(request, planned, [None] * len(planned))
    assert carried_from == {segment: record["fingerprint"] for segment, record in named.items()}
    assert len(voice.calls) == calls


def test_an_edit_narrates_anew_a_segment_whose_former_take_does_not_stand(tmp_path, voice, capsys):
    # The recording of 02's take is gone and its receipt stands: no take stands under the former
    # digest, so the edit narrates 02 anew, as where no take is carried, and leaves the receipt.
    before, _ = narrated(tmp_path)
    left = tmp_path / before["02"]["path"]
    left.unlink()
    edited(tmp_path, targets=[word("核验", "hé yàn")])
    capsys.readouterr()
    synthesis.main(arguments("zh", "--dry-run"))
    assert states(capsys) == {"01": "carry", "02": "generate"}
    synthesis.main(arguments("zh"))
    after = records("zh")
    assert after["01"]["carried_from"] == [before["01"]["fingerprint"]]
    assert "carried_from" not in after["02"]
    assert left.with_suffix(".json").exists()
