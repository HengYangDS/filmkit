"""A convergence's release, before it first narrates, of each retake that no longer binds its
thought's speech (`retakes.stale_retakes`): a run-on retake whose words no longer follow its
thought, and a retake whose recorded spoken text the pronunciation no longer gives its thought;
and its record of each run's releases."""

import pytest
from converging import THOUGHTS, record_of, seed_of, unmeasured

import filmkit.narration.converge as narration_converge
import filmkit.repository as repository
from filmkit.graph import cli
from filmkit.narration.retakes import retake_entry
from filmkit.production import Edition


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
    monkeypatch.setattr(narration_converge, "narration_due", lambda _code: not narrated)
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
