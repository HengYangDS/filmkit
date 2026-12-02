"""The delivery's wait for the owner's hearing of each disputed reading (design decision 7 of
carry-each-reading-to-the-voice): `filmkit deliver` refuses an edition, before anything is
changed and in a dry run too, while an occurrence that its listening plan lists as disputed is to
be heard on the take its soundtrack holds; an unread one holds no delivery. The edition is the
one the tests of several folders share (`tests/readings_to_hear.py`), below the delivery's film."""

import subprocess

import pytest
import readings_to_hear
from readings_to_hear import AS_STATED

import filmkit.delivery.folder as delivery_folder
from filmkit.graph import cli

# The build verifies: the delivery is asked of the folder alone.
pytestmark = [pytest.mark.usefixtures("verified_build"), pytest.mark.voice_tokenizer]
# 长 of 01.1, which its word's reason admits, as the delivery names it to be heard.
LONG = (
    "zh 01.1: 长 of 长期, declared cháng, at 1.0–1.2 s of the soundtrack, is to be heard on its "
    f"take build/01.wav ({'1' * 64})"
)
RECORD = "; record the owner's hearing of that take, naming readings"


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
    """`filmkit deliver` to the film's destination."""
    cli.main(["deliver", "--to", str(film.destination), *arguments])


@pytest.mark.parametrize("dry_run", [(), ("--dry-run",)])
def test_a_reason_and_no_hearing(film, monkeypatch, rsync, dry_run):
    readings_to_hear.assembled(film.root, monkeypatch)
    with pytest.raises(SystemExit) as refused:
        deliver(film, *dry_run)
    assert str(refused.value) == LONG + RECORD
    assert (rsync, film.destination.exists()) == ([], False)


def test_the_disputed_reading_heard(film, monkeypatch, rsync):
    readings_to_hear.assembled(film.root, monkeypatch, heard=("1" * 64,))
    deliver(film, "--dry-run")
    assert len(rsync) == 1


def test_a_retake_after_the_hearing(film, monkeypatch, rsync):
    # The owner heard the take a retake replaced; the soundtrack holds the new one.
    readings_to_hear.assembled(film.root, monkeypatch, heard=("9" * 64,))
    with pytest.raises(SystemExit) as refused:
        deliver(film, "--dry-run")
    assert str(refused.value) == f"{LONG}; narration.heard zh 01.1 {'9' * 64} is stale{RECORD}"
    assert rsync == []


def test_an_unread_reading_to_be_heard(film, monkeypatch, rsync):
    readings_to_hear.assembled(film.root, monkeypatch, (AS_STATED, AS_STATED))
    deliver(film, "--dry-run")
    assert len(rsync) == 1
