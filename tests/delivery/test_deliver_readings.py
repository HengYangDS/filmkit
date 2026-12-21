"""The delivery's wait for the owner's hearing of each disputed reading (design decision 7 of
carry-each-reading-to-the-voice): `filmkit deliver` refuses an edition, before anything is
changed and in a dry run too, while an occurrence that its listening plan lists as disputed is to
be heard on the take its soundtrack holds; an unread one holds no delivery. The edition is the
one the tests of several folders share (`tests/readings_to_hear.py`), below the delivery's film."""

import json
import subprocess

import pytest
import readings_to_hear
from readings_to_hear import AS_STATED, listed_sha256

import filmkit.delivery.folder as delivery_folder
from filmkit.graph import cli
from filmkit.narration.snapshots import VOICE

# The build verifies: the delivery is asked of the folder alone.
pytestmark = [pytest.mark.usefixtures("verified_build"), pytest.mark.voice_tokenizer]
# 长 of 01.1, which its word's reason admits, as the delivery names it to be heard.
LONG = (
    "zh 01.1: 长 of 长期, declared cháng, at 1.0–1.2 s of the soundtrack, is to be heard on its "
    f"take build/01.wav ({'1' * 64})"
)


def record() -> str:
    """What the delivery says to record for 01.1, with the digest of the readings it lists now."""
    return "; record the owner's hearing of that take, naming readings, with readings_sha256 " + (
        listed_sha256("01.1")
    )


@pytest.fixture
def rsync(monkeypatch) -> list[list[str]]:
    """rsync 3, each of whose runs is recorded and changes nothing."""
    ran = []

    def run(command, _cwd):
        ran.append(command)
        return subprocess.CompletedProcess(command, 0, "", "")

    monkeypatch.setattr(delivery_folder, "rsync_version", lambda: delivery_folder.RSYNC_3 + "4.1")
    monkeypatch.setattr(delivery_folder, "run", run)
    return ran


def deliver(film, *arguments: str) -> None:
    """`filmkit deliver --json` to the film's destination."""
    cli.main(["deliver", "--to", str(film.destination), *arguments, "--json"])


def refused(capsys, film, *arguments: str) -> str:
    """`filmkit deliver` refused: its status 1 and the problem's title."""
    with pytest.raises(SystemExit) as stopped:
        deliver(film, *arguments)
    assert stopped.value.code == 1
    return json.loads(capsys.readouterr().out)["problem"]["title"]


@pytest.mark.parametrize("dry_run", [(), ("--dry-run",)])
def test_a_reason_and_no_hearing(film, monkeypatch, rsync, dry_run, capsys):
    readings_to_hear.assembled(film.root, monkeypatch)
    assert refused(capsys, film, *dry_run) == LONG + record()
    assert (rsync, film.destination.exists()) == ([], False)


def test_the_disputed_reading_heard(film, monkeypatch, rsync):
    readings_to_hear.assembled(film.root, monkeypatch, heard=("1" * 64,))
    deliver(film, "--dry-run")
    assert len(rsync) == 1


def test_a_retake_after_the_hearing(film, monkeypatch, rsync, capsys):
    # The owner heard the take a retake replaced; the soundtrack holds the new one.
    readings_to_hear.assembled(film.root, monkeypatch, heard=("9" * 64,))
    assert refused(capsys, film, "--dry-run") == (
        f"{LONG}; narration.heard zh 01.1 {'9' * 64} is stale{record()}"
    )
    assert rsync == []


# 的 of 条目的, which the voice's token 目的 reads dì, declared first de and then dí.
ITEMS = "列出条目的名称。"


# Why 条目的 stands against the dictionary and against the voice's token.
WHY = {
    "dictionary_disagreement": "条目的 is 条目 and the particle 的.",
    "token_disagreement": "条目的 is 条目 and the particle 的; the voice is given 条 | 目的.",
}


def items(reading: str) -> tuple[dict, ...]:
    """The declaration of 条目的 with 的 read `reading`."""
    word = {"term": "条目的", "kind": "contextual-mandarin-word"}
    return (word | {"target_reading": f"tiáo mù {reading}"} | WHY,)


def test_a_declared_reading_changed_after_its_hearing(film, monkeypatch, rsync, capsys):
    # The owner heard 01.1's take say 的 as de; the edition then declares dí and keeps the take,
    # as an edit of the pronunciation keeps each take it leaves but for its digest.
    thoughts = (ITEMS, AS_STATED)
    readings_to_hear.assembled(film.root, monkeypatch, thoughts, words=items("de"))
    heard_as = listed_sha256("01.1")
    readings_to_hear.assembled(
        film.root, monkeypatch, thoughts, words=items("dí"), heard=("1" * 64,), heard_as=heard_as
    )
    assert refused(capsys, film, "--dry-run") == (
        "zh 01.1: 的 of 条目的, declared dí, at 1.0–1.2 s of the soundtrack, is to be heard on its "
        f"take build/01.wav ({'1' * 64}); narration.heard zh 01.1 {'1' * 64} (it heard other "
        f"declared readings) is stale{record()}"
    )
    assert heard_as != listed_sha256("01.1") and rsync == []


def test_a_tokenizer_that_is_not_supplied_refuses_the_delivery(film, monkeypatch, rsync, capsys):
    readings_to_hear.assembled(film.root, monkeypatch)
    (film.root / VOICE.folder / "vocab.json").unlink()
    assert refused(capsys, film, "--dry-run") == (
        f"the voice's tokenizer: {VOICE.folder}/vocab.json is missing; run filmkit supply tokenizer"
    )
    assert rsync == []


def test_an_unread_reading_to_be_heard(film, monkeypatch, rsync):
    readings_to_hear.assembled(film.root, monkeypatch, (AS_STATED, AS_STATED))
    deliver(film, "--dry-run")
    assert len(rsync) == 1
