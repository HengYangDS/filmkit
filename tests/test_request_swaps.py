"""A request to end that arrives while a command changes the handlers of the requests: each
change made whole, an ending command that drops every further request, and the two cases that
need no timing, at a block taking the requests and at its putting the handlers back. Each case
runs a small command of child_processes in an interpreter of its own, whose signal.signal is
wrapped so that a request arrives in the middle of a change, as one that arrives then would,
and each request is sent to the main thread, so that a thread beside it changes no outcome
(design decision 7 of hold-each-request-while-the-handlers-change). Four more cases stand
beside them: a block cut short at its entry by a handler that raises, a progress bar made after
a model load, the setting that the runtime makes for the tokenizers, and requests sent again
and again to a command that is ending. Two more read the sources of the narration for
a model load that bypasses the runtime, and one reads the mask that a block leaves, and
one sends a request to a command that an interrupt ends, as it changes its handlers, and
one cuts a block short as it lets the requests go."""

import ast
import json
import os
import pathlib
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


def ended(processes, name, text, *arguments):
    """A command in an interpreter of its own: its exit status, its standard error and its
    notes, each read before the run's notes are set aside."""
    process = processes.python(processes.script(name, text), *arguments)
    _, said = process.communicate(timeout=30)
    noted = {path.stem: json.loads(path.read_text()) for path in processes.notes.glob("*.json")}
    processes.forget()
    return process.returncode, said.splitlines(), noted


def run(processes, case):
    """The swaps command, as `ended` runs it, for one case."""
    return ended(processes, "swaps", SWAPS, case)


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
    # SIGTERM's default action ends the process as the hold lets go, with nothing written.
    assert said == []
    assert status == -signal.SIGTERM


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


# A block of child_processes that a handler cuts short as it takes the requests: the wrapped
# pthread_sigmask sends the process SIGUSR1 once, as the three are being held back, and the
# handler of SIGUSR1 raises where the interpreter looks for what arrived, after the mask is
# changed, as the interpreter does for any handler that raises.
ENTRY = """
import os, signal
import filmkit.child_processes as child_processes
REQUESTS = set(child_processes.REQUESTS)
real = signal.pthread_sigmask
class Cut(BaseException):
    pass
def cut(number, frame=None):
    raise Cut()
signal.signal(signal.SIGUSR1, cut)
sent = []
def sigmask(how, mask):
    if not sent and how == signal.SIG_BLOCK and REQUESTS <= set(mask):
        sent.append(1)
        earlier = real(signal.SIG_BLOCK, {signal.SIGUSR1})
        os.kill(os.getpid(), signal.SIGUSR1)
        return real(signal.SIG_SETMASK, (set(earlier) | REQUESTS) - {signal.SIGUSR1})
    return real(how, mask)
signal.pthread_sigmask = sigmask
cut_short = False
try:
    with child_processes.held_back():
        pass
except Cut:
    cut_short = True
signal.pthread_sigmask = real
held = sorted(int(number) for number in real(signal.SIG_BLOCK, []))
note("entry", cut_short=cut_short, held=held)
"""

# A progress bar made after a model load, and then a request in a block of terminable. The
# load's first work for MLX is not made: the case needs no GPU.
BAR = """
import os, signal, threading, time
import filmkit.child_processes as child_processes
import filmkit.narration.model_runtime as model_runtime
signal.signal(signal.SIGINT, signal.default_int_handler)
signal.signal(signal.SIGTERM, signal.SIG_DFL)
signal.signal(signal.SIGHUP, signal.SIG_DFL)
model_runtime._warmed_up = True
model_runtime.loaded(lambda: None)
from tqdm import tqdm
tqdm(total=1, disable=True)
note("threads", names=sorted(thread.name for thread in threading.enumerate()))
with child_processes.ending("stopped by {request}"):
    with child_processes.terminable():
        os.kill(os.getpid(), signal.SIGTERM)
        time.sleep(0.5)
"""

# What a load through the runtime sees of the variable that stops a tokenizer's pool.
LOADED = """
import os
import filmkit.narration.model_runtime as model_runtime
model_runtime._warmed_up = True
os.environ.pop("TOKENIZERS_PARALLELISM", None)
seen = model_runtime.loaded(lambda: os.environ.get("TOKENIZERS_PARALLELISM"))
note("seen", value=seen)
"""

# Requests sent again and again to a command that is ending: after the one that a block takes,
# a thread beside the main one sends the three at the main thread for 0.2 s.
STREAM = """
import os, signal, threading, time
import filmkit.child_processes as child_processes
signal.signal(signal.SIGINT, signal.default_int_handler)
signal.signal(signal.SIGTERM, signal.SIG_DFL)
signal.signal(signal.SIGHUP, signal.SIG_DFL)
main = threading.main_thread().ident
def send():
    while child_processes._REQUESTS.acted is None:
        time.sleep(0.0001)
    end = time.monotonic() + 0.2
    while time.monotonic() < end:
        for number in (signal.SIGHUP, signal.SIGINT, signal.SIGTERM):
            signal.pthread_kill(main, number)
        time.sleep(0.000001)
with child_processes.ending("stopped by {request}"):
    with child_processes.terminable():
        threading.Thread(target=send, daemon=True).start()
        os.kill(os.getpid(), signal.SIGTERM)
        time.sleep(1)
"""


def test_a_block_cut_short_at_its_entry_leaves_no_request_held_back(processes):
    status, said, noted = ended(processes, "entry", ENTRY)
    assert (status, said) == (0, [])
    assert noted["entry"]["cut_short"] is True
    assert noted["entry"]["held"] == []


def test_a_progress_bar_after_a_model_load_starts_no_thread_and_leaves_no_warning(processes):
    status, said, noted = ended(processes, "bar", BAR)
    assert noted["threads"]["names"] == ["MainThread"]
    assert (status, said) == (143, [LINE])


def test_a_load_through_the_runtime_sees_the_tokenizer_variable_set(processes):
    status, said, noted = ended(processes, "loaded", LOADED)
    assert (status, said) == (0, [])
    assert noted["seen"]["value"] == "false"


def test_requests_sent_again_and_again_to_an_ending_command_leave_its_one_line_alone(processes):
    # The race this guards shows in a few trials of a hundred, so the case repeats; it is no
    # proof that the race is absent.
    for _attempt in range(8):
        status, said, _ = ended(processes, "stream", STREAM)
        assert (status, said) == (143, [LINE])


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


def loads_outside_the_runtime(folder: pathlib.Path) -> tuple[dict, list]:
    """Where the .py files of `folder` use mlx-audio's `load_model`: the files that hand it to
    `model_runtime.loaded`, counted, and every other use as `file:line`. An import is no use."""
    handed, direct = {}, []
    for path in sorted(folder.glob("*.py")):
        nodes = list(ast.walk(ast.parse(path.read_text(encoding="utf-8"))))
        given = {
            id(call.args[0])
            for call in nodes
            if isinstance(call, ast.Call)
            and ast.unparse(call.func) == "model_runtime.loaded"
            and call.args
        }
        for node in nodes:
            if isinstance(node, ast.Name) and node.id == "load_model":
                if id(node) in given:
                    handed[path.name] = handed.get(path.name, 0) + 1
                else:
                    direct.append(f"{path.name}:{node.lineno}")
    return handed, direct


def test_every_model_load_of_the_narration_goes_through_the_runtime():
    # The cases above drive the voice's load alone, and the tests that reach the other three
    # stand in `load_model` or in the function that calls it: a load that called mlx-audio's
    # loader itself would start MLX's threads with the requests to end let in, and no case
    # would turn red. The sources are read instead.
    import filmkit.narration as narration

    handed, direct = loads_outside_the_runtime(pathlib.Path(narration.__file__).parent)
    assert direct == []
    assert handed == {
        "alignment.py": 1,
        "group_generation.py": 1,
        "judgment.py": 1,
        "transcription.py": 1,
    }


def test_the_reading_of_the_loads_tells_a_direct_call_from_one_through_the_runtime(tmp_path):
    (tmp_path / "direct.py").write_text(
        "from mlx_audio.stt.utils import load_model\n\n\ndef load():\n    return load_model('x')\n"
    )
    (tmp_path / "through.py").write_text(
        "from filmkit.narration import model_runtime\n"
        "from mlx_audio.stt.utils import load_model\n\n\n"
        "def load():\n    return model_runtime.loaded(load_model, 'x')\n"
    )
    assert loads_outside_the_runtime(tmp_path) == ({"through.py": 1}, ["direct.py:5"])


# A block that takes the requests and lets them go, read for the mask it leaves: with one more
# signal held before it, and with the three held before it. The block puts back the mask that
# stood, not an empty one and not one that lets go of the three alone.
MASK = """
import signal
import filmkit.child_processes as child_processes
other = {signal.SIGUSR2}
def mask():
    return sorted(int(number) for number in signal.pthread_sigmask(signal.SIG_BLOCK, []))
signal.pthread_sigmask(signal.SIG_BLOCK, other)
outside = mask()
with child_processes.held_back():
    inside = mask()
after = mask()
signal.pthread_sigmask(signal.SIG_UNBLOCK, other)
signal.pthread_sigmask(signal.SIG_BLOCK, child_processes.REQUESTS)
with child_processes.held_back():
    pass
nested = mask()
note("mask", outside=outside, inside=inside, after=after, nested=nested)
"""


def test_a_block_puts_back_the_mask_that_stood_before_it(processes):
    status, said, noted = ended(processes, "mask", MASK)
    assert (status, said) == (0, [])
    other = int(signal.SIGUSR2)
    assert noted["mask"]["outside"] == [other]
    assert noted["mask"]["inside"] == sorted({other, *REQUESTS})
    assert noted["mask"]["after"] == [other]
    assert noted["mask"]["nested"] == sorted(REQUESTS)


# An interrupt that reaches a command outside any block ends it by `leave`, which changes the
# three handlers one after the other. A request that arrives after the first change, for a
# signal not yet changed, meets that signal's default action and ends the command with no
# line; with the changes made while the requests are held back, it meets the dropping handler.
OUTSIDE = """
import signal, threading
import filmkit.child_processes as child_processes
signal.signal(signal.SIGINT, signal.default_int_handler)
signal.signal(signal.SIGTERM, signal.SIG_DFL)
signal.signal(signal.SIGHUP, signal.SIG_DFL)
real, swaps = signal.signal, []
def swapping(number, handler):
    earlier = real(number, handler)
    swaps.append(int(number))
    if len(swaps) == 1:
        later = [n for n in (signal.SIGHUP, signal.SIGTERM) if int(n) not in swaps]
        signal.pthread_kill(threading.main_thread().ident, later[0])
    return earlier
signal.signal = swapping
with child_processes.ending('stopped by {request}'):
    raise KeyboardInterrupt
"""


def test_a_request_while_an_ending_command_changes_its_handlers_meets_them_all(processes):
    status, said, _ = ended(processes, "outside", OUTSIDE)
    assert (status, said) == (-signal.SIGINT, ["stopped by an interrupt"])


# A block of child_processes whose let-go of the requests a handler cuts short: the wrapped
# pthread_sigmask holds SIGUSR1 back and sends it to the process once, as the mask is set back,
# so that its handler raises where the interpreter looks for what arrived, after the mask is
# changed, as the interpreter does for any handler that raises. The mask before the block holds
# SIGUSR2 alone.
LETGO = """
import os, signal
import filmkit.child_processes as child_processes
real = signal.pthread_sigmask
class Cut(BaseException):
    pass
def cut(number, frame=None):
    raise Cut()
signal.signal(signal.SIGUSR1, cut)
sent = []
def sigmask(how, mask):
    if not sent and how == signal.SIG_SETMASK:
        sent.append(1)
        real(signal.SIG_BLOCK, {signal.SIGUSR1})
        os.kill(os.getpid(), signal.SIGUSR1)
    return real(how, mask)
real(signal.SIG_BLOCK, {signal.SIGUSR2})
signal.pthread_sigmask = sigmask
cut_short = False
try:
    with child_processes.held_back():
        pass
except Cut:
    cut_short = True
signal.pthread_sigmask = real
held = sorted(int(number) for number in real(signal.SIG_BLOCK, []))
note('letgo', cut_short=cut_short, held=held)
"""


def test_a_block_cut_short_as_it_lets_the_requests_go_leaves_the_mask_that_stood(processes):
    status, said, noted = ended(processes, "letgo", LETGO)
    assert (status, said) == (0, [])
    assert noted["letgo"]["cut_short"] is True
    assert noted["letgo"]["held"] == [int(signal.SIGUSR2)]
