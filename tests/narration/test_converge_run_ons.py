"""A convergence's release, before it first narrates, of each retake that no longer binds its
thought's speech (`retakes.stale_retakes`): a run-on retake whose words no longer follow its
thought, and a retake whose recorded spoken text the pronunciation no longer gives its thought;
its release, before it first narrates and after a narration whose process fails, of each run-on
retake whose cut synthesis refused on the take it made, and the rounds its thought then gets; and
its record of each run's releases."""

import json
import random
import shutil
import subprocess
from types import SimpleNamespace

import numpy as np
import pytest
from converging import RATE, THOUGHTS, record_of, refused_with, seed_of, unmeasured

import filmkit.narration.admission as admission
import filmkit.narration.converge as narration_converge
import filmkit.narration.group_generation as narration_group_generation
import filmkit.repository as repository
from filmkit.graph import cli
from filmkit.narration.retakes import retake_entry
from filmkit.narration.thought_groups import group_settings
from filmkit.production import Edition

# The stand-in edition's three thoughts, when a test narrates three, and the seed of the runs of
# the seeded case, with their count.
SAID = (*THOUGHTS, " Third thought.")
SEED, RUNS = 20261201, 200


def read_on(words: str, cut: int = 24000) -> dict:
    """The cast's retakes of the stand-in edition: 26.1 read on into `words`, cut at `cut`."""
    run_on = {"spoken_text": words, "cut_sample": cut}
    taken = retake_entry(seed_of(13), THOUGHTS[0], run_on, spoken_text=THOUGHTS[0])
    return {"26": {"groups": {"1": taken}}}


def converged_once(studio, voiced, monkeypatch, retakes: dict) -> list[dict]:
    """The stand-in edition's cast holding `retakes`, converged once with a narration due until
    one runs, which narrates the edition from the cast as it then stands: each such cast."""
    studio.begin([voiced(), voiced()])
    cast = Edition("en").cast
    repository.write(cast, {**repository.read(cast), "retakes": retakes})
    narrated = []
    monkeypatch.setattr(admission, "narrates_first", lambda *_: not narrated)
    monkeypatch.setattr(
        narration_converge, "narrate", lambda _code: narrated.append(repository.read(cast))
    )
    cli.main(["narrate", "--edition", "en", "--rounds", "1", "--takes", "1"])
    return narrated


def test_a_run_on_whose_next_words_the_pronunciation_alone_changed_is_released_first(
    studio, voiced, monkeypatch
):
    # 26.1 was read on into 26.2 as a former pronunciation spoke it, "Second" as "2nd"; the
    # pronunciation now speaks it as written, and no thought's text changed.
    narrated = converged_once(studio, voiced, monkeypatch, read_on(" 2nd thought."))
    # Released before the narration, which narrates 26.1 at its segment's seed.
    assert [taken["retakes"] for taken in narrated] == [{"26": {"groups": {}}}]
    assert repository.read(Edition("en").cast)["retakes"] == {"26": {"groups": {}}}
    assert record_of()[narration_converge.RELEASED] == ["26.1"]


def test_a_run_that_repeats_nothing_after_a_release_names_none_and_keeps_the_rest(
    studio, voiced, monkeypatch
):
    narrated = converged_once(studio, voiced, monkeypatch, read_on(" 2nd thought."))
    first, said = record_of(), len(studio.said)
    held = (repository.ROOT / Edition("en").cast).read_bytes()
    cli.main(["narrate", "--edition", "en", "--rounds", "1", "--takes", "1"])
    # No take, no narration and the same cast; the record names its own run's releases, none,
    # and is otherwise the first run's, beside the measurement of its run.
    assert (len(studio.said), len(narrated)) == (said, 1)
    assert (repository.ROOT / Edition("en").cast).read_bytes() == held
    assert unmeasured(record_of()) == unmeasured(first) | {narration_converge.RELEASED: []}


def test_a_thought_the_pronunciation_alone_respelled_is_released_first(studio, voiced, monkeypatch):
    # 26.1's retake records the spoken text a former pronunciation gave it, "1st" for "First"; the
    # pronunciation now speaks it as written, and no thought's text changed.
    taken = retake_entry(seed_of(13), THOUGHTS[0], spoken_text="1st thought.")
    narrated = converged_once(studio, voiced, monkeypatch, {"26": {"groups": {"1": taken}}})
    # Released before the narration, which narrates 26.1 at its segment's seed.
    assert [cast["retakes"] for cast in narrated] == [{"26": {"groups": {}}}]
    assert repository.read(Edition("en").cast)["retakes"] == {"26": {"groups": {}}}
    assert record_of()[narration_converge.RELEASED] == ["26.1"]


@pytest.mark.parametrize(
    ("retakes", "released"),
    [(read_on(THOUGHTS[1], cut=0), ["26.1"]), ({"27": read_on(THOUGHTS[1])["26"]}, [])],
    ids=["no run-on's form", "a segment the script lacks"],
)
def test_a_convergence_releases_a_run_on_by_the_edit_s_rule(
    studio, voiced, monkeypatch, retakes, released
):
    converged_once(studio, voiced, monkeypatch, retakes)
    assert record_of()[narration_converge.RELEASED] == released
    kept = {"26": {"groups": {}}} if released else retakes
    assert repository.read(Edition("en").cast)["retakes"] == kept


def test_a_convergence_releases_no_run_on_whose_words_still_follow(studio, voiced):
    studio.begin([voiced(), voiced()])
    cast = Edition("en").cast
    repository.write(cast, {**repository.read(cast), "retakes": read_on(THOUGHTS[1])})
    held = (repository.ROOT / cast).read_bytes()
    cli.main(["narrate", "--edition", "en", "--rounds", "1", "--takes", "1"])
    assert (repository.ROOT / cast).read_bytes() == held
    assert record_of()[narration_converge.RELEASED] == []


def run_ons(*indices: int) -> dict:
    """The cast's retakes of the edition of three thoughts: each thought named read on into the
    thought that follows it, its cut inside its voice on the takes `Refusing` gives."""
    groups = {}
    for index in indices:
        run_on = {"spoken_text": SAID[index], "cut_sample": 24000}
        text = SAID[index - 1]
        groups[str(index)] = retake_entry(seed_of(13), text, run_on, spoken_text=text)
    return {"26": {"groups": groups}}


def begun(narrated, voiced, retakes: dict) -> None:
    """The stand-in edition of three thoughts narrated anew, each take accepted, its cast holding
    `retakes`, and nothing in its folder of recordings."""
    for folder in ("build/audio", narration_converge.evidence_paths("en")["folder"]):
        shutil.rmtree(repository.ROOT / folder, True)
    narrated([voiced()] * 3, [{"text": text, "spoken_text": text} for text in SAID])
    cast = Edition("en").cast
    repository.write(cast, {**repository.read(cast), "retakes": retakes})


class Refusing:
    """A voice that says each thought dying away, and each thought read on into the next voiced
    through its cut."""

    sample_rate = RATE

    def __init__(self, voiced) -> None:
        self.voiced = voiced

    def generate(self, **request):
        pcm = self.voiced(natural=request["text"] in SAID)
        yield SimpleNamespace(audio=(pcm / 32767).astype(np.float32))


def synthesized(voiced) -> None:
    """The segment synthesized by the engine (`group_generation.generate_native_groups`) with the
    `Refusing` voice, which records the first run-on thought's request refused and raises its
    refusal (`RefusedCutError`)."""
    (job,) = narration_converge.speech_jobs("en")
    settings = group_settings(job.fingerprint, job.speech)
    narration_group_generation.generate_native_groups(
        Refusing(voiced), job.plan, job.path, settings, job.segment["id"]
    )
    pytest.fail("synthesis kept a run-on take voiced through its cut")


def refused_narration(voiced) -> None:
    """A narration that synthesis refuses (`synthesized`), as its process then fails."""
    try:
        synthesized(voiced)
    except narration_group_generation.RefusedCutError as refusal:
        raise subprocess.CalledProcessError(1, ["narrate"]) from refusal


def narrating(monkeypatch, voiced, draw) -> list[str]:
    """The convergence's narration, due at first, as a stand-in that does what `draw` gives each
    time it runs: `refuse`, a narration that synthesis refuses where a run-on retake stands
    (`refused_narration`) and that narrates where none does; `fail`, one that fails for another
    cause; `narrate`, one that leaves the receipt as it stands. Returns what each narration did:
    `refused`, `failed` or `narrated`."""
    taken = []

    def narrate(_code: str) -> None:
        groups = repository.read(Edition("en").cast)["retakes"]["26"]["groups"]
        standing = any("run_on" in take for take in groups.values())
        asked = draw()
        refused = asked == "refuse" and standing
        taken.append("failed" if asked == "fail" else "refused" if refused else "narrated")
        if taken[-1] == "refused":
            refused_narration(voiced)
        if taken[-1] == "failed":
            raise subprocess.CalledProcessError(1, ["narrate"])

    monkeypatch.setattr(admission, "narrates_first", lambda *_: True)
    monkeypatch.setattr(narration_converge, "narrate", narrate)
    return taken


def said_released(capsys) -> list[list[str]]:
    """The retakes each `release` report of the command names, in order."""
    lines = [json.loads(line) for line in capsys.readouterr().err.splitlines() if line[:1] == "{"]
    return [line["released"] for line in lines if line.get("step") == "release"]


def test_a_run_on_cut_that_synthesis_refuses_is_released_and_its_thought_narrated_again(
    studio, narrated, voiced, monkeypatch, capsys
):
    begun(narrated, voiced, run_ons(1))
    taken = narrating(monkeypatch, voiced, iter(["refuse", "refuse"]).__next__)
    cli.main(["narrate", "--edition", "en", "--rounds", "1", "--takes", "1"])
    # Released after the narration that synthesis refused, named once, and narrated again at the
    # segment's seed; the take then made is judged and settled.
    assert taken == ["refused", "narrated"]
    assert repository.read(Edition("en").cast)["retakes"] == {"26": {"groups": {}}}
    assert said_released(capsys) == [["26.1"]]
    record = record_of()
    assert (record[narration_converge.RELEASED], record["state"]) == (["26.1"], "ended")
    assert record["unsettled"] == {}


def test_a_refusal_an_earlier_narration_left_is_released_before_the_first_narration(
    studio, narrated, voiced, monkeypatch, capsys
):
    begun(narrated, voiced, run_ons(1))
    taken = narrating(monkeypatch, voiced, iter(["refuse", "refuse"]).__next__)
    # A narration outside the convergence leaves 26.1's request refused.
    with pytest.raises(subprocess.CalledProcessError):
        narration_converge.narrate("en")
    capsys.readouterr()
    cli.main(["narrate", "--edition", "en", "--rounds", "1", "--takes", "1"])
    assert taken == ["refused", "narrated"]
    assert repository.read(Edition("en").cast)["retakes"] == {"26": {"groups": {}}}
    assert said_released(capsys) == [["26.1"]]
    assert record_of()[narration_converge.RELEASED] == ["26.1"]


def test_a_cast_given_to_release_refused_run_ons_is_left_as_it_was(
    studio, narrated, voiced, monkeypatch
):
    import copy

    begun(narrated, voiced, run_ons(1))
    narrating(monkeypatch, voiced, iter(["refuse"]).__next__)
    with pytest.raises(subprocess.CalledProcessError):
        narration_converge.narrate("en")
    cast = repository.read(Edition("en").cast)
    before = copy.deepcopy(cast)
    freed_cast, freed = admission.without_refused_run_ons("en", cast)
    assert cast == before
    assert freed_cast["retakes"] == {"26": {"groups": {}}}
    assert freed == ["26.1"]


def test_a_narration_that_fails_with_no_refused_run_on_ends_the_run_and_releases_nothing(
    studio, narrated, voiced, monkeypatch, capsys
):
    begun(narrated, voiced, run_ons(1))
    held = (repository.ROOT / Edition("en").cast).read_bytes()
    taken = narrating(monkeypatch, voiced, iter(["fail"]).__next__)
    with pytest.raises(SystemExit) as ended:
        cli.main(["narrate", "--edition", "en", "--rounds", "1", "--takes", "1"])
    assert (ended.value.code, taken) == (2, ["failed"])
    assert (repository.ROOT / Edition("en").cast).read_bytes() == held
    assert said_released(capsys) == []
    assert record_of()[narration_converge.RELEASED] == []


def test_a_released_thought_whose_take_a_line_refuses_gets_candidates_in_a_round(
    studio, narrated, voiced, monkeypatch, capsys
):
    # The take that the narration after the release makes of 26.1 at its segment's seed ends
    # abruptly, and so does every candidate.
    begun(narrated, voiced, run_ons(1))
    taken = narrating(monkeypatch, voiced, iter(["refuse", "narrate"]).__next__)
    narrate = narration_converge.narrate

    def made_anew(code: str) -> None:
        narrate(code)
        shutil.rmtree(repository.ROOT / "build/audio")
        plans = [{"text": text, "spoken_text": text} for text in SAID]
        narrated([voiced(natural=False), voiced(), voiced()], plans)

    monkeypatch.setattr(narration_converge, "narrate", made_anew)
    studio.sound = lambda _seed, _text: voiced(natural=False)
    lines = refused_with(
        lambda: cli.main(["narrate", "--edition", "en", "--rounds", "1", "--takes", "1", "--json"])
    )
    assert lines[0] == "en: 1 thoughts are unsettled"
    assert taken == ["refused", "narrated"]
    assert said_released(capsys) == [["26.1"]]
    record = record_of()
    assert record[narration_converge.RELEASED] == ["26.1"]
    # 26.1, refused by its line, gets a candidate in round 1, as any refused thought does.
    (entry,) = record["thoughts"]
    assert (entry["thought"], entry["first"]["failed"]) == ("26.1", ["ending"])
    first = entry["candidates"][0]
    assert (first["kind"], first["round"], first["seed"]) == ("plain", 1, seed_of(11))
    assert [*record["unsettled"]] == ["26.1"]


def test_a_narration_that_raises_no_failed_process_releases_nothing(
    studio, narrated, voiced, monkeypatch, capsys
):
    # The narration raises synthesis's own refusal, not a failed narration process, though 26.1's
    # request then stands refused: the run ends with that error.
    begun(narrated, voiced, run_ons(1))
    held, asked = (repository.ROOT / Edition("en").cast).read_bytes(), []

    def narrate(code: str) -> None:
        asked.append(code)
        if len(asked) == 1:
            synthesized(voiced)

    monkeypatch.setattr(admission, "narrates_first", lambda *_: True)
    monkeypatch.setattr(narration_converge, "narrate", narrate)
    with pytest.raises(SystemExit) as ended:
        cli.main(["narrate", "--edition", "en", "--rounds", "1", "--takes", "1"])
    assert (ended.value.code, asked) == (2, ["en"])
    assert (repository.ROOT / Edition("en").cast).read_bytes() == held
    assert said_released(capsys) == []
    assert record_of()[narration_converge.RELEASED] == []


def test_each_refused_run_on_is_released_once_and_a_run_ends_one_narration_after_its_last(
    studio, narrated, voiced, monkeypatch, capsys
):
    # Each run's cast holds a random set of 26.1's and 26.2's run-on retakes; a narration before
    # the run may leave the first refused, and each narration of the run is refused by synthesis,
    # fails for another cause or narrates, at random. Synthesis refuses the first run-on thought
    # that stands, so the run releases the run-ons it holds in their order, each once.
    draws, seen = random.Random(SEED), set()
    taken = narrating(monkeypatch, voiced, lambda: draws.choice(["refuse", "fail", "narrate"]))
    for run in range(RUNS):
        held = sorted(draws.sample([1, 2], draws.randint(0, 2)))
        begun(narrated, voiced, run_ons(*held))
        left = bool(held) and draws.random() < 0.3
        if left:
            with pytest.raises(subprocess.CalledProcessError):
                refused_narration(voiced)
        capsys.readouterr()
        taken.clear()
        try:
            cli.main(["narrate", "--edition", "en", "--rounds", "1", "--takes", "1"])
            ended = 0
        except SystemExit as stopped:
            ended = stopped.code
        refusals = left + taken.count("refused")
        released = [f"26.{index}" for index in held[:refusals]]
        said = said_released(capsys)
        assert record_of()[narration_converge.RELEASED] == released, (run, held, left, taken)
        assert [name for line in said for name in line] == released, run
        # The run ends within one narration more than it released retakes, on the narration
        # that narrated or on a failure that leaves no refused run-on.
        assert len(taken) == taken.count("refused") + 1, run
        assert ended == (0 if taken[-1] == "narrated" else 2), (run, taken)
        seen.add((left, len(released), taken[-1]))
    # The runs reach each class: a refusal left before the run, two releases in one run, and a
    # run that ends narrated or failed after a release and with none.
    assert any(left for left, _, _ in seen)
    assert {2} <= {count for _, count, _ in seen}
    assert {(0, "failed"), (0, "narrated"), (1, "failed"), (1, "narrated")} <= {
        (min(count, 1), end) for _, count, end in seen
    }
