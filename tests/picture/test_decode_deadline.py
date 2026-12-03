"""The deadline of a decode: a timer that never keeps the interpreter from exiting and that is
cancelled whatever cuts the wait for the decode short, a request to end among it."""

import signal

import pytest

import filmkit.picture.equivalence as equivalence
import filmkit.picture.faults as faults
from filmkit.child_processes import Terminated


class Timer:
    """A timer that records how it was started and whether it was cancelled."""

    made: list["Timer"] = []

    def __init__(self, seconds, action):
        self.seconds, self.daemon, self.started, self.cancelled = seconds, False, None, False
        Timer.made.append(self)

    def start(self):
        # What the thread would be when it starts.
        self.started = "daemon" if self.daemon else "thread"

    def cancel(self):
        self.cancelled = True


class Output:
    """A decode's output that ends at once."""

    def read(self, length):
        return b""

    def close(self):
        pass


class Decode:
    """A decode whose wait is cut short by a request to end, as one that arrives while the
    decoder is ending."""

    returncode = None

    def __init__(self, command, **options):
        self.stdout = Output()

    def wait(self):
        raise Terminated(signal.SIGTERM)

    def kill(self):
        pass


@pytest.fixture
def decoding(tmp_path, monkeypatch):
    Timer.made = []
    for module in (faults, equivalence):
        monkeypatch.setattr(module.threading, "Timer", Timer)
        monkeypatch.setattr(module.subprocess, "Popen", Decode)
        monkeypatch.setattr(module.repository, "ROOT", tmp_path)
    return tmp_path


def test_a_request_while_a_decode_ends_cancels_its_deadline(decoding):
    with pytest.raises(Terminated):
        faults.decode(["a-decoder"], 6, decoding / "decode.log", 3, lambda frame, plane: None)
    (timer,) = Timer.made
    assert (timer.started, timer.cancelled) == ("daemon", True)


def test_a_request_while_two_decodes_end_cancels_their_deadline(decoding, monkeypatch):
    monkeypatch.setattr(equivalence, "decode_command", lambda path, frames: ["a-decoder"])
    pictures = {"captioned": decoding / "a.mp4", "uncaptioned": decoding / "b.mp4"}
    with pytest.raises(Terminated):
        equivalence.compare_decoded(pictures, (2, 2), [0, 1], (0, 2), decoding)
    (timer,) = Timer.made
    assert (timer.started, timer.cancelled) == ("daemon", True)


class RecordingTimer(Timer):
    """A timer that records the mask of the thread that starts it, and runs nothing."""

    started_masks = []

    def start(self):
        super().start()
        RecordingTimer.started_masks.append(set(signal.pthread_sigmask(signal.SIG_BLOCK, [])))


class EndedDecode(Decode):
    """A decode that ends cleanly, whose output ends at once, so the deadline it starts is
    the case's subject and no request ends the wait."""

    def wait(self):
        return 0


def test_a_decode_deadline_starts_holding_the_requests_back(decoding, monkeypatch):
    import filmkit.child_processes as child_processes

    monkeypatch.setattr(faults.threading, "Timer", RecordingTimer)
    monkeypatch.setattr(faults.subprocess, "Popen", EndedDecode)
    RecordingTimer.started_masks = []
    with pytest.raises(faults.PictureError):
        faults.decode(["a-decoder"], 6, decoding / "decode.log", 3, lambda frame, plane: None)
    assert RecordingTimer.started_masks, "no deadline timer started"
    requests = set(child_processes.REQUESTS)
    for mask in RecordingTimer.started_masks:
        assert requests.issubset(mask), f"deadline holds back {mask}, expected {requests}"
    main_mask = set(signal.pthread_sigmask(signal.SIG_BLOCK, []))
    assert not requests.intersection(main_mask), (
        f"main thread holds back {main_mask} after deadline started"
    )


class RequestAtTheEnd:
    """A hold whose end hands over a request that arrived meanwhile, as `held_back` does."""

    def __enter__(self):
        return None

    def __exit__(self, *_):
        raise Terminated(signal.SIGTERM)


class WaitedDecode(Decode):
    """A decode that ends by itself and records that it was waited for."""

    waited: list["WaitedDecode"] = []

    def wait(self):
        WaitedDecode.waited.append(self)
        return 0


def test_a_request_at_a_deadline_start_waits_for_the_decode_and_cancels_it(decoding, monkeypatch):
    monkeypatch.setattr(faults.child_processes, "held_back", RequestAtTheEnd)
    monkeypatch.setattr(faults.subprocess, "Popen", WaitedDecode)
    WaitedDecode.waited = []
    with pytest.raises(Terminated):
        faults.decode(["a-decoder"], 6, decoding / "decode.log", 3, lambda frame, plane: None)
    (timer,) = Timer.made
    assert (timer.started, timer.cancelled) == ("daemon", True)
    assert len(WaitedDecode.waited) == 1


def test_a_request_at_the_deadline_start_of_two_decodes_waits_for_both(decoding, monkeypatch):
    monkeypatch.setattr(equivalence.child_processes, "held_back", RequestAtTheEnd)
    monkeypatch.setattr(equivalence.subprocess, "Popen", WaitedDecode)
    monkeypatch.setattr(equivalence, "decode_command", lambda path, frames: ["a-decoder"])
    WaitedDecode.waited = []
    pictures = {"captioned": decoding / "a.mp4", "uncaptioned": decoding / "b.mp4"}
    with pytest.raises(Terminated):
        equivalence.compare_decoded(pictures, (2, 2), [0, 1], (0, 2), decoding)
    (timer,) = Timer.made
    assert (timer.started, timer.cancelled) == ("daemon", True)
    assert len(WaitedDecode.waited) == 2
