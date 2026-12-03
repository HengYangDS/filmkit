"""A request to end that arrives while a command changes the handlers of the requests: each
change made whole, an ending command that drops every further request, and the two cases that
need no timing, at a block taking the requests and at its putting the handlers back. Each case
runs a small command of child_processes in an interpreter of its own, whose signal.signal is
wrapped so that a request arrives in the middle of a change, as one that arrives then would,
and each request is sent to the main thread, so that a thread beside it changes no outcome
(design decision 7 of hold-each-request-while-the-handlers-change)."""

import json
import os
import signal

import pytest

# The swaps command: it wraps signal.signal, notes each change of a request handler with the
# mask of the thread that makes it, and sends the requests of each case as one that arrives in
# the middle of a change would. The case decides what it sends:
# - "quiet": no request; the notes hold the masks of a block taking the requests and putting
#   the handlers back, six changes.
# - "asked": SIGTERM inside the block once the block has taken the three; the command leaves,
#   and the notes hold the masks of the taking and the handlers that leave sets.
# - "setup": SIGTERM once the block has taken the interrupt, before it has taken SIGTERM.
# - "put back": an interrupt and SIGTERM together once the block has put back the interrupt.
SWAPS = """
import os, signal, subprocess, sys, threading, time
import filmkit.child_processes as child_processes
# The handlers a command starts with, whatever the runner ignores (real_processes.DEFAULTS).
signal.signal(signal.SIGINT, signal.default_int_handler)
signal.signal(signal.SIGTERM, signal.SIG_DFL)
signal.signal(signal.SIGHUP, signal.SIG_DFL)
case, real, swaps = sys.argv[1], signal.signal, []
def held():
    return sorted(int(number) for number in signal.pthread_sigmask(signal.SIG_BLOCK, []))
def swapping(number, handler):
    earlier = real(number, handler)
    swaps.append(int(number))
    note("swap-" + str(len(swaps)), number=int(number), mask=held(),
         handler="ignore" if handler is signal.SIG_IGN else
                 "default" if handler is signal.SIG_DFL else "set")
    if case == "setup" and len(swaps) == 1:
        # SIGTERM arrives once the block has taken the interrupt, before it takes SIGTERM.
        signal.pthread_kill(threading.main_thread().ident, signal.SIGTERM)
    if case == "put back" and len(swaps) == 4:
        # Both arrive before the process looks at either, as two requests sent together do:
        # held back while they are sent, let go as the mask stood before.
        before = signal.pthread_sigmask(signal.SIG_BLOCK, {signal.SIGINT, signal.SIGTERM})
        signal.pthread_kill(threading.main_thread().ident, signal.SIGINT)
        signal.pthread_kill(threading.main_thread().ident, signal.SIGTERM)
        signal.pthread_sigmask(signal.SIG_SETMASK, before)
    if case in ("held", "stop") and len(swaps) == 1:
        # SIGTERM arrives once the block has taken the interrupt, before it takes SIGTERM.
        signal.pthread_kill(threading.main_thread().ident, signal.SIGTERM)
    return earlier
signal.signal = swapping
real_exit = os._exit
def exiting(status):
    note("exit", status=status)
    real_exit(status)
os._exit = exiting
if case == "asked":
    def ask():
        # SIGTERM once the block has taken the three, inside it.
        while len(swaps) < 3:
            time.sleep(0.001)
        signal.pthread_kill(threading.main_thread().ident, signal.SIGTERM)
    threading.Thread(target=ask, daemon=True).start()
if case == "held":
    with child_processes.held():
        pass
    print("went on", file=sys.stderr)
    sys.exit(0)
if case == "stop":
    child = subprocess.Popen(["sleep", "60"])
    note("child", pid=child.pid)
    with child_processes.ending("stopped by {request}"):
        try:
            raise KeyboardInterrupt
        except BaseException:
            child_processes.stop([child], signal.SIGTERM, seconds=5)
            raise
with child_processes.ending("stopped by {request}"):
    with child_processes.terminable():
        time.sleep(0.5)
print("went on", file=sys.stderr)
"""
REQUESTS = {1, 2, 15}
LINE = "stopped by a request to end (SIGTERM)"


def run(processes, case):
    """The swaps command in an interpreter of its own: its exit status, its standard error
    and its notes of the changes, each read before the run's notes are set aside."""
    script = processes.script("swaps", SWAPS)
    process = processes.python(script, case)
    _, said = process.communicate(timeout=30)
    noted = {path.stem: json.loads(path.read_text()) for path in processes.notes.glob("*.json")}
    processes.forget()
    return process.returncode, said.splitlines(), noted


def test_each_change_of_a_request_handler_is_made_with_the_three_held_back(processes):
    status, said, noted = run(processes, "quiet")
    assert (status, said) == (0, ["went on"])
    for number in range(1, 7):
        assert set(noted[f"swap-{number}"]["mask"]) == REQUESTS
    status, said, noted = run(processes, "asked")
    assert status == 143
    assert said == [LINE]
    assert noted["exit"]["status"] == 143
    for number in range(1, 4):
        assert set(noted[f"swap-{number}"]["mask"]) == REQUESTS
    for number in range(4, 7):
        assert noted[f"swap-{number}"]["handler"] != "ignore"


def test_a_request_while_a_block_takes_the_requests_ends_the_command_in_its_one_line(processes):
    status, said, _ = run(processes, "setup")
    assert status == 143
    assert said == [LINE]


def test_two_requests_while_a_block_puts_the_handlers_back_end_by_the_default_action(processes):
    status, said, _ = run(processes, "put back")
    # Which of the two requests the process acts on first is the host's: either ends it by its
    # default action.
    assert said == []
    assert status in (-signal.SIGINT, -signal.SIGTERM)


def test_a_request_while_held_takes_the_handlers_ends_it_by_the_default_action(processes):
    status, said, _ = run(processes, "held")
    assert (status, said) == (-signal.SIGTERM, [])


def test_a_request_while_stop_takes_the_handlers_waits_for_every_child(processes):
    status, said, noted = run(processes, "stop")
    pid = noted["child"]["pid"]
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        running = False
    else:
        running = True
        os.kill(pid, signal.SIGKILL)
    assert not running, "stop returned before its child had ended"
    assert (status, said) == (-signal.SIGTERM, [])


# MLX's case, marked metal as the cases that evaluate on the host's Metal device are: in an
# interpreter of its own, the voice's load with mlx-audio's loader stood in by the load and use
# of a small file on both of MLX's streams, then a fast tokenizer's batch encoding, then the
# main thread holds the three back and SIGTERM goes to the process. A handler that runs is
# noted with when it ran, beside the note of the let-go: at the base a thread of the pool the
# tokenizer starts has taken the request, so the handler runs before the let-go; with every
# thread holding the three back, it runs only after.
METAL = """
import os, pathlib, signal, sys, time
import filmkit.narration.group_generation as group_generation
import filmkit.narration.voice_tokens as voice_tokens
import mlx.core as mx
from mlx_audio.utils import load_audio

small = pathlib.Path(os.environ["NOTES"]) / "small.safetensors"

def stood_in(folder):
    mx.eval(mx.zeros((1024,)) + 1)
    with mx.stream(mx.cpu):
        mx.eval(mx.ones((4, 4)) * 2)
    mx.save_safetensors(str(small), {"w": mx.ones((8, 8))})
    mx.eval(mx.load(str(small))["w"] + 1)
    return object()

class PlacedSnapshot:
    # The voice's check, stood in: this host holds the snapshot's tokenizer files alone.
    folder = str(
        pathlib.Path(os.environ["FILMKIT_ROOT"]) / "build/runtime/tool-cache/narration-voice"
    )

    def verify(self):
        pass

group_generation.load_model = stood_in
group_generation.VOICE = PlacedSnapshot()
model = group_generation.load_voice_model()
divider = voice_tokens.tokenizer()
divider(["first", "second", "third"], padding=True)

def ran(number, frame=None):
    note("handler", when=time.time())

signal.signal(signal.SIGTERM, ran)
before = signal.pthread_sigmask(signal.SIG_BLOCK, {1, 2, 15})
os.kill(os.getpid(), signal.SIGTERM)
time.sleep(0.5)
note("let-go", when=time.time())
signal.pthread_sigmask(signal.SIG_SETMASK, before)
time.sleep(0.5)
"""


@pytest.mark.metal
def test_mlx_threads_and_the_tokenizer_hold_the_requests_back(processes):
    script = processes.script("metal", METAL)
    process = processes.python(script)
    process.communicate(timeout=60)
    handler = processes.noted("handler")
    let_go = processes.noted("let-go")
    assert handler["when"] >= let_go["when"], (
        f"the handler ran at {handler['when']} before the let-go at {let_go['when']}"
    )
